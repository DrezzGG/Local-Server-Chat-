"""Secure file storage with configurable upload limits."""

import os
import re
import time
import uuid
import threading
import shutil

from werkzeug.utils import secure_filename


CHUNK_SIZE = 256 * 1024
FILE_ID_PATTERN = re.compile(r"^[0-9a-f]{32}$")


class FileStore:
    def __init__(self, data_dir, max_file_size=None):
        self.directory = os.path.join(data_dir, "uploads")
        os.makedirs(self.directory, exist_ok=True)

        self.lock = threading.RLock()
        self.max_file_size = (
            int(max_file_size) if max_file_size else None
        )

    def set_limit_mb(self, megabytes):
        value = int(megabytes)

        if value < 0:
            raise ValueError("Limit tidak boleh negatif.")

        with self.lock:
            self.max_file_size = value * 1024 * 1024 if value else None

        return self.max_file_size

    def get_limit(self):
        with self.lock:
            return self.max_file_size

    def save(self, uploaded_file):
        if uploaded_file is None:
            raise ValueError("File tidak ditemukan.")

        original_name = secure_filename(
            uploaded_file.filename or ""
        )

        if not original_name:
            raise ValueError("Nama file tidak valid.")

        file_id = uuid.uuid4().hex
        extension = os.path.splitext(original_name)[1][:20]
        filename = file_id + extension
        path = os.path.join(self.directory, filename)

        size = 0

        with self.lock:
            limit = self.max_file_size

            try:
                with open(path, "xb") as output:
                    while True:
                        chunk = uploaded_file.stream.read(CHUNK_SIZE)

                        if not chunk:
                            break

                        size += len(chunk)

                        if limit is not None and size > limit:
                            raise ValueError(
                                "Ukuran file melewati batas upload."
                            )

                        output.write(chunk)

                if size == 0:
                    raise ValueError("File kosong.")

                return {
                    "id": file_id,
                    "name": original_name,
                    "size": size,
                    "uploaded_at": int(time.time())
                }

            except Exception:
                try:
                    if os.path.exists(path):
                        os.remove(path)
                except OSError:
                    pass
                raise

    def get_path(self, file_id):
        if not isinstance(file_id, str):
            return None

        if not FILE_ID_PATTERN.fullmatch(file_id):
            return None

        with self.lock:
            try:
                for filename in os.listdir(self.directory):
                    if filename == file_id or filename.startswith(
                        file_id + "."
                    ):
                        path = os.path.join(self.directory, filename)

                        if os.path.isfile(path):
                            return path
            except OSError:
                return None

        return None

    def get_size(self):
        total = 0

        with self.lock:
            try:
                for filename in os.listdir(self.directory):
                    path = os.path.join(self.directory, filename)

                    if os.path.isfile(path):
                        try:
                            total += os.path.getsize(path)
                        except OSError:
                            pass
            except OSError:
                pass

        return total

    def get_storage_info(self):
        try:
            usage = shutil.disk_usage(self.directory)

            return {
                "used": self.get_size(),
                "free": usage.free,
                "total": usage.total
            }
        except OSError:
            return {
                "used": self.get_size(),
                "free": 0,
                "total": 0
            }

    def delete(self, file_id):
        with self.lock:
            path = self.get_path(file_id)

            if not path:
                return False

            try:
                os.remove(path)
                return True
            except OSError:
                return False
