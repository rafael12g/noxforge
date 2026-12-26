"""One reviewed starter model and an opt-in, loopback-only llama.cpp child."""
import ctypes
import errno
import sys
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import stat
import subprocess
import threading
import time
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import portable

REPO = "Qwen/Qwen2.5-0.5B-Instruct-GGUF"
FILE = "qwen2.5-0.5b-instruct-q4_k_m.gguf"
SHA = "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"
BASE = "https://huggingface.co/"
LOCK = threading.Lock()


class Redirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        url = urlsplit(newurl)
        host = url.hostname or ""
        if url.scheme != "https" or not (host == "huggingface.co" or
                host.endswith((".huggingface.co", ".hf.co"))):
            raise ValueError("Unexpected model download host.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, offset=0):
    headers = {"Range": f"bytes={offset}-"} if offset else {}
    return build_opener(Redirect()).open(Request(url, headers=headers), timeout=45)


def preview():
    with fetch(BASE + "api/models/" + REPO + "?blobs=true") as reply:
        meta = json.loads(reply.read(2_000_000))
    row = next((f for f in meta["siblings"] if f["rfilename"] == FILE), {})
    size = row.get("size")
    if (row.get("lfs", {}).get("sha256") != SHA or not re.fullmatch("[a-f0-9]{40}", meta["sha"])
            or meta.get("cardData", {}).get("license") != "apache-2.0"
            or type(size) is not int or not 400_000_000 < size < 550_000_000):
        raise ValueError("Publisher metadata changed. Download blocked.")
    return dict(revision=meta["sha"], size=size, sha256=SHA, license="Apache-2.0",
                path="Models/Chat/" + FILE)


def regular(path):
    info = path.lstat()
    if portable.linked(info) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("Expected a regular, unlinked file.")
    return info.st_size


def install(root, approved, progress=lambda n: None):
    with LOCK:
        plan = preview()
        if plan != approved:
            raise ValueError("Review updated metadata before downloading.")
        for folder in (root, root / "Chat"):
            folder.mkdir(exist_ok=True)
            if portable.linked(folder.lstat()) or not folder.is_dir():
                raise ValueError("Use regular model directories.")
        dest = folder / FILE
        if os.path.lexists(dest):
            raise ValueError("Model already exists. No file replaced.")
        part = folder / (FILE + ".part")
        offset = regular(part) if os.path.lexists(part) else None
        size = plan["size"]
        if (offset or 0) > size:
            raise ValueError("Oversized partial file. Move it aside before retrying.")
        if shutil.disk_usage(folder).free < size - (offset or 0):
            raise ValueError("Not enough free space.")
        with part.open("r+b" if offset is not None else "x+b") as out:
            done = offset or 0
            progress(done)
            if done < size:
                url = BASE + REPO + "/resolve/" + plan["revision"] + "/" + FILE
                with fetch(url, done) as reply:
                    if reply.status == 206:
                        if reply.headers.get("Content-Range") != f"bytes {done}-{size-1}/{size}":
                            raise ValueError("Unexpected resume range.")
                    elif reply.status == 200:
                        done = 0
                        out.truncate(0)
                    else:
                        raise ValueError("Unexpected download response.")
                    out.seek(done)
                    while done < size:
                        chunk = reply.read(min(1024 * 1024, size - done))
                        if not chunk:
                            raise ValueError("Interrupted. Retry to resume.")
                        out.write(chunk)
                        done += len(chunk)
                        progress(done)
            out.flush()
            os.fsync(out.fileno())
            out.seek(0)
            digest = hashlib.sha256()
            for chunk in iter(lambda: out.read(1024 * 1024), b""):
                digest.update(chunk)
            if digest.hexdigest() != SHA:
                raise ValueError("SHA-256 mismatch. Move the .part file aside before retrying.")
        try:
            publish(part, dest)
        except FileExistsError:
            raise ValueError("Destination now exists. Keeping partial file.") from None
        except OSError as exc:
            raise ValueError("Cannot rename safely on this volume. Verified .part retained.") from exc
        return plan


def publish(part, dest):
    """Atomic no-replace rename where possible, including on removable media."""
    if os.name == "nt":
        part.rename(dest)
        return
    args = (os.fsencode(part), os.fsencode(dest))
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        result = libc.renameat2(-100, args[0], -100, args[1], 1)  # RENAME_NOREPLACE
    elif sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        result = libc.renamex_np(*args, 4)  # RENAME_EXCL
    else:
        result = None
    if result == 0:
        return
    if result is not None:
        err = ctypes.get_errno()
        if err not in (errno.ENOSYS, errno.EINVAL, errno.ENOTSUP):
            raise OSError(err, os.strerror(err))
    os.link(part, dest)
    part.unlink()


def model_file(root, relative):
    if (not isinstance(relative, str) or not relative.lower().endswith(".gguf")
            or any(c in relative for c in ':\\\0') or not relative.isprintable()
            or re.search(r'-\d+-of-\d+\.gguf$', relative, re.I)):
        raise ValueError("Choose one standalone GGUF.")
    path = root
    if portable.linked(root.lstat()):
        raise ValueError("Linked Models folder.")
    for name in relative.split("/"):
        if name in ("", ".", "..") or name.endswith((" ", ".")):
            raise ValueError("Invalid model path.")
        path = path / name
        if portable.linked(path.lstat()):
            raise ValueError("Linked model path.")
    regular(path)
    with path.open("rb") as f:
        if f.read(4) != b"GGUF":
            raise ValueError("Invalid GGUF header.")
    return path.resolve()


class Runtime:
    def __init__(self):
        self.binary = self.child = self.alias = None
        self.lock = threading.Lock()
        self.closed = False

    def close(self):
        with self.lock:
            self.closed = True
        self.stop()

    def stop(self, expected=None):
        with self.lock:
            if expected is not None and self.child is not expected:
                return
            if self.child and self.child.poll() is None:
                self.child.terminate()
                try:
                    self.child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.child.kill()
                    self.child.wait()
            self.child = self.alias = None

    def start(self, root, relative, port=8080):
        with self.lock:
            if self.closed or not self.binary:
                raise ValueError("Start gui.py with --llama-server PATH first.")
            if self.child and self.child.poll() is None:
                raise ValueError("Stop the current SSD model first.")
            path = model_file(root, relative)
            with socket.socket() as probe:
                try:
                    probe.bind(("127.0.0.1", port))
                except OSError:
                    raise ValueError("Port occupied. Existing server left untouched.") from None
            self.alias = "ssd-" + secrets.token_hex(8)
            self.child = subprocess.Popen([str(self.binary), "-m", str(path), "--host",
                "127.0.0.1", "--port", str(port), "--alias", self.alias, "-c", "2048"],
                cwd=self.binary.parent, stdin=subprocess.DEVNULL)
            child, alias = self.child, self.alias
        try:
            deadline = time.monotonic() + 180
            while time.monotonic() < deadline:
                if child.poll() is not None:
                    raise ValueError("llama-server exited. Check terminal logs.")
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
                try:
                    conn.request("GET", "/v1/models")
                    response = conn.getresponse()
                    if response.status == 200:
                        rows = json.loads(response.read(65536))["data"]
                        if any(row["id"] == alias for row in rows) and child.poll() is None:
                            return alias
                except (OSError, http.client.HTTPException):
                    pass
                finally:
                    conn.close()
                time.sleep(.4)
            raise ValueError("Model not ready within 180 seconds.")
        except BaseException:
            self.stop(child)
            raise
