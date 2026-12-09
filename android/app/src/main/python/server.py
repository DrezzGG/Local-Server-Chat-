import time

from flask import Flask, jsonify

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


def create_app(data_dir):
    app = Flask(__name__)
    app.config["STARTED_AT"] = time.time()
    app.config["DATA_DIR"] = data_dir

    @app.get("/")
    def index():
        return HTML

    @app.get("/api/ping")
    def ping():
        return jsonify(
            ok=True,
            app="Drezz Local Server-Chat",
            uptime_seconds=int(time.time() - app.config["STARTED_AT"]),
            data_dir=app.config["DATA_DIR"],
        )

    return app
