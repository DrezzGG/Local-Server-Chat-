"""Drezz Local Server-Chat backend."""

import json
import os
import shutil
import socket
import threading
import time
from collections import deque

from flask import Flask, Response, jsonify, request, send_file
from flask_sock import Sock
from simple_websocket import ConnectionClosed

from chat_db import ChatDB
from chat_hub import MAX_TEXT, ChatHub, Client, validate_username
from chat_ui import CHAT_HTML
from file_store import FileStore


HISTORY_FIRST_LOAD = 50
HISTORY_RESYNC_PAGE = 200
TERMINAL_MAX_LINES = 150


def _parse(raw):
    if not isinstance(raw, str):
        return None

    try:
        obj = json.loads(raw)
    except (ValueError, TypeError):
        return None

    return obj if isinstance(obj, dict) else None


def _to_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _format_bytes(value):
    value = max(0, int(value))
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(value)

    for unit in units:
        if size < 1024 or unit == units[-1]:
            return {
                "value": round(size, 2),
                "unit": unit,
                "text": "%.2f %s" % (size, unit)
            }
        size /= 1024

    return {
        "value": round(size, 2),
        "unit": "TB",
        "text": "%.2f TB" % size
    }


def _get_lan_ip():
    """Mencari alamat IPv4 lokal untuk koneksi perangkat lain."""
    sock = None

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]

        if ip and not ip.startswith("127."):
            return ip
    except OSError:
        pass
    finally:
        if sock:
            sock.close()

    # Fallback jika pemilihan rute utama gagal.
    try:
        hostname = socket.gethostname()
        addresses = socket.getaddrinfo(
            hostname,
            None,
            socket.AF_INET
        )

        for item in addresses:
            ip = item[4][0]
            if not ip.startswith("127."):
                return ip
    except OSError:
        pass

    return "127.0.0.1"


def _get_request_port():
    return str(
        request.environ.get("SERVER_PORT") or
        request.host.rsplit(":", 1)[-1] or
        "8080"
    )


def _get_join_address():
    """Menggunakan IP LAN, bukan 127.0.0.1 dari WebView host."""
    remote = request.remote_addr or ""
    host = request.host.split(":", 1)[0]

    if remote and not remote.startswith("127.") and host not in (
        "127.0.0.1",
        "localhost"
    ):
        # Jika dashboard diakses dari perangkat lain,
        # pertahankan alamat host yang sedang digunakan.
        return host

    return _get_lan_ip()


def create_app(data_dir):
    app = Flask(__name__)

    started_at = time.time()
    data_dir = os.path.abspath(data_dir)

    os.makedirs(data_dir, exist_ok=True)

    app.config["STARTED_AT"] = started_at
    app.config["DATA_DIR"] = data_dir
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

    publish_lock = threading.Lock()
    terminal_lock = threading.Lock()
    terminal_logs = deque(maxlen=TERMINAL_MAX_LINES)

    def log_event(event, detail=""):
        entry = {
            "time": time.strftime(
                "%H:%M:%S",
                time.localtime()
            ),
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

    def get_database_stats():
        try:
            result = db.dashboard_stats()

            if isinstance(result, dict):
                return result
        except Exception:
            app.logger.exception("database stats error")

        return {
            "messages": 0,
            "files": 0,
            "file_bytes": 0,
            "database_bytes": 0
        }

    def get_storage_stats():
        try:
            usage = shutil.disk_usage(data_dir)

            return {
                "total": _format_bytes(usage.total),
                "used": _format_bytes(usage.used),
                "free": _format_bytes(usage.free),
                "used_percent": round(
                    (usage.used / usage.total) * 100,
                    2
                ) if usage.total else 0
            }
        except Exception:
            app.logger.exception("storage stats error")

            return {
                "total": _format_bytes(0),
                "used": _format_bytes(0),
                "free": _format_bytes(0),
                "used_percent": 0
            }

    @app.get("/")
    def index():
        return Response(
            CHAT_HTML,
            mimetype="text/html"
        )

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
            app="Drezz Local Server-Chat",
            uptime_seconds=int(time.time() - started_at),
            online=hub.online_count(),
            data_dir=data_dir
        )

    @app.get("/api/dashboard")
    def dashboard():
        database = get_database_stats()
        storage = get_storage_stats()

        lan_ip = _get_join_address()
        port = _get_request_port()
        join_url = "http://%s:%s" % (lan_ip, port)

        return jsonify(
            ok=True,
            server={
                "name": "Drezz Local Server-Chat",
                "status": "online",
                "uptime_seconds": int(time.time() - started_at),
                "started_at": int(started_at),
                "host": lan_ip,
                "port": port
            },
            network={
                "ip": lan_ip,
                "join_url": join_url
            },
            clients=hub.stats(),
            database=database,
            storage=storage
        )

    @app.get("/api/terminal")
    def terminal():
        with terminal_lock:
            entries = list(terminal_logs)

        return jsonify(
            ok=True,
            count=len(entries),
            logs=entries
        )

    @app.get("/api/qr-info")
    def qr_info():
        lan_ip = _get_join_address()
        port = _get_request_port()

        base_url = "http://%s:%s" % (lan_ip, port)

        return jsonify(
            ok=True,
            url=base_url,
            websocket="ws://%s:%s/ws" % (lan_ip, port)
        )

    @app.get("/api/history")
    def api_history():
        before = request.args.get("before", type=int)
        limit = request.args.get(
            "limit",
            default=HISTORY_FIRST_LOAD,
            type=int
        )

        messages, has_more = db.history(
            before=before,
            limit=limit
        )

        return jsonify(
            messages=messages,
            has_more=has_more
        )

    @app.get("/api/files")
    def api_file_history():
        limit = request.args.get(
            "limit",
            default=100,
            type=int
        )

        return jsonify(
            files=db.file_history(limit=limit)
        )

    @app.post("/api/files")
    def api_upload_file():
        uploaded = request.files.get("file")

        if uploaded is None:
            return jsonify(
                ok=False,
                error="File tidak ditemukan."
            ), 400

        sender = validate_username(
            request.form.get("sender", "")
        )

        if sender is None:
            return jsonify(
                ok=False,
                error="Username tidak valid."
            ), 400

        try:
            metadata = file_store.save(uploaded)
            stored_path = file_store.get_path(metadata["id"])

            if stored_path is None:
                raise RuntimeError("File gagal disimpan.")

            stored_name = os.path.basename(stored_path)

            try:
                saved = db.add_file(
                    file_id=metadata["id"],
                    sender=sender,
                    name=metadata["name"],
                    stored_name=stored_name,
                    size=metadata["size"],
                    uploaded_at=metadata["uploaded_at"]
                )
            except Exception:
                file_store.delete(metadata["id"])
                raise

            log_event(
                "FILE_UPLOAD",
                "%s mengirim %s (%s bytes)" % (
                    sender,
                    metadata["name"],
                    metadata["size"]
                )
            )

            hub.broadcast({
                "type": "file",
                "file": saved
            })

            return jsonify(
                ok=True,
                file=saved,
                download_url="/api/files/" + saved["id"]
            ), 201

        except ValueError as error:
            return jsonify(
                ok=False,
                error=str(error)
            ), 400

        except OSError:
            app.logger.exception("file storage error")

            return jsonify(
                ok=False,
                error="Penyimpanan HP penuh atau tidak bisa ditulis."
            ), 507

        except Exception:
            app.logger.exception("file upload error")

            return jsonify(
                ok=False,
                error="Upload gagal karena kesalahan server."
            ), 500

    @app.get("/api/files/<file_id>")
    def api_download_file(file_id):
        metadata = db.get_file(file_id)

        if metadata is None:
            return jsonify(
                ok=False,
                error="File tidak ditemukan."
            ), 404

        path = file_store.get_path(file_id)

        if path is None:
            return jsonify(
                ok=False,
                error="Data file tidak tersedia."
            ), 404

        log_event(
            "FILE_DOWNLOAD",
            metadata.get("name", file_id)
        )

        return send_file(
            path,
            mimetype="application/octet-stream",
            as_attachment=True,
            download_name=metadata["name"]
        )

    @sock.route("/ws")
    def ws_chat(ws):
        client_ip = request.remote_addr or "unknown"
        client = Client(ws, address=client_ip)

        log_event(
            "CONNECTION",
            "Koneksi WebSocket dari " + client_ip
        )

        try:
            while True:
                data = _parse(ws.receive())

                if data is None:
                    continue

                kind = data.get("type")

                if client.username is None:
                    if kind != "join":
                        client.send({
                            "type": "error",
                            "code": "not_joined",
                            "message": "Kirim join dulu."
                        })
                        continue

                    name = validate_username(
                        data.get("username")
                    )

                    if name is None:
                        client.send({
                            "type": "error",
                            "code": "invalid_username",
                            "message": "Username harus 2-24 karakter."
                        })
                        continue

                    last_id = _to_int(
                        data.get("last_id"),
                        0
                    )

                    with client.lock:
                        same_ip = any(
                            user.get("address") == client_ip
                            for user in hub.online_users()
                        )

                        if same_ip:
                            client.send({
                                "type": "error",
                                "code": "ip_account_limit",
                                "message": (
                                    "Satu alamat IP hanya boleh "
                                    "menggunakan satu akun aktif."
                                )
                            })
                            continue

                        if not hub.claim(client, name):
                            client.send({
                                "type": "error",
                                "code": "username_taken",
                                "message": "Username sedang dipakai."
                            })
                            continue

                        log_event(
                            "USER_JOIN",
                            "%s bergabung dari %s" % (
                                name,
                                client_ip
                            )
                        )

                        client.send({
                            "type": "joined",
                            "username": name
                        })

                        if 0 < last_id <= db.max_id():
                            cursor = last_id

                            while True:
                                messages, more = db.since(
                                    cursor,
                                    HISTORY_RESYNC_PAGE
                                )

                                client.send({
                                    "type": "history",
                                    "mode": "after",
                                    "messages": messages,
                                    "has_more": more
                                })

                                if not messages or not more:
                                    break

                                cursor = messages[-1]["id"]

                        else:
                            messages, more = db.history(
                                limit=HISTORY_FIRST_LOAD
                            )

                            client.send({
                                "type": "history",
                                "mode": "latest",
                                "messages": messages,
                                "has_more": more
                            })

                        hub.broadcast({
                            "type": "system",
                            "event": "user_join",
                            "username": name
                        })

                elif kind == "message":
                    message_text = data.get("text")

                    if not isinstance(message_text, str):
                        continue

                    message_text = message_text.strip()

                    if not message_text:
                        continue

                    if len(message_text) > MAX_TEXT:
                        client.send({
                            "type": "error",
                            "code": "message_too_long",
                            "message": (
                                "Pesan maksimal %d karakter." % MAX_TEXT
                            )
                        })
                        continue

                    with publish_lock:
                        msg = db.add_message(
                            client.username,
                            message_text
                        )

                        log_event(
                            "MESSAGE",
                            "%s mengirim pesan" % client.username
                        )

                        hub.broadcast({
                            "type": "message",
                            "message": msg
                        })

                elif kind == "ping":
                    client.send({
                        "type": "pong"
                    })

        except ConnectionClosed:
            pass

        except Exception:
            app.logger.exception("websocket error")

        finally:
            username = client.username
            hub.release(client)

            if username:
                log_event(
                    "USER_LEAVE",
                    "%s terputus" % username
                )

                hub.broadcast({
                    "type": "system",
                    "event": "user_leave",
                    "username": username
                })
            else:
                log_event(
                    "DISCONNECT",
                    "Koneksi %s terputus" % client_ip
                )

    return app
