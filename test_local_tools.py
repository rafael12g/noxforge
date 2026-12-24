import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import local_tools as lt


class LocalTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        mock = patch.object(lt, "DATABASE", self.root / "private" / "test.sqlite3")
        mock.start()
        self.addCleanup(mock.stop)
        self.chat = dict(title="Café", model="test", engine="ollama",
                         turns=[dict(role="user", content="hello"),
                                dict(role="assistant", content="world")])

    def test_empty_no_write(self):
        self.assertEqual(lt.archive(dict(op="archives")), [])
        self.assertFalse(lt.DATABASE.exists())

    def test_snapshot_lifecycle(self):
        key = lt.archive(dict(op="store", chat=self.chat))
        self.assertEqual(lt.archive(dict(op="restore", id=key)), self.chat)
        self.assertEqual(lt.archive(dict(op="archives"))[0][2], "Café")
        self.assertEqual(lt.archive(dict(op="forget", id=key)), 1)
        with self.assertRaises(ValueError):
            lt.archive(dict(op="restore", id=key))

    def test_reject_partial(self):
        self.chat["turns"].pop()
        with self.assertRaises(ValueError):
            lt.archive(dict(op="store", chat=self.chat))

    def test_missing(self):
        with patch.object(lt, "ROOT", self.root), patch.object(lt.platform, "system", return_value="Other"):
            report = lt.doctor()
        self.assertIn("MODELS.md", report["Missing files"])
        self.assertNotIn(str(self.root), str(report))
        self.assertEqual(report["Graphics"], "Unknown")

    def test_windows(self):
        with (patch.object(lt.platform, "system", return_value="Windows"),
              patch.dict(lt.os.environ, {"SystemRoot": "Windows"}),
              patch.object(lt, "run", return_value='{"cpu":"Test","gpu":["Intel","AMD"],"ram":25769803776}')):
            result = lt.doctor()
        self.assertEqual(result["Graphics"], "Intel / AMD")
        self.assertEqual(result["System RAM"], "24.0 GiB")

    def test_real_install(self):
        self.assertEqual(lt.doctor()["Missing files"], "None")
