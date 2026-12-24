"""Offline system inventory and explicit, local conversation snapshots."""
import json
import os
import platform
import sqlite3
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


def archive(data):
    op = data["op"]
    if op == "archives" and not DATABASE.exists():
        return []
    if op == "store":
        chat = validate(data["chat"])
    elif op != "archives" and type(data.get("id")) is not int:
        raise ValueError("Invalid snapshot ID")
    DATABASE.parent.mkdir(mode=0o700, exist_ok=True)
    with closing(sqlite3.connect(DATABASE)) as db, db:
        db.execute("PRAGMA secure_delete=ON")
        db.execute("CREATE TABLE IF NOT EXISTS chats(id INTEGER PRIMARY KEY AUTOINCREMENT, "
                   "created TEXT DEFAULT CURRENT_TIMESTAMP, title TEXT, content TEXT)")
        if op == "store":
            return db.execute("INSERT INTO chats(title,content) VALUES (?,?)",
                              (chat["title"], json.dumps(chat))).lastrowid
        if op == "archives":
            return db.execute("SELECT id,created,title FROM chats ORDER BY id DESC").fetchall()
        if op == "forget":
            return db.execute("DELETE FROM chats WHERE id=?", (data["id"],)).rowcount
        row = db.execute("SELECT content FROM chats WHERE id=?", (data["id"],)).fetchone()
        if not row:
            raise ValueError("Snapshot no longer exists.")
        return validate(json.loads(row[0]))
