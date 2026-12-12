#!/usr/bin/env python3
"""tools/polish/record.py (polishloop1): record one family move playing in REAL TIME in a REAL Battle Lab fight, at phone size, and cut what a critic needs to judge it.
Process: claude/studio/polish-loop.md sections 4 (the animatic) and 5 (the critique loop).

  python3 -I tools/polish/record.py <move id> [--round N] [--out DIR] [--sizes 951x648] [--fights big,trio]
                                    [--spec FILE] [--beats FILE] [--animatic] [--step SEC]

The one size is 951 x 648, the iPhone Duo unfolded and held sideways (Tom 12-05 11:36: "i only need it to do iphone duo unfolded landscape viewport for now"); --sizes can name others, but the loop does not judge them for now.
For every size and fight it starts the fight from the game's own Battle Lab entry (b3LabGo; the move's owner opens with the move, exactly like the Battle Guide's
"See it in a fight"), films the real screen while the move plays (the browser's own screencast, each picture with its real time), and reads the fight's clock every frame.
Nothing is stepped, sped up or seeked: a status the move starts, a hold, a slow motion and the panels all show as they do on the phone.

  big   one big monster (The Big One)                 trio  three small ones (two Mudlings in front, a Skeeter Swarm in back)
  party Grace, Tom, Rose, Deedee in their real standing order (data/b3-lab.js); a move of another family member puts its owner in Tom's place.
        The owner plays with the reel's loadout (b3SoloLoadout: every Vibe mastered, so the Ranks and Forks Tom has in the reel; polishloop3b, rule E48).

--spec FILE   a move file (data/moves shape, or only its `live` part) laid over the game's in memory before the fight: an ANIMATIC of a draft, or a change tried before it is written.
--animatic    marks the outputs ANIMATIC; a part whose video is not baked plays on the idle video for its planned seconds and a picture not made yet is a pink NOT FINAL box of its true size (the engine's own stand-ins).
--beats FILE  a beat sheet (claude/studio/beats/<move>.json): its beats are the stills cut at full size, and the strip is marked where each beat starts.
--later       (polishloop2) also film the moment the move leaves behind (the sheet's `later`: a counter or a redirect). When the move has played, the first monster standing is
              given the next turn with a plain melee attack aimed at the family member holding the move's status (the one behind Suite Door Slide's doors), or at the mover
              (Baggage Blockade's wall), while the status holds. The film runs on until the moment ends; screen second 0 of the later strips is the trigger (the react or intercept
              beat the engine shows when the hit lands). Writes <size>-<fight>-later-*.jpg and a capture `later: true` in report.json, scored by the critic on the move's card.

Writes into <out> (default tools/shots/polish/<move>/r<round>/):
  <size>-<fight>.mp4          the real-time film (no sound)
  <size>-<fight>-strip-<p>.jpg the move as pages of frames at even screen-second steps, each with its second (two frames across, four to a page at 951 x 648)
  <size>-<fight>-beat-<n>.jpg one full-screen frame per beat (or per hit and stage step when no beat sheet is given), from the film
  <size>-<fight>-sharp-<n>.jpg the same beats as sharp stills (three device pixels a point, like the phone) from a second play; first size and fight only; --no-sharp skips it
  <size>-<fight>-beats-sheet.jpg the sharp stills' field on one small page (the picture loop.py score keeps in the repo beside the log)
  report.json                 per capture: real seconds, clock seconds, frames a second, page errors, and every thing the game drew: its size as a share of the mover's
                              standing height, when it showed, for how many seconds the screen edge cut it and for how many a panel covered it (more than 15 percent of it)
Exit code 1 when a capture did not play the move, was not filmed in real time (under 24 frames a second, or more than 0.12 s lost to slow frames, after two more tries) or raised a page error."""
import argparse, asyncio, base64, io, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools', 'movebench'))
import golden
from PIL import Image, ImageDraw, ImageFont
from playwright.async_api import async_playwright

FIGHTS = {'big': [{'id': 'bigone', 'row': 'front'}], 'trio': [{'id': 'mudling', 'row': 'front'}, {'id': 'mudling', 'row': 'front'}, {'id': 'skeeter', 'row': 'back'}]}
PARTY = ['grace', 'tom', 'rose', 'deedee']
PANELS = ['b3-plate', 'b3-cards', 'b3-combo', 'b3-turns', 'b3-tools', 'b3-side']

START = """([move,foes,party,spec,later])=>{
  const S=B3_SKILLS[move]; if(!S) return {error:'no such move: '+move};
  const owner=S.vibe&&B3_VIBES[S.vibe]?B3_VIBES[S.vibe].owner:'tom'; if(!party.includes(owner)) party=party.map(p=>p==='tom'?owner:p);
  if(spec) { const id='move:'+move,L=spec.live||spec; msSet(id,JSON.parse(JSON.stringify(L))); }
  const P=window.__pol={move,owner,tr:[],boxes:{},err:[]};
  B3X.tap={push(o){ const b=P.boxes[o.k]||(P.boxes[o.k]={n:0,t0:o.t,t1:o.t,h:0,w:0,pink:o.pink,at:[]}); b.n++; b.t1=o.t; if(o.h>b.h) { b.h=o.h; b.w=o.w; b.big={t:o.t,x:o.x,y:o.y,w:o.w,h:o.h}; } if(!b.at.length||o.t-b.at[b.at.length-1].t>=.1) b.at.push({t:o.t,x:o.x,y:o.y,w:o.w,h:o.h}); }};
  if(later) {   // polishloop2: after the move, one monster turn that sets off the move's later moment (b3AfterAct is looked up when the move commits, so this takes its place once)
    const oa=window.b3AfterAct,ob=window.b3gBeat;
    window.b3gBeat=function(b){ if(!P.trig&&b&&(b.t==='react'||b.t==='intercept')) P.trig={clock:B3P.t,real:Date.now()/1000,kind:b.t}; return ob.apply(this,arguments); };
    if(typeof b3PlayMove==='function'&&!window.__pmL) { window.__pmL=1; const opm=window.b3PlayMove; window.b3PlayMove=function(beats){ try { if(!P.trig&&(beats||[]).some(b=>b&&b.t==='act'&&b.later)) P.trig={clock:B3P.t,real:Date.now()/1000,kind:'turnstart'}; } catch(e) {} return opm.apply(this,arguments); }; }   // bas2kf4: a move whose later part plays when the mover's own next turn begins (Backup-Lamby Bait & Switch): the later part's `act` beat is the trigger
    const oans=window.b3AnswerPlay; if(oans) window.b3AnswerPlay=function(g){ const b=g&&g[0]; if(!P.trig&&b&&b.t==='react') P.trig={clock:B3P.t,real:Date.now()/1000,kind:'react'}; return oans.apply(this,arguments); };   // tomanswers1: a staged answer (assembly.on) plays through b3AnswerPlay, not b3gBeat
    window.b3AfterAct=function(){ window.b3AfterAct=oa;
      try { const F=B3.F,e=F.foes.find(f=>!f.ko),A=e&&e.D.acts.find(a=>a.hits==='one'&&(a.tags||[]).includes('melee')&&!a.then&&!(a.tags||[]).includes('charge_up'));
        const ids=(S.effects||[]).map(x=>x&&x.id).filter(Boolean),mv=F.party.find(u=>u.id===owner);
        const holder=F.party.find(u=>u!==mv&&!u.ko&&B3.view.u[u.key]&&B3.view.u[u.key].st.some(x=>ids.some(i=>b3gIsStatus(x,i))))||mv;   // polishloop3d: a Fork renames the status (suite_door_fa), rule E48
        if(!e||!A||!holder) { P.err.push('later: no monster with a plain melee attack, or nobody to aim at'); return oa(); }
        e.force=A.id; e.wait=0; e.aimLock={act:A.id,key:holder.key}; P.aim={foe:e.id,act:A.id,at:holder.id};
        B3.actor=null; B3.ui='busy'; battle.state='busy'; b3Render(); P.foeAt=B3P.t;
        b3After(.4,()=>b3Play(b3FoeTurn(F,e),()=>{ P.laterDone={clock:B3P.t,real:Date.now()/1000}; oa(); }));
      } catch(err) { P.err.push('later: '+err.message); oa(); } };
  }
  const tick=()=>{ try { const r=B3G.run,mine=r&&r.id===move; if(mine) P.lastRun={id:r.id,t0:r.t0,end:r.end,len:r.len,hitAt:r.hitAt,hitReal:r.hitReal,extra:r.extra||0,ids:r.ids,marks:r.marks}; if(mine&&P.stopAt!=null&&!P.stopped&&B3P.t-r.t0>=P.stopAt) { B3X.rate={k:0,left:60}; P.stopped=true; } P.tr.push([Date.now()/1000,B3P.t,mine?r.t0:null,mine&&r.end!=null?1:0,B3G.banner?B3G.banner.t0:null,B3X.wall]); } catch(e) {} requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
  const lo=JSON.parse(JSON.stringify(b3LabBook())); lo[owner]=b3SoloLoadout(owner,S.vibe||B3_CAST[owner].vibes[0]); if(window.__QUIRKS) lo[owner].quirks=window.__QUIRKS.slice(); P.loadout=JSON.parse(JSON.stringify(lo[owner]));   // polishloop3b (rule E48): the owner plays with the reel's loadout (every Vibe mastered, so the reel's Ranks and Forks), as BATTLE LAB > SOLO > REEL does
  b3LabGo(0,Object.assign({party,formation:null,foes,level:2,bg:'pond',award:null,loadouts:lo,keepLoadout:[owner]},b3LabFirstOpt({move})));
  if(window.__GUARD) { for(const f of B3.F.foes) if(!f.ko&&!f.st.guard_stance) b3AddStatus(B3.F,f,'guard_stance',{n:3}); window.__gb=[]; const ob=window.b3gBeat; window.b3gBeat=function(b){ if(b&&/status/.test(b.t)) window.__gb.push([b.t,b.tgt,b.id,+B3P.t.toFixed(2)]); return ob.apply(this,arguments); }; if(typeof b3ViewSync==='function') b3ViewSync(); }   // rosekf10: KC_GUARD=1 puts Guard Stance on every monster first (the strip beat of a move that drops it)
  if(window.__PEP) for(const [id,n] of Object.entries(window.__PEP)) { const u=B3.F.party.find(x=>x.id===id); if(u) { u.pep=n; if(B3.view.u[u.key]) B3.view.u[u.key].pep=n; } }   // bbu3: KC_PEP="grace:3,tom:0,rose:0,deedee:0" sets each one's Pep before the cast (a tie test)
  if(window.__FOEBUFF&&typeof b3PlayMove==='function'&&!window.__pmw) { window.__pmw=1; const op=b3PlayMove; window.b3PlayMove=function(beats){ try { P.err.push('beats '+(beats||[]).filter(b=>b.t==='status'||b.t==='statusEnd').map(b=>b.t+':'+b.g+':'+b.tgt+':'+b.id).join(',')); } catch(e) {} return op.apply(this,arguments); }; }
  if(window.__FOEBUFF&&typeof b3gPlay==='function'&&!window.__gpw) { window.__gpw=1; const og=b3gPlay; window.b3gPlay=function(SR,env){ try { P.err.push('held '+((env&&env.held)||[]).map(b=>b.t+':'+b.tgt+':'+b.id).join(',')); } catch(e) {} return og.apply(this,arguments); }; }
  if(window.__FOEBUFF) { for(const f of B3.F.foes) { b3AddStatus(B3.F,f,window.__FOEBUFF,{src:f,n:2}); } P.err.push('foebuff '+B3.F.foes.map(f=>Object.keys(f.st).join('+')).join(',')); try { if(typeof b3Render==='function') b3Render(); } catch(e) {} }   // njbfx1: KC_FOEBUFF=bd_crit gives every monster that buff before the move (Nana's Joy-Buzzer steals one for a random family member)
  return {owner};
}"""
FACTS = """()=>{ const P=window.__pol,r=(B3G.run&&B3G.run.id===window.__pol.move)?B3G.run:(window.__pol.lastRun||B3G.run),cv=document.getElementById('battle-canvas').getBoundingClientRect(),st=document.querySelector('#b3-app .battle-stage').getBoundingClientRect();
  const u=B3.F.party.find(p=>p.id===P.owner),R=msStageRow('move:'+P.move),rect=id=>{ const e=document.getElementById(id); if(!e) return null; const b=e.getBoundingClientRect(),cs=getComputedStyle(e); return cs.display==='none'||b.width<2||b.height<2?null:[b.x,b.y,b.width,b.height]; };
  const panels={}; for(const id of %s) { const b=rect(id); if(b) panels[id]=b; }
  return {tr:P.tr,boxes:P.boxes,run:r?{id:r.id,t0:r.t0,end:r.end,len:r.len,hitAt:r.hitAt,hitReal:r.hitReal,extra:r.extra||0,ids:r.ids,marks:r.marks}:null,banner:B3G.banner||null,
    canvas:[cv.x,cv.y,cv.width,cv.height],stage:[st.x,st.y,st.width,st.height],view:[innerWidth,innerHeight],moverH:b3gH(u.key),mover:u.id,steps:R?[].concat(R.steps||[],R.setpiece?R.setpiece.steps:[]).map(s=>({do:s.do,T:s._T})):[],
    pink:!!B3G.pink,assembling:!!(R&&R.assembling),panels,kit:B3X.log.slice(),trig:P.trig||null,laterDone:P.laterDone||null,aim:P.aim||null,perr:P.err,loadout:P.loadout||null,statuses:Object.fromEntries(B3.F.units.map(u=>[u.key,(B3.view.u[u.key]||{st:[]}).st.slice()]))}; }""" % json.dumps(PANELS)

def font(px):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, px)
    return ImageFont.load_default()

async def capture(br, base, move, size, fight, spec, dsf=2, later=None):
    W, H = size
    ctx = await br.new_context(viewport={'width': W, 'height': H}, device_scale_factor=dsf); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'favicon' not in m.text else None)
    await pg.goto(base + '/index.html')
    await pg.wait_for_function("()=>typeof B3_LAB!=='undefined'&&typeof b3LabGo==='function'&&typeof msSet==='function'&&typeof B3X!=='undefined'", timeout=120000)
    await pg.wait_for_timeout(1200)
    if os.environ.get('KC_TALKLOG'): await pg.evaluate("()=>{window.__tl=[];const o=window.b3cTalk;window.b3cTalk=function(C,T,sp,line,off){const r=o(C,T,sp,line,off);window.__tl.push({off:off,talk:!!(r&&r.talk),line:!!line,n:C&&C.n,tn:T&&T.n,open:r&&r.frames?r.frames.filter((f,k)=>f!==C.frames[k]).length:-1,len:C&&C.frames&&C.frames.length});return r;}}")
    if os.environ.get('KC_ANSLOG'): await pg.evaluate("()=>{window.__al=[];const o=window.b3gAnswer;window.b3gAnswer=function(m,b,a){const A=msAnswer('move:'+m);window.__al.push({m:m,t:B3P.t,clip:A&&A.clip,ready:A&&A.clip?b3cReady(A.clip):null,have:A&&A.clip?!!BCLIPS[A.clip]:null,owner:b3gOwnerKey(m,b.src)});const r=o(m,b,a);const t0=B3P.t;const iv=setInterval(()=>{const bd=B3P.body[window.__al[0].owner];window.__al.push({d:+(B3P.t-t0).toFixed(2),kind:bd&&bd.kind,cn:bd&&bd.C&&bd.C.n,lip:bd&&bd.C&&bd.C.lip});if(B3P.t-t0>3)clearInterval(iv)},150);return r;}}")
    cdp = await ctx.new_cdp_session(pg); frames = []
    def on_frame(ev):
        frames.append((ev['metadata']['timestamp'], base64.b64decode(ev['data'])))
        asyncio.ensure_future(cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']}))
    cdp.on('Page.screencastFrame', on_frame)
    if os.environ.get('KC_GUARD'): await pg.evaluate('()=>{window.__GUARD=true}')
    if os.environ.get('KC_PEP'): await pg.evaluate('(q)=>{window.__PEP=Object.fromEntries(q.split(",").map(x=>{const [a,b]=x.split(":");return [a,+b];}))}', os.environ['KC_PEP'])
    if os.environ.get('KC_FOEBUFF'): await pg.evaluate('(q)=>{window.__FOEBUFF=q}', os.environ['KC_FOEBUFF'])
    if os.environ.get('KC_OVERPEP'): await pg.evaluate("() => { window.b3FirstTurn = function(u) { const f = B3.cfg.first; if (!f || f.kind !== 'move' || u.id !== f.owner) return false; B3.cfg.first = null; const F = B3.F, S = B3_SKILLS[f.move]; if (!S || !S.overpep) return false; if (!(u.overpep || []).includes(S.id)) u.overpep = (u.overpep || []).concat([S.id]); const D = b3OverDerive(S), O = b3Options(F, u, D).find(o => !o.no); if (!O) return false; const c = b3Cost(F, u, D, O); if (u.pep < c) u.pep = Math.min(B3_RULES.pep.max, c); b3Say(u.name + ' opens with ' + S.name + ' (Overpep).'); return b3Commit(S.id + '~op', O.key); }; }")   # filfix1: KC_OVERPEP=1 plays the Skill Overpepped (a row move widens to every monster), as the game's Overpep button does
    if os.environ.get('KC_QUIRKS'): await pg.evaluate('(q)=>{window.__QUIRKS=q}', os.environ['KC_QUIRKS'].split(','))
    st = await pg.evaluate(START, [move, FIGHTS[fight], PARTY, spec, bool(later)])
    if st.get('error'): await ctx.close(); return {'error': st['error']}
    try:
        await pg.wait_for_function("()=>B3.active&&B3.F&&(B3G.banner||(B3G.run&&B3G.run.id===window.__pol.move)||B3.ui==='busy')", timeout=60000)
    except Exception:
        pass
    await cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 82, 'everyNthFrame': 1, 'maxWidth': W * dsf, 'maxHeight': H * dsf})
    try:
        await pg.wait_for_function("()=>B3G.run&&B3G.run.id===window.__pol.move", timeout=90000)   # polishloop6e: 90 s (a fight that loads several new clips first took over 30 s to start the move on the test machine)
        await pg.wait_for_function("()=>B3G.run&&B3G.run.id===window.__pol.move&&B3G.run.end!=null", timeout=40000)
        await pg.wait_for_timeout(700)
    except Exception as e:
        errs.append('the move did not play to its end: ' + str(e)[:120])
    if later:   # the monster's turn that sets off the later moment, filmed until the moment has played (its seconds after the trigger, and a little more)
        try:
            if os.environ.get('KC_TURNSTART'):   # bas2kf4: the later part starts at the mover's next turn, after the monster's turn: film until it has played
                await pg.evaluate("()=>{ if(window.__pAuto) return; window.__pAuto=setInterval(()=>{ try { const a=B3.actor; if(!window.__pol.trig&&B3.ui==='deck'&&a&&a.id!==window.__pol.owner) { const r=b3Auto(B3.F,a); if(r) b3Commit(r.skill,r.target); } } catch(e) { window.__pol.err.push('auto: '+e.message); } },400); }")   # the others' turns before hers are played by the game's own auto player
                await pg.wait_for_function("()=>window.__pol.trig", timeout=120000)
                await pg.wait_for_function("(s)=>window.__pol.trig&&B3P.t-window.__pol.trig.clock>=s", arg=later + .8, timeout=60000)
            else:
                await pg.wait_for_function("()=>window.__pol.trig||window.__pol.laterDone", timeout=30000)
                await pg.wait_for_function("(s)=>window.__pol.laterDone||(window.__pol.trig&&B3P.t-window.__pol.trig.clock>=s)", arg=later + .8, timeout=30000)
            await pg.wait_for_timeout(500)
        except Exception as e:
            errs.append('the later moment did not play: ' + str(e)[:120])
            if os.environ.get('KC_TURNSTART'): print('TURNSTART debug:', await pg.evaluate("()=>JSON.stringify({actor:B3.actor&&B3.actor.key,ui:B3.ui,state:battle.state,later:(B3.F.later||[]).map(l=>l.key),party:B3.F.party.map(u=>[u.key,u.ko,Object.keys(u.st||{})]),trig:window.__pol.trig,done:window.__pol.laterDone})"))
    if os.environ.get('KC_ASSET'): print('ASSET', await pg.evaluate("(k)=>{const A=B3G.A[k];return JSON.stringify({have:!!A,ready:A&&A.atlas.ready,img:A&&!!A.atlas.img,pink:b3gPink(),run:B3G.run&&Object.keys(B3G.run.R&&B3G.run.R.assets||{})})}", os.environ['KC_ASSET']))
    await cdp.send('Page.stopScreencast')
    facts = await pg.evaluate(FACTS)
    if os.environ.get('KC_GUARD'): print('status beats (t, target, id, clock):', await pg.evaluate('()=>window.__gb'), await pg.evaluate('()=>B3.F.foes.map(f=>[f.key,Object.keys(f.st),Object.keys(f.stripped)])'))
    if later and not facts.get('trig'): errs.append('the later moment was never set off (no react or intercept beat after the monster\'s hit)%s' % ((': ' + '; '.join(facts.get('perr') or [])) if facts.get('perr') else ''))
    if os.environ.get("KC_ANSLOG"): print("ANSLOG", await pg.evaluate("()=>JSON.stringify(window.__al)"))
    if os.environ.get("KC_TALKLOG"): print("TALKLOG", await pg.evaluate("()=>JSON.stringify(window.__tl)"))
    await ctx.close()
    return {'frames': frames, 'facts': facts, 'errs': errs, 'dsf': dsf}

async def sharp_stills(br, base, move, size, fight, spec, times):
    """A second play of the same fight for sharp pictures only (three device pixels a point, like the phone): one screenshot as the move's clock passes each time. Not real-time evidence: a still."""
    W, H = size; ctx = await br.new_context(viewport={'width': W, 'height': H}, device_scale_factor=3); pg = await ctx.new_page(); out = []
    try:
        await pg.goto(base + '/index.html')
        await pg.wait_for_function("()=>typeof B3_LAB!=='undefined'&&typeof b3LabGo==='function'&&typeof msSet==='function'&&typeof B3X!=='undefined'", timeout=120000)
        await pg.wait_for_timeout(1200)
        st = await pg.evaluate(START, [move, FIGHTS[fight], PARTY, spec])
        if st.get('error'): return out
        await pg.wait_for_function("()=>B3G.run&&B3G.run.id===window.__pol.move", timeout=60000)
        for n, at, clk in times:   # the fight's clock is stopped at the beat's own moment (the polish kit's hold), the picture taken, the clock let go
            try:
                await pg.evaluate("(c)=>{ const P=window.__pol; P.stopAt=c; P.stopped=false; }", clk)
                await pg.wait_for_function("()=>window.__pol.stopped||(B3G.run&&B3G.run.end!=null)", timeout=30000)
            except Exception: break
            await pg.wait_for_timeout(60); png = await pg.screenshot(); mt = await pg.evaluate("()=>{ const P=window.__pol,m=B3P.t-B3G.run.t0; B3X.rate=null; P.stopAt=null; P.stopped=false; return m; }"); out.append((n, at, mt, png))
    finally:
        await ctx.close()
    return out

def clock_of(tr, ts):
    """the fight's clock at a real time (linear between the page's own frame samples)"""
    lo, hi = 0, len(tr) - 1
    if ts <= tr[0][0]: return tr[0][1]
    if ts >= tr[hi][0]: return tr[hi][1]
    while hi - lo > 1:
        m = (lo + hi) // 2
        if tr[m][0] <= ts: lo = m
        else: hi = m
    a, b = tr[lo], tr[hi]; q = (ts - a[0]) / max(1e-6, b[0] - a[0]); return a[1] + (b[1] - a[1]) * q

def beat_marks(F, beats):
    run = F['run']; marks = [(b.get('n', i + 1), b['at'], b.get('name', '')) for i, b in enumerate((beats or {}).get('beats', []))]
    if not marks:
        ts_ = sorted(set([round(run['hitReal'], 2)] if run.get('hitReal') is not None else []) | set(round(x['T'], 2) for x in F['steps'] if x.get('T') is not None and x['do'] not in ('say', 'sfx')))
        marks = [(i + 1, t_, 'step') for i, t_ in enumerate(ts_)][:12]
    return marks

def build(cap, tag, out, beats, step, animatic, log):
    F = cap['facts']; run = F['run']; tr = F['tr']; frames = cap['frames']; res = {'tag': tag, 'errors': cap['errs'][:6], 'perr': F.get('perr'), 'st': F.get('statuses')}
    if not run or run.get('end') is None or not frames:
        res['played'] = False; return res
    t0 = run['t0']; B_ = F.get('banner'); lead = (float(B_.get('dur', 1.5)) if isinstance(B_, dict) else 1.5) if B_ else 0.25; tail = .45   # fix-capbanner-look: lead is the Capstone banner's own length (1.5 s)
    mine = [r for r in tr if r[2] is not None]; real = mine[-1][0] - mine[0][0] if mine else 0
    endr = next((r for r in mine if r[3]), mine[-1]); wall = endr[5] - mine[0][5]; real_len = endr[0] - mine[0][0]
    fps = len([r for r in mine if r[0] <= endr[0]]) / max(.01, real_len)
    w0 = mine[0][0] - max(0.0, min(.25, mine[0][1] - t0)); send = endr[0] - w0   # the move began a frame or so before the first sample that saw it: screen second 0 is the clock's own start
    def screen_of(clk):   # a clock moment as screen seconds
        for r in mine:
            if r[1] >= clk: return r[0] - w0
        return send
    screen_of_hit = next((r[0] - w0 for r in mine if run.get('hitReal') is not None and r[1] >= t0 + run['hitReal']), None)
    res.update(played=True, clock_seconds=round(run['end'], 3), extra_seconds=round(run.get('extra') or 0, 3), on_screen_seconds=round(run['end'] + (run.get('extra') or 0), 3), filmed_seconds=round(send, 3),
               frames_a_second=round(fps, 1), banner=bool(F.get('banner')), hit_at=round(screen_of_hit, 3) if screen_of_hit is not None else None, animatic=bool(animatic or F['pink']), pink=F['pink'], kit=F['kit'])
    # every filmed picture with the move's clock; a picture is kept from the lead-in to the tail
    # SCREEN seconds: real time since the move's own first frame (the same as the fight's clock unless the move holds or slows it); every picture, caption and beat below is in screen seconds
    pics = [(ts, ts - w0, jpg) for ts, jpg in frames]; pics = [p for p in pics if -lead - .05 <= p[1] <= send + tail]
    if len(pics) < 8: res['played'] = False; return res
    res['filmed_frames'] = len(pics); res['filmed_frames_a_second'] = round(len(pics) / max(.01, pics[-1][0] - pics[0][0]), 1)
    def near(mt): return min(pics, key=lambda p: abs(p[1] - mt))
    def img(p): return Image.open(io.BytesIO(p[2])).convert('RGB')
    # the film
    tmp = tempfile.mkdtemp(prefix='polrec-'); lst = []
    for i, (ts, mt, jpg) in enumerate(pics):
        fn = os.path.join(tmp, '%05d.jpg' % i); open(fn, 'wb').write(jpg); d = (pics[i + 1][0] - ts) if i + 1 < len(pics) else 1 / 30; lst.append("file '%s'\nduration %.5f\n" % (fn, max(.001, d)))
    lst.append("file '%s'\n" % os.path.join(tmp, '%05d.jpg' % (len(pics) - 1))); open(os.path.join(tmp, 'list.txt'), 'w').write(''.join(lst))
    mp4 = os.path.join(out, tag + '.mp4')
    r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'list.txt'), '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-fps_mode', 'vfr', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '20', mp4], capture_output=True, text=True)
    if r.returncode: res['errors'].append('ffmpeg: ' + r.stderr[-200:])
    res['film'] = os.path.relpath(mp4, ROOT)
    VW, VH = F['view']; sx, sy, sw, sh = F['stage']; upright = sh < VH * .6; dsf = img(pics[0]).width / VW; res['filmed_scale'] = round(dsf, 2)   # the scale the browser filmed at (it may film at 1 whatever the page's own scale)
    # the strip: even clock steps
    end = send; st = step or (.25 if end <= 6.5 else .5); times = []; t = -lead if F.get('banner') else 0.0
    while t <= end + .001: times.append(round(t, 3)); t += st
    # a page is at most 1560 px on its long side, so a reader that shrinks big pictures still sees every frame at the size it was laid out
    if upright: crop = (int(sx * dsf), int(max(0, sy) * dsf), int((sx + sw) * dsf), int((sy + sh) * dsf)); cols, cw = 2, 776; ch = int(sh * cw / sw)      # the field band, about twice its size on the phone
    elif VW <= 900: crop = None; cols, cw = 2, 776; ch = int(VH * cw / VW)
    else: crop = None; cols, cw = 2, 776; ch = int(VH * cw / VW)   # the Duo sideways: the whole screen, two frames across so a face can be read
    cap_h = 26; per = cols * max(1, (1560 - 34) // (ch + cap_h + 6)); f1 = font(17); f2 = font(15)
    bt = {round(b['at'], 2): b for b in (beats or {}).get('beats', [])}; res['strips'] = []; pages = [times[i:i + per] for i in range(0, len(times), per)]
    for pn, chunk in enumerate(pages):
        rows = -(-len(chunk) // cols); sheet = Image.new('RGB', (cols * (cw + 6) + 6, rows * (ch + cap_h + 6) + 34), '#11161d'); dr = ImageDraw.Draw(sheet)
        head = '%s%s   %s   page %d of %d   real time, %s frames a second   on screen %.2f s' % ('ANIMATIC  ' if res['animatic'] else '', F['run']['id'], tag, pn + 1, len(pages), res['frames_a_second'], res['on_screen_seconds'])
        dr.text((8, 7), head, fill='#ffe7a8', font=f2)
        for i, mt in enumerate(chunk):
            p = near(mt); im = img(p); im = im.crop(crop) if crop else im; im = im.resize((cw, ch), Image.LANCZOS)
            x = 6 + (i % cols) * (cw + 6); y = 34 + (i // cols) * (ch + cap_h + 6); sheet.paste(im, (x, y))
            lab = '%.2f s' % p[1]; b = next((bb for a_, bb in bt.items() if mt <= a_ < mt + st), None)
            if b: lab += '   beat %s: %s' % (b.get('n', ''), b.get('name', ''))
            dr.text((x + 4, y + ch + 3), lab[:int(cw / 8.5)], fill='#ffe7a8' if b else '#cdd6e0', font=f1)
        strip = os.path.join(out, '%s-strip-%d.jpg' % (tag, pn + 1)); sheet.save(strip, quality=88); res['strips'].append(os.path.relpath(strip, ROOT))
    res['strip_step'] = st
    # the beats: one full-screen picture each
    marks = beat_marks(F, beats) if beats else [(n, round(screen_of(t0 + at), 2), name) for n, at, name in beat_marks(F, None)]
    res['beats'] = []; res['beat_clock'] = [(n, at, round(clock_of(tr, w0 + at) - t0, 3)) for n, at, name in marks if at >= 0]
    for n, at, name in marks:
        p = near(at + .06); fn = os.path.join(out, '%s-beat-%s.jpg' % (tag, n)); im = img(p)
        if max(im.size) > 1560: k = 1560 / max(im.size); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        im.save(fn, quality=90); res['beats'].append({'n': n, 'at': at, 'name': name, 'shown_at': round(p[1], 3), 'file': os.path.relpath(fn, ROOT)})
    # what the game drew
    cx, cy, cwid, chei = F['canvas']; H0 = F['moverH']; things = []
    def scr(b): return (cx + (b['x'] - b['w'] / 2) / 576 * cwid, cy + (b['y'] - b['h'] / 2) / 324 * chei, b['w'] / 576 * cwid, b['h'] / 324 * chei)
    for k, b in sorted(F['boxes'].items(), key=lambda kv: kv[1]['t0']):
        cut_s = cov_s = 0.0; worst_cut = worst_cover = 0.0; by = {}; hs = sorted(a['h'] for a in b['at']); ws = sorted(a['w'] for a in b['at'])
        for i, a in enumerate(b['at']):
            x, y, w, h = scr(a); area = max(1.0, w * h); dt = (b['at'][i + 1]['t'] - a['t']) if i + 1 < len(b['at']) else .1; dt = min(dt, .3)
            vis_w = max(0, min(x + w, sx + sw) - max(x, sx)); vis_h = max(0, min(y + h, min(sy + sh, VH)) - max(y, max(sy, 0))); cut = 1 - vis_w * vis_h / area; worst_cut = max(worst_cut, cut)
            if cut > .15: cut_s += dt
            cov = 0; who = None
            for pid, (px, py, pw_, ph) in F['panels'].items():
                ov = max(0, min(x + w, px + pw_) - max(x, px)) * max(0, min(y + h, py + ph) - max(y, py)) / area
                if ov > cov: cov, who = ov, pid
            worst_cover = max(worst_cover, cov)
            if cov > .15: cov_s += dt; by[who] = by.get(who, 0) + dt
        med_h = hs[len(hs) // 2]; med_w = ws[len(ws) // 2]
        things.append({'thing': k, 'placeholder': bool(b.get('pink')), 'from': round(screen_of(b['t0']), 2), 'to': round(screen_of(b['t1']), 2), 'height_share_of_mover': round(med_h / H0, 2), 'width_share_of_mover': round(med_w / H0, 2), 'biggest_height_share': round(b['h'] / H0, 2),
                       'height_on_screen_px': round(med_h / 324 * chei, 1), 'seconds_cut_by_screen_edge': round(cut_s, 2), 'worst_cut': round(worst_cut, 2), 'seconds_behind_a_panel': round(cov_s, 2), 'worst_cover': round(worst_cover, 2), 'panel': max(by, key=by.get) if by else None})
    res['clock_note'] = 'seconds are screen seconds (real time from the move\'s first frame); the fight clock ran %.2f s and the move\'s holds and slow motion added %.2f s' % (run['end'], run.get('extra') or 0)
    res['mover'] = F['mover']; res['mover_height_on_screen_px'] = round(H0 / 324 * chei, 1); res['things'] = things
    res['stall_seconds'] = round(max(0.0, send - run['end'] - (run.get('extra') or 0)), 3)   # real seconds the test machine lost to slow frames (the game caps a long frame, so the clock falls behind)
    res['real_time'] = res['frames_a_second'] >= 24 and res['stall_seconds'] <= .12
    shutil.rmtree(tmp, ignore_errors=True)
    return res

def build_later(cap, tag, out, sheet):
    """polishloop2: the later moment as its own capture: screen second 0 is the trigger (the hit landing), the strip runs from 0.4 s before it to its seconds after it."""
    F = cap['facts']; tr = F['tr']; frames = cap['frames']; L = (sheet or {}).get('later') or [{}]; L = L[0]; secs = float(L.get('seconds') or 2.0)
    res = {'tag': tag, 'later': True, 'name': L.get('name'), 'errors': [e for e in cap['errs'] if 'later' in e][:4], 'aim': F.get('aim')}
    T = F.get('trig')
    if not T or not frames: res['played'] = False; return res
    w0 = T['real']; pics = [(ts, ts - w0, jpg) for ts, jpg in frames]; pics = [p for p in pics if -.45 <= p[1] <= secs + .45]
    if len(pics) < 8: res['played'] = False; return res
    span = pics[-1][0] - pics[0][0]; fps = len(pics) / max(.01, span)
    tmp2 = tempfile.mkdtemp(prefix='polrec-'); lst2 = []   # bas2kf4: the later moment as a film of its own (<size>-<fight>-later.mp4), from the trigger's -0.45 s
    for i, (ts, mt, jpg) in enumerate(pics):
        fn = os.path.join(tmp2, '%05d.jpg' % i); open(fn, 'wb').write(jpg); d = (pics[i + 1][0] - ts) if i + 1 < len(pics) else 1 / 30; lst2.append("file '%s'\nduration %.5f\n" % (fn, max(.001, d)))
    lst2.append("file '%s'\n" % os.path.join(tmp2, '%05d.jpg' % (len(pics) - 1))); open(os.path.join(tmp2, 'list.txt'), 'w').write(''.join(lst2))
    mp4l = os.path.join(out, tag + '.mp4'); r2 = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp2, 'list.txt'), '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-fps_mode', 'vfr', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '20', mp4l], capture_output=True, text=True)
    shutil.rmtree(tmp2, ignore_errors=True)
    if not r2.returncode: res['film'] = os.path.relpath(mp4l, ROOT)
    res.update(played=True, trigger=T['kind'], on_screen_seconds=round(secs, 3), frames_a_second=round(fps, 1), filmed_frames=len(pics), real_time=fps >= 24, kit=[k for k in F['kit'] if k.get('t', 0) >= T['clock'] - .05])
    def near(mt): return min(pics, key=lambda p: abs(p[1] - mt))
    def img(p): return Image.open(io.BytesIO(p[2])).convert('RGB')
    VW, VH = F['view']; cols, cw = 2, 776; ch = int(VH * cw / VW); cap_h = 26; per = cols * max(1, (1560 - 34) // (ch + cap_h + 6)); f1 = font(17); f2 = font(15)
    st = .2; times = []; t = -.4
    while t <= secs + .3 + .001: times.append(round(t, 3)); t += st
    bt = {round(b['at'], 2): b for b in L.get('beats', [])}; res['strips'] = []; pages = [times[i:i + per] for i in range(0, len(times), per)]
    for pn, chunk in enumerate(pages):
        rows = -(-len(chunk) // cols); sheet_ = Image.new('RGB', (cols * (cw + 6) + 6, rows * (ch + cap_h + 6) + 34), '#11161d'); dr = ImageDraw.Draw(sheet_)
        dr.text((8, 7), 'LATER: %s   %s   %s   page %d of %d   real time, %s frames a second   second 0 is the hit landing (%s)' % (F['run']['id'] if F.get('run') else '', L.get('name', ''), tag, pn + 1, len(pages), res['frames_a_second'], T['kind']), fill='#ffe7a8', font=f2)
        for i, mt in enumerate(chunk):
            p = near(mt); im = img(p).resize((cw, ch), Image.LANCZOS); x = 6 + (i % cols) * (cw + 6); y = 34 + (i // cols) * (ch + cap_h + 6); sheet_.paste(im, (x, y))
            lab = '%.2f s' % p[1]; b = next((bb for a_, bb in bt.items() if mt <= a_ < mt + st), None)
            if b: lab += '   beat %s: %s' % (b.get('n', ''), b.get('name', ''))
            dr.text((x + 4, y + ch + 3), lab[:int(cw / 8.5)], fill='#ffe7a8' if b else '#cdd6e0', font=f1)
        fn = os.path.join(out, '%s-strip-%d.jpg' % (tag, pn + 1)); sheet_.save(fn, quality=88); res['strips'].append(os.path.relpath(fn, ROOT))
    res['beats'] = []
    for i, b in enumerate(L.get('beats', [])):
        p = near(b['at'] + .06); fn = os.path.join(out, '%s-beat-%s.jpg' % (tag, b.get('n', i + 1))); im = img(p)
        if max(im.size) > 1560: k = 1560 / max(im.size); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        im.save(fn, quality=90); res['beats'].append({'n': b.get('n', i + 1), 'at': b['at'], 'name': b.get('name', ''), 'shown_at': round(p[1], 3), 'file': os.path.relpath(fn, ROOT)})
    # what the game drew after the trigger (sizes as shares of the mover; seconds from the trigger, by the fight's clock)
    cx, cy, cwid, chei = F['canvas']; H0 = F['moverH']; things = []
    for k, b in sorted(F['boxes'].items(), key=lambda kv: kv[1]['t0']):
        at = [a for a in b['at'] if a['t'] >= T['clock'] - .45]
        if not at: continue
        hs = sorted(a['h'] for a in at); med = hs[len(hs) // 2]
        things.append({'thing': k, 'placeholder': bool(b.get('pink')), 'from': round(at[0]['t'] - T['clock'], 2), 'to': round(at[-1]['t'] - T['clock'], 2), 'height_share_of_mover': round(med / H0, 2), 'width_share_of_mover': 0, 'biggest_height_share': round(max(hs) / H0, 2),
                       'height_on_screen_px': round(med / 324 * chei, 1), 'seconds_cut_by_screen_edge': 0.0, 'worst_cut': 0.0, 'seconds_behind_a_panel': 0.0, 'worst_cover': 0.0, 'panel': None})
    res['things'] = things; res['mover'] = F['mover']; res['mover_height_on_screen_px'] = round(H0 / 324 * chei, 1)
    return res

async def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('move'); ap.add_argument('--round', type=int, default=1); ap.add_argument('--out'); ap.add_argument('--sizes', default='951x648'); ap.add_argument('--fights', default='big,trio')
    ap.add_argument('--spec'); ap.add_argument('--beats'); ap.add_argument('--animatic', action='store_true'); ap.add_argument('--step', type=float); ap.add_argument('--no-sharp', action='store_true'); ap.add_argument('--later', action='store_true')
    a = ap.parse_args(); move = a.move.replace('move:', '')
    out = a.out or os.path.join(ROOT, 'tools', 'shots', 'polish', move, ('animatic' if a.animatic else 'r%d' % a.round)); os.makedirs(out, exist_ok=True)
    spec = json.load(open(a.spec, encoding='utf-8')) if a.spec else None; beats = json.load(open(a.beats, encoding='utf-8')) if a.beats else None
    sizes = [tuple(int(x) for x in s.split('x')) for s in a.sizes.split(',') if s]; fights = [f for f in a.fights.split(',') if f in FIGHTS]
    report = {'move': move, 'round': a.round, 'animatic': a.animatic, 'spec': a.spec, 'beats': a.beats, 'captures': []}; bad = []
    later = None
    if a.later:
        if not (beats and beats.get('later')): sys.exit('--later needs --beats with a `later` part (the counter or redirect the move leaves behind)')
        later = float(beats['later'][0].get('seconds') or 2.0)
    srv = golden.serve(); base = 'http://127.0.0.1:%d' % srv.server_address[1]
    async with async_playwright() as pw:
        br = await pw.chromium.launch(**golden.launch_kw())
        for size in sizes:
            for fight in fights:
                tag = '%dx%d-%s' % (size[0], size[1], fight)
                cap = await capture(br, base, move, size, fight, spec, dsf=2 if max(size) <= 900 else 1, later=later)   # phones at twice their points (their screens are sharper still); the desktop pane as it is
                if cap.get('error'): print('FAIL', tag, cap['error']); bad.append(tag); continue
                res = build(cap, tag, out, beats, a.step, a.animatic, print)
                for again in (1, 2):   # a capture the test machine stalled on is filmed again, twice at most
                    if not res.get('played') or res.get('real_time'): break
                    cap = await capture(br, base, move, size, fight, spec, dsf=2 if max(size) <= 900 else 1, later=later); res = build(cap, tag, out, beats, a.step, a.animatic, print); res['filmed_again'] = again
                report['captures'].append(res)
                if later:
                    lr = build_later(cap, tag + '-later', out, beats); report['captures'].append(lr)
                    lok = lr.get('played') and lr.get('real_time') and not lr['errors']
                    print(('ok   ' if lok else 'FAIL ') + '%s: %s' % (lr['tag'], ('the later moment (%s, %s) filmed at %s frames a second, %d things drawn; aimed: %s' % (lr.get('name'), lr.get('trigger'), lr.get('frames_a_second'), len(lr.get('things', [])), lr.get('aim'))) if lr.get('played') else 'the later moment did not play'), lr['errors'][:2] if lr['errors'] else '', flush=True)
                    if not lok: bad.append(lr['tag'])
                if res.get('played') and not a.no_sharp and size == sizes[0] and fight == fights[0]:   # sharp stills of every beat, once, at the first size and fight
                    res['sharp'] = []
                    for n, at, mt, png in await sharp_stills(br, base, move, size, fight, spec, res['beat_clock']):
                        im = Image.open(io.BytesIO(png)).convert('RGB'); k = min(1.0, 1560 / max(im.size)); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
                        fn = os.path.join(out, '%s-sharp-%s.jpg' % (tag, n)); im.save(fn, quality=92); res['sharp'].append({'n': n, 'at': at, 'clock': round(mt, 3), 'file': os.path.relpath(fn, ROOT)})
                    if res['sharp']:   # one small page of the beats (the field only), the picture a log keeps in the repo
                        F = cap['facts']; VW, VH = F['view']; sx, sy, sw, sh = F['stage']; ims = []
                        for sh_ in res['sharp']:
                            im = Image.open(os.path.join(ROOT, sh_['file'])); k = im.width / VW; ims.append((sh_, im.crop((int(sx * k), int(max(0, sy) * k), int((sx + sw) * k), int(min(VH, sy + sh) * k)))))
                        cols = 2 if len(ims) > 1 else 1; cw = 760; ch = int(ims[0][1].height * cw / ims[0][1].width); rows = -(-len(ims) // cols); f1 = font(16)
                        sheet = Image.new('RGB', (cols * (cw + 6) + 6, rows * (ch + 28) + 6), '#11161d'); dr = ImageDraw.Draw(sheet); names = {b_[0]: b_[2] for b_ in beat_marks(F, beats)} if beats else {}
                        for i, (sh_, im) in enumerate(ims):
                            x = 6 + (i % cols) * (cw + 6); y = 6 + (i // cols) * (ch + 28); sheet.paste(im.resize((cw, ch), Image.LANCZOS), (x, y)); dr.text((x + 4, y + ch + 4), ('beat %s at %.2f s  %s' % (sh_['n'], sh_['at'], names.get(sh_['n'], '')))[:88], fill='#ffe7a8', font=f1)
                        fn = os.path.join(out, '%s-beats-sheet.jpg' % tag); sheet.save(fn, quality=80); res['beats_sheet'] = os.path.relpath(fn, ROOT)
                ok = res.get('played') and res.get('real_time') and not res['errors']
                print(('ok   ' if ok else 'FAIL ') + '%s: %s' % (tag, 'on screen %.2f s (clock %.2f, holds and slow motion %.2f), %s frames a second, %d things drawn' % (res['on_screen_seconds'], res['clock_seconds'], res['extra_seconds'], res['frames_a_second'], len(res['things'])) if res.get('played') else 'the move did not play'), res['errors'][:2] if res['errors'] else '', flush=True)
                if not ok: bad.append(tag)
        await br.close()
    srv.shutdown()
    json.dump(report, open(os.path.join(out, 'report.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('out:', out); print('FAILS:', bad); sys.exit(1 if bad else 0)

if __name__ == '__main__':
    asyncio.run(main())
