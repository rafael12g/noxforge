import base64
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import local_tools
import ssd


class PrivateTests(unittest.TestCase):
    def test_envelope(self):
        def field(n):
            return base64.b64encode(bytes(n)).decode()
        box = dict(sealed=1, salt=field(16), iv=field(12), data=field(20))
        with tempfile.TemporaryDirectory() as d, patch.object(local_tools, "DATABASE", Path(d)/"db"):
            uid = local_tools.archive(dict(op="store", chat=box))
            self.assertEqual(local_tools.archive(dict(op="restore", id=uid)), box)
            self.assertIn("Encrypted", local_tools.archive(dict(op="archives"))[0][2])
            for bad in [dict(sealed=2), dict(iv=""), dict(salt="!"), dict(title="private")]:
                with self.assertRaises(ValueError):
                    local_tools.archive(dict(op="store", chat={**box, **bad}))

    def test_model_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            model = Path(d)/"test.gguf"
            model.write_bytes(b"GGUF fixture")
            runtime = ssd.Runtime()
            sha = hashlib.sha256(model.read_bytes()).hexdigest()
            runtime.verify_model(model, model.name, sha.upper())
            runtime.remember(dict(path="Models/test.gguf", sha256=sha))
            runtime.verify_model(model, model.name, None)
            model.write_bytes(b"GGUF changed")
            for value in (None, "invalid", hashlib.sha256(model.read_bytes()).hexdigest()):
                with self.assertRaises(ValueError):
                    runtime.verify_model(model, model.name, value)
