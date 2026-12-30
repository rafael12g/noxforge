import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

import travel_pack as tp


class TransferTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src, self.dst = (Path(tmp.name)/name for name in ("SSD A", "SSD B"))
        self.dst.mkdir()
        (self.src/"Chat").mkdir(parents=True)
        self.name = "Chat/été test.gguf"
        (self.src/self.name).write_bytes(b"GGUFtest")
        self.plan = dict(type="noxforge-pack-v1", files=[dict(path=self.name, size=8)])

    def test_preview_copy_retry_conflict(self):
        self.plan["files"] *= 2
        tp.transfer(self.src, self.dst, self.plan)
        self.assertFalse(list(self.dst.iterdir()))
        tp.transfer(self.src, self.dst, self.plan, True)
        with patch.object(tp.ssd, "publish") as publish:
            tp.transfer(self.src, self.dst, self.plan, True)
            publish.assert_not_called()
        dst = self.dst/self.name
        self.assertEqual(dst.read_bytes(), b"GGUFtest")
        dst.write_bytes(b"GGUFdiff")
        with self.assertRaises(ValueError):
            tp.transfer(self.src, self.dst, self.plan, True)
        self.assertEqual(dst.read_bytes(), b"GGUFdiff")

    def test_missing_part(self):
        name = "test-00001-of-00002.safetensors"
        (self.src/name).write_bytes(b"test")
        self.plan["files"].append(dict(path=name, size=4))
        with self.assertRaisesRegex(ValueError, "shard"):
            tp.transfer(self.src, self.dst, self.plan, True)
        self.assertFalse(list(self.dst.iterdir()))

    def test_guardrails(self):
        with patch.object(tp.shutil, "disk_usage", return_value=Mock(free=0)):
            with self.assertRaisesRegex(ValueError, "space"):
                tp.transfer(self.src, self.dst, self.plan, True)
        with self.assertRaises(ValueError):
            tp.transfer(self.src, self.src/"Chat", self.plan, True)
        for name in ["../other.gguf", str(self.src/self.name),self.name]:
            self.plan["files"] = [dict(path=name, size=9)]
            with self.assertRaises(ValueError):
                tp.transfer(self.src, self.dst, self.plan, True)
        self.assertFalse(list(self.dst.iterdir()))

    def test_link(self):
        try:
            os.symlink(self.src/"Chat", self.dst/"Chat", target_is_directory=True)
        except OSError:
            self.skipTest("No link permissions")
        with self.assertRaises(ValueError):
            tp.transfer(self.src, self.dst, self.plan, True)

    def test_bad_readback(self):
        with patch.object(tp, "digest", side_effect=[b"a", b"b"]):
            with self.assertRaisesRegex(ValueError,"verification"):
                tp.transfer(self.src, self.dst, self.plan, True)
        self.assertFalse(list((self.dst/"Chat").iterdir()))
