import base64
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cryptography.fernet import InvalidToken

import crypto
import interface
import main
import sq


class CryptoTests(unittest.TestCase):
    def test_encrypt_and_decrypt(self):
        salt = base64.b64decode(crypto.genSalt())
        key = crypto.genKey(salt, "strong-master-password")

        encrypted = crypto.encryptData(key, "secret password")
        decrypted = crypto.decryptData(key, encrypted)

        self.assertEqual(decrypted, b"secret password")

    def test_wrong_key_fails(self):
        salt = base64.b64decode(crypto.genSalt())
        key = crypto.genKey(salt, "first-password")
        wrong_key = crypto.genKey(salt, "other-password")
        encrypted = crypto.encryptData(key, "secret")

        with self.assertRaises(InvalidToken):
            crypto.decryptData(wrong_key, encrypted)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        self.db_patch = patch.object(sq, "DB_PATH", self.db_path)
        self.db_patch.start()
        sq.createTable()

    def tearDown(self):
        self.db_patch.stop()
        self.temp_dir.cleanup()

    def test_add_find_remove_and_clear(self):
        sq.addElement([("email", "alice", "encrypted")])

        self.assertEqual(sq.findTag("email"), [("email", "alice")])
        self.assertEqual(sq.findPass("email", "alice"), "encrypted")
        self.assertTrue(sq.removeElement("email", "alice"))
        self.assertEqual(sq.findTag("email"), [])

        sq.addElement([("email", "bob", "encrypted-bob")])
        sq.clearTable()
        self.assertEqual(sq.findTag("email"), [])

    def test_duplicate_entry_is_rejected(self):
        sq.addElement([("email", "alice", "first")])

        with self.assertRaises(sq.DuplicateEntryError):
            sq.addElement([("email", "alice", "second")])

    def test_ensure_unique_entries_creates_index(self):
        sq.ensureUniqueEntries()

        con = sqlite3.connect(self.db_path)
        try:
            indexes = con.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='index' AND name='idx_movie_tag_log'"
            ).fetchall()
        finally:
            con.close()

        self.assertEqual(indexes, [("idx_movie_tag_log",)])


class CredentialsTests(unittest.TestCase):
    def test_read_credentials_rejects_invalid_salt(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "data.ini"
            config_path.write_text("%%%not-base64%%%\nverifier\n", encoding="ascii")

            with patch.object(main, "CONFIG_PATH", config_path):
                with self.assertRaises(ValueError):
                    main.readCredentials()

    def test_read_credentials_rejects_missing_fields(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "data.ini"
            config_path.write_text("c2FsdA==\n\n", encoding="ascii")

            with patch.object(main, "CONFIG_PATH", config_path):
                with self.assertRaises(ValueError):
                    main.readCredentials()


class InterfaceTests(unittest.TestCase):
    def test_wait_for_enter_waits_for_user_input(self):
        with patch.object(interface.console, "input") as console_input:
            interface.waitForEnter("Continue?")

        console_input.assert_called_once_with("[dim]Continue?[/dim]")

    def test_add_pass_rejects_empty_fields(self):
        with patch.object(interface.Prompt, "ask", side_effect=["", "alice", "secret"]):
            with self.assertRaises(ValueError):
                interface.addPass()

    def test_ask_number_rejects_text(self):
        with patch.object(interface.Prompt, "ask", return_value="not-a-number"):
            self.assertIsNone(main.askNumber("Choose", 3))

    def test_ask_number_accepts_valid_range(self):
        with patch.object(interface.Prompt, "ask", return_value="2"):
            self.assertEqual(main.askNumber("Choose", 3), 2)


if __name__ == "__main__":
    unittest.main()
