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
