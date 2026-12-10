
r("Format: /unban [USER_ID]")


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
