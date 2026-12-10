import logging
import threading
import time

from werkzeug.serving import make_server

from server import create_app

logging.getLogger("werkzeug").setLevel(logging.WARNING)

_lock = threading.RLock()

_httpd = None
_thread = None
_app = None
_started_at = None


def start_server(port, data_dir):
    global _httpd, _thread, _app, _started_at

    with _lock:
        if _httpd is not None:
            if _thread is not None and _thread.is_alive():
                return "already-running"

            _cleanup_locked()

        port = int(port)

        if not 1 <= port <= 65535:
            raise ValueError("Port tidak valid")

        if not data_dir:
            raise ValueError("Data directory kosong")

        httpd = None

        try:
            app = create_app(data_dir)

            httpd = make_server(
                "0.0.0.0",
                port,
                app,
                threaded=True
            )

            thread = threading.Thread(
                target=httpd.serve_forever,
                name="drezz-http-server",
                daemon=True
            )

            thread.start()

            _httpd = httpd
            _thread = thread
            _app = app
            _started_at = time.time()

            return "started"

        except Exception:
            if httpd is not None:
                try:
                    httpd.server_close()
                except Exception:
                    pass

            _cleanup_locked()
            raise


def _cleanup_locked():
    global _httpd, _thread, _app, _started_at

    _httpd = None
    _thread = None
    _app = None
    _started_at = None


def stop_server():
    global _httpd, _thread, _app, _started_at

    with _lock:
        httpd = _httpd
        thread = _thread
        app = _app

        if httpd is None:
            return "already-stopped"

        try:
            httpd.shutdown()
        finally:
            try:
                hub = (
                    app.extensions.get("chat_hub")
                    if app is not None
                    else None
                )

                if hub is not None:
                    hub.close_all()

            except Exception:
                logging.exception("Gagal menutup koneksi chat")

            try:
                httpd.server_close()
            except Exception:
                logging.exception("Gagal menutup HTTP server")

            if thread is not None and thread.is_alive():
                thread.join(timeout=3)

            _cleanup_locked()

        return "stopped"


def is_running():
    with _lock:
        return (
            _httpd is not None
            and _thread is not None
            and _thread.is_alive()
        )


def get_uptime():
    with _lock:
        if not is_running() or _started_at is None:
            return 0

        return max(0, int(time.time() - _started_at))
