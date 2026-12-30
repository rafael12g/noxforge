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
 shots=Path("walkthrough")
 shots.mkdir(exist_ok=True)
 def shot(name, anchor=None, tab=p):
  if anchor:
   tab.locator(anchor).evaluate("(e)=>e.scrollIntoView({block:'center'})")
  tab.screenshot(path=shots/(name+".png"),animations="disabled")
 p.set_default_timeout(5000)
 p.on('pageerror',lambda e: print(e))
 p.goto('http://'+srv.host+'/#'+srv.token)
 p.wait_for_selector('#location:has-text("Models/")')
 p.click('#atlasPanel summary')
 assert p.locator('#atlasRepo option').count()==1007
 p.check('#publisherOnly')
 for family,repo in [('DeepSeek','deepseek-ai/DeepSeek-V4.1-Flash-1214'),
                     ('Mistral','mistralai/Mistral-Large-4-1T-A52B'),
                     ('GLM','zai-org/GLM-5.4'),('Kimi','moonshotai/Kimi-K3.1-Pro')]:
  p.select_option('#atlasFamily',family)
  ids=p.locator('#atlasRepo option').evaluate_all("opts=>opts.map(o=>o.value)")
  assert repo in ids and all(i.split('/')[0]==repo.split('/')[0] for i in ids)
 p.click('#familyGuide')
 assert 'Kimi-Linear' in p.input_value('#offlineList')
 p.select_option('#guideFamily','')
 p.uncheck('#browseAll')
 p.uncheck('#publisherOnly')
 p.select_option('#atlasFamily','')
 assert p.evaluate("new Set(atlas.map(r=>r[1].toLowerCase())).size===atlas.length")
 p.fill('#atlasQuery','Solar-Open2-250B')
 assert p.input_value('#atlasRepo')=='upstage/Solar-Open2-250B'
 p.fill('#atlasQuery','unsloth/Qwen3-235B-A22B-Instruct-2507-GGUF')
 def atlas_api(route):
  req=route.request.post_data_json
  assert req['op']=='bundle_list'
  route.fulfill(json=[dict(repo=req['repo'],label='Q4/demo',revision='a'*40,size=12,
                           files=[dict(file='demo.gguf',size=12)])])
 p.route('**/api',atlas_api)
 p.click('#atlasRead')
 p.wait_for_selector('#atlasFiles:has-text("demo.gguf")')
 p.once('dialog',lambda dialog:dialog.dismiss())
 p.click('#atlasGet')
 p.unroute('**/api',atlas_api)
 p.fill('#atlasQuery','')
 p.select_option('#atlasTask','text-to-image')
 assert p.is_disabled('#atlasGet')
 assert p.locator('#atlasRepo option').count()>10
 p.click('#atlasPanel summary')
 p.evaluate("""() => {
   const files=[1,2,3].map(i=>({path:'Chat/m-0000'+i+'-of-00003.gguf',group:'Chat',format:'GGUF',size:1024}));
   if(combineSplits(files.slice(1)).incomplete!==1)throw Error('missing part');
   files.push({path:'Vision/mmproj-test.gguf',size:128,format:'GGUF',group:'Vision'});
   showDrive({files,ram:{available:8*2**30},free:10000,total:20000,skipped:0},false);
 }""")
 assert p.locator('#weights option').count()==1
 assert p.locator('#projector option').count()==2
 assert '3 GGUF shards' in p.inner_text('#fitDetail')
 calls=[]
 def fake_hub(route):
  calls.append(route.request.post_data_json)
  op=route.request.post_data_json['op']
  if op=='hub_search':
   route.fulfill(json=['demo/model-GGUF'])
  elif op=='hub_files' and calls[-1]['repo'].startswith('Qwen/'):
   name='qwen2.5-coder-7b-instruct-q4_k_m.gguf'
   route.fulfill(json=[dict(repo=calls[-1]['repo'],file=name,size=4680000000,
      license='test',path='Models/Code/'+name,revision='a'*40,sha256='c'*64)])
  elif op=='hub_files':
   route.fulfill(json=[dict(repo='demo/model-GGUF',file=f'chat-Q{q}.gguf',size=q*2**30,
                            license='mit',path='Models/Chat/test.gguf',revision='a'*40,
                            sha256='c'*64) for q in (4,8)])
  else:
   route.abort()
 p.route('**/api',fake_hub)
 p.evaluate("""() => showDrive({files:[],ram:{available:10*2**30},free:10*2**30,
   total:20*2**30,skipped:0},false)""")
 assert p.locator('#offlineList option').count()>4
 p.select_option('#purpose','light')
 assert p.locator('#offlineList option').count()>8
 assert '0.5B' in p.input_value('#offlineList')
 p.select_option('#purpose','reason')
 assert p.locator('#offlineList option').count()>2
 p.select_option('#purpose','code')
 p.check('#browseAll')
 assert p.locator('#offlineList option').count()==59
 p.fill('#catalogQuery','Qwen3.8')
 assert 'UD-Q4_K_M' in p.inner_text('#offlineList')
 assert 'Disk short' in p.inner_text('#offlineInfo') and p.is_disabled('#offlineReview')
 p.click('#addPack')
 assert p.is_disabled('#addPack')
 p.fill('#packGB','16')
 assert '0.600 GB over' in p.inner_text('#packSummary')
 p.fill('#catalogQuery','LFM3')
 p.click('#addPack')
 assert '1.700 GB over' in p.inner_text('#packSummary')
 p.locator('#packRows button').first.click()
 assert '14.900 GB left' in p.inner_text('#packSummary')
 p.fill('#catalogQuery','')
 p.uncheck('#browseAll')
 assert not calls
 p.click('#offlineReview')
 p.wait_for_selector('#hubEstimate:has-text("AutoFit")')
 assert p.input_value('#hubFile')=='qwen2.5-coder-7b-instruct-q4_k_m.gguf'
 assert calls==[dict(op='hub_files',group='Code',repo='Qwen/Qwen2.5-Coder-7B-Instruct-GGUF')]
 p.select_option('#offlineList','Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF')
 p.click('#offlineReview')
 p.wait_for_selector('#hubStatus:has-text("Catalog file unavailable")')
 assert p.is_disabled('#hubGet')
 assert p.evaluate("""() => offlineOptions('code',[{path:'Code/abcdef012345-qwen2.5-coder-7b-instruct-q4_k_m.gguf'}],
   9e9,10e9,0).length""")==1
 assert p.evaluate("""() => offlineOptions('chat',[],1,10e9,0).length""")==0
 assert p.evaluate("""() => offlineOptions('chat',[],9e9,null,0).length""")==0
 p.select_option('#purpose','code')
 p.click('#prepareSearch')
 assert p.input_value('#hubQuery')=='Qwen2.5 Coder'
 assert p.input_value('#hubGroup')=='Code'
 assert not p.locator('#hubRepo option').count()
 p.select_option('#purpose','chat')
 p.click('#prepareSearch')
 p.fill('#hubQuery','demo')
 p.press('#hubQuery','Enter')
 p.click('#hubBrowse')
 p.wait_for_selector('#hubEstimate:has-text("AutoFit")')
 assert 'À télécharger' in p.inner_text('#hubPresence')
 shot('hub','#hub')
 p.evaluate("""() => {
  const file=(path,n)=>({path,format:'GGUF',group:'Chat',size:n*2**30});
  const files=[file('Chat/Instruct.gguf',4),file('Chat/Coder.gguf',5),
               file('Chat/Thinking.gguf',9),file('Chat/Small.gguf',1),
               file('Chat/mmproj-Instruct.gguf',6)];
  showDrive({files,ram:{available:10*2**30},gpus:[{name:'GPU',dedicated:4*2**30}],
             free:9*2**30,total:50*2**30,skipped:0},false);
 }""")
 assert 'Instruct.gguf' in p.inner_text('#localAdvice')
 assert 'chat-Q8.gguf' in p.inner_text('#remoteAdvice')
 p.click('#pickRemote')
 assert p.input_value('#hubFile')=='chat-Q8.gguf'
 p.select_option('#purpose','light')
 assert 'Small.gguf' in p.inner_text('#localAdvice')
 assert 'chat-Q4.gguf' in p.inner_text('#remoteAdvice')
 p.select_option('#purpose','reason')
 assert 'Hybrid trial' in p.inner_text('#localAdvice')
 p.evaluate("() => { $('gpuLayers').value='0'; $('gpuLayers').dispatchEvent(new Event('input')) }")
 assert p.is_hidden('#pickLocal')
 p.select_option('#purpose','code')
 p.click('#pickLocal')
 assert p.input_value('#weights')=='Chat/Coder.gguf'
 p.select_option('#purpose','chat')
 p.evaluate("() => {stock.free=1;updateGuide()}")
 assert p.is_hidden('#pickRemote')
 p.evaluate("() => { $('gpuLayers').value=''; }")
 p.fill('#hubMax','5')
 assert p.locator('#hubFile option').count()==1
 p.fill('#hubQuant','Q8')
 assert p.is_disabled('#hubGet')
 p.fill('#hubMax','10')
 assert p.input_value('#hubFile')=='chat-Q8.gguf'
 p.once('dialog',lambda dialog:dialog.dismiss())
 p.click('#hubGet')
 p.wait_for_selector('#hubStatus:has-text("cancelled")')
 # Reuse the same catalog selection across scans without fetching weights.
 def local_scan(size):
  p.evaluate("""size=>showDrive({files:[{path:'Chat/test.gguf',size,format:'GGUF',group:'Chat'}],
      total:20*2**30,free:10*2**30,skipped:0},false)""",size)
 local_scan(1)
 assert 'Size mismatch' in p.inner_text('#hubPresence')
 assert p.is_disabled('#hubGet') and p.is_hidden('#useLocal')
 local_scan(8*2**30)
 assert 'Déjà présent' in p.inner_text('#hubPresence')
 assert p.is_disabled('#hubGet')
 p.click('#useLocal')
 assert p.input_value('#weights')=='Chat/test.gguf'
 assert 'c'*64 in p.inner_text('#fitDetail')
 assert p.is_disabled('#launch')
 p.unroute('**/api',fake_hub)
 p.click('#scan')
 p.wait_for_selector('#filelist:has-text("keep.gguf")')
 assert p.is_hidden('#useLocal') and p.is_enabled('#hubGet')
 p.click('#hub summary')
 # Exercise the confirmation UI without downloading or running anything.
 p.evaluate("""() => runtimeMenu([{name:'Vulkan',tag:'fixture',cached:false,
              assets:[['runtime.zip','test-hash']]}])""")
 p.once('dialog',lambda dialog:dialog.dismiss())
 shot('runtime','#getRuntime')
 p.click('#getRuntime')
 assert p.is_hidden('#runtimePanel') or p.locator('#runtimeChoice option').count()==0
 def fake_package(route):
  op=route.request.post_data_json["op"]
  if op=="runtime_install":
   route.fulfill(json="verified/llama-server.exe")
  elif op=="inventory":
   route.fulfill(json=dict(files=[],launcher="verified/llama-server.exe",
                           runtimes=["verified/llama-server.exe"],free=1,total=1,skipped=0))
  else:
   route.abort()
 p.route("**/api",fake_package)
 p.once('dialog',lambda dialog:dialog.accept())
 p.click('#getRuntime')
 p.wait_for_selector('#transfer:has-text("Vulkan ready")')
 assert p.input_value('#runtimeChoice')=='verified/llama-server.exe'
 p.unroute("**/api",fake_package)
 p.click('#scan')
 p.wait_for_selector('#filelist:has-text("keep.gguf")')
 # Deterministic capacities, independent of runner hardware.
 p.evaluate("""() => {
  const file=(path,n)=>({path,format:'GGUF',size:n*2**30});
  const files=[file('big.gguf',7),file('exact.gguf',6),file('small.gguf',1),
               file('part-00001-of-00002.gguf',2),file('mmproj-test.gguf',3),
               file('zero.gguf',0),{format:'ONNX',path:'x.onnx',size:1}];
  if(autoFit(files,null).fits.length || autoFit(files,0).fits.length ||
     autoFit([file('large.gguf',20)],23*2**30).fits.length)throw Error('invalid budget');
  setupAutoFit(files,8*2**30,[{name:'Test GPU',dedicated:4*2**30,shared:12*2**30}],false);
 }""")
 assert p.locator('#weights option').count()==5
 assert '2 within budget' in p.inner_text('#fitSummary')
 assert p.input_value('#weights')=='exact.gguf'
 assert p.locator('#weights option').evaluate_all("opts=>opts.map(o=>o.value)")==[
     'exact.gguf','small.gguf','big.gguf','mmproj-test.gguf','zero.gguf']
 p.select_option('#weights','big.gguf')
 assert '1.00 GiB short' in p.inner_text('#fitDetail')
 p.click('#fitPick')
 assert p.input_value('#weights')=='exact.gguf'
 assert '0.00 GiB left' in p.inner_text('#fitDetail')
 assert 'exceeds' in p.inner_text('#fitDetail')
 assert p.is_disabled('#launch')
 p.select_option('#weights','small.gguf')
 assert '5.00 GiB left' in p.inner_text('#fitDetail')
 p.evaluate("""() => setupAutoFit(
   [{format:'GGUF',path:'small.gguf',size:2**30},
    {format:'GGUF',path:'32B.gguf',size:18*2**30},
    {format:'GGUF',path:'too-big.gguf',size:22*2**30}],
   16*2**30,[{name:'8 GiB',dedicated:8*2**30,shared:32*2**30},
             {name:'other',dedicated:6*2**30}],true)""")
 p.click('#hybridPick')
 assert p.input_value('#weights')=='32B.gguf'
 shot('hybrid','#fitDetail')
 assert '5.60 GiB' in p.inner_text('#fitDetail')
 assert '6.40 GiB' in p.inner_text('#hybridHint')
 p.evaluate("""() => {const e=document.getElementById('gpuLayers');
    e.value='0';e.dispatchEvent(new Event('input'))}""")
 assert p.is_hidden('#hybridPick')
 assert p.input_value('#weights')=='32B.gguf'
 assert 'Over estimated budget' in p.inner_text('#fitDetail')
 p.evaluate("""() => showDrive({files:[],ram:{available:1},gpus:[],launcher:'cpu',
    runtimes:['cpu','vulkan'],free:1,total:1,skipped:0},false)""")
 assert p.locator('#runtimeChoice option').count()==2
 p.select_option('#runtimeChoice','vulkan')
 assert p.evaluate("!('runtimes' in stock)")
 p.click('#sample')
 assert p.is_hidden('#ssdPanel') and p.is_hidden('#advisor')
 p.wait_for_selector('#filelist tr')
 p.screenshot(path='dashboard.png',full_page=True)
 shot('drive','h1:visible')
 p.click('#compare')
 assert p.is_hidden('#driveReport')
 shot('compare','#check')
 assert '1 missing · 1 resized · 1 added · 4 same' in p.inner_text('#check')
 p.set_viewport_size({'width':390,'height':830})
 assert p.evaluate('document.body.scrollWidth') <= 390
 p.set_viewport_size({'width':1380,'height':920})
 p.fill('#query','Coder')
 shot('filter','#filelist')
 assert p.locator('#filelist tr').count()==1
 p.click('#scan')
 p.wait_for_selector('#scope:text("LOCAL")')
 p.once('dialog',lambda d:d.accept())
 p.click('#localPack summary')
 p.get_by_role('checkbox',name='Pack keep.gguf').check()
 p.fill('#query','resize')
 assert '1 · 3 B' in p.inner_text('#packTotal')
 with p.expect_download() as local_plan:p.click('#exportPlan')
 assert json.loads(local_plan.value.path().read_bytes())==dict(type='noxforge-pack-v1',files=[dict(path='keep.gguf',size=3)])
 p.fill('#query','')
 p.once('dialog',lambda d:d.accept())
 with p.expect_download() as exported:p.click('#manifest')
 baseline=exported.value.path()
 assert not {'runtimes','launcher','ram','gpus','packages'}.intersection(json.loads(baseline.read_text()))
 manifest=json.loads(baseline.read_text())
 assert set(manifest)=={'demo','skipped','files'}
 assert all(set(row)=={'path','size'} for row in manifest['files'])
 (folder/'missing.gguf').unlink()
 (folder/'resize.gguf').write_bytes(b'new size')
 (folder/'added.onnx').touch()
 p.click('#scan')
 p.wait_for_selector('#filelist:has-text("added.onnx")')
 assert p.is_disabled('#exportPlan')
 p.fill('#query','keep')
 p.set_input_files('#baseline',baseline)
 p.wait_for_selector('#check:has-text("1 missing · 1 resized · 1 added · 1 same")')
 assert 'missing.gguf' in p.inner_text('#changes')
 shot('changes','#changes')
 p.click('#driveReport summary')
 with p.expect_download() as report:p.click('#reportDownload')
 summary=report.value.path().read_text()
 assert summary==p.inner_text('#reportPreview')
 assert summary.splitlines()==[
  'NoxForge | Drive check | Scan complete',
  'Before: 3 | After: 3','Missing: 1 | Resized: 1 | Added: 1',
  'Same path and size: 1','Skipped before: 0 | Skipped after: 0',
  'File contents were not verified.']
 p.click('#dismiss')
 assert p.is_hidden('#driveReport') and not p.text_content('#reportPreview')
 def check_json(data,expected):
  p.set_input_files('#baseline',dict(name='test.json',mimeType='application/json',buffer=data))
  p.wait_for_selector('#check:has-text("'+expected+'")')
 check_json(b'{','Invalid JSON')
 assert not p.inner_text('#changes') and p.is_hidden('#driveReport')
 old=json.loads(baseline.read_bytes())
 old['demo']=True
 check_json(json.dumps(old).encode(),'Demo exports')
 old['demo']=False
 old['skipped']=1
 old['files'][0]['path']='<img src=x>'
 check_json(json.dumps(old).encode(),'Incomplete scan')
 assert p.locator('#changes img').count()==0
 assert 'Incomplete scan' in p.text_content('#reportPreview') and '<img' not in p.text_content('#reportPreview')
 old['files'].append(old['files'][0])
 check_json(json.dumps(old).encode(),'duplicate paths')
 p.click('button[data-page=lab]')
 p.click('#tabs button:nth-child(2)')
 assert p.locator('#plot circle').count()==10
 shot('lab','#plot')
 p.click('#export')
 with p.expect_download() as dl:p.click('#downloads a:first-child')
 print(dl.value.suggested_filename)
 p.set_viewport_size({'width':390,'height':830})
 assert p.evaluate('document.body.scrollWidth') <= 390
 p.click('button[data-page=library]')
 p.wait_for_selector('#models button')
 p.set_viewport_size({"width":1380,"height":920})
 shot('models','#models')
 p.click('#models button')
 p.set_viewport_size({'width':1380,'height':920})
 p.fill('#message','test')
 p.click('#visionBox summary')
 p.set_input_files('#photo',dict(name='broken.png',mimeType='image/png',buffer=b'bad'))
 p.click('#send')
 p.wait_for_selector('#notice:has-text("Cannot read this image")')
 image=p.locator('#send').screenshot()
 p.set_input_files('#photo',dict(name='private.png',mimeType='image/png',buffer=image))
 p.set_input_files('#file','README.md')
 p.click('#send')
 p.wait_for_selector('article:nth-child(2):has-text("reply")')
 assert 'NoxForge' in mock.calls[-1]['messages'][0]['content']
 jpeg=mock.calls[-1]['messages'][0]['images'][0]
 assert jpeg.startswith('/9j/') and not p.input_value('#photo')
 assert jpeg not in p.evaluate("JSON.stringify(historyTurns)")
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
 assert jpeg not in chat.value.path().read_text(encoding="utf-8")
 assert chat.value.suggested_filename=="noxforge-chat.json"
 p.click("#store")
 p.select_option('#protectMode','plain')
 shot('plain')
 p.click('#protectOK')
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
 # Exercise password protection with a synthetic conversation.
 p.click('button[data-page=chat]')
 p.evaluate("""() => {
  const c={title:'Réseau de démonstration',engine:'llama.cpp',model:'Demo GGUF',
   turns:[{role:'user',content:'Comment isoler mon réseau invité ?'},
          {role:'assistant',content:'Crée un VLAN invité, associe-le à un SSID dédié et bloque ses accès au LAN. Autorise le DNS, le DHCP et la sortie Internet.'}]};
  chats.push(c);openChat(c)
 }""")
 shot('chat','#turns')
 p.click('#store')
 assert p.input_value('#protectMode')=='sealed'
 shot('locked')
 secret='fixture-only-long-passphrase'
 p.fill('#keyInput',secret)
 p.fill('#repeatInput',secret)
 p.click('#protectOK')
 p.wait_for_selector("#notice:has-text('Snapshot saved')")
 import sqlite3
 with sqlite3.connect(gui.local_tools.DATABASE) as db:
  title,raw=db.execute("select title,content from chats").fetchone()
  assert "Encrypted" in title and 'VLAN' not in raw and secret not in raw
  assert json.loads(raw)['sealed']==1
 p.reload()
 p.wait_for_selector('#location:has-text("Models/")')
 p.click('button[data-page=saved]')
 p.wait_for_selector('#archiveList article')
 shot('saved')
 p.click('#archiveList button:first-of-type')
 p.fill('#keyInput','incorrect-password')
 p.click('#protectOK')
 p.wait_for_selector('#notice:has-text("Wrong password")')
 shot('error')
 p.click('#archiveList button:first-of-type')
 p.fill('#keyInput',secret)
 shot('unlock')
 p.click('#protectOK')
 p.wait_for_selector('#turns article:nth-child(2):has-text("VLAN")')
 shot('restored','#turns')
 p.click('button[data-page=system]')
 p.wait_for_selector('#specs:has-text("Logical CPUs")')
 shot('system','#specs')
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
 assert '5,60 Gio' in demo.inner_text('#fitOutput')
 demo.fill('#ram','24')
 assert '2,40 Gio' in demo.inner_text('#fitOutput')
 demo.click('#copyFit')
 assert demo.evaluate('window.copied')=='https://rafael12g.github.io/noxforge/?lang=fr#fit=18,24,8'
 demo.click('#share')
 assert demo.evaluate('window.copied')=='https://rafael12g.github.io/noxforge/?lang=fr'
 demo.set_viewport_size({'width':360,'height':800})
 demo.goto((source/'docs/index.html').as_uri()+'?lang=fr#fit=18,16,0')
 assert demo.locator('html').get_attribute('lang')=='fr'
 assert 'dépassé' in demo.inner_text('#fitOutput')
 demo.click('#run')
 assert demo.inner_text('#result')=='Différences · 3'
 assert demo.evaluate('document.body.scrollWidth')<=360
 assert all(url.startswith('file:') for url in requests)
 demo.set_viewport_size({'width':1380,'height':920})
 shot('web','#compare',demo)
 shot('webdrive','#drives',demo)
 print('OK')
