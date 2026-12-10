
"""SQLite persistence for Drezz Local Server-Chat."""

import os
import sqlite3
import threading
import time

SCHEMA_VERSION = 2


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
        with self._write_lock:
            conn = self._connect()
            try:
                version = conn.execute(
                    "PRAGMA user_version"
                ).fetchone()[0]

                if version < 1:
                    conn.execute("""
                        CREATE TABLE IF NOT EXISTS messages (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            sender TEXT NOT NULL,
                            body TEXT NOT NULL,
                            created_at REAL NOT NULL
                        )
                    """)

                if version < 2:
                    conn.execute("""
                        CREATE TABLE IF NOT EXISTS files (
                            id TEXT PRIMARY KEY,
                            sender TEXT NOT NULL,
                            name TEXT NOT NULL,
                            stored_name TEXT NOT NULL,
                            size INTEGER NOT NULL,
                            uploaded_at REAL NOT NULL
                        )
                    """)

                conn.execute("PRAGMA user_version = 2")
                conn.commit()
            finally:
                conn.close()

    @staticmethod
    def _message_dict(row):
        return {
            "id": row["id"],
            "sender": row["sender"],
            "text": row["body"],
            "ts": row["created_at"],
        }

    @staticmethod
    def _file_dict(row):
        return {
            "id": row["id"],
            "sender": row["sender"],
            "name": row["name"],
            "size": row["size"],
            "uploaded_at": row["uploaded_at"],
        }

    def add_message(self, sender, body):
        ts = time.time()

        with self._write_lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    """INSERT INTO messages
                    (sender, body, created_at)
                    VALUES (?, ?, ?)""",
                    (sender, body, ts),
                )
                conn.commit()

                return {
                    "id": cur.lastrowid,
                    "sender": sender,
                    "text": body,
                    "ts": ts,
                }
            finally:
                conn.close()

    def max_id(self):
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT MAX(id) FROM messages"
            ).fetchone()
            return row[0] or 0
        finally:
            conn.close()

    def history(self, before=None, limit=50):
        limit = max(1, min(int(limit), 200))
        params = []
        where = ""

        if before is not None:
            where = "WHERE id < ?"
            params.append(int(before))

        params.append(limit + 1)

        conn = self._connect()
        try:
            rows = conn.execute(
                """
                SELECT id, sender, body, created_at
                FROM messages
                """ + where + """
                ORDER BY id DESC LIMIT ?
                """,
                params,
            ).fetchall()
        finally:
            conn.close()

        has_more = len(rows) > limit
        rows = rows[:limit]
        rows.reverse()

        return [
            self._message_dict(row) for row in rows
        ], has_more

    def since(self, after_id, limit=200):
        limit = max(1, min(int(limit), 200))

        conn = self._connect()
        try:
            rows = conn.execute(
                """
                SELECT id, sender, body, created_at
                FROM messages
                WHERE id > ?
                ORDER BY id ASC
                LIMIT ?
                """,
                (int(after_id), limit + 1),
            ).fetchall()
        finally:
            conn.close()

        has_more = len(rows) > limit

        return [
            self._message_dict(row)
            for row in rows[:limit]
        ], has_more

    def add_file(
        self,
        file_id,
        sender,
        name,
        stored_name,
        size,
        uploaded_at=None
    ):
        uploaded_at = uploaded_at or time.time()

        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO files
                    (id, sender, name, stored_name, size, uploaded_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        file_id,
                        sender,
                        name,
                        stored_name,
                        int(size),
                        uploaded_at,
                    ),
                )
                conn.commit()
            finally:
                conn.close()

        return {
            "id": file_id,
            "sender": sender,
            "name": name,
            "size": int(size),
            "uploaded_at": uploaded_at,
        }

    def get_file(self, file_id):
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM files WHERE id = ?",
                (file_id,),
            ).fetchone()

            return dict(row) if row else None
        finally:
            conn.close()

    def file_history(self, limit=100):
        limit = max(1, min(int(limit), 200))

        conn = self._connect()
        try:
            rows = conn.execute(
                """
                SELECT * FROM files
                ORDER BY uploaded_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

            return [
                self._file_dict(row) for row in rows
            ]
        finally:
            conn.close()

    def dashboard_stats(self):
        """Statistik database untuk dashboard."""
        conn = self._connect()
        try:
            messages = conn.execute(
                "SELECT COUNT(*) FROM messages"
            ).fetchone()[0]

            files = conn.execute(
                """
                SELECT COUNT(*), COALESCE(SUM(size), 0)
                FROM files
                """
            ).fetchone()

            return {
                "messages": int(messages or 0),
                "files": int(files[0] or 0),
                "file_bytes": int(files[1] or 0),
                "database_bytes": (
                    os.path.getsize(self.path)
                    if os.path.exists(self.path) else 0
                ),
            }
        finally:
            conn.close()

    def delete_file(self, file_id):
        with self._write_lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    "DELETE FROM files WHERE id = ?",
                    (file_id,),
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()
