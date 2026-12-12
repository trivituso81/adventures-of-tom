#!/usr/bin/env python3
"""rose_pace_test.py (rosepace1, Tom's Rose 12-ability work order 2026-12-02): plays each of Rose's twelve moves in a real Battle 3 fight (Battle Lab), in Chrome, at 1x, and checks
  1. the move's measured length (the Battle Lab clock pill: confirming press to the next turn, on the battle clock) is inside the work order's target, a Capstone's banner and animation apart;
  2. a Capstone's banner is Rose's: the text reads ROSE / <Move Name>, it lasts 1.5 s (fix-capbanner-look), and it is drawn on its own top canvas (#b3-top) whose z-index is above the callout layer;
  3. no damage number, stamp, pill or parchment word overlaps a Winding up banner or the Turn Scroll at any sampled frame;
  4. no game fault.
It also writes a frame strip per move to OUT (default /tmp/rose_pace) for a look.
Run (repo root): python3 -I tools/rose_pace_test.py [move key ...]    Env: CHROMIUM, OUT, FIGHT (default new1)."""
import threading, http.server, socketserver, functools, os, sys, json, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.environ.get('OUT', '/tmp/rose_pace'); os.makedirs(OUT, exist_ok=True)
FIGHT = os.environ.get('FIGHT', 'new1')
# key: (name for the table, tier, target seconds of the move, tolerance, banner seconds or 0)
MOVES = {
    'lamb_tuck_ankle_tackle':          ('Lollipop Whack', 'Basic', 4.0, .25, 0),
    'pocket_pretzel_and_pat':          ('Lamby Bop', 'Basic', 4.0, .25, 0),
    'sneaky_nose_boop':                ('Sneaky Nose Boop', 'Basic', 4.0, .25, 0),
    'the_floor_is_lava':               ('Nerds Toss', 'Ability 1', 5.0, .25, 0),
    'tattered_lamby_boomerang':        ('Lamby Launch', 'Ability 1', 5.0, .25, 0),
    'supersonic_raspberry':            ('Supersonic Raspberry', 'Ability 1', 5.0, .25, 0),
    'giddyup_tata_launch':             ('Chocolate Sharesies', 'Ability 2', 7.0, .30, 0),
    'sofa_cushion_citadel':            ('Fort Lamby', 'Ability 2', 7.0, .30, 0),
    'backup_lamby_bait_and_switch':    ('Backup-Lamby Bait & Switch (turn 1)', 'Ability 2', 3.0, .25, 0),
    'double_lamby_return_cart_blitz':  ('Ice Cream Fling', 'Capstone', 10.0, .40, 1.5),
    'kingdom_of_ten_thousand_blankets': ('Lamby Group Hug', 'Capstone', 10.0, .40, 1.5),
    'mega_whoopee_cushion_trap':       ('Mega Whoopee-Cushion Trap', 'Capstone', 10.0, .40, 1.5),
}
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
    def handle_error(self, *a): pass
srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []; rows = []
def check(n, ok, d=''):
    print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(d)[:300]), flush=True)
    if not ok: fails.append(n)
PROBE = """()=>{ const r=e=>{ const b=e.getBoundingClientRect(); return [b.left,b.top,b.right,b.bottom]; };
  const hud=[]; document.querySelectorAll('#b3-marks .wind').forEach(e=>hud.push(['wind',r(e)])); const tb=document.getElementById('b3-turns'); if(tb) hud.push(['turns',r(tb)]);
  const co=[]; document.querySelectorAll('#b3-co .co:not(.rib):not(.flash):not(.spark)').forEach(e=>{ if(!e.classList.contains('out')) co.push([e.className,r(e)]); });
  const top=document.getElementById('b3-top'); const cz=document.getElementById('b3-co');
  return {hud,co,top:top?{disp:getComputedStyle(top).display,z:getComputedStyle(top).zIndex}:null,coz:cz?getComputedStyle(cz).zIndex:null,t:B3P.t,banner:B3G.banner?[B3G.banner.t0,B3G.banner.dur]:null,cut:B3G.cutins.map(c=>c.text)}; }"""
def overlap(a, b): return a[0] < b[2] - 2 and a[2] > b[0] + 2 and a[1] < b[3] - 2 and a[3] > b[1] + 2
def canvas(pg):
    return Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
def run(pg, key, vp):
    name, tier, target, tol, ban = MOVES[key]; label = '%s (%s)' % (name, vp)
    pg.evaluate("([i,m])=>{ b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; const lo=JSON.parse(JSON.stringify(b3LabBook())); const Lr=b3FixLoadout('rose',lo.rose); b3SetMain('rose',Lr,'rose_cozy'); lo.rose=Lr; b3Lab(B3_LAB.findIndex(L=>L.id===i),Object.assign({seed:7,loadouts:lo,keepLoadout:['rose']},b3LabFirstOpt({move:m}))); }", [FIGHT, key])
    pg.wait_for_function("()=>window.__LE.battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=60000)
    pg.evaluate("()=>{ for(const f of B3.F.foes) { f.hp=f.maxHp=99999; } }")
    for _ in range(12):
        if pg.evaluate("()=>B3.actor&&B3.actor.id==='rose'"): break
        pg.keyboard.press('Digit1'); pg.wait_for_timeout(150); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
        pg.wait_for_function("()=>window.__LE.battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=60000)
    pg.evaluate("()=>{ for(const p of B3.F.party) { p.pep=10; p.cd={}; } b3RenderCards(); b3DeckRefresh(); window.__src=B3.actor.key; }"); pg.wait_for_timeout(250)
    i = pg.evaluate("(m)=>B3.deck.findIndex(e=>e.id===m)", key)
    if i < 0: check(label + ': the move is on Rose\'s deck', False); return
    pg.evaluate("(i)=>b3Select(i)", i)
    pg.evaluate("async (m)=>{ const t0=performance.now(),R=msStageRow('move:'+m); while(!(R&&b3gReady(R))&&performance.now()-t0<6000) await new Promise(r=>setTimeout(r,50)); }", key); pg.wait_for_timeout(300)
    pg.evaluate("()=>{ for(const p of B3.F.party) p.cd={}; const c=document.getElementById('b3-clock'); if(c) c.remove(); window.__T0=B3P.t; window.__done=false; }") 
    if os.environ.get('DBG'): pg.evaluate("()=>{ window.__cm=[]; const o=b3Commit; window.b3Commit=function(sk,t){ window.__cm.push([sk&&sk.id,B3P.t]); return o.apply(this,arguments); }; }")
    pg.keyboard.press('Enter')
    if os.environ.get('DBG'): pg.wait_for_timeout(300); print('STATE', pg.evaluate("()=>({can:(b3Entry()||{}).can,aim:(typeof b3AimOpt==='function'?b3AimOpt():null),ui:B3.ui,clk:B3.clk,sel:B3.sel&&(B3.sel.id||B3.sel),act:B3.actor&&B3.actor.id,st:window.__LE.battle.state,msg:(document.querySelector('#b3-tools')||{}).innerText})"))
    samples = []; frames = []; shots = [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 9.5, 10.5]; k = 0; bad = []; zbad = None; banner_seen = None; text_seen = []
    for _ in range(900):
        if os.environ.get('DBG') and _%10==5: print('RUN0', pg.evaluate("()=>{ const r=B3G.run; return r&&{id:r.id,end:r.end,len:r.len,sp:r.setpiece,budget:r.budget,hitAt:r.hitAt,noVideo:r.noVideo,clipSec:r.clipSec,parts:!!r.parts}; }"))
        s = pg.evaluate(PROBE); t = s['t'] - pg.evaluate("()=>window.__T0")
        for hn, hr in s['hud']:
            for cn, cr in s['co']:
                if overlap(hr, cr): bad.append((round(t, 2), hn, cn[:30]))
        if s['cut']: text_seen = s['cut']
        if s['top'] and s['top']['disp'] != 'none' and zbad is None: zbad = (s['top']['z'], s['coz'])
        if k < len(shots) and t >= shots[k]: frames.append((t, canvas(pg))); k += 1
        if pg.evaluate("()=>{ const e=document.getElementById('b3-clock'); return !!e&&e.dataset.total&&Number(e.dataset.total)>0&&B3.clk==null&&!window.__done&&(window.__done=true); }"): break
        pg.wait_for_timeout(40)
    clk = pg.evaluate("()=>{ const e=document.getElementById('b3-clock'); return e?[e.textContent,Number(e.dataset.total),Number(e.dataset.banner)]:null; }")
    faults = pg.evaluate("()=>window.__faults||[]")
    if os.environ.get('DBG'): print('CM', pg.evaluate('()=>window.__cm')); print('RUN', pg.evaluate("()=>{ const r=B3G.run; return r&&{id:r.id,end:r.end,len:r.len,sp:r.setpiece,budget:r.budget,hitAt:r.hitAt,noVideo:r.noVideo,clipSec:r.clipSec}; }"))
    if frames:
        w = 300; fs = []
        for t, f in frames:
            f = f.resize((w, int(f.height * w / f.width))); d = ImageDraw.Draw(f); d.rectangle([0, 0, 56, 14], fill=(0, 0, 0)); d.text((3, 1), '%.1fs' % t, fill=(255, 255, 255)); fs.append(f)
        cols = 4; h = max(f.height for f in fs); S = Image.new('RGB', (cols * w, ((len(fs) + cols - 1) // cols) * h), (20, 20, 28))
        for n, f in enumerate(fs): S.paste(f, ((n % cols) * w, (n // cols) * h))
        S.save(os.path.join(OUT, '%s-%s.png' % (key, vp)))
    tot, bn = (clk[1], clk[2]) if clk else (0, 0); anim = tot - bn
    check('%s: banner %.1f s, animation %.2f s (target %.1f +/- %.2f)' % (label, bn, anim, target, tol), clk and abs(bn - ban) < .06 and abs(anim - target) <= tol, clk)
    if ban:
        check(label + ': banner text reads ROSE / ' + name, any(t == 'ROSE / ' + name for t in text_seen), text_seen)
        check(label + ': banner on the top canvas, above the callouts', zbad and int(zbad[0]) > int(zbad[1] or 0), zbad)
    check(label + ': no callout over a Winding up banner or the Turn Scroll (%d overlaps found)' % len(bad), not bad, bad[:3])
    check(label + ': no game fault', not faults, faults)
    rows.append((name, tier, target, round(anim, 2), round(bn, 2)))
def main():
    keys = sys.argv[1:] or list(MOVES)
    with sync_playwright() as pw:
        kw = {'args': ['--headless=new', '--no-proxy-server']}
        if os.environ.get('CHROMIUM'): kw['executable_path'] = os.environ['CHROMIUM']
        br = pw.chromium.launch(**kw)
        for vp, size in [v for v in (('portrait', {'width': 430, 'height': 860}), ('landscape', {'width': 932, 'height': 430})) if v[0] in os.environ.get('VP', 'portrait,landscape')]:
            pg = br.new_page(viewport=size)
            pg.add_init_script("window.__faults=[];")
            pg.goto('http://127.0.0.1:%d/index.html' % port); pg.wait_for_function('()=>window.__LE&&window.__LE.battle', timeout=60000)
            pg.evaluate("()=>{ const g=gameFault; window.gameFault=function(w,e){ window.__faults.push(w+': '+(e&&e.message||e)); return g.apply(this,arguments); }; }")
            for key in keys:
                try: run(pg, key, vp)
                except Exception as e: check('%s (%s): ran' % (MOVES[key][0], vp), False, repr(e)[:300])
            pg.close()
        br.close()
    print('\nAbility | Tier | Target | Measured animation | Banner'); [print(' | '.join(str(x) for x in r)) for r in rows]
    print('FAILS:', len(fails)); sys.exit(1 if fails else 0)
main()
