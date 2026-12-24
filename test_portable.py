import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import portable
import local_tools


class PortableTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "drive A"
        self.root.mkdir()

    def test_move(self):
        portable.initialize(self.root)
        model = self.root / "Models/Chat/Écho-Q4_K_M.GGUF"
        model.parent.mkdir()
        model.write_bytes(b"fixture")
        snapshot = dict(title="test", engine="ollama", model="fixture",
                        turns=[dict(role="user", content="one"), dict(role="assistant", content="two")])
        with patch.object(local_tools, "DATABASE", self.root / "Workspace/chats.sqlite3"):
            key = local_tools.archive(dict(op="store", chat=snapshot))
        before = portable.inventory(self.root / "Models")
        new = self.root.rename(self.root.with_name("drive B"))
        portable.initialize(new)
        after = portable.inventory(new / "Models")
        self.assertEqual(before["files"], after["files"])
        self.assertEqual(after["files"][0], dict(path="Chat/Écho-Q4_K_M.GGUF", group="Chat",
                                                 size=7, format="GGUF", quant="Q4_K_M"))
        with patch.object(local_tools, "DATABASE", new / "Workspace/chats.sqlite3"):
            self.assertEqual(local_tools.archive(dict(op="restore", id=key)), snapshot)

    def test_empty(self):
        self.assertFalse(portable.inventory(self.root / "Models")["exists"])
        self.assertFalse((self.root / "Models").exists())

    def test_ignore_unrelated(self):
        (self.root / "notes.txt").touch()
        (self.root / "a.onnx").touch()
        rows = portable.inventory(self.root)["files"]
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0]["quant"])

    def test_symlink(self):
        try:
            (self.root / "link").symlink_to(self.root, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks unavailable")
        self.assertEqual(portable.inventory(self.root)["skipped"], 1)
