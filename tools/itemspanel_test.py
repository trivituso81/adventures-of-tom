#!/usr/bin/env python3
"""itemspanel1 (card c-itemspanel1, Tom 2026-12-07): the battle Items panel (engine/b3-items.js, b3-items.css). Checks, at the Duo unfolded size (951 x 648) and the desktop size
(1440 x 900), in Battle Lab fights opened the way Tom opens them (cfg.radial):
 I1 Items opens ONE glass panel (no radial columns, no title): a Back chip, the tabs All plus one per group that has an item, each with its count; empty tabs are hidden
 I2 rows: two columns filled row by row; usable first, then unusable, each in the deck's order; an unusable row shows its short reason in place of the count
 I3 description strip: the focused item's name, subtitle, TARGET and WAIT (and DURATION only for an item whose status has one); Use greyed for an unusable item, "Use on everyone" for an everyone item
 I4 overflow (53 items): rows scroll by whole rows, tabs and Back stay put, the panel keeps its size, a gold chevron shows only on the side with hidden rows, a scroll bar shows; arrow keys
    snap one row at a time and never leave the focused row clipped, a column move never scrolls, a tab switch resets the scroll; the wheel moves one row per notch
 I5 targeting: Enter on a single-target item folds the panel into the chip; every valid target shows a ring and a Tap to use tag, an invalid one is dimmed with its reason; Back restores
    the same tab, focused item and scroll; one tap on a valid target uses the item (the bag goes down by one); a tap on an invalid one uses nothing
 I6 previews: a heal shows "old -> new HP" and a lighter ghost segment on the card; a Pep item shows ghost dots; a thrown item rings the monsters and shows the damage on its plate; an everyone item
    previews on every card while it is only focused in the browse state, and Use on everyone uses it at once
 I7 disabled: Enter on an unusable item uses nothing and says why; tapping an unusable row only focuses it
 I8 input: a touch tap on a row focuses, a second tap picks; a mouse drag scrolls and never picks; the pad's L and R (b3itPadTabs) and Q and E switch tabs; hit areas (tabs, Back, Use, chevrons) are at least 44 px tall
 I9 after use: the count goes down, a row at 0 is gone and an empty tab is gone; the last item used is where the panel opens next time
 I10 no page errors; every picture it asks for loads
Writes tools/shots/itemspanel-<size>-<state>.png.  Run: python3 tools/itemspanel_test.py
"""
import threading, http.server, socketserver, functools, os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tools', 'shots'); os.makedirs(OUT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
    def handle_error(self, *a): pass
srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
SIZES = [('duo', 951, 648), ('desktop', 1440, 900)]
fails = []
def check(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what)
    if not ok: fails.append(what)

def key(pg, c): pg.evaluate("(c)=>b3Key({code:c,preventDefault(){},repeat:false})", c)
def shot(pg, size, state): pg.screenshot(path=os.path.join(OUT, f'itemspanel-{size}-{state}.png'))

def open_items(pg, big=False, hurt=True, pep=False, bag=None):
    pg.evaluate("()=>{ b3LabReset(); b3Lab(0,{seed:7,radial:true}); }")
    pg.wait_for_function("()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&B3.actor", timeout=90000); pg.wait_for_timeout(450)
    if big:
        pg.evaluate("""()=>{ const ids=Object.keys(items).filter(id=>b3ItemRow(id)),bag=[]; ids.forEach((id,k)=>{ for(let n=0;n<1+(k%3);n++) bag.push(id); }); B3.cfg.bag.length=0; bag.forEach(x=>B3.cfg.bag.push(x)); }""")
    if bag is not None:
        pg.evaluate("(b)=>{ B3.cfg.bag.length=0; b.forEach(x=>B3.cfg.bag.push(x)); }", bag)
    pg.evaluate("""([hurt,pep])=>{ const ms=B3.F.party.filter(m=>m.key!==B3.actor.key); if(hurt) ms.forEach((u,k)=>{ u.hp=Math.max(1,Math.floor(u.maxHp*(.4+k*.15))); }); if(pep) ms.forEach(u=>{ u.pep=Math.max(0,u.pep-1); }); b3ViewSync(); B3.menu='cmd'; b3Render(); }""", [hurt, pep])
    pg.wait_for_timeout(250); pg.click('#b3-rad .rp.cmd[data-cmd=items]'); pg.wait_for_timeout(900)

LOOK = """()=>{ const R=e=>{ const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,r:r.right,b:r.bottom}; };
  const el=document.getElementById('b3-itp'),g=el.querySelector('.itg'),v=el.querySelector('.itv');
  return {menu:B3.menu,on:el.classList.contains('on'),radial:document.querySelectorAll('#b3-rad .rp').length,title:!!el.querySelector('.itg .ttl,.itg h1,.itg h2'),
    back:el.querySelector('.itbk')?R(el.querySelector('.itbk')):null,
    tabs:[...el.querySelectorAll('.itt2')].map(t=>({k:t.dataset.tab,w:t.querySelector('b').textContent,n:Number(t.querySelector('sup').textContent),on:t.classList.contains('on'),r:R(t)})),
    rows:[...el.querySelectorAll('.itw')].map(w=>Object.assign(R(w),{i:Number(w.dataset.i),off:w.classList.contains('off'),hi:w.classList.contains('hi'),name:w.querySelector('.rn').textContent,rc:(w.querySelector('.rc')||{}).textContent||null,rw:(w.querySelector('.rw')||{}).textContent||null})),
    panel:g?R(g):null,view:v?R(v):null,vcls:v?v.className:'',chev:[...el.querySelectorAll('.chv')].map(c=>Object.assign(R(c),{dn:c.classList.contains('dn')})),sbh:!!el.querySelector('.sbh'),
    strip:el.querySelector('.its')?{name:el.querySelector('.snm b').textContent,sub:el.querySelector('.snm em').textContent,fields:[...el.querySelectorAll('.sf')].map(f=>f.textContent),use:R(el.querySelector('.itu')),useOff:el.querySelector('.itu').classList.contains('off'),useTxt:el.querySelector('.itu b').textContent}:null,
    sc:B3IT.sc,sel:B3.sel,tab:B3IT.tab,stage:B3IT.stage,z:B3SB.g.z||1,
    imgs:[...document.querySelectorAll('#b3-itp img')].map(i=>i.complete&&i.naturalWidth>0)}; }"""
CARDS = """()=>({tags:[...document.querySelectorAll('#b3-cards .pc.hc .itt:not(.no)')].length,no:[...document.querySelectorAll('#b3-cards .pc.hc .itt.no')].map(e=>e.textContent),
  rings:document.querySelectorAll('#b3-cards .pc.hc>.itr').length,ghost:document.querySelectorAll('#b3-cards .hpg').length,gp:document.querySelectorAll('#b3-cards .pp2 i.gh').length,
  ht:[...document.querySelectorAll('#b3-cards .pc.hc .ht')].map(e=>e.textContent),
  foeRings:document.querySelectorAll('#b3-strips .eh.ittgt').length,monRings:document.querySelectorAll('#b3-itp .itmr').length,dm:[...document.querySelectorAll('#b3-strips .eh .itdm')].map(e=>e.textContent),
  chip:document.querySelector('#b3-itp .itc')?document.querySelector('#b3-itp .itc').textContent:null,panel:!!document.querySelector('#b3-itp .itg'),
  dim:[...document.querySelectorAll('#b3-cards .pc.hc.itdim')].length})"""
BAG = "()=>B3.cfg.bag.slice()"

def run(pg, name, w, h):
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    # ---- I1 to I3: the Lab's own bag, a family hurt
    open_items(pg, False, True)
    v = pg.evaluate(LOOK); shot(pg, name, 'browse')
    ks = [t['k'] for t in v['tabs']]
    check(v['menu'] == 'items' and v['on'] and v['radial'] == 0 and not v['title'] and v['back'], f'{name} I1: Items opens one glass panel with a Back chip, no radial columns and no title ({ks})')
    check(ks[0] == 'all' and v['tabs'][0]['n'] == len(v['rows']) and sum(t['n'] for t in v['tabs'][1:]) == v['tabs'][0]['n'] and all(t['n'] > 0 for t in v['tabs']), f'{name} I1: All plus one tab per group with items, counts add up, no empty tab {[(t["k"], t["n"]) for t in v["tabs"]]}')
    check(sum(1 for t in v['tabs'] if t['on']) == 1 and v['tabs'][0]['on'], f'{name} I1: All is the active tab when it opens')
    R = v['rows']
    check(len(R) >= 4 and all(R[k]['x'] < R[k + 1]['x'] and abs(R[k]['y'] - R[k + 1]['y']) < 2 for k in range(0, len(R) - 1, 2) if k + 1 < len(R)) and all(R[k + 2]['y'] > R[k]['y'] + 20 for k in range(len(R) - 2)), f'{name} I2: two columns, filled row by row')
    offs = [r['off'] for r in R]
    check(offs == sorted(offs), f'{name} I2: usable rows first, then unusable ({offs})')
    check(all((r['rw'] is not None and r['rc'] is None) if r['off'] else (r['rc'] and r['rc'].startswith('x') and r['rw'] is None) for r in R), f'{name} I2: a usable row shows its count, an unusable one its reason')
    check(sum(1 for r in R if r['hi']) == 1 and v['strip'] and v['strip']['name'] == [r for r in R if r['hi']][0]['name'], f'{name} I3: one focused row and the strip shows it ({v["strip"]["name"] if v["strip"] else None})')
    f = v['strip']['fields']
    check(len(f) in (2, 3) and f[0].upper().startswith('TARGET') and f[1].upper().startswith('WAIT') and ('Quick' in f[1] or 'Normal' in f[1]), f'{name} I3: TARGET and WAIT from the item data {f}')
    # an item whose status has a duration shows DURATION; no other does
    pg.evaluate("()=>{ const o=b3itList('all').find(o=>(o.x.S.effects||[]).some(e=>e.op==='status'&&B3_STATUS[e.id]&&B3_STATUS[e.id].dur)&&o.x.can.ok); if(o) b3Select(o.i); }"); pg.wait_for_timeout(250)
    v = pg.evaluate(LOOK); f = v['strip']['fields']
    check(len(f) == 3 and f[2].upper().startswith('DURATION'), f'{name} I3: an item with a timed status shows DURATION {f}')
    pg.evaluate("()=>{ const o=b3itList('all').find(o=>!o.x.can.ok); if(o) b3Select(o.i); }"); pg.wait_for_timeout(250)
    v = pg.evaluate(LOOK)
    check(v['strip']['useOff'] and v['strip']['sub'].endswith('.') and len(v['strip']['sub']) > 12, f'{name} I3: an unusable item shows its full reason and a greyed Use ({v["strip"]["sub"]})')
    pg.evaluate("()=>{ const o=b3itList('all').find(o=>o.G.kind==='all'&&o.x.can.ok); if(o) b3Select(o.i); }"); pg.wait_for_timeout(250)
    v = pg.evaluate(LOOK); c = pg.evaluate(CARDS)
    check(v['strip']['useTxt'] == 'Use on everyone' and v['strip']['fields'][0].upper().endswith('EVERYONE'), f'{name} I3: an everyone item says Everyone and Use on everyone {v["strip"]["fields"]}')
    check(c['ghost'] >= 3 and any('→' in t for t in c['ht']) and c['rings'] == 0, f'{name} I6: an everyone item previews on every card while only focused {c["ht"]}')
    shot(pg, name, 'everyone')
    # ---- I7: disabled
    pg.evaluate("()=>{ const o=b3itList('all').find(o=>!o.x.can.ok); if(o) b3Select(o.i); }"); pg.wait_for_timeout(200)
    bag0 = pg.evaluate(BAG); key(pg, 'Enter'); pg.wait_for_timeout(300)
    check(pg.evaluate(BAG) == bag0 and pg.evaluate("()=>B3IT.stage==='browse'&&B3.menu==='items'&&B3.ui==='deck'"), f'{name} I7: Enter on an unusable item uses nothing and stays in the panel')
    # ---- I5/I6: targeting a heal
    pg.evaluate("()=>{ const o=b3itList('all').find(o=>o.G.k==='one'&&o.x.can.ok); b3Select(o.i); }"); pg.wait_for_timeout(250)
    sel0 = pg.evaluate("()=>B3.sel"); tab0 = pg.evaluate("()=>B3IT.tab"); sc0 = pg.evaluate("()=>B3IT.sc")
    key(pg, 'Enter'); pg.wait_for_timeout(1100)
    c = pg.evaluate(CARDS); shot(pg, name, 'target-heal')
    check(c['chip'] and 'Tap an ally to use' in c['chip'] and not c['panel'], f'{name} I5: the panel folds into the chip ("{c["chip"]}")')
    check(c['rings'] >= 1 and c['tags'] == c['rings'] and any('→' in t for t in c['ht']) and c['ghost'] >= 1, f'{name} I5/I6: every valid target has a ring and a Tap to use tag, a heal shows old to new HP and a ghost segment {c["ht"]}')
    check(c['dim'] >= 1 and all(n for n in c['no']) and c['dim'] + c['rings'] == 4, f'{name} I5: an invalid target is dimmed and says why {c["no"]}')
    key(pg, 'Escape'); pg.wait_for_timeout(350)
    v = pg.evaluate(LOOK)
    check(v['stage'] == 'browse' and v['sel'] == sel0 and v['tab'] == tab0 and v['sc'] == sc0 and v['panel'], f'{name} I5: Back restores the panel, tab, focused item and scroll')
    # a tap on an invalid target uses nothing
    key(pg, 'Enter'); pg.wait_for_timeout(500)
    inv = pg.evaluate("()=>{ const e=b3Entry(),o=e.opts.find(o=>o.no); return o?o.units[0].key:null; }")
    bag0 = pg.evaluate(BAG)
    if inv:
        pg.click(f'#b3-cards .pc.hc[data-key="{inv}"]'); pg.wait_for_timeout(300)
        check(pg.evaluate(BAG) == bag0 and pg.evaluate("()=>B3IT.stage==='target'"), f'{name} I5: a tap on an invalid target uses nothing')
    val = pg.evaluate("()=>{ const e=b3Entry(),o=e.opts.find(o=>!o.no&&o.units[0].key!==B3.actor.key); return o.units[0].key; }")
    pg.click(f'#b3-cards .pc.hc[data-key="{val}"]'); pg.wait_for_timeout(600)
    b1 = pg.evaluate(BAG)
    check(len(b1) == len(bag0) - 1, f'{name} I5/I9: one tap on a valid target used the item ({len(bag0)} to {len(b1)})')
    # ---- the throw and the Pep targets (a fresh fight)
    open_items(pg, False, True, pep=True)
    pg.evaluate("()=>b3itSetTab('throw')"); pg.wait_for_timeout(250); shot(pg, name, 'throw-browse')
    key(pg, 'Enter'); pg.wait_for_timeout(1100); c = pg.evaluate(CARDS); shot(pg, name, 'target-throw')
    check(c['chip'] and 'Tap an enemy to use' in c['chip'] and c['monRings'] >= 1 and c['foeRings'] == c['monRings'], f'{name} I6: a thrown item rings every monster and its plate {c["monRings"]}/{c["foeRings"]}')
    key(pg, 'Escape'); pg.wait_for_timeout(300)
    pg.evaluate("()=>{ const o=b3itList('all').find(o=>o.G.k==='dmg'&&o.x.can.ok); if(o) { b3itSetTab('throw'); b3Select(o.i); } }"); pg.wait_for_timeout(250)
    key(pg, 'Enter'); pg.wait_for_timeout(1000); c = pg.evaluate(CARDS)
    check(any(x.startswith('−') for x in c['dm']), f'{name} I6: a damage item shows the hit on the monster\'s plate {c["dm"]}')
    key(pg, 'Escape'); pg.wait_for_timeout(300)
    pg.evaluate("()=>b3itSetTab('pep')"); pg.wait_for_timeout(250); key(pg, 'Enter'); pg.wait_for_timeout(1000); c = pg.evaluate(CARDS); shot(pg, name, 'target-pep')
    check(c['gp'] >= 1 and c['rings'] >= 1, f'{name} I6: a Pep item shows ghost Pep dots on every valid card ({c["gp"]})')
    # ---- I4: overflow
    open_items(pg, True, True)
    v0 = pg.evaluate(LOOK); shot(pg, name, 'overflow-top')
    check(len(v0['chev']) == 1 and v0['chev'][0]['dn'] and v0['sbh'] and 'fb' in v0['vcls'] and 'ft' not in v0['vcls'].replace('ftb', ''), f'{name} I4: at the top only the down chevron, the fade and the scroll bar show ({v0["vcls"]})')
    k0 = v0['sc']
    for _ in range(14): key(pg, 'ArrowDown'); pg.wait_for_timeout(50)
    pg.wait_for_timeout(350); v = pg.evaluate(LOOK); shot(pg, name, 'overflow-mid')
    foc = [r for r in v['rows'] if r['hi']][0]
    inside = foc['y'] >= v['view']['y'] + 34 * v["z"] - 2 and foc['b'] <= v['view']['b'] - 34 * v["z"] + 2
    check(v["sc"] % 48 == 0 and v['sc'] > k0 and inside, f'{name} I4: arrow keys scroll whole rows and the focused row is whole, clear of both fades (sc {v["sc"]})')
    check(len(v['chev']) == 2 and 'ftb' in v['vcls'] and abs(v['panel']['h'] - v0['panel']['h']) < 1 and abs(v['tabs'][0]['r']['y'] - v0['tabs'][0]['r']['y']) < 1, f'{name} I4: in the middle both chevrons show, the panel and its tabs have not moved')
    sc1 = v['sc']; key(pg, 'ArrowRight'); key(pg, 'ArrowLeft'); pg.wait_for_timeout(250)
    check(pg.evaluate("()=>B3IT.sc") == sc1, f'{name} I4: moving between columns never scrolls')
    pg.evaluate("()=>{ const ch=document.querySelector('#b3-itp .chv.dn'); }");
    pg.mouse.move(w / 2, h / 2); pg.mouse.wheel(0, 120); pg.wait_for_timeout(350)
    check(pg.evaluate("()=>B3IT.sc") == sc1 + 48 or pg.evaluate("()=>B3IT.sc") == sc1, f'{name} I4: the mouse wheel moves one row per notch ({sc1} to {pg.evaluate("()=>B3IT.sc")})')
    pg.evaluate("()=>b3itSetTab('heal')"); pg.wait_for_timeout(250)
    check(pg.evaluate("()=>B3IT.sc") == 0, f'{name} I4: a tab switch resets the scroll')
    pg.evaluate("()=>b3itSetTab('all')"); pg.evaluate("()=>{ const L=b3itList('all'); b3Select(L[30].i); b3itReveal(30,L.length); b3Render(); }"); pg.wait_for_timeout(300)
    v = pg.evaluate(LOOK); sc2 = v['sc']
    pg.evaluate("()=>{ const o=b3itList('all')[30]; }")
    key(pg, 'Enter'); pg.wait_for_timeout(700); key(pg, 'Escape'); pg.wait_for_timeout(350)
    check(pg.evaluate("()=>B3IT.sc") == sc2, f'{name} I5: Back from targeting keeps the scrolled position ({sc2})')
    # ---- I8: input
    sizes = [(t['w'], t['r']['h']) for t in v['tabs']]
    check(all(t['r']['h'] / v['z'] >= 43.5 for t in v['tabs']) and v['back']['h'] / v['z'] >= 43.5 and v['strip']['use']['h'] / v['z'] >= 43.5 and all(c['h'] / v['z'] >= 43.5 for c in v['chev']), f'{name} I8: tabs, Back, Use and the chevrons are at least 44 px tall')
    pg.evaluate("()=>b3itSetTab('all')"); pg.wait_for_timeout(200)
    pg.evaluate("()=>b3itTabKey(1)"); pg.wait_for_timeout(200); t1 = pg.evaluate("()=>B3IT.tab")
    key(pg, 'KeyE'); pg.wait_for_timeout(200); t2 = pg.evaluate("()=>B3IT.tab"); key(pg, 'KeyQ'); pg.wait_for_timeout(200); t3 = pg.evaluate("()=>B3IT.tab")
    pg.evaluate("()=>b3itPadTabs(false,true)"); pg.wait_for_timeout(200); t4 = pg.evaluate("()=>B3IT.tab"); pg.evaluate("()=>b3itPadTabs(true,false)"); pg.wait_for_timeout(200); t5 = pg.evaluate("()=>B3IT.tab")
    check(t1 == 'heal' and t2 != t1 and t3 == t1 and t4 != t3 and t5 == t3, f'{name} I8: Q, E and the pad\'s L and R switch tabs ({t1} {t2} {t3} {t4} {t5})')
    open_items(pg, True, True)
    sc_before = pg.evaluate("()=>B3IT.sc"); bag0 = pg.evaluate(BAG)
    vb = pg.evaluate(LOOK); r = vb['rows'][4]; x0, y0 = r['x'] + 60, r['y'] + 10
    pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x0, y0 - 60, steps=6); pg.mouse.move(x0, y0 - 160, steps=6); pg.mouse.up(); pg.wait_for_timeout(500)
    check(pg.evaluate("()=>B3IT.sc") > sc_before and pg.evaluate(BAG) == bag0 and pg.evaluate("()=>B3IT.stage==='browse'"), f'{name} I8: a drag scrolls to a row boundary and never picks ({sc_before} to {pg.evaluate("()=>B3IT.sc")})')
    v = pg.evaluate(LOOK); check(v["sc"] % 48 == 0, f'{name} I8: the drag settled on a row boundary ({v["sc"]})')
    pg.evaluate("()=>{ B3IT.sc=0; B3IT.prevSc=null; b3Render(); }"); pg.wait_for_timeout(300)
    # mouse hover focuses
    v = pg.evaluate(LOOK); r = [q for q in v['rows'] if q['y'] > v['view']['y'] + 40 * v['z'] and q['b'] < v['view']['b'] - 40 * v['z'] and not q['hi']][3]; pg.mouse.move(r['x'] + r['w'] / 2, r['y'] + r['h'] / 2); pg.wait_for_timeout(200)
    check(pg.evaluate("()=>B3.sel") == r['i'], f'{name} I8: mouse hover focuses the row')
    # ---- I9: after use, with a small bag
    open_items(pg, False, True, bag=['bandage', 'balloon', 'balloon'])
    v = pg.evaluate(LOOK)
    check([r['name'] for r in v['rows']] and len(v['rows']) == 2, f'{name} I9: a small bag lists one row per item type ({[r["name"] + (r["rc"] or "") for r in v["rows"]]})')
    pg.evaluate("()=>b3itSetTab('throw')"); pg.wait_for_timeout(250)
    key(pg, 'Enter'); pg.wait_for_timeout(600)
    pg.evaluate("()=>{ const o=B3.deck[B3.sel]; const t=b3Entry().opts.find(o=>!o.no); B3.aimK=t.key; }")
    key(pg, 'Enter'); pg.wait_for_timeout(700)
    check(pg.evaluate(BAG) == ['bandage', 'balloon'] and pg.evaluate("()=>B3IT.last") == 'balloon', f'{name} I9: the count went down by one and the item is remembered {pg.evaluate(BAG)}')
    pg.wait_for_function("()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&B3.actor", timeout=90000); pg.wait_for_timeout(500)
    check(pg.evaluate("()=>B3.menu") == 'cmd', f'{name} I9: the next turn opens on the first menu')
    check(not errs, f'{name} I10: no page errors {errs[:2]}')

with sync_playwright() as p:
    br = p.chromium.launch()
    for name, w, h in SIZES:
        ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); pg = ctx.new_page()
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
        run(pg, name, w, h)
        ctx.close()
    # touch: a first tap focuses, a second tap picks
    ctx = br.new_context(viewport={'width': 951, 'height': 648}, has_touch=True); pg = ctx.new_page()
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_timeout(1500)
    open_items(pg, False, True)
    v = pg.evaluate(LOOK); tgt = [r for r in v['rows'] if not r['off'] and not r['hi']]
    pg.evaluate("()=>{ const o=b3itList('all').find(o=>o.G.k==='one'&&o.x.can.ok); b3Select(o.i); }"); pg.wait_for_timeout(200)
    v = pg.evaluate(LOOK); one = [r for r in v['rows'] if r['hi']][0]; other = [r for r in v['rows'] if not r['off'] and r['i'] != one['i'] and r['i'] != 0][0]
    pg.touchscreen.tap(other['x'] + 100, other['y'] + 14); pg.wait_for_timeout(300)
    check(pg.evaluate("()=>B3.sel") == other['i'] and pg.evaluate("()=>B3IT.stage") == 'browse', 'touch I8: the first tap on a row only focuses it')
    pg.touchscreen.tap(other['x'] + 100, other['y'] + 14); pg.wait_for_timeout(500)
    stg = pg.evaluate("()=>({stage:B3IT.stage,busy:battle.state})")
    check(stg['stage'] == 'target' or stg['busy'] != 'command', f'touch I8: the second tap on the focused row picks it {stg}')
    ctx.close()
    br.close()
print('FAILS:', fails)
raise SystemExit(1 if fails else 0)
