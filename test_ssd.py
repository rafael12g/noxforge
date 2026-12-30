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

    def test_runtime_choices(self):
        engine = ssd.Runtime()
        engine.binary = Path("cpu/llama-server")
        gpu = Path("vulkan/llama-server")
        engine.alternatives.append(gpu)
        self.assertEqual(engine.launch_args(0, None), (engine.binary, []))
        self.assertEqual(engine.launch_args(1, 12), (gpu, ["-ngl", "12"]))
        self.assertEqual(engine.launch_args(0, 0), (engine.binary, ["-ngl", "0"]))
        for index in (-1, 2, True, "other/llama-server"):
            with self.assertRaises(ValueError):
                engine.launch_args(index, None)
        for layers in (True, -1, 1000, 3.5, "--port"):
            with self.assertRaises(ValueError):
                engine.launch_args(1, layers)

    def test_vision_projector(self):
        engine = ssd.Runtime()
        engine.binary = Path("llama-server")
        self.dest.write_bytes(b"GGUFdata")
        projector = self.root / "mmproj-test.gguf"
        projector.write_bytes(b"GGUFprojector")
        with patch.object(engine, "verify"), patch.object(ssd.subprocess, "Popen",
                side_effect=OSError("stop before execution")) as proc:
            for name in ("../mmproj-test.gguf", "Chat/" + ssd.FILE, "mmproj-x.txt"):
                with self.assertRaises(ValueError):
                    engine.start(self.root, "Chat/" + ssd.FILE, 0, projector=name)
            proc.assert_not_called()
            with self.assertRaisesRegex(OSError, "stop before execution"):
                engine.start(self.root, "Chat/" + ssd.FILE, 0, projector=projector.name)
            self.assertEqual(proc.call_args.args[0][-2:], ["--mmproj", str(projector.resolve())])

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


class BundleTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "Models"
        self.repo = "demo/weights"
        self.names = [f"Q4/model-{i:05}-of-00003.gguf" for i in range(1, 4)]
        self.payload = b"GGUFtest"
        self.meta = dict(id=self.repo, sha="a"*40, siblings=[
            dict(rfilename=n, size=8, lfs=dict(sha256=hashlib.sha256(self.payload).hexdigest()))
            for n in self.names])
        m = patch.object(ssd, "_metadata", return_value=self.meta)
        m.start()
        self.addCleanup(m.stop)

    def test_split_transfer_and_retry(self):
        plan, = ssd.bundle_plans(self.repo)
        self.assertEqual(plan["size"], 24)
        def get(url, offset):
            self.assertIn("/Q4/model-", url)
            reply = io.BytesIO(self.payload)
            reply.status = 200
            return reply
        runtime = ssd.Runtime()
        with patch.object(ssd, "fetch", side_effect=get) as fetch:
            for _ in range(2):
                self.assertEqual(ssd.install_bundle(self.root, plan, Mock(), runtime.remember), 24)
            self.assertEqual(fetch.call_count, 3)
        first = sorted(runtime.downloads)[0]
        parts = ssd.launch_files(self.root, first)
        self.assertEqual(len(parts), 3)
        with self.assertRaises(ValueError):
            ssd.launch_files(self.root, parts[1][0])
        parts[1][1].write_bytes(b"GGUFbad!")
        with self.assertRaises(ValueError):
            ssd.install_bundle(self.root, plan, Mock(), runtime.remember)
        parts[1][1].unlink()
        with self.assertRaises(OSError):
            ssd.launch_files(self.root, first)

    def test_incomplete_or_changed(self):
        plan, = ssd.bundle_plans(self.repo)
        self.meta["siblings"].pop()
        self.assertEqual(ssd.bundle_plans(self.repo), [])
        with self.assertRaises(ValueError):
            ssd.install_bundle(self.root, plan, Mock(), Mock())
        self.assertFalse(self.root.exists())

    def test_data_only(self):
        self.meta["siblings"] = [dict(rfilename=n, size=8, lfs=dict(sha256="b"*64))
                                 for n in ["../bad.onnx","unsafe.py","x.bin","unet/weights.safetensors",
                                           "model.onnx","text/config.json","CON/data.json"]]
        plan, = ssd.bundle_plans(self.repo)
        self.assertEqual([x["file"] for x in plan["files"]],
                         ["model.onnx","text/config.json","unet/weights.safetensors"])
        self.assertNotIn(".gguf", plan["label"])

    def test_solar_shard_count(self):
        rows = [dict(rfilename=f"model-{i:05d}-of-00094.safetensors", size=2048,
                     lfs=dict(sha256="c"*64)) for i in range(1,95)]
        self.meta["siblings"] = rows
        plan, = ssd.bundle_plans(self.repo)
        self.assertEqual(len(plan["files"]), 94)
        rows.pop(2)
        self.assertEqual(ssd.bundle_plans(self.repo), [])

    def test_whole_bundle_space(self):
        plan, = ssd.bundle_plans(self.repo)
        with patch.object(ssd.shutil, "disk_usage", return_value=Mock(free=16)), patch.object(ssd, "fetch") as get:
            with self.assertRaisesRegex(ValueError, "space"):
                ssd.install_bundle(self.root, plan, Mock(), Mock())
            get.assert_not_called()
