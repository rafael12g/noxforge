import json
import unittest

from gui import decode_stream


class StreamingTests(unittest.TestCase):
    def test_native(self):
        chunks = [json.dumps({"message": {"content": c}, "done": False}).encode()
                  for c in ["Français", " ✓"]]
        chunks.append(b'{"done":true}')
        self.assertEqual("".join(decode_stream(chunks, False)), "Français ✓")

    def test_v1(self):
        chunks = [b": keepalive", b"", b'data: {"choices":[{"delta":{"role":"assistant"}}]}',
                  b'data: {"choices":[{"delta":{"content":"hi"}}]}', b"data: [DONE]"]
        self.assertEqual(list(decode_stream(chunks, True)), ["hi"])

    def test_truncation(self):
        with self.assertRaises(ValueError):
            list(decode_stream([b'{"done":false}'], False))

    def test_engine_error(self):
        with self.assertRaisesRegex(ValueError, "rejected"):
            list(decode_stream([b'data: {"error":"details"}'], True))


class VisionTests(unittest.TestCase):
    def test_wire_formats(self):
        import gui
        from unittest.mock import patch
        encoded = "/9j/2Q=="
        for engine in ("ollama", "llama.cpp", "vllm", "lmstudio"):
            with patch.object(gui.nx, "models", return_value=["test"]), \
                 patch.object(gui.nx, "v1_models", return_value=["test"]), \
                 patch.object(gui.nx, "check"), patch.object(gui, "stream_reply") as send:
                history = [dict(role="user", content="prior")]
                gui.dispatch(dict(op="stream", engine=engine, model="test", history=history,
                                  message="describe", image=encoded))
                self.assertEqual(len(history), 1)
                last = send.call_args.args[2][-1]
                if engine == "ollama":
                    self.assertEqual(last["images"], [encoded])
                else:
                    self.assertEqual(last["content"][1]["image_url"]["url"],
                                     "data:image/jpeg;base64," + encoded)

    def test_refuse_urls_invalid_and_oversize(self):
        from gui import vision_turn
        for data in ["https://example.org/a.jpg", "AAAA", "x"*300001, None, ""]:
            with self.assertRaises(ValueError):
                vision_turn("describe", data, True)
