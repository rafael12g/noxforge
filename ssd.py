"""Public GGUF discovery, a reviewed starter model and an opt-in, loopback-only llama.cpp child."""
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
from urllib.parse import urlencode, urlsplit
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
        return _transfer(root, plan, progress, REPO, FILE, "Chat", FILE, SHA)


def _transfer(root, plan, progress, repo, remote, group, filename, expected):
    for folder in (root, root / group):
        folder.mkdir(exist_ok=True)
        if portable.linked(folder.lstat()) or not folder.is_dir():
            raise ValueError("Use regular model directories.")
    dest = folder / filename
    if os.path.lexists(dest):
        raise ValueError("Model already exists. No file replaced.")
    part = folder / (filename + ".part")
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
            url = BASE + repo + "/resolve/" + plan["revision"] + "/" + remote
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
        if filename.lower().endswith(".gguf") and out.read(4) != b"GGUF":
            raise ValueError("Invalid GGUF header. Move the .part file aside before retrying.")
        out.seek(0)
        verify_stream(out, expected, size)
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


def model_file(root, relative, *, shard=False):
    if (not isinstance(relative, str) or not relative.lower().endswith(".gguf")
            or any(c in relative for c in ':\\\0') or not relative.isprintable()
            or not shard and re.search(r'-\d+-of-\d+\.gguf$', relative, re.I)):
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
        self.alternatives = []
        self.approved = {}
        self.downloads = {}

    def remember(self, plan):
        with self.lock:
            self.downloads[plan["path"].removeprefix("Models/")] = plan["sha256"]
        return plan

    def verify_model(self, path, relative, expected):
        pinned = self.downloads.get(relative)
        if expected is not None:
            if not isinstance(expected, str) or not re.fullmatch("[a-fA-F0-9]{64}", expected):
                raise ValueError("Expected a complete SHA-256 digest.")
            expected = expected.lower()
            if pinned and pinned != expected:
                raise ValueError("Digest differs from the verified download.")
        expected = pinned or expected
        if expected and self.fingerprint(path).hex() != expected:
            raise ValueError("Model SHA-256 mismatch. Launch cancelled.")

    @staticmethod
    def fingerprint(binary):
        regular(binary)
        digest = hashlib.sha256()
        with binary.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.digest()

    def register(self, binary):
        with self.lock:
            if binary in self.approved:
                self.verify(binary)
                return
            self.approved[binary] = self.fingerprint(binary)
            if self.binary is None:
                self.binary = binary
            else:
                self.alternatives.append(binary)

    def verify(self, binary):
        if binary not in self.approved or self.fingerprint(binary) != self.approved[binary]:
            raise ValueError("Runtime changed. Verify its source before restarting NoxForge.")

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

    def binaries(self):
        return [self.binary, *self.alternatives] if self.binary else []

    def launch_args(self, runtime, layers):
        builds = self.binaries()
        if type(runtime) is not int or not 0 <= runtime < len(builds):
            raise ValueError("Choose a trusted runtime configured at startup.")
        if layers is not None and (type(layers) is not int or not 0 <= layers <= 999):
            raise ValueError("GPU layers must be an integer from 0 to 999.")
        return builds[runtime], [] if layers is None else ["-ngl", str(layers)]

    def start(self, root, relative, port=8080, *, runtime=0, layers=None, expected=None, projector=None):
        with self.lock:
            if self.closed or not self.binary:
                raise ValueError("Start gui.py with --llama-server PATH first.")
            if self.child and self.child.poll() is None:
                raise ValueError("Stop the current SSD model first.")
            binary, extra = self.launch_args(runtime, layers)
            if projector is not None:
                if not isinstance(projector, str) or not re.search(
                        r"(^|/)([a-f0-9]{12}-)?(mmproj|projector)([-_.]|$)", projector.split("/")[-1], re.I):
                    raise ValueError("Select an mmproj GGUF.")
                aux = model_file(root, projector)
                self.verify_model(aux, projector, None)
                extra.extend(["--mmproj", str(aux)])
            parts = launch_files(root, relative)
            path = parts[0][1]
            if len(parts) > 1 and expected:
                raise ValueError("A single digest cannot verify a split model.")
            with socket.socket() as probe:
                # A stopped server may leave TIME_WAIT sockets on Linux.
                # A live listener still blocks this bind. Windows reuse differs.
                if sys.platform.startswith("linux"):
                    probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                try:
                    probe.bind(("127.0.0.1", port))
                except OSError:
                    raise ValueError("Port occupied. Existing server left untouched.") from None
            for name, part in parts:
                self.verify_model(part, name, expected)
            self.verify(binary)
            self.alias = "ssd-" + secrets.token_hex(8)
            self.child = subprocess.Popen([str(binary), "-m", str(path), "--host",
                "127.0.0.1", "--port", str(port), "--alias", self.alias, "-c", "2048", *extra],
                cwd=binary.parent, stdin=subprocess.DEVNULL)
            child, alias = self.child, self.alias
        try:
            deadline = time.monotonic() + (900 if len(parts) > 1 else 180)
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


# Public root-level standalone files only. The client never supplies a URL or destination.
_REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}/[A-Za-z0-9][A-Za-z0-9_.-]{0,95}")


def _metadata(endpoint):
    with fetch(BASE + "api/models" + endpoint) as response:
        return json.loads(response.read(4_000_000))


def hub_search(query):
    if not isinstance(query, str) or not 1 <= len(query.strip()) <= 96:
        raise ValueError("Enter a model name (1–96 characters).")
    rows = _metadata("?" + urlencode(dict(search=query.strip(), filter="gguf", limit=24,
                                          sort="downloads", direction=-1)))
    if not isinstance(rows, list):
        raise ValueError("Unexpected search response.")
    return [r["id"] for r in rows if isinstance(r, dict) and isinstance(r.get("id"), str)
            and _REPO.fullmatch(r["id"]) and not r.get("private") and not r.get("gated")][:24]


def hub_files(repo, group):
    if not isinstance(repo, str) or not _REPO.fullmatch(repo) or group not in ("Chat", "Code"):
        raise ValueError("Choose a public repository and collection.")
    meta = _metadata("/" + repo + "?blobs=true")
    if (not isinstance(meta, dict) or meta.get("id") != repo or meta.get("private")
            or meta.get("gated") or not re.fullmatch("[a-f0-9]{40}", str(meta.get("sha", "")))):
        raise ValueError("Public repository revision unavailable.")
    card = meta.get("cardData")
    license_id = card.get("license") if isinstance(card, dict) else None
    if not isinstance(license_id, str) or not re.fullmatch(r"[\w.+-]{1,80}", license_id):
        license_id = "See model card"
    plans = []
    for row in meta.get("siblings") or []:
        if not isinstance(row, dict) or not isinstance(row.get("lfs"), dict):
            continue
        name, size = row.get("rfilename"), row.get("size")
        sha = (row.get("lfs") or {}).get("sha256")
        if (not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,144}\.gguf", name, re.I | re.ASCII)
                or re.search(r"-\d+-of-\d+\.gguf$|^(?:mmproj|projector|adapter|lora)[-_.]", name, re.I)
                or type(size) is not int or not 4 <= size <= 2**40
                or not isinstance(sha, str) or not re.fullmatch("[a-f0-9]{64}", sha)):
            continue
        plans.append(dict(repo=repo, group=group, file=name, revision=meta["sha"],
                          size=size, sha256=sha, license=license_id,
                          path=f"Models/{group}/{sha[:12]}-{name}"))
    return sorted(plans, key=lambda p: p["size"])


def hub_install(root, approved, progress):
    if not isinstance(approved, dict):
        raise ValueError("Review the selected file first.")
    with LOCK:
        for plan in hub_files(approved.get("repo"), approved.get("group")):
            if plan == approved:
                return _transfer(root, plan, progress, plan["repo"], plan["file"],
                                 plan["group"], plan["path"].split("/")[-1], plan["sha256"])
    raise ValueError("Metadata changed. Reload the files before downloading.")

# Standard llama.cpp split naming. Never follow a list of paths from a manifest.
_SPLIT = re.compile(r"(.+)-(\d{5})-of-(\d{5})\.gguf")
_SAFE = re.compile(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,149}")


def split_names(name):
    m = _SPLIT.fullmatch(name)
    if not m or not 1 <= int(m[2]) <= int(m[3]) <= 512 or int(m[3]) < 2:
        raise ValueError("Invalid split GGUF numbering.")
    return [f"{m[1]}-{i:05d}-of-{m[3]}.gguf" for i in range(1, int(m[3])+1)]


def launch_files(root, relative):
    if isinstance(relative, str) and _SPLIT.fullmatch(relative):
        names = split_names(relative)
        if names[0] != relative:
            raise ValueError("Select the first GGUF shard.")
        return [(name, model_file(root, name, shard=True)) for name in names]
    return [(relative, model_file(root, relative))]


def bundle_plans(repo):
    """Build read-only plans from a public repository. No publisher code or pickle."""
    if not isinstance(repo, str) or not _REPO.fullmatch(repo):
        raise ValueError("Invalid repository.")
    meta = _metadata("/" + repo + "?blobs=true")
    if (meta.get("id") != repo or meta.get("private") or meta.get("gated")
            or not re.fullmatch("[a-f0-9]{40}", str(meta.get("sha", "")))):
        raise ValueError("Public revision unavailable.")
    files = {}
    seen = set()
    for row in meta.get("siblings", []):
        name = row.get("rfilename", "")
        if not name.lower().endswith((".gguf", ".safetensors", ".onnx", ".json", ".txt", ".model")):
            continue
        parts = name.split("/")
        if len(parts) > 8 or any(not _SAFE.fullmatch(p) or p.endswith(".") or
                re.fullmatch(r"con|prn|aux|nul|com\d|lpt\d", p.split(".")[0], re.I) for p in parts):
            continue
        size = row.get("size")
        sha = (row.get("lfs") or {}).get("sha256")
        if not sha and name.lower().endswith((".json", ".txt", ".model")):
            sha = row.get("blobId")
            if not isinstance(sha, str) or not re.fullmatch("[0-9a-f]{40}", sha):
                continue
        elif not isinstance(sha, str) or not re.fullmatch("[0-9a-f]{64}", sha):
            continue
        if type(size) is not int or not 0 < size <= 2**40:
            continue
        if name.lower() in seen:
            raise ValueError("Conflicting repository paths.")
        seen.add(name.lower())
        files[name] = dict(file=name, size=size, sha256=sha)
    groups = []
    for name in sorted(files):
        if not name.endswith(".gguf"):
            continue
        if re.search(r"-\d+-of-\d+\.gguf$", name):
            if "-00001-of-" not in name:
                continue
            try:
                names = split_names(name)
            except ValueError:
                continue
            if not all(n in files for n in names):
                continue
        else:
            names = [name]
        groups.append((name, names))
    data = sorted(k for k in files if not k.endswith(".gguf"))
    # Do not advertise a partial multi-file checkpoint as a usable data set.
    checkpoints = {}
    for name in data:
        match = re.fullmatch(r"(.+)-(\d{5})-of-(\d{5})\.safetensors", name)
        if match:
            checkpoints.setdefault((match[1], int(match[3])), set()).add(int(match[2]))
    complete = all(1 <= count <= 512 and len(numbers) == count and
                   min(numbers) == 1 and max(numbers) == count
                   for (_, count), numbers in checkpoints.items())
    if complete and any(n.endswith((".safetensors", ".onnx")) for n in data):
        groups.append(("Data only / External engine", data))
    return [dict(repo=repo, revision=meta["sha"], label=label,
                 files=[files[n] for n in names], size=sum(files[n]["size"] for n in names))
            for label, names in groups if len(names) <= 512]


def install_bundle(root, approved, progress, remember):
    with LOCK:
        plan = next((p for p in bundle_plans(approved["repo"]) if p == approved), None)
        if not plan:
            raise ValueError("Metadata changed. Check files again.")
        folder = root
        # Preserve the repository structure in a revision-specific directory.
        prefix = ["Bundles", *plan["repo"].split("/"), plan["revision"]]
        pending = []
        required = 0
        for row in plan["files"]:
            remote = row["file"]
            dirs = prefix + remote.split("/")[:-1]
            folder = root
            for part in [""] + dirs:
                folder = folder / part
                folder.mkdir(exist_ok=True)
                if portable.linked(folder.lstat()) or not folder.is_dir():
                    raise ValueError("Invalid bundle directory.")
            dest = folder / remote.split("/")[-1]
            part = dest.with_name(dest.name + ".part")
            present = regular(dest) if os.path.lexists(dest) else regular(part) if os.path.lexists(part) else 0
            required += max(0, row["size"] - present)
            pending.append((row, remote, folder, dest))
        if required > shutil.disk_usage(root).free:
            raise ValueError("Not enough free space for the remaining bundle.")
        done = 0
        progress(0)
        for row, remote, folder, dest in pending:
            item = dict(row, revision=plan["revision"], path="Models/" + dest.relative_to(root).as_posix())
            if os.path.lexists(dest):
                if regular(dest) != row["size"]:
                    raise ValueError("Existing bundle file differs.")
                with dest.open("rb") as stream:
                    verify_stream(stream, row["sha256"], row["size"])
            else:
                _transfer(folder.parent, item, lambda n: progress(done+n), plan["repo"],
                          remote, folder.name, dest.name, row["sha256"])
            if remote.endswith(".gguf"):
                remember(item)
            done += row["size"]
            progress(done)
        return done


def verify_stream(stream, expected, size):
    # Small Git metadata files use Git object IDs. Weights always require LFS SHA-256.
    digest = hashlib.sha256() if len(expected) == 64 else hashlib.sha1(
        f"blob {size}\0".encode(), usedforsecurity=False)
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
    if digest.hexdigest() != expected:
        raise ValueError("SHA-256 or Git object mismatch. Check the existing or partial file.")
