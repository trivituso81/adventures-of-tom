#!/usr/bin/env python3
"""run_always_test.py (runalways1, 2026-11-30): a family member who crosses the field to a monster is always drawn running, going and coming back, never gliding.
Tom (11-30 19:15): "how do we ensure that any move where a character approaches the enemy is preceded and followed by a run and never glide".
Glide = the idle video slid across the field. It happened twice for two different reasons, so both are checked:
  1. The video: every run clip of Tom, Grace, Rose and Deedee, as the game plays it (the spec's trim in data/moves/body-<who>-run.json applied to the baked pictures), has
     no standing picture in it. The check is the size of the change between neighbouring pictures of the source video: standing is about 1, running is 7 or more; every step must be 4 or more.
     (Grace's re-made run video stood still for its first 0.7 s and the crossing lasts 0.55 s: only the standing start was ever shown.)
  2. The game, in a real Lab fight in Chrome: every move of the four is played from the deck, and while a body crosses the field (a clip move's way out and way back, or a path move's
     moving legs) the picture drawn is never the stand-in (b3cStandIn). Then once more with the run video made to look 'still loading' for 1 s after the choice: the move must wait for
     it (engine/b3-play.js b3PlayMove) and still never glide.
Run (repo root): python3 tools/run_always_test.py        Env: CHROMIUM, MOVES=n (moves per member, 0 = all)"""
import threading, http.server, socketserver, functools, os, re, subprocess, sys, json
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
LIMIT=int(os.environ.get('MOVES','0')); WHO=['tom','grace','rose','deedee']; STEP_MIN=4.0
fails=[]
def need(ok,what):
    print(('ok   ' if ok else 'FAIL ')+what[:300])
    if not ok: fails.append(what)

# 1. the videos
def source_frames(path):
    import tempfile
    d=tempfile.mkdtemp(prefix='runalways')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',path,'-vf','scale=120:-1',d+'/%04d.png'],check=True)
    return [np.asarray(Image.open(os.path.join(d,f)).convert('L'),dtype=float) for f in sorted(os.listdir(d))]
for w in WHO:
    hdr=open(os.path.join(ROOT,'data','clips',w+'-run.js'),encoding='utf8').read()
    m=re.search(r'Baked from: (\S+) \(.*?(\d+) to (\d+) step (\d+)',hdr)
    if not m: need(False,w+' run clip: cannot read its source from the header'); continue
    src,a,b,st=m.group(1),int(m.group(2)),int(m.group(3)),int(m.group(4))
    F=source_frames(os.path.join(ROOT,src))[a:b+1:st]
    spec=json.load(open(os.path.join(ROOT,'data','moves','body-%s-run.json'%w),encoding='utf8'))['live']['body']; t=spec.get('trim')
    f,to=(t['from'],t['to']) if t else (0,len(F)-1)
    e=[float(np.abs(F[i+1]-F[i]).mean()) for i in range(f,to)]
    need(bool(e) and min(e)>=STEP_MIN,'%s run video: every step of the stretch the game plays (pictures %d to %d) shows movement; smallest step %.1f, needs %.1f%s'%(w,f,to,min(e) if e else 0,STEP_MIN,'' if t else ' (no trim in the spec)'))

# 2. the game
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def handle_error(self,*a): pass
srv=Srv(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
INSTR="""()=>{ window.__glide=[]; window.__runUse={}; window.__slow=null;
  const si=window.b3cStandIn; window.b3cStandIn=function(u,vu,t,reach,t0){
    const B=B3P.body[u.key]; let bad=false;
    if(B&&B.kind==='cmove') bad=true;   // out, in and home phases draw the run video; the middle draws the move's clip, which is not a stand-in
    else if(B&&B.kind==='path'&&!reach){ const e=t-B.t0,K=B.keys; let i=0; while(i<K.length-2&&e>=K[i+1].t) i++; if(K[i+1].x!==K[i].x&&e<K[K.length-1].t) bad=true; }   // legs moving along a path
    if(bad) window.__glide.push([u.id,B.kind,Math.round(t*100)/100,(B.keys||[]).map(k=>[k.f,Math.round(k.x),Math.round(k.t*100)/100]),window.__cur]);
    return si.apply(this,arguments); };
  const lf=window.bclipLoopFrame; window.bclipLoopFrame=function(C){ if(C&&/_run$/.test(C.id||'')) window.__runUse[C.owner]=(window.__runUse[C.owner]||0)+1; return lf.apply(this,arguments); };
  const rd=window.bclipReady; window.bclipReady=function(id){ const S=window.__slow; if(S&&id===S.id&&performance.now()<S.until) return false; return rd.apply(this,arguments); }; }"""
PREP="""()=>{ for(const p of B3.F.party) { p.pep=10; if(!p.ko) p.hp=p.maxHp; } for(const f of B3.F.foes) { f.hp=f.maxHp=99999; if(!f.broken&&!f.flusterTurn) { f.pips=f.maxPips; f.pipLock=false; } } b3ViewSync(); b3Render(); }"""
def wait_cmd(pg,t=60000): pg.wait_for_function("()=>window.__LE.battle.state==='command'&&(B3.actor||B3.ui==='done')",timeout=t)
def play(pg,slow):
    pg.evaluate("()=>{ b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; b3Lab(0,{seed:7}); }")
    wait_cmd(pg); pg.wait_for_timeout(300); pg.evaluate("()=>{ B7.speed=2; }"); pg.evaluate(INSTR)
    done={}; crossed={}; waits=[]
    for _ in range(80):
        wait_cmd(pg)
        if pg.evaluate("()=>B3.ui==='done'"): break
        pg.evaluate(PREP); pg.wait_for_timeout(150)
        who=pg.evaluate("()=>B3.actor.id"); full=pg.evaluate("()=>B3.deck.map(e=>e.name)"); plain=pg.evaluate("()=>B3.deck.filter(e=>!e.ruckus).map(e=>e.name)")
        d=done.setdefault(who,set()); pend=[n for n in plain if n not in d]
        if LIMIT: pend=pend[:max(0,LIMIT-len(d))]
        if not pend:
            if all(len(done.get(x,()))>=min(len(plain),LIMIT or 99) for x in done) and len(done)>=len(WHO): break
            n=plain[0]
        else: n=pend[0]
        d.add(n); j=full.index(n); pg.evaluate('(n)=>{ window.__cur=n; }',who+':'+n)
        if slow: pg.evaluate("()=>{ const id=b3cOf(B3.actor.id,'run'); window.__slow={id,until:performance.now()+1000}; }")
        t0=pg.evaluate("()=>performance.now()")
        pg.mouse.move(2,2)
        if j<9: pg.keyboard.press('Digit'+str(j+1))
        else: pg.evaluate("(i)=>b3Select(i)",j)
        pg.wait_for_timeout(200); pg.keyboard.press('Enter')
        pg.wait_for_timeout(500); wait_cmd(pg,90000)
    return done,pg.evaluate("()=>({glide:window.__glide,use:window.__runUse})")
with sync_playwright() as p:
    ex=os.environ.get('CHROMIUM'); b=p.chromium.launch(executable_path=ex) if ex else p.chromium.launch()
    pg=b.new_page(viewport={'width':390,'height':844}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3Start&&typeof msLive==="function"&&MS.n>0',timeout=180000); pg.wait_for_timeout(1500)
    for slow in (False,True):
        done,r=play(pg,slow); tag='run video made to load late (1 s)' if slow else 'normal loading'
        n=sum(len(v) for v in done.values())
        need(n>=8,'%s: %d moves of %s played'%(tag,n,', '.join('%s %d'%(k,len(v)) for k,v in done.items())))
        need(not r['glide'],'%s: no crossing drew the idle video sliding%s'%(tag,'' if not r['glide'] else ' (first: %s, %d in all)'%(r['glide'][0],len(r['glide']))))
        need(all(r['use'].get(w,0)>0 for w in WHO if w in done),'%s: every member who moved was drawn from their run video (uses %s)'%(tag,r['use']))
    need(not [e for e in errs if 'AudioContext' not in e],'no page errors %s'%errs[:2])
    b.close()
print('FAILS:',fails); sys.exit(1 if fails else 0)
