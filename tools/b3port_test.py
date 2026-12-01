#!/usr/bin/env python3
"""tools/b3port_test.py: the parity check of the storybook port (plan claude/b3story-plan.md section G3; cards c-b3port1 to c-b3port5).

The mock (battle-story.html, source claude/battleux-mock2/src/) is the measure. This opens the mock in one page and the real game in another at the same
size (951 x 648, the Duo unfolded), puts both in the same state, and fails when a row of a stage's table (ROWS) is more than 6 px from the mock, or when a
computed style named in the row differs. Stages already shipped stay in the run, so a later card cannot undo an earlier one.

  python3 tools/b3port_test.py --stage 1          rows of stages 1 and below, the hooks, the review lines of this card (R16), the other sizes
  python3 tools/b3port_test.py --stage 1 --quick  the Duo size only (no other sizes)
  python3 tools/b3port_test.py --stage 1 --picture  also write claude/battleux-mock2/port/stage1.jpg (mock left, game right, three states)

States (game: Battle Lab NEW BATTLE; the mock: ?st=):
  start  one monster, Grace's turn          game: fight NEW 6 (The Big One, index 5)          mock: start
  tom    one monster, Tom's turn            game: the same fight, played to Tom's turn         mock: tom
  five   five monsters, 3 Front and 2 Back  game: a test-only fight (3 Front, 2 Back)          mock: five
It prints one line per failed row with both rectangles and ALL PASS at the end. Never loosen TOL or a row to pass it: a gate changes only by Tom's word.
"""
import os, sys, json, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 6          # px at 951 x 648 (plan G1)
SEED = 7
W0, H0 = 951, 648
STAGE = int(sys.argv[sys.argv.index('--stage') + 1]) if '--stage' in sys.argv else 1
QUICK = '--quick' in sys.argv
PICTURE = '--picture' in sys.argv

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
    def handle_error(self, *a): pass
srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

fails = []
def fail(m): print('FAIL ' + m); fails.append(m)
def ok(c, m):
    if not c: fail(m)
    return c

# ---- the table: stage, label, key of the measured rectangle, the edges compared (l t r b = left top right bottom, cx = centre x) ----
# Key 'fam' is every family member's figure, 'foe' every monster (in the order of the fight's list: Front row first, then Back). Stage 1 is the frame: the turn bar,
# the tools, and where everyone stands.
ROWS = [
    (1, 'turn bar (the scroll)',              'turns', ['l', 't', 'r', 'b']),
    (1, 'turn bar: whose turn it is',         'now',   ['l', 't', 'r', 'b']),
    (1, 'turn bar: the landing face',         'ghost', ['t', 'r', 'b']),
    (1, 'tools',                              'tools', ['l', 't', 'r', 'b']),
    (1, 'tool: speed',                        'tool0', ['l', 't', 'r', 'b']),
    (1, 'tool: details',                      'tool1', ['l', 't', 'r', 'b']),
    (1, 'tool: exit',                         'tool2', ['l', 't', 'r', 'b']),
    (1, 'family: feet and head',              'fam',   ['cx', 't', 'b']),
    (1, 'monster: its box',                   'foe',   ['l', 'r', 't', 'b']),
]
# computed styles that must read the same (stage, label, key). Keys come from STYLE_JS in both pages.
STYLES = [
    (1, 'scroll picture',      'scroll_img'),
    (1, 'tag picture',         'tag_img'),
    (1, 'string picture',      'string_img'),
    (1, 'face border width',   'tf_border'),
    (1, 'tag font',            'tag_font'),
    (1, 'ribbon font',         'rnd_font'),
    (1, 'ribbon size',         'rnd_size'),
]

MOCK_JS = r"""() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); if (!r.width && !r.height) return null; return {l: r.left, t: r.top, r: r.right, b: r.bottom, cx: (r.left + r.right) / 2}; };
  const S = window.__STORY.S, o = {rects: {}, fam: {}, foes: [], styles: {}};
  const q = s => document.querySelector(s);
  o.rects.turns = R(q('#turns')); o.rects.now = R(q('#turns .tf.now')); o.rects.ghost = R(q('#turns .tf.ghost')); o.rects.tools = R(q('#tools'));
  [...document.querySelectorAll('#tools .tb:not(.mock)')].forEach((e, i) => { o.rects['tool' + i] = R(e); });
  for (const id of S.party) o.fam[id] = R(document.getElementById('fig-' + id));
  o.foes = [...document.querySelectorAll('.u.foe')].map(R).filter(Boolean);
  const bi = (e, name) => { if (!e) return null; const v = getComputedStyle(e).borderImageSource || ''; const m = v.match(/([\w-]+)\.webp/); return m ? m[1] : null; };
  const rnd = q('#turns .rnd'), tf = q('#turns .tf'), tag = q('#tools .tgf b');
  o.styles.scroll_img = bi(q('#turns .fr')); o.styles.tag_img = bi(q('#tools .tgf .fr'));
  const st = q('#tools .tb .str'); o.styles.string_img = st ? (getComputedStyle(st).backgroundImage.match(/([\w-]+)\.webp/) || [])[1] || null : null;
  o.styles.tf_border = tf ? getComputedStyle(tf).borderTopWidth : null;
  o.styles.tag_font = tag ? [getComputedStyle(tag).fontSize, getComputedStyle(tag).fontWeight, getComputedStyle(tag).color].join('|') : null;
  o.styles.rnd_font = rnd ? [getComputedStyle(rnd).fontSize, getComputedStyle(rnd).fontWeight, getComputedStyle(rnd).color].join('|') : null;
  o.styles.rnd_size = rnd ? Math.round(rnd.getBoundingClientRect().width) + 'x' + Math.round(rnd.getBoundingClientRect().height) : null;
  return o; }"""

GAME_JS = r"""() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); if (!r.width && !r.height) return null; return {l: r.left, t: r.top, r: r.right, b: r.bottom, cx: (r.left + r.right) / 2}; };
  const o = {rects: {}, fam: {}, foes: [], styles: {}}, q = s => document.querySelector(s);
  const cv = document.getElementById('battle-canvas').getBoundingClientRect(), k = cv.width / 576;
  o.rects.turns = R(q('#b3-turns')); o.rects.now = R(q('#b3-turns .tf.now')); o.rects.ghost = R(q('#b3-turns .tf.ghost')); o.rects.tools = R(q('#b3-tools'));
  [...document.querySelectorAll('#b3-tools .tb')].filter(e => !e.hidden).forEach((e, i) => { o.rects['tool' + i] = R(e); });
  for (const u of B3.F.party) { const a = B3P.at[u.key]; if (a) o.fam[u.id] = {cx: cv.left + a.cx * k, t: cv.top + (a.top == null ? a.base - a.h : a.top) * k, b: cv.top + a.base * k, l: cv.left + a.cx * k, r: cv.left + a.cx * k}; }
  for (const f of B3.F.foes) { const L = B3P.foe[f.key]; if (!L) continue; const bx = b3FoeBox(f.key); o.foes.push({l: cv.left + (bx.x - bx.w / 2) * k, r: cv.left + (bx.x + bx.w / 2) * k, b: cv.top + bx.y * k, t: cv.top + (bx.y - bx.h) * k, cx: cv.left + bx.x * k}); }
  const bi = e => { if (!e) return null; const v = getComputedStyle(e).borderImageSource || ''; const m = v.match(/([\w-]+)\.webp/); return m ? m[1] : null; };
  const rnd = q('#b3-turns .rnd'), tf = q('#b3-turns .tf'), tag = q('#b3-tools .tgf b');
  o.styles.scroll_img = bi(q('#b3-turns .fr')); o.styles.tag_img = bi(q('#b3-tools .tgf .fr'));
  const st = q('#b3-tools .tb .str'); o.styles.string_img = st ? (getComputedStyle(st).backgroundImage.match(/([\w-]+)\.webp/) || [])[1] || null : null;
  o.styles.tf_border = tf ? getComputedStyle(tf).borderTopWidth : null;
  o.styles.tag_font = tag ? [getComputedStyle(tag).fontSize, getComputedStyle(tag).fontWeight, getComputedStyle(tag).color].join('|') : null;
  o.styles.rnd_font = rnd ? [getComputedStyle(rnd).fontSize, getComputedStyle(rnd).fontWeight, getComputedStyle(rnd).color].join('|') : null;
  o.styles.rnd_size = rnd ? Math.round(rnd.getBoundingClientRect().width) + 'x' + Math.round(rnd.getBoundingClientRect().height) : null;
  return o; }"""

OPEN_FIGHT = """([i,rot]) => { localStorage.setItem('aot-b3-details','off'); b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true;
  if(!!layout.rotated!==rot) toggleLayout(); b3Lab(i,{seed:%d}); }""" % SEED
FIVE_FIGHT = """() => { B3_FORMATIONS.__five={id:'__five',ch:1,vp:0,foes:[{id:'mudling',row:'front'},{id:'grump',row:'front'},{id:'toad',row:'front'},{id:'skeeter',row:'back'},{id:'log',row:'back'}]};
  B3_LAB.push({id:'__five',name:'TEST FIVE',sub:'',party:['grace','tom','rose','deedee'],level:2,formation:'__five',bg:'pond'}); return B3_LAB.length-1; }"""

PARTY_FIGHT = """([id,party]) => { B3_LAB.push({id:'__p_'+id,name:'TEST '+id,sub:'',party:party,level:2,formation:'bigone',bg:'pond'}); return B3_LAB.length-1; }"""

def wait_cmd(pg, t=40000):
    pg.wait_for_function("()=>window.__LE.battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=t)

def play_to(pg, who):
    """Use the highlighted move (the Basic opens highlighted) until it is `who`'s turn."""
    for _ in range(8):
        if pg.evaluate("()=>B3.actor&&B3.actor.id") == who: return True
        pg.evaluate("()=>{ b3Use(); }"); pg.wait_for_timeout(300)
        try: wait_cmd(pg, 60000)
        except Exception: return False
        pg.wait_for_timeout(250)
    return pg.evaluate("()=>B3.actor&&B3.actor.id") == who

def open_game(pg, state, rot=False):
    pg.evaluate("()=>{ window.__slow=0; }")
    if state == 'five':
        idx = pg.evaluate(FIVE_FIGHT)
    elif state in PARTY_STATES:
        idx = pg.evaluate(PARTY_FIGHT, [state, PARTY_STATES[state]])
    else:
        idx = 5
    pg.evaluate(OPEN_FIGHT, [idx, rot]); wait_cmd(pg); pg.wait_for_timeout(500)
    if state == 'tom' and not play_to(pg, 'tom'): fail('game state tom: could not reach Tom\'s turn')
    pg.wait_for_timeout(450)

def open_mock(pg, st):
    cut = {'two': 2, 'one': 1}.get(st)     # the mock has no state for a party of two or of one: take its party of three and cut it down
    pg.goto(f'http://127.0.0.1:{PORT}/battle-story.html?frame=1&bare=1&st={"three" if cut else st}')
    pg.wait_for_function('document.body.classList.contains("ready")', timeout=15000); pg.wait_for_timeout(500)
    if cut:
        pg.evaluate("(n)=>{ const S=window.__STORY.S; S.party=S.party.slice(0,n); window.__STORY.render(); }", cut); pg.wait_for_timeout(300)

# Party states (R23): only where the family stands is compared, the rest of the screen depends on whose turn it is.
PARTY_STATES = {'three': ['grace', 'tom', 'rose'], 'nara': ['tom', 'tnb', 'nara'], 'two': ['grace', 'tom'], 'one': ['grace']}
# R24 (the formations of five monsters, the boss between the columns) is stage 3's (card c-b3port3, plan I3): this stage's gate does not compare the monsters of the five state.
SKIP = {('five', 'foe')}

def compare(state, M, G):
    n = 0
    def edge_row(label, a, b, edges, tag):
        nonlocal n
        n += 1
        if a is None or b is None:
            if (a is None) != (b is None): fail(f'{state} / {label}{tag}: mock {"has" if a else "lacks"} it, game {"has" if b else "lacks"} it')
            return
        bad = [e for e in edges if abs(a[e] - b[e]) > TOL]
        if bad: fail(f'{state} / {label}{tag}: ' + ', '.join(f'{e} mock {a[e]:.1f} game {b[e]:.1f}' for e in bad) + f' (more than {TOL} px)')
    for stg, label, key, edges in ROWS:
        if stg > STAGE: continue
        if state in PARTY_STATES and key != 'fam': continue
        if (state, key) in SKIP: print(f'skipped: {state} / {label}: R24 is stage 3 (c-b3port3)'); continue
        if key == 'fam':
            for pid in M['fam']: edge_row(label, M['fam'].get(pid), G['fam'].get(pid), edges, f' [{pid}]')
        elif key == 'foe':
            ms = M['foes']; gs = G['foes']   # both in the order of the fight's list: Front row first, then Back
            if len(ms) != len(gs): fail(f'{state} / {label}: mock draws {len(ms)} monsters, game {len(gs)}'); continue
            for i, (a, b) in enumerate(zip(ms, gs)): edge_row(label, a, b, edges, f' [{i}]')
        elif key in ('now', 'ghost'):
            edge_row(label, M['rects'].get(key), G['rects'].get(key), edges, '')
        else:
            edge_row(label, M['rects'].get(key), G['rects'].get(key), edges, '')
    for stg, label, key in STYLES:
        if stg > STAGE: continue
        if state in PARTY_STATES: continue
        a, b = M['styles'].get(key), G['styles'].get(key)
        if a is None or b is None:
            if key in ('rnd_font', 'rnd_size'): continue   # the ribbon shows only where a round starts: the two pages may differ in whether one is on screen
            fail(f'{state} / style {label}: mock {a} game {b}'); continue
        if a != b: fail(f'{state} / style {label}: mock {a} game {b}')
    return n

# ---------------- the hooks: __LE.b3Set sets a member's Pep, the highlighted move and the aim ----------------
def check_hooks(pg):
    r = pg.evaluate("""() => { const o={}; o.has=typeof window.__LE.b3Set==='function';
      window.__LE.b3Set({pep:{grace:2}}); const g=B3.F.party.find(u=>u.id==='grace'); o.pep=g.pep; o.meter=(document.querySelector('#b3-pepm b')||{}).textContent||'';
      o.n=B3.deck.length; const i=Math.min(2,o.n-1); window.__LE.b3Set({move:i}); o.sel=B3.sel; o.want=i;
      const opts=(B3.deck[B3.sel]||{}).opts||[]; o.aimOpts=opts.map(x=>x.key); if(opts.length>1) { window.__LE.b3Set({aim:opts[opts.length-1].key}); o.aim=B3.aimK; o.aimWant=opts[opts.length-1].key; }
      window.__LE.b3Set({pep:{grace:4}}); o.back=g.pep; return o; }""")
    ok(r['has'], 'hooks: __LE.b3Set exists')
    ok(r['pep'] == 2, f'hooks: b3Set sets Pep (got {r["pep"]})')
    ok(r['sel'] == r['want'], f'hooks: b3Set highlights the move asked for (got {r["sel"]}, wanted {r["want"]})')
    if 'aim' in r: ok(r['aim'] == r['aimWant'], f'hooks: b3Set sets the aim (got {r["aim"]})')
    ok(r['back'] == 4, 'hooks: b3Set can put Pep back')

# ---------------- R16: the Round ribbon shows only when the highlighted move's landing spot is in the next round ----------------
R16_JS = """() => { const P=B3.pvNow&&B3.pvNow.P; if(!B3.actor||!P||!P.bar||!P.bar.length) return null;
  const ent=[{k:B3.actor.key,div:0}].concat(P.bar); let gi=-1; for(let i=1;i<ent.length;i++) if(ent[i].k===B3.actor.key) { gi=i; break; }
  const rnd=[...document.querySelectorAll('#b3-turns .rnd')].map(e=>e.textContent.replace('Round','').trim()); const ghost=document.querySelectorAll('#b3-turns .tf.ghost').length;
  let between=[]; if(gi>0) for(let j=1;j<=gi;j++) if(ent[j].div) between.push(String(ent[j].div));
  return {gi,between,rnd,ghost,mode:B3SB.g&&B3SB.g.mode,sel:B3.sel,who:B3.actor.id}; }"""
def check_r16(pg):
    seen = {'with': 0, 'without': 0}
    for turn in range(5):
        n = pg.evaluate("()=>B3.deck.length")
        for i in range(n):
            pg.evaluate("(i)=>window.__LE.b3Set({move:i})", i); pg.wait_for_timeout(60)
            r = pg.evaluate(R16_JS)
            if not r or r['gi'] < 1 or r['mode'] != 'wide': continue
            if r['between']:
                seen['with'] += 1
                ok(r['ghost'] == 1, f'R16 {r["who"]} move {i}: the landing face is not shown')
                ok(len(r['rnd']) >= 1 and r['rnd'][0] == r['between'][0], f'R16 {r["who"]} move {i}: the landing is in round {r["between"][0]} but the bar shows the ribbon {r["rnd"]}')
            else:
                seen['without'] += 1
                ok(r['rnd'] == [], f'R16 {r["who"]} move {i}: the landing is in this round but the bar shows the ribbon {r["rnd"]}')
        if seen['with'] and seen['without'] and turn >= 1: break
        pg.evaluate("()=>{ window.__LE.b3Set({move:0}); b3Use(); }"); pg.wait_for_timeout(300)
        try: wait_cmd(pg, 60000)
        except Exception: break
        pg.wait_for_timeout(300)
    ok(seen['with'] > 0, 'R16: no highlighted move landed in the next round during the check, so the ribbon case was not exercised')
    ok(seen['without'] > 0, 'R16: no highlighted move landed in this round during the check, so the no-ribbon case was not exercised')
    return seen

# ---------------- the other sizes: the frame is on the screen, covers it, and overlaps nothing it should not ----------------
SIZES = [('desktop', 1440, 900, False), ('fold-up', 466, 657, False), ('fold-side', 678, 445, False), ('ip-up', 393, 852, False), ('ip-side', 852, 393, False), ('ip-rotated', 393, 852, True)]
SIZE_JS = r"""() => { const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); if (!r.width && !r.height) return null; return {l: r.left, t: r.top, r: r.right, b: r.bottom}; };
  const o = {errs: [], mode: B3SB.g && B3SB.g.mode}, q = s => document.querySelector(s);
  o.battle = R(q('#battle')); o.cv = R(q('#battle-canvas')); o.turns = R(q('#b3-turns')); o.tools = R(q('#b3-tools')); o.side = R(q('#b3-side')); o.tray = R(q('#b3-tray'));
  o.faces = [...document.querySelectorAll('#b3-turns .tf')].map(R); o.tags = [...document.querySelectorAll('#b3-tools .tb')].filter(e => !e.hidden).map(R);
  const bx = document.getElementById('battle'); o.bw = bx.clientWidth; o.bh = bx.clientHeight;   // the battle's own box (a rotated stage is measured before the turn)
  o.fam = B3.F.party.map(u => { const a = B3P.at[u.key], c = B3SB.cv; return a && c ? {id: u.id, cx: c.left + a.cx * c.k, b: c.top + a.base * c.k} : null; }).filter(Boolean);
  return o; }"""
def hit(a, b, m=1): return a and b and a['l'] < b['r'] - m and b['l'] < a['r'] - m and a['t'] < b['b'] - m and b['t'] < a['b'] - m
def inside(a, B, m=1.5): return a is None or (a['l'] >= B['l'] - m and a['t'] >= B['t'] - m and a['r'] <= B['r'] + m and a['b'] <= B['b'] + m)
def check_size(br, name, w, h, rot):
    ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    for idx in (5, 0):
        pg.evaluate(OPEN_FIGHT, [idx, rot]); wait_cmd(pg); pg.wait_for_timeout(500)
        o = pg.evaluate(SIZE_JS); tag = f'{name} {w}x{h}{" rotated" if rot else ""} fight {idx} ({o["mode"]})'
        B = o['battle']
        ok(inside(o['turns'], B), f'{tag}: the turn bar leaves the screen {o["turns"]} in {B}')
        ok(inside(o['tools'], B), f'{tag}: the tools leave the screen {o["tools"]} in {B}')
        ok(not hit(o['turns'], o['tools'], 2), f'{tag}: the turn bar and the tools overlap')
        for t in o['tags']: ok(inside(t, B), f'{tag}: a tool tag leaves the screen {t}')
        ok(not hit(o['side'], o['tools'], 2), f'{tag}: the list and the tools overlap')
        for t in o['tags']: ok(not hit(o['side'], t, 1), f'{tag}: a tool tag sits on the list {t}')
        ok(not hit(o['side'], o['turns'], 2), f'{tag}: the list covers the turn bar')
        ok(not hit(o['tray'], o['turns'], 2), f'{tag}: the tray covers the turn bar')
        if o['mode'] == 'wide':
            c = o['cv']; ok(c['l'] <= B['l'] + 1.5 and c['t'] <= B['t'] + 1.5 and c['r'] >= B['r'] - 1.5 and c['b'] >= B['b'] - 1.5, f'{tag}: the canvas does not fill the battle screen {c} in {B}')
            ok(abs(c['b'] - B['b']) <= 1.5, f'{tag}: the canvas is not pinned to the bottom ({c["b"]} vs {B["b"]})')
            ok(inside(o['side'], B), f'{tag}: the list leaves the screen {o["side"]}'); ok(inside(o['tray'], B), f'{tag}: the tray leaves the screen {o["tray"]}')
            ok(not hit(o['side'], o['tray'], 2), f'{tag}: the list and the tray overlap')
            ok(not hit(o['side'], o['turns'], 2), f'{tag}: the list covers the turn bar')
            ok(not hit(o['tray'], o['tools'], 2), f'{tag}: the tray and the tools overlap')
            for m in o['fam']: ok(0 < m['cx'] < o['bw'] and m['b'] <= o['bh'] + 1, f'{tag}: {m["id"]} stands off the screen (x {m["cx"]:.0f} of {o["bw"]}, feet {m["b"]:.0f} of {o["bh"]})')
        else:
            ok(o['cv']['r'] - o['cv']['l'] > 0, f'{tag}: no canvas')
        for f in o['faces']: ok(inside(f, B, 2), f'{tag}: a face of the turn bar leaves the screen {f}')
    ok(not errs, f'{name}: page errors {errs[:2]}')
    if rot: pg.evaluate("()=>{ if(layout.rotated) toggleLayout(); }")
    ctx.close()

def main():
    rows = 0
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        mk = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); mp = mk.new_page(); gm = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); gp = gm.new_page()
        errs = []; gp.on('pageerror', lambda e: errs.append(str(e))); mp.on('pageerror', lambda e: errs.append('mock ' + str(e)))
        gp.goto(f'http://127.0.0.1:{PORT}/index.html'); gp.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
        shots = {}
        for state in ('start', 'tom', 'five', 'three', 'nara', 'two', 'one'):
            open_mock(mp, state); open_game(gp, state)
            M = mp.evaluate(MOCK_JS); G = gp.evaluate(GAME_JS)
            rows += compare(state, M, G)
            if state == 'start':
                # the Round ribbon: the mock shows one only where the highlighted move lands in the next round (state aim_one), so its look is read from there
                open_mock(mp, 'aim_one'); MR = mp.evaluate(MOCK_JS)
                for k in ('rnd_font', 'rnd_size'):
                    ok(MR['styles'][k] and G['styles'][k] == MR['styles'][k], f'ribbon {k}: mock {MR["styles"][k]} game {G["styles"][k]}')
                open_mock(mp, 'start')
                check_hooks(gp)
                open_game(gp, 'start')
                seen = check_r16(gp); print('R16 cases checked: with ribbon', seen['with'], 'without', seen['without'])
            if PICTURE and state in ('start', 'tom', 'five', 'three'):
                mp.screenshot(path=f'/tmp/b3port-{state}-mock.png'); gp.screenshot(path=f'/tmp/b3port-{state}-game.png'); shots[state] = 1
        ok(not errs, f'page errors: {errs[:3]}')
        if PICTURE:
            from PIL import Image
            out = Image.new('RGB', (W0 * 2, H0 * len(shots)))
            for i, s in enumerate(shots):
                out.paste(Image.open(f'/tmp/b3port-{s}-mock.png').convert('RGB'), (0, i * H0)); out.paste(Image.open(f'/tmp/b3port-{s}-game.png').convert('RGB'), (W0, i * H0))
            d = os.path.join(ROOT, 'claude', 'battleux-mock2', 'port'); os.makedirs(d, exist_ok=True)
            out.save(os.path.join(d, f'stage{STAGE}.jpg'), quality=82); print('picture', os.path.join(d, f'stage{STAGE}.jpg'))
        gm.close(); mk.close()
        if not QUICK:
            for name, w, h, rot in SIZES:
                print('size', name, w, h, 'rotated' if rot else ''); check_size(br, name, w, h, rot)
        br.close()
    print(f'{rows} rows compared at {W0} x {H0}')
    if fails: print(f'{len(fails)} FAILED'); sys.exit(1)
    print('ALL PASS')

if __name__ == '__main__': main()
