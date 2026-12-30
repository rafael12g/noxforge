"""Exercise the actual launcher from a moved ZIP with no Python on PATH."""
import http.client
import json
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import urlsplit
import zipfile


def check(folder, expected):
    env = dict(os.environ, PATH=os.path.join(os.environ["SystemRoot"], "System32"))
    proc = subprocess.Popen([os.environ["COMSPEC"], "/d", "/c", "Start-SSD.cmd --no-browser"],
                            cwd=folder, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, text=True)
    try:
        line = proc.stdout.readline()
        if not line.startswith("Open locally: "):
            raise RuntimeError("Launcher did not start")
        url = urlsplit(line.split()[-1])
        assert url.hostname == "127.0.0.1" and url.fragment
        client = http.client.HTTPConnection(url.netloc, timeout=15)
        client.request("GET", "/")
        assert b"hostRam" in client.getresponse().read()
        for op in ("reference", "inventory"):
            client.request("POST", "/api", json.dumps({"op": op}),
                           {"Origin": "http://" + url.netloc, "X-Session": url.fragment,
                            "Content-Type": "application/json"})
            response = client.getresponse()
            assert response.status == 200
            data = json.loads(response.read())
            if op == "reference":
                assert len(data) == 2 and all(r["model"] == "qwen2.5:0.5b" for r in data)
        assert data["portable"] and (folder / "Workspace").is_dir()
        assert [f["path"] for f in data["files"]] == expected
        assert {item["name"] for item in data["packages"]} == {"CPU", "Vulkan", "CUDA 12.4"}
        if os.environ.get("CHECK_RUNTIME") == "1":
            if not expected:
                repo = "Qwen/Qwen2.5-0.5B-Instruct-GGUF"
                for payload in (dict(op="hub_search", query="Qwen2.5-0.5B-Instruct-GGUF"),
                                dict(op="hub_files", repo=repo, group="Chat")):
                    client.request("POST", "/api", json.dumps(payload),
                                   {"Origin": "http://" + url.netloc, "X-Session": url.fragment,
                                    "Content-Type": "application/json"})
                    rows = json.loads(client.getresponse().read())
                    assert isinstance(rows, list) and rows, rows
                    print(payload["op"], len(rows))
            for plan in data["packages"]:
                if plan["name"] not in ("CPU", "Vulkan"):
                    continue
                client.close()
                client = http.client.HTTPConnection(url.netloc, timeout=150)
                assert plan["cached"] == bool(expected)
                payload = dict(op="runtime_install", name=plan["name"], cached=plan["cached"])
                client.request("POST", "/api", json.dumps(payload),
                               {"Origin": "http://" + url.netloc, "X-Session": url.fragment,
                                "Content-Type": "application/json"})
                result = json.loads(client.getresponse().read())
                assert isinstance(result, str) and Path(result).is_file(), result
                print(plan["name"], "verified", "offline" if expected else "online")
        client.close()
    finally:
        if proc.poll() is None:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], check=True)
        proc.wait(timeout=10)


def verify_import(folder):
    result = subprocess.run([folder / "runtime" / "python.exe", "-B", "noxforge.py", "import-llama",
                             "examples/llama-bench.json"], cwd=folder, capture_output=True, timeout=30)
    assert result.returncode == 0 and b"### Token generation" in result.stdout, (result.stdout, result.stderr)


def verify_pair(folder, expected):
    result = subprocess.run([os.environ["COMSPEC"], "/d", "/c", "Check-SSD.cmd"],
                            cwd=folder, input=b"1\ns\nx\n", capture_output=True, timeout=30)
    assert expected in result.stdout, (result.stdout, result.stderr)


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / "SSD test"
    with zipfile.ZipFile("NoxForge-Windows-x64.zip") as archive:
        archive.extractall(root)
    check(root, [])
    verify_import(root)
    (root / "Models" / "example.gguf").write_bytes(b"fixture")
    verify_pair(root, b"Reference saved")
    moved = root.rename(root.with_name("Moved SSD"))
    check(moved, ["example.gguf"])
    verify_pair(moved, b"A: untested | B: untested")
