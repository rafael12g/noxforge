import http.client
import io
import os
import re
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import gui
import local_tools
import noxforge
import ssd


class LocalUI(unittest.TestCase):
    def setUp(self):
        app = self.app = gui.server()
        worker = threading.Thread(target=app.serve_forever, args=(0.02,))
        worker.start()
        self.addCleanup(app.server_close)
        self.addCleanup(worker.join)
        self.addCleanup(app.shutdown)

    def request(self, method="POST", body=b'{"op":"starter_progress"}', **headers):
        conn = http.client.HTTPConnection(self.app.host, timeout=4)
        self.addCleanup(conn.close)
        h = {"Origin": "http://" + self.app.host, "Content-Type": "application/json",
             "X-Session": self.app.token}
        h.update(headers)
        conn.request(method, "/" if method == "GET" else "/api", body, h)
        response = conn.getresponse()
        return response.status, response.headers, response.read()

    def test_api_contract(self):
        self.assertEqual(self.request()[0], 200)
        for key in ("Host", "Origin", "X-Session"):
            self.assertEqual(self.request(**{key: "invalid"})[0], 403)
        self.assertEqual(self.request(**{"Content-Type": "text/plain"})[0], 415)
        self.assertEqual(self.request(body=b"[]")[0], 400)

    def test_document(self):
        nonces = set()
        for _ in range(2):
            status, headers, body = self.request("GET", None)
            self.assertEqual(status, 200)
            nonce = re.search(rb'<script nonce="([a-f0-9]+)">', body)[1].decode()
            self.assertIn("script-src 'nonce-" + nonce + "'", headers["Content-Security-Policy"])
            self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
            self.assertNotIn(self.app.token.encode(), body)
            nonces.add(nonce)
        self.assertEqual(len(nonces), 2)


class Storage(unittest.TestCase):
    def test_runtime_identity(self):
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "llama-server"
            binary.write_bytes(b"fixture")
            engine = ssd.Runtime()
            engine.register(binary)
            engine.verify(binary)
            binary.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                engine.verify(binary)
            with self.assertRaises(ValueError):
                engine.register(binary)

    @unittest.skipIf(os.name == "nt", "symlink permissions vary on Windows")
    def test_snapshot_paths(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "chat.db"
            with patch.object(local_tools, "DATABASE", db):
                local_tools.check_storage()
                for suffix in ("", "-journal", "-wal", "-shm"):
                    link = Path(str(db) + suffix)
                    link.symlink_to(Path(folder) / "missing")
                    with self.assertRaises(ValueError):
                        local_tools.archive({"op": "archives"})
                    link.unlink()

    def test_limits(self):
        self.assertEqual(noxforge.bounded_json(io.BytesIO(b"[]"), 2), [])
        with self.assertRaises(ValueError):
            noxforge.bounded_json(io.BytesIO(b"[ ]"), 2)
        with self.assertRaises(ValueError):
            list(gui.stream_lines(io.BytesIO(b"x" * (1024**2 + 1))))
