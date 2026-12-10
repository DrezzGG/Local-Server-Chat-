"""Safe file storage for Drezz Local Server-Chat."""

import os
import uuid
import threading
import time

from werkzeug.utils import secure_filename


CHUNK_SIZE = 256 * 1024


class FileStore:
    def __init__(self, data_dir, max_file_size=None):
        self.data_dir = os.path.abspath(
            os.path.join(data_dir, "uploads")
        )
        os.makedirs(self.data_dir, exist_ok=True)

        self._lock = threading.RLock()
        self.max_file_size = max_file_size

    def set_limit_mb(self, megabytes):
        megabytes = int(megabytes)

        with self._lock:
            self.max_file_size = (
                None if megabytes == 0
                else megabytes * 1024 * 1024
            )

    def get_limit(self):
        with self._lock:
            return self.max_file_size

    def save(self, uploaded_file):
        original_name = secure_filename(
            uploaded_file.filename or "file"
        )

        if not original_name:
            original_name = "file"

        file_id = uuid.uuid4().hex
        stored_name = file_id
        destination = os.path.join(
            self.data_dir,
            stored_name
        )

        total = 0
        limit = self.get_limit()

        try:
            with open(destination, "wb") as output:
                while True:
                    chunk = uploaded_file.stream.read(CHUNK_SIZE)

                    if not chunk:
                        break

                    total += len(chunk)

                    if limit is not None and total > limit:
                        raise ValueError(
                            "File melebihi batas upload."
                        )

                    output.write(chunk)

            if total == 0:
                raise ValueError("File kosong tidak dapat diunggah.")

            return {
                "id": file_id,
                "name": original_name,
                "stored_name": stored_name,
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

    def get_path(self, file_id):
        if not isinstance(file_id, str):
            return None

        if len(file_id) != 32:
            return None

        if any(c not in "0123456789abcdef" for c in file_id):
            return None

        path = os.path.join(self.data_dir, file_id)

        with self._lock:
            return path if os.path.isfile(path) else None

    def get_size(self):
        total = 0

        with self._lock:
            try:
                for name in os.listdir(self.data_dir):
                    path = os.path.join(self.data_dir, name)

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
            os.remove(path)
            return True
        except OSError:
            return False
