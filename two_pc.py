"""Offline two-PC check for a trusted NoxForge folder. No model execution."""
import hashlib
import json
import os
from pathlib import Path
import stat

import portable

ANSWERS = {"y": "yes", "o": "yes", "n": "no", "s": "untested"}


def regular(path):
    info = path.lstat()
    if portable.linked(info) or not stat.S_ISREG(info.st_mode):
        raise ValueError("Expected a regular file.")
    return info


def fingerprint(root, entry):
    # Only use a fresh inventory entry, never a path from the baseline.
    path = root / entry["path"]
    for folder in path.relative_to(root).parents:
        if portable.linked((root / folder).lstat()):
            raise ValueError("Linked folder.")
    before = regular(path)
    if not before.st_size or before.st_size != entry["size"]:
        raise ValueError("Empty or changed file.")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        if not os.path.samestat(before, os.fstat(stream.fileno())):
            raise ValueError("Changed file.")
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    after = regular(path)
    if (not os.path.samestat(before, after) or before.st_size != after.st_size
            or before.st_mtime_ns != after.st_mtime_ns):
        raise ValueError("Changed file.")
    return digest.hexdigest()


def run(base, ask=input):
    base = base.resolve()
    root = base / "Models"
    workspace = base / "Workspace"
    if not workspace.is_dir() or portable.linked(workspace.lstat()):
        raise ValueError("Start NoxForge first.")
    record = workspace / "two-pc-private.json"
    try:
        record.lstat()
    except FileNotFoundError:
        first = None
    else:
        if regular(record).st_size > 512:
            raise ValueError("Invalid baseline.")
        first = json.loads(record.read_bytes().decode("utf-8"))
        if (not isinstance(first, dict) or first.get("chat") not in tuple(ANSWERS.values())
                or not isinstance(first.get("sha256"), str) or len(first["sha256"]) != 64
                or any(c not in "0123456789abcdef" for c in first["sha256"])):
            raise ValueError("Invalid baseline.")
    print("PC A / reference" if first is None else "PC B / comparison")
    files = [e for e in portable.inventory(root)["files"] if e["format"] == "GGUF"]
    if not files:
        raise ValueError("No GGUF in Models.")
    for i, entry in enumerate(files, 1):
        print(i, ascii(entry["path"]))
    index = int(ask("GGUF number / numero : "))
    if not 1 <= index <= len(files):
        raise ValueError("Invalid selection.")
    print("Reading entire file / Lecture complete du fichier...")
    sha = fingerprint(root, files[index - 1])
    if first is not None and sha != first["sha256"]:
        return "GGUF mismatch / Fichier different. Check selection and copy."
    chat = ANSWERS[ask("Local chat replied? / Reponse locale ? [y/o = yes/oui, n = no/non, s = skip] ").strip().lower()]
    if first is None:
        with record.open("x", encoding="utf-8") as out:
            json.dump({"sha256": sha, "chat": chat}, out)
        return "Reference saved / Reference enregistree. Next / Suite : PC B."
    return ("NoxForge | Selected GGUF SHA-256 match | Chat (self-reported) | "
            f"A: {first['chat']} | B: {chat}")


if __name__ == "__main__":
    try:
        print(run(Path(__file__).parent))
    except (OSError, ValueError, KeyError, EOFError):
        raise SystemExit("Check failed. Verify selection, file access and Workspace / Verification impossible.")
