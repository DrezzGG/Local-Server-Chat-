"""Allow-listed administrative commands for the Android host console.

This module deliberately does not execute operating-system shell commands.
"""
import shlex
import threading
import time


class AdminCommands:
    def __init__(self, db, file_store, stop_callback=None,
                 log_callback=None, clear_callback=None):
        self.db = db
        self.file_store = file_store
        self.stop_callback = stop_callback
        self.log_callback = log_callback
        self.clear_callback = clear_callback
        self._lock = threading.RLock()
        self._stop_timer = None
        self._stop_deadline = None

    def _log(self, event, detail=""):
        if self.log_callback:
            self.log_callback(event, detail)

    def _cancel_stop(self):
        with self._lock:
            timer = self._stop_timer
            self._stop_timer = None
            self._stop_deadline = None
        if timer is not None:
            timer.cancel()

    def _scheduled_stop(self):
        self._log("SERVER_AUTO_STOP", "Scheduled server stop started.")
        if self.stop_callback:
            try:
                self.stop_callback()
            except Exception as error:
                self._log("SERVER_STOP_ERROR", str(error))

    def execute(self, command):
        if not isinstance(command, str):
            return self._error("Command tidak valid.")
        command = command.strip()
        if not command or len(command) > 300:
            return self._error("Command kosong atau terlalu panjang.")
        try:
            parts = shlex.split(command)
        except ValueError:
            return self._error("Format command tidak valid.")
        if not parts:
            return self._error("Command kosong.")

        name = parts[0].lower()
        args = parts[1:]
        handlers = {
            "/limit": self._limit,
            "/ban": self._ban,
            "/unban": self._unban,
            "/stop": self._stop,
            "/chatclear": self._chatclear,
            "/help": self._help,
        }
        handler = handlers.get(name)
        if handler is None:
            return self._error("Command tidak dikenal. Gunakan /help.")
        try:
            return handler(args)
        except Exception:
            self._log("ADMIN_COMMAND_ERROR", name)
            return self._error("Command gagal diproses oleh server.")

    def _help(self, args):
        if args:
            return self._error("Format: /help")
        return self._success(
            "Commands: /limit [MB], /ban [USER_ID] [reason], "
            "/unban [USER_ID], /stop [minutes], "
            "/chatclear CONFIRM"
        )

    def _limit(self, args):
        if len(args) != 1:
            return self._error("Format: /limit [MB] (0 = unlimited)")
        try:
            megabytes = int(args[0])
        except ValueError:
            return self._error("Batas upload harus berupa angka MB.")
        if megabytes < 0 or megabytes > 1048576:
            return self._error("Batas upload harus 0 sampai 1048576 MB.")
        self.file_store.set_limit_mb(megabytes)
        message = (
            "Batas upload tanpa limit."
            if megabytes == 0
            else "Batas upload diatur ke %d MB." % megabytes
        )
        self._log("UPLOAD_LIMIT", message)
        return self._success(message, limit_mb=megabytes)

    def _ban(self, args):
        if not args:
            return self._error("Format: /ban [USER_ID] [reason]")
        user_id = args[0].strip()
        if len(user_id) != 32:
            return self._error("ID pengguna tidak valid.")
        reason = " ".join(args[1:])[:200] if len(args) > 1 else "Banned by host"
        if not self.db.ban_user(user_id, reason):
            return self._error("Pengguna tidak ditemukan.")
        self._log("USER_BANNED", user_id + " · " + reason)
        return self._success("Pengguna berhasil diblokir.")

    def _unban(self, args):
        if len(args) != 1:
            return self._error("Format: /unban [USER_ID]")
        user_id = args[0].strip()
        if len(user_id) != 32:
            return self._error("ID pengguna tidak valid.")
        if not self.db.unban_user(user_id):
            return self._error("ID tidak ditemukan dalam daftar ban.")
        self._log("USER_UNBANNED", user_id)
        return self._success("Pengguna berhasil dibuka blokirnya.")

    def _stop(self, args):
        if len(args) != 1:
            return self._error("Format: /stop [MENIT]")
        try:
            minutes = int(args[0])
        except ValueError:
            return self._error("Masukkan durasi dalam menit.")
        if minutes < 1 or minutes > 10080:
            return self._error("Durasi harus 1 sampai 10080 menit.")
        self._cancel_stop()
        timer = threading.Timer(minutes * 60, self._scheduled_stop)
        timer.daemon = True
        with self._lock:
            self._stop_timer = timer
            self._stop_deadline = time.time() + minutes * 60
            timer.start()
        message = "Server dijadwalkan berhenti dalam %d menit." % minutes
        self._log("STOP_SCHEDULED", message)
        return self._success(message)

    def _chatclear(self, args):
        if len(args) != 1 or args[0].upper() != "CONFIRM":
            return self._error("Konfirmasi penghapusan dengan /chatclear CONFIRM")
        deleted = self.db.clear_messages()
        self._log("CHAT_CLEARED", "%d pesan dihapus." % deleted)
        return self._success(
            "%d pesan berhasil dihapus." % deleted,
            action="chat_cleared",
            deleted=deleted
        )

    def close(self):
        self._cancel_stop()

    @staticmethod
    def _success(message, **extra):
        result = {"ok": True, "message": str(message)}
        result.update(extra)
        return result

    @staticmethod
    def _error(message):
        return {"ok": False, "message": str(message)}
