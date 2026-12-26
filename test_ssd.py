import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

import portable
import ssd


class TransferTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "Models"
        self.dest = self.root / "Chat" / ssd.FILE
        self.dest.parent.mkdir(parents=True)
        self.part = self.dest.with_suffix(".gguf.part")
        self.plan = dict(size=8, revision="a"*40)
        for obj in (patch.object(ssd, "preview", return_value=self.plan),
                    patch.object(ssd, "SHA", hashlib.sha256(b"GGUFdata").hexdigest())):
            obj.start()
            self.addCleanup(obj.stop)

    def transfer(self, data, status=200, span=None):
        response = io.BytesIO(data)
        response.status = status
        response.headers = {"Content-Range": span}
        with patch.object(ssd, "fetch", return_value=response) as fetch:
            ssd.install(self.root, self.plan)
            return fetch

    def test_resume(self):
        with self.assertRaisesRegex(ValueError, "Interrupted"):
            self.transfer(b"GGUF")
        self.assertEqual(portable.inventory(self.root)["files"], [])
        fetch = self.transfer(b"data", 206, "bytes 4-7/8")
        self.assertEqual(fetch.call_args.args[1], 4)
        self.assertEqual(self.dest.read_bytes(), b"GGUFdata")
        self.assertFalse(self.part.exists())

    def test_ignored_range(self):
        self.part.write_bytes(b"GG")
        self.transfer(b"GGUFdata")
        self.assertEqual(self.dest.read_bytes(), b"GGUFdata")

    def test_wrong_range(self):
        self.part.write_bytes(b"GG")
        with self.assertRaisesRegex(ValueError, "range"):
            self.transfer(b"UFdata", 206, "bytes 1-7/8")
        self.assertEqual(self.part.read_bytes(), b"GG")

    def test_digest(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.transfer(b"GGUFfake")
        self.assertFalse(self.dest.exists())

    def test_competing_writer(self):
        self.dest.write_bytes(b"existing")
        self.part.write_bytes(b"download")
        with self.assertRaises(FileExistsError):
            ssd.publish(self.part, self.dest)
        self.assertEqual(self.dest.read_bytes(), b"existing")
        self.assertEqual(self.part.read_bytes(), b"download")

    def test_existing(self):
        self.dest.write_bytes(b"mine")
        with self.assertRaisesRegex(ValueError, "exists"):
            self.transfer(b"GGUFdata")
        self.assertEqual(self.dest.read_bytes(), b"mine")

    def test_no_space(self):
        with patch.object(ssd.shutil, "disk_usage", return_value=Mock(free=0)):
            with self.assertRaisesRegex(ValueError, "space"):
                self.transfer(b"GGUFdata")
        self.assertFalse(self.part.exists())

    def test_revision_changed(self):
        with self.assertRaisesRegex(ValueError, "metadata"):
            ssd.install(self.root, dict(self.plan, revision="b"*40))

    def test_redirect(self):
        for url in ["http://huggingface.co/x", "https://evil.example/x", "https://127.0.0.1/x"]:
            with self.assertRaises(ValueError):
                ssd.Redirect().redirect_request(None, None, 302, "", {}, url)

    def test_paths(self):
        for name in ("../a.gguf", "C:/file.gguf", "/x.gguf", "a-00001-of-00002.gguf", "a.exe"):
            with self.assertRaises(ValueError):
                ssd.model_file(self.root, name)
        self.dest.write_bytes(b"fake")
        with self.assertRaisesRegex(ValueError, "header"):
            ssd.model_file(self.root, "Chat/" + ssd.FILE)

    def test_link(self):
        try:
            self.part.symlink_to(self.root / "unknown")
        except OSError:
            self.skipTest("No symlink support")
        with self.assertRaises(ValueError):
            self.transfer(b"GGUFdata")
        self.assertFalse((self.root / "unknown").exists())

    def test_runtime_requires_opt_in(self):
        with self.assertRaisesRegex(ValueError, "llama-server"):
            ssd.Runtime().start(self.root, "Chat/" + ssd.FILE)

    def test_port_in_use(self):
        engine = ssd.Runtime()
        engine.binary = Path("llama-server")
        self.dest.write_bytes(b"GGUFdata")
        with ssd.socket.socket() as sock, patch.object(ssd.subprocess, "Popen") as start:
            sock.bind(("127.0.0.1", 0))
            sock.listen()
            with self.assertRaisesRegex(ValueError, "occupied"):
                engine.start(self.root, "Chat/" + ssd.FILE, sock.getsockname()[1])
            start.assert_not_called()
