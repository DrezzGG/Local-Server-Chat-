import logging
import threading

from werkzeug.serving import make_server

from server import create_app

logging.getLogger("werkzeug").setLevel(logging.WARNING)

_httpd = None
_thread = None
_app = None


def start_server(port, data_dir):
    """Dipanggil dari Java. Mengembalikan 'started' atau 'already-running'."""
    global _httpd, _thread, _app
    if _httpd is not None:
        return "already-running"
    app = create_app(data_dir)
    httpd = make_server("0.0.0.0", int(port), app, threaded=True)
    thread = threading.Thread(target=httpd.serve_forever, name="http-server", daemon=True)
    thread.start()
    _httpd, _thread, _app = httpd, thread, app
    return "started"


def stop_server():
    global _httpd, _thread, _app
    if _httpd is None:
        return
    _httpd.shutdown()
    # Tutup semua koneksi WebSocket; kalau tidak, klien lama tetap
    # tersambung ke hub lama setelah server di-restart.
    try:
        hub = _app.extensions.get("chat_hub") if _app is not None else None
        if hub is not None:
            hub.close_all()
    except Exception:
        pass
    _httpd.server_close()
    if _thread is not None:
        _thread.join(timeout=3)
    _httpd = None
    _thread = None
    _app = None


def is_running():
    return _httpd is not None
