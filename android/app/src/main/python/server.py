
import json
import os
import threading
import time

from flask import (
    Flask, Response, jsonify, request, send_file
)
from flask_sock import Sock
from simple_websocket import ConnectionClosed
from werkzeug.exceptions import RequestEntityTooLarge

from chat_db import ChatDB
from chat_hub import MAX_TEXT, ChatHub, Client, validate_username
from chat_ui import CHAT_HTML
from file_store import FileStore, MAX_FILE_SIZE


HTML = """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Drezz Local Server-Chat</title>
</head>
<body>
<h2>Drezz Local Server-Chat</h2>
<p>Server Flask berjalan.</p>
<pre id="out">Memuat...</pre>
<script>
fetch('/api/ping')
.then(r => r.json())
.then(d => {
    document.getElementById('out').textContent =
        JSON.stringify(d, null, 2);
})
.catch(e => {
    document.getElementById('out').textContent = String(e);
});
</script>
</body>
</html>
"""

HISTORY_FIRST_LOAD = 50
HISTORY_RESYNC_PAGE = 200


def _parse(raw):
    if not isinstance(raw, str):
        return None
    try:
        obj = json.loads(raw)
    except ValueError:
        return None
    return obj if isinstance(obj, dict) else None


def _to_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def create_app(data_dir):
    app = Flask(__name__)

    app.config["STARTED_AT"] = time.time()
    app.config["DATA_DIR"] = data_dir
    app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE + (1024 * 1024)
    app.config["SOCK_SERVER_OPTIONS"] = {"ping_interval": 25}

    sock = Sock(app)
    db = ChatDB(data_dir)
    file_store = FileStore(data_dir)
    hub = ChatHub()

    app.extensions["chat_hub"] = hub

    publish_lock = threading.Lock()

    @app.errorhandler(RequestEntityTooLarge)
    def file_too_large(error):
        return jsonify(
            ok=False,
            error="Ukuran file maksimal 25 MB."
        ), 413

    @app.get("/")
    def index():
        return Response(CHAT_HTML, mimetype="text/html")

    @app.get("/status")
    def status():
        return HTML

    @app.get("/api/ping")
    def ping():
        return jsonify(
            ok=True,
            app="Drezz Local Server-Chat",
            uptime_seconds=int(
                time.time() - app.config["STARTED_AT"]
            ),
            data_dir=app.config["DATA_DIR"],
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

    # Daftar file yang pernah diunggah.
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

    # Upload file.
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

            stored_path = file_store.get_path(
                metadata["id"]
            )

            if stored_path is None:
                raise RuntimeError(
                    "File gagal disimpan."
                )

            stored_name = os.path.basename(stored_path)

            try:
                saved = db.add_file(
                    file_id=metadata["id"],
                    sender=sender,
                    name=metadata["name"],
                    stored_name=stored_name,
                    size=metadata["size"],
                    uploaded_at=metadata["uploaded_at"],
                )
            except Exception:
                file_store.delete(metadata["id"])
                raise

            # Beritahu seluruh klien yang sedang online.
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

        except Exception:
            app.logger.exception("file upload error")
            return jsonify(
                ok=False,
                error="Upload gagal karena kesalahan server."
            ), 500

    # Download file berdasarkan ID, bukan nama/path dari pengguna.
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

        return send_file(
            path,
            mimetype="application/octet-stream",
            as_attachment=True,
            download_name=metadata["name"],
        )

    @sock.route("/ws")
    def ws_chat(ws):
        client = Client(ws)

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
                            "message": (
                                "Username harus 2-24 karakter."
                            )
                        })
                        continue

                    last_id = _to_int(
                        data.get("last_id"),
                        0
                    )

                    with client.lock:
                        if not hub.claim(client, name):
                            client.send({
                                "type": "error",
                                "code": "username_taken",
                                "message": (
                                    "Username sedang dipakai."
                                )
                            })
                            continue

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

                elif kind == "message":
                    text = data.get("text")

                    if not isinstance(text, str):
                        continue

                    text = text.strip()

                    if not text:
                        continue

                    if len(text) > MAX_TEXT:
                        client.send({
                            "type": "error",
                            "code": "message_too_long",
                            "message": (
                                "Pesan maksimal %d karakter."
                                % MAX_TEXT
                            )
                        })
                        continue

                    with publish_lock:
                        msg = db.add_message(
                            client.username,
                            text
                        )

                        hub.broadcast({
                            "type": "message",
                            "message": msg
                        })

                elif kind == "ping":
                    client.send({"type": "pong"})

        except ConnectionClosed:
            pass

        except Exception:
            app.logger.exception("websocket error")

        finally:
            hub.release(client)

    return app
