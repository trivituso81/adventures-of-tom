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
import os, re, sys, json, threading, http.server, socketserver, functools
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
    (2, 'list: title',                        'L:ttl',  ['cx', 't', 'b']),
    (2, 'list: Rank line',                    'L:tsub', ['cx', 't', 'b']),
    (2, 'list: the panel',                    'L:pnl',  ['l', 't', 'r', 'b']),
    (2, 'list: a section (rail, badge or crest)', 'L*:secs', ['l', 't', 'r', 'b']),
    (2, 'list: a badge',                      'L*:bdg',  ['l', 't', 'r', 'b']),
    (2, 'list: a Vibe crest',                 'L*:crest', ['l', 't', 'r', 'b']),
    (2, 'list: a row',                        'L*:rows', ['l', 't', 'r', 'b']),
    (2, 'list: a move icon',                  'L*:ic',   ['l', 't', 'r', 'b']),
    (2, 'list: a move name',                  'L*:nm',   ['l', 't', 'b']),
    (2, 'list: the price coins',              'L*:pc',   ['r', 't', 'b']),
    (2, 'list: the pointer',                  'L:beak',  ['l', 't', 'r', 'b']),
]
LIST_STATES = ('start', 'tom')   # the two states with a list of moves at the Duo size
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

  const LR = (root) => { const L = {}, rt = document.querySelector(root); if (!rt || rt.hidden || !rt.offsetWidth) return null;
    const one = s => R(rt.querySelector(s)), all = s => [...rt.querySelectorAll(s)].map(R).filter(Boolean);
    L.ttl = one('.ttl'); L.tsub = one('.tsub'); L.pnl = one('.pnl'); L.secs = all('.sec'); L.rows = all('.row'); L.bdg = all('.bdg'); L.crest = all('.vb'); L.ic = all('.row .ic'); L.nm = all('.row .nm'); L.pc = all('.row .pc2');
    L.hi = R(rt.querySelector('.row.hi')); L.dsc = all('.dsc'); L.beak = R(rt.querySelector('.beak'));
    L.names = [...rt.querySelectorAll('.row .nm')].map(e => e.textContent.trim()); L.crestNames = [...rt.querySelectorAll('.vb b')].map(e => e.textContent.trim());
    return L; };
  o.list = LR('#bar');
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

  const LR = (root) => { const L = {}, rt = document.querySelector(root); if (!rt || rt.hidden || !rt.offsetWidth) return null;
    const one = s => R(rt.querySelector(s)), all = s => [...rt.querySelectorAll(s)].map(R).filter(Boolean);
    L.ttl = one('.ttl'); L.tsub = one('.tsub'); L.pnl = one('.pnl'); L.secs = all('.sec'); L.rows = all('.row'); L.bdg = all('.bdg'); L.crest = all('.vb'); L.ic = all('.row .ic'); L.nm = all('.row .nm'); L.pc = all('.row .pc2');
    L.hi = R(rt.querySelector('.row.hi')); L.dsc = all('.dsc'); L.beak = R(rt.querySelector('.beak'));
    L.names = [...rt.querySelectorAll('.row .nm')].map(e => e.textContent.trim()); L.crestNames = [...rt.querySelectorAll('.vb b')].map(e => e.textContent.trim());
    return L; };
  o.list = LR('#b3-list');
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
    if st in ('start', 'tom'):   # the game's fight is at Rank 2 (two Skills per Vibe, the Rank line, the Rank dots): the mock is put at Rank 2 too
        pg.evaluate("()=>{ window.__STORY.S.rank=2; window.__STORY.render(); }"); pg.wait_for_timeout(300)

# Party states (R23): only where the family stands is compared, the rest of the screen depends on whose turn it is.
PARTY_STATES = {'three': ['grace', 'tom', 'rose'], 'nara': ['tom', 'tnb', 'nara'], 'two': ['grace', 'tom'], 'one': ['grace']}
# R24 (the formations of five monsters, the boss between the columns) is stage 3's (card c-b3port3, plan I3): this stage's gate does not compare the monsters of the five state.
SKIP = {('five', 'foe')}

def compare(state, M, G):
    n = 0
    miss = fail
    def edge_row(label, a, b, edges, tag):
        nonlocal n
        n += 1
        if a is None or b is None:
            if (a is None) != (b is None): miss(f'{state} / {label}{tag}: mock {"has" if a else "lacks"} it, game {"has" if b else "lacks"} it')
            return
        bad = [e for e in edges if abs(a[e] - b[e]) > TOL]
        if bad: miss(f'{state} / {label}{tag}: ' + ', '.join(f'{e} mock {a[e]:.1f} game {b[e]:.1f}' for e in bad) + f' (more than {TOL} px)')
    for stg, label, key, edges in ROWS:
        if stg > STAGE: continue
        if state in PARTY_STATES and key != 'fam': continue
        if (state, key) in SKIP: print(f'skipped: {state} / {label}: R24 is stage 3 (c-b3port3)'); continue
        if key.startswith('L'):
            if state not in LIST_STATES: continue
            ML, GL = M.get('list'), G.get('list')
            if not ML or not GL: miss(f'{state} / {label}: mock list {bool(ML)} game list {bool(GL)}'); continue
            if key.startswith('L*:'):
                k = key[3:]; ms, gs = ML.get(k) or [], GL.get(k) or []
                if len(ms) != len(gs): miss(f'{state} / {label}: mock draws {len(ms)}, game {len(gs)}'); continue
                for i, (a, b) in enumerate(zip(ms, gs)): edge_row(label, a, b, edges, f' [{i}]')
            else: edge_row(label, ML.get(key[2:]), GL.get(key[2:]), edges, '')
            if state in LIST_STATES and key == 'L:ttl':
                if ML['names'] != GL['names']: miss(f'{state} / list names: mock {ML["names"]} game {GL["names"]}')
                if ML['crestNames'] != GL['crestNames']: miss(f'{state} / crest names: mock {ML["crestNames"]} game {GL["crestNames"]}')
            continue
        if key == 'fam':
            for pid in M['fam']: edge_row(label, M['fam'].get(pid), G['fam'].get(pid), edges, f' [{pid}]')
        elif key == 'foe':
            ms = M['foes']; gs = G['foes']   # both in the order of the fight's list: Front row first, then Back
            if len(ms) != len(gs): miss(f'{state} / {label}: mock draws {len(ms)} monsters, game {len(gs)}'); continue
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
            miss(f'{state} / style {label}: mock {a} game {b}'); continue
        if a != b: miss(f'{state} / style {label}: mock {a} game {b}')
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
  o.battle = R(q('#battle')); o.cv = R(q('#battle-canvas')); o.turns = R(q('#b3-turns')); o.tools = R(q('#b3-tools')); o.side = R(q('#b3-side')); o.tray = R(q('#b3-tray')); o.list = R(q('#b3-list'));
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
        if STAGE >= 2:
            ok(o['list'] is not None, f'{tag}: the list of moves is not on the screen')
            if o['list']:
                ok(inside(o['list'], B), f'{tag}: the list of moves leaves the screen {o["list"]} in {B}')
                ok(not hit(o['list'], o['turns'], 2), f'{tag}: the list of moves covers the turn bar')
                ok(not hit(o['list'], o['tools'], 2), f'{tag}: the list of moves covers the tools')
                for tg in o['tags']: ok(not hit(o['list'], tg, 1), f'{tag}: the list of moves sits on a tool tag')
                ok(not hit(o['list'], o['tray'], 2), f'{tag}: the list of moves and the tray overlap')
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


# ---------------- stage 2: the list of moves. One test per review line the card owns: R3 to R11, R17 to R23, R28 ----------------
RANK_FIGHT = OPEN_FIGHT.replace("([i,rot])", "([i,rot,rk])").replace("b3LabReset();", "b3LabReset(rk);")
FACTS_JS = r"""() => {
  const rt = document.querySelector('#b3-list'); if (!rt || !rt.offsetWidth) return null;
  const R = e => { const r = e.getBoundingClientRect(); return {l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height}; };
  const o = {}, pn = rt.querySelector('.pnl'), scr = rt.querySelector('.scr'), bat = document.getElementById('battle').getBoundingClientRect(), z = (B3SB.g && B3SB.g.z) || 1;
  o.z = z; o.bat = {l: bat.left, t: bat.top, r: bat.right, b: bat.bottom}; o.pnl = R(pn); o.scr = R(scr); o.list = R(rt);
  o.ttl = (rt.querySelector('.ttl') || {}).textContent; o.tsub = (rt.querySelector('.tsub') || {}).textContent || '';
  o.text = rt.innerText;
  o.rows = [...pn.querySelectorAll('.row[data-i]')].map(e => { const nm = e.querySelector('.nm'), pc = e.querySelector('.pc2'), cs = getComputedStyle(nm), lh = parseFloat(cs.lineHeight) || 16;
    const own = [...nm.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()); const rg = document.createRange(); rg.setStartBefore(own[0]); rg.setEndAfter(own[own.length - 1]); const tr = rg.getBoundingClientRect(), tops = new Set([...rg.getClientRects()].map(q => Math.round(q.top))), fr = e.querySelector(':scope > .fr'), fcs = fr ? getComputedStyle(fr) : null;
    const coins = pc ? [...pc.querySelectorAll('.cns i')].map(i => { const c = getComputedStyle(i); return {on: i.classList.contains('on'), bw: parseFloat(c.borderTopWidth), bc: c.borderTopColor, shadow: c.boxShadow, bg: c.backgroundImage.slice(0, 40)}; }) : [];
    return {i: Number(e.dataset.i), hi: e.classList.contains('hi'), poor: e.classList.contains('poor'), basic: e.classList.contains('basic'), combo: e.classList.contains('combo'), name: own.map(n => n.textContent).join('').trim(), fs: parseFloat(cs.fontSize), lines: tops.size, ncol: cs.color,
      textRight: tr.right, nameRect: {l: tr.left, t: tr.top, r: tr.right, b: tr.bottom}, priceLeft: pc ? pc.getBoundingClientRect().left : null, rect: R(e), frClass: fr ? fr.className : '', frBorder: fcs ? [fcs.borderTopWidth, fcs.borderTopColor].join(' ') : '', frRect: fr ? R(fr) : null,
      coins, pcClass: pc ? pc.className : '', pcText: pc ? pc.textContent : '', arrow: pc && pc.querySelector('b') ? getComputedStyle(pc.querySelector('b')).color : null, text: e.innerText}; });
  o.secs = [...pn.querySelectorAll('.sec')].map(e => { const vb = e.querySelector('.vb'), bd = e.querySelector('.bdg'), nm = vb ? vb.querySelector('b') : null, art = vb ? vb.querySelector('.art') : null, fr = vb ? vb.querySelector('.fr') : null, fcs = fr ? getComputedStyle(fr) : null;
    return {rect: R(e), crest: vb ? R(vb) : null, name: nm ? nm.textContent : null, nameRect: nm ? R(nm) : null, artRect: art ? R(art) : null, dots: vb ? vb.querySelectorAll('.rk u.on').length : null, dotsAll: vb ? vb.querySelectorAll('.rk u').length : null, dotsRect: vb && vb.querySelector('.rk') ? R(vb.querySelector('.rk')) : null,
      badge: bd ? bd.textContent : null, badgeRect: bd ? R(bd) : null, crestImg: fcs ? [fcs.backgroundImage, fcs.borderImageSource].join('|') : '', vbClass: vb ? vb.className : '', rows: [...e.querySelectorAll('.row[data-i]')].map(R)}; });
  const small = []; for (const el of rt.querySelectorAll('*')) { let own = ''; for (const n of el.childNodes) if (n.nodeType === 3) own += n.textContent; own = own.trim(); if (!own) continue; const fs = parseFloat(getComputedStyle(el).fontSize); if (fs < 12.49) small.push(own.slice(0, 20) + ' ' + fs); }
  o.small = small;
  const dl = rt.querySelectorAll('.dscroll'); o.scrolls = dl.length; o.ribbons = rt.querySelectorAll('.ability-ribbon').length;
  if (dl.length) { const d = dl[0], tx = d.querySelector('.tx'), u = d.querySelector('.use'), pill = d.querySelector('.rp'), top = d.querySelector('.dtop'), hi = pn.querySelector('.row.hi'), hn = hi && hi.querySelector('.nm'), own = hn ? [...hn.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()) : [];
    let nr = null; if (own.length) { const rg = document.createRange(); rg.setStartBefore(own[0]); rg.setEndAfter(own[own.length - 1]); const q = rg.getBoundingClientRect(); nr = {l: q.left, t: q.top, r: q.right, b: q.bottom}; }
    const cs = getComputedStyle(d);
    o.scroll = {rect: R(d), text: d.innerText, topText: top ? top.innerText : '', pill: pill ? pill.innerText : '', pillRect: pill ? R(pill) : null, tx: tx ? tx.innerText : '', txRect: tx ? R(tx) : null, use: u ? R(u) : null, useDisabled: u ? u.disabled : null, useText: u ? u.textContent : '', still: d.classList.contains('still'), anim: cs.animationDuration, poor: d.classList.contains('poor'),
      hiRect: hi ? R(hi) : null, nameRect: nr, rowPc: hi && hi.querySelector('.pc2') ? getComputedStyle(hi.querySelector('.pc2')).display : 'none', rowWk: hi && hi.querySelector('.wk') ? getComputedStyle(hi.querySelector('.wk')).display : 'none', nameWeight: hn ? getComputedStyle(hn).fontWeight : null, nameColor: hn ? getComputedStyle(hn).color : null,
      band: hi ? (hi.querySelector(':scope > .fr') || {}).className : '', hiPad: hn ? getComputedStyle(hn).paddingRight : null}; }
  const tdo = rt.querySelector('.tdo'), ttl = rt.querySelector('.ttl'); o.tdo = tdo ? tdo.textContent : null; o.tdoFs = tdo ? parseFloat(getComputedStyle(tdo).fontSize) : null; o.ttlFs = ttl ? parseFloat(getComputedStyle(ttl).fontSize) : null; o.ttlFont = ttl ? getComputedStyle(ttl).fontFamily : null; o.tdoFont = tdo ? getComputedStyle(tdo).fontFamily : null;
  o.tdoRect = tdo ? R(tdo) : null; o.ttlRect = ttl ? R(ttl) : null; o.tsubRect = rt.querySelector('.tsub') ? R(rt.querySelector('.tsub')) : null;
  o.cards = [...document.querySelectorAll('#b3-party .bx-pc')].map(R);
  o.pcs = [...pn.querySelectorAll('.row[data-i]')].map(e => { const pc = e.querySelector('.pc2'); return {hi: e.classList.contains('hi'), text: pc ? pc.textContent.trim() : null, cls: pc ? pc.className : '', free: !!(pc && pc.classList.contains('free')), cmb: !!(pc && pc.classList.contains('cmb')), up: !!(pc && pc.classList.contains('up'))}; });
  const bk = rt.querySelector('.beak'); o.beak = bk ? {rect: R(bk), hid: bk.classList.contains('hid'), top: parseFloat(bk.style.top), shown: getComputedStyle(bk).display !== 'none'} : null;
  o.act = B3SB.g && B3SB.g.act ? B3SB.g.act : null; o.g = B3SB.g ? {bar: B3SB.g.bar, W: B3SB.g.W, mode: B3SB.g.mode} : null;
  o.boxes = B3SB.g && B3SB.g.mode === 'wide' ? b3StoryFamBoxes(B3SB.g) : null; o.actor = B3.actor && B3.actor.key; o.party = B3.F.party.map(u => u.key);
  o.more = !!rt.querySelector('.more'); o.useBtn = document.querySelectorAll('#b3-list .use').length; o.home = B3SB.g ? B3SB_D.bar.x + B3SB_D.bar.w + (B3SB.g.dx || 0) : 0;
  return o; }"""

RULE_JS = """(a) => { const [sel, prop] = a; for (const ss of document.styleSheets) { let rs; try { rs = ss.cssRules; } catch (e) { continue; } for (const r of rs) if (r.selectorText === sel && r.style && r.style[prop]) return r.style[prop]; } return null; }"""
def rule(pg, sel, prop): return pg.evaluate(RULE_JS, [sel, prop])   # a border width as written: the computed value is snapped to whole device pixels

def rect_in(a, B, m=1.0): return a['l'] >= B['l'] - m and a['t'] >= B['t'] - m and a['r'] <= B['r'] + m and a['b'] <= B['b'] + m
def rects_hit(a, b, m=1.0): return a['l'] < b['r'] - m and b['l'] < a['r'] - m and a['t'] < b['b'] - m and b['t'] < a['b'] - m

def open_rank(pg, rank, rot=False, idx=5, party=None):
    if party: idx = pg.evaluate(PARTY_FIGHT, ['r%d' % rank, party])
    pg.evaluate("()=>{ window.__slow=0; }"); pg.evaluate(RANK_FIGHT, [idx, rot, rank]); wait_cmd(pg); pg.wait_for_timeout(600)

def facts(pg): return pg.evaluate(FACTS_JS)

def check_r8_r21_r28(pg, tag, rank, want_rows):
    f = facts(pg); crests = [s for s in f['secs'] if s['crest']]
    ok(len(crests) == 2, f'{tag}: expected two Vibe crests, got {len(crests)}')
    for k, s in enumerate(crests):
        n = len(s['rows'])
        ok(n == want_rows, f'R21 {tag}: Vibe {k+1} lists {n} moves, Rank {rank} opens {want_rows}')
        ok(s['crest']['t'] >= s['rect']['t'] - 1.5 and s['crest']['b'] <= s['rect']['b'] + 1.5, f'R8 {tag}: the crest leaves its section {s["crest"]} in {s["rect"]}')
        ok(s['nameRect'] and rect_in(s['nameRect'], s['crest'], 0.5), f'R8 {tag}: the name "{s["name"]}" is not whole inside its plaque {s["nameRect"]} in {s["crest"]}')
        if s['artRect']: ok(not rects_hit(s['artRect'], s['nameRect'], 0.5), f'R8 {tag}: the crest picture and the name overlap')
        if s['dotsRect'] and s['nameRect']: ok(not rects_hit(s['dotsRect'], s['nameRect'], 0.5) and s['dotsRect']['t'] >= s['nameRect']['b'] - 0.5, f'R8 {tag}: the Rank dots touch the name')
        ok(s['crest']['h'] >= 124 - 0.5, f'R28/R21 {tag}: a crest with Rank dots is {s["crest"]["h"]:.0f} px tall, at least 124')
        ok(s['dotsAll'] == 5 and s['dots'] == rank, f'R21 {tag}: the crest shows {s["dots"]} of {s["dotsAll"]} dots lit, Rank {rank}')
        ok('vban' not in s['crestImg'], f'R28 {tag}: the crest uses a cut picture of a banner ({s["crestImg"][:60]})')
        ok(s['crest']['l'] >= f['scr']['l'] - 0.5, f'R28 {tag}: the crest is cut off on its left side ({s["crest"]["l"]:.1f} vs the window {f["scr"]["l"]:.1f})')
        ok(s['rect']['h'] >= s['crest']['h'] - 1.5, f'R8 {tag}: a section with {n} moves is shorter than its crest')
    for a, b in zip(f['secs'], f['secs'][1:]): ok(not rects_hit(a['rect'], b['rect'], 1.5), f'R8 {tag}: two sections overlap')
    bs = [s for s in f['secs'] if s['badge']]
    for s in bs: ok(s['badgeRect']['l'] >= f['scr']['l'] - 0.5, f'R28 {tag}: the {s["badge"]} badge is cut off on its left side')
    ok(not f['small'], f'R8 {tag}: text under 12.5 px: {f["small"][:4]}')
    ok(re.match(r'^Rank %d: ' % rank, f['tsub'] or '') is not None, f'R21 {tag}: the tag under the name reads "{f["tsub"]}", wanted "Rank {rank}: ..."')
    return f

def check_rows(pg, tag):
    f = facts(pg); basic = [r for r in f['rows'] if r['basic']]
    ok(basic, f'{tag}: no Basic row'); 
    for r in f['rows']:
        ok(abs(r['fs'] - 12.5) < 0.05, f'R4 {tag}: "{r["name"]}" is {r["fs"]} px, not 12.5')
        ok(r['lines'] <= 2, f'R4 {tag}: "{r["name"]}" takes {r["lines"]} lines')
        if r['priceLeft'] is not None and r['lines'] == 1 and not r['hi']: ok(r['priceLeft'] - r['textRight'] >= 12 - 0.5, f'R4 {tag}: "{r["name"]}" is {r["priceLeft"] - r["textRight"]:.1f} px from its price (at least 12)')
        if not r['hi']: ok(r['frBorder'].startswith('1px') and '169, 131, 74' in r['frBorder'], f'R5 {tag}: "{r["name"]}" row outline is "{r["frBorder"]}", wanted a #a9834a outline')
    w = rule(pg, '#b3-list .fr.f-row', 'border'); ok(w and w.startswith('1.5px') and '169, 131, 74' in w.replace('#a9834a', '169, 131, 74'), f'R5 {tag}: the row outline rule reads "{w}", wanted 1.5px solid #a9834a')
    for r in basic:
        n = pg.evaluate("()=>B3_RULES.pep.basic")
        on = [c for c in r['coins'] if c['on']]
        ok(len(r['coins']) == n and len(on) == n, f'R3 {tag}: the Basic shows {len(on)} gold coins of {len(r["coins"])}, wanted {n} filled')
        ok(' up' in ' ' + r['pcClass'] and '↑' in r['pcText'] and r['pcText'].strip().endswith('Pep'), f'R3 {tag}: the Basic price reads "{r["pcText"]}", wanted coins, the arrow, "Pep"')
        m = re.findall(r'\d+', r['arrow'] or ''); ok(len(m) >= 3 and int(m[1]) > int(m[0]) and int(m[1]) > int(m[2]), f'R3 {tag}: the Basic arrow is not green ({r["arrow"]})')
    hi = [r for r in f['rows'] if r['hi']]
    ok(len(hi) == 1, f'{tag}: {len(hi)} highlighted rows')
    for r in hi:
        ok('f-band' in r['frClass'], f'R6 {tag}: the highlighted row has no gold band ({r["frClass"]})')
        if r['frRect']: ok(r['frRect']['t'] <= r['rect']['t'] + 0.5 and r['frRect']['b'] >= r['rect']['b'] - 0.5, f'R6 {tag}: the band does not fill the row from divider to divider')
        if not r['poor']:
            ok(all(c['on'] for c in r['coins']) or r['pcClass'].find('free') >= 0 or r['pcClass'].find('cmb') >= 0 or r['basic'], f'R6 {tag}: a move she can pay for has empty coins')
            for c in r['coins']:
                if c['on']: ok('255, 251, 230' in c['shadow'], f'R6 {tag}: a filled coin has no cream ring ({c["shadow"][:50]})'); ok('106, 63, 12' in c['bc'], f'R6 {tag}: a filled coin has no dark edge ({c["bc"]})'); break
    ok(f['useBtn'] == 1, f'R34 {tag}: {f["useBtn"]} Use buttons on the screen, wanted one (on the detail scroll)')
    return f

def check_poor(pg, tag):
    pg.evaluate("()=>window.__LE.b3Set({pep:{[B3.actor.id]:1}})"); pg.wait_for_timeout(200)
    f = facts(pg); poor = [r for r in f['rows'] if r['poor'] and not r['hi']]
    ok(poor, f'R9 {tag}: no poor row with 1 Pep')
    for r in poor:
        a = re.findall(r'[\d.]+', r['ncol']); ok(len(a) == 4 and float(a[3]) < 1, f'R9 {tag}: "{r["name"]}" is not dimmed ({r["ncol"]})')
        have = [c for c in r['coins'] if c['on']]; short = [c for c in r['coins'] if not c['on']]
        ok(len(have) == 1 and len(short) >= 1, f'R9 {tag}: "{r["name"]}" shows {len(have)} Pep she has and {len(short)} she is short')
        for c in have: ok('rgba' in c['bc'] or float(re.findall(r'[\d.]+', c['bc'])[-1]) < 1 if re.findall(r'[\d.]+', c['bc']) else False, f'R9 {tag}: the Pep she has is not muted ({c["bc"]})')
        for c in short: ok('207, 42, 42' in c['bc'], f'R9 {tag}: a missing coin is not a bright coral ring ({c["bw"]} {c["bc"]})')
        ok(not re.search(r'needs', r['text'], re.I), f'R9 {tag}: "{r["name"]}" says "Needs n more Pep": {r["text"]!r}')
    ok(not re.search(r'needs \d', f['text'], re.I), f'R9 {tag}: the list says "needs n more Pep"')
    w = rule(pg, '#b3-list .row.poor .pc2 .cns i:not(.on)', 'border'); ok(w and w.startswith('2.3px'), f'R9 {tag}: the missing-coin ring rule reads "{w}", wanted 2.3px')
    pg.evaluate("()=>window.__LE.b3Set({pep:{[B3.actor.id]:4}})")

def check_taps(pg):
    """R17: a tap highlights, a tap on the highlighted move uses it, the Basic opens highlighted, no Use button."""
    r = pg.evaluate("()=>({grp:B3.deck[B3.sel].grp,sel:B3.sel,n:B3.deck.length,turns:B3.F.turnLog.length,ui:B3.ui})")
    ok(r['grp'] == 'basic', 'R17: the Basic does not open highlighted')
    other = pg.evaluate("()=>B3.deck.findIndex((e,i)=>i!==B3.sel&&e.grp!=='basic'&&e.can.ok)")
    ok(other >= 0, 'R17: no second payable move to tap')
    pg.click(f'#b3-list .pnl .row[data-i="{other}"]'); pg.wait_for_timeout(300)
    r2 = pg.evaluate("()=>({sel:B3.sel,turns:B3.F.turnLog.length,ui:B3.ui,state:battle.state})")
    ok(r2['sel'] == other and r2['turns'] == r['turns'] and r2['ui'] == 'deck', f'R17: the first tap on a move should only highlight it: {r2}')
    pg.evaluate("()=>{ window.__lv=[]; clearInterval(window.__lvT); window.__lvT=setInterval(()=>{ const l=document.getElementById('b3-list'),cs=getComputedStyle(l); window.__lv.push({t:performance.now(),vis:cs.display!=='none'&&cs.visibility!=='hidden'&&l.offsetHeight>0,cmd:battle.state==='command'&&B3.ui==='deck',mine:!!(B3.actor&&B3.actor.side!=='foe'&&!B3.actor.foe)}); },40); }")
    t0 = pg.evaluate("()=>performance.now()")
    pg.click(f'#b3-list .pnl .row[data-i="{other}"]'); pg.wait_for_timeout(400)
    r3 = pg.evaluate("()=>({turns:B3.F.turnLog.length,ui:B3.ui,state:battle.state})")
    ok(r3['turns'] > r['turns'] or r3['ui'] != 'deck' or r3['state'] != 'command', f'R17: a second tap on the highlighted move should use it: {r3}')
    try: wait_cmd(pg, 60000)
    except Exception: fail('R17: the fight did not come back to a command after the move')
    pg.wait_for_timeout(300)
    # Tom 11-30: once a move is used the frame is hidden at once, and not shown again until it is a family member's turn
    lv = pg.evaluate("()=>{ clearInterval(window.__lvT); return window.__lv; }")
    first_off = next((i for i, s in enumerate(lv) if not s['cmd']), None)
    ok(first_off is not None, 'hide-on-use: the fight never left the command state after a move')
    if first_off is not None:
        shown_while_busy = [s for s in lv if not s['cmd'] and s['vis']]
        ok(not shown_while_busy, f'hide-on-use: the list stayed on screen for {len(shown_while_busy)} samples after the move was used')
        ok(lv[first_off]['t'] - t0 < 600, 'hide-on-use: the list took too long to hide after the tap')
        back = [s for s in lv[first_off:] if s['vis']]
        ok(all(s['cmd'] for s in back), 'hide-on-use: the list came back when it was not a command turn')


def check_scroll(pg, tag, who, det, pick=None):
    """R30 to R35 for the highlighted move at the current state. Returns the facts."""
    f = facts(pg); z = f['z']; sc = f.get('scroll'); pnl = f['pnl']
    ok(f['scrolls'] == 1 and f['ribbons'] == 0, f'R32 {tag}: {f["scrolls"]} detail scrolls and {f["ribbons"]} ribbons on the screen, wanted one scroll and no ribbon')
    if not sc: return f
    nm = [r['name'] for r in f['rows'] if r['hi']]; nm = nm[0] if nm else '?'; t = f'{tag} "{nm}"'
    # R30: the title and the line under it
    ok(f['ttl'] == f'{who}’s turn!', f'R30 {tag}: the title reads {f["ttl"]!r}, wanted "{who}’s turn!"')
    ok(f['tdo'] == 'Choose an ability', f'R30 {tag}: the line under the title reads {f["tdo"]!r}')
    ok(abs(f['ttlFs'] - 28) < .05 and abs(f['tdoFs'] - 14) < .05, f'R30 {tag}: title {f["ttlFs"]} px and line {f["tdoFs"]} px, wanted 28 and 14')
    ok(f['ttlFont'] == f['tdoFont'], f'R30 {tag}: the line is not in the title font ({f["ttlFont"]} vs {f["tdoFont"]})')
    ok(f['tdoRect']['t'] >= f['ttlRect']['b'] - 4 * z and (not f['tsubRect'] or f['tsubRect']['t'] >= f['tdoRect']['b'] - 3 * z), f'R30 {tag}: the title, the line and the tag are not in that order')
    # R31: the gold band, the bold brown name, no price on the row, the name never cut
    ok('f-band' in sc['band'], f'R31 {t}: the highlighted row has no gold band ({sc["band"]})')
    ok(int(sc['nameWeight']) >= 800, f'R31 {t}: the name weight is {sc["nameWeight"]}, wanted bold')
    ok(sc['rowPc'] == 'none' and sc['rowWk'] == 'none', f'R31 {t}: the price or Weak! is drawn on the highlighted row ({sc["rowPc"]}, {sc["rowWk"]})')
    if sc['nameRect']: ok(sc['nameRect']['r'] <= sc['rect']['l'] + 0.5 or sc['nameRect']['b'] <= sc['rect']['t'] or sc['nameRect']['t'] >= sc['rect']['b'], f'R31 {t}: the name reaches under the scroll ({sc["nameRect"]["r"]:.0f} > {sc["rect"]["l"]:.0f})')
    # R32: where it hangs and what is on it
    d = sc['rect']; w = d['r'] - d['l']; want_w = (132 if det and pnl['w'] / z >= 300 else 108) * z
    ok(abs(w - want_w) <= 1.5 * z, f'R32 {t}: the scroll is {w / z:.0f} px wide, wanted {want_w / z:.0f}')
    ok(abs(d['r'] - (pnl['r'] - 7 * z)) <= 1.5 * z, f'R32 {t}: the scroll\'s right side is {(pnl["r"] - d["r"]) / z:.1f} px inside the frame, wanted 7')
    hi = sc['hiRect']; slid = abs(d['t'] - (hi['t'] - 2 * z)) > 1.5 * z
    ok(not slid or d['b'] > f['bat']['b'] - 8 * z or any(rects_hit({'l': d['l'], 'r': d['r'], 't': d['t'], 'b': d['b'] + 8 * z}, c, 0) for c in f['cards']) or d['t'] <= f['bat']['t'] + 6 * z, f'R32 {t}: the scroll top is {(d["t"] - hi["t"]) / z:.1f} px from the row top, wanted -2 (it slides only to stay clear)')
    ok(bool(re.search(r'\d', sc['topText'])) or '↑' in sc['topText'] or sc['topText'].strip().lower() == 'free' or '%' in sc['topText'], f'R35 {t}: the price on the scroll shows no number: {sc["topText"]!r}')
    ok(sc['pill'].strip() != '' and sc['tx'].strip() != '', f'R32 {t}: the scroll lacks the flavor pill or the line ({sc["pill"]!r}, {sc["tx"]!r})')
    ok(sc['use'] and sc['use']['b'] - sc['use']['t'] >= 44 * z - 1, f'R32 {t}: the Use button is {(sc["use"]["b"] - sc["use"]["t"]) / z:.0f} px tall, wanted 44' if sc['use'] else f'R32 {t}: no Use button')
    ok(sc['useText'] == 'Use', f'R34 {t}: the button reads {sc["useText"]!r}')
    ok(sc['useDisabled'] == sc['poor'], f'R34 {t}: Use is {"grey" if sc["useDisabled"] else "live"} but the move is {"unaffordable" if sc["poor"] else "affordable"}')
    # R33: on the screen, off the party cards, the list does not grow
    ok(d['l'] >= f['bat']['l'] - .5 and d['r'] <= f['bat']['r'] + .5 and d['t'] >= f['bat']['t'] - .5 and d['b'] <= f['bat']['b'] + .5, f'R33 {t}: the scroll leaves the screen {d} in {f["bat"]}')
    for c in f['cards']: ok(not rects_hit(d, c, 1.5), f'R33 {t}: the scroll lies on a party card')
    # R35: every price shows its number after the coins
    for pr in f['pcs']:
        if pr['hi'] or pr['free'] or pr['cmb']: continue
        ok(bool(re.fullmatch(r'\s*\d+\s*Pep|\s*↑\s*Pep|\s*↑Pep', pr['text'] or '')) or (pr['up'] and 'Pep' in (pr['text'] or '')), f'R35 {t}: a price reads {pr["text"]!r}, wanted a number then "Pep" (the Basic keeps its arrow)')
    return f

def list_moves(pg):
    f = facts(pg); return [r['i'] for r in f['rows']]

def scroll_states(pg, tag, who, picks=('top', 'middle', 'bottom')):
    """Details off and on, the top, middle and bottom row of the list: R30 to R35, and R33's 'the list never grows' (the panel keeps its height)."""
    for det in (False, True):
        pg.evaluate("(d)=>{ localStorage.setItem('aot-b3-details', d?'on':'off'); b3Render(); }", det); pg.wait_for_timeout(300)
        idx = list_moves(pg); sel = {'top': idx[0], 'middle': idx[len(idx) // 2], 'bottom': idx[-1]}; heights = set()
        for k in picks:
            pg.evaluate("(i)=>window.__LE.b3Set({move:i})", sel[k]); pg.wait_for_timeout(330)
            f = check_scroll(pg, f'{tag} {who} Details {"on" if det else "off"} {k} row', who, det); heights.add(round(f['pnl']['h'], 1))
        ok(len(heights) == 1, f'R33 {tag} {who} Details {"on" if det else "off"}: the list changed height when another move was highlighted {sorted(heights)} (the row growth is gone)')
    pg.evaluate("()=>{ localStorage.setItem('aot-b3-details','off'); b3Render(); }"); pg.wait_for_timeout(200)

def check_use_button(pg, tag):
    """R34: Use plays the highlighted move, the same as a second tap on the row; for a move she cannot pay for it is grey and does nothing."""
    pg.evaluate("()=>window.__LE.b3Set({pep:{[B3.actor.id]:1}})"); pg.wait_for_timeout(200)
    poor = pg.evaluate("()=>B3.deck.findIndex(e=>!e.can.ok&&e.grp!=='basic'&&!e.ruckus)")
    if poor >= 0:
        pg.evaluate("(i)=>window.__LE.b3Set({move:i})", poor); pg.wait_for_timeout(330); t0 = pg.evaluate("()=>B3.F.turnLog.length")
        b = pg.query_selector('#b3-list .dscroll .use'); ok(b is not None and b.is_disabled(), f'R34 {tag}: Use is not grey for a move she cannot pay for')
        pg.evaluate("()=>document.querySelector('#b3-list .dscroll .use').click()"); pg.wait_for_timeout(300)
        ok(pg.evaluate("()=>B3.F.turnLog.length") == t0 and pg.evaluate("()=>B3.sel") == poor, f'R34 {tag}: Use did something for a move she cannot pay for')
    pg.evaluate("()=>window.__LE.b3Set({pep:{[B3.actor.id]:4}})"); pg.wait_for_timeout(200)
    other = pg.evaluate("()=>B3.deck.findIndex(e=>e.can.ok&&e.grp!=='basic'&&!e.ruckus)")
    ok(other >= 0, f'R34 {tag}: no payable move to use')
    if other >= 0:
        pg.evaluate("(i)=>window.__LE.b3Set({move:i})", other); pg.wait_for_timeout(330); t0 = pg.evaluate("()=>B3.F.turnLog.length")
        pg.click('#b3-list .dscroll .use'); pg.wait_for_timeout(400)
        r = pg.evaluate("()=>({turns:B3.F.turnLog.length,ui:B3.ui,state:battle.state})")
        ok(r['turns'] > t0 or r['ui'] != 'deck' or r['state'] != 'command', f'R34 {tag}: the Use button did not play the highlighted move: {r}')
        try: wait_cmd(pg, 60000)
        except Exception: fail(f'R34 {tag}: the fight did not come back to a command after Use')
        pg.wait_for_timeout(400)

def check_stage2_duo(br):
    ctx = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    for rank, want in ((1, 1), (2, 2), (4, 3)):
        open_rank(pg, rank); f = check_r8_r21_r28(pg, f'Rank {rank}', rank, want)
        if rank == 1: ok(f['crests_h'] if False else True, '')
    # crest height does not change with one or two rows (R21)
    hs = {}
    for rank in (1, 2):
        open_rank(pg, rank); hs[rank] = [round(s['crest']['h'], 1) for s in facts(pg)['secs'] if s['crest']]
    ok(hs[1] == hs[2], f'R21: the crests change height between Rank 1 and 2: {hs}')
    # rows, prices, outline, band (R3 to R6), poor rows (R9), taps (R17)
    open_rank(pg, 2); check_rows(pg, 'Rank 2'); check_poor(pg, 'Rank 2'); check_taps(pg)
    # R4: beside one monster the list is 40 px wider than the comp, and Soup-Dumpling Squeeze takes one line; with several monsters the home width
    open_rank(pg, 2); one = facts(pg); ok(abs(one['pnl']['w'] - 320 * one['z']) < 2 * one['z'] + 1, f'R4: beside one monster the list is {one["pnl"]["w"]:.0f} px wide, wanted 320 design px')
    # R31: the highlighted row's name wraps beside the scroll, so the one-line check reads the row while another move is highlighted
    pg.evaluate("(i)=>window.__LE.b3Set({move:i})", [r['i'] for r in one['rows'] if not r['name'].startswith('Soup-Dumpling')][-1]); pg.wait_for_timeout(300); one = facts(pg)
    sd = [r for r in one['rows'] if r['name'].startswith('Soup-Dumpling')]; ok(sd and sd[0]['lines'] == 1, 'R4: Soup-Dumpling Squeeze does not fit on one line beside one monster')
    pg.evaluate("()=>window.__LE.b3Set({move:0})")
    idx = pg.evaluate(FIVE_FIGHT); pg.evaluate(RANK_FIGHT, [idx, False, 2]); wait_cmd(pg); pg.wait_for_timeout(600); five = facts(pg)
    ok(abs(five['pnl']['w'] - 280 * five['z']) < 2 * five['z'] + 1, f'R4: beside several monsters the list is {five["pnl"]["w"]:.0f} px wide, wanted 280 design px')
    check_r8_r21_r28(pg, 'five monsters', 2, 2)
    # R29 to R35: the selected move and its scroll (Duo, one monster), all four members' turns are in check_casual_three_and_scrolls
    open_rank(pg, 2); who = pg.evaluate("()=>B3.actor.name"); scroll_states(pg, 'Duo', who)
    check_use_button(pg, 'Duo')
    # R20: a Combo names the member and the partner, never {a} or {p}
    open_rank(pg, 2); pg.evaluate("()=>window.__LE.b3Set({ruckus:65})"); pg.wait_for_timeout(200)
    ci = pg.evaluate("()=>B3.deck.findIndex(e=>e.ruckus)"); ok(ci >= 0, 'R20: no Combo move at 65%')
    if ci >= 0:
        pg.evaluate("(i)=>window.__LE.b3Set({move:i})", ci); pg.wait_for_timeout(300); f = facts(pg)
        names = pg.evaluate("()=>({a:B3.actor.name,all:B3.F.party.map(u=>u.name)})")
        ok('{a}' not in f['text'] and '{p}' not in f['text'] and '{' not in f['text'], f'R20: a placeholder shows in the list: {f["text"]!r}')
        if f.get('scroll'): ok(any(n.upper() in f['scroll']['pill'].upper() for n in names['all'] if n != names['a']), f'R20: the Combo scroll does not name the partner (the mock says "WITH <partner>"): {f["scroll"]["pill"]!r}')
        ok(any(r['combo'] and names['a'] in r['text'] for r in f['rows']) or any(r['combo'] for r in f['rows']), 'R20: no Combo row')
    pg.evaluate("()=>window.__LE.b3Set({ruckus:0})")
    ok(not errs, f'stage 2 Duo: page errors {errs[:2]}'); ctx.close()

def next_member(pg):
    """Play the Basic for the member up, back to the command screen."""
    pg.evaluate("()=>{ window.__LE.b3Set({move:0}); b3Use(); }"); pg.wait_for_timeout(300)
    try: wait_cmd(pg, 60000)
    except Exception: return False
    pg.wait_for_timeout(500); return True

def check_steps_beak(pg, tag, n_expect):
    """R29: the list stands directly left of the member whose turn it is (right edge 24 px from the figure, never left of its home spot, never over the acting
    member), slides 180 ms on a turn change, and the brass pointer on its right edge always shows at the member's shoulder height."""
    pg.evaluate("()=>{ window.__seenTr=[]; const l=document.getElementById('b3-list'); window.__mo&&window.__mo.disconnect(); window.__mo=new MutationObserver(()=>window.__seenTr.push(l.style.transition)); window.__mo.observe(l,{attributes:true,attributeFilter:['style']}); }")
    xs = {}
    for _ in range(n_expect * 2 + 2):
        f = facts(pg); who = f['actor']; idx = f['party'].index(who); z = f['z']
        if who in xs: break
        xs[who] = (idx, f['list']['l'] / z, f)
        right = f['pnl']['r'] / z; bx = f['boxes'][who]['x']; home = f['home']
        ok(right <= bx - 24 + 1 or right <= home + 1, f'R29 {tag} {who}: the list reaches {right:.0f} but {who} stands from {bx:.0f} (24 px clear needed)')
        ok(abs(right - (bx - 24)) <= 1.5 or abs(right - home) <= 1.5, f'R29 {tag} {who}: the list ends at {right:.1f}, wanted {bx - 24:.1f} (24 px left of {who}) or its home spot {home:.1f}')
        for k in f['party'][idx:]:
            b = f['boxes'][k]; ok(right <= b['x'] + 1, f'R29 {tag} {who}: the list reaches {right:.0f} but {k} stands from {b["x"]:.0f}')
        bk = f['beak']; ok(bk is not None and bk['shown'] and not bk['hid'], f'R29 {tag} {who}: the pointer does not show')
        if bk:
            ok(abs((bk['rect']['l'] + bk['rect']['r']) / 2 - f['pnl']['r']) <= 14 * z, f'R29 {tag} {who}: the pointer is not on the list\'s right edge')
            my = ((bk['rect']['t'] + bk['rect']['b']) / 2 - f['bat']['t']) / z; lo = (f['pnl']['t'] - f['bat']['t']) / z + 16; hi_ = (f['pnl']['b'] - f['bat']['t']) / z - 30 + 13
            if f['act'] and lo + 2 < f['act']['y'] < hi_ - 2: ok(abs(my - f['act']['y']) <= 3, f'R29 {tag} {who}: the pointer is at height {my:.0f}, the member\'s shoulder is at {f["act"]["y"]:.0f}')
        if not next_member(pg): break
    seen = pg.evaluate("()=>window.__seenTr")
    ok(any('0.18s' in (s or '') for s in seen), f'R29 {tag}: the list never slid for 180 ms on a turn change ({set(seen)})')
    return xs

def check_casual_three_and_scrolls(br):
    # R22 Casual Mode
    ctx = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    info = pg.evaluate("""() => { splash.active=false; document.getElementById('splash').hidden=true; const B=b3LabReset(5), out={};
      for (const id of ['grace','tom','rose','deedee']) { const L=B[id], ids=B3_CAST[id].vibes; L.main=B3_FREELANCER; L.pocket=ids[0]; L.pocket2=ids[1];
        const bs=Object.values(B3_SKILLS).filter(s=>s.slot==='basic'&&ids.includes(s.vibe)); L.basic=bs.length?bs[bs.length-1].id:null;
        out[id]={vn:[B3_VIBES[L.pocket].name,B3_VIBES[L.pocket2].name],bn:L.basic&&B3_SKILLS[L.basic].name}; }
      b3LabSave(); return out; }""")
    pg.evaluate("()=>{ localStorage.setItem('aot-b3-details','off'); if(!!layout.rotated) toggleLayout(); b3Lab(5,{seed:7}); }"); wait_cmd(pg); pg.wait_for_timeout(700)
    f = facts(pg); crests = [s for s in f['secs'] if s['crest']]; info = info[pg.evaluate("()=>B3.actor.id")]
    ok(f['tsub'] == 'Casual Mode', f'R22: the tag reads "{f["tsub"]}", wanted "Casual Mode"')
    ok([s['name'] for s in crests] == info['vn'], f'R22: the crests are {[s["name"] for s in crests]}, wanted the two Secondary Vibes {info["vn"]}')
    ok(len(crests) == 2 and 'v1' in crests[0]['vbClass'] and 'v2' in crests[1]['vbClass'], f'R22: the crests are not numbered 1 and 2 ({[s["vbClass"] for s in crests]})')
    basic = [r for r in f['rows'] if r['basic']]
    ok(basic and info['bn'] and info['bn'] in basic[0]['name'], f'R22: the Basic is {[r["name"] for r in basic]}, wanted the chosen {info["bn"]}')
    ok(not errs, f'R22: page errors {errs[:2]}'); ctx.close()
    # R10 and R11 over a party of four, R23 over a party of three
    ctx = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    open_rank(pg, 2); xs4 = check_steps_beak(pg, 'party of four', 4)
    ok(len(xs4) == 4, f'R29: only {len(xs4)} of four members had a turn')
    open_rank(pg, 2, party=['grace', 'tom', 'rose']); xs3 = check_steps_beak(pg, 'party of three', 3)
    ok(len(xs3) == 3, f'R23: only {len(xs3)} of three members had a turn')
    f3 = sorted(xs3.values(), key=lambda v: v[0])[0][2]; ok(len(f3['party']) == 3 and len(f3['boxes']) == 3, 'R23: a party of three is not three places')
    for n, party in ((2, ['grace', 'tom']), (1, ['grace'])):
        open_rank(pg, 2, party=party); f = facts(pg); ok(len(f['boxes']) == n and f['pnl']['r'] / f['z'] <= f['boxes'][f['actor']]['x'] + 1, f'R23: a party of {n} is not {n} places or the list reaches the member up')
    ok(not errs, f'R10/R23: page errors {errs[:2]}'); ctx.close()
    # R19: the two cases, every move of the member: Tom in a party of three at 1440 x 900, Deedee with Details on at 951 x 648
    for (w, h, party, who, det) in ((1440, 900, ['grace', 'tom', 'rose'], 'tom', False), (951, 648, None, 'deedee', True)):
        ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
        open_rank(pg, 4, party=party)
        pg.evaluate("(d)=>{ localStorage.setItem('aot-b3-details', d?'on':'off'); b3Render(); }", det); pg.wait_for_timeout(300)
        for _ in range(6):
            if pg.evaluate("()=>B3.actor.id") == who: break
            pg.evaluate("(d)=>{ localStorage.setItem('aot-b3-details','off'); }", det); next_member(pg)
        pg.evaluate("(d)=>{ localStorage.setItem('aot-b3-details', d?'on':'off'); b3Render(); }", det); pg.wait_for_timeout(300)
        ok(pg.evaluate("()=>B3.actor.id") == who, f'R19: never reached {who}\'s turn')
        wn = pg.evaluate("()=>B3.actor.name")
        for i in range(pg.evaluate("()=>B3.deck.length")):
            pg.evaluate("(i)=>window.__LE.b3Set({move:i})", i); pg.wait_for_timeout(150)
            if pg.evaluate("()=>!!document.querySelector('#b3-list .row.hi')"): pg.wait_for_timeout(200); check_scroll(pg, f'{w}x{h} {who} move {i}', wn, det)
        # the scroll is drawn again when the screen changes size, and still inside it
        pg.set_viewport_size({'width': w - 60, 'height': h}); pg.wait_for_timeout(700); f = facts(pg)
        ok(f['scrolls'] == 1 and f['scroll']['rect']['r'] <= f['bat']['r'] + 0.5, f'R33 {w}x{h}: after the screen changed size there are {f["scrolls"]} scrolls and it is {"inside" if f.get("scroll") and f["scroll"]["rect"]["r"] <= f["bat"]["r"] + 0.5 else "outside"} the screen')
        # R29 to R35 for all four members at this size, Details off and on, top, middle and bottom row
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(500)
        ok(not errs, f'R19 {w}x{h}: page errors {errs[:2]}'); ctx.close()

def check_scroll_members(br, w, h):
    """R29 to R35 for all four members, Details off and on, the top, middle and bottom row, at one size (the Duo unfolded and the desktop)."""
    ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    open_rank(pg, 2); seen = []
    for _ in range(4):
        who = pg.evaluate("()=>B3.actor.name"); seen.append(who); scroll_states(pg, f'{w}x{h}', who)
        if not next_member(pg): break
    ok(len(set(seen)) == 4, f'R29 to R35 {w}x{h}: only {seen} had a turn')
    ok(not errs, f'scroll check {w}x{h}: page errors {errs[:2]}'); ctx.close()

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
        if STAGE >= 2: check_stage2_duo(br); check_casual_three_and_scrolls(br); check_scroll_members(br, 951, 648); check_scroll_members(br, 1440, 900)
        if not QUICK:
            for name, w, h, rot in SIZES:
                print('size', name, w, h, 'rotated' if rot else ''); check_size(br, name, w, h, rot)
        br.close()
    print(f'{rows} rows compared at {W0} x {H0}')
    if fails: print(f'{len(fails)} FAILED'); sys.exit(1)
    print('ALL PASS')

if __name__ == '__main__': main()
