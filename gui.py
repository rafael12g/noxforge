"""Loopback-only UI for NoxForge. Start with python gui.py."""
import http.client
import json
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import noxforge as nx

ROOT = Path(__file__).resolve().parent
LOCK = threading.Lock()


def dispatch(data):
    op = data["op"]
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
    if op == "chat":
        turns = data["history"]
        if not isinstance(turns, list) or any(
                set(t) != {"role", "content"} or t["role"] not in ("user", "assistant")
                or not isinstance(t["content"], str) for t in turns):
            raise ValueError("Invalid history")
        message = data["message"]
        if not isinstance(message, str) or not message.strip():
            raise ValueError("Empty message")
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
            result = dispatch(json.loads(self.rfile.read(size)))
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
    with server() as app:
        url = f"http://{app.host}/#{app.token}"
        print("Open locally:", url, "\nPress Ctrl+C to stop.")
        webbrowser.open(url)
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass
