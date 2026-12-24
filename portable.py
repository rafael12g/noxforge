"""Read-only inventory of local model files. No weight parsing or downloads."""
import os
import re
import shutil
import stat
from pathlib import Path

FORMATS = {".gguf", ".safetensors", ".onnx", ".ggml", ".tflite", ".pt", ".pth", ".ckpt"}
SCOPES = ("Chat", "Code", "Vision", "Audio", "Image", "Video", "Embeddings", "Other")


def linked(info):
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 1024)


def initialize(base):
    for name in ("Models", "Workspace"):
        folder = base / name
        folder.mkdir(exist_ok=True)
        if linked(folder.lstat()):
            raise ValueError(f"{name} must be a regular directory.")


def inventory(root):
    root = Path(root)
    disk = shutil.disk_usage(root.parent if not root.exists() else root)
    report = dict(files=[], total=disk.total, free=disk.free, skipped=0, exists=root.is_dir())
    if not report["exists"]:
        if root.exists():
            raise ValueError("Expected a Models directory.")
        return report
    if linked(root.lstat()):
        raise ValueError("Use a regular Models directory.")
    pending = [root]
    while pending:
        folder = pending.pop()
        try:
            with os.scandir(folder) as entries:
                for item in entries:
                    try:
                        info = item.stat(follow_symlinks=False)
                    except OSError:
                        report["skipped"] += 1
                        continue
                    if linked(info):
                        report["skipped"] += 1
                        continue
                    path = Path(item.path)
                    if stat.S_ISDIR(info.st_mode):
                        pending.append(path)
                        continue
                    suffix = path.suffix.lower()
                    if suffix not in FORMATS or not stat.S_ISREG(info.st_mode):
                        continue
                    rel = path.relative_to(root)
                    group = next((s for s in SCOPES if s.lower() == rel.parts[0].lower()), "Other")
                    quant = re.search(r"(?:^|[. _-])(I?Q[0-9](?:_[0-9A-Z]+)*|BF16|F16|F32)(?=[. -]|$)",
                                      path.name.upper())
                    report["files"].append(dict(path=rel.as_posix(), group=group,
                        size=info.st_size, format=suffix[1:].upper(),
                        quant=quant[1] if quant else None))
        except OSError:
            report["skipped"] += 1
    report["files"].sort(key=lambda row: (-row["size"], row["path"]))
    return report
