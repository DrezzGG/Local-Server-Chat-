"""Penyimpanan riwayat chat (SQLite).

Satu koneksi baru per operasi, jadi aman dipakai dari banyak thread
(satu thread per koneksi WebSocket). Penulisan diserialkan dengan lock.

Sengaja TIDAK memakai WAL: data_dir dari ServerService adalah
getExternalFilesDir(), dan WAL butuh file -shm yang di-mmap, yang belum
tentu jalan di storage eksternal Android. Mode journal default lebih aman.
"""
import os
import sqlite3
import threading
import time

SCHEMA_VERSION = 1


class ChatDB:
    def __init__(self, data_dir):
        os.makedirs(data_dir, exist_ok=True)
        self.path = os.path.join(data_dir, "chat.db")
        self._write_lock = threading.Lock()
        self._init_schema()

    def _connect(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self):
        conn = self._connect()
        try:
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if version < 1:
                conn.executescript(
                    """
                    CREATE TABLE IF NOT EXISTS messages (
                        id         INTEGER PRIMARY KEY AUTOINCREMENT,
                        sender     TEXT NOT NULL,
                        body       TEXT NOT NULL,
                        created_at REAL NOT NULL
                    );
                    PRAGMA user_version = 1;
                    """
                )
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def _to_dict(row):
        return {
            "id": row["id"],
            "sender": row["sender"],
            "text": row["body"],
            "ts": row["created_at"],
        }

    def add_message(self, sender, body):
        """Simpan pesan, kembalikan dict pesan lengkap dengan id."""
        ts = time.time()
        with self._write_lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    "INSERT INTO messages (sender, body, created_at) VALUES (?, ?, ?)",
                    (sender, body, ts),
                )
                conn.commit()
                return {"id": cur.lastrowid, "sender": sender, "text": body, "ts": ts}
            finally:
                conn.close()

    def max_id(self):
        """Id pesan terbaru, 0 kalau belum ada pesan."""
        conn = self._connect()
        try:
            row = conn.execute("SELECT MAX(id) FROM messages").fetchone()
            return row[0] or 0
        finally:
            conn.close()

    def history(self, before=None, limit=50):
        """Ambil pesan, urut lama -> baru.

        - tanpa argumen : `limit` pesan terbaru
        - before=ID     : `limit` pesan tepat sebelum ID tersebut

        Mengembalikan (daftar_pesan, has_more). has_more = masih ada pesan
        yang lebih lama dari yang dikembalikan.
        """
        limit = max(1, min(int(limit), 200))
        where = ""
        params = []
        if before is not None:
            where = "WHERE id < ?"
            params.append(int(before))
        sql = (
            "SELECT id, sender, body, created_at FROM messages "
            + where
            + " ORDER BY id DESC LIMIT ?"
        )
        params.append(limit + 1)
        conn = self._connect()
        try:
            rows = conn.execute(sql, params).fetchall()
        finally:
            conn.close()
        has_more = len(rows) > limit
        rows = rows[:limit]
        rows.reverse()
        return [self._to_dict(r) for r in rows], has_more

    def since(self, after_id, limit=200):
        """Pesan SETELAH after_id, urut lama -> baru, dimulai dari yang
        paling dekat dengan after_id (supaya tidak ada pesan yang terlewat).

        Mengembalikan (daftar_pesan, has_more). has_more = masih ada pesan
        yang LEBIH BARU; panggil lagi dengan id terakhir untuk halaman berikutnya.
        """
        limit = max(1, min(int(limit), 200))
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT id, sender, body, created_at FROM messages "
                "WHERE id > ? ORDER BY id ASC LIMIT ?",
                (int(after_id), limit + 1),
            ).fetchall()
        finally:
            conn.close()
        has_more = len(rows) > limit
        return [self._to_dict(r) for r in rows[:limit]], has_more
