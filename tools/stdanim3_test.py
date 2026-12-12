# stdanim3 (card c-stdanim3, Tom 2026-12-11): Tom's Frequent Flier and Star Baker play their own standard battle clips; his Gamer Vibe keeps the old ones.
# Usage (repo root): python3 -I tools/stdanim3_test.py   prints FAILS: [] when all pass. Shots go to tools/shots/stdanim3-*.png (951 x 648, the iPhone Duo unfolded).
import threading, http.server, socketserver, functools, os, json, re, statistics
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); SHOTS=os.path.join(HERE,'shots'); os.makedirs(SHOTS,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def handle_error(self,*a): pass
srv=Srv(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start(); port=srv.server_address[1]
fails=[]
def check(n,ok,x=''):
    print(('ok   ' if ok else 'FAIL ')+n+(' '+str(x) if (x and not ok) else ''),flush=True)
    if not ok: fails.append(n)
V={'tom_flier':'ff','tom_baker':'sb'}; WIRED='idle guard guardidle hit dodge ko run give cast'.split(); ALL=WIRED+['runstart','tired']
def clip(n):
    return json.loads(re.search(r'bclipDefine\("[^"]+",(\{.*\})\);',open(os.path.join(ROOT,'data/clips',n+'.js'),encoding='utf-8').read(),re.S).group(1))
for v,c in V.items():
    for st in ALL: check(f'files: tom_{c}_std_{st} clip and picture exist',os.path.exists(os.path.join(ROOT,f'data/clips/tom_{c}_std_{st}.js')) and os.path.exists(os.path.join(ROOT,f'art/clips/tom_{c}_std_{st}.webp')))
    idle=statistics.median(r[3] for r in clip(f'tom_{c}_std_idle')['rects'])/4
    for st in ('hit','dodge','run','guard'):
        D=clip(f'tom_{c}_std_{st}'); rows=D['rects'][0][3]/D['k']
        check(f'{v}: {st} stands within 3 percent of the idle figure height (no size pop)',abs(rows/idle-1)<=.03,(rows,idle))
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.environ.get('CHROME') or os.environ.get('CHROMIUM') or '/usr/bin/google-chrome',args=['--headless=new','--no-proxy-server','--no-sandbox']); pg=br.new_page(viewport={'width':951,'height':648}); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3LabSolo',timeout=180000); pg.wait_for_timeout(1500)
    for vibe,c in list(V.items())+[('tom_gamer',None)]:
        pg.evaluate("([v])=>{ B7.speed=1; splash.active=false; document.getElementById('splash').hidden=true; b3LabReset(); b3LabSolo('tom',v); }",[vibe])
        pg.wait_for_function("()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&!!B3.actor",timeout=90000); pg.wait_for_timeout(500)
        got=pg.evaluate("(S)=>Object.fromEntries(S.map(s=>[s,b3cOf('tom',s)]))",ALL[:9])
        if c:
            for st in WIRED: check(f'{vibe}: {st} plays tom_{c}_std_{st}',got.get(st)==f'tom_{c}_std_{st}',got.get(st))
        else:
            for st in ('idle','guard','hit','ko','run'): check(f'tom_gamer: {st} keeps the old tom clip, not a standard Vibe clip',bool(got.get(st)) and '_std_' not in got[st],got.get(st))
        if c:
            pg.evaluate("(S)=>{ for(const s of S) b3cWant(b3cOf('tom',s),60000); }",['idle','guard','guardidle','hit','dodge','ko','run'])
            pg.wait_for_function("(S)=>S.every(s=>bclipReady(b3cOf('tom',s)))",arg=['idle','guard','guardidle','hit','dodge','ko','run'],timeout=90000)
            r=pg.evaluate("""()=>{ const u=B3.F.party.find(x=>x.id==='tom'),vu=B3.view.u[u.key],out={};
              for(const t of [100,100.6,101.2,101.8,102.4]){ const f=b3cMemberFrame(u,vu,t,null); out[t]=!!f; }
              const H=b3cGet('tom','hit',9000),K=b3cGet('tom','ko',9000),I=b3cGet('tom','idle',9000);
              return {frames:out,hit:H&&H.n,ko:K&&K.n,idle:I&&I.n,wrap:I&&I.wrap};}""")
            check(f'{vibe}: the member frame draws a picture on every probe',all(r['frames'].values()),r)
            check(f'{vibe}: hit, ko and idle clips are loaded with their pictures',bool(r['hit'] and r['ko'] and r['idle']),r)
        pg.wait_for_timeout(800); pg.screenshot(path=os.path.join(SHOTS,f'stdanim3-{vibe}-idle.png'))
    check('no page errors',not errs,errs[:3])
print('FAILS:',fails)
