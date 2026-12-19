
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
        app = None

        try:
            app = create_app(data_dir)

            httpd = make_server(
                "0.0.0.0",
                port,
                app,
                threaded=True
            )

            # Menghubungkan command /stop ke server utama.
            app.extensions["server_stop_callback"] = stop_server

            thread = threading.Thread(
                target=httpd.serve_forever,
                name="drezz-http-server",
                daemon=True
            )

            _httpd = httpd
            _thread = thread
            _app = app
            _started_at = time.time()

            thread.start()

            return "started"

        except Exception:
            if app is not None:
                admin = app.extensions.get("admin_commands")
                if admin is not None:
                    try:
                        admin.close()
                    except Exception:
                        logging.exception("Gagal menutup admin")

                hub = app.extensions.get("chat_hub")
                if hub is not None:
                    try:
                        hub.close_all()
                    except Exception:
                        logging.exception("Gagal menutup chat")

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
            # Stop accepting queued downloads when the host stops.
            if app is not None:
                downloader = app.extensions.get("download_manager")
                if downloader is not None:
                    try:
                        downloader.close()
                    except Exception:
                        logging.exception("Gagal menutup downloader")

            # Batalkan timer admin jika server dihentikan manual.
            if app is not None:
                admin = app.extensions.get("admin_commands")
                if admin is not None:
                    try:
                        admin.close()
                    except Exception:
                        logging.exception("Gagal menutup admin")

            httpd.shutdown()

        finally:
            if app is not None:
                hub = app.extensions.get("chat_hub")

                if hub is not None:
                    try:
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
