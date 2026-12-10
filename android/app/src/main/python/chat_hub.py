"""WebSocket client manager untuk Drezz Local Server-Chat."""

import json
import re
import threading
import time

MAX_TEXT = 2000
_NAME_RE = re.compile(r"^[^\x00-\x1f\x7f<>]{2,24}$")


def validate_username(raw):
    if not isinstance(raw, str):
        return None

    name = " ".join(raw.split())

    if not _NAME_RE.match(name):
        return None

    return name


class Client:
    def __init__(self, ws, address=None):
        self.ws = ws
        self.username = None
        self.address = address
        self.connected_at = time.time()
        self.lock = threading.RLock()

    def send(self, obj):
        data = json.dumps(obj, ensure_ascii=False)

        with self.lock:
            self.ws.send(data)


class ChatHub:
    def __init__(self):
        self._lock = threading.RLock()
        self._clients = []

    def claim(self, client, username):
        if not username:
            return False

        key = username.casefold()

        with self._lock:
            for current in self._clients:
                if (
                    current.username
                    and current.username.casefold() == key
                ):
                    return False

            client.username = username
            client.connected_at = time.time()
            self._clients.append(client)

            return True

    def release(self, client):
        with self._lock:
            if client in self._clients:
                self._clients.remove(client)

    def broadcast(self, obj):
        with self._lock:
            targets = list(self._clients)

        disconnected = []

        for client in targets:
            try:
                client.send(obj)
            except Exception:
                disconnected.append(client)

        for client in disconnected:
            self.release(client)

            try:
                client.ws.close()
            except Exception:
                pass

    def send_to(self, username, obj):
        if not username:
            return False

        with self._lock:
            targets = [
                client for client in self._clients
                if client.username
                and client.username.casefold() == username.casefold()
            ]

        for client in targets:
            try:
                client.send(obj)
                return True
            except Exception:
                self.release(client)

        return False

    def online_count(self):
        with self._lock:
            return len(self._clients)

    def online_users(self):
        with self._lock:
            return [
                {
                    "username": client.username,
                    "address": client.address,
                    "connected_at": client.connected_at,
                    "uptime": max(
                        0,
                        int(time.time() - client.connected_at)
                    )
                }
                for client in self._clients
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
            try:
                client.ws.close()
            except Exception:
                pass
