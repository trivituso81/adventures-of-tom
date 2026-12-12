#!/usr/bin/env python3
"""whoopee_test.py (whoopee1, 2026-12-02): Rose's Mega Whoopee-Cushion Trap in a real Battle 3 fight, in Chrome, at normal speed, portrait then landscape.
Starts a Battle Lab fight with the move usable on the first turn (b3Lab cfg.first), waits for Rose's turn, gives her 10 Pep, selects the move and presses Use (Enter).
From that press it records, every frame: the battle clock, the camera zoom, the cushion (where it is, which picture), the drawn shape of each monster, the status pills shown
and when the next unit's turn starts. Checks:
  1. the next turn starts 10.6 to 11.4 s after Use (game clock, the 1.0 s banner plus the 10.0 s move), with no hang after the spotlight clears;
  2. the camera is at about 1.34 on Rose in Act 1 and about 1.22 on the monsters in Act 2;
  3. the cushion leaves Rose's side and slides RIGHT TO LEFT, and stops under the monsters (its x inside their span);
  4. the hit (damage) shows at 4.37 s, and every status the move puts on a monster shows by 5.35 s, its pills one after another;
  5. no PFFFFRT! or MASTER OF MISCHIEF words, no white flash, no code burst on a monster while the blast shows;
  6. a Boss wears ONE Whoopee status (Shamed, which fumbles), not Embarrassed and Shamed side by side.
Sheets: tools/shots/whoopee-portrait.png and whoopee-landscape.png (frames at the beats).
Run (repo root): python3 tools/whoopee_test.py [fight id]   (default new2; new6 is the Boss)   Env: CHROMIUM, OUT."""
import threading, http.server, socketserver, functools, os, sys, json, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
OUT=os.environ.get('OUT',os.path.join(HERE,'shots')); os.makedirs(OUT,exist_ok=True)
MOVE='mega_whoopee_cushion_trap'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def handle_error(self,*a): pass
srv=Srv(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
if not all(os.path.exists(os.path.join(ROOT,'data','stage','rose-%s.js'%k)) for k in ('cushion3q','cushionflat','wct_tootburst')):
    print('SKIP: the three cutouts (stage-rose-cushion3q, -cushionflat, -wct_tootburst) are not baked yet, so the move plays its plain video. Run again after the art-bake job (card c-whoopee2).'); sys.exit(0)
fails=[]
def need(ok,what):
    print(('ok   ' if ok else 'FAIL ')+what[:400])
    if not ok: fails.append(what)
def errors(errs): return [e for e in errs if 'AudioContext' not in e and 'autoplay' not in e.lower() and 'Failed to load resource' not in e and 'Hiccup' not in e]
SHOTS=[0.5,1.5,2.5,3.5,4.5,5.5,6.2,6.6,7.0,7.6,8.6,9.6,10.6]
# a frame logger hooked on the game's own clock (B3P.t), started at the Use press
REC="""()=>{ window.__R=window.__R||[]; window.__W=window.__W||[]; window.__R.length=0; window.__W.length=0; window.__T0=null; window.__WALL0=null; window.__next=null; window.__nextWall=null;
  const r=x=>Math.round(x*1000)/1000;
  if(!window.__hooked) { window.__hooked=true;
    const S=b3Show; window.b3Show=function(b){ if(window.__T0!=null) window.__W.push([r(B3P.t-window.__T0),b.t,b.tgt||b.who||null,b.id||null,b.t==='hit'?b.dmg:null]); return S.apply(this,arguments); };
    const W=b3Word; window.b3Word=function(t){ if(window.__T0!=null) window.__W.push([r(B3P.t-window.__T0),'word',String(t)]); return W.apply(this,arguments); };
    const loop=()=>{ try { if(window.__T0!=null&&window.__next==null) {
        const t=B3P.t-window.__T0,C=B3WP.cush,foes={};
        for(const f of B3.F.foes) { const o=typeof b3gFoeOffset==='function'?b3gFoeOffset(f.key,B3P.t):null; foes[f.key]=o?[r(o.sx||1),r(o.sq||1),r(o.dy||0)]:[1,1,0]; }
        const cam=typeof B3SD!=='undefined'&&B3SD.cam?B3SD.cam:null;
        window.__R.push({t:r(t),cam:(()=>{ const c=typeof b3sdCam==="function"?b3sdCam(B3P.t):null; return c?r(c.z):1; })(),cush:C?{x:Math.round(C.x),x0:Math.round(C.x0),t0:r(C.t0-window.__T0),blast:C.blast!=null}:null,foes,flash:!!(B3P.flash&&B3P.t<B3P.flash.t0+B3P.flash.dur),spark:B3P.fx.some(f=>f.kind==='burst'),turn:B3.turnOf,cmd:window.__LE.battle.state==='command'});
        if(t>.3&&window.__LE.battle.state==='command'&&B3.actor&&B3.actor.key!==window.__src) { window.__next=r(t); window.__nextWall=performance.now()-window.__WALL0; }
      } } catch(e) { window.__err=String(e); } requestAnimationFrame(loop); };
    requestAnimationFrame(loop); } }"""
def canvas(pg,rot):
    r=pg.evaluate("()=>{ const b=document.getElementById('battle-canvas').getBoundingClientRect(); return {x:b.x,y:b.y,width:b.width,height:b.height}; }")
    im=Image.open(io.BytesIO(pg.screenshot(clip=r))).convert('RGB')
    return im.rotate(90,expand=True) if rot else im
def sheet(frames,cols,path,w=380):
    if not frames: return
    fs=[]
    for t,f in frames:
        f=f.resize((w,int(f.height*w/f.width))); d=ImageDraw.Draw(f); d.rectangle([0,0,64,16],fill=(0,0,0)); d.text((4,2),'%.2f s'%t,fill=(255,255,255)); fs.append(f)
    h=max(f.height for f in fs); rows=(len(fs)+cols-1)//cols
    S=Image.new('RGB',(cols*w,rows*h),(20,20,28))
    for i,f in enumerate(fs): S.paste(f,((i%cols)*w,(i//cols)*h))
    S.save(path)
def run(pg,fid,rot,label):
    pg.evaluate("([i,m])=>{ b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; b3Lab(B3_LAB.findIndex(L=>L.id===i),{seed:7,first:{kind:'move',owner:'rose',move:m}}); }",[fid,MOVE])
    pg.wait_for_function("()=>window.__LE.battle.state==='command'&&(B3.actor||B3.ui==='done')",timeout=60000)
    pg.evaluate("()=>{ for(const f of B3.F.foes) { f.hp=f.maxHp=99999; } }")
    for _ in range(12):   # play the others' turns with their first card until it is Rose's turn
        if pg.evaluate("()=>B3.actor&&B3.actor.id==='rose'"): break
        pg.keyboard.press('Digit1'); pg.wait_for_timeout(150); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
        pg.wait_for_function("()=>window.__LE.battle.state==='command'&&(B3.actor||B3.ui==='done')",timeout=60000)
    need(pg.evaluate("()=>B3.actor&&B3.actor.id==='rose'"),label+': it is Rose\'s turn')
    pg.evaluate("()=>{ for(const p of B3.F.party) { p.pep=10; } b3RenderCards(); window.__src=B3.actor.key; }")
    pg.wait_for_timeout(250)
    i=pg.evaluate("(m)=>B3.deck.findIndex(e=>e.id===m)",MOVE); need(i>=0,label+': the move is on Rose\'s deck')
    if i<0: return
    pg.evaluate("(i)=>b3Select(i)",i)
    # a player reads the card after the first tap; the move's videos and pictures load meanwhile (b3Select warms them). Wait for that, as the phone does, then tap Use.
    wl=pg.evaluate("async (m)=>{ const t0=performance.now(),R=msStageRow('move:'+m); while(!(R&&b3gReady(R))&&performance.now()-t0<6000) await new Promise(r=>setTimeout(r,50)); return Math.round(performance.now()-t0); }",MOVE)
    print(label,'videos and pictures ready',wl,'ms after the first tap'); pg.wait_for_timeout(300)
    pg.evaluate("()=>{ for(const f of B3.F.foes) { f.hp=f.maxHp=Math.max(f.maxHp,9999); } }")
    boss=pg.evaluate("()=>B3.F.foes.filter(f=>f.D&&f.D.role==='boss').map(f=>f.key)")
    pg.evaluate(REC)
    pg.evaluate("()=>{ window.__T0=B3P.t; window.__WALL0=performance.now(); window.__runT0=null; const iv=setInterval(()=>{ if(B3G.run&&window.__runT0==null) { window.__runT0=Math.round((B3G.run.t0-window.__T0)*1000)/1000; clearInterval(iv); } },10); }"); pg.keyboard.press('Enter')
    frames=[]; k=0
    for _ in range(400):
        t=pg.evaluate("()=>window.__T0==null?0:B3P.t-window.__T0")
        if k<len(SHOTS) and t>=SHOTS[k]: frames.append((t,canvas(pg,rot))); k+=1
        if pg.evaluate("()=>window.__next!=null") and k>=len(SHOTS): break
        pg.wait_for_timeout(30)
    pg.wait_for_function("()=>window.__next!=null",timeout=20000)
    R=pg.evaluate("()=>window.__R"); W=pg.evaluate("()=>window.__W"); nxt=pg.evaluate("()=>[window.__next,window.__nextWall,window.__err||null]")
    st=pg.evaluate("()=>B3.F.foes.map(f=>({key:f.key,boss:!!(f.D&&f.D.role==='boss'),st:Object.keys(f.st||{})}))")
    sheet(frames,4,os.path.join(OUT,'whoopee-%s.png'%label.split()[-1]))
    st0=pg.evaluate("()=>window.__runT0"); print(label,'move started',st0,'s after Use;','next turn at',nxt[0],'s game clock,',round((nxt[1] or 0)/1000,3),'s wall clock; err',nxt[2])
    tb=[w[0] for w in W if w[1]=='turn' and w[0]>.3]; print(label,'the next turn beat shows at',tb[:1],'s')
    need(tb and 10.6<=tb[0]<=11.4,f'{label}: the next turn starts 10.6 to 11.4 s after Use, the 1.0 s banner plus the 10.0 s move ({tb[:1]})')
    need(nxt[0] is not None and 10.6<=nxt[0]<=11.45,f'{label}: the next family member can choose 10.6 to 11.45 s after Use ({nxt[0]})')
    hs=[w[0] for w in W if w[1]=='hit']; H=min(hs) if hs else 6.4   # rosepace1: every beat is read against the hit
    a1=[q['cam'] for q in R if 1.5<=q['t']<=H-3.5 and q['cam']]; a2=[q['cam'] for q in R if H-2.2<=q['t']<=H-.05 and q['cam']]
    need(a1 and abs(max(a1)-1.34)<.02,f'{label}: Act 1 zoom about 1.34 ({max(a1) if a1 else None})')
    need(a2 and abs(max(a2)-1.22)<.02,f'{label}: Act 2 zoom about 1.22 ({max(a2) if a2 else None})')
    cs=[q for q in R if q['cush']]
    if cs:
        c=cs[0]['cush']; xs=[q['cush']['x'] for q in cs]
        need(c['x0']>c['x'],f'{label}: the cushion slides right to left (from x {c["x0"]} to x {c["x"]})')
        need(1.5<=c['t0']<=H-3.0,f'{label}: the cushion launches at the push, 1.5 s to 3 s before the hit ({c["t0"]})')
        box=pg.evaluate("()=>{ let L=1e9,R=-1e9; for(const f of B3.F.foes) { if(!B3P.foe[f.key]) continue; const b=b3FoeBox(f.key); L=Math.min(L,b.x-b.w/2); R=Math.max(R,b.x+b.w/2); } return [L,R]; }")
        need(box[0]<=c['x']<=box[1],f'{label}: it stops under the monsters (x {c["x"]} inside {box})')
    else: need(False,label+': the cushion was drawn')
    hits=[w for w in W if w[1]=='hit']; sts=[w for w in W if w[1] in ('status','statusEnd','pips')]
    need(hits and all(H-.1<=w[0]<=H+.4 for w in hits),f'{label}: the damage shows within the hit moment ({[w[0] for w in hits]}, hit {H})')
    need(sts and all(H+.05<=w[0]<=H+1.1 for w in sts),f'{label}: every status pill shows within a second after the hit ({[(w[0],w[1],w[3]) for w in sts]})')
    ts=sorted(w[0] for w in sts); need(all(b-a>=.05 for a,b in zip(ts,ts[1:])),f'{label}: the pills come one after another ({ts})')
    words=[w[2] for w in W if w[1]=='word']; need(not any('PFF' in x or 'MISCHIEF' in x for x in words),f'{label}: no arcade words ({words})')
    need(not any(q['flash'] for q in R if q['t']>=.3),f'{label}: no white flash')
    need(not any(q['spark'] for q in R if H-.1<=q['t']<=H+.5),f'{label}: no code burst on a monster at the blast')
    sit=[q for q in R if H-.6<=q['t']<=H-.04]; blast=[q for q in R if H+.01<=q['t']<=H+.23]
    if sit and blast:
        k0=list(sit[0]['foes'])[0]
        need(min(q['foes'][k0][2] for q in sit)<=-8,f'{label}: the monsters lift before they sit ({min(q["foes"][k0][2] for q in sit)} px)')
        need(max(q['foes'][k0][0] for q in blast)>=1.25,f'{label}: the monsters sit-pancake at the blast (sx {max(q["foes"][k0][0] for q in blast)})')
    for f in st:
        if f['boss']: need('shamed' in f['st'] and 'embarrassed' not in f['st'],f'{label}: the Boss wears ONE Whoopee status ({f["st"]})')
        else: need('embarrassed' in f['st'] and 'shamed' not in f['st'],f'{label}: {f["key"]} wears Embarrassed only ({f["st"]})')
with sync_playwright() as pw:
    kw={'args':['--autoplay-policy=no-user-gesture-required']}
    if os.environ.get('CHROMIUM'): kw['executable_path']=os.environ['CHROMIUM']
    br=pw.chromium.launch(**kw)
    pg=br.new_page(viewport={'width':430,'height':860}); errs=[]
    pg.on('pageerror',lambda e: errs.append('page error: '+str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3Start&&typeof msLive==="function"&&MS.n>0',timeout=180000); pg.wait_for_timeout(1500)
    fid=([a for a in sys.argv[1:] if not a.startswith('-')] or ['new2'])[0]
    run(pg,fid,False,fid+' portrait')
    pg.evaluate("()=>{ b3LabReset(); toggleLayout(); }"); pg.wait_for_timeout(500)
    run(pg,fid,True,fid+' landscape')
    e=errors(errs); need(not e,f'no page errors: {e[:3]}')
    br.close()
print('FAILS:',fails)
sys.exit(1 if fails else 0)
