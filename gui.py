"""Loopback-only UI for NoxForge. Start with python gui.py."""
import http.client
import json
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import noxforge as nx
import local_tools
import portable
import ssd
import argparse

ROOT = Path(__file__).resolve().parent
LOCK = threading.Lock()
ENGINE = ssd.Runtime()
RECEIVED = 0


def progress(n):
    global RECEIVED
    RECEIVED = n


def decode_stream(lines, v1):
    """Read Ollama NDJSON or single-line OpenAI-compatible SSE events."""
    for raw in lines:
        line = raw.decode("utf-8").strip()
        if not line or line.startswith((":", "event:", "id:")):
            continue
        if line.startswith("data:"):
            line = line[5:].strip()
        if v1 and line == "[DONE]":
            return
        obj = json.loads(line)
        if not isinstance(obj, dict) or "error" in obj:
            raise ValueError("Engine rejected the chat request.")
        if v1:
            if not obj.get("choices"):
                continue
            item = obj["choices"][0]
            text = (item.get("delta") or item.get("message") or {}).get("content")
            done = item.get("finish_reason") is not None
        else:
            text = obj.get("message", {}).get("content")
            done = obj.get("done") is True
        if text:
            if not isinstance(text, str):
                raise ValueError("Expected text.")
            yield text
        if done:
            return
    raise ValueError("Stream ended early.")


def stream_reply(port, model, messages):
    conn = http.client.HTTPConnection("127.0.0.1", port or nx.PORT, timeout=300)
    try:
        path = "/v1/chat/completions" if port else "/api/chat"
        body = json.dumps(dict(model=model, messages=messages, stream=True))
        conn.request("POST", path, body, {"Content-Type": "application/json"})
        with conn.getresponse() as response:
            if response.status != 200:
                raise ValueError("Model server rejected the request.")
            yield from decode_stream(response, bool(port))
    finally:
        conn.close()


def dispatch(data):
    op = data["op"]
    if op == "starter_progress":
        return RECEIVED
    if op in ("starter_preview", "starter_install"):
        try:
            if op == "starter_preview":
                return ssd.preview()
            return ssd.install(ROOT / "Models", data["plan"], progress)
        except (OSError, http.client.HTTPException) as exc:
            raise ValueError("Check SSD permissions, free space and Hugging Face connectivity. Retry to resume.") from exc
    if op == "ssd_run":
        try:
            return ENGINE.start(ROOT / "Models", data["path"])
        except OSError as exc:
            raise ValueError("Cannot open model or launch llama-server. Check paths and permissions.") from exc
    if op == "ssd_stop":
        ENGINE.stop()
        return True
    if op == "inventory":
        report = portable.inventory(ROOT / "Models")
        report["portable"] = local_tools.DATABASE == ROOT / "Workspace" / "chats.sqlite3"
        report["launcher"] = str(ENGINE.binary) if ENGINE.binary else None
        return report
    if op == "doctor":
        return local_tools.doctor()
    if op in ("store", "archives", "restore", "forget"):
        try:
            return local_tools.archive(data)
        except (local_tools.sqlite3.Error, OSError) as exc:
            raise ValueError("Cannot access the local chat database.") from exc
    if op == "reference":
        return [nx.read_report(ROOT / "results" / f"{side}.json")
                for side in ("forward", "reverse")]
    engine = data["engine"]
    port = None if engine == "ollama" else nx.SERVERS[engine]
    names = nx.v1_models(port) if port else list(nx.models())
    if op == "list":
        return names
    model = data["model"]
    if model not in names:
        raise ValueError("Refresh the model list and select a loaded text model.")
    if not port:
        nx.check(model)
    if op in ("chat", "stream"):
        turns = data["history"]
        if not isinstance(turns, list) or any(
                not isinstance(t, dict) or set(t) != {"role", "content"} or t["role"] not in ("user", "assistant")
                or not isinstance(t["content"], str) for t in turns):
            raise ValueError("Invalid history")
        message = data["message"]
        if not isinstance(message, str) or not message.strip():
            raise ValueError("Empty message")
        if op == "stream":
            return stream_reply(port, model, turns + [dict(role="user", content=message)])
        if port:
            return nx.v1_answer(port, model, turns, message)
        return nx.ask(model, turns, message, {})["message"]["content"]
    if op == "bench" and not port:
        if not LOCK.acquire(False):
            raise ValueError("A benchmark is already running.")
        try:
            return [nx.bench(model, order, 5) for order in ([1, 2], [2, 1])]
        finally:
            LOCK.release()
    raise ValueError("Unsupported action")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_data(self, code, payload, kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; "
                         "style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(payload)

    def send_stream(self, chunks):
        self.send_data(200, b"", "application/x-ndjson")
        try:
            seen = False
            for chunk in chunks:
                seen = True
                self.wfile.write(json.dumps({"text": chunk}).encode() + b"\n")
            if not seen:
                raise ValueError("Empty response")
            self.wfile.write(b'{"done":true}\n')
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (ValueError, KeyError, TypeError, IndexError, AttributeError,
                RecursionError, OSError, http.client.HTTPException):
            try:
                self.wfile.write(b'{"error":"Incomplete response. Check the engine and retry."}\n')
            except OSError:
                pass
        finally:
            chunks.close()

    def do_GET(self):
        if self.path != "/" or self.headers.get("Host") != self.server.host:
            return self.send_error(404)
        self.send_data(200, (ROOT / "ui.html").read_bytes(), "text/html")

    def do_POST(self):
        if (self.path != "/api" or self.headers.get("Host") != self.server.host
                or self.headers.get("Origin") != "http://" + self.server.host
                or self.headers.get("X-Session") != self.server.token):
            return self.send_error(403)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 512000:
                raise ValueError("Request too large. Start a new chat.")
            data = json.loads(self.rfile.read(size))
            result = dispatch(data)
            if data["op"] == "stream":
                return self.send_stream(result)
            body = json.dumps(result, allow_nan=False).encode()
        except (OSError, http.client.HTTPException):
            return self.send_data(503, b'{"error":"Server unavailable. Start the selected local engine and refresh."}')
        except (ValueError, KeyError, TypeError, IndexError, RecursionError) as exc:
            return self.send_data(400, json.dumps({"error": str(exc)}).encode())
        self.send_data(200, body)


def server():
    app = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    app.host = f"127.0.0.1:{app.server_port}"
    app.token = secrets.token_urlsafe(32)
    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--portable", action="store_true", help="Place saved snapshots beside the app")
    parser.add_argument("--llama-server", type=Path, help="Trusted local llama-server executable")
    args = parser.parse_args()
    if args.llama_server:
        binary = args.llama_server.resolve(strict=True)
        if not binary.is_file() or binary.name.lower() not in ("llama-server", "llama-server.exe"):
            parser.error("Choose a trusted llama-server or llama-server.exe")
        ENGINE.binary = binary
    if args.portable:
        portable.initialize(ROOT)
        local_tools.DATABASE = ROOT / "Workspace" / "chats.sqlite3"
        if local_tools.DATABASE.is_symlink():
            raise SystemExit("Use a regular snapshot database.")
    with server() as app:
        url = f"http://{app.host}/#{app.token}"
        print("Open locally:", url, "\nPress Ctrl+C to stop.")
        webbrowser.open(url)
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            ENGINE.close()
