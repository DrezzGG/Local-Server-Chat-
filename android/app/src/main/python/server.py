import json
import threading
import time

from flask import Flask, Response, jsonify, request
from flask_sock import Sock
from simple_websocket import ConnectionClosed

from chat_db import ChatDB
from chat_hub import MAX_TEXT, ChatHub, Client, validate_username
from chat_ui import CHAT_HTML

# Halaman tes lama (Tahap 2), dipertahankan di /status
HTML = """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Drezz Local Server-Chat</title>
<style>
  :root { color-scheme: light dark; }
  body { font-family: sans-serif; max-width: 480px; margin: 2rem auto; padding: 0 1rem; }
  pre { padding: .75rem; border-radius: 8px; background: rgba(128,128,128,.15); overflow-x: auto; }
</style>
</head>
<body>
  <h2>Drezz Local Server-Chat</h2>
  <p>Server Flask jalan di HP host.</p>
  <pre id="out">memuat...</pre>
<script>
fetch('/api/ping')
  .then(r => r.json())
  .then(d => { document.getElementById('out').textContent = JSON.stringify(d, null, 2); })
  .catch(e => { document.getElementById('out').textContent = 'gagal: ' + e; });
</script>
</body>
</html>
"""

HISTORY_FIRST_LOAD = 50
HISTORY_RESYNC_PAGE = 200


def _parse(raw):
    """Frame teks JSON -> dict, selain itu None."""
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
    # Ping tiap 25 detik: menjaga koneksi lewat router/hotspot dan
    # membuang koneksi mati dari daftar online.
    app.config["SOCK_SERVER_OPTIONS"] = {"ping_interval": 25}

    sock = Sock(app)
    db = ChatDB(data_dir)
    hub = ChatHub()
    app.extensions["chat_hub"] = hub  # dipakai main.stop_server()
    # Simpan + broadcast satu per satu, supaya urutan kirim ke klien selalu
    # sama dengan urutan id. Tanpa ini, id lebih besar bisa sampai lebih dulu,
    # dan resync (last_id) setelah putus bisa melewatkan id yang lebih kecil.
    publish_lock = threading.Lock()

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
            uptime_seconds=int(time.time() - app.config["STARTED_AT"]),
            data_dir=app.config["DATA_DIR"],
        )

    @app.get("/api/history")
    def api_history():
        before = request.args.get("before", type=int)
        limit = request.args.get("limit", default=HISTORY_FIRST_LOAD, type=int)
        messages, has_more = db.history(before=before, limit=limit)
        return jsonify(messages=messages, has_more=has_more)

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
                        client.send({"type": "error", "code": "not_joined",
                                     "message": "Kirim join dulu."})
                        continue
                    name = validate_username(data.get("username"))
                    if name is None:
                        client.send({"type": "error", "code": "invalid_username",
                                     "message": "Username harus 2-24 karakter."})
                        continue
                    last_id = _to_int(data.get("last_id"), 0)
                    # Kunci klien selama daftar + kirim riwayat, supaya broadcast
                    # yang masuk di antaranya menunggu dan urutan tetap benar.
                    with client.lock:
                        if not hub.claim(client, name):
                            client.send({"type": "error", "code": "username_taken",
                                         "message": "Username sedang dipakai."})
                            continue
                        client.send({"type": "joined", "username": name})
                        if 0 < last_id <= db.max_id():
                            # Sinkron ulang: kirim SEMUA pesan setelah last_id,
                            # per halaman, dari yang paling lama.
                            cursor = last_id
                            while True:
                                messages, more = db.since(cursor, HISTORY_RESYNC_PAGE)
                                client.send({"type": "history", "mode": "after",
                                             "messages": messages, "has_more": more})
                                if not messages or not more:
                                    break
                                cursor = messages[-1]["id"]
                        else:
                            # Klien baru, atau last_id > id terbaru (database
                            # direset): kirim pesan terbaru dari nol.
                            messages, more = db.history(limit=HISTORY_FIRST_LOAD)
                            client.send({"type": "history", "mode": "latest",
                                         "messages": messages, "has_more": more})

                elif kind == "message":
                    text = data.get("text")
                    if not isinstance(text, str):
                        continue
                    text = text.strip()
                    if not text:
                        continue
                    if len(text) > MAX_TEXT:
                        client.send({"type": "error", "code": "message_too_long",
                                     "message": "Pesan maksimal %d karakter." % MAX_TEXT})
                        continue
                    with publish_lock:
                        msg = db.add_message(client.username, text)
                        hub.broadcast({"type": "message", "message": msg})

                elif kind == "ping":
                    client.send({"type": "pong"})
        except ConnectionClosed:
            pass
        except Exception:
            app.logger.exception("websocket error")
        finally:
            hub.release(client)

    return app
