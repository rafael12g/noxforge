"""Network and CPU inference smoke test in a disposable directory."""
from pathlib import Path
import shutil
import sys
import tempfile
import threading
from unittest.mock import patch

from playwright.sync_api import sync_playwright
import gui
import ssd


def interrupt(n):
    if n >= 1048576:
        raise InterruptedError


with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    root = Path(tmp) / "drive A"
    root.mkdir()
    shutil.copytree(gui.ROOT / "results", root / "results")
    shutil.copy(gui.ROOT / "ui.html", root)
    plan = ssd.preview()
    print(plan, flush=True)
    try:
        ssd.install(root / "Models", plan, interrupt)
    except InterruptedError:
        pass
    assert (root / (plan['path'] + '.part')).stat().st_size == 1048576
    gui.ROOT = root.rename(root.with_name("drive B"))
    gui.ENGINE.binary = Path(sys.argv[1]).resolve(strict=True)
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 390, "height": 830})
    page.set_default_timeout(120000)
    page.on("dialog", lambda d: d.accept())
    page.on("pageerror", lambda e: print("Browser error", e))
    statuses = []
    original = ssd.fetch

    def track(url, offset=0):
        response = original(url, offset)
        if offset:
            statuses.append((offset, response.status))
        return response

    with gui.server() as app, patch.object(ssd, "fetch", track):
        threading.Thread(target=app.serve_forever, daemon=True).start()
        try:
            page.goto("http://" + app.host + "/#" + app.token)
            page.wait_for_selector('#location:has-text("Models/")')
            page.click("#starter")
            page.wait_for_selector('#transfer:has-text("Verified")')
            print("Resume request", statuses, flush=True)
            assert statuses == [(1048576, 206)]
            assert page.evaluate('document.body.scrollWidth') <= 390
            page.click("#launch")
            page.wait_for_selector('#chat:visible')
            page.fill("#message", "Reply with only the word OK.")
            page.click("#send")
            page.wait_for_selector('#turns article:nth-child(2)')
            page.wait_for_selector('#send:visible')
            assert page.input_value("#message") == ""
            assert page.locator('#turns article').count() == 2
            print("Chat response received", flush=True)
            page.click('button[data-page=drive]')
            child = gui.ENGINE.child
            page.click("#halt")
            page.wait_for_selector('#transfer:has-text("stopped")')
            assert child.poll() is not None
            print("Child stopped", flush=True)
        finally:
            print(page.locator("#transfer").text_content(), page.locator("#notice").text_content())
            gui.ENGINE.stop()
            app.shutdown()
            browser.close()
