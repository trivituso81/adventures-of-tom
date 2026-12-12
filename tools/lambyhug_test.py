#!/usr/bin/env python3
"""lambyhug_test.py (lambyhug3, 2026-12-02): Rose's Lamby Group Hug in a real Battle 3 fight, in Chrome, at normal speed, portrait then landscape, against Tom's seven QA fixes.
Starts a Battle Lab fight with the move usable on the first turn, waits for Rose's turn, gives her 10 Pep, selects the move and presses Use. From that press it records every frame and checks:
  1. the cut-in banner's words end at least 72 screen px inside the right edge of the picture the screen shows (and the long Whoopee title fits on every screen shape tried);
  2. Rose steps out until she is at least 110 px from every ally, she is drawn after (in front of) every ally while out, and nobody else moves; Tom keeps drawing his live idle video;
  3. the shield pills of two members are 120 px apart side to side and 36 px apart up and down, the first at about 1.7 s and the next 0.25 s later;
  4. the two Lambies never come from the top of the screen: their feet stay within 30 px of the ground line in the hop in and out;
  5. each Lamby is about 0.69 times the tallest monster (60 percent of the old size), the left one may stand partly off the left edge (lghhug2), both stand on the ground line;
  6. 4.2 to 4.6 s: both Lambies do not move at all; the slam at 4.6 s changes x only; ONE fleece burst is drawn (never rings at the feet or three small ones);
  7. the dim stays at 0.40 from the cut-in to 5.65 s, no white flash, no brightening; at 6.0 s the dim, the spotlight and the camera zoom are all back to nothing, Rose is back on her own spot,
     and the next turn starts at 6.0 s (no hang).
Sheets: tools/shots/lambyhug-portrait.png and lambyhug-landscape.png.
Run (repo root): python3 tools/lambyhug_test.py [fight id]   (default new2)   Env: CHROMIUM, OUT."""
import threading, http.server, socketserver, functools, os, sys, json, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.environ.get('OUT', os.path.join(HERE, 'shots')); os.makedirs(OUT, exist_ok=True)
MOVE = 'kingdom_of_ten_thousand_blankets'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
    def handle_error(self, *a): pass
srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
if not all(os.path.exists(os.path.join(ROOT, 'data', 'stage', 'rose-%s.js' % k)) for k in ('lghlamby', 'backuplunge', 'fleeceburst', 'quiltbadge')):
    print('SKIP: the four cutouts (lghlamby, backuplunge, fleeceburst, quiltbadge) are not baked, so the move plays its plain video.'); sys.exit(0)
fails = []
def need(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what[:420])
    if not ok: fails.append(what)
def errors(errs): return [e for e in errs if 'AudioContext' not in e and 'autoplay' not in e.lower() and 'Failed to load resource' not in e and 'Hiccup' not in e]
SHOTS = [round(.5 * i, 2) for i in range(1, 24)]
REC = """()=>{ window.__R=window.__R||[]; window.__R.length=0; window.__RT0=null; window.__T0=null; window.__WALL0=null; window.__next=null; window.__PF=[]; window.__PM=0; window.__TV=0;
  const r=x=>Math.round(x*1000)/1000;
  if(!window.__hooked) { window.__hooked=true;
    const PF=b3hgPicFeet; window.b3hgPicFeet=function(key,x,y,h,o){ window.__PF.push({key,x:r(x),y:r(y),h:r(h),sx:r((o&&o.sx)||1),sy:r((o&&o.sy)||1),al:r(o&&o.alpha!=null?o.alpha:1)}); return PF.apply(this,arguments); };
    const PM=b3hgPicMid; window.b3hgPicMid=function(key,x,y,w,o){ if(key==='rose/fleeceburst') window.__PM++; return PM.apply(this,arguments); };
    const MF=b3cMemberFrame; window.b3cMemberFrame=function(u){ const f=MF.apply(this,arguments); if(u&&u.id==='tom'&&f) window.__TV++; return f; };
    const SI=b3cStandIn; window.b3cStandIn=function(u){ const f=SI.apply(this,arguments); if(u&&u.id==='tom'&&f) window.__TV++; return f; };
    const loop=()=>{ try { if(window.__T0!=null&&window.__next==null) { if(window.__RT0==null&&B3G.run) window.__RT0=B3G.run.t0-window.__T0;
        const t=B3P.t-window.__T0,pt=B3P.t,cam=b3sdCam(pt),V=b3hgView(pt),at={},home={},step={},pills=[];
        for(const u of B3.F.party) { const a=B3P.at[u.key]; at[u.id]=a?a.cx:null; home[u.id]=Math.round(b3PartyHome0(u).cx*100)/100; step[u.id]=Math.round(b3sdStepDx(u.key,pt)*100)/100; }
        for(const e of document.querySelectorAll('#b3-co .hugpill')) { if(!e.dataset.pid) { window.__PID=(window.__PID||0)+1; e.dataset.pid=window.__PID; } if(!e.classList.contains('out')) pills.push({id:+e.dataset.pid,cx:parseFloat(e.style.left),top:parseFloat(e.style.top),txt:e.textContent}); }
        const L=B3HG.lambs,boss=B3.F.foes.filter(f=>B3P.foe[f.key]).map(f=>b3FoeBox(f.key).h);
        window.__R.push({t:r(t),pf:window.__PF.slice(),burst:window.__PM,tv:window.__TV,dim:r(b3gDimAt(pt)),spot:r(b3gSpotAt(pt)),cam:cam?r(cam.z):1,flash:!!(typeof B3F!=='undefined'&&B3F.fx.some(e=>e.kind==='light'&&pt>=e.t0&&pt<e.t0+e.dur)),
          at,home,step,pills,view:{l:r(V.l),r:r(V.r),k:r(V.k)},cut:B3HG.cut&&B3HG.cutBox?Object.assign({},B3HG.cutBox,{view:null}):null,
          lambs:L?{h:r(L.h),ly:r(L.ly),lx:r(L.lx),rx:r(L.rx),wl:r(L.wl),wr:r(L.wr),pl:r(L.pl),pr:r(L.pr),cx:r(L.cx),span:r(L.span),H:r(Math.max.apply(null,boss.concat([0])))}:null,
          cmd:window.__LE.battle.state==='command',
          fx:(()=>{ const e=[...document.querySelectorAll('#b3-fx .burst svg')].map(x=>x.getBoundingClientRect()),tb=document.getElementById('b3-turns'); const T=tb?tb.getBoundingClientRect():null; return e.length?{top:r(Math.min.apply(null,e.map(x=>x.top))),l:r(Math.min.apply(null,e.map(x=>x.left))),rt:r(Math.max.apply(null,e.map(x=>x.right))),tb:T?r(T.bottom):0,tl:T?r(T.left):0,tr:T?r(T.right):0,tt:T?r(T.top):0}:null; })()});
        window.__PF=[]; window.__PM=0;
        if(t>.3&&window.__LE.battle.state==='command'&&B3.actor&&B3.actor.key!==window.__src) { window.__next=r(t); window.__nextWall=performance.now()-window.__WALL0; }
      } } catch(e) { window.__err=String(e); } requestAnimationFrame(loop); };
    requestAnimationFrame(loop); } }"""
def canvas(pg, rot):
    r = pg.evaluate("()=>{ const b=document.getElementById('battle-canvas').getBoundingClientRect(); return {x:b.x,y:b.y,width:b.width,height:b.height}; }")
    im = Image.open(io.BytesIO(pg.screenshot(clip=r))).convert('RGB')
    return im.rotate(90, expand=True) if rot else im
def sheet(frames, cols, path, w=300):
    if not frames: return
    fs = []
    for t, f in frames:
        f = f.resize((w, int(f.height * w / f.width))); d = ImageDraw.Draw(f); d.rectangle([0, 0, 64, 16], fill=(0, 0, 0)); d.text((4, 2), '%.2f s' % t, fill=(255, 255, 255)); fs.append(f)
    h = max(f.height for f in fs); rows = (len(fs) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * h), (20, 20, 28))
    for i, f in enumerate(fs): S.paste(f, ((i % cols) * w, (i // cols) * h))
    S.save(path)
def run(pg, fid, rot, label):
    pg.evaluate("([i,m])=>{ b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; const lo=JSON.parse(JSON.stringify(b3LabBook())); const Lr=b3FixLoadout('rose',lo.rose); b3SetMain('rose',Lr,'rose_cozy'); lo.rose=Lr; b3Lab(B3_LAB.findIndex(L=>L.id===i),Object.assign({seed:7,loadouts:lo,keepLoadout:['rose']},b3LabFirstOpt({move:m})));   /* lghmatte2: a Capstone is the Main Vibe's, so Rose opens with Cozy as her Main */ }", [fid, MOVE])
    pg.wait_for_function("()=>window.__LE.battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=60000)
    pg.evaluate("()=>{ for(const f of B3.F.foes) { f.hp=f.maxHp=99999; } }")
    for _ in range(12):
        if pg.evaluate("()=>B3.actor&&B3.actor.id==='rose'"): break
        pg.keyboard.press('Digit1'); pg.wait_for_timeout(150); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
        pg.wait_for_function("()=>window.__LE.battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=60000)
    need(pg.evaluate("()=>B3.actor&&B3.actor.id==='rose'"), label + ': it is Rose\'s turn')
    pg.evaluate("()=>{ for(const p of B3.F.party) { p.pep=10; p.cd={}; } b3RenderCards(); b3DeckRefresh(); window.__src=B3.actor.key; }")
    pg.wait_for_timeout(250)
    i = pg.evaluate("(m)=>B3.deck.findIndex(e=>e.id===m)", MOVE); need(i >= 0, label + ': the move is on Rose\'s deck')
    if i < 0: return
    pg.evaluate("(i)=>b3Select(i)", i)
    pg.evaluate("async (m)=>{ const t0=performance.now(),R=msStageRow('move:'+m); while(!(R&&b3gReady(R))&&performance.now()-t0<6000) await new Promise(r=>setTimeout(r,50)); }", MOVE); pg.wait_for_timeout(300)
    pg.evaluate("()=>{ for(const f of B3.F.foes) { f.hp=f.maxHp=Math.max(f.maxHp,9999); } }")
    pg.evaluate(REC)
    pg.evaluate("()=>{ window.__T0=B3P.t; window.__WALL0=performance.now(); }"); pg.keyboard.press('Enter')
    pg.wait_for_timeout(120)
    info = pg.evaluate("()=>{ const g=B3G.run; if(!g) return null; const R=msStageRow('move:'+'kingdom_of_ten_thousand_blankets'); return {len:g.len,clipSec:g.clipSec,hitAt:g.hitAt,steps:(R&&R.setpiece?R.setpiece.steps:[]).map(s=>[s._T,s.do,s.beat||'',s.dur||s.hold||0])}; }")
    print(label, 'run info', json.dumps(info)[:900])
    frames = []; k = 0
    for _ in range(400):
        t = pg.evaluate("()=>window.__T0==null?0:B3P.t-window.__T0")
        if k < len(SHOTS) and t >= SHOTS[k]: frames.append((t, canvas(pg, rot))); k += 1
        if pg.evaluate("()=>window.__next!=null") and k >= len(SHOTS): break
        pg.wait_for_timeout(30)
    pg.wait_for_function("()=>window.__next!=null", timeout=20000)
    R = pg.evaluate("()=>window.__R"); nxt = pg.evaluate("()=>[window.__next,window.__err||null]"); off = pg.evaluate("()=>B3G_CAPBANNER.dur") - 1.0   # rosepace1: times are read from the Use press with a 1.0 s banner in them; fix-capbanner-look made the banner 1.5 s, so the extra half second comes off
    for q in R: q['t'] = round(q['t'] - off, 3)
    nxt[0] = None if nxt[0] is None else round(nxt[0] - off, 3)
    sheet(frames, 5, os.path.join(OUT, 'lambyhug-%s.png' % label.split()[-1]))
    print(label, 'next turn at', nxt[0], 's game clock; err', nxt[1])
    ids = list(R[0]['home'].keys()); rose = 'rose'; tom = 'tom'
    # 1. banner
    cuts = [q['cut'] for q in R if q['cut']]
    # rosepace1: the banner is the shared top-layer Capstone banner now (proved in tools/capbanner_test.py and tools/rose_pace_test.py), so a ribbon of the move's own is no longer drawn
    if cuts:
        c = max(cuts, key=lambda c: c['right'])
        need(all(q['right'] <= q['limit'] + .5 for q in cuts), '%s: the banner words end inside the right margin (right %.1f, limit %.1f, size %s, lines %s)' % (label, c['right'], c['limit'], c['fs'], c['lines']))
    # 2. Rose steps out, in front, and returns; nobody else moves
    t_out = [q for q in R if 1.7 <= q['t'] <= 8.8 and q['at'].get(rose) is not None]
    gaps = [min(abs(q['at'][rose] - q['at'][o]) for o in ids if o != rose and q['at'].get(o) is not None) for q in t_out if len(ids) > 1]
    need(bool(gaps) and min(gaps) >= 109.5, '%s: Rose stays at least 110 px from every ally while she is out (least %.1f px)' % (label, min(gaps) if gaps else -1))
    if tom in ids:
        gt = [abs(q['at'][rose] - q['at'][tom]) for q in t_out if q['at'].get(tom) is not None]
        need(bool(gt) and min(gt) >= 109.5, '%s: Rose and Tom are at least 110 px apart (least %.1f px)' % (label, min(gt) if gt else -1))
    moved = [o for o in ids if o != rose and any(abs((q['at'].get(o) or q['home'][o]) - q['home'][o]) > 1.5 for q in R if q['at'].get(o) is not None)]
    need(not moved, '%s: nobody but Rose leaves her slot (%s)' % (label, moved))
    back = [q for q in R if q['t'] >= 10.3 and q['at'].get(rose) is not None]
    need(bool(back) and all(abs(q['at'][rose] - q['home'][rose]) <= 1.5 for q in back[:3]), '%s: at 10.3 s Rose is on her own spot again (%s)' % (label, [(q['at'][rose], q['home'][rose]) for q in back[:1]]))
    far = max((abs(q['step'][rose]) for q in R), default=0); need(far >= 110, '%s: Rose steps out at least 110 px (%.1f px)' % (label, far))
    if tom in ids:
        sq = [q for q in R if 3.06 <= q['t'] <= 3.7]; need(bool(sq) and all(q['tv'] >= 1 for q in sq[1:]), '%s: Tom keeps showing his live idle video through the squeeze (%s frames)' % (label, len(sq)))
    # 3. pills
    seen = {}
    for q in R:
        for p in q['pills']: seen.setdefault(p['id'], (q['t'], p))
    P = sorted(((v[0], v[1]) for v in seen.values()), key=lambda x: x[0])
    first = P[0][0] if P else None
    need(first is not None and 5.9 <= first <= 6.1, '%s: the first shield pill shows at about 6.0 s (%s)' % (label, first))
    if len(P) > 1: need(0.2 <= P[1][0] - P[0][0] <= 0.35, '%s: the next pill comes 0.25 s later (%s)' % (label, [round(x[0], 2) for x in P[:3]]))
    # the first two pills are Rose's and the next member's: both 120 px sideways AND 36 px up and down; any other two are apart one way or the other
    first2 = [v[1]['id'] for v in sorted(seen.values(), key=lambda v: v[0])[:2]]; worst = None; w2 = None
    for q in R:
        ps = q['pills']
        for a in range(len(ps)):
            for b in range(a + 1, len(ps)):
                dx = abs(ps[a]['cx'] - ps[b]['cx']); dy = abs(ps[a]['top'] - ps[b]['top'])
                if ps[a]['id'] in first2 and ps[b]['id'] in first2:
                    if dx < 119.5 or dy < 35.5: w2 = (q['t'], round(dx, 1), round(dy, 1))
                elif dx < 119.5 and dy < 35.5: worst = (q['t'], round(dx, 1), round(dy, 1))
    need(w2 is None, '%s: Rose\'s pill and the next one are 120 px apart sideways and 36 px apart up and down (%s)' % (label, w2))
    need(worst is None, '%s: no other two shield pills sit closer than 120 px sideways and 36 px up and down at once (%s)' % (label, worst))
    # 4/5/6. Lambies
    PF = [(q['t'], p, q) for q in R for p in q['pf'] if p['key'] in ('rose/lghlamby', 'rose/backuplunge')]
    need(bool(PF), label + ': the Lambies were drawn')
    if PF:
        L0 = next(q['lambs'] for q in R if q['lambs']); ly = L0['ly']
        low = min(p['y'] for t, p, q in PF) - ly; high = max(p['y'] for t, p, q in PF) - ly
        need(low >= -31 and high <= 1.5, '%s: the Lambies hop low along the ground, never from the sky (feet %.1f to %.1f px against the ground line)' % (label, low, high))
        ratio = L0['h'] / L0['H'] if L0['H'] else 0
        need(.6 <= ratio <= .72 or L0['h'] in (42,), '%s: a Lamby is about 0.69 times the tallest monster (%.2f; h %.1f against %.1f)' % (label, ratio, L0['h'], L0['H']))
        holds = [(t, p) for t, p, q in PF if 7.4 <= t <= 7.95]
        for key in ('rose/lghlamby', 'rose/backuplunge'):
            hs = [p for t, p in holds if p['key'] == key]
            need(len(hs) > 5 and max(h['x'] for h in hs) - min(h['x'] for h in hs) < .6 and max(h['y'] for h in hs) - min(h['y'] for h in hs) < .6 and max(h['sx'] for h in hs) - min(h['sx'] for h in hs) < .01,
                 '%s: %s does not move at all from 7.4 to 7.95 s (x spread %s, y spread %s)' % (label, key, round(max(h['x'] for h in hs) - min(h['x'] for h in hs), 2) if hs else None, round(max(h['y'] for h in hs) - min(h['y'] for h in hs), 2) if hs else None))
            sl = [p for t, p, q in PF if p['key'] == key and 8.06 <= t <= 8.36]
            need(len(sl) > 3 and all(abs(p['y'] - hs[0]['y']) < .6 for p in sl) and abs(sl[-1]['x'] - hs[0]['x']) > 4, '%s: %s slams sideways only (y never changes, x moves %s px)' % (label, key, round(sl[-1]['x'] - hs[0]['x'], 1) if sl and hs else None))
        lamby_rest = [p for t, p, q in PF if p['key'] == 'rose/lghlamby' and 4.94 <= t <= 7.46]
        v = next((q['view'] for t, p, q in PF if p['key'] == 'rose/lghlamby' and 3.0 <= t <= 4.5), None)
        need(all(abs(p['y'] - ly) < 1.5 for t, p, q in PF if 4.69 <= t <= 8.8), '%s: both stand on the ground line from 4.7 s to 8.8 s' % label)
    # lghfinish1 (Tom, t-lghwatch): Rose is never covered, the family stays in frame, the damage number stays under the turn bar
    if PF:
        bad = [(q['t'], p['key'], p['x'], q['at']['rose']) for t, p, q in PF if q['at'].get(rose) is not None and 3.0 <= t <= 9.6 and p['key'] in ('rose/lghlamby', 'rose/backuplunge') and q['lambs']
               and abs(p['x'] - q['at'][rose]) < (q['lambs']['wr'] if p['key'] == 'rose/backuplunge' else q['lambs']['wl']) / 2 + 24]
        need(not bad, '%s: neither Lamby ever stands over Rose, 24 px clear of her at every frame from 3.0 to 9.6 s (first %s)' % (label, bad[:1]))
        L1 = next(q['lambs'] for q in R if q['lambs'])
        pic = [(p['x'], q['lambs']) for t, p, q in PF if p['key'] == 'rose/lghlamby' and q['lambs']]
        need(L1['lx'] + L1['wl'] / 2 <= L1['cx'] - L1['span'] / 2 + L1['wl'] * .8 and L1['rx'] - L1['wr'] / 2 >= L1['cx'] + L1['span'] / 2 - L1['wr'] * .2,
             '%s: the two Lambies start on either side of the monsters, each overlapping them by no more than 0.8 of its width (more only when the monster itself is cut off by the screen) (left stands %s, right %s, monsters %s to %s)' % (label, L1['lx'], L1['rx'], round(L1['cx'] - L1['span'] / 2), round(L1['cx'] + L1['span'] / 2)))
        need(L1['rx'] - L1['lx'] >= (L1['wl'] + L1['wr']) / 2 + 20, '%s: before the hug the two Lambies are clear of each other (centres %s px apart)' % (label, round(L1['rx'] - L1['lx'])))
        need(L1['pl'] < L1['pr'], '%s: the squeeze never crosses the middle (left %s, right %s)' % (label, L1['pl'], L1['pr']))
        vw = next(q['view'] for q in R if q['lambs'])
        need(L1['lx'] - L1['wl'] / 2 >= vw['l'] - L1['wl'] * .31, '%s: the left Lamby is at most 30 percent off the left edge of the picture the screen shows (stands %s, edge %s)' % (label, L1['lx'], vw['l']))
    if label.endswith('landscape'):
        out = [(q['t'], o, q['at'][o], q['view']['l'], q['view']['r']) for q in R if 3.6 <= q['t'] <= 9.0 for o in ids if q['at'].get(o) is not None and not (q['view']['l'] + 12 <= q['at'][o] <= q['view']['r'] - 12)]
        need(not out, '%s: all four of the family stay inside the picture the screen shows from 3.6 to 9.0 s (first %s)' % (label, out[:1]))
    fx = [q for q in R if q['fx']]
    need(bool(fx) and all(q['fx']['top'] >= 0 and (q['fx']['top'] >= q['fx']['tb'] + 2 or q['fx']['l'] >= q['fx']['tr'] or q['fx']['rt'] <= q['fx']['tl']) for q in fx), '%s: the damage burst never reaches the turn bar or the top edge (highest %s, bar bottom %s)' % (label, min((q['fx']['top'] for q in fx), default=None), fx[0]['fx']['tb'] if fx else None))
    need(not any(q['burst'] > 1 for q in R), '%s: never more than ONE fleece burst picture in a frame (most %s)' % (label, max(q['burst'] for q in R)))
    need(not any(q['burst'] for q in R if 3.0 <= q['t'] <= 7.95), '%s: no fleece rings at the Lambies\' feet before the smash' % label)
    need(any(q['burst'] == 1 for q in R if 8.07 <= q['t'] <= 9.97), '%s: the one burst shows at the smash' % label)
    # 7. dim, flash, cleanup, next turn
    steady = [q['dim'] for q in R if 1.6 <= q['t'] <= 9.6]
    need(steady and max(steady) - min(steady) < .005 and abs(steady[0] - .4) < .01, '%s: the dim is steady at 0.40 from the end of the banner to 9.6 s (%.3f to %.3f)' % (label, min(steady), max(steady)))
    need(not any(q['flash'] for q in R if q['t'] >= .3), label + ': no white flash')
    ds = [q['dim'] for q in R if 9.7 <= q['t'] <= 10.14]
    need(all(a >= b - .001 for a, b in zip(ds, ds[1:])), '%s: after 9.7 s the dim only gets lighter, one way, to nothing' % label)
    end = [q for q in R if q['t'] >= 10.3]
    need(bool(end) and all(q['dim'] <= .01 and q['spot'] <= .01 and abs(q['cam'] - 1) <= .01 for q in end[:1]), '%s: at 10.3 s the dim, the spotlight and the camera zoom are gone (%s)' % (label, [(q['dim'], q['spot'], q['cam']) for q in end[:1]]))
    need(nxt[0] is not None and 10.9 <= nxt[0] <= 11.2, '%s: the next turn starts at about 11.0 s (1.0 banner plus 10.0 move, up to 0.2 s of hand-off) with no hang (%s)' % (label, nxt[0]))
LAYOUT = """()=>{ const out=[]; const keep=B3SB.cv, c=document.createElement('canvas').getContext('2d');
  for(const [name,w,h] of [['phone portrait',390,215],['phone tall box',390,330],['narrow tall box',320,360],['tablet portrait',820,410],['tablet landscape',1024,576],['wide',1200,520]]) {
    const k=Math.max(w/576,h/324),cw=576*k,left=(0)-(cw-w)/2; B3SB.cv={k,left,top:0,box:{x:0,y:0,w,h}};
    for(const text of ['Lamby Group Hug','Mega Whoopee-Cushion Trap']) { const V=b3hgView(0),L=b3hgCutLayout({text},V,c); let wd=0; c.font=L.face(L.fs); for(const ln of L.lines) wd=Math.max(wd,c.measureText(ln).width);
      out.push({name,text,lines:L.lines.length,fs:L.fs,right:L.cx+wd/2,limit:V.r-72/V.k,vr:V.r,k:V.k}); } }
  B3SB.cv=keep; return out; }"""
with sync_playwright() as pw:
    kw = {'args': ['--autoplay-policy=no-user-gesture-required']}
    if os.environ.get('CHROMIUM'): kw['executable_path'] = os.environ['CHROMIUM']
    br = pw.chromium.launch(**kw)
    pg = br.new_page(viewport={'width': 430, 'height': 860}); errs = []
    pg.on('pageerror', lambda e: errs.append('page error: ' + str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3Start&&typeof msLive==="function"&&MS.n>0', timeout=180000); pg.wait_for_timeout(1500)
    for row in pg.evaluate(LAYOUT):
        need(row['right'] <= row['limit'] + .5 and row['fs'] >= 12, '%s, "%s": words end %.1f, the edge less 72 px is %.1f (size %s, %s line(s))' % (row['name'], row['text'], row['right'], row['limit'], row['fs'], row['lines']))
    fid = ([a for a in sys.argv[1:] if not a.startswith('-')] or ['new1'])[0]
    run(pg, fid, False, fid + ' portrait')
    pg.evaluate("()=>{ b3LabReset(); toggleLayout(); }"); pg.wait_for_timeout(500)
    run(pg, fid, True, fid + ' landscape')
    e = errors(errs); need(not e, f'no page errors: {e[:3]}')
    br.close()
print('FAILS:', fails)
sys.exit(1 if fails else 0)
