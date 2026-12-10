"""Penyimpanan file untuk Drezz Local Server-Chat."""

import os
import time
import uuid
import threading

from werkzeug.utils import secure_filename


MAX_FILE_SIZE = 25 * 1024 * 1024


class FileStore:
    def __init__(self, data_dir):
        self.directory = os.path.join(data_dir, "uploads")
        os.makedirs(self.directory, exist_ok=True)
        self.lock = threading.Lock()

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
        stored_name = file_id + extension
        path = os.path.join(self.directory, stored_name)

        size = 0

        with self.lock:
            try:
                with open(path, "wb") as output:
                    while True:
                        chunk = uploaded_file.stream.read(64 * 1024)

                        if not chunk:
                            break

                        size += len(chunk)

                        if size > MAX_FILE_SIZE:
                            raise ValueError(
                                "Ukuran file maksimal 25 MB."
                            )

                        output.write(chunk)

                if size == 0:
                    os.remove(path)
                    raise ValueError("File kosong.")

            except Exception:
                if os.path.exists(path):
                    os.remove(path)
                raise

        return {
            "id": file_id,
            "name": original_name,
            "size": size,
            "uploaded_at": int(time.time())
        }

    def get_path(self, file_id):
        if not isinstance(file_id, str):
            return None

        if len(file_id) != 32:
            return None

        if not all(c in "0123456789abcdef" for c in file_id):
            return None

        for filename in os.listdir(self.directory):
            if filename.startswith(file_id + ".") or filename == file_id:
                path = os.path.join(self.directory, filename)

                if os.path.isfile(path):
                    return path

        return None

    def delete(self, file_id):
        path = self.get_path(file_id)

        if path and os.path.isfile(path):
            os.remove(path)
            return True

        return False
