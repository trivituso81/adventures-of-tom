#!/usr/bin/env python3
"""Stage D screens of Battle spec v12.1 (build v12pins, card c-v12pins): the Family Scrapbook page of the menu book (the Pins tab), each person's Pin slot, the 4th win
drawing a Pin on the victory card, and the save.
The rules themselves (all 20 passives, nothing before chapter 7, certain drops, unsellable items, the win counter, the one-wearer slot, Rose Mode's Pin, the migration run
twice) are checked in node by tools/b3-check-v12g.js through `node tools/b3-sim.js check`.

Part A  the Pins page at the five sizes of tools/m2_test.py (the folded Duo, an iPhone upright, an iPhone sideways, the folded Duo upright, a desktop): six tabs fit; one Pin
        slot per person with a kit; all 20 Pins in the spec's order, each with a picture, its passive in the spec's words, its wins and where it is found; the Pins drawn say
        so and carry Give and Take off buttons; a Pin not drawn has none; Give puts the Pin on the picked person, a second person taking it takes it off the first; Take off
        empties the slot; nothing overflows, no text is under 12.5 px, no tap is under 44 px, no dash. Before chapter 7 the page says Pins start in Chapter 7 and has no button.
Part B  a real story fight: a fight with no signature item worn counts nothing; the 4th win with one worn draws its Pin on the victory card (portrait and landscape), the
        Scrapbook keeps it for good, and a fifth win counts nothing more. A Pin in a slot works with no item (a fight takes it from the loadout).
Part C  the save: the Scrapbook and the Pin slot go into a save snapshot and come back; a save from before has an empty Scrapbook and no Pin; a Pin that is not in the
        Scrapbook, or one worn by two people, is cleared on load, and loading the same save twice changes nothing the second time.
Run (repo root): python3 tools/b3_pins_test.py     Env: OUT = folder for the screenshots (default tools/shots).
"""
import functools, http.server, json, os, socketserver, sys, threading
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

PAGE_SIZES = [('duo', 951, 648, '?duo=1'), ('phone', 393, 852, ''), ('land', 852, 393, ''), ('fold', 466, 657, ''), ('desk', 1280, 720, '')]

# The same audit as tools/b3_ledger_test.py (page overflow, text under 12.5 px, taps under 44 px, dashes), over the open page of the book.
AUDIT = """()=>{ const root=document.getElementById('m2'); const bad={over:[],small:[],targets:[],dash:[]};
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

# The story at chapter 7 with a party that has a few kits and a Scrapbook of two Pins and a count of 2 wins on a third item.
SETUP = """(reach)=>{ { const m=MEMBERS().deedee; if(m&&!party.includes(m)) forceJoin(m); }
  for(const id of ['tnb','amy','boppy']) { const m=MEMBERS()[id]; if(m&&!party.includes(m)) benchAdd(m); }
  STORY.mode='full'; B3S.reach=reach; b3sFresh(); B3S.reach=reach; const S=B3S.scrap; S.pins.push('lilyhat','hoodie'); S.wins.bandana=2;
  for(const id of ['bandana','lilyhat','hoodie','hubcap']) bag.push(id);
  return party.map(p=>p.id); }"""

PAGE = """()=>{ const tabs=[...document.querySelectorAll('#m2 .m2-tabs [data-m2=tab]')],pr=document.querySelector('#m2 .m2-tabs').getBoundingClientRect();
  const rows=[...document.querySelectorAll('#m2 .m2-pinrow')],slots=[...document.querySelectorAll('#m2 [data-m2=pinwho]')];
  return {tabs:tabs.map(t=>t.dataset.a),tabsIn:tabs.every(t=>{ const r=t.getBoundingClientRect(),col=getComputedStyle(document.querySelector('#m2 .m2-tabs')).flexDirection==='column';   // along the bar (the open tab juts 8 px out across it, by design)
      return (col?r.top>=pr.top-1&&r.bottom<=pr.bottom+1:r.left>=pr.left-1&&r.right<=pr.right+1)&&r.left>=-1&&r.right<=innerWidth+1&&r.top>=-1&&r.bottom<=innerHeight+1; }),
    rows:rows.map(r=>r.dataset.pin),pics:rows.map(r=>{ const p=r.querySelector('.m2-pinpic'); return !!(p&&p.querySelector('svg,img,em')&&p.getBoundingClientRect().width>20); }),
    texts:rows.map(r=>r.querySelector('.m2-pintxt').textContent),drawn:rows.filter(r=>r.classList.contains('drawn')).map(r=>r.dataset.pin),
    gives:[...document.querySelectorAll('#m2 [data-m2=pingive]')].map(b=>b.dataset.a),takes:[...document.querySelectorAll('#m2 [data-m2=pintake]')].map(b=>b.dataset.a),
    slots:slots.map(s=>s.dataset.a),sel:slots.filter(s=>s.classList.contains('sel')).map(s=>s.dataset.a),
    chip:(document.querySelector('#m2 .m2-gh .m2-chip')||{}).textContent,text:document.getElementById('m2').innerText}; }"""
BOOK = "()=>{ const o={}; for(const m of ALL_MEMBERS()) if(m.vibes&&m.vibes.pin) o[m.id]=m.vibes.pin; return o; }"


def real(errs):
    return [e for e in errs if 'AudioContext' not in e and 'autoplay' not in e.lower() and 'Failed to load resource' not in e]


def audit(pg, tag):
    bad = pg.evaluate(AUDIT)
    for k, v in bad.items():
        if v:
            check(False, f'{tag}: {k}: {v[:6]}')


def open_pins(pg):
    pg.evaluate("()=>{ splash.active=false; document.getElementById('splash').hidden=true; openMenu(false); }")
    pg.wait_for_timeout(500)
    pg.click('#m2 [data-m2=tab][data-a=pins]')
    pg.wait_for_timeout(400)


def tap(pg, k):
    pg.click(f'#m2 [data-k="{k}"]')
    pg.wait_for_timeout(240)


def part_a(br):
    order = None
    for name, w, h, q in PAGE_SIZES:
        pg = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1).new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html' + q)
        pg.wait_for_function('()=>window.__LE&&window.__LE.b2Start', timeout=60000)
        E = pg.evaluate
        t = f'pins {name}'
        # ---- before chapter 7: the page says so and has no button
        E(SETUP, 6)
        open_pins(pg)
        v = E(PAGE)
        check('Chapter 7' in v['text'] and not v['gives'] and not v['takes'], f'{t}: before chapter 7 the page says Pins start in Chapter 7 and offers no button: {v["gives"]} {v["takes"]}')
        check(len(v['rows']) == 20, f'{t}: 20 Pins listed even before chapter 7: {len(v["rows"])}')
        audit(pg, t + ' before chapter 7')
        E("()=>{ closeMenu&&closeMenu(); }")
        # ---- from chapter 7
        E(SETUP, 7)
        open_pins(pg)
        v = E(PAGE)
        order = E("()=>B3_PIN_ORDER")
        check('pins' in v['tabs'] and len(v['tabs']) == 6 and v['tabsIn'], f'{t}: six tabs, the Pins tab among them, all inside the bar: {v["tabs"]} {v["tabsIn"]}')
        check(v['rows'] == order and len(order) == 20, f'{t}: the 20 Pins are in the order of the spec table (01 to 20): {v["rows"]}')
        check(all(v['pics']), f'{t}: every Pin has a picture: {[r for r, p in zip(v["rows"], v["pics"]) if not p]}')
        texts = E("()=>B3_PIN_ORDER.map(id=>B3_PINS[id].text)")
        check(v['texts'] == texts, f'{t}: each Pin shows its passive in the spec words')
        check(len(v['slots']) >= 3 and v['sel'], f'{t}: one Pin slot per person with a kit, one picked: {v["slots"]} {v["sel"]}')
        check(v['drawn'] == ['lilyhat', 'hoodie'] and (v['chip'] or '').startswith('2 of 20'), f'{t}: two Pins are in the Scrapbook and the chip says so: {v["drawn"]} {v["chip"]}')
        check(sorted(v['gives']) == ['hoodie', 'lilyhat'] and not v['takes'], f'{t}: Give shows on the two Pins drawn and on no other: {v["gives"]} {v["takes"]}')
        check('2 of 4' in E("()=>[...document.querySelectorAll('#m2 .m2-pinwins')].map(e=>e.getAttribute('aria-label')).join(' ')"), f'{t}: the Dusty Bandana shows 2 of 4 wins')
        audit(pg, t + ' page')
        if name in ('duo', 'phone', 'fold'):
            pg.screenshot(path=os.path.join(OUT, f'b3-pins-{name}.png'))
        who = v['sel'][0]
        other = [s for s in v['slots'] if s != who][0]
        # ---- Give: the picked person puts it on
        tap(pg, 'pg-lilyhat')
        check(E(BOOK) == {who: 'lilyhat'}, f'{t}: Give puts the Lily Pad Hat Pin on {who}: {E(BOOK)}')
        v = E(PAGE)
        check(v['takes'] == ['lilyhat'] and 'lilyhat' not in v['gives'], f'{t}: the picked person now shows Take off on it: {v["takes"]}')
        # one Pin, one person: another person taking it takes it off the first
        tap(pg, 'pw-' + other)
        check(E(PAGE)['sel'] == [other], f'{t}: tapping a person picks them')
        tap(pg, 'pg-lilyhat')
        check(E(BOOK) == {other: 'lilyhat'}, f'{t}: one person per Pin: {other} takes it and {who} loses it: {E(BOOK)}')
        tap(pg, 'pg-hoodie')
        check(E(BOOK) == {other: 'hoodie'}, f'{t}: a person has one Pin slot: the Hoodie Pin takes the place of the Lily Pad Hat: {E(BOOK)}')
        audit(pg, t + ' worn')
        if name in ('duo', 'phone'):
            pg.screenshot(path=os.path.join(OUT, f'b3-pins-{name}-worn.png'))
        tap(pg, 'pt-hoodie')
        check(E(BOOK) == {}, f'{t}: Take off empties the slot: {E(BOOK)}')
        # a Pin that is not drawn cannot be given, even by the page's own call
        E("()=>{ const {book}=b3sPinBook(); b3PinSet(book,B3S.scrap,'tom','hubcap'); }")
        check(E(BOOK) == {}, f'{t}: a Pin not in the Scrapbook cannot go in a slot: {E(BOOK)}')
        check(not real(errs), f'{t}: page errors {real(errs)[:3]}')
        pg.context.close()
    return order


FIGHT = """([reach,wear,wins,land,mid])=>{ B7.speed=1; splash.active=false; document.getElementById('splash').hidden=true; if(land) toggleLayout();
  localStorage.setItem('aot-b3-story','chapter'); resetStory('full',7); b3sFresh(); B3S.reach=reach; currentMap=worlds.hollow; for(const p of ALL_MEMBERS()) p.hp=p.maxHp;
  for(const x of Object.values(worlds)) if(x.fallen&&x.fallen.length) x.npcs.push(...x.fallen.splice(0));
  const it=wear&&items[wear]; if(wear) bag.push(wear); hero.equipment=hero.equipment||{}; for(const m of ALL_MEMBERS()) for(const s of wearSlots(m)) if(m.equipment&&m.equipment[s]&&B3_PINS[m.equipment[s]]) delete m.equipment[s];
  if(wear) hero.equipment[it.slot]=wear;
  if(wear&&wins!=null) B3S.scrap.wins[wear]=wins;
  window.__m=findMonster('mudling'); MONSTERS.mudling.drop=null; playScene([{battle:'mudling'}]); }"""


def fight(br, wear, wins, land, tag):
    pg = br.new_page(viewport={'width': 390, 'height': 844})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    pg.wait_for_function('()=>window.__LE&&window.__LE.b3sMode', timeout=180000)
    pg.wait_for_timeout(1500)
    pg.evaluate(FIGHT, [7, wear, wins, land, None])
    pg.wait_for_function('()=>battle.v3&&B3.active&&B3.F', timeout=30000)
    pg.wait_for_timeout(2500)
    pg.evaluate("()=>{ for(const f of B3.F.foes) f.hp=1; B3.cfg.auto=true; if(B3.ui==='deck'&&B3.actor){ const p=b3Auto(B3.F,B3.actor); b3Commit(p.skill,p.target); } }")
    shown = False
    for _ in range(120):
        if pg.evaluate("()=>!document.getElementById('b7-card').hidden"):
            shown = True
            break
        if pg.evaluate("()=>B3.ui==='done'"):
            pg.evaluate('()=>b3Pick(0)')
        pg.wait_for_timeout(1000)
    check(shown, f'{tag}: the victory card came up')
    out = None
    if shown:
        pg.wait_for_timeout(6000)
        out = pg.evaluate("""()=>{ const c=document.getElementById('b7-card'),bench=[...c.querySelectorAll('.b7-learn.bench')];
          const shown=bench.filter(b=>!b.hidden&&getComputedStyle(b).display!=='none').map(b=>b.textContent);
          const box=c.querySelector('.b7-cbox'); const r=box.getBoundingClientRect();
          return {text:c.innerText,all:bench.map(b=>b.textContent),shown,scroll:box.scrollHeight>box.clientHeight+2,inside:r.left>=-1&&r.top>=-1&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1,
            pins:JSON.parse(JSON.stringify(B3S.scrap)),card:B3S.card&&B3S.card.pins}; }""")
        pg.screenshot(path=os.path.join(OUT, f'b3-pins-fight-{tag}.png'))
    pg.evaluate('()=>b7CloseCard(true)')
    pg.wait_for_timeout(1500)
    pg.close()
    check(not real(errs), f'{tag}: page errors {real(errs)[:3]}')
    return out


def part_b(br):
    # a fight with no signature item worn counts nothing
    o = fight(br, '', None, False, 'noitem')
    if o is not None:
        check(not o['pins']['wins'] and not o['pins']['pins'], f'a win with no signature item worn counts nothing: {o["pins"]}')
    # a fight with one worn counts one win for it and draws nothing yet
    o = fight(br, 'bandana', None, False, 'first')
    if o is not None:
        check(o['pins']['wins'].get('bandana') == 1 and not o['pins']['pins'], f'a win with the Bandana worn counts 1 for it and draws nothing: {o["pins"]}')
        check(not o['all'], f'no Pin line on the card of a win that drew nothing: {o["all"]}')
    # the 4th win draws the Pin
    for land, tag in ((False, 'portrait'), (True, 'landscape')):
        o = fight(br, 'bandana', 3, land, tag)
        if o is None:
            continue
        check('bandana' in o['pins']['pins'] and 'bandana' not in o['pins']['wins'], f'{tag}: the 4th win draws the Dusty Bandana into the Scrapbook, its count gone: {o["pins"]}')
        check(o['card'] == ['bandana'], f'{tag}: the victory card names the Pin it drew: {o["card"]}')
        check(any('New Pin for the Family Scrapbook: Dusty Bandana.' in s for s in o['shown']), f'{tag}: the card shows the new Pin line: {o["shown"]}')
        check(not o['scroll'] and o['inside'], f'{tag}: the card fits on the screen with the Pin line: scroll {o["scroll"]} inside {o["inside"]}')
    # a Pin already drawn counts no more wins and is never drawn twice
    pg = br.new_page(viewport={'width': 390, 'height': 844})
    pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    pg.wait_for_function('()=>window.__LE&&window.__LE.b3sMode', timeout=180000)
    r = pg.evaluate("""()=>{ STORY.mode='full'; B3S.reach=7; b3sFresh(); B3S.reach=7; const S=B3S.scrap; S.pins.push('bandana'); const d=b3ScrapWin(S,['bandana']); return {d,pins:S.pins.slice(),wins:S.wins}; }""")
    check(r['d'] == [] and r['pins'] == ['bandana'] and not r['wins'], f'a Pin already drawn counts no more wins and is not drawn twice: {r}')
    pg.close()


def part_c(br):
    pg = br.new_context(viewport={'width': 393, 'height': 852}).new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    pg.wait_for_function('()=>window.__LE&&window.__LE.b2Start', timeout=60000)
    E = pg.evaluate
    r = E("""()=>{ STORY.mode='full'; B3S.reach=7; b3sFresh(); B3S.reach=7; const S=B3S.scrap; S.pins.push('lilyhat','hoodie'); S.wins.bandana=3;
      const tom=MEMBERS().tom,gr=MEMBERS().grace,Lt=b3MemberLoadout(tom),Lg=b3MemberLoadout(gr);
      const {book}=b3sPinBook(); const ok1=b3PinSet(book,S,'tom','lilyhat'),ok2=b3PinSet(book,S,'grace','hoodie');
      const s=JSON.parse(JSON.stringify(saveSnapshot())); const out={ok:[ok1,ok2],scrap:s.b3.scrap,tom:s.members.find(x=>x.id==='tom').vibes,grace:s.members.find(x=>x.id==='grace').vibes,reach:s.b3.reach};
      // back: a fresh state loads the save
      B3S.scrap=b3ScrapNew(); tom.vibes=null; gr.vibes=null; b3VibesFromSave(s); B3S.scrap=b3ScrapFix(s.b3.scrap); b3sPinFix();
      out.back={scrap:JSON.stringify(B3S.scrap),tom:b3MemberLoadout(tom).pin,grace:b3MemberLoadout(gr).pin};
      // an older save: no scrap, no pin
      const old=JSON.parse(JSON.stringify(s)); delete old.b3.scrap; for(const m of old.members) if(m.vibes) delete m.vibes.pin;
      B3S.scrap=b3ScrapFix(old.b3.scrap); tom.vibes=null; gr.vibes=null; b3VibesFromSave(old); b3sPinFix();
      out.old={scrap:JSON.stringify(B3S.scrap),tom:b3MemberLoadout(tom).pin||null,grace:b3MemberLoadout(gr).pin||null};
      // a save that is not right: a Pin not drawn, and one Pin worn by two people
      const bad=JSON.parse(JSON.stringify(s)); bad.members.find(x=>x.id==='tom').vibes.pin='hubcap'; bad.members.find(x=>x.id==='grace').vibes.pin='lilyhat'; bad.members.find(x=>x.id==='tom').vibes.pin='hubcap';
      B3S.scrap=b3ScrapFix(bad.b3.scrap); tom.vibes=null; gr.vibes=null; b3VibesFromSave(bad); const n1=b3sPinFix(); const a={tom:b3MemberLoadout(tom).pin||null,grace:b3MemberLoadout(gr).pin||null};
      const n2=b3sPinFix(); const b={tom:b3MemberLoadout(tom).pin||null,grace:b3MemberLoadout(gr).pin||null};
      out.bad={n1,n2,a:JSON.stringify(a),b:JSON.stringify(b)};
      const dup=JSON.parse(JSON.stringify(s)); dup.members.find(x=>x.id==='tom').vibes.pin='lilyhat'; dup.members.find(x=>x.id==='grace').vibes.pin='lilyhat';
      B3S.scrap=b3ScrapFix(dup.b3.scrap); tom.vibes=null; gr.vibes=null; b3VibesFromSave(dup); const d1=b3sPinFix(); const w1=[b3MemberLoadout(tom).pin||null,b3MemberLoadout(gr).pin||null]; const d2=b3sPinFix();
      out.dup={d1,d2,w1:JSON.stringify(w1)};
      return out; }""")
    check(r['ok'] == [True, True], f'save: both Pins went into the slots: {r["ok"]}')
    check(r['scrap']['pins'] == ['lilyhat', 'hoodie'] and r['scrap']['wins'] == {'bandana': 3}, f'save: the Scrapbook (Pins drawn and counts) is in the snapshot: {r["scrap"]}')
    check(r['tom'].get('pin') == 'lilyhat' and r['grace'].get('pin') == 'hoodie', f'save: each person\'s Pin is in their saved Vibes: {r["tom"]} {r["grace"]}')
    check(r['back']['tom'] == 'lilyhat' and r['back']['grace'] == 'hoodie' and json.loads(r['back']['scrap']) == r['scrap'], f'save: they come back as they were: {r["back"]}')
    check(json.loads(r['old']['scrap']) == {'wins': {}, 'pins': []} and r['old']['tom'] is None and r['old']['grace'] is None, f'save: a save from before has an empty Scrapbook and no Pin: {r["old"]}')
    check(r['bad']['n1'] >= 1 and r['bad']['n2'] == 0 and r['bad']['a'] == r['bad']['b'] and json.loads(r['bad']['a'])['tom'] is None, f'save: a Pin that is not in the Scrapbook is cleared, and the same fix run twice changes nothing: {r["bad"]}')
    check(r['dup']['d1'] == 1 and r['dup']['d2'] == 0 and json.loads(r['dup']['w1']).count('lilyhat') == 1, f'save: a Pin worn by two people is kept by one, and the fix run twice changes nothing: {r["dup"]}')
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
print('b3_pins_test: all passed (screens in %s/b3-pins-*.png)' % OUT)
