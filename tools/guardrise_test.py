# guardrise1 (Tom 2026-12-04): "currently all characters are going into a give animation (an old frame) between idle and guard". Usage (repo root): python3 -I tools/guardrise_test.py   prints FAILS: [] when all pass.
# For each family member with a guard video: commit the Guard command through the real path and check that no give or cast pose or give video plays, and that the guard video shows.
# just like the others and not stay in guard pose". Usage (repo root): python3 -I tools/guardrise_test.py   prints FAILS: [] when all pass.
# For each family member with a guard video (Tom first): put the guard up, check the guard video shows; end the fight in a win (the real
# b3Finish path) and check the victory video plays and the guard video is no longer drawn; then do the same with a shield (sh>0) and a stance.
import threading, http.server, socketserver, functools, os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def handle_error(self,*a): pass
srv=Srv(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start(); port=srv.server_address[1]
fails=[]
def need(c,w):
    if not c: fails.append(w)
SPY="""()=>{ if(window.__spy) return; window.__spy=[]; const g=b3cGuardFrame,o=bclipFrameAt;
  b3cGuardFrame=function(C){ window.__spy.push('guard:'+C.id); return g.apply(this,arguments); };
  bclipFrameAt=function(C){ window.__spy.push('once:'+C.id); return o.apply(this,arguments); }; }"""
with sync_playwright() as pw:
    kw={'args':['--headless=new','--no-proxy-server']}
    if os.environ.get('CHROMIUM'): kw['executable_path']=os.environ['CHROMIUM']
    br=pw.chromium.launch(**kw); pg=br.new_page(viewport={'width':430,'height':860},device_scale_factor=1); errs=[]
    pg.on('pageerror',lambda e: errs.append('page error: '+str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3Start',timeout=180000); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{ B7.speed=1; b7SetDiff('grace'); b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; }")
    pg.evaluate(SPY)
    who_all=pg.evaluate("()=>Object.keys(B3_CAST).filter(w=>msStateClip(w,'guard'))")
    need('tom' in who_all,f'no guard clip for tom: {who_all}')
    for who in who_all:
        pg.evaluate("([p,f,s])=>{ splash.active=false; document.getElementById('splash').hidden=true; b3Lab(0,{seed:s,party:p,formation:null,foes:f}); }",[[who],[{'id':'mudling','row':'front'}],7])
        pg.wait_for_function("()=>window.__LE.battle.state==='command'&&B3.actor",timeout=40000)
        pg.evaluate("([w])=>{ for(const s of ['guard','idle','give']) b3cWant(msStateClip(w,s),60000); }",[who])
        pg.wait_for_function("(w)=>['guard','idle'].every(s=>bclipReady(msStateClip(w,s)))",arg=who,timeout=60000)
        pg.evaluate("()=>{ window.__spy.length=0; window.__poses=[]; }")
        key=pg.evaluate("()=>B3.F.party[0].key")
        ok=pg.evaluate("([k])=>b3Commit(b3GuardSkill().id,k)",[key])
        need(ok is not False,f'{who}: Guard command was refused')
        for _ in range(90):
            pg.evaluate("([k])=>{ b3Update(1/30); const b=B3P.body[k]; if(b) window.__poses.push(b.kind+':'+(b.f||b.state||'')); }",[key]); pg.wait_for_timeout(15)
        poses=[x for x in pg.evaluate("()=>window.__poses.slice()") if not x.startswith('hit:')]   # a monster's attack lands later in the turn: a hit is not the Guard command's pose
        spy=pg.evaluate("()=>window.__spy.slice()")
        need(not poses,f'{who}: a pose or clip played for the Guard command: {sorted(set(poses))}')
        gv=pg.evaluate("(w)=>msStateClip(w,'give')",who)
        need(not(gv and ('once:'+gv) in spy),f'{who}: give video played for Guard')
        need(any(x.startswith('guard:') for x in spy),f'{who}: guard video never showed: {sorted(set(spy))[:4]}')
        pg.click('#b3-exit'); pg.wait_for_timeout(400)
    need(not errs,f'page errors: {errs[:3]}')
    br.close()
print('FAILS:',fails)
