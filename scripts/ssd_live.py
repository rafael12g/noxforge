"""Opt-in real network / inference smoke test in a disposable directory."""
from pathlib import Path
import sys
import tempfile
import noxforge
import ssd

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / "drive A"
    root.mkdir()
    plan = ssd.preview()
    print(plan, flush=True)
    ssd.install(root / "Models", plan)
    root = root.rename(root.with_name("drive B"))
    engine = ssd.Runtime()
    engine.binary = Path(sys.argv[1]).resolve(strict=True)
    try:
        model = engine.start(root / "Models", "Chat/" + ssd.FILE)
        answer = noxforge.v1_answer(8080, model, [], "Reply with only the word OK.")
        print("Non-empty chat response received.", len(answer))
    finally:
        engine.stop()
