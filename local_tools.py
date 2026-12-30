"""Offline system inventory and explicit, local conversation snapshots."""
import base64
import json
import os
import platform
import sqlite3
import stat

import portable
import subprocess
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATABASE = Path.home() / ".noxforge" / "chats.sqlite3"


def run(*args):
    try:
        return subprocess.check_output(args, timeout=8, stderr=subprocess.DEVNULL,
                                       encoding="utf-8", errors="replace").strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def memory(size):
    return f"{int(size) / 2**30:.1f} GiB" if size and int(size) > 0 else "Unknown"


def doctor():
    files = ("MODELS.md", "examples/forward.json", "examples/reverse.json",
             "results/forward.json", "results/reverse.json", "ui.html")
    info = {"OS": platform.system(), "Architecture": platform.machine(),
            "Python": platform.python_version(), "Logical CPUs": os.cpu_count() or "Unknown",
            "Processor": "Unknown", "System RAM": "Unknown", "Graphics": "Unknown",
            "Missing files": ", ".join(f for f in files if not (ROOT / f).is_file()) or "None"}
    try:
        if info["OS"] == "Windows":
            ps = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
            data = json.loads(run(str(ps), "-NoProfile", "-NonInteractive", "-Command",
                "[Console]::OutputEncoding=[Text.Encoding]::UTF8; "
                "@{cpu=(Get-CimInstance Win32_Processor | Select-Object -First 1).Name;"
                "ram=(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory;"
                "gpu=@(Get-CimInstance Win32_VideoController | ForEach-Object {$_.Name})}"
                " | ConvertTo-Json -Compress"))
            info["Processor"] = data["cpu"] or "Unknown"
            info["System RAM"] = memory(data["ram"])
            info["Graphics"] = " / ".join(data["gpu"]) or "Unknown"
        elif info["OS"] == "Darwin":
            info["Processor"] = run("/usr/sbin/sysctl", "-n", "machdep.cpu.brand_string") or "Unknown"
            info["System RAM"] = memory(run("/usr/sbin/sysctl", "-n", "hw.memsize"))
            devices = json.loads(run("/usr/sbin/system_profiler", "SPDisplaysDataType", "-json"))
            info["Graphics"] = " / ".join(d["_name"] for d in devices["SPDisplaysDataType"]) or "Unknown"
        elif info["OS"] == "Linux":
            info["System RAM"] = memory(os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE"))
            for line in Path("/proc/cpuinfo").read_text().splitlines():
                if line.startswith("model name"):
                    info["Processor"] = line.partition(":")[2].strip()
                    break
            devices = run("/usr/bin/lspci").splitlines()
            info["Graphics"] = " / ".join(line.partition(": ")[2] for line in devices
                                         if any(x in line for x in ("VGA compatible", "3D controller",
                                                                    "Display controller"))) or "Unknown"
    except (KeyError, OSError, TypeError, ValueError):
        pass
    return info


def validate(chat):
    if (not isinstance(chat, dict) or set(chat) != {"engine", "model", "title", "turns"}
            or not all(isinstance(chat[k], str) for k in ("engine", "model", "title"))
            or not isinstance(chat["turns"], list) or not chat["turns"]
            or len(chat["turns"]) % 2):
        raise ValueError("Save a completed conversation.")
    for i, t in enumerate(chat["turns"]):
        if (not isinstance(t, dict) or set(t) != {"role", "content"}
                or t["role"] != ("user", "assistant")[i % 2] or not isinstance(t["content"], str)):
            raise ValueError("Invalid conversation.")
    return chat


def snapshot(chat):
    if not isinstance(chat, dict) or "sealed" not in chat:
        return validate(chat)
    if (set(chat) != {"sealed", "salt", "iv", "data"}
            or type(chat["sealed"]) is not int or chat["sealed"] != 1):
        raise ValueError("Invalid encrypted copy.")
    for name, length in (("salt", 16), ("iv", 12), ("data", None)):
        field = chat[name]
        if not isinstance(field, str) or len(field) > 512000:
            raise ValueError("Invalid encrypted field.")
        raw = base64.b64decode(field, validate=True)
        if (len(raw) < 17 if length is None else len(raw) != length):
            raise ValueError("Invalid encrypted field length.")
    return chat


def check_storage():
    # Recheck on each operation, including after moving a portable library.
    for suffix in (None, "", "-journal", "-wal", "-shm"):
        path = DATABASE.parent if suffix is None else DATABASE.with_name(DATABASE.name + suffix)
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        valid = stat.S_ISDIR(info.st_mode) if suffix is None else (
            stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
        if portable.linked(info) or not valid:
            raise ValueError("Use a regular private snapshot directory and files.")


def archive(data):
    check_storage()
    op = data["op"]
    if op == "archives" and not DATABASE.exists():
        return []
    if op == "store":
        chat = snapshot(data["chat"])
    elif op != "archives" and type(data.get("id")) is not int:
        raise ValueError("Invalid snapshot ID")
    DATABASE.parent.mkdir(mode=0o700, exist_ok=True)
    try:
        fd = os.open(DATABASE, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    check_storage()
    with closing(sqlite3.connect(DATABASE)) as db, db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA secure_delete=ON")
        db.execute("CREATE TABLE IF NOT EXISTS chats(id INTEGER PRIMARY KEY AUTOINCREMENT, "
                   "created TEXT DEFAULT CURRENT_TIMESTAMP, title TEXT, content TEXT)")
        if op == "store":
            return db.execute("INSERT INTO chats(title,content) VALUES (?,?)",
                              (chat.get("title", "Encrypted chat · Chiffré"), json.dumps(chat))).lastrowid
        if op == "archives":
            return db.execute("SELECT id,created,title FROM chats ORDER BY id DESC").fetchall()
        if op == "forget":
            return db.execute("DELETE FROM chats WHERE id=?", (data["id"],)).rowcount
        row = db.execute("SELECT content FROM chats WHERE id=?", (data["id"],)).fetchone()
        if not row:
            raise ValueError("Snapshot no longer exists.")
        return snapshot(json.loads(row[0]))


def host_memory():
    """Physical RAM snapshot in bytes. Never infer GPU capacity from RAM."""
    total = available = None
    try:
        system = platform.system()
        if system == "Linux":
            with open("/proc/meminfo", encoding="ascii") as source:
                values = {}
                for line in source:
                    fields = line.split()
                    if (len(fields) == 3 and fields[0] in ("MemTotal:", "MemAvailable:")
                            and fields[2] == "kB" and fields[1].isdigit()):
                        values[fields[0]] = int(fields[1]) * 1024
            total = values.get("MemTotal:")
            available = values.get("MemAvailable:")
        elif system == "Windows":
            import ctypes

            class MemoryStatus(ctypes.Structure):
                _fields_ = [("length", ctypes.c_uint32), ("load", ctypes.c_uint32),
                            ("total", ctypes.c_uint64), ("available", ctypes.c_uint64),
                            ("remaining_fields", ctypes.c_uint64 * 5)]

            status = MemoryStatus()
            status.length = ctypes.sizeof(status)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                total, available = status.total, status.available
        elif system == "Darwin":
            total = int(run("/usr/sbin/sysctl", "-n", "hw.memsize"))
    except (OSError, ValueError, AttributeError):
        pass
    if not total or total < 0:
        total = available = None
    elif available is not None and not 0 <= available <= total:
        available = None
    return {"total": total, "available": available}
