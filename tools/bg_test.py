# Battle backdrops: for every map that can host a battle, jump there, start a real battle (party sprites and enemies on top),
# check battleBgKey() picks the expected picture and the picture is loaded, and save a screenshot to tools/shots/bg-<map>.png.
import sys, os, base64, threading, socketserver, http.server, functools
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SHOTS=os.path.join(ROOT,'tools','shots'); os.makedirs(SHOTS,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
LE=['tom','grace','rose','amy']; LA=['tom','tnb','nara']
# qa-coh05: Grump Hollow gets its own woods once the Art Library picture bg-29-grump-hollow is approved and baked; until then the pond.
HOLLOW='hollow' if os.path.exists(os.path.join(ROOT,'bgs','29-grump-hollow.webp')) else 'pond'
CASES=[('town','pond',LE),('hollow',HOLLOW,LE),('reeds','pond',LE),('schoolyard','classroom',LE),('school','classroom',LE),('cafetorium','cafe',LE),
 ('stacks','stacks',LE),('readroom','readroom',LE),('moonclub','club',LE),('dome','dome',LE),('terminal','term',LE),('gatezero','gate',LE),
 ('blvd','griffith',LA),('jpark','griffith',LA),('griffith','griffith',LA),('studio','lot',LA),('backlot','lot',LA),('stage7','stage',LA),('stageset','stage',LA),
 ('oakpark','park',LA),('oak','oak',LA),('crown','canopy',LA),('carbarn','barn',LA),('boiler','boiler',LA)]
fails=[]
# bghd1: the bake script turns any approved picture into a 2048 x 1152 backdrop in bgs/hd (16:9 as is, other shapes cropped from the middle, smaller ones enlarged).
import importlib.util, shutil, tempfile
from PIL import Image
spec=importlib.util.spec_from_file_location('bbg',os.path.join(ROOT,'tools','sprite-bake','bake_battle_bg.py')); bbg=importlib.util.module_from_spec(spec); spec.loader.exec_module(bbg)
tmp=tempfile.mkdtemp(); os.makedirs(os.path.join(tmp,'tools','sprite-bake','src')); os.makedirs(os.path.join(tmp,'bgs')); bbg.ROOT=tmp
for size in [(2048,1152),(1920,1080),(1536,1536),(1024,1536)]:
    Image.new('RGB',size,(90,120,80)).save(os.path.join(tmp,'tools','sprite-bake','src','bghd-test-bake.png'))
    got=Image.open(bbg.bake('test-bake')).size
    if got!=(2048,1152): fails.append(f'bake_battle_bg {size}: made {got}')
shutil.rmtree(tmp)
with sync_playwright() as pw:
    kw={'args':['--headless=new','--no-proxy-server']}
    if os.environ.get('CHROMIUM'): kw['executable_path']=os.environ['CHROMIUM']
    br=pw.chromium.launch(**kw); pg=br.new_page(viewport={'width':430,'height':860}); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b2Start'); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{ splash.active=false; document.getElementById('splash').hidden=true; }")
    for mid,want,party in CASES:
        ok=pg.evaluate("(m)=>window.__LE.go(m)",mid)
        if not ok: fails.append(f'{mid}: no such map'); continue
        pg.evaluate("(party)=>{ window.__LE.b2Start({party:party,level:12,foes:[['mudling','front']],bag:[],heart:0}); }",party)
        pg.wait_for_timeout(900)
        got=pg.evaluate("()=>{ const k=battleBgKey(); const im=BG_IMG[k]; return [k, !!(im&&im.complete&&im.naturalWidth===1152&&im.naturalHeight===648)]; }")
        if got[0]!=want or not got[1]: fails.append(f'{mid}: wanted {want}, got {got}')
        open(os.path.join(SHOTS,f'bg-{mid}.png'),'wb').write(base64.b64decode(pg.evaluate("()=>document.getElementById('battle-canvas').toDataURL()").split(',')[1]))
        pg.evaluate("()=>{ const L=window.__LE; if(L.B2.active&&L.B2.end) L.B2.end(); }")
        pg.evaluate("()=>{ try{ window.__LE.B2.active=false; window.__LE.battle.active=false; document.getElementById('battle').hidden=true; }catch(e){} }")
        print(mid,got)
    real=[e for e in errs if 'AudioContext' not in e and 'autoplay' not in e.lower()]
    if real: fails.append(f'errors: {real[:5]}')
    br.close()
print('FAILS:',fails); sys.exit(1 if fails else 0)
