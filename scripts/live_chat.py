"""Verify the GUI HTTP bridge against an installed local text model."""
import http.client
import json
import sys
import threading

import gui

with gui.server() as app:
    threading.Thread(target=app.serve_forever, daemon=True).start()
    try:
        messages = []
        for prompt in ("Reply with the single word hello.", "Repeat your previous reply."):
            conn = http.client.HTTPConnection(app.host, timeout=120)
            body = dict(op="stream", engine="ollama", model=sys.argv[1],
                        message=prompt, history=messages)
            conn.request("POST", "/api", json.dumps(body),
                         {"Origin": "http://" + app.host, "X-Session": app.token})
            with conn.getresponse() as response:
                assert response.status == 200
                parts = [json.loads(line) for line in response]
                assert parts[-1] == {"done": True}
                text = "".join(p["text"] for p in parts[:-1])
                assert text.strip()
                print("Text chunks:", len(parts) - 1)
                messages.extend([dict(role="user", content=prompt),
                                 dict(role="assistant", content=text)])
            conn.close()
    finally:
        app.shutdown()
