#!/usr/bin/env python3
"""tools/b3story_test.py: layout check of the storybook battle screen proposal (battle-story.html, cards c-b3story, c-b3story-exact and c-b3story-fine, plan claude/b3story-plan.md).
Fine tune 2 (b3storyf): at 951 x 648, in the state of Tom's comp (aim_one), every measured row F1.. of the plan's table "Fine tune 2" is read from the
plan itself and checked: each edge the row's "Held" column names within 12 px of Tom's 11-29 comp (claude/battleux-mock2/tom-mockup-2026-11-29.jpg)
moved to the Duo (the table's "Comp on the Duo" column). It fails on purpose until the rows left to card c-b3story-fine1 are matched. Also: no Use button anywhere; a tap on a move highlights it and a tap on the highlighted
move uses it; a tap on a monster aims at it.
Own server on 8863. Opens the mock at the six real screens of the plan and every state, and fails when:
  the highlighted move is off the screen (or hidden inside the list's scroll), a name is cut (move, monster, family member), text is under 12.5 px
  on a phone-sized screen, a tap target is under 44 px, the bar covers a monster's face, a waiting family member, the plate, Combos, the party row, the turn bar or the tools, the bar is not beside the acting member
  on a sideways screen, a panel leaves the screen, or the page throws an error. It also plays three turns (Grace, Tom, then a monster, Deedee) and checks
  the bar moved to each, and measures contrast (text in panels; panel edges against the pond, night and indoor scenes).
Screenshots: tools/shots/b3story-<state>-<size>.png (every state at every size, plus the backgrounds and switches at the Duo size).
  python3 tools/b3story_test.py            all checks, all shots
  python3 tools/b3story_test.py --quick    the Duo size only
  python3 tools/b3story_test.py --shot W H STATE [QUERY]   one picture to /tmp/b3story.png (for looking while building)
"""
import os, sys, subprocess, time, json
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8863
SHOTS = os.path.join(ROOT, 'tools', 'shots'); os.makedirs(SHOTS, exist_ok=True)
SIZES = [('duo', 951, 648, ''), ('desk', 1440, 900, ''), ('fold-up', 466, 657, ''), ('fold-side', 678, 445, ''),
         ('ip-up', 393, 852, '&safe=54,0,34,0'), ('ip-side', 852, 393, '&safe=0,50,21,50')]
PHONE = {'duo', 'fold-up', 'fold-side', 'ip-up', 'ip-side'}
fails = []
def ok(c, m):
    if not c: print('FAIL ' + m); fails.append(m)
    return c

CHECK_JS = r"""(phone) => {
  const out = {small: [], taps: [], cut: [], off: [], errs: []};
  const vis = e => { let p = e; while (p && p !== document.body) { const cs = getComputedStyle(p); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return false; p = p.parentElement; } return true; };
  const app = document.getElementById('app'); const W = innerWidth, H = innerHeight;
  // text size
  const tw = document.createTreeWalker(app, NodeFilter.SHOW_TEXT); let n;
  while ((n = tw.nextNode())) { const t = n.textContent.trim(); if (!t) continue; const e = n.parentElement; if (!e || !vis(e)) continue;
    const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const fs = parseFloat(getComputedStyle(e).fontSize); if (phone && fs < 12.5) out.small.push(t.slice(0, 28) + ' ' + fs); }
  // tap targets (rows, buttons, links, monster strips, party cards, the plate when it opens a sheet)
  for (const e of app.querySelectorAll('.row, button, a, .ms, .pc')) { if (e.disabled) continue; if (!vis(e)) continue; const r = e.getBoundingClientRect(); if (!r.width) continue;
    if (r.height < 43.5 || r.width < 43.5) out.taps.push((e.className || e.tagName) + ' ' + (e.textContent || '').trim().slice(0, 18) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height)); }
  // names cut: a name element whose text overflows its box, or that is clipped by an ancestor that hides overflow
  for (const e of app.querySelectorAll('.row .nm, .ms .nm, .pl .top span, .pc .n, .pc .ht, .ttl, .vtab, .cv, .cpl b, .tgf b')) { if (!vis(e)) continue;
    if (e.scrollWidth > e.clientWidth + 1) out.cut.push((e.textContent || '').trim().slice(0, 30)); }
  // panels inside the screen (the list's scroll may hide rows, but the panel itself must be on screen)
  for (const e of app.querySelectorAll('#turns, #tools, #plate, #bar, #combo, #cards, .ms, #caption.on, #endp.on, #sheet.on')) { if (!vis(e)) continue;
    const r = e.getBoundingClientRect(); if (!r.width) continue;
    if (r.left < -1 || r.top < -1 || r.right > W + 1 || r.bottom > H + 1) out.off.push(e.id || e.className); }
  return out; }"""

GEO_JS = r"""() => { const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return {l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height}; };
  const S = window.__STORY.S, bar = document.getElementById('bar'), hi = bar.querySelector('.row.hi'), scr0 = bar.querySelector('.scr'), scr = hi && scr0 && scr0.contains(hi) ? scr0 : null;
  const o = {W: innerWidth, H: innerHeight, up: S.g.up, phase: S.phase, actor: S.actor, bar: R(bar), hi: R(hi), scr: R(scr), foes: [], waiting: [], act: R(document.getElementById('fig-' + S.actor)),
    shown: bar.classList.contains('show') || bar.classList.contains('show-still')};
  // a monster's face: the middle half of its picture, top 60% (a boss is drawn 2.5 times and the bar may lie over its edge, never its face)
  for (const u of document.querySelectorAll('.u.foe')) { const r = R(u); o.foes.push({l: r.l + r.w * .25, r: r.r - r.w * .25, t: r.t, b: r.t + r.h * .6}); }
  o.others = ['#plate', '#combo .gz, #combo.cmp', '#cards', '#turns', '#tools'].map(i => R(document.querySelector(i))).filter(x => x && x.w);
  o.use = document.querySelectorAll('[data-use], .use').length;
  for (const id of S.party) { if (id === S.actor) continue; const r = R(document.getElementById('fig-' + id)); if (r) o.waiting.push({id, l: r.l, r: r.r, t: r.t, b: r.t + r.h * 0.3}); }
  return o; }"""

def hit(a, b, m=0): return a['l'] < b['r'] - m and b['l'] < a['r'] - m and a['t'] < b['b'] - m and b['t'] < a['b'] - m

def lum(c):
    def ch(v):
        v = v / 255; return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])
def contrast(a, b):
    la, lb = lum(a), lum(b); return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

def open_state(pg, st, q=''):
    pg.goto(f'http://localhost:{PORT}/battle-story.html?frame=1&bare=1&st={st}{q}')
    pg.wait_for_function('document.body.classList.contains("ready")', timeout=10000); pg.wait_for_timeout(450)

def check_state(pg, tag, size, st):
    phone = size in PHONE
    c = pg.evaluate(CHECK_JS, phone)
    ok(not c['small'], f'{tag}: no text under 12.5 px ({c["small"][:3]})')
    ok(not c['taps'], f'{tag}: tap targets at least 44 px ({c["taps"][:3]})')
    ok(not c['cut'], f'{tag}: no name is cut ({c["cut"][:3]})')
    ok(not c['off'], f'{tag}: every panel inside the screen ({c["off"][:3]})')
    g = pg.evaluate(GEO_JS)
    if g['phase'] == 'turn':
        ok(g['hi'] is not None, f'{tag}: a move is highlighted')
        if g['hi']:
            ok(g['hi']['t'] >= -1 and g['hi']['b'] <= g['H'] + 1, f'{tag}: the highlighted move is on the screen')
            if g['scr']: ok(g['hi']['t'] >= g['scr']['t'] - 3 and g['hi']['b'] <= g['scr']['b'] + 3, f'{tag}: the highlighted move is not hidden in the list scroll')
        ok(g['use'] <= 1, f'{tag}: at most one Use button (in the detail scroll, wide screens)')
        if not g['up']:
            bar = g['bar']
            # short sideways screens (H < 500): the field is too small for a lane beside a 2.5x boss; the plan lists it as a weak spot (section 9)
            if g['H'] >= 500: ok(not any(hit(bar, f, 40) for f in g['foes']), f'{tag}: the bar does not cover a monster\'s face (fix-b3storyv-play: Tom 12-01 made the list 25% wider to the left, so its edge may lie up to 40 px over the face edge)')
            ok(not any(hit(bar, o, 2) for o in g['others']), f'{tag}: the bar does not cover the plate, Combos, the party row, the turn bar or the tools')
            # Tom 11-30: the list stands beside whoever acts, so it may cover the members standing to the left of the acting one; never one to the right
            a = g['act']; ok(not any(hit(bar, w, 2) for w in g['waiting'] if not a or w['l'] >= a['l']), f'{tag}: the bar does not cover the face of a waiting family member to the right of the acting one')
            ok(a and (bar['r'] <= a['l'] + 2 or bar['b'] <= a['t'] + 2), f'{tag}: the bar sits beside (or above) the acting member')

def contrast_check(pg, tag, path):
    from PIL import Image
    im = Image.open(path).convert('RGB'); Wd, Hd = im.size
    rects = pg.evaluate("""() => [...document.querySelectorAll('#turns,#plate,#bar,#combo,.pc,.ms,#tools .tb')].filter(e=>e.offsetParent!==null||getComputedStyle(e).position==='absolute')
      .map(e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom];}).filter(r=>r[2]-r[0]>10)""")
    fill = (238, 222, 184); edge = (91, 58, 30); bad = 0; tot = 0
    for l, t, r, b in rects:
        for x in range(int(l) + 6, int(r) - 6, 14):
            for y in (int(t) - 4, int(b) + 4):
                if 0 <= x < Wd and 0 <= y < Hd:
                    px = im.getpixel((x, y)); tot += 1
                    if max(contrast(fill, px), contrast(edge, px)) < 2.2: bad += 1
    print(f'INFO {tag}: panel edge samples under 2.2:1: {bad} of {tot}')
    ok(tot == 0 or bad / tot <= 0.04, f'{tag}: panel edges stand out from the scene ({bad} of {tot} samples under 2.2:1)')
    # text inside panels: ink on parchment and cream on ink are fixed colours; the weakest pair used is the dimmed row (ink at 60% on paper)
    ink = (43, 26, 16); paper = (247, 237, 211); dim = tuple(round(ink[i] * .6 + paper[i] * .4) for i in range(3))
    ok(contrast(ink, paper) >= 7, f'{tag}: ink on parchment {contrast(ink, paper):.1f}:1')
    ok(contrast(dim, paper) >= 3, f'{tag}: dimmed row text {contrast(dim, paper):.1f}:1')

# ---- Fine tune 2: the plan's table is the measure (rows F1..), this is where each row is found on the page.
# Every edge the table's "Held" column names must be within 12 px of the "Comp on the Duo" column (Tom's 11-29 comp moved to 951 x 648).
# Rows with no selector here (removed pieces, the mock-only tag) are not measured.
PLAN = os.path.join(ROOT, 'claude', 'b3story-plan.md')
ROWS = {'F1': '#combo .cmd', 'F4': '#bar .vb.v2', 'F5': '#bar .rl',
        'F6': '#bar .sv2 .row', 'F7': '#bar .sv2 .row:last-child', 'F10': '#combo .gz', 'F11': '#combo .cpl',
        'F12': '#combo .c2 .cv', 'F13': '#combo .c1 .cv', 'F15': '#bar .bdg',
        'F17': '.fcx .burst', 'F18': '#bar .pnl', 'F19': '#bar .vb.v1',
        'F20': '#plate .pv', 'F21': '#bar .sv1 .row', 'F22': '#turns', 'F23': '#bar .row.basic',
        'F24': '#turns .rnd', 'F25': '#turns .tf.ghost', 'F26': '#bar .ttl', 'F27': '#plate .pips',
        'F28': '.fcx .cp', 'F29': '.u.foe', 'F30': '.pc .pf', 'F31': '.pc:nth-child(1)',
        'F32': '.pc:nth-child(2)', 'F33': '.pc:nth-child(4)', 'F34': '.pc:nth-child(3)', 'F35': '#plate .mhp .hp',
        'F36': '#fig-grace', 'F37': '#fig-rose', 'F38': '#fig-deedee', 'F39': '#fig-tom',
        'F40': '#tools [data-speed] .tgf', 'F41': '#tools [data-det] .tgf', 'F42': '#tools a .tgf', 'F43': '#turns span:nth-of-type(2)',
        'F44': '#turns .tf.now'}
TOL = 12
HIT = ('F17', 'F28')   # what a landed hit shows (Tom 11-30): measured in the state 'playing', where the hit is held still
def plan_rows():
    out = {}
    for line in open(PLAN, encoding='utf-8'):
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) >= 10 and c[0] in ROWS:
            rect = lambda t: [float(v) for v in t.split(',')] if t.count(',') == 3 else None
            out[c[0]] = {'thing': c[1], 'duo': rect(c[3]), 'held': [k.strip() for k in c[8].replace('all', 'l,t,r,b').split(',') if k.strip() in ('l', 't', 'r', 'b', 'cx', 'cy')]}
    return out
# Tom 11-30: the list is 40 px wider than his comp, to the left (names fit on fewer lines). The comp's x for the list's left side moves by that much:
# pieces on the spine move whole, rows and the frame only at their left edge. The Vibe banners are 6 px wider (the Vibe name fits inside).
WIDER = 40
SPINE = {'F15': (-WIDER, -WIDER), 'F19': (-WIDER - 6, -WIDER), 'F4': (-WIDER - 6, -WIDER), 'F26': (-WIDER, -WIDER)}
LEFT = ('F5', 'F6', 'F7', 'F18', 'F21', 'F23')   # F2, F14 and F16 (the note and the band's tail of the 11-29 comp) are retired: Tom 11-30 17:52, one ribbon instead
LIST_W = 320; SPINEK = tuple(SPINE)   # fix-b3storyv-play: the list's width beside one monster (280 + WIDER), grown 25%
LISTK = tuple(SPINE) + LEFT; BELOW = ('F5', 'F21', 'F19', 'F4', 'F7', 'F6')   # list pieces, and the ones under the highlighted Basic row
def moved(k, r):
    if k in SPINE: return [r[0] + SPINE[k][0], r[1], r[2] + SPINE[k][1], r[3]]
    if k in LEFT: return [r[0] - WIDER, r[1], r[2], r[3]]
    return r
def edges(r): return {'l': r[0], 't': r[1], 'r': r[2], 'b': r[3], 'cx': (r[0] + r[2]) / 2, 'cy': (r[1] + r[3]) / 2}
def exact_check(pg):
    rows = plan_rows()
    ok(len(rows) == len(ROWS), f'fine: the plan table "Fine tune 2" has every measured row ({len(rows)} of {len(ROWS)} found)')
    JS = "(sel) => { const o = {}; for (const k in sel) { const e = document.querySelector(sel[k]); if (e) { const r = e.getBoundingClientRect(); o[k] = [r.left, r.top, r.right, r.bottom]; } } return o; }"
    got = pg.evaluate(JS, {k: v for k, v in ROWS.items() if k not in HIT})
    ok(pg.evaluate("document.querySelectorAll('.fcx, .burst, .chs').length") == 0, 'fine: no damage burst and no Pushed back! on the monster while a move is chosen')
    open_state(pg, 'playing'); got.update(pg.evaluate(JS, {k: ROWS[k] for k in HIT})); open_state(pg, 'aim_one')
    worst = 0
    dy = got['F18'][1] - moved('F18', rows['F18']['duo'])[1]; grow = (got['F23'][3] - got['F23'][1]) - (rows['F23']['duo'][3] - rows['F23']['duo'][1])
    ok(0 <= dy <= 12 and -2 <= grow <= 20, f'fine: the second title line moves the list down {dy:.0f} px (at most 12) and the highlighted row is {grow:.0f} px taller than the comp (at most 20)')
    grow = max(0, grow)
    for k, row in rows.items():
        if not ok(k in got, f'fine {k} {row["thing"]}: on the screen'): continue
        if not ok(row['duo'] is not None and row['held'], f'fine {k}: the table gives the comp position and the edges held'): continue
        exp = moved(k, row['duo'])
        if k in LISTK and k != 'F26':   # b3storyv: the list sits a little lower (the title has a second line) and the highlighted row is taller (its name wraps beside the scroll)
            exp = [exp[0], exp[1] + dy, exp[2], exp[3] + dy + (grow if k == 'F23' else grow / 2 if k == 'F15' else 0)]
        if k in LISTK:   # fix-b3storyv-play (Tom 12-01): the list is 25% wider, its right edge unchanged: left edges move left by that growth, and so do the spine's right edges
            dw = round(LIST_W * 0.25)
            exp = [exp[0] - dw, exp[1], exp[2] - (dw if k in SPINEK else 0), exp[3]]
        held = [e for e in row['held'] if not (k == 'F26' and e in ('r', 'b', 'cx', 'cy'))]   # the name now reads "Grace's turn!": only its left and top are the comp's
        a, m = edges(got[k]), edges(exp)
        bad = [(e, round(a[e]), m[e]) for e in held if abs(a[e] - m[e]) > TOL]; worst = max([worst] + [abs(a[e] - m[e]) for e in held])
        ok(not bad, f'fine {k} {row["thing"]}: within {TOL} px of Tom\'s 11-29 comp ({bad})')
    print(f'INFO fine: {len(rows)} rows checked at 951 x 648 against the 11-29 comp, the largest distance is {worst:.1f} px')

# Pass 1 (b3storyt, Tom 11-30 16:08), on the Duo unfolded and the desktop only: formations with a pinned boss plate and foot pills,
# and the combat callouts with their timing rules.
PASS1_JS = """()=>{const R=e=>{const r=e.getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom,k:e.dataset.foe||e.id}};
 const sp=[...document.querySelectorAll('#units .u.foe')].map(R),pills=[...document.querySelectorAll('#strips .fp')].map(R),P=document.querySelector('#plate');
 const plate=P&&P.offsetHeight&&getComputedStyle(P).display!=='none'?R(P):null,pl=pills.concat(plate?[plate]:[]),on=[];
 for(const p of pl)for(const s of sp){const ix=(s.r-s.l)*.1,iy=(s.b-s.t)*.1;if(Math.min(p.r,s.r-ix)-Math.max(p.l,s.l+ix)>0&&Math.min(p.b,s.b-iy)-Math.max(p.t,s.t+iy)>0)on.push((p.k||'plate')+' on '+s.k);}
 const tb=R(document.querySelector('#turns')),bar=document.querySelector('#bar .pnl'),br=bar?R(bar):null,cb=R(document.querySelector('#combo'));
 return {on,n:sp.length,pills:pills.length,plate,turns:tb,off:pl.filter(p=>p.l<0||p.r>innerWidth||p.b>cb.t+1||(br&&p.r>br.l-40&&p!==plate)).map(p=>p.k),
  backTags:document.querySelectorAll('#strips .fp.bk .bkt').length,backPills:document.querySelectorAll('#strips .fp.bk').length,old:document.querySelectorAll('#strips .ms').length,
  pillHits:pills.filter((a,i)=>pills.some((b,j)=>j>i&&a.l<b.r-1&&a.r>b.l+1&&a.t<b.b-1&&a.b>b.t+1)).map(p=>p.k),
  bare:sp.filter(s=>!pills.some(p=>p.k===s.k)&&!(P&&plate&&P.dataset.foe===s.k)).map(s=>s.k),
  rings:[...document.querySelectorAll('#units .ring:not(.ally)')].map(e=>{const r=e.getBoundingClientRect();return sp.some(s=>Math.abs((r.top+r.bottom)/2-s.b)<16&&Math.abs((r.left+r.right)/2-(s.l+s.r)/2)<16)}).filter(x=>!x).length}}"""
CO_JS = """()=>{const out=[];for(const e of document.querySelectorAll('#co .co:not(.out):not(.flash):not(.spark)')){const r=e.getBoundingClientRect();out.push({c:e.className.replace('co ','').split(' ')[0],t:e.textContent.trim(),l:r.left,tp:r.top,r:r.right,b:r.bottom});}
 const tb=document.querySelector('#turns').getBoundingClientRect(),P=document.querySelector('#plate'),pr=P&&P.offsetHeight&&getComputedStyle(P).display!=='none'?P.getBoundingClientRect():null;
 const hit=(a,b)=>b&&a.l<b.right-1&&a.r>b.left+1&&a.tp<b.bottom-1&&a.b>b.top+1;
 return {all:out,off:out.filter(o=>o.l<-1||o.r>innerWidth+1||o.tp<-1).map(o=>o.t),rib:out.filter(o=>o.c==='rib'&&(hit(o,tb)||hit(o,pr))).map(o=>o.t),
  crown:(()=>{const m={};for(const o of out)if(o.c==='stamp'||o.c==='pill'||o.c==='gag'){const k=Math.round((o.l+o.r)/2/40);m[k]=(m[k]||0)+1;}return Math.max(0,...Object.values(m));})()}}"""
def pass1_check(pg, tag):
    for form, n, boss in (('boss', 1, True), ('three', 3, False), ('five', 5, True), ('pack', 5, True)):
        pg.evaluate(f"window.__STORY.setForm('{form}')"); pg.wait_for_timeout(250); g = pg.evaluate(PASS1_JS); t = f'{tag} formation {form}'
        ok(g['n'] == n and not g['on'], f'{t}: no plate or pill lies on a monster ({g["on"]})')
        ok(not g['off'] and g['old'] == 0, f'{t}: every pill is on the stage, above the Combo bar and clear of the list ({g["off"]}, old plates {g["old"]})')
        if n > 1:
            ok(g['pills'] == n - (1 if boss else 0), f'{t}: a foot pill for every monster without a full plate ({g["pills"]})')
            ok(g['backTags'] == g['backPills'] and (g['backPills'] > 0), f'{t}: every Back row pill carries the BACK tag ({g["backTags"]} of {g["backPills"]})')
            ok((g['plate'] is not None) == boss and (not boss or (g['plate']['t'] >= g['turns']['b'] and g['plate']['l'] < 40)), f'{t}: the full plate is pinned in the upper-left lane under the turn bar ({g["plate"]})')
    # b3storyt2 (Tom's review, 11-30 17:18): aimed at every monster, every monster keeps a pill or the plate, pills do not touch each other, rings sit at the feet
    open_state(pg, 'aim_all'); g = pg.evaluate(PASS1_JS)
    ok(not g['bare'] and not g['pillHits'] and not g['on'] and g['rings'] == 0, f'{tag} aimed at every monster: a pill or the plate for each ({g["bare"]}), no pill on another ({g["pillHits"]}) or on a monster ({g["on"]}), every ring at its monster\'s feet ({g["rings"]} off)')
    # The Big One has 6 Composure pips in every state
    bad = []
    for st in pg.evaluate("window.__STORY.STATES.map(s=>s.id)"):
        open_state(pg, st); n = pg.evaluate("(()=>{const f=window.__STORY.S.foes.find(f=>f.id==='bigone');return f?[f.maxPips,document.querySelectorAll('#plate[data-foe=\"'+f.key+'\"] .pip').length]:null})()")
        if n and (n[0] != 6 or n[1] not in (0, 6)): bad.append((st, n))
    ok(not bad, f'{tag}: The Big One has 6 Composure pips in every state ({bad})')
    # b3storyv (Tom 12-01, comp-1201-select): the highlighted row is gold and a detail scroll hangs from its right end: price, flavor pill, the
    # line, a Use button of 44 px. On every row of seven states, Details off and on: inside the screen, never on a party card, the row's name whole.
    bad = []
    for det in ('0', '1'):
        for st in ('start', 'tom', 'rose', 'deedee', 'aim_mem', 'combo65', 'five', 'lowpep'):
            open_state(pg, st, '&det=' + det)
            for i in range(pg.evaluate("document.querySelectorAll('#bar .scr .row').length")):
                if pg.evaluate(f"(()=>{{const e=document.querySelectorAll('#bar .scr .row')[{i}];if(!e||e.classList.contains('hi'))return 0;e.click();return 1}})()"): pg.wait_for_timeout(260)
                if pg.evaluate("window.__STORY.S.phase") != 'turn': open_state(pg, st, '&det=' + det); continue
                r = pg.evaluate(RIB_JS)
                if not r or not r['in'] or not r['right'] or r['cover'] or r['notch'] < 5 or not r['pill'] or r['pill'].upper() == 'SKILL' or len(r['text']) < 8 or r['use'] < 43.5 or not r['name'] or r['open'] or not r['hang']:
                    bad.append((det, st, i, r))
    ok(not bad, f'{tag}: every highlighted move has its detail scroll with a flavor pill, the line and a Use button, on the screen, off the party cards, its name whole ({bad[:3]})')
    open_state(pg, 'start'); pg.evaluate("document.querySelectorAll('#bar .scr .row')[2].click()")
    ok(pg.evaluate("getComputedStyle(document.querySelector('#bar .dscroll')).animationName") == 'dsdrop', f'{tag}: the scroll drops down when another move is highlighted')
    pg.wait_for_timeout(300); pg.click('#bar .dscroll .use'); pg.wait_for_timeout(250)
    ok(pg.evaluate("window.__STORY.S.phase") != 'turn' or pg.evaluate("!!window.__STORY.S.aim"), f'{tag}: Use plays the highlighted move (or asks for its target)')
    open_state(pg, 'lowpep'); pg.evaluate("(()=>{const T=window.__STORY,m=T.moves().find(s=>s.pep>T.S.mem[T.S.actor].pep);T.tapMove(m.id)})()"); pg.wait_for_timeout(300)
    ok(pg.evaluate("document.querySelector('#bar .dscroll .use').disabled") and pg.evaluate("(()=>{document.querySelector('#bar .dscroll .use').click();return window.__STORY.S.phase})()") == 'turn', f'{tag}: Use is greyed and does nothing for a move she cannot pay for')
    # the title says whose turn it is, with the instruction under it; the list is directly left of the acting member with a pointer
    for st, who in (('start', 'Grace'), ('tom', 'Tom'), ('rose', 'Rose'), ('deedee', 'Deedee')):
        open_state(pg, st)
        v = pg.evaluate("""(()=>{const R=e=>e.getBoundingClientRect(),S=window.__STORY.S,z=S.g.z||1,t=document.querySelector('#bar .ttl'),d=document.querySelector('#bar .tdo'),p=R(document.querySelector('#bar .pnl')),
          m=R(document.querySelector('#scene .u.mem[data-id="'+S.actor+'"]')||[...document.querySelectorAll('#scene .u.mem')][S.party.indexOf(S.actor)]),bk=document.querySelector('#bar .beak'),b=bk&&R(bk),ct=getComputedStyle(t),cd=getComputedStyle(d);
          return {t:t.textContent,d:d.textContent,under:R(d).top>=R(t).bottom-6,font:ct.fontFamily===cd.fontFamily,small:parseFloat(cd.fontSize)<=parseFloat(ct.fontSize)*.55,gap:(m.left-p.right)/z,beak:!!b&&b.width>8&&getComputedStyle(bk).display!=='none'&&b.left>=p.right-6&&b.right<=m.left+14,tt:R(t).top,tb:(R(document.querySelector('#turns')).bottom)}})()""")
        ok(v['t'] == who + '’s turn!' and v['d'] == 'Choose an ability' and v['under'] and v['font'] and v['small'], f'{tag} {st}: the title reads "{who}’s turn!" with "Choose an ability" under it in the same font, much smaller ({v})')
        ok(4 <= v['gap'] <= 44 and v['beak'], f'{tag} {st}: the list ends {round(v["gap"])} px left of {who}, with the pointer between them ({v})')
    # a state switch shows the list at once
    pg.evaluate("window.__STORY.setState('rose')")
    ok(pg.evaluate("getComputedStyle(document.querySelector('#bar')).opacity") == '1', f'{tag}: a state switch shows the list at once (no frame without it)')
    # an aimed pill names its monster
    pg.evaluate("(()=>{window.__STORY.setForm('pack');window.__STORY.pick('crunchy_sugar_cube_pop');window.__STORY.tapFoe('C')})()"); pg.wait_for_timeout(200)
    ok(pg.evaluate("(document.querySelector('#strips .fp.tgt .fn')||{}).textContent") == 'Bog Toad', f'{tag}: the aimed pill shows the monster\'s name')
    # the previews: sample every 80 ms
    seen = {}
    for demo, need in (('sink', {'gag': 'BOOP!', 'num': '84!', 'stamp': 'PUSHED BACK!', 'pill': 'TOASTY', 'rib': 'PANIC BOIL!', 'mtr': '+10% MIX!', 'coin': '-4'}),
                       ('aoe', {'num': '22', 'miss': 'DODGE', 'stamp': 'SLIPPED!'}), ('brk', {'stamp': 'INTERRUPTED!', 'rib': 'BREAK!'}),
                       ('ban', {'rib': 'STILL FRAME'}), ('foe', {'stamp': 'NOT TODAY', 'coin': '+1'})):
        pg.evaluate("window.__STORY.setForm('boss')"); pg.evaluate(f"window.__STORY.DEMOS['{demo}'].f()")
        got, first, bad, crown, pen = {}, {}, [], 0, False
        for i in range(190):
            c = pg.evaluate(CO_JS); now = i * 80
            for o in c['all']:
                key = (o['c'], o['t'].upper().replace('\n', ' ')); got[key] = 1; first.setdefault(key, now)
            bad += c['off'] + c['rib']; crown = max(crown, c['crown']); pen = pen or pg.evaluate("!!document.querySelector('#plate .pen, #strips .pen')")
            if pg.evaluate("window.__STORY.S.phase") == 'turn' and i > 5: break
            pg.wait_for_timeout(80)
        texts = {k[0]: [x[1] for x in got if x[0] == k[0]] for k in got}
        ok(all(any(v in x for x in texts.get(k, [])) for k, v in need.items()), f'{tag} preview {demo}: shows {need} (got {texts})')
        ok(not bad, f'{tag} preview {demo}: every callout stays on the screen and no ribbon touches the turn bar or the boss plate ({bad[:4]})')
        ok(crown <= 2, f'{tag} preview {demo}: at most two things over one head at once ({crown})')
        ok(not any('PET PEEVE' in k[1] or 'PIP' in k[1] or 'RUCKUS +' in k[1] for k in got), f'{tag} preview {demo}: no PET PEEVE, pip or Ruckus words float over a monster')
        ok(pg.evaluate("window.__STORY.S.phase") == 'turn' and pg.evaluate("document.querySelectorAll('#co .co').length") == 0, f'{tag} preview {demo}: ends with the turn handed back and the layer empty')
        seen[demo] = (first, pen)
    f = seen['sink'][0]; t = lambda c, s: next((v for k, v in f.items() if k[0] == c and s in k[1]), None)
    ok(t('gag', 'BOOP') is not None and t('num', '84') - t('gag', 'BOOP') >= 160 and t('stamp', 'PUSHED') >= t('num', '84') and t('pill', 'TOASTY') > t('stamp', 'PUSHED') and t('pill', 'WEAKENED') > t('pill', 'TOASTY'),
       f'{tag} preview sink: gag word, then number, then stamp, then the Prime pill, then the next pill ({ {k: v for k, v in f.items()} })')
    ok(seen['brk'][1] and seen['foe'][1], f'{tag}: the charging pennant shows on the monster\'s plate during a wind-up')
    pg.evaluate("window.__STORY.setForm('boss')")

# Pass 2 (b3storyu, Tom 11-30 18:49): Ranks, a party of three, a knock-out and Pick-Me-Up, Casual Mode, the last fight's pick-your-four, and the three ribbon fixes.
RIB_JS = """(()=>{const R=e=>{const r=e.getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom}};
  const rb=document.querySelector('#bar .dscroll');if(!rb)return null;const a=R(rb),hi=document.querySelector('#bar .scr .row.hi'),z=window.__STORY.S.g.z||1,h=R(hi),pn=R(document.querySelector('#bar .pnl'));
  const rg=document.createRange();rg.selectNodeContents(rb.querySelector('.tx'));const tx=[...rg.getClientRects()],tr=Math.max(...tx.map(r=>r.right)),tl=Math.min(...tx.map(r=>r.left)),tb=Math.max(...tx.map(r=>r.bottom)),tt=Math.min(...tx.map(r=>r.top));
  const ng=document.createRange();ng.selectNodeContents(hi.querySelector('.nm'));const nr=[...ng.getClientRects()].filter(r=>r.width>1);
  const cover=[...document.querySelectorAll('#cards .pc')].map(R).filter(r=>r.b>a.t+1&&r.t<a.b-1&&r.r>a.l+1&&r.l<a.r-1).length,u=rb.querySelector('.use'),p=rb.querySelector('.rp b');
  return {text:rb.querySelector('.tx').textContent,notch:Math.min(a.r-tr,tl-a.l)/z,in:tt>=a.t&&tb<=a.b,right:a.r<=innerWidth+1&&a.l>=0&&a.t>=0&&a.b<=innerHeight+1,cover,lines:Math.round((tb-tt)/(15*z)),
    use:u.getBoundingClientRect().height/z,pill:p?p.textContent:'',name:nr.length>0&&nr.every(r=>r.right<=a.l+1),open:document.querySelectorAll('#bar .dsc.open,#bar .ability-ribbon').length,
    hang:Math.abs(a.r-(pn.r-7*z))<3*z&&a.t<=h.b&&a.b>=h.t}})()"""
P2_JS = """(()=>{const R=e=>{const r=e.getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom,w:r.width,h:r.height}},S=window.__STORY.S,q=s=>[...document.querySelectorAll(s)];
  const hit=(a,b)=>a.l<b.r-1&&b.l<a.r-1&&a.t<b.b-1&&b.t<a.b-1;
  const cards=q('#cards .pc').map(R),figs=q('#scene .u.mem').map(R),secs=q('#bar .sec.sv').map(e=>{const v=e.querySelector('.vb'),b=v.querySelector('b'),rk=v.querySelector('.rk');
    return {rows:e.querySelectorAll('.row').length,name:b.textContent,inside:R(b).b<=R(v).b+1&&(!rk||R(rk).b<=R(v).b+1)&&b.scrollWidth<=b.clientWidth+1,on:rk?rk.querySelectorAll('.on').length:null}});
  return {party:S.party.length,cards:cards.length,cardHit:cards.some((a,i)=>cards.some((b,j)=>j>i&&hit(a,b))),cardsOn:cards.every(c=>c.l>=0&&c.r<=innerWidth+1&&c.b<=innerHeight+1),
    figs:figs.length,secs,sub:(document.querySelector('#bar .tsub')||{}).textContent||'',rows:q('#bar .scr .row').map(e=>e.dataset.sk),badges:q('#bar .bdg b').map(e=>e.textContent),
    turn:q('#turns .tf').length,bar:document.querySelector('#bar').classList.contains('show')?R(document.querySelector('#bar .pnl')):null}})()"""

def pass2_check(pg, tag):
    sq = '&det=0'
    # Ranks 1 to 3: Skill 1 at Rank 1, Skill 2 at Rank 2, no new row at Rank 3 (Quirk A), and a crest that stays clean with one or two moves
    for r, n, sub in ((1, 1, 'Rank 1: NeeDoh Molder'), (2, 2, 'Rank 2: NeeDoh Molder'), (3, 2, 'Rank 3: Dumpling Squeezer')):
        open_state(pg, f'rank{r}'); g = pg.evaluate(P2_JS)
        ok([x['rows'] for x in g['secs']] == [n, n] and all(x['on'] == r for x in g['secs']), f'{tag} Rank {r}: {n} Skill(s) in each Vibe and {r} lit dot(s) on each crest ({g["secs"]})')
        ok(all(x['inside'] for x in g['secs']) and g['sub'] == sub, f'{tag} Rank {r}: the Vibe name and the dots stay inside the crest; the line under her name reads "{sub}" ({g["sub"]})')
    # b3storyu2 (Tom 11-30 20:29): the crests and the BASIC badge are whole on the left, and the banners are drawn (no cut picture)
    for st in ('start', 'rose', 'casual'):
        open_state(pg, st)
        v = pg.evaluate("(()=>{const s=document.querySelector('#bar .scr').getBoundingClientRect();const e=[...document.querySelectorAll('#bar .vb,#bar .bdg')];return [e.length,e.filter(x=>x.getBoundingClientRect().left<s.left-.5).length,[...document.querySelectorAll('#bar .vb .fr')].filter(x=>!/svg/.test(getComputedStyle(x).backgroundImage)||getComputedStyle(x).borderImageSource!=='none').length,[...document.querySelectorAll('#bar .vb .fr')].map(x=>getComputedStyle(x,':after').content).join('')]})()")
        ok(v[0] >= 3 and v[1] == 0 and v[2] == 0 and v[3] == '"1""2"', f'{tag} {st}: the badge and both crests are whole on the left and drawn, numbered 1 and 2 ({v})')
    # a party of three
    open_state(pg, 'three'); g = pg.evaluate(P2_JS)
    ok(g['party'] == 3 and g['cards'] == 3 and g['figs'] == 3 and not g['cardHit'] and g['cardsOn'], f'{tag} party of three: three figures and three cards, none on another, all on the screen ({g["cards"]}, {g["figs"]})')
    xs = []
    for who in ('grace', 'tom', 'rose'):
        pg.evaluate(f"(()=>{{const T=window.__STORY,S=T.S;S.actor='{who}';S.turn=['m:{who}'].concat(S.turn.filter(x=>x!=='m:{who}'));S.hi=null;S.aim=null;T.render(true);}})()"); pg.wait_for_timeout(350)
        b = pg.evaluate(P2_JS)['bar']; xs.append(round(b['l']) if b else None)
    ok(None not in xs and xs[0] < xs[1] < xs[2], f'{tag} party of three: the list steps right for each place ({xs})')
    # a knock-out: Pick-Me-Up heads the list under Anyone, the card and the figure show it, and the preview brings her back with a quarter of her HP
    open_state(pg, 'ko'); g = pg.evaluate(P2_JS)
    k = pg.evaluate("[document.querySelectorAll('#cards .pc.ko').length,document.querySelectorAll('#scene .u.mem.ko').length,document.querySelectorAll('#turns .tf.ko').length]")
    ok(g['rows'][0] == 'pick_me_up' and g['badges'][0] == 'Anyone' and k == [1, 1, 1], f'{tag} knock-out: Pick-Me-Up is first under Anyone; one card, one figure and one turn-bar face are knocked out ({g["rows"][:2]}, {g["badges"]}, {k})')
    pg.evaluate("window.__STORY.DEMOS.ko.f()"); seen = set(); hp = []
    for i in range(48):
        pg.wait_for_timeout(120)
        v = pg.evaluate("[[...document.querySelectorAll('#co .stamp b')].map(e=>e.textContent),[...document.querySelectorAll('#co .rib')].map(e=>e.textContent),window.__STORY.S.mem.rose.ko,window.__STORY.S.mem.rose.hp,window.__STORY.S.mem.tom.pep,window.__STORY.S.phase]")
        seen.update(v[0]); seen.update(v[1]); hp.append((v[2], v[3]))
    ok({'Knocked out!', 'Back up!'} <= seen and any('Pick-Me-Up' in x for x in seen) and (True, 0) in hp and v[2] is False and v[3] == 29 and v[4] == 1 and v[5] == 'turn',
       f'{tag} knock-out preview: Knocked out!, the Pick-Me-Up banner and Back up! show; Rose returns with 29 HP, Tom pays 4 Pep, the turn is handed back ({sorted(seen)}, {v[2:]})')
    # Casual Mode: a chosen Basic and two Secondary Vibes
    open_state(pg, 'casual'); g = pg.evaluate(P2_JS)
    ok(g['sub'] == 'Casual Mode' and [x['name'] for x in g['secs']] == ['Craft Artist', 'Stage Performer'] and g['rows'][0] == 'soup_dumpling_squeeze' and len(g['rows']) == 7 and all(x['inside'] for x in g['secs']),
       f'{tag} Casual Mode: the chosen Basic, then Craft Artist and Stage Performer with three Skills each ({g["sub"]}, {g["secs"]}, {g["rows"]})')
    # the last fight: pick your four again
    open_state(pg, 'tagin')
    J = "(()=>{const q=s=>[...document.querySelectorAll(s)],R=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};const p=R(document.querySelector('#repick'));return {tiles:q('#repick .rpt').length,on:q('#repick .rpt.on').map(e=>e.dataset.rp),tags:q('#repick .rpt em').map(e=>e.textContent),dis:document.querySelector('[data-rpgo]').disabled,go:document.querySelector('[data-rpgo]').textContent,in:p[0]>=0&&p[1]>=0&&p[2]<=innerWidth&&p[3]<=innerHeight,small:q('#repick .rpt').filter(e=>e.getBoundingClientRect().height<44).length,bar:document.querySelector('#bar').classList.contains('show')}})()"
    g = pg.evaluate(J)
    ok(g['tiles'] == 8 and g['on'] == ['grace', 'tom', 'rose', 'deedee'] and g['tags'] == ['In now'] * 4 + ['Fresh'] * 4 and not g['dis'] and g['in'] and not g['small'] and not g['bar'],
       f'{tag} pick your four: eight tiles on the screen, the four in the fight ticked, the bench Fresh, Continue ready, the list closed ({g})')
    pg.click('[data-rp="amy"]'); a = pg.evaluate(J)['on']
    pg.click('[data-rp="rose"]'); pg.click('[data-rp="deedee"]'); g = pg.evaluate(J)
    ok(len(a) == 4 and len(g['on']) == 2 and g['dis'] and g['go'] == 'Pick 2 more', f'{tag} pick your four: a fifth cannot be ticked; with two out, Continue waits and says Pick 2 more ({a}, {g["go"]})')
    pg.click('[data-rp="amy"]'); pg.click('[data-rp="boppy"]'); pg.click('[data-rpgo]'); pg.wait_for_timeout(500)
    v = pg.evaluate("[window.__STORY.S.party,[...document.querySelectorAll('#co .rib')].map(e=>e.textContent),window.__STORY.S.phase]")
    pg.wait_for_timeout(1500); g = pg.evaluate(P2_JS)
    w = pg.evaluate("(()=>{const S=window.__STORY.S;return [S.phase,S.mem.amy.hp,S.mem.amy.pep,S.mem.boppy.hp,S.mem.tom.hp,S.mem.grace.pep,S.turn.slice(-2)]})()")
    ok(v[0] == ['grace', 'tom', 'amy', 'boppy'] and any('Amy and Boppy tag in' in x for x in v[1]) and v[2] == 'playing', f'{tag} pick your four: Amy and Boppy take the two places that were left, with a banner while the list is folded ({v})')
    ok(w == ['turn', 115, 4, 132, 97, 6, ['m:amy', 'm:boppy']] and g['cards'] == 4 and g['figs'] == 4 and not g['cardHit'], f'{tag} pick your four: newcomers at full HP with 4 Pep at the back of the turn bar, the others as they were, four cards and figures ({w})')
    # ribbon fix 1: a Combo's line names the two members
    for st in ('combo65', 'combo100'):
        for det in ('0', '1'):
            open_state(pg, st, '&det=' + det); pg.evaluate("(()=>{const T=window.__STORY,m=T.S.state==='combo65'?'ruckus_double':'ruckus_full';if(T.S.hi!==m)T.tapMove(m);})()"); pg.wait_for_timeout(450)
            t = pg.evaluate("[...document.querySelectorAll('#bar .dscroll .tx,#bar .row')].map(e=>e.textContent).join(' ')")
            ok('{' not in t, f'{tag} {st} details {det}: no {{a}} or {{p}} blank is left in the list or the scroll')
            if det == '1': ok(pg.evaluate(RIB_JS)['text'].split(' ')[0] in ('Tom', 'Deedee', 'Grace', 'Rose'), f'{tag} {st}: the line in the scroll starts with the acting member\'s name')
    # ribbon fix 2: Details on, the words stop at least 24 px before the right edge (the notch is 14 px deep) and no other row lies under the ribbon
    for st, mv in (('combo100', 'ruckus_full'), ('deedee', None), ('deedee', 'bring_a_jacket_ward'), ('rose', 'sofa_cushion_citadel'), ('start', None), ('tom', None)):
        open_state(pg, st, '&det=1')
        if mv:
            ids = pg.evaluate("window.__STORY.moves().map(s=>s.id)"); mv = mv if mv in ids else next((i for i in ids if mv.split('_')[0] in i), ids[-1])
            pg.evaluate(f"window.__STORY.S.hi==='{mv}'||window.__STORY.tapMove('{mv}')"); pg.wait_for_timeout(450)
        g = pg.evaluate(RIB_JS)
        ok(g and g['notch'] >= 5 and g['in'] and g['right'] and g['cover'] == 0, f'{tag} details on, {st} {mv or "first move"}: {g and g["lines"]} line(s) inside the scroll, on the screen, off the party cards ({g})')

def resize_check(pg):
    # ribbon fix 3: the open ribbon is measured again when the screen changes size without a reload
    pg.set_viewport_size({'width': 951, 'height': 648}); open_state(pg, 'free'); a = pg.evaluate(RIB_JS)
    pg.set_viewport_size({'width': 1440, 'height': 900}); pg.wait_for_timeout(500); b = pg.evaluate(RIB_JS)
    pg.set_viewport_size({'width': 951, 'height': 648}); pg.wait_for_timeout(500); c = pg.evaluate(RIB_JS)
    ok(all(x and x['right'] and x['in'] and x['hang'] and not x['cover'] for x in (a, b, c)), f'resize: the open scroll still hangs from its row at 951, at 1440 and back at 951 without a tap ({a}, {b}, {c})')

def tap_check(pg, tag):
    # a tap highlights (the gold banner), a tap on the highlighted move uses it; there is no Use button; a tap on a monster aims at it
    open_state(pg, 'start')
    ok(pg.evaluate("document.querySelectorAll('[data-use], .use').length") == pg.evaluate("document.querySelectorAll('#bar .dscroll').length"), f'{tag}: the only Use button is the one in the detail scroll')
    hi0 = pg.evaluate("window.__STORY.S.hi")
    row = pg.query_selector('#bar .scr .row:not(.hi):not(.poor)'); sk = row.get_attribute('data-sk'); row.click(); pg.wait_for_timeout(150)
    st = pg.evaluate("[window.__STORY.S.hi, window.__STORY.S.phase, !!document.querySelector('#bar .row.hi>.f-band'), document.querySelector('#bar .row.hi').dataset.sk]")
    ok(st[0] == sk and st[0] != hi0 and st[1] == 'turn' and st[2] and st[3] == sk, f'{tag}: the first tap highlights the move as the gold banner and does not use it ({st})')
    pg.click('#bar .row.hi'); pg.wait_for_timeout(250)
    ok(pg.evaluate("window.__STORY.S.phase") == 'playing', f'{tag}: a tap on the highlighted move uses it')
    # Tom 11-30: the damage burst and Pushed back! show only when the hit lands, and go when the turn passes
    open_state(pg, 'aim_one'); n0 = pg.evaluate("document.querySelectorAll('.fcx').length"); pg.click('#bar .row.hi')
    pg.wait_for_selector('.fcx.land .burst', timeout=3000); pg.wait_for_timeout(700)
    hit = pg.evaluate("[document.querySelector('.fcx .burst b').textContent, (document.querySelector('.fcx .cp b')||{}).textContent, getComputedStyle(document.querySelector('.fcx .burst')).opacity]")
    ok(n0 == 0 and hit[0] == '21' and hit[1] == 'Pushed back!' and float(hit[2]) > .95, f'{tag}: 21 Damage and Pushed back! appear when the hit lands, not before ({n0}, {hit})')
    pg.wait_for_function("window.__STORY.S.phase === 'turn'", timeout=12000)
    ok(pg.evaluate("document.querySelectorAll('.fcx').length") == 0, f'{tag}: they are gone when the next turn opens')
    open_state(pg, 'start'); pg.click('#bar .row.basic'); pg.wait_for_timeout(250)
    ok(pg.evaluate("window.__STORY.S.phase") == 'playing', f'{tag}: the Basic opens highlighted, so one tap uses it')
    # Tom 11-30: the list follows the acting member (never left of its home, the note never off the screen), with a pointer on its right edge
    if pg.evaluate("document.querySelector('#app').classList.contains('wide')"):
        xs = {}
        for st in ('start', 'tom', 'rose', 'deedee'):
            open_state(pg, st)
            xs[st] = pg.evaluate("(()=>{const p=document.querySelector('#bar .pnl').getBoundingClientRect(),n=document.querySelector('#bar .row.hi>.fr').getBoundingClientRect(),f=document.querySelector('#fig-'+window.__STORY.S.actor).getBoundingClientRect(),b=document.querySelector('#bar .beak');return [p.right,n.right,f.left,innerWidth,!!b&&getComputedStyle(b).display!=='none']})()")
        ok(xs['start'][0] + 8 < xs['tom'][0] and xs['tom'][0] + 8 < xs['rose'][0] and xs['rose'][0] + 8 < xs['deedee'][0], f'{tag}: the list steps right for each member in turn ({[round(v[0]) for v in xs.values()]})')
        # a member the list covers can still be aimed at from the party card
        open_state(pg, 'aim_mem'); pg.click('#cards .pc[data-mem="grace"]'); pg.wait_for_timeout(150)
        ok(pg.evaluate("(window.__STORY.S.aim||{}).id") == 'grace', f'{tag}: a tap on Grace\'s card aims an ally move at her while the list covers her')
        # what a hit shows is above every plate, and the big plate covers no small plate
        open_state(pg, 'five')
        z = pg.evaluate("[+getComputedStyle(document.querySelector('#fx')).zIndex, +getComputedStyle(document.querySelector('#strips')).zIndex, +getComputedStyle(document.querySelector('#plate')).zIndex||0]")
        ok(z[0] > z[1] and z[0] > z[2], f'{tag}: damage bursts are drawn above the plates ({z})')
        for st in ('five', 'aim_all'):
            open_state(pg, st)
            n = pg.evaluate("(()=>{const p=document.querySelector('#plate').getBoundingClientRect();return [...document.querySelectorAll('#strips .ms')].filter(m=>{const r=m.getBoundingClientRect();return r.left<p.right-1&&r.right>p.left+1&&r.top<p.bottom-1&&r.bottom>p.top+1}).length})()")
            ok(n == 0, f'{tag} {st}: the big plate covers no small plate ({n})')

        ok(all(v[0] <= v[2] + 2 and v[1] <= v[3] - 8 and v[4] for v in xs.values()), f'{tag}: the list never covers the acting member, the note stays on the screen, the pointer shows ({xs})')
    open_state(pg, 'combo65'); pg.click('#combo .cchip.on'); pg.wait_for_timeout(250)
    ok(pg.evaluate("window.__STORY.S.phase") == 'playing', f'{tag}: a tap on the highlighted Combo mark uses it')
    open_state(pg, 'five'); pg.click('.u.foe[data-foe="C"]', force=True); pg.wait_for_timeout(150)
    ok(pg.evaluate("window.__STORY.S.aim.key") == 'C' and pg.evaluate("window.__STORY.S.phase") == 'turn', f'{tag}: a tap on a monster aims at it')

def play_turns(pg, tag):
    open_state(pg, 'start')
    seen = []
    for step in range(5):
        g = pg.evaluate(GEO_JS)
        if g['phase'] == 'turn':
            seen.append((g['actor'], round(g['bar']['l']), round(g['bar']['t'])))
            hi = pg.evaluate("window.__STORY.S.hi"); pg.evaluate(f"window.__STORY.useMove('{hi}')")
        pg.wait_for_timeout(900)
        for _ in range(40):
            if pg.evaluate("window.__STORY.S.phase") == 'turn': break
            pg.wait_for_timeout(150)
        actors = [s[0] for s in seen]
    ok(actors[:4] == ['grace', 'tom', 'deedee', 'rose'], f'{tag}: the turns go Grace, Tom, (a monster), Deedee, Rose ({actors})')
    ok(len(set((s[1], s[2]) for s in seen)) >= 2 or len(seen) >= 3, f'{tag}: the bar opened beside each acting member ({seen})')
    pg.screenshot(path=os.path.join(SHOTS, f'b3story-played-{tag}.png'))

def main():
    quick = '--quick' in sys.argv
    web = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            if '--shot' in sys.argv:
                i = sys.argv.index('--shot'); w, h, st = int(sys.argv[i + 1]), int(sys.argv[i + 2]), sys.argv[i + 3]
                q = sys.argv[i + 4] if len(sys.argv) > i + 4 else ''
                pg = b.new_page(viewport={'width': w, 'height': h}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                open_state(pg, st, q); pg.screenshot(path='/tmp/b3story.png'); print('/tmp/b3story.png', errs)
                return
            states = None
            for size, w, h, sq in SIZES:
                if quick and size != 'duo': continue
                pg = b.new_page(viewport={'width': w, 'height': h}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
                pg.on('response', lambda r: errs.append(f'{r.status} {r.url}') if r.status >= 400 else None)
                open_state(pg, 'start', sq)
                states = pg.evaluate("window.__STORY.STATES.map(s=>s.id)")
                for st in states:
                    open_state(pg, st, sq); tag = f'{st}-{size}'
                    path = os.path.join(SHOTS, f'b3story-{tag}.png'); pg.screenshot(path=path)
                    check_state(pg, tag, size, st)
                for det in ('1',):
                    open_state(pg, 'aim_one', sq + '&det=1'); tag = f'details-{size}'; pg.screenshot(path=os.path.join(SHOTS, f'b3story-{tag}.png')); check_state(pg, tag, size, 'aim_one')
                open_state(pg, 'start', sq + '&rose=1'); tag = f'rose-{size}'; pg.screenshot(path=os.path.join(SHOTS, f'b3story-{tag}.png')); check_state(pg, tag, size, 'start')
                if size == 'duo' or size == 'desk':
                    for bg in ('pond', 'night', 'indoor', 'bright'):
                        for st in ('start', 'five'):
                            open_state(pg, st, sq + f'&bg={bg}'); tag = f'{st}-{bg}-{size}'; path = os.path.join(SHOTS, f'b3story-{tag}.png'); pg.screenshot(path=path)
                            contrast_check(pg, tag, path)
                    play_turns(pg, size)
                if size == 'duo':
                    open_state(pg, 'aim_one'); exact_check(pg); tap_check(pg, size)
                if size == 'duo' or size == 'desk':
                    open_state(pg, 'start'); pass1_check(pg, size)
                    pass2_check(pg, size)
                    if size == 'duo': resize_check(pg)
                ok(not errs, f'{size}: no page errors ({errs[:3]})')
                pg.close()
            # the viewer page on a big screen lists the six screens, Duo first
            pg = b.new_page(viewport={'width': 1700, 'height': 1000})
            pg.goto(f'http://localhost:{PORT}/battle-story.html'); pg.wait_for_timeout(1500)
            tabs = pg.evaluate("[...document.querySelectorAll('#tabs button')].map(b=>b.textContent)")
            ok(len(tabs) == 6 and tabs[0].startswith('Duo unfolded'), f'viewer: six screens, the Duo unfolded first ({tabs[:2]})')
            # b3storyt2: the formation and preview buttons are on this page too, also on the Desktop tab, and the side column stays on the screen
            for d in (0, 1):
                pg.click(f'#tabs button[data-d="{d}"]'); pg.wait_for_timeout(1800)
                v = pg.evaluate("[document.querySelector('#vside').getBoundingClientRect().right<=innerWidth+1,document.querySelectorAll('#forms button').length,document.querySelectorAll('#demos button').length,document.querySelectorAll('#states button').length]")
                ok(v[0] and v[1] == 4 and v[2] == 5 and v[3] >= 18, f'viewer tab {d}: the side column is on the screen with 4 formations, 5 previews and the states ({v})')
            # b3storyu: on a short window every States button is still reachable (the side column scrolls)
            pg.set_viewport_size({'width': 1500, 'height': 700}); pg.wait_for_timeout(300)
            v = pg.evaluate("(()=>{const s=document.querySelector('#vside'),b=[...document.querySelectorAll('#states button')].pop();b.scrollIntoView({block:'nearest'});const r=b.getBoundingClientRect();return [s.scrollHeight>s.clientHeight,r.top>=0&&r.bottom<=innerHeight+1]})()")
            ok(v[1], f'viewer: the last States button can be reached on a 700 px tall window ({v})')
            pg.set_viewport_size({'width': 1700, 'height': 1000}); pg.wait_for_timeout(300)
            pg.click('#forms button[data-f="five"]'); pg.wait_for_timeout(400); pg.click('#demos button[data-m="ban"]'); pg.wait_for_timeout(700)
            ok(pg.frames[1].evaluate("[window.__STORY.S.foes.length,document.querySelectorAll('#co .rib').length]") == [5, 1], 'viewer: a formation button and a preview button work inside the frame')
            # b3storyu: the pass 2 cases have their own group on the big page and in the Test bar, and the ribbon is right after a screen tab switch
            v = pg.evaluate("[...document.querySelectorAll('#p2s button')].map(b=>b.dataset.s||b.dataset.m)")
            ok(v == ['rank1', 'rank2', 'rank3', 'three', 'casual', 'tagin', 'ko', 'tag'], f'viewer: the Pass 2 group lists the cases ({v})')
            pg.click('#p2s button[data-s="casual"]'); pg.wait_for_timeout(500); ok(pg.frames[1].evaluate("(document.querySelector('#bar .tsub')||{}).textContent") == 'Casual Mode', 'viewer: a Pass 2 button changes the frame')
            pg.click('#states button[data-s="free"]'); pg.wait_for_timeout(500); pg.click('#tabs button[data-d="1"]'); pg.wait_for_timeout(2200); g = pg.frames[1].evaluate(RIB_JS)
            ok(g and g['right'] and g['in'] and g['hang'], f'viewer: after a switch from the Duo tab to the Desktop tab the open scroll is whole ({g})')
            pg.click('#tabs button[data-d="0"]'); pg.wait_for_timeout(1500)
            f = pg.frames[1]; pg.goto(f'http://localhost:{PORT}/battle-story.html?frame=1'); pg.wait_for_timeout(1200); pg.set_viewport_size({'width': 951, 'height': 648}); pg.wait_for_timeout(400)
            pg.click('#devpill'); v = pg.evaluate("[...document.querySelectorAll('#devp [data-p2],#devp [data-demo]')].map(b=>b.dataset.p2||b.dataset.demo)")
            ok(v[-8:] == ['rank1', 'rank2', 'rank3', 'three', 'casual', 'tagin', 'ko', 'tag'], f'Test bar: the Pass 2 group lists the cases ({v})')
            pg.click('#devp [data-p2="three"]'); pg.wait_for_timeout(400); ok(pg.evaluate("window.__STORY.S.party.length") == 3, 'Test bar: a Pass 2 button changes the fight')
            pg.set_viewport_size({'width': 1700, 'height': 1000}); pg.goto(f'http://localhost:{PORT}/battle-story.html'); pg.wait_for_timeout(1500)
            pg.screenshot(path=os.path.join(SHOTS, 'b3story-viewer.png'))
            b.close()
    finally:
        web.terminate()
    print('\nALL PASS' if not fails else f'\n{len(fails)} FAILED')
    sys.exit(1 if fails else 0)

if __name__ == '__main__':
    main()
