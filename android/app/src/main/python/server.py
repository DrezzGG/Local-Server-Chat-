
import io
import json
import logging
import os
import re
import secrets
import shutil
import socket
import threading
import time
from collections import deque

import segno

from flask import Flask, Response, jsonify, request, send_file
from flask_sock import Sock
from simple_websocket import ConnectionClosed

from chat_db import ChatDB
from chat_hub import ChatHub, Client
from chat_ui import CHAT_HTML
from file_store import FileStore

try:
    from download_manager import DownloadManager
except ImportError:
    DownloadManager = None

try:
    from admin_commands import AdminCommands
except ImportError:
    AdminCommands = None


MAX_TEXT = 2000
HISTORY_LIMIT = 100
TERMINAL_MAX_LINES = 150

NAME_PATTERN = re.compile(r"^[^\x00-\x1f\x7f<>]{2,24}$")


def validate_username(raw):
    if not isinstance(raw, str):
        return None

    name = " ".join(raw.split())

    if not NAME_PATTERN.fullmatch(name):
        return None

    return name


def parse_json(raw):
    try:
        value = json.loads(raw)
        return value if isinstance(value, dict) else None
    except (ValueError, TypeError):
        return None


def format_bytes(value):
    size = float(max(0, int(value)))

    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return {
                "value": round(size, 2),
                "unit": unit,
                "text": "%.2f %s" % (size, unit)
            }
        size /= 1024


def get_lan_ip():
    sock = None

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))
        address = sock.getsockname()[0]

        if not address.startswith("127."):
            return address
    except OSError:
        pass
    finally:
        if sock:
            sock.close()

    return "127.0.0.1"


def create_app(data_dir):
    app = Flask(__name__)

    started_at = time.time()
    data_dir = os.path.abspath(data_dir)
    os.makedirs(data_dir, exist_ok=True)

    app.config["DATA_DIR"] = data_dir
    app.config["STARTED_AT"] = started_at
    app.config["MAX_CONTENT_LENGTH"] = None
    app.config["SOCK_SERVER_OPTIONS"] = {
        "ping_interval": 25
    }

    sock = Sock(app)

    db = ChatDB(data_dir)
    file_store = FileStore(data_dir)
    hub = ChatHub()

    app.extensions["chat_hub"] = hub
    app.extensions["chat_db"] = db
    app.extensions["file_store"] = file_store

    terminal_logs = deque(maxlen=TERMINAL_MAX_LINES)
    terminal_lock = threading.RLock()

    session_tokens = {}
    session_lock = threading.RLock()

    def log_event(event, detail=""):
        entry = {
            "time": time.strftime("%H:%M:%S"),
            "event": str(event)[:80],
            "detail": str(detail)[:300]
        }

        with terminal_lock:
            terminal_logs.appendleft(entry)

        app.logger.info(
            "[%s] %s",
            entry["event"],
            entry["detail"]
        )

    def clear_terminal():
        with terminal_lock:
            terminal_logs.clear()

    def get_online_user_ids():
        return {
            user.get("user_id")
            for user in hub.online_users()
        }

    def get_users():
        online = get_online_user_ids()
        result = []

        for user in db.user_list():
            result.append({
                "user_id": user["user_id"],
                "username": user["username"],
                "online": user["user_id"] in online,
                "last_seen": user["last_seen"]
            })

        return result

    def send_users():
        hub.broadcast({"type": "user_status"})

    def get_stats():
        try:
            return db.dashboard_stats()
        except Exception:
            app.logger.exception("Dashboard stats error")
            return {}

    def get_storage():
        try:
            usage = shutil.disk_usage(data_dir)

            return {
                "total": format_bytes(usage.total),
                "used": format_bytes(usage.used),
                "free": format_bytes(usage.free),
                "used_percent": round(
                    usage.used / usage.total * 100, 2
                ) if usage.total else 0
            }
        except Exception:
            return {}

    def send_error(client, code, message):
        client.send({
            "type": "error",
            "code": code,
            "message": message
        })

    def make_session_token(user_id):
        token = secrets.token_urlsafe(32)

        with session_lock:
            session_tokens[token] = user_id

        return token

    def resolve_session(token):
        if not isinstance(token, str) or not token:
            return None

        with session_lock:
            return session_tokens.get(token)

    def request_user_id():
        token = (
            request.headers.get("X-Session-Token")
            or request.form.get("session_token")
            or request.args.get("session_token")
        )
        return resolve_session(token)

    def send_private_history(client, conversation_id):
        if not db.conversation_allowed(
            conversation_id,
            client.user_id
        ):
            send_error(
                client,
                "conversation_forbidden",
                "Akses percakapan ditolak."
            )
            return

        messages, more = db.private_history(
            conversation_id,
            limit=HISTORY_LIMIT
        )

        client.send({
            "type": "history",
            "conversation_id": conversation_id,
            "messages": messages,
            "has_more": more
        })

    # ADMIN COMMANDS

    admin = None

    if AdminCommands is not None:
        admin = AdminCommands(
            db=db,
            file_store=file_store,
            stop_callback=lambda: (
                app.extensions["server_stop_callback"]()
                if app.extensions.get("server_stop_callback")
                else None
            ),
            log_callback=log_event,
            clear_callback=clear_terminal
        )

    app.extensions["admin_commands"] = admin

    def broadcast_conversation(conversation_id, payload, extra_user_id=None):
        if conversation_id == "global":
            hub.broadcast(payload)
            return
        recipients = db.conversation_members(conversation_id)
        if extra_user_id and extra_user_id not in recipients:
            recipients.append(extra_user_id)
        for user_id in recipients:
            hub.send_to_user(user_id, payload)

    def download_event(job, event):
        conversation_id = job.get("conversation_id", "global")
        requester_id = job.get("requester_id")
        status = job.get("status")
        if status == "completed":
            file_data = job.get("file")
            if file_data:
                broadcast_conversation(conversation_id, {"type": "file", "file": file_data}, requester_id)
            message = db.add_message("Drezz Bot", "Download selesai: " + str(job.get("title") or "Video"), conversation_id)
            message["created_at"] = message["ts"]
            broadcast_conversation(conversation_id, {"type": "message", "message": message}, requester_id)
            log_event("DOWNLOAD_DONE", job.get("title", "Video"))
        elif status == "failed":
            message = db.add_message("Drezz Bot", "Download gagal: " + str(job.get("error") or "Terjadi kesalahan."), conversation_id)
            message["created_at"] = message["ts"]
            broadcast_conversation(conversation_id, {"type": "message", "message": message}, requester_id)
            log_event("DOWNLOAD_FAILED", job.get("error", "unknown"))
        elif status == "queued":
            message = db.add_message("Drezz Bot", "Download masuk antrean. Job: " + job["id"][:8], conversation_id)
            message["created_at"] = message["ts"]
            broadcast_conversation(conversation_id, {"type": "message", "message": message}, requester_id)
            log_event("DOWNLOAD_QUEUED", job["id"][:8])
        elif status == "downloading":
            broadcast_conversation(conversation_id, {"type": "download_progress", "job": {"id": job["id"], "status": status, "progress": job.get("progress", 0), "title": job.get("title", "Video")}}, requester_id)

    downloader = None
    if DownloadManager is not None:
        try:
            downloader = DownloadManager(data_dir, file_store, db, download_event)
        except Exception:
            app.logger.exception("Downloader initialization failed")
    app.extensions["download_manager"] = downloader

    def request_video_download(client, url, quality, conversation_id, recipient_id=None):
        if downloader is None:
            send_error(client, "downloader_unavailable", "Downloader belum tersedia pada build ini.")
            return
        try:
            job = downloader.submit(url=url, requester_id=client.user_id, requester_name=client.username, conversation_id=conversation_id, recipient_id=recipient_id, quality=quality)
            client.send({"type": "download_job", "job": job})
        except (ValueError, RuntimeError) as error:
            send_error(client, "download_rejected", str(error))

    def handle_download_command(client, text, conversation_id, recipient_id=None):
        parts = text.strip().split(None, 1)
        command = parts[0].lower()
        if command not in ("/download", "/downloadhd"):
            return False
        if len(parts) != 2:
            send_error(client, "download_usage", "Format: /download URL atau /downloadhd URL")
            return True
        request_video_download(client, parts[1].strip(), "hd" if command == "/downloadhd" else "standard", conversation_id, recipient_id)
        return True

    # BASIC ROUTES

    @app.get("/")
    def index():
        return Response(CHAT_HTML, mimetype="text/html")

    @app.get("/status")
    def status():
        return jsonify(
            ok=True,
            app="Drezz Local Server-Chat",
            status="online"
        )

    @app.get("/api/ping")
    def ping():
        return jsonify(
            ok=True,
            uptime_seconds=int(time.time() - started_at),
            online=hub.online_count()
        )

    @app.get("/api/dashboard")
    def dashboard():
        ip = get_lan_ip()
        port = request.environ.get("SERVER_PORT", "8080")

        return jsonify(
            ok=True,
            server={
                "name": "Drezz Local Server-Chat",
                "status": "online",
                "uptime_seconds": int(time.time() - started_at),
                "started_at": int(started_at),
                "host": ip,
                "port": port
            },
            network={
                "ip": ip,
                "join_url": "http://%s:%s" % (ip, port)
            },
            clients=hub.stats(),
            database=get_stats(),
            storage=get_storage()
        )

    # TERMINAL

    @app.get("/api/terminal")
    def terminal():
        with terminal_lock:
            logs = list(terminal_logs)

        return jsonify(
            ok=True,
            count=len(logs),
            logs=logs
        )

    @app.post("/api/admin/command")
    def admin_command():
        remote = request.remote_addr or ""

        if remote not in ("127.0.0.1", "::1"):
            return jsonify(
                ok=False,
                message="Akses admin ditolak."
            ), 403

        if admin is None:
            return jsonify(
                ok=False,
                message="Modul admin_commands.py belum tersedia."
            ), 503

        data = request.get_json(silent=True) or {}
        command = data.get("command", "")

        if not isinstance(command, str):
            return jsonify(
                ok=False,
                message="Command tidak valid."
            ), 400

        result = admin.execute(command)

        return jsonify(result), 200 if result["ok"] else 400

    # QR INFORMATION

    @app.get("/api/qr-info")
    def qr_info():
        ip = get_lan_ip()
        port = request.environ.get("SERVER_PORT", "8080")
        url = "http://%s:%s" % (ip, port)

        return jsonify(
            ok=True,
            url=url,
            websocket="ws://%s:%s/ws" % (ip, port)
        )

    # OFFLINE QR IMAGE

    @app.get("/api/qr.png")
    def qr_image():
        ip = get_lan_ip()
        port = request.environ.get("SERVER_PORT", "8080")
        url = "http://%s:%s" % (ip, port)

        output = io.BytesIO()

        qr = segno.make(url)
        qr.save(
            output,
            kind="png",
            scale=6,
            border=2
        )

        output.seek(0)

        return Response(
            output.getvalue(),
            mimetype="image/png",
            headers={
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff"
            }
        )

    # USERS

    @app.get("/api/users")
    def api_users():
        return jsonify(
            ok=True,
            users=get_users()
        )

    # FILE HISTORY

    @app.get("/api/files")
    def file_history():
        user_id = request_user_id()

        if not user_id:
            return jsonify(
                ok=False,
                error="Sesi tidak valid."
            ), 401

        return jsonify(
            ok=True,
            files=db.file_history(
                user_id=user_id
            )
        )

    # FILE UPLOAD

    @app.post("/api/files")
    def upload_file():
        token = request.form.get("session_token")
        sender_id = resolve_session(token)

        if not sender_id:
            return jsonify(
                ok=False,
                error="Sesi tidak valid. Hubungkan ulang."
            ), 401

        sender = db.get_user(sender_id)

        if not sender:
            return jsonify(
                ok=False,
                error="Pengguna tidak ditemukan."
            ), 401

        recipient_id = request.form.get("recipient_id", "")

        if recipient_id == "global":
            conversation_id = "global"
        else:
            if not db.get_user(recipient_id):
                return jsonify(
                    ok=False,
                    error="Penerima tidak ditemukan."
                ), 404

            conversation_id = db.get_or_create_conversation(
                sender_id,
                recipient_id
            )

            if not conversation_id:
                return jsonify(
                    ok=False,
                    error="Percakapan tidak valid."
                ), 400

        uploaded = request.files.get("file")

        if uploaded is None:
            return jsonify(
                ok=False,
                error="File tidak ditemukan."
            ), 400

        metadata = None

        try:
            metadata = file_store.save(uploaded)
            path = file_store.get_path(metadata["id"])

            if not path:
                raise RuntimeError("File tidak tersimpan.")

            saved = db.add_file(
                file_id=metadata["id"],
                sender=sender["username"],
                name=metadata["name"],
                stored_name=os.path.basename(path),
                size=metadata["size"],
                uploaded_at=metadata["uploaded_at"],
                conversation_id=conversation_id,
                sender_id=sender_id,
                recipient_id=recipient_id
            )

            log_event(
                "FILE_UPLOAD",
                "%s mengirim %s" % (
                    sender["username"],
                    metadata["name"]
                )
            )

            payload = {
                "type": "file",
                "file": saved
            }

            if conversation_id == "global":
                hub.broadcast(payload)
            else:
                hub.send_to_user(sender_id, payload)
                hub.send_to_user(recipient_id, payload)

            return jsonify(
                ok=True,
                file=saved,
                download_url="/api/files/" + saved["id"]
            ), 201

        except ValueError as error:
            if metadata:
                file_store.delete(metadata["id"])

            return jsonify(
                ok=False,
                error=str(error)
            ), 400

        except OSError:
            if metadata:
                file_store.delete(metadata["id"])

            return jsonify(
                ok=False,
                error="Penyimpanan HP tidak tersedia."
            ), 507

        except Exception:
            if metadata:
                file_store.delete(metadata["id"])

            app.logger.exception("Upload error")

            return jsonify(
                ok=False,
                error="Upload gagal."
            ), 500

    # AUTHENTICATED FILE DOWNLOAD

    @app.get("/api/files/<file_id>")
    def download_file(file_id):
        user_id = request_user_id()

        if not user_id:
            return jsonify(
                ok=False,
                error="Sesi tidak valid."
            ), 401

        if not db.file_allowed(file_id, user_id):
            return jsonify(
                ok=False,
                error="File tidak ditemukan atau akses ditolak."
            ), 404

        metadata = db.get_file(file_id)

        if not metadata:
            return jsonify(
                ok=False,
                error="File tidak ditemukan."
            ), 404

        path = file_store.get_path(file_id)

        if not path:
            return jsonify(
                ok=False,
                error="Data file tidak tersedia."
            ), 404

        return send_file(
            path,
            mimetype="application/octet-stream",
            as_attachment=True,
            download_name=metadata["name"]
        )

    # WEBSOCKET CHAT

    @sock.route("/ws")
    def websocket_chat(ws):
        client_ip = request.remote_addr or "unknown"
        client = Client(ws, address=client_ip)

        log_event("CONNECTION", client_ip)

        try:
            while True:
                raw = ws.receive()

                if raw is None:
                    break

                data = parse_json(raw)

                if data is None:
                    continue

                kind = data.get("type")

                # JOIN

                if client.username is None:
                    if kind != "join":
                        send_error(
                            client,
                            "not_joined",
                            "Silakan masuk terlebih dahulu."
                        )
                        continue

                    username = validate_username(
                        data.get("username")
                    )

                    if username is None:
                        send_error(
                            client,
                            "invalid_username",
                            "Nama harus 2-24 karakter."
                        )
                        continue

                    same_ip = any(
                        user.get("address") == client_ip
                        for user in hub.online_users()
                    )

                    if same_ip:
                        send_error(
                            client,
                            "ip_account_limit",
                            "Satu IP hanya boleh menggunakan satu akun aktif."
                        )
                        continue

                    user = db.register_user(
                        username,
                        client_ip
                    )

                    if db.is_banned(user["user_id"]):
                        send_error(
                            client,
                            "banned",
                            "Akun ini diblokir oleh pemilik server."
                        )
                        break

                    if not hub.claim(
                        client,
                        user["username"],
                        user["user_id"]
                    ):
                        send_error(
                            client,
                            "username_taken",
                            "Akun sedang digunakan."
                        )
                        continue

                    token = make_session_token(user["user_id"])

                    client.send({
                        "type": "joined",
                        "username": user["username"],
                        "user_id": user["user_id"],
                        "session_token": token
                    })

                    log_event(
                        "USER_JOIN",
                        user["username"] + " bergabung."
                    )

                    send_users()
                    messages, more = db.history(limit=HISTORY_LIMIT)
                    client.send({
                        "type": "history",
                        "conversation_id": "global",
                        "messages": messages,
                        "has_more": more
                    })
                    continue

                # OPEN PINNED GLOBAL CHAT
                if kind == "open_global":
                    messages, more = db.history(limit=HISTORY_LIMIT)
                    client.send({"type": "history", "conversation_id": "global", "messages": messages, "has_more": more})
                    continue

                # GLOBAL CHAT MESSAGE
                if kind == "global_message":
                    text = data.get("text")
                    if not isinstance(text, str):
                        continue
                    text = text.strip()
                    if not text:
                        continue
                    if len(text) > MAX_TEXT:
                        send_error(client, "message_too_long", "Pesan maksimal 2000 karakter.")
                        continue
                    if handle_download_command(client, text, "global"):
                        continue
                    message = db.add_message(client.username, text, "global")
                    message.update({"sender_id": client.user_id, "created_at": message["ts"]})
                    hub.broadcast({"type": "message", "message": message})
                    log_event("GLOBAL_MESSAGE", client.username)
                    continue

                # USER LIST

                if kind == "get_users":
                    client.send({
                        "type": "users",
                        "users": get_users()
                    })
                    continue

                # CONVERSATION LIST

                if kind == "get_conversations":
                    conversations = db.user_conversations(
                        client.user_id
                    )

                    client.send({
                        "type": "conversations",
                        "conversations": conversations
                    })
                    continue

                # OPEN PRIVATE CHAT

                if kind == "open_conversation":
                    recipient_id = data.get("user_id")

                    if not isinstance(recipient_id, str):
                        continue

                    if not db.get_user(recipient_id):
                        send_error(
                            client,
                            "user_not_found",
                            "Pengguna tidak ditemukan."
                        )
                        continue

                    conversation_id = db.get_or_create_conversation(
                        client.user_id,
                        recipient_id
                    )

                    if not conversation_id:
                        send_error(
                            client,
                            "conversation_invalid",
                            "Percakapan tidak valid."
                        )
                        continue

                    send_private_history(
                        client,
                        conversation_id
                    )
                    continue

                # PRIVATE MESSAGE

                if kind == "private_message":
                    text = data.get("text")

                    if not isinstance(text, str):
                        continue

                    text = text.strip()

                    if not text:
                        continue

                    if len(text) > MAX_TEXT:
                        send_error(
                            client,
                            "message_too_long",
                            "Pesan maksimal 2000 karakter."
                        )
                        continue

                    recipient_id = data.get("recipient_id")

                    if not isinstance(recipient_id, str):
                        continue

                    if not db.get_user(recipient_id):
                        send_error(
                            client,
                            "user_not_found",
                            "Penerima tidak ditemukan."
                        )
                        continue

                    conversation_id = db.get_or_create_conversation(
                        client.user_id,
                        recipient_id
                    )

                    if not conversation_id:
                        continue

                    if handle_download_command(client, text, conversation_id, recipient_id):
                        continue

                    message = db.add_message(
                        client.username,
                        text,
                        conversation_id
                    )

                    message.update({
                        "sender_id": client.user_id,
                        "recipient_id": recipient_id,
                        "created_at": message["ts"]
                    })

                    payload = {
                        "type": "message",
                        "message": message
                    }

                    hub.send_to_user(client.user_id, payload)
                    hub.send_to_user(recipient_id, payload)

                    log_event(
                        "PRIVATE_MESSAGE",
                        "%s mengirim pesan pribadi." % client.username
                    )
                    continue

                if kind == "ping":
                    client.send({"type": "pong"})

        except ConnectionClosed:
            pass

        except Exception:
            app.logger.exception("WebSocket error")

        finally:
            username = client.username
            user_id = client.user_id

            hub.release(client)

            if user_id:
                with session_lock:
                    expired = [
                        token
                        for token, owner in session_tokens.items()
                        if owner == user_id
                    ]

                    for token in expired:
                        session_tokens.pop(token, None)

            if username:
                log_event(
                    "USER_LEAVE",
                    username + " terputus."
                )
                send_users()

    return app
