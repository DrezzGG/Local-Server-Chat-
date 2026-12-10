"""Owner-only administrative commands for Drezz Local Server."""

import threading


class AdminCommands:
    def __init__(
        self,
        db,
        file_store,
        stop_callback=None,
        log_callback=None,
        clear_callback=None
    ):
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
            try:
                self.log_callback(event, detail)
            except Exception:
                pass

    def _cancel_stop(self):
        with self._lock:
            if self._stop_timer:
                self._stop_timer.cancel()

            self._stop_timer = None
            self._stop_deadline = None

    def _scheduled_stop(self):
        with self._lock:
            self._stop_timer = None
            self._stop_deadline = None

        self._log("SERVER_STOP", "Jadwal penghentian server tercapai.")

        if self.stop_callback:
            try:
                self.stop_callback()
            except Exception as error:
                self._log("STOP_ERROR", str(error))

    def stop_schedule(self):
        with self._lock:
            if self._stop_deadline is None:
                return None

            remaining = max(
                0,
                int(self._stop_deadline - __import__("time").time())
            )

            return remaining

    def execute(self, raw_command):
        if not isinstance(raw_command, str):
            return self._error("Perintah tidak valid.")

        command = raw_command.strip()

        if not command.startswith("/"):
            return self._error("Perintah harus diawali /.")

        parts = command.split()
        name = parts[0].lower()
        args = parts[1:]

        if name == "/limit":
            return self._limit(args)

        if name == "/ban":
            return self._ban(args)

        if name == "/unban":
            return self._unban(args)

        if name == "/stop":
            return self._stop(args)

        if name == "/clear":
            if args:
                return self._error("Gunakan /clear tanpa argumen.")

            if self.clear_callback:
                try:
                    self.clear_callback()
                except Exception:
                    pass

            return self._success(
                "Tampilan terminal dibersihkan.",
                action="clear_terminal"
            )

        if name == "/chatclear":
            return self._chatclear(args)

        return self._error("Perintah tidak dikenal.")

    def _limit(self, args):
        if len(args) > 1:
            return self._error("Format: /limit [MB]")

        if not args:
            current = self.file_store.get_limit()

            if current is None:
                value = "Tidak terbatas"
            else:
                value = "%.2f MB" % (current / 1048576)

            return self._success("Batas upload saat ini: " + value)

        try:
            megabytes = int(args[0])
        except ValueError:
            return self._error("Masukkan angka MB yang valid.")

        if megabytes < 0 or megabytes > 1048576:
            return self._error("Nilai harus antara 0 dan 1048576 MB.")

        self.file_store.set_limit_mb(megabytes)

        if megabytes == 0:
            message = "Batas upload dihapus."
        else:
            message = "Batas upload diatur ke %d MB." % megabytes

        self._log("UPLOAD_LIMIT", message)
        return self._success(message)

    def _ban(self, args):
        if len(args) != 1:
            return self._error("Format: /ban [USER_ID]")

        user_id = args[0].strip()

        if len(user_id) != 32:
            return self._error("ID pengguna tidak valid.")

        user = self.db.get_user(user_id)

        if user is None:
            return self._error("Pengguna tidak ditemukan.")

        if self.db.is_banned(user_id):
            return self._error("Pengguna sudah diblokir.")

        if not self.db.ban_user(user_id, "Diblokir oleh owner"):
            return self._error("Gagal memblokir pengguna.")

        self._log(
            "USER_BANNED",
            "%s (%s)" % (user["username"], user_id)
        )

        return self._success(
            "Pengguna %s berhasil diblokir." % user["username"]
        )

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

        timer = threading.Timer(
            minutes * 60,
            self._scheduled_stop
        )
        timer.daemon = True

        with self._lock:
            self._stop_timer = timer
            self._stop_deadline = (
                __import__("time").time() + minutes * 60
            )
            timer.start()

        message = "Server dijadwalkan berhenti dalam %d menit." % minutes
        self._log("STOP_SCHEDULED", message)

        return self._success(message)

    def _chatclear(self, args):
        if len(args) != 1 or args[0].upper() != "CONFIRM":
            return self._error(
                "Konfirmasi penghapusan dengan /chatclear CONFIRM"
            )

        try:
            deleted = self.db.clear_messages()
        except Exception:
            return self._error("Gagal menghapus riwayat chat.")

        self._log(
            "CHAT_CLEARED",
            "%d pesan dihapus." % deleted
        )

        return self._success(
            "%d pesan berhasil dihapus." % deleted,
            action="chat_cleared",
            deleted=deleted
        )

    @staticmethod
    def _success(message, **extra):
        result = {
            "ok": True,
            "message": message
        }
        result.update(extra)
        return result

    @staticmethod
    def _error(message):
        return {
            "ok": False,
            "message": message
        }

    def close(self):
        self._cancel_stop()
