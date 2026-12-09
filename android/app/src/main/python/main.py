import logging
import threading

from werkzeug.serving import make_server

from server import create_app

logging.getLogger("werkzeug").setLevel(logging.WARNING)

_httpd = None
_thread = None


def start_server(port, data_dir):
    """Dipanggil dari Java. Mengembalikan 'started' atau 'already-running'."""
    global _httpd, _thread
    if _httpd is not None:
        return "already-running"
    app = create_app(data_dir)
    httpd = make_server("0.0.0.0", int(port), app, threaded=True)
    thread = threading.Thread(target=httpd.serve_forever, name="http-server", daemon=True)
    thread.start()
    _httpd, _thread = httpd, thread
    return "started"


def stop_server():
    global _httpd, _thread
    if _httpd is None:
        return
    _httpd.shutdown()
    _httpd.server_close()
    if _thread is not None:
        _thread.join(timeout=3)
    _httpd = None
    _thread = None


def is_running():
    return _httpd is not None
