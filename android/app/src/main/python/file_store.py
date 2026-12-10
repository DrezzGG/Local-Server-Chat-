"""Penyimpanan file tanpa batas ukuran buatan aplikasi."""

import os
import time
import uuid
import threading
from werkzeug.utils import secure_filename


class FileStore:
    def __init__(self, data_dir):
        self.directory = os.path.join(data_dir, "uploads")
        os.makedirs(self.directory, exist_ok=True)
        self.lock = threading.Lock()

    def save(self, uploaded_file):
        if uploaded_file is None:
            raise ValueError("File tidak ditemukan.")

        original_name = secure_filename(uploaded_file.filename or "")
        if not original_name:
            raise ValueError("Nama file tidak valid.")

        file_id = uuid.uuid4().hex
        extension = os.path.splitext(original_name)[1][:20]
        path = os.path.join(self.directory, file_id + extension)
        size = 0

        with self.lock:
            try:
                with open(path, "wb") as output:
                    while True:
                        chunk = uploaded_file.stream.read(256 * 1024)
                        if not chunk:
                            break
                        output.write(chunk)
                        size += len(chunk)

                if size == 0:
                    raise ValueError("File kosong.")

            except Exception:
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except OSError:
                        pass
                raise

        return {
            "id": file_id,
            "name": original_name,
            "size": size,
            "uploaded_at": int(time.time())
        }

    def get_path(self, file_id):
        if not isinstance(file_id, str) or len(file_id) != 32:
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
