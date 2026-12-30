"""Copy an explicit local model selection. No network, deletion or overwrites."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

import portable
import ssd


def checked(root, name, create=False):
    path = root
    for part in name.split("/")[:-1]:
        path /= part
        if create:
            path.mkdir(exist_ok=True)
        if os.path.lexists(path) and (portable.linked(path.lstat()) or not path.is_dir()):
            raise ValueError("Invalid directory in model path.")
    path /= name.split("/")[-1]
    if os.path.lexists(path):
        ssd.regular(path)
    return path


def selection(source, plan):
    if not isinstance(plan, dict) or plan.get("type") != "noxforge-pack-v1":
        raise ValueError("Choose a local Travel Pack plan.")
    rows = plan.get("files")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Empty plan.")
    current = {f["path"]: f["size"] for f in portable.inventory(source)["files"]}
    selected = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("path"), str):
            raise ValueError("Invalid file entry.")
        name = row["path"]
        if (name not in current or type(row.get("size")) is not int or
                current[name] != row["size"] or not current[name]):
            raise ValueError("Missing, empty or resized file. Rescan before copying.")
        if not name.isprintable() or any(c in name for c in ':\\*?"<>|') or any(
                p.endswith((" ", ".")) or re.fullmatch(r"con|prn|aux|nul|com\d|lpt\d",
                p.split(".")[0], re.I) for p in name.split("/")):
            raise ValueError("Non-portable filename.")
        selected[name] = current[name]
    if len({n.casefold() for n in selected}) != len(selected):
        raise ValueError("Case collision.")
    for name in selected:
        match = re.fullmatch(r"(.+)-(\d+)-of-(\d+)(\.(?:gguf|safetensors))", name, re.I)
        if match:
            count = int(match[3])
            if not 1 <= int(match[2]) <= count <= 512 or any(
                    f"{match[1]}-{i:0{len(match[2])}d}-of-{match[3]}{match[4]}" not in selected
                    for i in range(1, count+1)):
                raise ValueError("Select every numbered shard.")
    return selected


def digest(path, size, output=None):
    before = path.lstat()
    if ssd.regular(path) != size:
        raise ValueError("Size changed.")
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        if not os.path.samestat(before, os.fstat(stream.fileno())):
            raise ValueError("File changed before read.")
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            sha.update(block)
            if output is not None:
                output.write(block)
    after = path.lstat()
    if (not os.path.samestat(before, after) or before.st_mtime_ns != after.st_mtime_ns
            or after.st_size != size):
        raise ValueError("File changed during read.")
    return sha.digest()


def transfer(source, target, plan, apply=False):
    for folder in (source, target):
        if portable.linked(folder.lstat()) or not folder.is_dir():
            raise ValueError("Use existing, unlinked model directories.")
    source, target = source.resolve(), target.resolve()
    if source.is_relative_to(target) or target.is_relative_to(source):
        raise ValueError("Source and destination must be separate.")
    files = selection(source, plan)
    missing = []
    for name, size in files.items():
        src, dst = checked(source, name), checked(target, name)
        if dst.exists():
            if digest(src, size) != digest(dst, size):
                raise ValueError("Destination differs. Nothing overwritten: " + name)
        else:
            missing.append(name)
    needed = sum(files[n] for n in missing)
    free = shutil.disk_usage(target).free
    print(f"{len(files)} files | {len(missing)} to copy | {needed} bytes required | {free} bytes free")
    if needed > free:
        raise ValueError("Insufficient destination space.")
    if not apply:
        print("Preview only. Add --apply to copy.")
        return
    for name in missing:
        print("Copying", ascii(name), flush=True)
        dst = checked(target, name, True)
        with tempfile.TemporaryDirectory(dir=dst.parent, prefix=".noxforge-") as directory:
            tmp = Path(directory) / "copy.part"
            with tmp.open("xb") as out:
                expected = digest(checked(source, name), files[name], out)
                out.flush()
                os.fsync(out.fileno())
            if digest(tmp, files[name]) != expected:
                raise ValueError("Copy verification failed.")
            ssd.publish(tmp, dst)
    print("Verified. Source unchanged.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("target", type=Path, help="Existing destination Models directory")
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parent / "Models")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        if ssd.regular(args.plan) > 16 * 1024 * 1024:
            raise ValueError("Plan exceeds 16 MiB.")
        transfer(args.source, args.target, json.loads(args.plan.read_text(encoding="utf-8")), args.apply)
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(1, f"Transfer stopped: {exc}\n")
