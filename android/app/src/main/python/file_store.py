
"""Safe file storage for Drezz Local Server-Chat."""

import os
import re
import uuid
import time
import threading

from werkzeug.utils import secure_filename


CHUNK_SIZE = 256 * 1024
FILE_ID_RE = re.compile(r"^[a-f0-9]{32}$")


class FileStore:
    def __init__(self, data_dir, max_file_size=None):
        self.data_dir = os.path.abspath(
            os.path.join(data_dir, "uploads")
        )
        os.makedirs(self.data_dir, exist_ok=True)

        self._lock = threading.RLock()

        if max_file_size is not None:
            max_file_size = int(max_file_size)
            if max_file_size < 1:
                max_file_size = None

        self.max_file_size = max_file_size

    def set_limit_mb(self, megabytes):
        megabytes = int(megabytes)

        if megabytes < 0 or megabytes > 1048576:
            raise ValueError("Batas upload tidak valid.")

        with self._lock:
            self.max_file_size = (
                None if megabytes == 0
                else megabytes * 1024 * 1024
            )

    def get_limit(self):
        with self._lock:
            return self.max_file_size

    def save(self, uploaded_file):
        if uploaded_file is None:
            raise ValueError("File tidak ditemukan.")

        original_name = secure_filename(
            uploaded_file.filename or "file"
        )

        if not original_name:
            original_name = "file"

        file_id = uuid.uuid4().hex
        destination = os.path.join(
            self.data_dir,
            file_id
        )

        total = 0

        try:
            with open(destination, "xb") as output:
                while True:
                    chunk = uploaded_file.stream.read(CHUNK_SIZE)

                    if not chunk:
                        break

                    total += len(chunk)

                    # Periksa limit terbaru untuk setiap bagian.
                    limit = self.get_limit()

                    if limit is not None and total > limit:
                        raise ValueError(
                            "File melebihi batas upload."
                        )

                    output.write(chunk)

            if total == 0:
                raise ValueError(
                    "File kosong tidak dapat diunggah."
                )

            return {
                "id": file_id,
                "name": original_name,
                "stored_name": file_id,
                "size": total,
                "uploaded_at": time.time()
            }

        except Exception:
            try:
                if os.path.exists(destination):
                    os.remove(destination)
            except OSError:
                pass

            raise

    @staticmethod
    def _valid_id(file_id):
        return bool(
            isinstance(file_id, str)
            and FILE_ID_RE.fullmatch(file_id)
        )

    def get_path(self, file_id):
        if not self._valid_id(file_id):
            return None

        path = os.path.join(
            self.data_dir,
            file_id
        )

        with self._lock:
            if os.path.isfile(path):
                return path

        return None

    def get_file_size(self, file_id):
        path = self.get_path(file_id)

        if not path:
            return None

        try:
            return os.path.getsize(path)
        except OSError:
            return None

    def get_size(self):
        total = 0

        with self._lock:
            try:
                for name in os.listdir(self.data_dir):
                    path = os.path.join(
                        self.data_dir,
                        name
                    )

                    if os.path.isfile(path):
                        total += os.path.getsize(path)

            except OSError:
                pass

        return total

    def get_storage_info(self):
        return {
            "files_bytes": self.get_size(),
            "limit_bytes": self.get_limit()
        }

    def delete(self, file_id):
        path = self.get_path(file_id)

        if not path:
            return False

        try:
            with self._lock:
                if not os.path.isfile(path):
                    return False

                os.remove(path)

            return True

        except OSError:
            return False
