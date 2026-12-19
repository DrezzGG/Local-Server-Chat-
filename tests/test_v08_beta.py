import os
import sys
import tempfile
import unittest

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "..", "android", "app", "src", "main", "python")
)

from chat_db import ChatDB
from download_manager import validate_video_url
from admin_commands import AdminCommands
from chat_ui import CHAT_HTML


class DownloadUrlTests(unittest.TestCase):
    def test_accepts_supported_public_https_urls(self):
        self.assertTrue(validate_video_url("https://www.youtube.com/watch?v=abc"))
        self.assertTrue(validate_video_url("https://youtu.be/abc"))
        self.assertTrue(validate_video_url("https://www.tiktok.com/@user/video/123"))

    def test_rejects_unsafe_or_unknown_urls(self):
        self.assertFalse(validate_video_url("http://youtube.com/watch?v=abc"))
        self.assertFalse(validate_video_url("https://example.com/video"))
        self.assertFalse(validate_video_url("https://youtube.com.evil.test/watch?v=abc"))
        self.assertFalse(validate_video_url("file:///etc/passwd"))
        self.assertFalse(validate_video_url("https://user:pass@youtube.com/watch?v=abc"))


class ChatDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = ChatDB(self.temp.name)
        self.alice = self.db.register_user("Alice", "192.168.1.2")
        self.bob = self.db.register_user("Bob", "192.168.1.3")

    def tearDown(self):
        self.temp.cleanup()

    def test_global_history_is_persistent(self):
        saved = self.db.add_message("Alice", "Hello global", "global")
        messages, more = self.db.history(limit=10)
        self.assertFalse(more)
        self.assertEqual(messages[-1]["id"], saved["id"])
        self.assertEqual(messages[-1]["text"], "Hello global")

    def test_private_conversation_members_and_file_access(self):
        conversation = self.db.get_or_create_conversation(
            self.alice["user_id"], self.bob["user_id"]
        )
        members = self.db.conversation_members(conversation)
        self.assertEqual(set(members), {self.alice["user_id"], self.bob["user_id"]})

        self.db.add_file(
            file_id="a" * 32, sender="Alice", name="shared.bin",
            stored_name="a" * 32, size=12, conversation_id=conversation,
            sender_id=self.alice["user_id"], recipient_id=self.bob["user_id"]
        )
        self.assertTrue(self.db.file_allowed("a" * 32, self.alice["user_id"]))
        self.assertTrue(self.db.file_allowed("a" * 32, self.bob["user_id"]))

    def test_global_file_access_requires_authenticated_user_id(self):
        self.db.add_file(
            file_id="b" * 32, sender="Alice", name="public.bin",
            stored_name="b" * 32, size=5, conversation_id="global",
            sender_id=self.alice["user_id"], recipient_id="global"
        )
        self.assertTrue(self.db.file_allowed("b" * 32, self.bob["user_id"]))
        self.assertFalse(self.db.file_allowed("b" * 32, "unknown-user"))



class AdminCommandTests(unittest.TestCase):
    def test_allow_list_and_upload_limit(self):
        class Store:
            def __init__(self):
                self.limit = None
            def set_limit_mb(self, value):
                self.limit = value

        with tempfile.TemporaryDirectory() as folder:
            db = ChatDB(folder)
            store = Store()
            admin = AdminCommands(db, store)
            result = admin.execute("/limit 64")
            self.assertTrue(result["ok"])
            self.assertEqual(store.limit, 64)
            self.assertFalse(admin.execute("python -c print(1)")["ok"])
            self.assertFalse(admin.execute("/limit -1")["ok"])
            admin.close()



class ChatUiTests(unittest.TestCase):
    def test_global_room_and_clean_composer_are_present(self):
        self.assertIn('id="globalPin"', CHAT_HTML)
        self.assertIn('type:"global_message"', CHAT_HTML)
        self.assertIn('placeholder="Ketik pesan..."', CHAT_HTML)
        self.assertNotIn('placeholder="Ketik pesan... (/download', CHAT_HTML)

    def test_keyboard_resize_and_saved_login_are_present(self):
        self.assertIn("window.visualViewport", CHAT_HTML)
        self.assertIn('localStorage.getItem("drezz_username")', CHAT_HTML)
        self.assertIn("username=saved;", CHAT_HTML)


if __name__ == "__main__":
    unittest.main()
