import gui, threading, tempfile
from pathlib import Path
storage=tempfile.TemporaryDirectory()
gui.local_tools.DATABASE=Path(storage.name)/"test.db"
from playwright.sync_api import sync_playwright
from test_noxforge import Runtime, HTTPServer
import time

original = gui.stream_reply
def delayed(port, model, messages):
    if messages[-1]["content"] == "stop-test":
        yield "partial"
        time.sleep(2)
        yield "late"
    else:
        yield from original(port, model, messages)

gui.stream_reply = delayed
srv=gui.server()
mock=HTTPServer(('127.0.0.1',0),Runtime)
mock.calls=[]
gui.nx.PORT=mock.server_port
for s in [srv,mock]:threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1380,'height':920})
 p.set_default_timeout(5000)
 p.on('pageerror',lambda e: print(e))
 p.goto('http://'+srv.host+'/#'+srv.token)
 p.wait_for_selector('#location:has-text("Models/")')
 p.click('#sample')
 p.wait_for_selector('#filelist tr')
 p.screenshot(path='dashboard.png',full_page=True)
 p.fill('#query','Coder')
 assert p.locator('#filelist tr').count()==1
 p.click('#scan')
 p.wait_for_selector('#scope:text("LOCAL")')
 p.click('button[data-page=lab]')
 p.click('#tabs button:nth-child(2)')
 assert p.locator('#plot circle').count()==10
 p.click('#export')
 with p.expect_download() as dl:p.click('#downloads a:first-child')
 print(dl.value.suggested_filename)
 p.set_viewport_size({'width':390,'height':830})
 assert p.evaluate('document.body.scrollWidth') <= 390
 p.click('button[data-page=library]')
 p.click('#models button')
 p.fill('#message','test')
 p.set_input_files('#file','README.md')
 p.click('#send')
 p.wait_for_selector('article:nth-child(2):has-text("reply")')
 assert 'NoxForge' in mock.calls[-1]['messages'][0]['content']
 p.fill("#message","stop-test")
 p.press("#message","Enter")
 p.wait_for_selector("article:has-text('partial')")
 p.click("#stop")
 p.wait_for_selector("#notice:has-text('Stopped')")
 assert p.locator("article").count()==2
 assert p.input_value("#message")=="stop-test"
 p.click("#clear")
 assert p.locator("article").count()==0
 p.select_option("#sessions","0")
 assert p.locator("article").count()==2
 p.on("dialog",lambda d:d.accept())
 with p.expect_download() as chat:p.click("#save")
 assert chat.value.suggested_filename=="noxforge-chat.json"
 p.click("#store")
 p.wait_for_selector("#notice:has-text('Snapshot saved')")
 p.click("#erase")
 assert p.locator("#sessions option").count()==1
 p.reload()
 p.wait_for_selector('#location:has-text("Models/")')
 p.click('button[data-page=saved]')
 p.click('button:has-text("Resume copy")')
 p.wait_for_selector('#turns article:nth-child(2):has-text("reply")')
 assert p.locator("#turns article").count()==2
 p.click('button[data-page=saved]')
 p.click('button:has-text("Delete saved copy")')
 p.wait_for_selector('#archiveList:has-text("No saved chats")')
 p.click('button[data-page=system]')
 p.wait_for_selector('#specs:has-text("Logical CPUs")')
 p.click('button[data-page=lab]')
 p.click('#new')
 p.click('#models button')
 p.wait_for_selector('#source:text("LOCAL RUN")')
 print('OK')
