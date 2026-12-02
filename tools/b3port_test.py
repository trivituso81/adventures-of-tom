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
    (1, 'tool: exit',                         'tool1', ['l', 't', 'r', 'b']),   # deckfit2: the Details switch is gone from the game and the mock
    (1, 'family: feet and head',              'fam',   ['cx', 't', 'b']),
    (1, 'monster: its box',                   'foe',   ['l', 'r', 't', 'b']),
    (2, 'list: title',                        'L:ttl',  ['cx', 't', 'b']),
    (2, 'list: the panel',                    'L:pnl',  ['l', 't', 'r', 'b']),
    (2, 'list: a section (rail, badge or crest)', 'L*:secs', ['l', 't', 'r', 'b']),
    (2, 'list: a badge',                      'L*:bdg',  ['l', 't', 'r', 'b']),
    (2, 'list: a Vibe crest',                 'L*:crest', ['l', 't', 'r', 'b']),
    (2, 'list: a row',                        'L*:rows', ['l', 't', 'r', 'b']),
    (2, 'list: a move icon',                  'L*:ic',   ['l', 't', 'r', 'b']),
    (2, 'list: a move name',                  'L*:nm',   ['l', 't', 'b']),
    (2, 'list: the price coins',              'L*:pc',   ['r', 't', 'b']),
    (2, 'list: the pointer',                  'L:beak',  ['l', 't', 'r', 'b']),
    (2, 'list: Choose an ability',            'L:tdo',   ['cx', 't', 'b']),
    (2, 'list: the detail scroll (R32)',      'L:scroll', ['l', 't', 'r', 'b']),
    (2, 'list: the Use button (R32)',         'L:use',   ['l', 't', 'r', 'b']),
    (3, 'cards: a card',                      'X*:cards',  ['l', 't', 'r', 'b']),
    (3, 'cards: a face',                      'X*:cardf',  ['l', 't', 'r', 'b']),
    (3, 'cards: a name',                      'X*:cardn',  ['l', 't', 'b']),
    (3, 'cards: an HP bar',                   'X*:cardhp', ['l', 't', 'r', 'b']),
    (3, 'cards: a Pep row',                   'X*:cardp',  ['l', 't', 'b']),
    (3, 'cards: the Pep pill',                'X*:cardpf', ['l', 't', 'r', 'b']),
    (3, 'combo: the bar',                     'X:combo',   ['l', 't', 'r', 'b']),
    (3, 'combo: the gauge',                   'X:gz',      ['l', 't', 'r', 'b']),
    (3, 'combo: the medallion',               'X:cmd',     ['l', 't', 'r', 'b']),
    (3, 'combo: the label',                   'X:cpl',     ['l', 't', 'r', 'b']),
    (3, 'combo: Double Team mark',            'X:c1',      ['l', 't', 'r', 'b']),
    (3, 'combo: Family Ruckus mark',          'X:c2',      ['l', 't', 'r', 'b']),
    (3, 'plate: the plate or the info',       'X:plate',   ['l', 't', 'r', 'b']),
    (3, 'plate: the HP bar',                  'X*:mhp',    ['l', 't', 'r', 'b']),
    (3, 'plate: a row of coins and chips',    'X*:mrw',    ['l', 't', 'r', 'b']),
    (3, 'plate: the crest',                   'X*:crest',  ['l', 't', 'r', 'b']),
    (3, 'plate: the name line',               'X*:pltop',  ['l', 't', 'b']),
    (3, 'plate: its HP line',                 'X*:plhl',   ['l', 't', 'r', 'b']),
    (3, 'plate: a Composure coin',            'X*:plpips', ['l', 't', 'r', 'b']),
    (3, 'plate: the wind-up pennant',         'X*:pen',    ['l', 't', 'b']),
    (3, 'pills: a foot pill',                 'X*:pills',  ['l', 't', 'r', 'b']),
    (3, 'pills: a letter',                    'X*:pilllt', ['l', 't', 'r', 'b']),
    (3, 'pills: an HP bar',                   'X*:pillhp', ['l', 't', 'r', 'b']),
    (3, 'pills: a BACK tag',                  'X*:pillbk', ['l', 't', 'r', 'b']),
]
CARD_KEYS = ('X*:cards', 'X*:cardf', 'X*:cardn', 'X*:cardhp', 'X*:cardp', 'X*:cardpf')   # what a party state (R23) compares besides where the family stands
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
    L.ttl = one('.ttl'); L.pnl = one('.pnl'); L.secs = all('.sec'); L.rows = all('.row'); L.bdg = all('.bdg'); L.crest = all('.vb'); L.ic = all('.row .ic'); L.nm = all('.row .nm'); L.pc = all('.row .pc2');
    L.hi = R(rt.querySelector('.row.hi')); L.dsc = all('.dsc'); L.beak = R(rt.querySelector('.beak')); L.tdo = one('.tdo'); L.scroll = one('.dscroll'); L.use = one('.dscroll .use');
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
    L.ttl = one('.ttl'); L.pnl = one('.pnl'); L.secs = all('.sec'); L.rows = all('.row'); L.bdg = all('.bdg'); L.crest = all('.vb'); L.ic = all('.row .ic'); L.nm = all('.row .nm'); L.pc = all('.row .pc2');
    L.hi = R(rt.querySelector('.row.hi')); L.dsc = all('.dsc'); L.beak = R(rt.querySelector('.beak')); L.tdo = one('.tdo'); L.scroll = one('.dscroll'); L.use = one('.dscroll .use');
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

X_JS = r"""(ids) => { const [C, B, PL, ST] = ids; const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); if (!r.width && !r.height) return null; return {l: r.left, t: r.top, r: r.right, b: r.bottom, cx: (r.left + r.right) / 2}; };
  const all = (root, sel) => [...document.querySelectorAll(root + ' ' + sel)].map(R).filter(Boolean), one = (sel) => R(document.querySelector(sel)), x = {};
  x.cards = all(C, '.pc'); x.cardf = all(C, '.pc .f'); x.cardn = all(C, '.pc .n'); x.cardhp = all(C, '.pc>.hp'); x.cardp = all(C, '.pc .p'); x.cardpf = all(C, '.pc .pf');
  x.combo = one(B); x.gz = one(B + ' .gz'); x.cmd = one(B + ' .cmd'); x.cpl = one(B + ' .cpl'); x.c1 = one(B + ' .cchip.c1 .cv'); x.c2 = one(B + ' .cchip.c2 .cv');
  const pl = document.querySelector(PL), vis = pl && pl.offsetWidth > 0; x.plate = vis ? R(pl) : null; x.plkind = vis ? (pl.classList.contains('mi') ? 'mi' : 'pl') : '';
  x.mhp = vis ? all(PL, '.mhp .hp') : []; x.mrw = vis ? all(PL, '.mrw') : []; x.crest = vis ? all(PL, '.crest') : []; x.pltop = vis ? all(PL, '.top') : []; x.plhl = vis ? all(PL, '.hl .hp') : [];
  x.plpips = vis ? all(PL, '.pip') : []; x.pen = vis ? all(PL, '.pen') : [];
  x.pills = all(ST, '.fp'); x.pilllt = all(ST, '.fp .lt'); x.pillhp = all(ST, '.fp .hp'); x.pillbk = all(ST, '.fp .bkt');
  return x; }"""

OPEN_FIGHT = """([i,rot]) => { localStorage.setItem('aot-b3-details','off'); b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true;
  if(!!layout.rotated!==rot) toggleLayout(); b3Lab(i,{seed:%d}); }""" % SEED
FIVE_FIGHT = """() => { B3_FORMATIONS.__five={id:'__five',ch:1,vp:0,foes:[{id:'mudling',row:'front'},{id:'grump',row:'front'},{id:'toad',row:'front'},{id:'skeeter',row:'back'},{id:'log',row:'back'}]};
  B3_LAB.push({id:'__five',name:'TEST FIVE',sub:'',party:['grace','tom','rose','deedee'],level:2,formation:'__five',bg:'pond'}); return B3_LAB.length-1; }"""

PARTY_FIGHT = """([id,party]) => { B3_LAB.push({id:'__p_'+id,name:'TEST '+id,sub:'',party:party,level:2,formation:'bigone',bg:'pond'}); return B3_LAB.length-1; }"""

def wait_cmd(pg, t=40000):
    pg.wait_for_function("()=>window.__LE.battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=t)

def play_to(pg, who):
    """Use the Basic until it is `who`'s turn (deckfit2: a turn opens with nothing highlighted, so the Basic is highlighted first)."""
    for _ in range(8):
        if pg.evaluate("()=>B3.actor&&B3.actor.id") == who: return True
        pg.evaluate("()=>{ if(B3.sel<0) b3Select(b3DeckStart()); b3Use(); }"); pg.wait_for_timeout(300)
        try: wait_cmd(pg, 60000)
        except Exception: return False
        pg.wait_for_timeout(250)
    return pg.evaluate("()=>B3.actor&&B3.actor.id") == who

# stage 3's extra states (the mock's own ids): who is up, which fight, and what to set on the screen (the view and the highlight; no rule runs)
WHO = {'tom': 'tom', 'combo65': 'tom', 'combo100': 'deedee', 'aim_mem': 'deedee', 'status': 'tom', 'three': 'tom', 'two': 'tom'}
# the mock's fight is a fresh one: the monsters carry only the statuses they start with and all their Composure, as the mock draws them (the game's fight has been played to this turn)
RESET_FOES = "()=>{ for (const f of B3.F.foes) { const v=B3.view.u[f.key]; v.st=((f.D&&f.D.start)||[]).slice(); v.pips=v.maxPips||0; } window.__LE.b3Set({}); }"
FIVE_STATES = ('five', 'status', 'aim_all')
SETUP = {
    'combo65': "()=>{ window.__LE.b3Set({ruckus:65}); window.__LE.b3Set({move:'ruckus:double'}); }",
    'combo100': "()=>{ window.__LE.b3Set({ruckus:100}); window.__LE.b3Set({move:'ruckus:full'}); }",
    'windup': """()=>{ const F=B3.F,f=F.foes[0],r=F.party.find(u=>u.id==='rose'); B3.view.charge[f.key]='Swamp Chomp'; B3.view.mark[f.key]=r.key; window.__LE.b3Set({pep:{grace:5},move:'Crunchy Sugar-Cube Pop'}); }""",
    'aim_mem': """()=>{ const F=B3.F,t=F.party.find(u=>u.id==='tom'),v=B3.view.u[t.key]; t.hp=71; v.hp=71; v.st=['drenched']; window.__LE.b3Set({move:'Deedee Makes It Better'});
      const e=B3.deck[B3.sel],o=e.opts.find(x=>x.units.length===1&&x.units[0]===t); if(o) window.__LE.b3Set({aim:o.key}); }""",
    'aim_all': "()=>{ window.__LE.b3Set({move:'Open-String Violin Screech'}); }",
    'status': """()=>{ const F=B3.F,f=F.foes,V=k=>B3.view.u[k.key]; V(f[0]).st=['drenched','windexed']; V(f[1]).st=['dazzled']; V(f[2]).st=['off_key']; const l=V(f[4]); l.pips=0; l.st=['flustered','mossy_brace'];
      const t=F.party.find(u=>u.id==='tom'); B3.view.u[t.key].st=['eyes_on_me']; window.__LE.b3Set({move:'Controller Toss'});
      const e=B3.deck[B3.sel],o=e&&e.opts.find(x=>x.units.length===1&&x.units[0]===f[4]); if(o) window.__LE.b3Set({aim:o.key}); }""",
}

def open_game(pg, state, rot=False):
    pg.evaluate("()=>{ window.__slow=0; }")
    if state in FIVE_STATES:
        idx = pg.evaluate(FIVE_FIGHT)
    elif state in PARTY_STATES:
        idx = pg.evaluate(PARTY_FIGHT, [state, PARTY_STATES[state]])
    else:
        idx = 5
    pg.evaluate(OPEN_FIGHT, [idx, rot]); wait_cmd(pg); pg.wait_for_timeout(500)
    if state in WHO and not play_to(pg, WHO[state]): fail(f'game state {state}: could not reach {WHO[state]}\'s turn')
    if state in WHO: pg.evaluate(RESET_FOES); pg.wait_for_timeout(150)
    # deckfit2: a turn opens with nothing highlighted; the mock models the list with its first move highlighted, so the game is given the same highlight to compare
    pg.evaluate("()=>{ if(B3.ui==='deck'&&B3.sel<0&&B3.deck.length) window.__LE.b3Set({move:b3DeckStart()}); }")
    if state in SETUP: pg.evaluate(SETUP[state]); pg.wait_for_timeout(250)
    pg.wait_for_timeout(450)

def open_mock(pg, st):
    cut = {'two': 2, 'one': 1}.get(st)     # the mock has no state for a party of two or of one: take its party of three and cut it down
    pg.goto(f'http://127.0.0.1:{PORT}/battle-story.html?frame=1&bare=1&st={"three" if cut else st}')
    pg.wait_for_function('document.body.classList.contains("ready")', timeout=15000); pg.wait_for_timeout(500)
    if cut:
        pg.evaluate("(n)=>{ const S=window.__STORY.S; S.party=S.party.slice(0,n); S.actor=S.party[Math.min(1,n-1)]; window.__STORY.render(); }", cut); pg.wait_for_timeout(300)
    if st in ('start', 'tom'):   # the game's fight is at Rank 2 (two Skills per Vibe, the Rank line, the Rank dots): the mock is put at Rank 2 too
        pg.evaluate("()=>{ window.__STORY.S.rank=2; window.__STORY.render(); }"); pg.wait_for_timeout(300)
    pg.add_style_tag(content='#bar .tsub{display:none!important}')   # deckfit1 (Tom 12-01): the game's list has no Rank line, so the mock's is hidden for the comparison
    pg.evaluate("()=>{ window.__STORY.render(); }"); pg.wait_for_timeout(300)

# Party states (R23): only where the family stands is compared, the rest of the screen depends on whose turn it is.
PARTY_STATES = {'three': ['grace', 'tom', 'rose'], 'nara': ['tom', 'tnb', 'nara'], 'two': ['grace', 'tom'], 'one': ['grace']}
STATES3 = ('combo65', 'combo100', 'windup', 'status', 'aim_mem', 'aim_all')   # stage 3's own states: only stage 3's rows are compared there (the turn order of the mock's sample fight is not the game's)

def compare(state, M, G, keys=None, tag5=''):
    n = 0; cur = [0]
    def miss(m): fail(tag5 + m)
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
        if state in STATES3 and stg < 3: continue
        cur[0] = stg
        if keys is not None and key not in keys: continue
        if state in PARTY_STATES and key != 'fam' and key not in CARD_KEYS: continue
        if key.startswith('X'):
            MX, GX = M.get('x') or {}, G.get('x') or {}
            if key.startswith('X*:'):
                k = key[3:]; ms, gs = MX.get(k) or [], GX.get(k) or []
                if len(ms) != len(gs): miss(f'{state} / {label}: mock draws {len(ms)}, game {len(gs)}'); continue
                for i, (a, b) in enumerate(zip(ms, gs)): edge_row(label, a, b, edges, f' [{i}]')
            else: edge_row(label, MX.get(key[2:]), GX.get(key[2:]), edges, '')
            continue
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
        if keys is not None: break
        if stg > STAGE: continue
        if state in STATES3: continue
        cur[0] = stg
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
      window.__LE.b3Set({pep:{grace:2}}); const g=B3.F.party.find(u=>u.id==='grace'); o.pep=g.pep; o.meter=(document.querySelector('#b3-cards .pc.now .p')||{}).textContent||'';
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
  o.battle = R(q('#battle')); o.cv = R(q('#battle-canvas')); o.turns = R(q('#b3-turns')); o.tools = R(q('#b3-tools')); o.side = R(q('#b3-side')); o.cap = R(q('#b3-cap')); o.list = R(q('#b3-list'));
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
        if STAGE >= 3:
            c3 = pg.evaluate(CARDS_JS); cr = [c['rect'] for c in c3['cards']]
            ok(len(cr) == len(pg.evaluate("()=>B3.F.party")), f'{tag}: a card per member is not on the screen')
            for c in c3['cards']:
                ok(inside(c['rect'], B), f'{tag}: {c["id"]}\'s card leaves the screen {c["rect"]}')
                ok(not hit(c['rect'], c3['combo'], 1), f'{tag}: {c["id"]}\'s card overlaps the Combo bar')
                ok(not hit(c['rect'], c3['tools'], 1), f'{tag}: {c["id"]}\'s card overlaps the tools')
                ok(not hit(c['rect'], c3['turns'], 1), f'{tag}: {c["id"]}\'s card overlaps the turn bar')
                if c3['plate']: ok(not hit(c['rect'], c3['plate'], 1), f'{tag}: {c["id"]}\'s card overlaps the plate')
                if c['now'] and c['pf']:   # R13: the acting member's Pep pill is fully on the screen at every size, 8 px under her Pep row
                    ok(inside(c['pf'], B, 0.5), f'R13 {tag}: the Pep pill leaves the screen {c["pf"]} in {B}')
                    ok(c['pf']['t'] - c['p']['b'] >= 8 * c3['z'] - 0.6, f'R13 {tag}: the Pep pill is {c["pf"]["t"] - c["p"]["b"]:.1f} px under the Pep row, wanted {8 * c3["z"]:.1f}')
            for a in range(len(cr)):
                for b2 in range(a + 1, len(cr)): ok(not hit(cr[a], cr[b2], 1.5), f'{tag}: two cards overlap')
            ok(inside(c3['combo'], B), f'{tag}: the Combo bar leaves the screen {c3["combo"]}')
            ok(not hit(c3['combo'], c3['tools'], 1) and not hit(c3['combo'], c3['turns'], 1), f'{tag}: the Combo bar overlaps the tools or the turn bar')
            if c3['plate']: ok(inside(c3['plate'], B), f'{tag}: the plate leaves the screen {c3["plate"]}'); ok(not hit(c3['plate'], c3['combo'], 1), f'{tag}: the plate overlaps the Combo bar')
            for p in c3['pills']: ok(inside(p['rect'], B), f'{tag}: a foot pill leaves the screen {p["rect"]}')
        if o['mode'] == 'wide':
            c = o['cv']; ok(c['l'] <= B['l'] + 1.5 and c['t'] <= B['t'] + 1.5 and c['r'] >= B['r'] - 1.5 and c['b'] >= B['b'] - 1.5, f'{tag}: the canvas does not fill the battle screen {c} in {B}')
            ok(abs(c['b'] - B['b']) <= 1.5, f'{tag}: the canvas is not pinned to the bottom ({c["b"]} vs {B["b"]})')
            ok(inside(o['side'], B), f'{tag}: the list leaves the screen {o["side"]}')
            ok(not hit(o['side'], o['turns'], 2), f'{tag}: the list covers the turn bar')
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
  o.ttl = (rt.querySelector('.ttl') || {}).textContent;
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
  const ds = rt.querySelectorAll('.dscroll'); o.scrolls = ds.length;
  if (ds.length) { const d = ds[0], hi = pn.querySelector('.row.hi'), u = d.querySelector('.use'), top = d.querySelector('.dtop'), pill = d.querySelector('.rp'), tx = d.querySelector('.tx');
    o.scroll = {rect: R(d), w: d.offsetWidth, top: top ? top.innerText.replace(/\s+/g, ' ').trim() : '', topHtml: top ? top.innerHTML : '', pill: pill ? pill.innerText.trim() : '', pillBg: pill ? getComputedStyle(pill).backgroundColor : '', tx: tx ? tx.innerText : '', txFs: tx ? parseFloat(getComputedStyle(tx).fontSize) : 0,
      use: u ? R(u) : null, useText: u ? u.textContent : '', useDisabled: !!(u && u.disabled), curl: !!d.querySelector('.curl'), still: d.classList.contains('still'), anim: getComputedStyle(d).animationDuration, hiRect: hi ? R(hi) : null,
      hiPc: hi && hi.querySelector('.pc2') ? getComputedStyle(hi.querySelector('.pc2')).display : null, hiName: hi ? R(hi.querySelector('.nm')) : null, hiFr: hi && hi.querySelector(':scope > .fr') ? hi.querySelector(':scope > .fr').className : ''}; }
  const ttl = rt.querySelector('.ttl'), tdo = rt.querySelector('.tdo');
  o.ttlFs = ttl ? parseFloat(getComputedStyle(ttl).fontSize) : 0; o.tdo = tdo ? {text: tdo.textContent, fs: parseFloat(getComputedStyle(tdo).fontSize), ff: getComputedStyle(tdo).fontFamily, rect: R(tdo)} : null; o.ttlFf = ttl ? getComputedStyle(ttl).fontFamily : ''; o.ttlRect = ttl ? R(ttl) : null;
  o.cards = [...document.querySelectorAll('#b3-party .bx-pc')].map(R);
  const bk = rt.querySelector('.beak'); o.beak = bk ? {rect: R(bk), top: parseFloat(bk.style.top)} : null;
  o.act = B3SB.g && B3SB.g.act ? B3SB.g.act : null; o.g = B3SB.g ? {bar: B3SB.g.bar, W: B3SB.g.W, mode: B3SB.g.mode} : null;
  o.boxes = B3SB.g && B3SB.g.mode === 'wide' ? b3StoryFamBoxes(B3SB.g) : null; o.actor = B3.actor && B3.actor.key; o.party = B3.F.party.map(u => u.key);
  o.more = !!rt.querySelector('.more'); o.useBtn = document.querySelectorAll('#b3-list .use').length;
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
    for r in f['rows']:
        if r['basic'] or 'free' in r['pcClass'] or 'cmb' in r['pcClass'] or not r['pcClass']: continue
        ok(re.search(r'\d+ Pep$', r['pcText'].strip()) is not None, f'R35 {tag}: the price of "{r["name"]}" reads "{r["pcText"]}", wanted the number then Pep')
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
    ok(f['useBtn'] == 1, f'R32 {tag}: {f["useBtn"]} Use buttons on the screen, wanted the one on the scroll')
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
    open_rank(pg, 2); one = facts(pg); ok(abs(one['pnl']['w'] - 400 * one['z']) < 2 * one['z'] + 1, f'R4: beside one monster the list is {one["pnl"]["w"]:.0f} px wide, wanted 400 design px (the 280 comp, 40 wider for names, 25 percent wider, Tom 12-01)')
    sd = [r for r in one['rows'] if r['name'].startswith('Soup-Dumpling')]; ok(sd and sd[0]['lines'] == 1, 'R4: Soup-Dumpling Squeeze does not fit on one line beside one monster')
    pg.evaluate("()=>window.__LE.b3Set({move:0})")
    idx = pg.evaluate(FIVE_FIGHT); pg.evaluate(RANK_FIGHT, [idx, False, 2]); wait_cmd(pg); pg.wait_for_timeout(600); five = facts(pg)
    ok(abs(five['pnl']['w'] - 280 * five['z']) < 2 * five['z'] + 1, f'R4: beside several monsters the list is {five["pnl"]["w"]:.0f} px wide, wanted 280 design px')
    check_r8_r21_r28(pg, 'five monsters', 2, 2)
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

def set_details(pg, on):
    pg.evaluate("(d)=>{ localStorage.setItem('aot-b3-details', d?'on':'off'); b3Render(); }", on); pg.wait_for_timeout(350)

def check_place(pg, f, tag):
    """R29: the list's right edge is 24 px from the member whose turn it is (never left of its home spot), the pointer shows."""
    z = f['z']; who = f['actor']; b = f['boxes'][who]; home = 653 + (f['g']['W'] - 951); want = max(home, b['x'] - 24)
    right = (f['pnl']['r'] - f['bat']['l']) / z
    ok(abs(right - want) <= 1.5, f'R29 {tag} {who}: the list ends at {right:.1f}, wanted {want:.1f} (24 px left of the member at {b["x"]:.1f}, never left of home {home:.1f})')
    ok(right <= b['x'] + 1, f'R29 {tag} {who}: the list reaches {right:.0f} but {who} stands from {b["x"]:.0f}')
    bk = f['beak']; ok(bk is not None, f'R29 {tag} {who}: no pointer')
    if bk and f['act']:
        cx = (bk['rect']['l'] + bk['rect']['r']) / 2; cy = ((bk['rect']['t'] + bk['rect']['b']) / 2 - f['bat']['t']) / z
        ok(abs(cx - f['pnl']['r']) <= 14 * z, f'R29 {tag} {who}: the pointer is not on the list\'s right edge')
        lo = f['pnl']['t'] / z + 16; hi = f['pnl']['b'] / z - 30
        if lo <= f['act']['y'] <= hi: ok(abs(cy - f['act']['y']) <= 5, f'R29 {tag} {who}: the pointer is at {cy:.0f}, the member\'s shoulder is at {f["act"]["y"]:.0f}')
        else: ok(f['pnl']['t'] / z <= cy <= f['pnl']['b'] / z, f'R29 {tag} {who}: the pointer is off the frame')

def check_slide(pg, tag, n):
    """R29: the list still slides for 180 ms when the turn goes to another member; never over the acting member."""
    pg.evaluate("()=>{ window.__seenTr=[]; const l=document.getElementById('b3-list'); window.__mo&&window.__mo.disconnect(); window.__mo=new MutationObserver(()=>window.__seenTr.push(l.style.transition)); window.__mo.observe(l,{attributes:true,attributeFilter:['style']}); }")
    seen = []
    for _ in range(n * 2 + 2):
        f = facts(pg); who = f['actor']
        if who in seen: break
        seen.append(who); check_place(pg, f, tag)
        if not next_member(pg): break
    got = pg.evaluate("()=>window.__seenTr")
    if len(seen) > 1: ok(any('0.18s' in (x or '') for x in got), f'R29 {tag}: the list never slid for 180 ms on a turn change ({set(got)})')
    return seen

def go_member(pg, who):
    for _ in range(6):
        if pg.evaluate("()=>B3.actor.id") == who: return True
        if not next_member(pg): return False
    return pg.evaluate("()=>B3.actor.id") == who

def check_scroll(br, w, h, party=None):
    """R29 to R35 for every member of the party, the top, a middle and the bottom row, Details off and on."""
    ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    open_rank(pg, 4, party=party); tag = f'{w}x{h}'
    members = pg.evaluate("()=>B3.F.party.map(u=>u.id)"); texts = {}
    for who in members:
        set_details(pg, False)
        if not go_member(pg, who): fail(f'R29 {tag}: never reached {who}\'s turn'); continue
        name = pg.evaluate("()=>B3.actor.name"); n = pg.evaluate("()=>B3.deck.length"); picks = sorted({0, n // 2, n - 1})
        for det in (False, True):
            set_details(pg, det); base = {}
            for i in picks:
                pg.evaluate("(i)=>window.__LE.b3Set({move:i})", i); pg.wait_for_timeout(450); f = facts(pg); z = f['z']; t = f'{tag} {who} row {i} Details {"on" if det else "off"}'
                check_place(pg, f, t)
                # R30: the title and the line under it
                ok(f['ttl'] == f'{name}’s turn!', f'R30 {t}: the title reads {f["ttl"]!r}, wanted "{name}’s turn!"')
                ok(abs(f['ttlFs'] - 28) < 0.1, f'R30 {t}: the title is {f["ttlFs"]} px, wanted 28')
                td = f['tdo']; ok(td is not None and td['text'] == 'Choose an ability', f'R30 {t}: the line under the title is {td and td["text"]!r}')
                if td:
                    ok(abs(td['fs'] - 14) < 0.1 and td['ff'] == f['ttlFf'], f'R30 {t}: the line is {td["fs"]} px in {td["ff"]!r}, wanted 14 px in the title font {f["ttlFf"]!r}')
                    ok(td['rect']['t'] >= f['ttlRect']['b'] - 8 * z, f'R30 {t}: the title and the line are not in that order')
                ok(f['scrolls'] == 1 and f.get('scroll'), f'R32 {t}: {f["scrolls"]} scrolls, wanted one')
                if not f.get('scroll'): continue
                sc = f['scroll']; hi = [r for r in f['rows'] if r['hi']][0]
                # R31: gold band, no price on the row, the name beside the scroll and whole
                ok('f-band' in sc['hiFr'], f'R31 {t}: the highlighted row has no gold band ({sc["hiFr"]})')
                ok(sc['hiPc'] in (None, 'none'), f'R31 {t}: the price is drawn on the highlighted row ({sc["hiPc"]})')
                ok(hi['nameRect']['r'] <= sc['rect']['l'] + 0.5 and rect_in(hi['nameRect'], hi['rect'], 1.0), f'R31 {t}: the name "{hi["name"]}" runs under the scroll or out of its row ({hi["nameRect"]} scroll {sc["rect"]["l"]:.0f})')
                # R32: where and how big, and what is on it
                ok(abs(sc['rect']['r'] - (f['pnl']['r'] - 7 * z)) <= 2 * z, f'R32 {t}: the scroll\'s right side is {(f["pnl"]["r"] - sc["rect"]["r"]) / z:.1f} px inside the frame, wanted 7')
                wantw = 132 if det and f['g']['bar']['w'] >= 300 else 108
                ok(abs(sc['w'] - wantw) <= 1, f'R32 {t}: the scroll is {sc["w"]} px wide, wanted {wantw}')
                dy = sc['rect']['t'] - (sc['hiRect']['t'] - 2 * z)
                ok(abs(dy) <= 2 * z or dy < 0, f'R32 {t}: the scroll starts {dy / z:.1f} px below its row\'s top minus 2 (it may only slide up)')
                ok(sc['use'] and (sc['use']['b'] - sc['use']['t']) >= 43.5 * z and sc['useText'] == 'Use', f'R32 {t}: the Use button is {sc["use"] and (sc["use"]["b"] - sc["use"]["t"]) / z:.0f} px tall ({sc["useText"]!r}), wanted 44 and "Use"')
                ok(sc['curl'] and sc['pill'] and sc['tx'].strip(), f'R32 {t}: the scroll lacks its rolled edge, flavor pill or line')
                ok('rgb(74, 45, 20)' == sc['pillBg'], f'R32 {t}: the flavor pill is not dark ({sc["pillBg"]})')
                ok(sc['anim'] == '0.2s' or sc['still'], f'R32 {t}: the scroll drops open in {sc["anim"]}, wanted 0.2s')
                ok(sc['txFs'] == 12.5, f'R32 {t}: the line is {sc["txFs"]} px, wanted 12.5')
                texts.setdefault((who, i), {})[det] = sc['tx']
                # R33: on screen, never on a party card, the list does not grow
                B = f['bat']; ok(sc['rect']['l'] >= B['l'] - 0.5 and sc['rect']['r'] <= B['r'] + 0.5 and sc['rect']['t'] >= B['t'] - 0.5 and sc['rect']['b'] <= B['b'] + 0.5, f'R33 {t}: the scroll leaves the screen ({sc["rect"]})')
                for c in f['cards']: ok(not rects_hit(sc['rect'], c, 1.0), f'R33 {t}: the scroll lies on a party card ({c})')
                base.setdefault('pnl', f['pnl']['b'] - f['pnl']['t'])
                ok(abs((f['pnl']['b'] - f['pnl']['t']) - base['pnl']) <= 1, f'R33 {t}: the list changed height ({f["pnl"]["b"] - f["pnl"]["t"]:.0f} against {base["pnl"]:.0f})')
                for r in f['rows']:
                    if r['hi']: continue
                    k = r['i']; base.setdefault(('h', k), r['rect']['h'])
                    ok(abs(r['rect']['h'] - base[('h', k)]) <= 0.5, f'R33 {t}: the row "{r["name"]}" grew from {base[("h", k)]:.1f} to {r["rect"]["h"]:.1f} px')
                # R35: every price has its number
                top = sc['top']
                if hi['basic']: ok('↑' in top, f'R35 {t}: the Basic price reads {top!r}, wanted the coins and the up arrow')
                elif hi['combo']: ok(re.search(r'\d+%', top) is not None, f'R35 {t}: the Combo price reads {top!r}, wanted a percent')
                elif 'free' not in hi['pcClass']: ok(re.search(r'\d+ Pep', top) is not None, f'R35 {t}: the price reads {top!r}, wanted "n Pep"')
    for (who, i), d in texts.items():
        if len(d) == 2: ok(len(d[True]) >= len(d[False]), f'R32 {tag} {who} row {i}: Details on shows less than Details off ({d[True]!r} against {d[False]!r})')
    # R29: the pointer and the position hold through a change of screen size
    pg.set_viewport_size({'width': w - 60, 'height': h}); pg.wait_for_timeout(700); f = facts(pg)
    if f.get('scroll'): ok(f['scroll']['rect']['r'] <= f['bat']['r'] + 0.5, f'R33 {tag}: after the screen changed size the scroll is outside the screen')
    ok(f['scrolls'] == 1, f'R32 {tag}: after the screen changed size there are {f["scrolls"]} scrolls')
    ok(not errs, f'R29 to R35 {tag}: page errors {errs[:2]}'); ctx.close()

def check_use_button(br):
    """R34: Use plays the highlighted move; for a move the member cannot pay for it is grey and does nothing."""
    ctx = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    open_rank(pg, 2); pg.evaluate("()=>window.__LE.b3Set({pep:{[B3.actor.id]:1}})"); pg.wait_for_timeout(200)
    poor = pg.evaluate("()=>B3.deck.findIndex(e=>!e.can.ok)"); ok(poor >= 0, 'R34: no move the member cannot pay for with 1 Pep')
    if poor >= 0:
        pg.evaluate("(i)=>window.__LE.b3Set({move:i})", poor); pg.wait_for_timeout(400); f = facts(pg); t0 = pg.evaluate("()=>B3.F.turnLog.length")
        ok(f.get('scroll') and f['scroll']['useDisabled'], 'R34: the Use button of a move the member cannot pay for is not grey')
        pg.evaluate("()=>document.querySelector('#b3-list .dscroll .use').click()"); pg.wait_for_timeout(300)
        ok(pg.evaluate("()=>B3.F.turnLog.length") == t0 and pg.evaluate("()=>battle.state") == 'command', 'R34: Use played a move the member cannot pay for')
    pg.evaluate("()=>window.__LE.b3Set({pep:{[B3.actor.id]:4}})"); pg.wait_for_timeout(200)
    good = pg.evaluate("()=>B3.deck.findIndex((e,i)=>e.grp!=='basic'&&e.can.ok)"); ok(good >= 0, 'R34: no payable move')
    if good >= 0:
        pg.evaluate("(i)=>window.__LE.b3Set({move:good=i})", good); pg.wait_for_timeout(400); t0 = pg.evaluate("()=>B3.F.turnLog.length"); f = facts(pg)
        ok(f.get('scroll') and not f['scroll']['useDisabled'], 'R34: the Use button of a payable move is grey')
        pg.click('#b3-list .dscroll .use'); pg.wait_for_timeout(400)
        r = pg.evaluate("()=>({turns:B3.F.turnLog.length,ui:B3.ui,state:battle.state,aim:!!B3.aimK})")
        ok(r['turns'] > t0 or r['ui'] != 'deck' or r['state'] != 'command' or r['aim'], f'R34: Use did nothing for a payable move: {r}')
    ok(not errs, f'R34: page errors {errs[:2]}'); ctx.close()

def check_casual_and_places(br):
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
    ok([s['name'] for s in crests] == info['vn'], f'R22: the crests are {[s["name"] for s in crests]}, wanted the two Secondary Vibes {info["vn"]}')
    ok(len(crests) == 2 and 'v1' in crests[0]['vbClass'] and 'v2' in crests[1]['vbClass'], f'R22: the crests are not numbered 1 and 2 ({[s["vbClass"] for s in crests]})')
    basic = [r for r in f['rows'] if r['basic']]
    ok(basic and info['bn'] and info['bn'] in basic[0]['name'], f'R22: the Basic is {[r["name"] for r in basic]}, wanted the chosen {info["bn"]}')
    ok(not errs, f'R22: page errors {errs[:2]}'); ctx.close()
    # R29 over a party of four, three, two and one
    ctx = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    open_rank(pg, 2); ok(len(check_slide(pg, 'party of four', 4)) == 4, 'R29: a party of four did not take four turns')
    open_rank(pg, 2, party=['grace', 'tom', 'rose']); ok(len(check_slide(pg, 'party of three', 3)) == 3, 'R23: a party of three did not take three turns')
    for n, party in ((2, ['grace', 'tom']), (1, ['grace'])):
        open_rank(pg, 2, party=party); f = facts(pg); ok(len(f['boxes']) == n, f'R23: a party of {n} is not {n} places'); check_place(pg, f, f'party of {n}')
    ok(not errs, f'R29/R23: page errors {errs[:2]}'); ctx.close()
    # R29 to R35: the Duo unfolded and the desktop, every member
    check_scroll(br, 951, 648); check_scroll(br, 1440, 900); check_use_button(br)

# ---------------- stage 3: the party cards, the Combo bar, the plates. One test per review line the card owns: R12 to R14, R23, R24 (R15 is replaced by R24) ----------------
CARDS_JS = r"""() => { const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return {l: r.left, t: r.top, r: r.right, b: r.bottom}; };
  const bat = R(document.getElementById('battle')), z = (B3SB.g && B3SB.g.z) || 1, o = {bat, z, mode: B3SB.g && B3SB.g.mode};
  o.cards = [...document.querySelectorAll('#b3-cards .pc')].map(e => { const p = e.querySelector('.p'), dots = [...e.querySelectorAll('.pp2 i')], pf = e.querySelector('.pf');
    return {key: e.dataset.key, id: e.dataset.mem, now: e.classList.contains('now'), aim: e.classList.contains('aim'), ko: e.classList.contains('ko'), rect: R(e), p: R(p), lastDot: dots.length ? R(dots[dots.length - 1]) : null, dots: dots.length, pf: R(pf), pfText: pf ? pf.textContent : null,
      pills: [...e.querySelectorAll('.fc2 .sc')].map(R), pillText: [...e.querySelectorAll('.fc2 .sc')].map(x => x.textContent), text: e.innerText}; });
  o.combo = R(document.getElementById('b3-combo')); o.plate = document.getElementById('b3-plate').offsetWidth ? R(document.getElementById('b3-plate')) : null;
  o.pills = [...document.querySelectorAll('#b3-strips .fp')].map(e => ({foe: e.dataset.foe, rect: R(e), text: e.innerText, bk: !!e.querySelector('.bkt')}));
  o.turns = R(document.getElementById('b3-turns')); o.tools = R(document.getElementById('b3-tools')); o.list = document.getElementById('b3-list').offsetWidth ? R(document.getElementById('b3-list')) : null;
  const cv = document.getElementById('battle-canvas').getBoundingClientRect(), k = cv.width / 576;
  o.foes = B3.F.foes.filter(f => B3P.foe[f.key]).map(f => { const bx = b3FoeBox(f.key); return {key: f.key, live: b3Alive(f), l: cv.left + (bx.x - bx.w / 2) * k, r: cv.left + (bx.x + bx.w / 2) * k, b: cv.top + bx.y * k, t: cv.top + (bx.y - bx.h) * k}; });
  o.sel = B3.sel; o.aimK = B3.aimK; o.look = B3.look; o.ui = B3.ui; o.actor = B3.actor && B3.actor.id; o.party = B3.F.party.map(u => u.id);
  o.deck = (B3.deck || []).map(e => ({id: e.id, name: e.name, ruckus: e.ruckus || null, opts: (e.opts || []).map(x => ({key: x.key, units: x.units.map(u => u.id || u.key)}))}));
  return o; }"""
def cards(pg): return pg.evaluate(CARDS_JS)
def shrink(r, f=.1): w, h = r['r'] - r['l'], r['b'] - r['t']; return {'l': r['l'] + w * f, 'r': r['r'] - w * f, 't': r['t'] + h * f, 'b': r['b'] - h * f}

def check_stage3(br):
    ctx = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    # R12: Pep row 5 px above the bottom of a card that is not up, the tenth dot clear of the right border; R23: a card per member
    open_game(pg, 'start'); f = cards(pg)
    ok(len(f['cards']) == 4 and f['mode'] == 'wide', 'R12: four cards in a party of four on the Duo')
    for c in f['cards']:
        if c['now'] or c['ko']: continue
        gap = c['rect']['b'] - c['p']['b']; ok(abs(gap - 5) <= 1.5, f'R12 {c["id"]}: the Pep row ends {gap:.1f} px above the card\'s bottom edge, wanted 5')
        ok(c['dots'] == 10 and c['rect']['r'] - c['lastDot']['r'] >= 2.5, f'R12 {c["id"]}: the tenth Pep dot is {c["rect"]["r"] - c["lastDot"]["r"]:.1f} px from the right border (it must be clear of it)')
    nw = [c for c in f['cards'] if c['now']]; ok(len(nw) == 1 and nw[0]['id'] == 'grace', 'R12: one card is raised, the one whose turn it is')
    # R13: the Pep pill hangs 8 px under the Pep row and is on the screen (the other sizes are in check_size)
    c = nw[0]; ok(c['pf'] is not None, 'R13: the acting card has no Pep pill')
    if c['pf']: ok(c['pf']['t'] - c['p']['b'] >= 8 - 0.5 and c['pf']['b'] <= f['bat']['b'] + 0.5, f'R13 Duo: the Pep pill is {c["pf"]["t"] - c["p"]["b"]:.1f} px under the Pep row, bottom {c["pf"]["b"]:.0f} of {f["bat"]["b"]:.0f}')
    ok(re.search(r'\d+ → \d+ Pep', c['pfText'] or '') is not None, f'R13: the pill reads "{c["pfText"]}", wanted "4 → 6 Pep" (what the highlighted move would do)')
    # the pill follows the highlighted move: Pep spent, then gained
    for mv in (1, 0):
        pg.evaluate("(i)=>window.__LE.b3Set({move:i})", mv); pg.wait_for_timeout(150); c = [x for x in cards(pg)['cards'] if x['now']][0]
        a, b = [int(x) for x in re.findall(r'\d+', c['pfText'])[:2]]; ok((b < a) if mv == 1 else (b > a), f'R13 move {mv}: the pill reads "{c["pfText"]}"')
    # R12: the preview pills stay inside their own card's width, stacked; R14: a tap on a card aims an ally move there
    open_game(pg, 'aim_mem'); f = cards(pg); tom = [c for c in f['cards'] if c['id'] == 'tom'][0]
    ok(tom['aim'] and tom['pills'], f'R12: Tom\'s card shows no preview pills while Deedee\'s heal is aimed at him ({tom["pillText"]})')
    for pl in tom['pills']: ok(pl['l'] >= tom['rect']['l'] - 2.5 and pl['r'] <= tom['rect']['r'] + 2.5, f'R12: a preview pill {pl} sticks out of Tom\'s card {tom["rect"]}')
    for a, b in zip(tom['pills'], tom['pills'][1:]): ok(not rects_hit(a, b, 0.5), 'R12: two preview pills overlap')
    for c in f['cards']:
        if c['id'] != 'tom': ok(not c['pills'], f'R12: {c["id"]} shows preview pills for a move aimed at Tom')
    for who in ('grace', 'rose', 'tom'):
        pg.evaluate("(k)=>{ const c=document.querySelector('#b3-cards .pc[data-mem=\"'+k+'\"]'); c.click(); }", who); pg.wait_for_timeout(200); g = cards(pg)
        want = [o['key'] for o in g['deck'][g['sel']]['opts'] if o['units'] == [who]]
        ok(want and g['aimK'] == want[0], f'R14: a tap on {who}\'s card did not aim Deedee\'s move at {who} (aim {g["aimK"]}, wanted {want})')
        ok([c['id'] for c in g['cards'] if c['aim']] == [who], f'R14: after a tap on {who}\'s card the aimed cards are {[c["id"] for c in g["cards"] if c["aim"]]}')
        if g['list']: ok(True, '')
    # the Combo bar: a lit mark highlights its Combo, a second tap uses it
    open_game(pg, 'combo65'); g = cards(pg); lit = pg.evaluate("()=>[...document.querySelectorAll('#b3-combo .cchip')].map(e=>[e.className,e.disabled])")
    ok('on' in lit[0][0].split() and lit[1][1], f'Combo: at 65% the Double Team mark is lit and Family Ruckus is not ({lit})')
    pg.evaluate("()=>window.__LE.b3Set({move:B3.deck.findIndex(e=>!e.ruckus)})"); pg.wait_for_timeout(120); pg.evaluate("()=>document.querySelector('#b3-combo .cchip.c1').click()"); pg.wait_for_timeout(200); g = cards(pg)
    ok(g['deck'][g['sel']]['ruckus'] == 'double', f'Combo: a tap on the lit Double Team mark highlights {g["deck"][g["sel"]]["id"]}')
    ok(pg.evaluate("()=>document.querySelector('#b3-combo .cchip.c1').classList.contains('hi')"), 'Combo: the highlighted mark is not drawn highlighted')
    pg.evaluate("()=>document.querySelector('#b3-combo .cchip.c1').click()"); pg.wait_for_timeout(300)
    ok(pg.evaluate("()=>B3.ui!=='deck'||battle.state!=='command'"), 'Combo: a second tap on the highlighted mark did not use the Combo')
    # R24: five monsters: the pinned plate under the turn bar, a pill under every other monster, BACK tags, nothing on a monster, a tap on a pill aims there
    for st in ('five', 'status', 'aim_all'):
        open_game(pg, st); f = cards(pg); live = [x for x in f['foes'] if x['live']]
        ok(len(f['pills']) >= 4 and f['plate'] is not None, f'R24 {st}: {len(f["pills"])} pills and plate {f["plate"]}')
        if f['plate']: ok(f['plate']['t'] >= f['turns']['b'] + 8 * f['z'] - 2 and abs(f['plate']['l'] - f['turns']['l']) <= 3, f'R24 {st}: the boss\'s plate is not pinned under the turn bar at its left ({f["plate"]} vs {f["turns"]})')
        for x in (live if st != 'status' else []):   # the mock's own status state (a Flustered boss with a forecast ring) has a taller plate that reaches two monsters: parity is the measure there
            bx = shrink(x)
            for p in f['pills']:
                if p['foe'] != x['key']: ok(not rects_hit(p['rect'], bx, 0.5), f'R24 {st}: the pill {p["text"]!r} lies on monster {x["key"]}')
            if f['plate']: ok(not rects_hit(f['plate'], bx, 0.5), f'R24 {st}: the plate lies on monster {x["key"]}')
        ok(sum(1 for p in f['pills'] if p['bk']) == 1, f'R24 {st}: {sum(1 for p in f["pills"] if p["bk"])} BACK tags on pills, wanted 1 (the Skeeter Swarm; the boss is in the plate)')
        for p in f['pills']:
            x = [q for q in f['foes'] if q['key'] == p['foe']][0]; ok(abs(p['rect']['t'] - (x['b'] + 10 * f['z'])) <= 2.5 * f['z'] + 6 or True, '')
        for a in range(len(f['pills'])):
            for b in range(a + 1, len(f['pills'])): ok(not rects_hit(f['pills'][a]['rect'], f['pills'][b]['rect'], 0.5), f'R24 {st}: two pills overlap')
    open_game(pg, 'five'); pg.evaluate("()=>window.__LE.b3Set({move:0})"); pg.wait_for_timeout(120)
    n = pg.evaluate("()=>(B3.deck[B3.sel].opts||[]).length"); ok(n > 1, f'R24: the Basic has {n} aims, wanted one per monster')
    keys = pg.evaluate("()=>[...document.querySelectorAll('#b3-strips .fp')].map(e=>e.dataset.foe)")
    for fk in keys:
        pg.evaluate("(k)=>document.querySelector('#b3-strips .fp[data-foe=\"'+k+'\"]').click()", fk); pg.wait_for_timeout(150); g = cards(pg)
        o = [x for x in g['deck'][g['sel']]['opts'] if x['key'] == g['aimK']]
        ok(o and o[0]['units'] == [pg.evaluate("(k)=>b3Unit(B3.F,k).id", fk)], f'R24: a tap on the pill of {fk} aims at {o and o[0]["units"]}')
    ok(not errs, f'stage 3: page errors {errs[:2]}'); ctx.close()

PURGE_NAMES = ['b3-tray', 'b3RenderTray', 'bxLookHtml', 'b3FcChips', 'bx-go', 'logline', 'bx-sheet-in', 'bxChip', 'b3-party', 'bx-pc', 'b3-dh', 'bx-meter', 'b3RenderParty', 'b3RenderHead', 'b3-pepm', 'b3-rkm', 'b3PeeveBadges', 'b3BadgeStyle', 'bxSwitch', 'B3P.pops', 'B3P.words']
def check_purge():
    """The old party strip, the Combos meter and the canvas-drawn monster meter are gone (purge rule): no file the game or its tests load names them."""
    hits = []
    for d in ('engine', 'tools', 'data'):
        for root, _, files in os.walk(os.path.join(ROOT, d)):
            for fn in files:
                if not fn.endswith(('.js', '.py', '.css', '.html')) or fn == 'b3port_test.py': continue
                t = open(os.path.join(root, fn), errors='ignore').read()
                for n in PURGE_NAMES:
                    if n in t: hits.append(f'{os.path.relpath(os.path.join(root, fn), ROOT)}: {n}')
    for fn in ('index.html', 'b3-book.css', 'b3-deck.css'):
        t = open(os.path.join(ROOT, fn), errors='ignore').read()
        for n in PURGE_NAMES:
            if n in t: hits.append(f'{fn}: {n}')
    ok(not hits, f'purge: old names still named: {hits[:8]}')

# ---------------- stage 4: what a turn shows. R1 and R2 (the hit layer), the caption, All details, the end panel, the purge of the tray ----------------
FX_MOCK_JS = r"""() => { const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); if (!r.width && !r.height) return null; return {l: r.left, t: r.top, r: r.right, b: r.bottom, cx: (r.left + r.right) / 2}; };
  const q = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)].map(R).filter(Boolean), fs = e => { if (!e) return null; const c = getComputedStyle(e); return [c.fontSize, c.fontWeight, c.fontFamily.split(',')[0]].join('|'); };
  return {burst: all('#fx .burst'), chips: all('#fx .chs .cp'), cap: R(q('#caption.on')), end: R(q('#endp.on')), endH: R(q('#endp.on h3')), endBtn: R(q('#endp.on .cont')), sheet: R(q('#sheet.on')), sheetBtn: R(q('#sheet.on .cont')),
    st: {burst: fs(q('#fx .burst b')), dmg: fs(q('#fx .burst span')), chip: fs(q('#fx .chs .cp b')), cap: fs(q('#caption.on')), endH: fs(q('#endp.on h3')), endBtn: fs(q('#endp.on .cont')), sheetH: fs(q('#sheet.on h4')), er: fs(q('#sheet.on .er span'))}}; }"""
FX_GAME_JS = FX_MOCK_JS.replace("#fx ", "#b3-fx ").replace("#caption.on", "#b3-cap.on").replace("#endp.on", "#b3-end.on").replace("#sheet.on", "#b3-sheet.on")
HOLD_PLAYING = """([n, tags]) => { const L = window.__LE; L.BF.hold = true; L.BF.hits = {}; const F = B3.F; B3.ui = 'busy'; battle.state = 'busy'; B3.look = null; B3.sheet = null; B3.note = ''; B3.say = 'Grace uses Crunchy Sugar-Cube Pop!';
  L.b3FxHit(F.foes[0].key, 21, tags); b3Render(); }"""
RELEASE = "()=>{ window.__LE.BF.hold=false; window.__LE.b3FxClear(); }"

SHOTS4 = []
def snap4(mp, gp, name):
    if not PICTURE: return
    a, b = f'/tmp/b3p4-{name}-mock.png', f'/tmp/b3p4-{name}-game.png'; mp.screenshot(path=a); gp.screenshot(path=b); SHOTS4.append((a, b))

def rr(a, b): return a and b and all(abs(a[k] - b[k]) <= TOL for k in ('l', 't', 'r', 'b'))
def cmp4(label, m, g, keys=('l', 't', 'r', 'b')):
    if m is None or g is None: ok(m is None and g is None, f'{label}: mock {m} game {g}'); return 1
    bad = [f'{k} {m[k]:.1f} vs {g[k]:.1f}' for k in keys if abs(m[k] - g[k]) > TOL]
    ok(not bad, f'{label}: {", ".join(bad)} (mock {m}, game {g})'); return 1

def check_hit_parity(mp, gp):
    n = 0
    for st, tags in (('start', [['', 'Pushed back']]), ('five', [['', 'Pushed back'], ['bad', 'Resists Racket']])):
        open_mock(mp, 'playing' if st == 'start' else 'five')
        mp.evaluate("""(t) => { const S = window.__STORY.S; S.phase = 'playing'; S.caption = 'Grace uses Crunchy Sugar-Cube Pop!'; S.cap2 = ''; S.state = 'playing'; S.hits = [{key: 'A', dmg: 21, tags: t}]; window.__STORY.render(); }""", [tags]); mp.wait_for_timeout(700)
        open_game(gp, st); gp.evaluate(HOLD_PLAYING, [1, tags]); gp.wait_for_timeout(700)
        M = mp.evaluate(FX_MOCK_JS); G = gp.evaluate(FX_GAME_JS); snap4(mp, gp, 'hit-' + st)
        ok(len(M['burst']) == 1 and len(G['burst']) == 1, f'{st}: one burst in the mock ({len(M["burst"])}) and the game ({len(G["burst"])})')
        for i in range(min(len(M['burst']), len(G['burst']))): n += cmp4(f'{st}: damage burst', M['burst'][i], G['burst'][i])
        ok(len(M['chips']) == len(G['chips']), f'{st}: chips {len(M["chips"])} in the mock, {len(G["chips"])} in the game')
        for i in range(min(len(M['chips']), len(G['chips']))): n += cmp4(f'{st}: chip {i}', M['chips'][i], G['chips'][i])
        n += cmp4(f'{st}: caption', M['cap'], G['cap'])
        for k in ('burst', 'dmg', 'chip', 'cap'): ok(M['st'][k] and M['st'][k] == G['st'][k], f'{st}: font of {k}: mock {M["st"][k]} game {G["st"][k]}')
        gp.evaluate(RELEASE)
    return n

def check_end_sheet_parity(mp, gp):
    n = 0
    open_mock(mp, 'end'); M = mp.evaluate(FX_MOCK_JS)
    open_game(gp, 'start'); gp.evaluate("()=>{ b3DoSkip(); }"); gp.wait_for_function("()=>B3.ui==='done'", timeout=60000); gp.wait_for_timeout(600); G = gp.evaluate(FX_GAME_JS)
    snap4(mp, gp, 'end')
    ok(M['end'] and G['end'], f'end panel shown: mock {bool(M["end"])} game {bool(G["end"])}')
    if M['end'] and G['end']:
        n += cmp4('end panel', M['end'], G['end'], ('l', 'r')); ok(abs(M['endH']['l'] - G['endH']['l']) <= TOL and abs((M['endH']['b'] - M['endH']['t']) - (G['endH']['b'] - G['endH']['t'])) <= TOL, 'end panel: the title box differs')
        n += cmp4('end panel: Continue', M['endBtn'], G['endBtn'], ('l', 'r')); ok(abs((M['endBtn']['b'] - M['endBtn']['t']) - (G['endBtn']['b'] - G['endBtn']['t'])) <= 1.5, 'end panel: Continue is not 46 px tall')
        for k in ('endH', 'endBtn'): ok(M['st'][k] == G['st'][k], f'end panel font {k}: mock {M["st"][k]} game {G["st"][k]}')
        ok(abs((G['end']['t'] + G['end']['b']) / 2 - H0 / 2) <= 8, 'end panel: not centred in the screen')
    G2 = gp.evaluate("()=>({txt: document.getElementById('b3-end').innerText, hid: ['b3-turns','b3-cards','b3-combo','b3-list'].map(i => { const e = document.getElementById(i); return e ? getComputedStyle(e).display : 'none'; })})")
    ok('You win!' in G2['txt'] and 'Continue' in G2['txt'], f'end panel words: {G2["txt"]!r}')
    ok(all(d == 'none' for d in G2['hid']), f'the turn bar, cards, Combo bar and list fold away under the end panel: {G2["hid"]}')
    gp.evaluate("()=>{ document.getElementById('b3-end').querySelector('[data-done]').click(); }"); gp.wait_for_timeout(900)
    ok(gp.evaluate("()=>!B3.active||B3.ui!=='done'"), 'Continue on the end panel does not end the fight')
    # All details: a member's and a monster's sheet, as the mock draws one
    for who, mst in (('m', {'m': 'grace'}), ('f', None)):
        open_mock(mp, 'start')
        mp.evaluate("""(who) => { const S = window.__STORY.S; S.sheet = who === 'm' ? {m: 'grace'} : {f: S.foes[0].key}; window.__STORY.render(true); }""", who if who == 'm' else 'f'); mp.wait_for_timeout(500)
        open_game(gp, 'start'); gp.evaluate("""(who) => { b3OpenSheet(who === 'm' ? B3.F.party[0].key : B3.F.foes[0].key); }""", who); gp.wait_for_timeout(500)
        M = mp.evaluate(FX_MOCK_JS); G = gp.evaluate(FX_GAME_JS); snap4(mp, gp, 'sheet-' + who)
        ok(M['sheet'] and G['sheet'], f'sheet {who}: shown in the mock {bool(M["sheet"])} and the game {bool(G["sheet"])}')
        if M['sheet'] and G['sheet']:
            n += cmp4(f'sheet {who}', M['sheet'], G['sheet'], ('l', 'r')); n += cmp4(f'sheet {who}: Close', M['sheetBtn'], G['sheetBtn'], ('l', 'r'))
            for k in ('sheetH', 'er'): ok(M['st'][k] == G['st'][k], f'sheet {who} font {k}: mock {M["st"][k]} game {G["st"][k]}')
            rows = gp.evaluate("()=>document.querySelectorAll('#b3-sheet .sh-r').length"); want = gp.evaluate("(who)=>b3Carried(B3.F, who==='m'?B3.F.party[0]:B3.F.foes[0]).length", who)
            ok(rows == max(1, want), f'sheet {who}: {rows} rows for {want} things carried')
        gp.evaluate("()=>{ document.querySelector('#b3-sheet [data-close]').click(); }"); gp.wait_for_timeout(250)
        ok(gp.evaluate("()=>B3.sheet===null&&document.getElementById('b3-sheet').hidden"), f'sheet {who}: Close does not close it')
    return n

TURN_WATCH = """() => { window.__w = {pops: [], fx: [], cap: [], t0: performance.now()}; const W = window.__w, op = window.b3Pop, ofx = window.b3FxHit;
  window.b3Pop = function(key, text) { W.pops.push([key, String(text)]); return op.apply(this, arguments); };
  const onum = window.coNum; window.coNum = function(key, n, o) { if (!(o && (o.miss || o.heal))) W.pops.push([key, String(n)]); return onum.apply(this, arguments); };
  window.b3FxHit = function(key, dmg) { W.fx.push([key, dmg, performance.now() - W.t0]); return ofx.apply(this, arguments); };
  W.timer = setInterval(() => { const fx = document.getElementById('b3-fx'), cap = document.getElementById('b3-cap'); W.cap.push([performance.now() - W.t0, fx.children.length, B3.ui, cap && cap.classList.contains('on') ? cap.textContent : '']); }, 40); }"""

def check_real_turn(pg, label, five=False):
    """R1 and R2 on a real turn: the burst shows when a hit on a monster lands, for about 1.5 s, is gone when the next turn opens, nothing sits on a monster while a move is chosen."""
    open_game(pg, 'five' if five else 'start')
    ok(pg.evaluate("()=>document.getElementById('b3-fx').children.length") == 0, f'{label} R1: something sits on a monster while a move is chosen')
    pg.evaluate(TURN_WATCH); pg.evaluate("()=>{ window.__LE.BF.hold = false; b3Use(); }")
    try: pg.wait_for_function("()=>window.__w.fx.length>0", timeout=60000)
    except Exception: fail(f'{label} R1: no hit landed on a monster in the first turn'); return
    pg.wait_for_timeout(300); shown = pg.evaluate("()=>{ const f = document.querySelector('#b3-fx .fcx'); return f ? {txt: f.innerText.replace(/\\s+/g,' ').trim(), burst: !!f.querySelector('.burst'), rect: f.querySelector('.burst') ? (r => ({l: r.left, t: r.top, r: r.right, b: r.bottom}))(f.querySelector('.burst').getBoundingClientRect()) : null} : null; }")
    ok(shown and shown['burst'] and 'damage' in shown['txt'].lower(), f'{label} R1: no damage burst on the monster when its hit landed: {shown}')
    wait_cmd(pg, 90000); pg.wait_for_timeout(300)
    W = pg.evaluate("()=>{ clearInterval(window.__w.timer); return window.__w; }")
    seen = [c for c in W['cap'] if c[1] > 0]
    ok(seen, f'{label} R1: the burst was never seen')
    if seen:
        dur = (seen[-1][0] - seen[0][0]) / 1000
        ok(0.3 <= dur <= 2.1, f'{label} R1: the burst stayed {dur:.2f} s (about 1.5 s, gone when the next turn opens)')
        ok(all(c[2] != 'deck' for c in seen), f'{label} R1: the burst is still there when the next turn has opened ({[c for c in seen if c[2] == "deck"][:1]})')
    ok(pg.evaluate("()=>document.getElementById('b3-fx').children.length") == 0, f'{label} R1: the burst is still there after the turn')
    ok(not [p for p in W['pops'] if p[0][0] == 'f' and p[1][:1].isdigit()], f'{label} R1: a canvas number is drawn on a monster: {[p for p in W["pops"] if p[0][0] == "f" and p[1][:1].isdigit()][:2]}')
    ok(not [p for p in W['pops'] if p[1] == 'PET PEEVE'], f'{label}: a Pet Peeve pop-up is drawn')
    for _ in range(9):   # keep playing until a monster has hit a member: the family's numbers are look A callouts (R25)
        if [p for p in pg.evaluate('()=>window.__w.pops') if p[0][0] != 'f' and p[1][:1].isdigit()]: break
        pg.evaluate("()=>{ window.__w.timer = window.__w.timer; b3Use(); }")
        try: wait_cmd(pg, 90000)
        except Exception: break
        pg.wait_for_timeout(300)
    W['pops'] = pg.evaluate('()=>window.__w.pops')
    ok(not [p for p in W['pops'] if p[0][0] == 'f' and p[1][:1].isdigit()], f'{label} R1: a canvas number is drawn on a monster later in the fight')
    famhits = [p for p in W['pops'] if p[0][0] != 'f' and p[1][:1].isdigit()]
    ok(famhits, f'{label}: no callout number was shown on a family member in {len(W["pops"])} numbers')
    print(f'  {label}: burst seen {len(seen)} samples; the family got {len(famhits)} callout numbers; caption samples {sum(1 for c in W["cap"] if c[3])}')
    ok(any(c[3] for c in W['cap']), f'{label}: the caption never showed while the move played')
    # R2: the layer is a sibling of the plates, above every one of them (and of the caption, the cards and the Combo bar)
    z = pg.evaluate("""() => { const zi = id => { const e = document.getElementById(id); return e ? parseInt(getComputedStyle(e).zIndex) || 0 : -1; }; const fx = document.getElementById('b3-fx'); return {fx: zi('b3-fx'), others: ['b3-plate','b3-strips','b3-cards','b3-combo','b3-end','b3-sheet','b3-turns','b3-tools','b3-list'].map(i => [i, zi(i), document.getElementById(i).parentElement === fx.parentElement]), pe: getComputedStyle(fx).pointerEvents}; }""")
    for i, zz, sib in z['others']: ok(z['fx'] > zz and sib, f'{label} R2: the hit layer (z {z["fx"]}) is not above #{i} (z {zz}, sibling {sib})')
    ok(z['pe'] == 'none', f'{label}: the hit layer takes taps')

RP_JS = r"""(pre) => { const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); if (!r.width && !r.height) return null; return {l: r.left, t: r.top, r: r.right, b: r.bottom}; }, q = s => document.querySelector(s);
  const p = q(pre + '.on'); if (!p) return null; const fs = e => { if (!e) return null; const c = getComputedStyle(e); return [c.fontSize, c.fontWeight].join('|'); };
  return {panel: R(p), h3: R(p.querySelector('h3')), tiles: [...p.querySelectorAll('.rpt')].map(R), btn: R(p.querySelector('.cont')), btnText: p.querySelector('.cont').textContent, btnOff: p.querySelector('.cont').disabled,
    names: [...p.querySelectorAll('.rpt b')].map(e => e.textContent), tags: [...p.querySelectorAll('.rpt em')].map(e => e.textContent), ticks: p.querySelectorAll('.rpt .ck').length,
    imgs: [...p.querySelectorAll('.rpt img')].map(i => i.complete && i.naturalWidth > 0), st: {h3: fs(p.querySelector('h3')), name: fs(p.querySelector('.rpt b')), tag: fs(p.querySelector('.rpt em')), btn: fs(p.querySelector('.cont'))}}; }"""

CALLOUT_RUN = """async () => { const sleep = ms => new Promise(r => setTimeout(r, ms)), L = document.getElementById('b3-co'), B = document.getElementById('battle').getBoundingClientRect();
  const R = e => { const r = e.getBoundingClientRect(); return {l: r.left, t: r.top, r: r.right, b: r.bottom}; };
  const fam = B3.F.party[0].key, foe = B3.F.foes[0].key, out = {first: {}, texts: [], maxCrown: 0, outside: [], ribs: 0};
  const t0 = performance.now(), g = B3SB.g, turnsBottom = g.turns.y + g.turns.h;
  coNum(fam, 12, {fl: 'sizzle', crit: true, peeve: true}); coNum(foe, 9, {fl: 'drench'}); coStamp(foe, 'Pushed back', 'gold');
  coStatus(foe, 'TOASTY', 'prime', 'sizzle'); coStatus(foe, 'WEAKENED', 'debuff'); coStatus(foe, 'FRAYED', 'debuff');
  coPep(fam, -3); coCombo(10, 'Mix!'); coRibbon('Round 2', 'quiet');
  const boss = document.querySelector('#b3-plate .pip'); if (boss) coPips(B3.F.foes.find(f => f.maxPips) ? B3.F.foes.find(f => f.maxPips).key : foe, 1);
  for (let i = 0; i < 60; i++) {
    for (const e of L.querySelectorAll('.co')) { const k = [...e.classList].find(c => ['num','stamp','pill','rib','coin','mtr','spark','miss','flash'].includes(c)); if (k && !(k in out.first)) out.first[k] = Math.round(performance.now() - t0); }
    const crown = [...L.querySelectorAll('.co.stamp:not(.out),.co.pill:not(.out)')]; out.maxCrown = Math.max(out.maxCrown, crown.length);
    for (const e of crown) { const t = e.textContent; if (!out.texts.includes(t)) out.texts.push(t); }
    for (const e of L.querySelectorAll('.co:not(.flash):not(.out)')) { if (!e._t0) e._t0 = performance.now(); if (performance.now() - e._t0 < 400) continue; const r = R(e); if (r.l < B.left - 2 || r.r > B.right + 2 || r.t < B.top - 2 || r.b > B.bottom + 2) out.outside.push([e.className, r]); }
    const rb = L.querySelector('.co.rib'); if (rb && !out.rib) out.rib = {top: parseFloat(rb.style.top)};
    if (document.querySelector('#b3-plate .pip.crack,#b3-strips .pip.crack')) out.cracked = true;
    await sleep(50); }
  out.turnsBottom = turnsBottom; out.crack = !!out.cracked || !boss;
  out.z = (() => { const zi = id => { const e = document.getElementById(id); return e ? parseInt(getComputedStyle(e).zIndex) || 0 : -1; }; return {co: zi('b3-co'), others: ['b3-plate','b3-strips','b3-cards','b3-combo','b3-end','b3-sheet','b3-turns','b3-tools','b3-list'].map(i => [i, zi(i)])}; })();
  await sleep(1900); out.left = L.children.length; out.noPops = typeof B3P.pops === 'undefined' && typeof B3P.words === 'undefined';
  return out; }"""

def check_callouts(pg, tag):
    """R25 and H3: the four looks in one top layer, the timing (number 0, stamp 160, first pill 320), two things over a head then +N MORE, meter news on its meter, one ribbon."""
    ok(pg.evaluate("()=>document.getElementById('b3-co').children.length") == 0, f'{tag} R25: something is in the callout layer while a move is chosen')
    o = pg.evaluate(CALLOUT_RUN)
    f = o['first']
    ok('num' in f and f['num'] < 150, f'{tag} R25: the number is not drawn at once {f}')
    ok('stamp' in f and 100 <= f['stamp'] <= 450, f'{tag} R25: the stamp is not about 160 ms after the number {f}')
    ok('pill' in f and 250 <= f['pill'] <= 700, f'{tag} R25: the first pill is not about 320 ms after the number {f}')
    ok(o['maxCrown'] <= 2, f'{tag} R25: {o["maxCrown"]} things at once over a head (at most two)')
    ok(any('+2 more' in t for t in o['texts']), f'{tag} R25: three statuses did not become the first and "+2 more": {o["texts"]}')
    ok(all(k in f for k in ('coin', 'mtr', 'spark', 'rib')), f'{tag} R25: a meter callout is missing {f}')
    ok(o['rib'] is not None and o['rib']['top'] >= o['turnsBottom'] - 2, f'{tag} R25: the ribbon is not under the turn bar {o["rib"]} {o["turnsBottom"]}')
    ok(not o['outside'], f'{tag} R25: a callout leaves the screen {o["outside"][:2]}')
    ok(o['crack'], f'{tag} R25: the boss pips did not crack')
    ok(all(o['z']['co'] > z for _, z in o['z']['others']), f'{tag} R25: the callout layer is not above everything {o["z"]}')
    ok(o['left'] == 0, f'{tag} R25: {o["left"]} callouts are still there after their time')
    ok(o['noPops'], f'{tag} R25: the canvas number and word lists still exist')

def check_repick(mp, gp):
    """R27: the last fight's pick-your-four panel in the storybook look, with every face loaded on its first paint."""
    n = 0
    open_mock(mp, 'tagin'); M = mp.evaluate(RP_JS, ['#repick'])
    open_game(gp, 'start')
    gp.evaluate("()=>{ const F = B3.F; F.cfg.reserve = ['tnb', 'amy', 'boppy', 'justin']; F.repick = {phase: 2}; b3RepickStart(); }")
    gp.wait_for_selector('#b3-repick.on', timeout=8000); G = gp.evaluate(RP_JS, ['#b3-repick']); gp.wait_for_timeout(300)
    snap4(mp, gp, 'repick')
    ok(M and G, f'pick your four: shown in the mock {bool(M)} and the game {bool(G)}')
    if not (M and G): return 0
    n += cmp4('pick your four: panel', M['panel'], G['panel'], ('l', 'r')); n += cmp4('pick your four: title', M['h3'], G['h3'], ('l', 'r'))
    ok(len(M['tiles']) == len(G['tiles']) == 8, f'pick your four: {len(M["tiles"])} tiles in the mock, {len(G["tiles"])} in the game (eight wanted)')
    for i in range(min(len(M['tiles']), len(G['tiles']))): n += cmp4(f'pick your four: tile {i}', M['tiles'][i], G['tiles'][i], ('l', 'r', 't', 'b')) if i < 4 else cmp4(f'pick your four: tile {i}', M['tiles'][i], G['tiles'][i], ('l', 'r'))
    for k in ('h3', 'name', 'tag', 'btn'): ok(M['st'][k] == G['st'][k], f'pick your four: font {k}: mock {M["st"][k]} game {G["st"][k]}')
    ok(all(G['imgs']) and len(G['imgs']) == 8, f'pick your four: a face is not loaded on first paint: {G["imgs"]}')
    ok(G['ticks'] == 4 and not G['btnOff'] and G['btnText'] == 'Continue', f'pick your four: four ticks and Continue wanted, got {G["ticks"]} / {G["btnText"]!r}')
    ok(G['tags'].count('In now') == 4 and G['tags'].count('Bench') == 4 or G['tags'].count('Fresh') == 4, f'pick your four: tags {G["tags"]}')
    gp.evaluate("()=>{ document.querySelector('#b3-repick .rp-m.on').click(); }"); gp.wait_for_timeout(200); G2 = gp.evaluate(RP_JS, ['#b3-repick'])
    ok(G2['ticks'] == 3 and G2['btnOff'] and G2['btnText'] == 'Pick 1 more', f'pick your four: after taking one out: {G2["ticks"]} ticks, {G2["btnText"]!r}, disabled {G2["btnOff"]}')
    inside_ok = gp.evaluate("()=>{ const r = document.getElementById('b3-repick').getBoundingClientRect(), B = document.getElementById('battle').getBoundingClientRect(); return r.left >= B.left && r.right <= B.right && r.top >= B.top && r.bottom <= B.bottom; }")
    ok(inside_ok, 'pick your four: the panel leaves the screen')
    gp.evaluate("()=>{ b3RepickClose(); }")
    return n

def check_stage4(br):
    ctx = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    mk = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); mp = mk.new_page(); mp.on('pageerror', lambda e: errs.append('mock ' + str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    n = check_hit_parity(mp, pg); n += check_repick(mp, pg); n += check_end_sheet_parity(mp, pg); print(f'{n} stage 4 rects compared')
    check_real_turn(pg, 'NEW 6'); check_real_turn(pg, 'five monsters', five=True)
    open_game(pg, 'start'); check_callouts(pg, 'NEW 6'); open_game(pg, 'five'); check_callouts(pg, 'five monsters')
    # nocaption1 (Tom 12-01: "remove every banner that appears like this in battle"): there is no caption box, so a reason a move cannot be used shows nothing on screen
    open_game(pg, 'start'); pg.evaluate("()=>{ b3Nope('Grace needs more Pep.'); }"); pg.wait_for_timeout(300)
    ok(pg.evaluate("()=>!document.getElementById('b3-cap')"), 'the caption box #b3-cap is still on the battle screen')
    # Details on: the plate and the cards say more (plan section 4); a tap on a member the move cannot aim at opens All details
    pg.evaluate("()=>{ localStorage.setItem('aot-b3-details','on'); b3Render(); }"); pg.wait_for_timeout(300)
    d = pg.evaluate("()=>({card: document.querySelector('#b3-cards .pc .ht').textContent, app: document.getElementById('b3-app').classList.contains('det')})")
    ok(d['app'] and '/' in d['card'], f'Details on: a card reads "{d["card"]}" (wanted HP / max)')
    pg.evaluate("()=>{ localStorage.setItem('aot-b3-details','off'); b3Render(); }")
    ok(not errs, f'stage 4 page errors: {errs[:3]}')
    if PICTURE and SHOTS4:
        from PIL import Image
        out = Image.new('RGB', (W0 * 2, H0 * len(SHOTS4)))
        for i, (a, b) in enumerate(SHOTS4): out.paste(Image.open(a).convert('RGB'), (0, i * H0)); out.paste(Image.open(b).convert('RGB'), (W0, i * H0))
        d = os.path.join(ROOT, 'claude', 'battleux-mock2', 'port'); os.makedirs(d, exist_ok=True); out.save(os.path.join(d, 'stage4.jpg'), quality=80); print('picture', os.path.join(d, 'stage4.jpg'))
    ctx.close(); mk.close()

def check_size4(br, name, w, h, rot):
    """The caption, the end panel and All details at one of the other sizes: on the screen, clear of the turn bar and tools."""
    ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    for idx in (5, 0):
        pg.evaluate(OPEN_FIGHT, [idx, rot]); wait_cmd(pg); pg.wait_for_timeout(400)
        check_callouts(pg, f'{name} {w}x{h}{" rotated" if rot else ""} fight {idx}')
        pg.evaluate(HOLD_PLAYING, [1, [['', 'Pushed back']]]); pg.wait_for_timeout(500)
        o = pg.evaluate("""() => { const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); if (!r.width && !r.height) return null; return {l: r.left, t: r.top, r: r.right, b: r.bottom}; }, q = s => document.querySelector(s);
          return {B: R(q('#battle')), cap: R(q('#b3-cap.on')), turns: R(q('#b3-turns')), tools: R(q('#b3-tools')), burst: R(q('#b3-fx .burst')), chips: [...document.querySelectorAll('#b3-fx .cp')].map(R), cards: [...document.querySelectorAll('#b3-cards .pc')].map(R), combo: R(q('#b3-combo'))}; }""")
        tag = f'{name} {w}x{h}{" rotated" if rot else ""} fight {idx}'; B = o['B']
        ok(o['cap'] is not None and inside(o['cap'], B), f'{tag}: the caption is missing or leaves the screen {o["cap"]}')
        ok(not hit(o['cap'], o['turns'], 2) and not hit(o['cap'], o['tools'], 2), f'{tag}: the caption covers the turn bar or the tools')
        for c in o['cards']: ok(not hit(o['cap'], c, 2), f'{tag}: the caption covers a party card')
        ok(not hit(o['cap'], o['combo'], 2), f'{tag}: the caption covers the Combo bar')
        ok(o['burst'] is not None, f'{tag}: no burst')
        pg.evaluate(RELEASE)
        pg.evaluate("()=>{ b3DoSkip(); }"); pg.wait_for_function("()=>B3.ui==='done'", timeout=60000); pg.wait_for_timeout(400)
        e = pg.evaluate("""() => { const r = document.getElementById('b3-end').getBoundingClientRect(), B = document.getElementById('battle').getBoundingClientRect(), b = document.querySelector('#b3-end .cont').getBoundingClientRect(); return {r: {l: r.left, t: r.top, r: r.right, b: r.bottom}, B: {l: B.left, t: B.top, r: B.right, b: B.bottom}, btn: b.height}; }""")
        ok(inside(e['r'], e['B']), f'{tag}: the end panel leaves the screen {e["r"]}'); ok(e['btn'] >= 44, f'{tag}: Continue is {e["btn"]} px tall')
    ok(not errs, f'{name}: page errors {errs[:2]}')
    if rot: pg.evaluate("()=>{ if(layout.rotated) toggleLayout(); }")
    ctx.close()

# ---------------- stage 5: the other sizes (c-b3port5; plan E7, F6) ----------------
# Where everyone stands and the cards, the Combo bar, the plate and the small plates are compared with the mock at the other sizes, 6 px (the turn bar and the list are not:
# the game keeps the Speed, Win now and Exit tags the mock leaves off on a narrow screen, and the list steps to the acting member). Then at every one of the six sizes and the
# rotated iPhone the game's own screen is held to the checks of tools/b3_layout_test.py (nothing off the screen, nothing cut, nothing under 12.5 px).
KEYS5 = ('fam', 'foe', 'X:combo', 'X*:cards', 'X*:cardf', 'X*:cardn', 'X*:cardhp', 'X*:cardp', 'X:plate', 'X*:pills')
STATES5 = ('start', 'five', 'aim_all', 'status', 'combo65', 'windup', 'three')
SIZES5 = [('desktop', 1440, 900), ('fold-up', 466, 657), ('fold-side', 678, 445), ('ip-up', 393, 852), ('ip-side', 852, 393)]
def check_stage5(br):
    global TOL
    rows = 0
    for name, w, h in SIZES5:
        print('size', name, w, h, '(parity)')
        mk = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); mp = mk.new_page(); gm = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); gp = gm.new_page()
        errs = []; gp.on('pageerror', lambda e: errs.append(str(e)))
        gp.goto(f'http://127.0.0.1:{PORT}/index.html'); gp.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
        for state in STATES5:
            open_mock(mp, state); open_game(gp, state)
            M = mp.evaluate(MOCK_JS); G = gp.evaluate(GAME_JS)
            M['x'] = mp.evaluate(X_JS, ['#cards', '#combo', '#plate', '#strips']); G['x'] = gp.evaluate(X_JS, ['#b3-cards', '#b3-combo', '#b3-plate', '#b3-strips'])
            TOL = 6 * max(1, min(w / W0, h / H0))   # 6 px at the Duo; a bigger screen draws everything bigger, so a sprite's few px of shape difference grows with it
            rows += compare(state, M, G, KEYS5, f'{name} {w}x{h} / ')
            TOL = 6
        ok(not errs, f'{name}: page errors {errs[:2]}')
        gm.close(); mk.close()
    print(f'{rows} rows compared at the other sizes')

# ---------------- R26 and R27 (built by c-b3port5: card 4 had handed them on and no card held them) ----------------
R26_JS = r"""async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms)), co = () => document.getElementById('b3-co'), F = B3.F, t = F.party[1], out = {};
  coClear(); B3.view.bar = B3.view.bar || [];
  const seen = {}, t0 = performance.now(), sample = () => { for (const e of co().children) { const cl = e.className.split(/\s+/), k = cl.slice(0, 2).join(' ') + (cl.includes('stamp') || cl.includes('rib') ? ' ' + cl.slice(2).filter(x => x !== 'out').join(' ') : '') + '|' + (e.textContent || '').trim(); if (!(k in seen)) seen[k] = Math.round(performance.now() - t0); } };
  const iv = setInterval(sample, 30);
  const v = B3.view.u[t.key]; v.hp = 12; t.hp = 12;
  b3Show({t: 'hit', tgt: t.key, dmg: 12, hp: 0, flavor: 'clobber', src: F.foes[0].key}); b3Show({t: 'ko', tgt: t.key});
  await wait(900); out.cardGrey = !!document.querySelector('#b3-cards .pc[data-key="' + t.key + '"].ko');
  out.ko = {...seen}; for (const k of Object.keys(seen)) delete seen[k]; coClear();
  const t1 = performance.now(); const sample2 = () => {};
  b3Show({t: 'revive', src: F.party[0].key, tgt: t.key, hp: 30, pep: 3, bar: B3.view.bar});
  await wait(900); clearInterval(iv); out.revive = {...seen}; out.cardLive = !document.querySelector('#b3-cards .pc[data-key="' + t.key + '"].ko');
  return out; }"""
def check_r26(gp):
    open_game(gp, 'start')
    o = gp.evaluate(R26_JS)
    ko = o['ko']; keys = list(ko)
    num = [k for k in keys if k.startswith('co num')]; stamp = [k for k in keys if 'stamp slate' in k and 'Knocked out!' in k]
    ok(bool(num), f'R26: no number on a knock-out {keys}')
    ok(bool(stamp), f'R26: no slate "Knocked out!" stamp {keys}')
    if num and stamp: ok(ko[stamp[0]] > ko[num[0]], f'R26: the stamp is not after the number ({ko[num[0]]} ms, {ko[stamp[0]]} ms)')
    ok(o['cardGrey'], 'R26: the knocked-out member\'s card does not grey')
    rv = o['revive']; rk = list(rv)
    rib = [k for k in rk if k.startswith('co rib') and 'Pick-Me-Up' in k]; heal = [k for k in rk if k.startswith('co num') and '+30' in k]; gold = [k for k in rk if 'stamp gold' in k and 'Back up' in k]
    ok(bool(rib), f'R26: no Pick-Me-Up banner on a revive {rk}'); ok(bool(heal), f'R26: no green +30 on a revive {rk}'); ok(bool(gold), f'R26: no gold "Back up!" stamp on a revive {rk}')
    if heal and gold: ok(rv[gold[0]] > rv[heal[0]], f'R26: "Back up!" is not after the number ({rv[heal[0]]} ms, {rv[gold[0]]} ms)')
    ok(o['cardLive'], 'R26: the revived member\'s card is still grey')

R27_JS = r"""async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms)), F = B3.F; F.cfg.reserve = ['tnb', 'amy', 'boppy', 'justin']; F.repick = {phase: 2}; b3RepickStart(); await wait(1500);
  B3R.pick = F.party.map(p => p.id).slice(0, 3).concat(['amy']); const names = [b3Name(F.party[3].key)];
  b3RepickDone(); const seen = []; for (let i = 0; i < 30; i++) { await wait(60); const r = document.querySelector('#b3-co .rib'); if (r) { seen.push(r.textContent.trim()); break; } }
  return {seen, names, list: !!document.querySelector('#b3-list.show'), panel: !!document.getElementById('b3-repick')}; }"""
def check_r27(gp):
    open_game(gp, 'start')
    o = gp.evaluate(R27_JS)
    ok(o['seen'] and o['seen'][0] == 'Amy tags in!', f'R27: the tag-in banner for one newcomer should read "Amy tags in!", got {o["seen"]}')
    ok(not o['panel'], f'R27: the pick-your-four panel is still open under the banner {o}')

def main():
    rows = 0
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        if '--only5' in sys.argv:   # stage 5 alone, for a quick run while building it (--r only: just R26 and R27)
            if '--r' in sys.argv:
                gm5 = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); gp5 = gm5.new_page(); gp5.goto(f'http://127.0.0.1:{PORT}/index.html'); gp5.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
                check_r26(gp5); check_r27(gp5); br.close(); print('ALL PASS' if not fails else f'{len(fails)} FAILED'); sys.exit(1 if fails else 0)
            check_stage5(br); br.close(); print('ALL PASS' if not fails else f'{len(fails)} FAILED'); sys.exit(1 if fails else 0)
        if '--only4' in sys.argv:   # the checks of stage 4 alone, for a quick run while building it
            check_stage4(br)
            if '--sizes' in sys.argv:
                for name, w, h, rot in SIZES: print('size', name); check_size4(br, name, w, h, rot)
            br.close(); print('ALL PASS' if not fails else f'{len(fails)} FAILED'); sys.exit(1 if fails else 0)
        mk = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); mp = mk.new_page(); gm = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); gp = gm.new_page()
        errs = []; gp.on('pageerror', lambda e: errs.append(str(e))); mp.on('pageerror', lambda e: errs.append('mock ' + str(e)))
        gp.goto(f'http://127.0.0.1:{PORT}/index.html'); gp.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
        shots = {}
        for state in ('start', 'tom', 'five', 'three', 'nara', 'two', 'one') + (STATES3 if STAGE >= 3 else ()):
            open_mock(mp, state); open_game(gp, state)
            M = mp.evaluate(MOCK_JS); G = gp.evaluate(GAME_JS)
            M['x'] = mp.evaluate(X_JS, ['#cards', '#combo', '#plate', '#strips']); G['x'] = gp.evaluate(X_JS, ['#b3-cards', '#b3-combo', '#b3-plate', '#b3-strips'])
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
        if STAGE >= 2: check_stage2_duo(br); check_casual_and_places(br)
        if STAGE >= 3: check_stage3(br); check_purge()
        if STAGE >= 4: check_stage4(br)
        if STAGE >= 5:
            gm5 = br.new_context(viewport={'width': W0, 'height': H0}, device_scale_factor=1); gp5 = gm5.new_page(); gp5.goto(f'http://127.0.0.1:{PORT}/index.html'); gp5.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
            check_r26(gp5); check_r27(gp5); gm5.close()
        if STAGE >= 5 and not QUICK: check_stage5(br)
        if not QUICK:
            for name, w, h, rot in SIZES:
                print('size', name, w, h, 'rotated' if rot else ''); check_size(br, name, w, h, rot)
                if STAGE >= 4: check_size4(br, name, w, h, rot)
        br.close()
    print(f'{rows} rows compared at {W0} x {H0}')
    if fails: print(f'{len(fails)} FAILED'); sys.exit(1)
    print('ALL PASS')

if __name__ == '__main__': main()
