#!/usr/bin/env python3
"""Stage C screens of Battle spec v12.1 (build v12ledger, card c-v12ledger): the move list's MAIN and MINOR pennant (spec 2.7), the Extra Vibes Picker and its second Basic
(1.4, 2.1), the A and B path switch of a Core Skill at Rank 5 (1.3), the new Casual Mode (1.4), the save fields, and the two stars at Rank 3.
The rules themselves (all 240 paths, stars, the picker's limits, the migration) are checked in node by tools/b3-check-v12f.js through `node tools/b3-sim.js check`.

Part A  the move list at the Duo (951 x 648), the folded Duo upright (466 x 657) and an iPhone (393 x 852): the pennant is there, names MINOR while MAIN shows and MAIN while MINOR
        shows, is a 44 px tap; MAIN holds at most 7 rows; on the Duo seven rows (Basic, five Skill slots, Pick-Me-Up) need no scroll; a tap on the pennant shows the MINOR rows and
        back; the second Basic is under MINOR and not under MAIN; a member with no MINOR picks has no pennant; the highlight follows a move into the other frame.
Part B  the Vibes page (Battle Lab book) at the five sizes of tools/m2_test.py: the Extra Vibes Picker on the Minor Vibe (picks, the limit of 2 taking the oldest, the second
        Basic), the path switch on every Core Skill of a Rank 5 Vibe (and none below Rank 5, with the stars at Rank 3), Casual Mode on and off with its 3 picks across both other
        Vibes; nothing overflows, no text is under 12.5 px, no tap is under 44 px, no dash.
Part C  the save: Casual Mode, the picks and the paths go into a save snapshot and come back; a save without them loads as the defaults.
Run (repo root): python3 tools/b3_ledger_test.py     Env: OUT = folder for the screenshots (default tools/shots).
"""
import functools, http.server, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', os.path.join(ROOT, 'tools', 'shots'))
os.makedirs(OUT, exist_ok=True)
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg)
        print('FAIL', msg)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def handle_error(self, *a):
        pass


srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

# name, width, height, query, a scroll must not be needed for seven rows (oldlist1: no wide size, the Duo sideways has the radial menu)
LIST_SIZES = [('fold', 466, 657, '', False), ('iphone', 393, 852, '', False), ('foldside', 678, 445, '', False), ('side', 852, 393, '', False)]
PAGE_SIZES = [('duo', 951, 648, '?duo=1'), ('phone', 393, 852, ''), ('land', 852, 393, ''), ('fold', 466, 657, ''), ('desk', 1280, 720, '')]

LIST = """()=>{ const scr=document.querySelector('#b3-list .scr'),pen=document.querySelector('#b3-list .pen');
  const rows=[...document.querySelectorAll('#b3-list .pnl .row[data-i]')],r=pen?pen.getBoundingClientRect():null;
  return {tab:BL.tab,sel:B3.sel,rows:rows.map(e=>e.querySelector('.nm').textContent.replace(/^[^A-Za-z"]*/,'').replace(/^\\d+\\s*Pep/,'').trim()),ids:rows.map(e=>e.dataset.id),
    locks:document.querySelectorAll('#b3-list .lock').length,secs:document.querySelectorAll('#b3-list .sec').length,
    scroll:scr?scr.scrollHeight-scr.clientHeight:0,pen:pen?pen.textContent.trim():null,penBox:r?[Math.round(r.width),Math.round(r.height)]:null,
    penIn:r?(r.left>=0&&r.top>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1):null,
    minor:B3.actor.pocketSkills.slice(),actor:B3.actor.id}; }"""

AUDIT = """()=>{ const root=document.getElementById('m2'); const bad={over:[],small:[],targets:[],dash:[]};
  const rr=root.getBoundingClientRect();
  for(const p of root.querySelectorAll('.m2-page')) {
    const r=p.getBoundingClientRect();
    const ys=e=>{ const o=getComputedStyle(e).overflowY; return o==='auto'||o==='scroll'; };
    const inScroll=c=>{ for(let x=c;x&&x!==p.parentElement;x=x.parentElement) { if(x!==c&&ys(x)) return true; if(x===p&&ys(x)) return true; } return false; };
    if(p.scrollWidth>p.clientWidth+1||(!ys(p)&&p.scrollHeight>p.clientHeight+1)) bad.over.push('page scroll '+p.className+' '+p.scrollWidth+'x'+p.scrollHeight+' in '+p.clientWidth+'x'+p.clientHeight);
    for(const c of p.querySelectorAll('*')) { if(c.classList.contains('m2-fig')) continue; const b=c.getBoundingClientRect(); if(!b.width||!b.height) continue;
      const sc=inScroll(c);
      if((!sc&&(b.bottom>r.bottom+1.5||b.top<r.top-1.5))||b.right>r.right+1.5||b.left<r.left-1.5) bad.over.push((c.className||c.tagName)+' leaves its page by '+Math.round(Math.max(b.bottom-r.bottom,b.right-r.right,r.left-b.left,r.top-b.top))); }
  }
  const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
  while(w.nextNode()) { const n=w.currentNode; const t=n.textContent.trim(); if(!t) continue; const e=n.parentElement; const cs=getComputedStyle(e);
    const b=e.getBoundingClientRect(); if(!b.width||!b.height||cs.visibility==='hidden'||cs.display==='none') continue;
    let hid=false; for(let x=e;x&&x!==root;x=x.parentElement) { if(getComputedStyle(x).display==='none') { hid=true; break; } } if(hid) continue;
    if(parseFloat(cs.fontSize)<12.5) bad.small.push(t.slice(0,24)+' '+cs.fontSize);
    if(/[\\u2014\\u2013]/.test(t)) bad.dash.push(t.slice(0,30)); }
  for(const b of root.querySelectorAll('[data-m2]')) { const r=b.getBoundingClientRect(); if(!r.width) continue; if(r.width<43.5||r.height<43.5) bad.targets.push((b.dataset.k||b.className)+' '+Math.round(r.width)+'x'+Math.round(r.height)); }
  return bad; }"""


def wait_cmd(pg, t=40000):
    pg.wait_for_function("()=>window.__LE.battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=t)


def start_fight(pg, seed=7, reset=True):
    pg.evaluate("([s,r])=>{ if(r) b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; b3Lab(0,{seed:s}); }", [seed, reset])
    wait_cmd(pg)
    pg.wait_for_timeout(450)
    pg.evaluate("()=>b3Select(b3DeckStart())")
    pg.wait_for_timeout(250)


def real(errs):
    return [e for e in errs if 'AudioContext' not in e]


def part_a(br):
    for name, w, h, q, noscroll in LIST_SIZES:
        pg = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1).new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html' + q)
        pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
        E = pg.evaluate
        start_fight(pg)
        v = E(LIST)
        t = f'list {name}'
        check(v['actor'] == 'grace' and len(v['minor']) == 2, f'{t}: the sample turn is Grace with 2 MINOR picks: {v["actor"]} {v["minor"]}')
        check(v['pen'] == 'MINOR' and v['tab'] == 'main', f'{t}: MAIN shows with a MINOR pennant: {v["pen"]} {v["tab"]}')
        check(v['penBox'] and v['penBox'][0] >= 43.5 and v['penBox'][1] >= 43.5 and v['penIn'], f'{t}: the pennant is a 44 px tap and on the screen: {v["penBox"]} {v["penIn"]}')
        check(not any(i in v['minor'] for i in v['ids']), f'{t}: MAIN holds none of the MINOR moves: {v["ids"]}')
        check(len(v['rows']) + v['locks'] <= 7, f'{t}: MAIN holds {len(v["rows"])} rows and {v["locks"]} locks, at most 7')
        if noscroll:
            check(v['scroll'] <= 1, f'{t}: MAIN needs a scroll of {v["scroll"]} px')
        E("()=>{ const g=B3.F.party.find(p=>p.id==='rose'); g.ko=true; B3.deck=b3DeckBuild(); b3Render(); }")
        pg.wait_for_timeout(250)
        v7 = E(LIST)
        check('pick_me_up' in v7['ids'], f'{t}: Pick-Me-Up is on MAIN when someone is down: {v7["ids"]}')
        check(len(v7['rows']) + v7['locks'] == 7, f'{t}: Basic, five Skill slots and Pick-Me-Up make 7 rows: {len(v7["rows"])} + {v7["locks"]} locks')
        if noscroll:
            check(v7['scroll'] <= 1, f'{t}: seven rows need a scroll of {v7["scroll"]} px on the Duo')
            pg.screenshot(path=os.path.join(OUT, f'b3-ledger-list-{name}-main7.png'))
        E("()=>{ const g=B3.F.party.find(p=>p.id==='rose'); g.ko=false; B3.deck=b3DeckBuild(); b3Render(); }")
        # the pennant switches the same frame
        pg.click('#b3-list .pen')
        pg.wait_for_timeout(250)
        m = E(LIST)
        check(m['tab'] == 'minor' and m['pen'] == 'MAIN' and m['sel'] == -1, f'{t}: the pennant shows MINOR and names MAIN, nothing highlighted: {m["tab"]} {m["pen"]} {m["sel"]}')
        check(sorted(m['ids']) == sorted(v['minor']) and not m['scroll'] > 1, f'{t}: MINOR holds the 2 picks: {m["ids"]} want {v["minor"]}, scroll {m["scroll"]}')
        if noscroll:
            pg.screenshot(path=os.path.join(OUT, f'b3-ledger-list-{name}-minor.png'))
        # the highlight carries its frame
        E("()=>b3Select(B3.deck.findIndex(e=>e.grp==='main'))")
        pg.wait_for_timeout(200)
        check(E(LIST)['tab'] == 'main', f'{t}: highlighting a MAIN move shows MAIN')
        E("()=>b3Select(B3.deck.findIndex(e=>e.grp==='pocket'))")
        pg.wait_for_timeout(200)
        check(E(LIST)['tab'] == 'minor', f'{t}: highlighting a MINOR move shows MINOR (the keys cross from one frame to the other)')
        pg.click('#b3-list .pen')
        pg.wait_for_timeout(200)
        check(E(LIST)['tab'] == 'main', f'{t}: the pennant goes back to MAIN')
        # a new turn opens on MAIN
        E("()=>{ BL.tab='minor'; }")
        v5 = E("()=>{ const keep=b3Rec, m=B3.deck.find(e=>e.grp==='pocket'); b3Rec=()=>({skill:m.id,target:null}); b3OpenDeck(); b3CmdPick('moves'); b3Rec=keep; return m.id; }")
        pg.wait_for_timeout(250)
        r5 = E(LIST)
        check(r5['tab'] == 'minor' and v5 in r5['ids'], f'{t}: a turn whose recommended move is a MINOR pick opens on MINOR, so Try this is on screen: {r5["tab"]} {r5["ids"]} want {v5}')
        E("()=>{ b3OpenDeck(); b3CmdPick('moves'); }")
        pg.wait_for_timeout(200)
        check(E(LIST)['tab'] == 'main', f'{t}: a turn with no recommended MINOR move opens on MAIN')
        # the second Basic is a MINOR row and not a MAIN one
        E("()=>{ const L=b3LabBook().grace; b3SetBasic('grace',L,B3_VIBES[L.pocket].basic); b3LabSave(); }")
        start_fight(pg, reset=False)
        v2 = E(LIST)
        b2 = E("()=>B3_VIBES[b3LabBook().grace.pocket].basic")
        check(v2['tab'] == 'main' and b2 not in v2['ids'], f'{t}: the second Basic is not on MAIN: {v2["ids"]}')
        pg.click('#b3-list .pen')
        pg.wait_for_timeout(250)
        v3 = E(LIST)
        check(b2 in v3['ids'] and len(v3['ids']) == 3, f'{t}: MINOR holds the 2 picks and the second Basic: {v3["ids"]}')
        check(v3['scroll'] <= 1 or not noscroll, f'{t}: MINOR needs a scroll of {v3["scroll"]} px')
        # no MINOR picks: no pennant
        E("()=>{ const L=b3LabBook().grace; L.basic=null; L.minor=[]; b3LabSave(); }")
        start_fight(pg, reset=False)
        v4 = E(LIST)
        check(v4['pen'] is None and v4['tab'] == 'main', f'{t}: with no MINOR picks there is no pennant: {v4["pen"]}')
        E("()=>{ b3LabReset(); }")
        check(not real(errs), f'{t}: page errors {real(errs)[:3]}')
        pg.context.close()


def open_lab(pg, rank):
    pg.evaluate("()=>{ b3LabReset(); splash.active=true; m2OpenLab(); }")
    pg.wait_for_timeout(350)
    pg.click(f'#m2 [data-m2=rank][data-a="{rank}"]')
    pg.wait_for_timeout(250)
    pg.evaluate("()=>{ M2.who='grace'; M2.vibe=null; m2Render(); }")
    pg.wait_for_timeout(250)


def tap(pg, k):
    pg.click(f'#m2 [data-k="{k}"]')
    pg.wait_for_timeout(220)


def audit(pg, tag):
    bad = pg.evaluate(AUDIT)
    for k, v in bad.items():
        if v:
            check(False, f'{tag}: {k}: {v[:6]}')


def part_b(br):
    for name, w, h, q in PAGE_SIZES:
        pg = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1).new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html' + q)
        pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
        E = pg.evaluate
        t = f'vibes {name}'
        open_lab(pg, 5)
        L = "()=>{ const L=b3LabBook().grace; return {main:L.main,pocket:L.pocket,minor:L.minor,basic:L.basic,casual:L.casual,fork:L.fork||{}}; }"
        s = E(L)
        check(E("()=>document.querySelectorAll('#m2 .m2-vcard').length") == 4, f'{t}: three Vibe cards and the Casual Mode card')
        # the Extra Vibes Picker, on the Minor Vibe
        tap(pg, 'vc-' + s['pocket'])
        txt = E("()=>document.getElementById('m2').innerText")
        check('Extra Vibes Picker' in txt.title().replace('Vibes Picker', 'Vibes Picker') or 'EXTRA VIBES PICKER' in txt.upper(), f'{t}: the picker is called Extra Vibes Picker')
        check('pocket picker' not in txt.lower(), f'{t}: the old name is gone')
        rows = E("()=>[...document.querySelectorAll('#m2 [data-m2=minor]')].map(b=>b.dataset.a)")
        check(len(rows) == 4, f'{t}: the Minor Vibe offers its 4 Core Skills at Rank 5: {rows}')
        audit(pg, t + ' picker')
        if name in ('duo', 'phone'):
            pg.screenshot(path=os.path.join(OUT, f'b3-ledger-vibes-{name}-picker.png'))
        s = E(L)
        cur = E("()=>b3MinorList('grace',b3LabBook().grace)")
        check(len(cur) == 2, f'{t}: 2 picks to start with: {cur}')
        new = [r for r in rows if r not in cur][0]
        tap(pg, 'xp-' + new)
        s = E(L)
        now = E("()=>b3MinorList('grace',b3LabBook().grace)")
        check(len(now) == 2 and new in now and cur[0] not in now, f'{t}: a third pick takes the place of the oldest: {cur} then {now}')
        tap(pg, 'xp-' + new)
        now = E("()=>b3MinorList('grace',b3LabBook().grace)")
        check(len(now) == 1 and new not in now, f'{t}: tapping a pick puts it back: {now}')
        tap(pg, 'xp-' + new)
        check(E("()=>b3MinorList('grace',b3LabBook().grace)").count(new) == 1, f'{t}: and picks it again')
        bs = E("()=>B3_VIBES[b3LabBook().grace.pocket].basic")
        tap(pg, 'xb-' + bs)
        check(E(L)['basic'] == bs and E("()=>b3Basic2('grace',b3LabBook().grace)") == bs, f'{t}: the second Basic is switched on')
        tap(pg, 'xb-' + bs)
        check(E(L)['basic'] is None, f'{t}: and off again')
        # the path switch on the Minor Vibe's Core Skills
        sk = E("()=>b3CoreOpen(b3LabBook().grace,b3LabBook().grace.pocket)[0]")
        check(E("()=>document.querySelectorAll('#m2 .m2-fk').length") == 4, f'{t}: every Core Skill of a Rank 5 Vibe has a path switch')
        pg.evaluate("(k)=>document.querySelector('[data-k=\"'+k+'\"]').scrollIntoView({block:'center'})", f'fk-{sk}-B')
        tap(pg, f'fk-{sk}-B')
        check(E(L)['fork'].get(sk) == 'B' and 'Path B.' in E("()=>document.getElementById('m2').innerText"), f'{t}: Path B is taken and its words show')
        audit(pg, t + ' paths')
        if name in ('duo', 'phone'):
            pg.screenshot(path=os.path.join(OUT, f'b3-ledger-vibes-{name}-paths.png'))
        pg.evaluate("(k)=>document.querySelector('[data-k=\"'+k+'\"]').scrollIntoView({block:'center'})", f'fk-{sk}-A')
        tap(pg, f'fk-{sk}-A')
        check(sk not in E(L)['fork'], f'{t}: Path A is the default and is kept as no entry')
        # the Main Vibe at Rank 5, 3 and 2
        tap(pg, 'vc-' + s['main'])
        check(E("()=>document.querySelectorAll('#m2 .m2-fk').length") >= 4 and '★★' in E("()=>document.getElementById('m2').innerText"), f'{t}: the Main Vibe at Rank 5 has path switches and two stars')
        check('Extra Vibes Picker'.upper() not in E("()=>document.getElementById('m2').innerText").upper(), f'{t}: the Main Vibe has no picker')
        for rk, stars, forks in ((3, True, False), (2, False, False)):
            pg.click(f'#m2 [data-m2=rank][data-a="{rk}"]')
            pg.wait_for_timeout(250)
            tap(pg, 'vc-' + s['main'])
            tx = E("()=>document.getElementById('m2').innerText")
            check(('★★' in tx) == stars and E("()=>document.querySelectorAll('#m2 .m2-fk').length") == 0, f'{t}: Rank {rk}: stars {stars}, no path switch')
            check(('Rank 5: every Core Skill gets two paths' in tx) and (('Rank 3: two stars' in tx) == (not stars)), f'{t}: Rank {rk} says what the next Ranks give')
        # Casual Mode
        open_lab(pg, 5)
        tap(pg, 'main-freelancer')
        c = E(L)
        check(c['casual'] is True and c['main'] == s['main'], f'{t}: Casual Mode is on and the Primary Vibe stays: {c}')
        txt = E("()=>document.getElementById('m2').innerText")
        check('EXTRA VIBES PICKER' in txt.upper() and '3 picked' in txt or 'of 3 picked' in txt, f'{t}: Casual Mode picks 3: {txt[txt.upper().find("EXTRA"):][:60]!r}')
        rows = E("()=>[...document.querySelectorAll('#m2 [data-m2=minor]')].map(b=>b.dataset.a)")
        vib = E("()=>new Set(b3MinorOpen('grace',b3LabBook().grace).map(id=>B3_SKILLS[id].vibe)).size")
        check(len(rows) == 8 and vib == 2, f'{t}: the picks come from both other Vibes (8 Core Skills of 2 Vibes): {len(rows)} {vib}')
        check(E("()=>b3MinorList('grace',b3LabBook().grace).length") == 3, f'{t}: 3 picks in Casual Mode')
        check(E("()=>[...document.querySelectorAll('#m2 .m2-vcard .m2-seg.pocket[disabled]')].length") == 2, f'{t}: the other two Vibes are Minor and cannot be changed in Casual Mode')
        audit(pg, t + ' casual')
        if name in ('duo', 'phone'):
            pg.screenshot(path=os.path.join(OUT, f'b3-ledger-vibes-{name}-casual.png'))
        tap(pg, 'off-freelancer')
        c = E(L)
        check(c['casual'] is False and c['pocket'] and E("()=>b3MinorList('grace',b3LabBook().grace).length") == 2, f'{t}: Casual Mode off: one Primary and one Secondary Vibe again: {c}')
        check(not real(errs), f'{t}: page errors {real(errs)[:3]}')
        E("()=>{ b3LabReset(); }")
        pg.context.close()


def part_c(br):
    pg = br.new_context(viewport={'width': 393, 'height': 852}).new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    pg.wait_for_function('()=>window.__LE&&window.__LE.b2Start')
    E = pg.evaluate
    r = E("""()=>{ const m=MEMBERS().grace,L=b3MemberLoadout(m),M=b3MasterVp(),vs=B3_CAST.grace.vibes,out={};
      for(const v of vs) L.vp[v]=M;
      b3SetCasual('grace',L,true); const open=b3MinorOpen('grace',L); b3ToggleMinor('grace',L,open[3]); b3SetBasic('grace',L,B3_VIBES[L.pocket].basic);
      const sk=B3_VIBES[L.main].skills.find(s=>B3_SKILLS[s].fork&&b3CoreOpen(L,L.main).includes(s)); b3SetFork('grace',L,sk,'B');
      out.before=JSON.stringify({main:L.main,casual:L.casual,minor:L.minor,basic:L.basic,fork:L.fork});
      const s=JSON.parse(JSON.stringify(saveSnapshot())),sm=s.members.find(x=>x.id==='grace'); out.saved=sm.vibes;
      m.vibes=null; b3VibesFromSave(s); const L2=b3MemberLoadout(m);
      out.after=JSON.stringify({main:L2.main,casual:L2.casual,minor:L2.minor,basic:L2.basic,fork:L2.fork});
      // a save from before the fields: nothing there, the defaults
      const old=JSON.parse(JSON.stringify(s)); const o=old.members.find(x=>x.id==='grace'); delete o.vibes.casual; delete o.vibes.minor; delete o.vibes.fork; delete o.vibes.basic; delete o.vibes.pocket2;
      m.vibes=null; b3VibesFromSave(old); const L3=b3MemberLoadout(m); out.old=JSON.stringify({casual:L3.casual,minor:L3.minor,basic:L3.basic,fork:L3.fork});
      out.sk=sk; return out; }""")
    check(r['saved'].get('casual') is True and isinstance(r['saved'].get('minor'), list) and r['saved'].get('basic') and r['saved'].get('fork', {}).get(r['sk']) == 'B',
          f'save: Casual Mode, the picks, the second Basic and the paths are in the snapshot: {r["saved"]}')
    check(r['before'] == r['after'], f'save: they come back as they were: {r["before"]} then {r["after"]}')
    check('"casual":false' in r['old'] and '"minor":null' in r['old'] and '"fork":{}' in r['old'], f'save: a save without the fields loads as the defaults: {r["old"]}')
    check(not real(errs), f'save: page errors {real(errs)[:3]}')
    pg.context.close()


with sync_playwright() as p:
    br = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    part_a(br)
    part_b(br)
    part_c(br)
    br.close()

if fails:
    print(f'\n{len(fails)} failed')
    sys.exit(1)
print('b3_ledger_test: all passed (screens in %s/b3-ledger-*.png)' % OUT)
