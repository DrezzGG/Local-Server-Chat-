"""Daftar klien WebSocket yang sedang terhubung + broadcast."""
import json
import re
import threading

MAX_TEXT = 2000
_NAME_RE = re.compile(r"^[^\x00-\x1f\x7f<>]{2,24}$")


def validate_username(raw):
    """Kembalikan username yang sudah dirapikan, atau None kalau tidak valid."""
    if not isinstance(raw, str):
        return None
    name = " ".join(raw.split())  # rapikan spasi ganda / spasi di tepi
    if not _NAME_RE.match(name):
        return None
    return name


class Client:
    """Satu koneksi WebSocket. Kirim data diserialkan lewat lock supaya
    broadcast dari thread lain tidak bertabrakan di socket yang sama."""

    def __init__(self, ws):
        self.ws = ws
        self.username = None
        self.lock = threading.RLock()

    def send(self, obj):
        data = json.dumps(obj, ensure_ascii=False)
        with self.lock:
            self.ws.send(data)


class ChatHub:
    def __init__(self):
        self._lock = threading.Lock()
        self._clients = []

    def claim(self, client, username):
        """Daftarkan klien dengan username itu. False kalau sudah dipakai
        koneksi lain yang masih online (tidak peka huruf besar/kecil)."""
        key = username.lower()
        with self._lock:
            for c in self._clients:
                if c.username.lower() == key:
                    return False
            client.username = username
            self._clients.append(client)
            return True

    def release(self, client):
        with self._lock:
            if client in self._clients:
                self._clients.remove(client)

    def broadcast(self, obj):
        with self._lock:
            targets = list(self._clients)
        for c in targets:
            try:
                c.send(obj)
            except Exception:
                self.release(c)
                try:
                    c.ws.close()
                except Exception:
                    pass

    def close_all(self):
        """Tutup semua koneksi (dipanggil saat server dimatikan)."""
        with self._lock:
            targets = list(self._clients)
            self._clients = []
        for c in targets:
            try:
                c.ws.close()
            except Exception:
                pass
