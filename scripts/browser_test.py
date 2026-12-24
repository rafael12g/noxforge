import gui, threading
from playwright.sync_api import sync_playwright
from test_noxforge import Runtime, HTTPServer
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
 p.wait_for_selector('#rows tr')
 p.screenshot(path='dashboard.png',full_page=True)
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
 p.wait_for_selector('article:nth-child(2)')
 assert 'NoxForge' in mock.calls[-1]['messages'][0]['content']
 p.click('button[data-page=lab]')
 p.click('#new')
 p.click('#models button')
 p.wait_for_selector('#source:text("LOCAL RUN")')
 print('OK')
