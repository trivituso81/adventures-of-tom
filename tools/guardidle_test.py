# guardidle1 (Tom 2026-12-05): "additional guard animations - to be changed after a character raises their guard, and then when the guard ends it should transition from this to removing the guard animation. we could call this guard idle".
# Usage (repo root): python3 -I tools/guardidle_test.py   prints FAILS: [] when all pass.
# Per family member with a guard idle clip: the rise plays, then the guard idle loop (never the guard clip's held stretch), it loops while the guard stays up, and when the guard goes down the lowering plays from the pose and the standing picture returns. Also checks the clip lines up with the pose.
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
# Which clip a frame belongs to: every clip's frames are canvases, so look the picture up in each clip's own frame list.
PROBE="""([who,t])=>{
  const g=msStateClip(who,'guard'),gi=msStateClip(who,'guardidle'),G=BCLIPS[g],I=BCLIPS[gi];
  const u=B3.F.party.find(x=>x.id===who),vu=B3.view.u[u.key];
  const f=b3cMemberFrame(u,vu,t,null);
  const where=C=>C.frames.indexOf(f);
  return {g,gi,gi_i:where(I),g_i:where(G),on:b3cGuarding(u),rise:G.rise,lower:G.lower,n:G.n,none:f==null};
}"""
with sync_playwright() as pw:
    kw={'args':['--headless=new','--no-proxy-server']}
    if os.environ.get('CHROMIUM'): kw['executable_path']=os.environ['CHROMIUM']
    br=pw.chromium.launch(**kw); pg=br.new_page(viewport={'width':430,'height':860},device_scale_factor=1); errs=[]
    pg.on('pageerror',lambda e: errs.append('page error: '+str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3Start',timeout=180000); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{ B7.speed=1; b7SetDiff('grace'); b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; }")
    who_all=pg.evaluate("()=>Object.keys(B3_CAST).filter(w=>msStateClip(w,'guard')&&msStateClip(w,'guardidle'))")
    need(len(who_all)>=9,f'guard idle clips found for only {who_all}')
    for who in who_all:
        pg.evaluate("([p,f,s])=>{ splash.active=false; document.getElementById('splash').hidden=true; b3Lab(0,{seed:s,party:p,formation:null,foes:f}); }",[[who],[{'id':'mudling','row':'front'}],7])
        pg.wait_for_function("()=>window.__LE.battle.state==='command'&&B3.actor",timeout=40000)
        pg.evaluate("([w])=>{ for(const s of ['guard','guardidle','idle']) b3cWant(msStateClip(w,s),60000); }",[who])
        pg.wait_for_function("(w)=>['guard','guardidle','idle'].every(s=>bclipReady(msStateClip(w,s)))",arg=who,timeout=60000)
        # drive the guard state directly through the frame function, on a clock of our own (no fight timers involved)
        r=pg.evaluate("""([who])=>{
          const u=B3.F.party.find(x=>x.id===who),vu=B3.view.u[u.key],C=b3cGuardClip(u),I=b3cGet(who,'guardidle',9000),out={rise:[],idle:[],lower:[],after:null,n:0};
          const kind=f=>I.frames.indexOf(f)>=0?'I':C.frames.indexOf(f)>=0?'G':'?';
          const pic=f=>I.frames.indexOf(f)>=0?I.frames.indexOf(f):C.frames.indexOf(f);
          let t=100;                                          // 0.0 s: standing, guard off
          const seq=[];
          for(let k=0;k<10;k++){ seq.push(['stand',kind(b3cGuardFrame(C,u.key,false,t,I)),pic(b3cGuardFrame(C,u.key,false,t,I))]); t+=.05; }
          for(let k=0;k<160;k++){ const f=b3cGuardFrame(C,u.key,true,t,I); seq.push(['up',kind(f),pic(f)]); t+=.03; }   // 4.8 s with the guard up
          for(let k=0;k<160;k++){ const f=b3cGuardFrame(C,u.key,false,t,I); seq.push(['down',kind(f),pic(f)]); t+=.03; }
          return {seq,rise:C.rise,lower:C.lower,gn:C.n,in_:I.n,dur:I.dur};
        }""",[who])
        seq=r['seq']; up=[s for s in seq if s[0]=='up']; down=[s for s in seq if s[0]=='down']
        kinds=''.join(s[1] for s in up)
        need(kinds.startswith('G')and kinds.endswith('I')and 'GI' in kinds and 'IG' not in kinds,f'{who}: up sequence is not rise then idle: {kinds}')
        need(kinds.count('I')>=60,f'{who}: idle shows for too short a time ({kinds.count("I")} of {len(kinds)})')
        idle_pics=[s[2] for s in up if s[1]=='I']
        need(idle_pics[0]==0,f'{who}: the idle does not start on its first picture: {idle_pics[:3]}')
        need(len(set(idle_pics))>=20,f'{who}: idle loop shows only {len(set(idle_pics))} different pictures')
        if (r['dur'] or 0)<=4000: need(max(idle_pics)==r['in_']-1 or max(idle_pics)>=r['in_']-3,f'{who}: idle never reaches its end (max {max(idle_pics)} of {r["in_"]})')   # guardidlerate1: a 20 s loop is not played to its end in the 4.8 s window; its first picture and its different pictures are still checked
        dk=''.join(s[1] for s in down)
        need(dk.startswith('G') and 'I' not in dk,f'{who}: lowering used the idle clip: {dk[:40]}')
        low=[s[2] for s in down if s[1]=='G']
        need(low[0]>=r['lower']-1 and low[0]<=r['lower']+1,f'{who}: lowering does not start at the pose (starts {low[0]}, pose {r["lower"]})')
        need(low[-1]<=2,f'{who}: standing picture does not return after lowering (ends on {low[-1]})')
        pg.click('#b3-exit'); pg.wait_for_timeout(400)
    need(not errs,f'page errors: {errs[:3]}')
    br.close()
print('FAILS:',fails)
