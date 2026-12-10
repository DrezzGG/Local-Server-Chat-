"""Thread-safe WebSocket client manager."""

import json
import re
import threading
import time


MAX_TEXT = 2000

_NAME_RE = re.compile(
    r"^[^\x00-\x1f\x7f<>]{2,24}$"
)


def validate_username(raw):
    if not isinstance(raw, str):
        return None

    name = " ".join(raw.split())

    if not _NAME_RE.fullmatch(name):
        return None

    return name


class Client:
    def __init__(self, ws, address=None):
        self.ws = ws
        self.username = None
        self.user_id = None
        self.address = address
        self.connected_at = time.time()
        self.lock = threading.RLock()
        self.closed = False

    def send(self, obj):
        data = json.dumps(obj, ensure_ascii=False)

        with self.lock:
            if self.closed:
                raise ConnectionError("Client disconnected")

            self.ws.send(data)

    def close(self):
        with self.lock:
            if self.closed:
                return

            self.closed = True

            try:
                self.ws.close()
            except Exception:
                pass


class ChatHub:
    def __init__(self):
        self._lock = threading.RLock()
        self._clients = []

    def claim(self, client, username, user_id=None):
        if not username:
            return False

        key = username.casefold()

        with self._lock:
            for current in self._clients:
                if current.closed:
                    continue

                if (
                    current.username
                    and current.username.casefold() == key
                ):
                    return False

                if user_id and current.user_id == user_id:
                    return False

            client.username = username
            client.user_id = user_id
            client.connected_at = time.time()
            client.closed = False

            self._clients.append(client)
            return True

    def release(self, client):
        with self._lock:
            if client in self._clients:
                self._clients.remove(client)

    def get_by_user_id(self, user_id):
        if not user_id:
            return None

        with self._lock:
            for client in self._clients:
                if (
                    not client.closed
                    and client.user_id == user_id
                ):
                    return client

        return None

    def get_by_username(self, username):
        if not username:
            return None

        key = username.casefold()

        with self._lock:
            for client in self._clients:
                if (
                    not client.closed
                    and client.username
                    and client.username.casefold() == key
                ):
                    return client

        return None

    def is_username_online(self, username):
        return self.get_by_username(username) is not None

    def send_to_user(self, user_id, obj):
        client = self.get_by_user_id(user_id)

        if client is None:
            return False

        try:
            client.send(obj)
            return True
        except Exception:
            self.release(client)
            client.close()
            return False

    def send_to(self, username, obj):
        client = self.get_by_username(username)

        if client is None:
            return False

        try:
            client.send(obj)
            return True
        except Exception:
            self.release(client)
            client.close()
            return False

    def broadcast(self, obj):
        with self._lock:
            targets = list(self._clients)

        for client in targets:
            try:
                client.send(obj)
            except Exception:
                self.release(client)
                client.close()

    def online_count(self):
        with self._lock:
            return sum(
                1 for client in self._clients
                if not client.closed
            )

    def online_users(self):
        now = time.time()

        with self._lock:
            targets = list(self._clients)

        return [
            {
                "user_id": client.user_id,
                "username": client.username,
                "address": client.address,
                "connected_at": client.connected_at,
                "uptime": max(
                    0,
                    int(now - client.connected_at)
                )
            }
            for client in targets
            if not client.closed
        ]

    def stats(self):
        users = self.online_users()

        return {
            "online": len(users),
            "users": users
        }

    def close_all(self):
        with self._lock:
            targets = list(self._clients)
            self._clients.clear()

        for client in targets:
            client.close()
