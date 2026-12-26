import gui, threading, tempfile, shutil, json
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
source=gui.ROOT
gui.ROOT=Path(storage.name)
shutil.copytree(source/'results',gui.ROOT/'results')
shutil.copy(source/'ui.html',gui.ROOT)
folder=gui.ROOT/'Models'
folder.mkdir()
for name in ['keep','resize','missing']:
 (folder/(name+'.gguf')).write_bytes(b'old')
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
 p.click('#compare')
 assert '1 missing · 1 resized · 1 added · 4 same' in p.inner_text('#check')
 p.set_viewport_size({'width':390,'height':830})
 assert p.evaluate('document.body.scrollWidth') <= 390
 p.set_viewport_size({'width':1380,'height':920})
 p.fill('#query','Coder')
 assert p.locator('#filelist tr').count()==1
 p.click('#scan')
 p.wait_for_selector('#scope:text("LOCAL")')
 p.once('dialog',lambda d:d.accept())
 with p.expect_download() as exported:p.click('#manifest')
 baseline=exported.value.path()
 (folder/'missing.gguf').unlink()
 (folder/'resize.gguf').write_bytes(b'new size')
 (folder/'added.onnx').touch()
 p.click('#scan')
 p.wait_for_selector('#filelist:has-text("added.onnx")')
 p.fill('#query','keep')
 p.set_input_files('#baseline',baseline)
 p.wait_for_selector('#check:has-text("1 missing · 1 resized · 1 added · 1 same")')
 assert 'missing.gguf' in p.inner_text('#changes')
 def check_json(data,expected):
  p.set_input_files('#baseline',dict(name='test.json',mimeType='application/json',buffer=data))
  p.wait_for_selector('#check:has-text("'+expected+'")')
 check_json(b'{','Invalid JSON')
 assert not p.inner_text('#changes')
 old=json.loads(baseline.read_bytes())
 old['demo']=True
 check_json(json.dumps(old).encode(),'Demo exports')
 old['demo']=False
 old['skipped']=1
 old['files'][0]['path']='<img src=x>'
 check_json(json.dumps(old).encode(),'Incomplete scan')
 assert p.locator('#changes img').count()==0
 old['files'].append(old['files'][0])
 check_json(json.dumps(old).encode(),'duplicate paths')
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
 demo=b.new_page(locale='en-US',viewport={'width':390,'height':830})
 demo.set_default_timeout(5000)
 requests=[]
 demo.on('request',lambda request:requests.append(request.url))
 demo.goto((source/'docs/index.html').as_uri())
 assert demo.locator('.drives b').all_text_contents()==['39.2 GB','39.2 GB']
 demo.click('#run')
 assert demo.inner_text('#result')=='Differences · 3'
 for label in ('Missing','Resized','Added'):
  assert demo.get_by_text(label,exact=True).count()==1
 demo.click('#lang')
 assert demo.inner_text('#result')=='Différences · 3'
 assert demo.evaluate('document.body.scrollWidth')<=390
 demo.click('#run')
 assert 'Différences' not in demo.inner_text('#result')
 demo.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:async url=>window.copied=url}})")
 demo.click('#share')
 assert demo.evaluate('window.copied')=='https://rafael12g.github.io/noxforge/?lang=fr'
 demo.set_viewport_size({'width':360,'height':800})
 demo.goto((source/'docs/index.html').as_uri()+'?lang=fr')
 assert demo.locator('html').get_attribute('lang')=='fr'
 demo.click('#run')
 assert demo.inner_text('#result')=='Différences · 3'
 assert demo.evaluate('document.body.scrollWidth')<=360
 assert all(url.startswith('file:') for url in requests)
 print('OK')
