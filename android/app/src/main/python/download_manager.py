"""Queued, bounded downloader for user-authorized public video URLs.

Only public, non-DRM media is supported. No cookies, credentials, or
access-control bypasses are used. yt-dlp is optional at runtime.
"""
import os
import queue
import re
import shutil
import threading
import time
import uuid
from urllib.parse import urlparse

MAX_DOWNLOAD_BYTES = 500 * 1024 * 1024
ALLOWED_HOSTS = {
    "youtube.com", "www.youtube.com", "m.youtube.com",
    "youtu.be", "www.youtu.be",
    "tiktok.com", "www.tiktok.com", "m.tiktok.com",
    "vm.tiktok.com", "vt.tiktok.com"
}
JOB_ID_RE = re.compile(r"^[a-f0-9]{32}$")


def validate_video_url(value):
    if not isinstance(value, str) or len(value) > 2048:
        return False
    try:
        parsed = urlparse(value.strip())
        host = (parsed.hostname or "").lower()
        return (
            parsed.scheme == "https"
            and host in ALLOWED_HOSTS
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
        )
    except ValueError:
        return False


class DownloadManager:
    def __init__(self, data_dir, file_store, db, on_event, max_queue=8):
        self.data_dir = os.path.abspath(data_dir)
        self.temp_dir = os.path.join(self.data_dir, "download_tmp")
        os.makedirs(self.temp_dir, exist_ok=True)
        self.file_store = file_store
        self.db = db
        self.on_event = on_event
        self._queue = queue.Queue(maxsize=max_queue)
        self._lock = threading.RLock()
        self._jobs = {}
        self._closed = False
        self._worker = threading.Thread(
            target=self._run, name="drezz-download-worker", daemon=True
        )
        self._worker.start()

    def submit(self, url, requester_id, requester_name, conversation_id, recipient_id=None, quality="standard"):
        if not validate_video_url(url):
            raise ValueError("Gunakan URL HTTPS publik YouTube/TikTok yang valid.")
        job_id = uuid.uuid4().hex
        job = {
            "id": job_id, "status": "queued", "progress": 0,
            "title": "Video", "error": "", "created_at": time.time(),
            "requester_id": requester_id, "requester_name": requester_name,
            "conversation_id": conversation_id, "recipient_id": recipient_id or requester_id,
            "quality": quality, "file": None
        }
        with self._lock:
            if self._closed:
                raise RuntimeError("Downloader sedang dimatikan.")
            self._jobs[job_id] = job
        try:
            self._queue.put_nowait((job_id, url))
        except queue.Full:
            with self._lock:
                self._jobs.pop(job_id, None)
            raise ValueError("Antrean download penuh. Coba lagi nanti.")
        self._emit(job, "Download masuk antrean.")
        return self.public_job(job)

    @staticmethod
    def public_job(job):
        return {k: job[k] for k in (
            "id", "status", "progress", "title", "error", "created_at"
        )}

    def get(self, job_id):
        if not isinstance(job_id, str) or not JOB_ID_RE.fullmatch(job_id):
            return None
        with self._lock:
            job = self._jobs.get(job_id)
            return self.public_job(job) if job else None

    def _emit(self, job, message):
        try:
            self.on_event(dict(job), message)
        except Exception:
            pass

    def _update(self, job_id, **changes):
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return None
            job.update(changes)
            snapshot = dict(job)
        self._emit(snapshot, changes.get("status", "progress"))
        return snapshot

    def _run(self):
        while True:
            item = self._queue.get()
            if item is None:
                self._queue.task_done()
                break
            job_id, url = item
            try:
                self._download(job_id, url)
            except Exception as exc:
                snapshot = self._update(
                    job_id, status="failed", error=str(exc)[:240]
                )
                if snapshot:
                    self._emit(snapshot, "Download gagal.")
            finally:
                self._queue.task_done()

    def _download(self, job_id, url):
        try:
            import yt_dlp
        except ImportError:
            raise RuntimeError(
                "Komponen yt-dlp belum tersedia pada build ini."
            )

        with self._lock:
            job = dict(self._jobs[job_id])
        requester_id = job["requester_id"]
        conversation_id = job["conversation_id"]
        output_template = os.path.join(
            self.temp_dir, job_id + ".%(ext)s"
        )
        self._update(job_id, status="downloading", progress=0)

        def progress_hook(data):
            status = data.get("status")
            if status == "downloading":
                total = data.get("total_bytes") or data.get("total_bytes_estimate")
                downloaded = data.get("downloaded_bytes", 0)
                percent = min(99, int(downloaded * 100 / total)) if total else 0
                self._update(
                    job_id, progress=percent,
                    title=str(data.get("filename") or "Video")[-100:]
                )

        options = {
            "format": ("best[ext=mp4]/best[ext=webm]/best" if job.get("quality") == "hd" else "best[height<=720][ext=mp4]/best[height<=720][ext=webm]/best[height<=720]/best[ext=mp4]/best[ext=webm]/best"),
            "outtmpl": output_template,
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "max_filesize": MAX_DOWNLOAD_BYTES,
            "socket_timeout": 20,
            "retries": 2,
            "fragment_retries": 2,
            "progress_hooks": [progress_hook],
            "overwrites": False,
            "restrictfilenames": True,
            "cachedir": False
        }
        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                info = ydl.extract_info(url, download=True)
                title = str(info.get("title") or "video")[:120]
                extension = str(info.get("ext") or "mp4").lower()
                if extension not in ("mp4", "webm", "mov", "m4v"):
                    extension = "mp4"
            candidates = [
                os.path.join(self.temp_dir, name)
                for name in os.listdir(self.temp_dir)
                if name.startswith(job_id + ".")
            ]
            candidates = [p for p in candidates if os.path.isfile(p)]
            if not candidates:
                raise RuntimeError("Hasil video tidak ditemukan.")
            source = max(candidates, key=os.path.getsize)
            size = os.path.getsize(source)
            if size <= 0 or size > MAX_DOWNLOAD_BYTES:
                raise RuntimeError("Ukuran video tidak diizinkan.")
            actual_extension = os.path.splitext(source)[1].lower().lstrip(".")
            if actual_extension not in ("mp4", "webm", "mov", "m4v"):
                raise RuntimeError("Format video hasil download tidak didukung.")
            safe_title = re.sub(r"[^A-Za-z0-9 _.-]", "_", title).strip(" ._")[:90] or "video"
            class Upload:
                def __init__(self, path, filename):
                    self.filename = filename
                    self.stream = open(path, "rb")
            upload = Upload(source, safe_title + "." + actual_extension)
            try:
                metadata = self.file_store.save(upload)
            finally:
                upload.stream.close()
            path = self.file_store.get_path(metadata["id"])
            saved = self.db.add_file(
                file_id=metadata["id"], sender="Drezz Bot",
                name=metadata["name"], stored_name=metadata["stored_name"],
                size=metadata["size"], uploaded_at=metadata["uploaded_at"],
                conversation_id=conversation_id,
                sender_id=requester_id, recipient_id=job["recipient_id"]
            )
            self._update(
                job_id, status="completed", progress=100,
                title=title, file=saved, error=""
            )
        finally:
            for name in os.listdir(self.temp_dir):
                if name.startswith(job_id + "."):
                    try:
                        os.remove(os.path.join(self.temp_dir, name))
                    except OSError:
                        pass

    def close(self):
        with self._lock:
            if self._closed:
                return
            self._closed = True
        # Cancel pending jobs on server shutdown; the active job is allowed
        # to finish, then the sentinel terminates the daemon worker.
        while True:
            try:
                self._queue.get_nowait()
                self._queue.task_done()
            except queue.Empty:
                break
        try:
            self._queue.put_nowait(None)
        except queue.Full:
            pass
