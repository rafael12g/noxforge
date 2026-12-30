"""Loopback-only UI for NoxForge. Start with python gui.py."""
import base64
import http.client
import json
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import noxforge as nx
import local_tools
import gpu_memory
import portable
import ssd
import engines
import argparse

ROOT = Path(__file__).resolve().parent
LOCK = threading.Lock()
ENGINE = ssd.Runtime()
PACKAGES = engines.Manager()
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


def stream_lines(response):
    remaining = 16 * 1024 * 1024
    while True:
        line = response.readline(min(remaining, 1024 * 1024) + 1)
        if not line:
            return
        remaining -= len(line)
        if remaining < 0 or len(line) > 1024 * 1024:
            raise ValueError("Stream limit reached.")
        yield line


def stream_reply(port, model, messages):
    conn = http.client.HTTPConnection("127.0.0.1", port or nx.PORT, timeout=300)
    try:
        path = "/v1/chat/completions" if port else "/api/chat"
        body = json.dumps(dict(model=model, messages=messages, stream=True))
        conn.request("POST", path, body, {"Content-Type": "application/json"})
        with conn.getresponse() as response:
            if response.status != 200:
                raise ValueError("Model server rejected the request.")
            yield from decode_stream(stream_lines(response), bool(port))
    finally:
        conn.close()


def vision_turn(message, image, v1):
    if not isinstance(image, str) or not 0 < len(image) <= 300000:
        raise ValueError("Invalid image size.")
    raw = base64.b64decode(image, validate=True)
    if not raw.startswith(b"\xff\xd8\xff") or not raw.endswith(b"\xff\xd9"):
        raise ValueError("Expected JPEG data.")
    if not v1:
        return dict(role="user", content=message, images=[image])
    return dict(role="user", content=[
        dict(type="text", text=message),
        dict(type="image_url", image_url=dict(url="data:image/jpeg;base64," + image))])


def dispatch(data):
    op = data["op"]
    if op == "starter_progress":
        return RECEIVED
    if op in ("bundle_list", "bundle_install", "hub_search", "hub_files", "hub_install"):
        try:
            if op == "bundle_list":
                return ssd.bundle_plans(data["repo"])
            if op == "bundle_install":
                return ssd.install_bundle(ROOT / "Models", data["plan"], progress, ENGINE.remember)
            if op == "hub_search":
                return ssd.hub_search(data["query"])
            if op == "hub_files":
                return ssd.hub_files(data["repo"], data["group"])
            return ENGINE.remember(ssd.hub_install(ROOT / "Models", data["plan"], progress))
        except (OSError, http.client.HTTPException) as exc:
            raise ValueError("Check Hugging Face connectivity, access and SSD space. Retry to resume.") from exc
    if op in ("starter_preview", "starter_install"):
        try:
            if op == "starter_preview":
                return ssd.preview()
            return ENGINE.remember(ssd.install(ROOT / "Models", data["plan"], progress))
        except (OSError, http.client.HTTPException) as exc:
            raise ValueError("Check SSD permissions, free space and Hugging Face connectivity. Retry to resume.") from exc
    if op == "runtime_install":
        binary = PACKAGES.install(ROOT, data["name"], data["cached"])
        ENGINE.register(binary)
        return str(binary)
    if op == "ssd_run":
        try:
            return ENGINE.start(ROOT / "Models", data["path"], runtime=data.get("runtime", 0),
                                layers=data.get("layers"), expected=data.get("expected"), projector=data.get("projector"))
        except OSError as exc:
            raise ValueError("Cannot open model or launch llama-server. Check paths and permissions.") from exc
    if op == "ssd_stop":
        ENGINE.stop()
        return True
    if op == "inventory":
        report = portable.inventory(ROOT / "Models")
        report["packages"] = PACKAGES.catalog(ROOT)
        report["gpus"] = gpu_memory.snapshot()
        report["ram"] = local_tools.host_memory()
        report["portable"] = local_tools.DATABASE == ROOT / "Workspace" / "chats.sqlite3"
        report["launcher"] = str(ENGINE.binary) if ENGINE.binary else None
        report["runtimes"] = [str(p) for p in ENGINE.binaries()]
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
            turn = (vision_turn(message, data["image"], bool(port)) if "image" in data
                    else dict(role="user", content=message))
            return stream_reply(port, model, turns + [turn])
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
    timeout = 30
    server_version = "NoxForge"
    sys_version = ""

    def log_message(self, *args):
        pass

    def send_data(self, code, payload, kind="application/json", nonce=None):
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        script = f"'nonce-{nonce}'" if nonce else "'none'"
        self.send_header("Content-Security-Policy", f"default-src 'none'; script-src {script}; form-action 'none'; "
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
        if self.path != "/" or self.headers.get_all("Host") != [self.server.host]:
            return self.send_error(404)
        nonce = secrets.token_hex(24)
        page = (ROOT / "ui.html").read_bytes()
        page = page.replace(b"<script>", f'<script nonce="{nonce}">'.encode(), 1)
        self.send_data(200, page, "text/html", nonce)

    def do_POST(self):
        tokens = self.headers.get_all("X-Session", [])
        if (self.path != "/api" or self.headers.get_all("Host") != [self.server.host]
                or self.headers.get_all("Origin") != ["http://" + self.server.host]
                or len(tokens) != 1 or not tokens[0].isascii()
                or not secrets.compare_digest(tokens[0], self.server.token)):
            return self.send_error(403)
        if (len(self.headers.get_all("Content-Type", [])) != 1
                or self.headers.get_content_type() != "application/json"):
            return self.send_error(415)
        lengths = self.headers.get_all("Content-Length", [])
        if (len(lengths) != 1 or "Transfer-Encoding" in self.headers
                or not lengths[0].isascii() or not lengths[0].isdigit() or len(lengths[0]) > 9):
            return self.send_error(400)
        try:
            size = int(lengths[0])
            if not 0 < size <= 512000:
                raise ValueError("Request too large. Start a new chat.")
            body = self.rfile.read(size)
            if len(body) != size:
                raise ValueError("Incomplete request.")
            data = json.loads(body)
            if not isinstance(data, dict) or not isinstance(data.get("op"), str):
                raise ValueError("Expected a JSON operation.")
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
    parser.add_argument("--llama-server", type=Path, action="append", default=[],
                        help="Trusted local llama-server executable (repeat for multiple builds)")
    parser.add_argument("--no-browser", action="store_true", help="Print the local URL without opening it")
    args = parser.parse_args()
    for candidate in args.llama_server:
        binary = candidate.resolve(strict=True)
        if not binary.is_file() or binary.name.lower() not in ("llama-server", "llama-server.exe"):
            parser.error("Choose a trusted llama-server or llama-server.exe")
        ENGINE.register(binary)
    if args.portable:
        portable.initialize(ROOT)
        local_tools.DATABASE = ROOT / "Workspace" / "chats.sqlite3"
        if local_tools.DATABASE.is_symlink():
            raise SystemExit("Use a regular snapshot database.")
    with server() as app:
        url = f"http://{app.host}/#{app.token}"
        print("Open locally:", url, "\nPress Ctrl+C to stop.", flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            ENGINE.close()
            PACKAGES.close()
