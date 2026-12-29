import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import portable
import two_pc


class Transfer(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name) / "A"
        self.base.mkdir()
        portable.initialize(self.base)
        self.file = self.base / "Models" / "secret.gguf"
        self.file.write_bytes(b"fixture")

    def check_drive(self, *answers):
        inputs = iter(answers)
        with patch("builtins.print"):
            return two_pc.run(self.base, lambda _: next(inputs))

    def test_move(self):
        self.check_drive("1", "o")
        self.base = self.base.rename(self.base.parent / "B")
        result = self.check_drive("1", "n")
        self.assertIn("A: yes | B: no", result)
        self.assertNotIn("secret", result)

    def test_same_size(self):
        self.check_drive("1", "s")
        self.file.write_bytes(b"changed")
        self.assertIn("mismatch", self.check_drive("1"))
        self.file.write_bytes(b"fixture")
        self.assertIn("A: untested", self.check_drive("1", "y"))

    def test_bad_input(self):
        for args in [("0",), ("1", "bad")]:
            with self.assertRaises((ValueError, KeyError)):
                self.check_drive(*args)
        self.file.unlink()
        with self.assertRaises(ValueError):
            self.check_drive()

    def test_invalid_baseline(self):
        (self.base / "Workspace" / "two-pc-private.json").write_text("null")
        with self.assertRaises(ValueError):
            self.check_drive()
