
import os
import sqlite3
import threading
import time
import uuid


SCHEMA_VERSION = 5


class ChatDB:
    def __init__(self, data_dir):
        os.makedirs(data_dir, exist_ok=True)
        self.path = os.path.join(data_dir, "chat.db")
        self._write_lock = threading.RLock()
        self._init_schema()

    def _connect(self):
        conn = sqlite3.connect(
            self.path,
            timeout=20,
            check_same_thread=False
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _init_schema(self):
        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute("PRAGMA journal_mode = WAL")
                conn.execute("PRAGMA synchronous = NORMAL")

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        sender TEXT NOT NULL,
                        body TEXT NOT NULL,
                        created_at REAL NOT NULL,
                        conversation_id TEXT DEFAULT 'global'
                    )
                """)

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS files (
                        id TEXT PRIMARY KEY,
                        sender TEXT NOT NULL,
                        name TEXT NOT NULL,
                        stored_name TEXT NOT NULL,
                        size INTEGER NOT NULL,
                        uploaded_at REAL NOT NULL,
                        conversation_id TEXT DEFAULT '',
                        sender_id TEXT DEFAULT '',
                        recipient_id TEXT DEFAULT ''
                    )
                """)

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        user_id TEXT PRIMARY KEY,
                        username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                        created_at REAL NOT NULL,
                        last_seen REAL NOT NULL,
                        last_address TEXT DEFAULT ''
                    )
                """)

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS banned_users (
                        user_id TEXT PRIMARY KEY,
                        username TEXT NOT NULL,
                        reason TEXT DEFAULT '',
                        banned_at REAL NOT NULL
                    )
                """)

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS conversations (
                        conversation_id TEXT PRIMARY KEY,
                        user_a TEXT NOT NULL,
                        user_b TEXT NOT NULL,
                        created_at REAL NOT NULL,
                        UNIQUE(user_a, user_b)
                    )
                """)

                message_columns = {
                    row["name"] for row in conn.execute(
                        "PRAGMA table_info(messages)"
                    ).fetchall()
                }

                if "conversation_id" not in message_columns:
                    conn.execute("""
                        ALTER TABLE messages
                        ADD COLUMN conversation_id TEXT
                        DEFAULT 'global'
                    """)

                file_columns = {
                    row["name"] for row in conn.execute(
                        "PRAGMA table_info(files)"
                    ).fetchall()
                }

                migrations = {
                    "conversation_id": "TEXT DEFAULT ''",
                    "sender_id": "TEXT DEFAULT ''",
                    "recipient_id": "TEXT DEFAULT ''"
                }

                for column, definition in migrations.items():
                    if column not in file_columns:
                        conn.execute(
                            "ALTER TABLE files ADD COLUMN %s %s"
                            % (column, definition)
                        )

                conn.execute("""
                    CREATE INDEX IF NOT EXISTS
                    idx_messages_created
                    ON messages(id)
                """)

                conn.execute("""
                    CREATE INDEX IF NOT EXISTS
                    idx_messages_conversation
                    ON messages(conversation_id, id)
                """)

                conn.execute("""
                    CREATE INDEX IF NOT EXISTS
                    idx_files_conversation
                    ON files(conversation_id, uploaded_at)
                """)

                conn.execute("""
                    CREATE INDEX IF NOT EXISTS
                    idx_files_sender
                    ON files(sender_id, recipient_id)
                """)

                conn.execute("PRAGMA user_version = %d" % SCHEMA_VERSION)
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
            "conversation_id": row["conversation_id"]
        }

    @staticmethod
    def _file_dict(row):
        return {
            "id": row["id"],
            "sender": row["sender"],
            "name": row["name"],
            "size": row["size"],
            "uploaded_at": row["uploaded_at"],
            "conversation_id": row["conversation_id"],
            "sender_id": row["sender_id"],
            "recipient_id": row["recipient_id"]
        }

    # USERS

    def register_user(self, username, address=""):
        username = str(username).strip()
        now = time.time()

        with self._write_lock:
            conn = self._connect()
            try:
                row = conn.execute("""
                    SELECT user_id, username
                    FROM users
                    WHERE username = ?
                """, (username,)).fetchone()

                if row:
                    conn.execute("""
                        UPDATE users
                        SET last_seen = ?, last_address = ?
                        WHERE user_id = ?
                    """, (now, str(address), row["user_id"]))
                    conn.commit()
                    return {
                        "user_id": row["user_id"],
                        "username": row["username"]
                    }

                user_id = uuid.uuid4().hex

                conn.execute("""
                    INSERT INTO users
                    (user_id, username, created_at, last_seen, last_address)
                    VALUES (?, ?, ?, ?, ?)
                """, (user_id, username, now, now, str(address)))

                conn.commit()
                return {
                    "user_id": user_id,
                    "username": username
                }
            finally:
                conn.close()

    def get_user(self, user_id):
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM users WHERE user_id = ?",
                (user_id,)
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def get_user_by_name(self, username):
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM users WHERE username = ?",
                (username,)
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def user_list(self):
        conn = self._connect()
        try:
            rows = conn.execute("""
                SELECT user_id, username, created_at, last_seen
                FROM users
                ORDER BY username COLLATE NOCASE
            """).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    # BAN MANAGEMENT

    def ban_user(self, user_id, reason=""):
        user = self.get_user(user_id)
        if user is None:
            return False

        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute("""
                    INSERT OR REPLACE INTO banned_users
                    (user_id, username, reason, banned_at)
                    VALUES (?, ?, ?, ?)
                """, (
                    user_id,
                    user["username"],
                    str(reason)[:200],
                    time.time()
                ))
                conn.commit()
                return True
            finally:
                conn.close()

    def unban_user(self, user_id):
        with self._write_lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    "DELETE FROM banned_users WHERE user_id = ?",
                    (user_id,)
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    def is_banned(self, user_id):
        conn = self._connect()
        try:
            row = conn.execute("""
                SELECT 1 FROM banned_users WHERE user_id = ?
            """, (user_id,)).fetchone()
            return row is not None
        finally:
            conn.close()

    def banned_list(self):
        conn = self._connect()
        try:
            rows = conn.execute("""
                SELECT user_id, username, reason, banned_at
                FROM banned_users
                ORDER BY banned_at DESC
            """).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    # PRIVATE CONVERSATIONS

    def get_or_create_conversation(self, user_a, user_b):
        if not user_a or not user_b or user_a == user_b:
            return None

        if not self.get_user(user_a) or not self.get_user(user_b):
            return None

        first, second = sorted((user_a, user_b))
        new_id = uuid.uuid4().hex

        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute("""
                    INSERT OR IGNORE INTO conversations
                    (conversation_id, user_a, user_b, created_at)
                    VALUES (?, ?, ?, ?)
                """, (new_id, first, second, time.time()))

                conn.commit()

                row = conn.execute("""
                    SELECT conversation_id
                    FROM conversations
                    WHERE user_a = ? AND user_b = ?
                """, (first, second)).fetchone()

                return row["conversation_id"] if row else None
            finally:
                conn.close()

    def user_conversations(self, user_id):
        conn = self._connect()
        try:
            rows = conn.execute("""
                SELECT *
                FROM conversations
                WHERE user_a = ? OR user_b = ?
                ORDER BY created_at DESC
            """, (user_id, user_id)).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()

    def conversation_allowed(self, conversation_id, user_id):
        conn = self._connect()
        try:
            row = conn.execute("""
                SELECT 1 FROM conversations
                WHERE conversation_id = ?
                AND (user_a = ? OR user_b = ?)
            """, (conversation_id, user_id, user_id)).fetchone()
            return row is not None
        finally:
            conn.close()

    # MESSAGES

    def add_message(self, sender, body, conversation_id="global"):
        ts = time.time()

        with self._write_lock:
            conn = self._connect()
            try:
                cur = conn.execute("""
                    INSERT INTO messages
                    (sender, body, created_at, conversation_id)
                    VALUES (?, ?, ?, ?)
                """, (sender, body, ts, conversation_id))
                conn.commit()

                return {
                    "id": cur.lastrowid,
                    "sender": sender,
                    "text": body,
                    "ts": ts,
                    "conversation_id": conversation_id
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
        where = "WHERE conversation_id = 'global'"

        if before is not None:
            where += " AND id < ?"
            params.append(int(before))

        params.append(limit + 1)
        conn = self._connect()

        try:
            rows = conn.execute("""
                SELECT id, sender, body, created_at, conversation_id
                FROM messages
            """ + where + """
                ORDER BY id DESC LIMIT ?
            """, params).fetchall()
        finally:
            conn.close()

        more = len(rows) > limit
        rows = rows[:limit]
        rows.reverse()
        return [self._message_dict(row) for row in rows], more

    def since(self, after_id, limit=200):
        limit = max(1, min(int(limit), 200))
        conn = self._connect()

        try:
            rows = conn.execute("""
                SELECT id, sender, body, created_at, conversation_id
                FROM messages
                WHERE id > ? AND conversation_id = 'global'
                ORDER BY id ASC LIMIT ?
            """, (int(after_id), limit + 1)).fetchall()
        finally:
            conn.close()

        more = len(rows) > limit
        return [self._message_dict(row) for row in rows[:limit]], more

    def private_history(self, conversation_id, before=None, limit=50):
        limit = max(1, min(int(limit), 200))
        params = [conversation_id]
        where = "WHERE conversation_id = ?"

        if before is not None:
            where += " AND id < ?"
            params.append(int(before))

        params.append(limit + 1)
        conn = self._connect()

        try:
            rows = conn.execute("""
                SELECT id, sender, body, created_at, conversation_id
                FROM messages
            """ + where + """
                ORDER BY id DESC LIMIT ?
            """, params).fetchall()
        finally:
            conn.close()

        more = len(rows) > limit
        rows = rows[:limit]
        rows.reverse()
        return [self._message_dict(row) for row in rows], more

    def clear_messages(self, conversation_id=None):
        with self._write_lock:
            conn = self._connect()
            try:
                if conversation_id is None:
                    cur = conn.execute("DELETE FROM messages")
                else:
                    cur = conn.execute("""
                        DELETE FROM messages WHERE conversation_id = ?
                    """, (conversation_id,))
                conn.commit()
                return cur.rowcount
            finally:
                conn.close()

    # FILES

    def add_file(
        self,
        file_id,
        sender,
        name,
        stored_name,
        size,
        uploaded_at=None,
        conversation_id="",
        sender_id="",
        recipient_id=""
    ):
        uploaded_at = uploaded_at or time.time()

        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute("""
                    INSERT INTO files
                    (id, sender, name, stored_name, size, uploaded_at,
                     conversation_id, sender_id, recipient_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    file_id,
                    sender,
                    name,
                    stored_name,
                    int(size),
                    uploaded_at,
                    conversation_id,
                    sender_id,
                    recipient_id
                ))
                conn.commit()
            finally:
                conn.close()

        return {
            "id": file_id,
            "sender": sender,
            "name": name,
            "size": int(size),
            "uploaded_at": uploaded_at,
            "conversation_id": conversation_id,
            "sender_id": sender_id,
            "recipient_id": recipient_id
        }

    def get_file(self, file_id):
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM files WHERE id = ?",
                (file_id,)
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def file_allowed(self, file_id, user_id):
        if not user_id or not self.get_user(user_id):
            return False
        conn = self._connect()
        try:
            row = conn.execute("""
                SELECT 1 FROM files
                WHERE id = ?
                AND (
                    sender_id = ? OR recipient_id = ?
                    OR conversation_id = 'global'
                    OR conversation_id IN (
                        SELECT conversation_id FROM conversations
                        WHERE user_a = ? OR user_b = ?
                    )
                )
            """, (
                file_id, user_id, user_id, user_id, user_id
            )).fetchone()
            return row is not None
        finally:
            conn.close()

    def conversation_members(self, conversation_id):
        conn = self._connect()
        try:
            row = conn.execute("""
                SELECT user_a, user_b FROM conversations
                WHERE conversation_id = ?
            """, (conversation_id,)).fetchone()
            return [row["user_a"], row["user_b"]] if row else []
        finally:
            conn.close()

    def file_history(self, limit=100, conversation_id=None, user_id=None):
        limit = max(1, min(int(limit), 200))
        params = []
        where = []

        if conversation_id:
            where.append("conversation_id = ?")
            params.append(conversation_id)

        if user_id:
            where.append("(sender_id = ? OR recipient_id = ?)")
            params.extend([user_id, user_id])

        clause = ("WHERE " + " AND ".join(where)) if where else ""
        params.append(limit)

        conn = self._connect()
        try:
            rows = conn.execute("""
                SELECT * FROM files
            """ + clause + """
                ORDER BY uploaded_at DESC LIMIT ?
            """, params).fetchall()
            return [self._file_dict(row) for row in rows]
        finally:
            conn.close()

    def delete_file(self, file_id):
        with self._write_lock:
            conn = self._connect()
            try:
                cur = conn.execute(
                    "DELETE FROM files WHERE id = ?",
                    (file_id,)
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    # DASHBOARD

    def dashboard_stats(self):
        conn = self._connect()
        try:
            messages = conn.execute("""
                SELECT COUNT(*) FROM messages
                WHERE conversation_id = 'global'
            """).fetchone()[0]

            files = conn.execute("""
                SELECT COUNT(*), COALESCE(SUM(size), 0)
                FROM files
            """).fetchone()

            users = conn.execute(
                "SELECT COUNT(*) FROM users"
            ).fetchone()[0]

            banned = conn.execute(
                "SELECT COUNT(*) FROM banned_users"
            ).fetchone()[0]

            return {
                "messages": int(messages or 0),
                "files": int(files[0] or 0),
                "file_bytes": int(files[1] or 0),
                "database_bytes": (
                    os.path.getsize(self.path)
                    if os.path.exists(self.path) else 0
                ),
                "users": int(users or 0),
                "banned_users": int(banned or 0)
            }
        finally:
            conn.close()
