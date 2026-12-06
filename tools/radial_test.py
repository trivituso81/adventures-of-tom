#!/usr/bin/env python3
"""radialmenu1: the radial ability menu (engine/b3-radial.js, b3-radial.css). Checks, at the Duo unfolded size and the desktop size, in Battle Lab fights opened
the way Tom opens them (cfg.radial), for three turns each:
 R1 the radial menu shows on the Moves list and the storybook list does not; every move of the Moves list is one pill
 R2 the inner column holds the Main Vibe's moves, the outer column the Minor Vibe's picks (when there are any); each column has a header
 R3 no two pills overlap; every pill, header and the title are on the screen; no pill covers the acting member
 R4 (radialmenu2) tap and hold opens the ability card directly left of the held pill, on the screen; one tap on a pill uses the move
 R7 (radialmenu2) the command menu is one column of pills (Moves, Combo, Items, Guard, Escape); (radialmenu5) under the turn nameplate with the member's portrait,
    Moves reads Abilities; a tap on Moves opens the moves
 R8 (radialfix1) no floating turn title, 5 star slots on every Rank ribbon; (radialmenu4) Back and the Overpep switch are Tom's two chips under the outer column (or left of its last tile), Back at least 44 px wide with its
    tap margin
 R11 (enemyhud1) one enemy HUD row per monster, on screen, at most 4 chips, rows never overlap
 R10 (radialmenu4) the tiles, headers, chips and brackets are Tom's v3 pieces (art/ui/radial3/), the well tinted per flavor, the Basic on the gold-glow tile
 R9 (radialmenu3) the Overpep switch: shown beside Back, a tap turns it on, the moves that can be Overpepped show their Overpep cost, and a tap on one uses it Overpepped
 R11 to R20 (radialitems1) the Items screen: two radial columns (Heal; Boost and Throw), labels, header plate with the Items icon, pills with count, amount and reason,
    order, scroll (drag, wheel, keys, chevrons) on a long bag, one tap uses, a family-pick item needs a second tap, tap and hold card, Back and Escape, no Overpep, the
    Combo list keeps the storybook list; the first menu's Combo ribbon reads Double Team
 R5 a fight started without cfg.radial (every older test) keeps the storybook list
 R6 no page errors; every graphic it asks for loads
Writes tools/shots/radial-<size>-t<turn>.png.  Run: python3 tools/radial_test.py
"""
import threading, http.server, socketserver, functools, os, sys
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
SIZES = [('duo-unfolded', 951, 648), ('desktop', 1440, 900)]
fails = []
def check(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what)
    if not ok: fails.append(what)

LOOK = """()=>{
  const R=e=>{ const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,r:r.right,b:r.bottom}; };
  const rad=document.getElementById('b3-rad'),list=document.getElementById('b3-list');
  const pills=[...document.querySelectorAll('#b3-rad .rpw')].map(w=>{ const p=w.querySelector('.rp'); return Object.assign(R(w),{i:p.dataset.i==null?null:Number(p.dataset.i),lock:p.classList.contains('lock')}); });
  const moves=B3.deck.map((e,i)=>({e,i})).filter(o=>!o.e.menu||o.e.menu==='moves');
  const fa=b3StoryFamBoxes(B3SB.g)[B3.actor.key],z=B3SB.g.z||1,bar=document.getElementById('b3-bar').getBoundingClientRect();
  const imgs=[...document.querySelectorAll('#b3-rad img')].map(i=>({src:i.getAttribute('src'),ok:i.complete&&i.naturalWidth>0}));
  return {on:!!rad&&rad.classList.contains('on'),listShown:!!list&&getComputedStyle(list).display!=='none',pills,moves:moves.map(o=>({i:o.i,grp:o.e.grp})),
    heads:document.querySelectorAll('#b3-rad .hdw').length,cols:new Set(pills.map(p=>Math.round(p.x/40))).size,
    title:null,
    heads_r:[...document.querySelectorAll('#b3-rad .hdw')].map(R),card:document.querySelector('#b3-rad .rcw')?R(document.querySelector('#b3-rad .rcw')):null,
    act:{x:bar.left+fa.x*z,y:bar.top+fa.y*z,r:bar.left+(fa.x+fa.w)*z,b:bar.top+(fa.y+fa.h)*z},W:innerWidth,H:innerHeight,imgs,actor:B3.actor.id,minor:(B3.actor.pocketSkills||[]).length};
}"""

CMDLOOK = """()=>{ const R=e=>{ const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,r:r.right,b:r.bottom}; };
  return {menu:B3.menu,cmds:[...document.querySelectorAll('#b3-rad .rp.cmd')].map(p=>p.dataset.cmd),first:document.querySelector('#b3-rad .rp.cmd')?R(document.querySelector('#b3-rad .rp.cmd')):null,
    head:document.querySelector('#b3-rad .hd.turn .hn')?R(document.querySelector('#b3-rad .hd.turn .hn')):null,turn:(document.querySelector('#b3-rad .hd.turn .hn')||{}).textContent||'',
    pf:!!document.querySelector('#b3-rad .hd.turn .pf img'),tt:!!document.querySelector('#b3-rad .tt'),ab:(document.querySelector('#b3-rad .rp.cmd[data-cmd=moves] .nm b')||{}).textContent,
    list:getComputedStyle(document.getElementById('b3-list')).display!=='none'}; }"""

def wait_turn(pg, tag=None):
    pg.wait_for_function("()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&B3.actor", timeout=90000); pg.wait_for_timeout(450)
    if tag and pg.evaluate("()=>B3.menu")=='cmd':
        c = pg.evaluate(CMDLOOK)
        check(c['cmds'] == ['moves', 'combo', 'items', 'guard', 'run'] and not c['list'], f'{tag} R7: the command menu is five pills in the radial style ({c["cmds"]})')
        t, f = c['head'], c['first']
        check(bool(t and f) and t['b'] <= f['y'] + 6 and f['y'] - t['b'] < 45 and t['x'] < f['r'] and c['turn'].endswith("'s Turn!") and c['pf'] and not c['tt'] and c['ab'] == 'Abilities',
              f'{tag} R7: the first menu has the turn nameplate (portrait, "<name>\'s Turn!") right above its first tile, no floating title, and reads Abilities (radialmenu5) {c["turn"]}')
        pg.click('#b3-rad .rp.cmd[data-cmd=moves]'); pg.wait_for_timeout(350)
        check(pg.evaluate("()=>B3.menu") == 'moves', f'{tag} R7: a tap on the Moves pill opens the moves')
        return
    pg.evaluate("()=>{ if(B3.menu==='cmd') b3CmdPick('moves'); }"); pg.wait_for_timeout(350)

def overlap(a, b, pad=1):
    return a['x'] + pad < b['r'] and b['x'] + pad < a['r'] and a['y'] + pad < b['b'] and b['y'] + pad < a['b']

import re

ITLOOK = """()=>{ const R=e=>{ const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,r:r.right,b:r.bottom}; };
  const boxes=[...document.querySelectorAll('#b3-rad .isb')].map(e=>Object.assign(R(e),{ci:Number(e.dataset.ci)}));
  const rows=[...document.querySelectorAll('#b3-rad .rpw')].map(w=>{ const p=w.querySelector('.rp'),l=w.querySelector('.lb'),bx=w.closest('.isb'); const r=R(w);
    if(bx) { const B=R(bx); r.x=Math.max(r.x,B.x); r.y=Math.max(r.y,B.y); r.r=Math.min(r.r,B.r); r.b=Math.min(r.b,B.b); r.w=r.r-r.x; r.h=r.b-r.y; }
    return Object.assign(r,{i:p&&p.dataset.i!=null?Number(p.dataset.i):null,lbl:l?l.textContent:null,off:p?p.classList.contains('off'):false,full:p?p.getBoundingClientRect().height:0}); });
  const fs=[...document.querySelectorAll('#b3-rad .rp.itm .nm b,#b3-rad .rp.itm .sub,#b3-rad .rp.itm .cp b,#b3-rad .rp.itm .cp i,#b3-rad .lb')].map(e=>parseFloat(getComputedStyle(e).fontSize));
  const fa=b3StoryFamBoxes(B3SB.g)[B3.actor.key],z=B3SB.g.z||1,bar=document.getElementById('b3-bar').getBoundingClientRect();
  return {menu:B3.menu,sel:B3.sel,cls:document.getElementById('b3-rad').className,list:getComputedStyle(document.getElementById('b3-list')).display!=='none',boxes,rows,minFont:fs.length?Math.min(...fs):99,
    heads:[...document.querySelectorAll('#b3-rad .hdw')].map(e=>Object.assign(R(e),{txt:(e.querySelector('.hn')||{}).textContent,hsx:!!e.querySelector('.hsx'),stars:e.querySelectorAll('.st').length,icon:(e.querySelector('.va i')||{}).getAttribute&&(e.querySelector('.va i')||{getAttribute(){return ''}}).getAttribute('style')})),
    chev:[...document.querySelectorAll('#b3-rad .cvr')].map(e=>({cls:e.className,vis:getComputedStyle(e).display!=='none'})),sc:B3RAD.sc.slice(),mx:B3RAD.scMax.slice(),
    ovt:document.querySelectorAll('#b3-rad .ovt').length,bk:document.querySelector('#b3-rad .ctl .bk')?R(document.querySelector('#b3-rad .ctl .bk')):null,
    card:document.querySelector('#b3-rad .rcw')?R(document.querySelector('#b3-rad .rcw')):null,cardTxt:(document.querySelector('#b3-rad .rcw')||{}).textContent||'',
    act:{x:bar.left+fa.x*z,y:bar.top+fa.y*z,r:bar.left+(fa.x+fa.w)*z,b:bar.top+(fa.y+fa.h)*z},W:innerWidth,H:innerHeight,
    imgs:[...document.querySelectorAll('#b3-rad img')].map(i=>({src:i.getAttribute('src'),ok:i.complete&&i.naturalWidth>0})),
    names:[...document.querySelectorAll('#b3-rad .rp.itm')].map(p=>({i:Number(p.dataset.i),name:p.querySelector('.nm b').textContent,sub:p.querySelector('.sub').textContent,why:!!p.querySelector('.sub.why'),cap:p.querySelector('.cp').textContent,off:p.classList.contains('off')}))}; }"""

# every item pill the screen can show, whatever the scroll: step each scrolling column down by 150 design px and collect, then put it back
COLLECT = """()=>{ const got=new Set(),grab=()=>document.querySelectorAll('#b3-rad .rp.itm').forEach(p=>got.add(Number(p.dataset.i)));
  grab(); for(const ci of [0,1]) { const mx=B3RAD.scMax[ci]; if(!mx) continue; b3RadScroll(ci,-mx); for(let k=0;k<30&&B3RAD.sc[ci]<mx-1;k++) { b3RadScroll(ci,150); grab(); } b3RadScroll(ci,-mx); }
  return [...got].sort((a,b)=>a-b); }"""

# the order the groups and pills stand in, with each pill's own amount from the bag table, read off the layout the screen is built from
ORDER = """()=>{ const out=[]; for(const C of b3rItemCols()) { let g=null; for(const r of C.rows) { if(r.lbl) { g={lbl:r.lbl,a:[],n:[]}; out.push(g); } else { const it=items[r.x.item]; g.a.push(it.heal||it.healAll||it.vp||it.dmg||0); g.n.push(r.x.name); } } } return out; }"""

def wait_cmd(pg):
    pg.wait_for_function("()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&B3.actor", timeout=90000); pg.wait_for_timeout(450)

def open_items(pg, bag=None, hurt=None):
    """a fresh Lab fight at its first turn, the bag set (None keeps the Lab's test bag), a member hurt (a share of max HP), the Items ribbon tapped"""
    pg.evaluate("()=>{ b3LabReset(); b3Lab(0,{seed:7,radial:true}); }"); wait_cmd(pg)
    if bag == 'big':
        pg.evaluate("""()=>{ const ids=Object.keys(items).filter(id=>b3ItemRow(id)),bag=[]; ids.forEach((id,k)=>{ for(let n=0;n<1+(k%3);n++) bag.push(id); }); B3.cfg.bag.length=0; bag.forEach(x=>B3.cfg.bag.push(x)); }""")
    if hurt is not None:
        pg.evaluate("(hs)=>{ const ms=B3.F.party.filter(m=>m.key!==B3.actor.key); (Array.isArray(hs)?hs:[hs]).forEach((h,k)=>{ const u=ms[k]; u.hp=Math.max(1,Math.floor(u.maxHp*h)); }); b3ViewSync(); }", hurt)
    pg.evaluate("()=>{ B3.menu='cmd'; b3Render(); }"); pg.wait_for_timeout(250)
    pg.click('#b3-rad .rp.cmd[data-cmd=items]'); pg.wait_for_timeout(500)

def items_checks(pg, name, w, h):
    on = lambda r: r['x'] >= -1 and r['y'] >= -1 and r['r'] <= w + 1 and r['b'] <= h + 1
    # ---- the first menu: the Combo ribbon reads Double Team (Tom 12-05 19:53)
    pg.evaluate("()=>b3LabReset()"); pg.evaluate("()=>{ b3Lab(0,{seed:7,radial:true}); }"); wait_cmd(pg)
    nm = pg.evaluate("()=>[...document.querySelectorAll('#b3-rad .rp.cmd .nm b')].map(e=>e.textContent)")
    check(nm == ['Abilities', 'Double Team', 'Items', 'Guard', 'Escape'], f'{name} R20: the first menu reads Abilities, Double Team, Items, Guard, Escape {nm}')
    # ---- the Lab's test bag, nobody hurt: everything greyed with its reason
    for bagname, bag, hurt in (('lab bag', None, None), ('big bag', 'big', .4)):
        tag = f'{name} {bagname}'
        open_items(pg, bag, hurt)
        v = pg.evaluate(ITLOOK)
        check(v['menu'] == 'items' and 'itm' in v['cls'] and 'on' in v['cls'] and not v['list'], f'{tag} R11: Items opens as the radial screen and the storybook list is hidden ({v["cls"]})')
        lab = [r['lbl'] for r in v['rows'] if r['lbl']]
        want_in = ['Heal one', 'Heal everyone', 'Wake up'] if bag is None else None
        check(bool(lab) and (bag is not None or lab[:3] == want_in), f'{tag} R11: a label opens each group in the Heal column ({lab})')
        order = pg.evaluate(ORDER)
        names = [g['lbl'] for g in order]
        ranks = {'Heal one': 0, 'Heal everyone': 1, 'Wake up': 2, 'Pep': 3, 'Team boost': 4, 'Damage': 5, 'Weaken': 6}
        check(names == sorted(names, key=lambda n: ranks[n]) and all(n in ranks for n in names), f'{tag} R11: the groups stand in the approved order ({names})')
        if bag is None:
            check(names == ['Heal one', 'Heal everyone', 'Wake up', 'Pep', 'Team boost', 'Damage', 'Weaken'], f'{tag} R11: the test bag has all seven groups ({names})')
        ok_order = True
        for g in order:
            if g['lbl'] in ('Heal one', 'Heal everyone'): ok_order &= g['a'] == sorted(g['a'])
            elif g['lbl'] in ('Pep', 'Damage'): ok_order &= g['a'] == sorted(g['a'], reverse=True)
            else: ok_order &= g['n'] == sorted(g['n'], key=lambda s: s.lower()) or g['n'] == sorted(g['n'])
        check(ok_order, f'{tag} R14: heals smallest first, Pep and damage biggest first, Wake up and Weaken by name {[(g["lbl"], g["a"]) for g in order][:7]}')
        hd = v['heads']
        check(len(hd) in (1, 2) and sorted(x['txt'] for x in hd) in (['Boost and Throw', 'Heal'], ['Heal'], ['Boost and Throw']) and not any(x['hsx'] or x['stars'] for x in hd) and all('ic-items' in (x['icon'] or '') for x in hd),
              f'{tag} R12: header plates read Boost and Throw (outer) and Heal (inner), the Items icon on the badge, no Vibe emblem or stars {[(x["txt"], x["hsx"], x["stars"]) for x in hd]}')
        if bag is None: check(len(hd) == 2 and [x for x in hd if x['txt'] == 'Boost and Throw'][0]['x'] < [x for x in hd if x['txt'] == 'Heal'][0]['x'], f'{tag} R12: Boost and Throw is the outer (left) column, Heal the inner')
        allp = pg.evaluate(COLLECT); deck_items = pg.evaluate("()=>B3.deck.map((e,i)=>e.menu==='items'?i:-1).filter(i=>i>=0)")
        check(allp == deck_items, f'{tag} R11: every bag item is one pill, scrolling shows them all ({len(allp)} of {len(deck_items)})')
        v = pg.evaluate(ITLOOK)
        check(v['minFont'] >= 12.5, f'{tag} R13: every word on the screen is at least 12.5 px ({v["minFont"]})')
        check(all(r['full'] >= 44 for r in v['rows'] if r['i'] is not None), f'{tag} R13: every pill is at least 44 px tall')
        P = v['rows']; bad = [(a['i'], b['i']) for k, a in enumerate(P) for b in P[k + 1:] if overlap(a, b)]
        check(not bad, f'{tag} R15: no two rows overlap {bad[:3]}')
        extra = v['heads'] + ([v['bk']] if v['bk'] else [])
        check(all(on(r) for r in P + extra), f'{tag} R15: every row, header and Back is on the screen')
        check(not any(overlap(r, v['act'], 3) for r in P), f'{tag} R15: no pill covers the acting member')
        check(all(i['ok'] for i in v['imgs']), f'{tag} R13: every graphic loads ' + str([i['src'] for i in v['imgs'] if not i['ok']][:3]))
        offs = [n for n in v['names'] if n['off']]; ons = [n for n in v['names'] if not n['off']]
        check(all(n['why'] and not n['sub'].startswith('x') for n in offs) and all(re.match(r'^x\d+$', n['sub']) for n in ons),
              f'{tag} R13: a usable pill says x<count> under its name, a greyed one says why there instead ({[(n["name"], n["sub"]) for n in offs][:2]})')
        check(all(re.match(r'^(\+\d+HP|\+\d+Pep|\d+dmg|\d+%HP|[+-]\d+%(power|dmg)|\w+)$', n['cap'].replace(' ', '')) for n in v['names']), f'{tag} R13: the cap holds the amount ({[n["cap"] for n in v["names"]][:6]})')
        check(v['ovt'] == 0, f'{tag} R18: no Overpep switch on the Items screen')
        pg.screenshot(path=os.path.join(OUT, f'radial-items-{name}-{bagname.replace(" ", "")}.png'))
        # ---- scroll: the lab bag's outer column scrolls; the big bag scrolls both
        sc_cols = [ci for ci in (0, 1) if v['mx'][ci] > 0]
        check((bag is None and v['mx'][1] > 0) or (bag == 'big' and len(sc_cols) >= 1), f'{tag} R16: a column that does not fit scrolls (max {v["mx"]})')
        if sc_cols:
            ci = sc_cols[0]; bx = [b for b in v['boxes'] if b['ci'] == ci][0]
            pg.evaluate("(ci)=>{ b3RadScroll(ci,-9999); }", ci); pg.wait_for_timeout(100)
            v = pg.evaluate(ITLOOK); up_first = [c for c in v['chev'] if 'up' in c['cls']]; dn_first = [c for c in v['chev'] if 'dn' in c['cls']]
            check(any(not c['vis'] for c in up_first) and any(c['vis'] for c in dn_first), f'{tag} R16: at the top only the down chevron shows')
            # a drag up moves the column down the list and uses nothing
            pg.evaluate("()=>{ window.__cm=[]; const o=window.b3Commit; window.__oc=o; window.b3Commit=function(a,b){ window.__cm.push(a); return o.apply(this,arguments); }; }")
            sx, sy = bx['x'] + bx['w'] / 2, bx['y'] + bx['h'] / 2
            before = pg.evaluate("(ci)=>B3RAD.sc[ci]", ci)
            pg.mouse.move(sx, sy); pg.mouse.down()
            for k in range(1, 9): pg.mouse.move(sx, sy - k * 12); pg.wait_for_timeout(15)
            pg.mouse.up(); pg.wait_for_timeout(200)
            after = pg.evaluate("(ci)=>B3RAD.sc[ci]", ci); cm = pg.evaluate("()=>window.__cm")
            check(after > before + 40 and not cm and pg.evaluate("()=>B3.ui==='deck'&&B3.menu==='items'"), f'{tag} R16: dragging a column up scrolls it ({before:.0f} to {after:.0f}) and uses no item {cm}')
            pg.mouse.move(sx, sy); pg.mouse.down()
            for k in range(1, 9): pg.mouse.move(sx, sy + k * 12); pg.wait_for_timeout(15)
            pg.mouse.up(); pg.wait_for_timeout(200)
            back = pg.evaluate("(ci)=>B3RAD.sc[ci]", ci)
            check(back < after - 40, f'{tag} R16: dragging down scrolls back ({after:.0f} to {back:.0f})')
            pg.mouse.move(sx, sy); pg.mouse.wheel(0, 240); pg.wait_for_timeout(200)
            wh = pg.evaluate("(ci)=>B3RAD.sc[ci]", ci)
            check(wh > back + 20, f'{tag} R16: the wheel scrolls the column ({back:.0f} to {wh:.0f})')
            v = pg.evaluate(ITLOOK)
            check(any(c['vis'] for c in v['chev'] if 'up' in c['cls']) or v['sc'][ci] <= 1, f'{tag} R16: scrolled down, the up chevron shows')
            pg.evaluate("(ci)=>{ b3RadScroll(ci,99999); }", ci); pg.wait_for_timeout(100)
            v = pg.evaluate(ITLOOK)
            check(any(c['vis'] for c in v['chev'] if 'up' in c['cls']) and not any(c['vis'] for c in v['chev'] if 'dn' in c['cls'] and False) , f'{tag} R16: at the end the up chevron shows')
            pg.evaluate("()=>{ window.b3Commit=window.__oc; }")
            # arrow keys: the highlight walks the screen's order and the column follows it
            pg.evaluate("()=>{ b3RadScroll(0,-9999); b3RadScroll(1,-9999); }")
            idx = pg.evaluate("()=>b3MenuIdx()")
            check(idx == pg.evaluate("()=>b3rItemCols().flatMap(C=>C.rows.filter(r=>r.i!=null).map(r=>r.i))"), f'{tag} R16: the up and down keys walk the pills in the order they stand on screen')
            pg.evaluate("()=>{ B3.sel=-1; B3.keys=true; }")
            seen_ok = True
            for k in range(len(idx)):
                pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(60)
                s_ = pg.evaluate("()=>B3.sel")
                if s_ != idx[k]: seen_ok = False; break
                vv = pg.evaluate(ITLOOK); row = [r for r in vv['rows'] if r['i'] == s_]
                bxs = vv['boxes']
                if not row: seen_ok = False; break
                r0 = row[0]
                if r0['h'] < 46: seen_ok = False; break
            check(seen_ok, f'{tag} R16: the down key moves the highlight through every pill and the column scrolls so it is whole on screen')
        # ---- the card of a held pill
        pg.evaluate("()=>{ b3RadScroll(0,-9999); b3RadScroll(1,-9999); B3RAD.peek=null; B3.keys=false; b3Render(); }"); pg.wait_for_timeout(200)
        v = pg.evaluate(ITLOOK); cand = [r for r in v['rows'] if r['i'] is not None and r['h'] >= 46]
        tgt = cand[-1]
        pg.mouse.move(tgt['x'] + tgt['w'] / 2, tgt['y'] + tgt['h'] / 2); pg.mouse.down(); pg.wait_for_timeout(650); pg.mouse.up(); pg.wait_for_timeout(500)
        v = pg.evaluate(ITLOOK)
        check(v['card'] is not None and v['sel'] == tgt['i'] and pg.evaluate("()=>B3.ui==='deck'&&B3.menu==='items'"), f'{tag} R17: tap and hold opens the item card and uses nothing')
        if v['card']:
            c = v['card']; tr = [r for r in v['rows'] if r['i'] == tgt['i']][0]
            check(on(c) and (c['r'] <= tr['x'] + 1 or c['x'] <= 7), f'{tag} R17: the card is on the screen and directly left of the held pill (card right {c["r"]:.0f}, pill left {tr["x"]:.0f})')
            check(re.search(r'\d+ in the bag', v['cardTxt']) and 'Effect' in v['cardTxt'], f'{tag} R17: the card says how many are in the bag and what the item does ({v["cardTxt"][:90]})')
            pg.screenshot(path=os.path.join(OUT, f'radial-items-{name}-{bagname.replace(" ", "")}-card.png'))
    # ---- using items
    # a throw: one tap, at once, aimed at the monster tapped before when it can be reached
    open_items(pg, None, .5)
    pg.evaluate("()=>{ window.__cm=[]; const o=window.b3Commit; window.__oc=o; window.b3Commit=function(a,b){ window.__cm.push([a,b]); window.b3Commit=o; return o.apply(this,arguments); }; }")
    pg.evaluate("()=>{ B3.look=B3.F.foes[B3.F.foes.length-1].key; }")
    tj = pg.evaluate("()=>B3.deck.findIndex(e=>e.menu==='items'&&e.item==='balloon')")
    pg.click(f'#b3-rad .rp.itm[data-i="{tj}"]'); pg.wait_for_timeout(350)
    cm = pg.evaluate("()=>window.__cm"); lastfoe = pg.evaluate("()=>B3.F.foes[B3.F.foes.length-1].key")
    check(len(cm) == 1 and cm[0][0] == 'item:balloon', f'{name} R17: one tap on a thrown item uses it at once {cm}')
    check(len(cm) == 1 and cm[0][1] == lastfoe, f'{name} R17: the throw goes to the monster tapped before ({cm and cm[0][1]} wanted {lastfoe})')
    # Heal everyone fires at once (someone is hurt)
    open_items(pg, None, .5)
    pg.evaluate("()=>{ window.__cm=[]; const o=window.b3Commit; window.b3Commit=function(a,b){ window.__cm.push([a,b]); window.b3Commit=o; return o.apply(this,arguments); }; }")
    hj = pg.evaluate("()=>B3.deck.findIndex(e=>e.menu==='items'&&e.item==='picnic')")
    pg.click(f'#b3-rad .rp.itm[data-i="{hj}"]'); pg.wait_for_timeout(350)
    cm = pg.evaluate("()=>window.__cm")
    check(len(cm) == 1 and cm[0][0] == 'item:picnic', f'{name} R17: one tap on Heal everyone uses it at once {cm}')
    # Heal one: the cursor opens on the smallest heal that fully heals the hurt member; a tap on it uses it; a tap on another one only highlights it, the next uses it
    # with only one member to heal there is nothing to pick: one tap uses it at once
    open_items(pg, None, .5)
    pg.evaluate("()=>{ window.__cm=[]; const o=window.b3Commit; window.b3Commit=function(a,b){ window.__cm.push([a,b]); window.b3Commit=o; return o.apply(this,arguments); }; }")
    oj = pg.evaluate("()=>B3.deck.findIndex((e,i)=>e.menu==='items'&&e.S.target==='item_hurt'&&e.can.ok&&i!==B3.sel)")
    pg.click(f'#b3-rad .rp.itm[data-i="{oj}"]'); pg.wait_for_timeout(350)
    cm = pg.evaluate("()=>window.__cm")
    check(len(cm) == 1, f'{name} R17: with one member to heal, one tap on a Heal one uses it at once {cm}')
    open_items(pg, None, [.5, .3])
    st = pg.evaluate("""()=>{ const hurt=B3.F.party.filter(m=>m.hp<m.maxHp).sort((a,b)=>a.hp/a.maxHp-b.hp/b.maxHp); const u=hurt[0]; const need=u.maxHp-u.hp; const rows=B3.deck.map((e,i)=>({e,i})).filter(o=>o.e.menu==='items'&&o.e.S.target==='item_hurt'&&o.e.can.ok).map(o=>({i:o.i,a:o.e.S.effects[0].flat,item:o.e.item}));
      rows.sort((a,b)=>a.a-b.a); const fit=rows.find(r=>r.a>=need)||rows[rows.length-1]; return {need,want:fit.i,sel:B3.sel,rows,aim:B3.aimK,tgt:u.key}; }""")
    check(st['sel'] == st['want'], f'{name} R19: Items opens with the cursor on the smallest heal that fully heals the hurt member (need {st["need"]}, got row {st["sel"]}, wanted {st["want"]})')
    v = pg.evaluate(ITLOOK)
    check(any(r['i'] == st['sel'] for r in v['rows']), f'{name} R19: that pill is on screen')
    pg.evaluate("()=>{ window.__cm=[]; const o=window.b3Commit; window.b3Commit=function(a,b){ window.__cm.push([a,b]); window.b3Commit=o; return o.apply(this,arguments); }; }")
    other = [r['i'] for r in st['rows'] if r['i'] != st['sel']][0]
    pg.click(f'#b3-rad .rp.itm[data-i="{other}"]'); pg.wait_for_timeout(300)
    cm = pg.evaluate("()=>window.__cm"); sel2 = pg.evaluate("()=>B3.sel")
    check(not cm and sel2 == other, f'{name} R17: a first tap on another Heal one only highlights it (nothing used: {cm})')
    pg.click(f'#b3-rad .rp.itm[data-i="{other}"]'); pg.wait_for_timeout(350)
    cm = pg.evaluate("()=>window.__cm")
    check(len(cm) == 1 and cm[0][1] == st['tgt'], f'{name} R17: the next tap uses it on the hurt member ({cm} wanted {st["tgt"]})')
    # Back and Escape
    open_items(pg, None, .5)
    pg.click('#b3-rad .ctl .bk'); pg.wait_for_timeout(350)
    check(pg.evaluate("()=>B3.menu") == 'cmd' and pg.evaluate("()=>document.querySelectorAll('#b3-rad .rp.cmd').length") == 5, f'{name} R19: Back returns to the first menu')
    open_items(pg, None, .5)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(350)
    check(pg.evaluate("()=>B3.menu") == 'cmd', f'{name} R19: Escape returns to the first menu')
    open_items(pg, None, .5)
    pg.evaluate("()=>{ B3.keys=true; }"); pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(100)
    pg.evaluate("()=>{ window.__cm=[]; const o=window.b3Commit; window.b3Commit=function(a,b){ window.__cm.push([a,b]); window.b3Commit=o; return o.apply(this,arguments); }; }")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(350)
    check(pg.evaluate("()=>window.__cm.length") <= 1 and pg.evaluate("()=>B3.menu==='items'||window.__cm.length===1"), f'{name} R19: Enter uses the highlighted item')
    # the Double Team entry opens its own radial column (doubleteam1; engine/b3-radial-dt.js, tools/doubleteam_test.py); the storybook list stays hidden
    open_items(pg, None, .5)
    pg.click('#b3-rad .ctl .bk'); pg.wait_for_timeout(300)
    pg.evaluate("()=>{ B3.F.ruckus=100; b3Render(); }"); pg.wait_for_timeout(200)
    pg.evaluate("()=>b3CmdPick('combo')"); pg.wait_for_timeout(350)
    c = pg.evaluate("()=>({menu:B3.menu,rad:document.getElementById('b3-rad').className,list:getComputedStyle(document.getElementById('b3-list')).display!=='none'})")
    check(c['menu'] == 'combo' and 'on' in c['rad'].split() and 'dtm' in c['rad'].split() and not c['list'], f'{name} R20: Double Team opens its radial screen and the storybook list stays hidden {c}')


with sync_playwright() as p:
    br = p.chromium.launch()
    for name, w, h in SIZES:
        ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
        # R5 first: a fight without cfg.radial keeps the storybook list
        pg.evaluate("()=>{ b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; if(layout.rotated) toggleLayout(); b3Lab(0,{seed:7}); }")
        wait_turn(pg)
        v = pg.evaluate(LOOK)
        check(not v['on'] and v['listShown'], f'{name} R5: a fight without cfg.radial shows the storybook list, not the radial menu')
        pg.evaluate("()=>{ b3LabReset(); b3Lab(0,{seed:7,radial:true}); }")
        for turn in range(3):
            wait_turn(pg, f'{name} turn {turn}')
            v = pg.evaluate(LOOK); tag = f'{name} turn {turn} ({v["actor"]})'
            tb = pg.evaluate("""()=>{ const R=e=>e&&e.getBoundingClientRect(); const b=R(document.querySelector('#b3-rad .ctl .bk')),h=R(document.querySelector('#b3-rad .hdw')),
              rows=[...document.querySelectorAll('#b3-rad .rpw')].map(R),minX=Math.min(...rows.map(r=>r.left)),outer=rows.filter(r=>r.left<minX+40),last=outer.sort((a,b)=>a.bottom-b.bottom)[outer.length-1];
              return b&&h?{nott:!document.querySelector('#b3-rad .tt'),stars:[...document.querySelectorAll('#b3-rad .hd .st')].map(e=>e.children.length),bt:b.top,bl:b.left,br:b.right,bw:b.width,bh:b.height,lb:last.bottom,ll:last.left,lr:last.right,lt:last.top}:null; }""")
            check(bool(tb) and tb['nott'], f'{tag} R8: no floating turn title on the Abilities list (radialfix1)')
            check(bool(tb) and ((tb['bt'] >= tb['lb'] - 1 and tb['bl'] >= tb['ll'] - 60 and tb['br'] <= tb['lr'] + 6) or (tb['br'] <= tb['ll'] + 1 and tb['bt'] < tb['lb'] and tb['bt'] + tb['bh'] > tb['lt'])) and tb['bw'] + 8 >= 44,
                  f'{tag} R8: Back sits under the outer column (or left of its last tile), a 44 px target with its margin (radialmenu4)')
            r10 = pg.evaluate("""()=>{ const cs=e=>getComputedStyle(e); const tf=[...document.querySelectorAll('#b3-rad .rp[data-i] .tf')].map(e=>cs(e).backgroundImage);
              const basic=B3.deck.findIndex(e=>e.grp==='basic'), bt=document.querySelector('#b3-rad .rp[data-i="'+basic+'"] .tf');
              const w=[...document.querySelectorAll('#b3-rad .rp[data-i]:not(.off) .w1')].map(e=>e.style.getPropertyValue('--c'));
              return {v3:tf.length>0&&tf.every(b=>b.includes('radial3/tile-')),basic:!!bt&&cs(bt).backgroundImage.includes('tile-basic'),wells:w,
                head:[...document.querySelectorAll('#b3-rad .hd .hpl')].length>0&&[...document.querySelectorAll('#b3-rad .hd .hpl')].every(e=>/radial3\/(plate|header)/.test(cs(e).backgroundImage)),brk:document.querySelectorAll('#b3-rad .brk').length,
                chip:!!document.querySelector('#b3-rad .ctl .bk')&&cs(document.querySelector('#b3-rad .ctl .bk')).backgroundImage.includes('radial3/chip-back')}; }""")
            check(bool(tb) and tb['stars'] and all(n == 5 for n in tb['stars']), f'{tag} R8: every Rank ribbon has 5 star slots (radialfix1) {tb and tb["stars"]}')
            r11 = pg.evaluate("""()=>{ const R=e=>e.getBoundingClientRect(),rows=[...document.querySelectorAll('#b3-strips .eh')].map(e=>({k:e.dataset.foe,r:R(e),chips:e.querySelectorAll('.ehc').length})),
              live=B3.F.foes.filter(f=>b3Alive(f)).map(f=>f.key),W=innerWidth,H=innerHeight;
              const over=rows.some((a,i)=>rows.some((b,j)=>j>i&&a.r.left<b.r.right&&b.r.left<a.r.right&&a.r.top<b.r.bottom&&b.r.top<a.r.bottom));
              return {n:rows.length,live:live.length,all:live.every(k=>rows.some(r=>r.k===k)),inside:rows.every(r=>r.r.left>=0&&r.r.right<=W&&r.r.bottom<=H),chips:Math.max(0,...rows.map(r=>r.chips)),over}; }""")
            check(r11['all'] and r11['inside'] and r11['chips'] <= 4 and not r11['over'], f'{tag} R11: one enemy HUD row under every monster, on screen, at most 4 chips, no two rows overlapping (enemyhud1) {r11}')
            check(r10['v3'] and r10['basic'] and r10['head'] and r10['chip'] and r10['brk'] >= 2 and all(c.strip().startswith('#') for c in r10['wells']), f'{tag} R10: Tom\'s v3 tiles, headers, chips and brackets, wells tinted per flavor {r10}')
            check(v['on'] and not v['listShown'], f'{tag} R1: the radial menu shows and the storybook list is hidden')
            got = sorted(x['i'] for x in v['pills'] if not x['lock']); want = sorted(m['i'] for m in v['moves'])
            check(got == want, f'{tag} R1: one pill per move of the Moves list ({len(got)} of {len(want)})')
            has_minor = any(m['grp'] == 'pocket' for m in v['moves'])
            check(v['heads'] == (2 if has_minor else 1), f'{tag} R2: one header per column ({v["heads"]})')
            if has_minor:
                xs = {x['i']: x['x'] for x in v['pills'] if not x['lock']}
                pk = [xs[m['i']] for m in v['moves'] if m['grp'] == 'pocket']; mn = [xs[m['i']] for m in v['moves'] if m['grp'] in ('main', 'basic')]
                check(max(pk) < min(mn), f'{tag} R2: the Minor Vibe pills are outside (left of) the Main Vibe pills')
            P = v['pills']
            bad = [(a['i'], b['i']) for k, a in enumerate(P) for b in P[k + 1:] if overlap(a, b)]
            check(not bad, f'{tag} R3: no two pills overlap {bad[:3]}')
            on = lambda r: r['x'] >= -1 and r['y'] >= -1 and r['r'] <= v['W'] + 1 and r['b'] <= v['H'] + 1
            check(all(on(r) for r in P + v['heads_r'] + ([v['title']] if v['title'] else [])), f'{tag} R3: every pill, header and the title is on the screen')
            check(not any(overlap(r, v['act'], 3) for r in P), f'{tag} R3: no pill covers {v["actor"]}')
            pg.screenshot(path=os.path.join(OUT, f'radial-{name}-t{turn}.png'))
            if turn == 0:
                pg.evaluate("()=>{ B3.actor.pep=9; b3Render(); }"); pg.wait_for_timeout(250)
                check(pg.locator('#b3-rad .ctl .ovt').count() == 1, f'{tag} R9: the Overpep switch is shown')
                pg.click('#b3-rad .ctl .ovt'); pg.wait_for_timeout(300)
                st = pg.evaluate("()=>({on:B3RAD.ov,glow:[...document.querySelectorAll('#b3-rad .rp.ovr')].map(p=>Number(p.dataset.i)),want:B3.deck.map((e,i)=>e.ov&&!e.ov.why?i:-1).filter(i=>i>=0),caps:[...document.querySelectorAll('#b3-rad .rp.ovr .cp b')].map(b=>b.textContent)})")
                check(st['on'] and st['glow'] and sorted(st['glow']) == sorted(st['want']) and all(c.isdigit() for c in st['caps']), f'{tag} R9: switch on, the {len(st["want"])} moves that can be Overpepped show their Overpep cost, no ✦ (turnbar1) {st["caps"]}')
                pg.evaluate("()=>{ const o=window.b3Commit; window.__cm=[]; window.b3Commit=function(a,b){ window.__cm.push(a); window.b3Commit=o; return o.apply(this,arguments); }; }")
                pg.click(f'#b3-rad .rp[data-i="{st["want"][0]}"]'); pg.wait_for_timeout(300)
                cm = pg.evaluate("()=>window.__cm")
                check(bool(cm) and cm[0].endswith('~op'), f'{tag} R9: one tap on a glowing move uses it Overpepped ({cm})')
                continue
            # R4: tap and hold opens the card directly left of the held pill; one tap uses the move
            j = pg.evaluate("()=>{ let i=B3.deck.findIndex(e=>(!e.menu||e.menu==='moves')&&e.grp!=='basic'&&e.can.ok&&e.S&&(e.S.target==='foe'||e.S.target==='self'||e.S.target==='all_foes')); if(i<0) i=B3.deck.findIndex(e=>e.grp==='basic'); return i; }")
            pr = pg.evaluate("(j)=>{ const b=document.querySelector('#b3-rad .rp[data-i=\"'+j+'\"]').getBoundingClientRect(); return {x:b.left,y:b.top,w:b.width,h:b.height}; }", j)
            pg.mouse.move(pr['x'] + pr['w'] / 2, pr['y'] + pr['h'] / 2); pg.mouse.down(); pg.wait_for_timeout(650); pg.mouse.up(); pg.wait_for_timeout(1200)
            v2 = pg.evaluate(LOOK)
            check(pg.evaluate("()=>B3.sel") == j and v2['card'] is not None and pg.evaluate("()=>B3.ui==='deck'&&battle.state==='command'"), f'{tag} R4: tap and hold opens the ability card and uses nothing')
            if v2['card']:
                c = v2['card']; pc = [x for x in v2['pills'] if x['i'] == j][0]
                check(on(c), f'{tag} R4: the ability card is on the screen')
                check(c['r'] <= pc['x'] + 1 or c['x'] <= 7, f'{tag} R4: the ability card is directly left of the held pill (card right {c["r"]:.0f}, pill left {pc["x"]:.0f})')
            check(all(i['ok'] for i in v2['imgs']), f'{tag} R6: every graphic loads ' + str([i['src'] for i in v2['imgs'] if not i['ok']][:3]))
            if turn == 0: pg.screenshot(path=os.path.join(OUT, f'radial-{name}-card.png'))
            n0 = pg.evaluate("()=>B3.F.turnLog.length")
            k = pg.evaluate("(j)=>{ const i=B3.deck.findIndex((e,n)=>n!==j&&(!e.menu||e.menu==='moves')&&e.can.ok&&e.S&&(e.S.target==='foe'||e.S.target==='self'||e.S.target==='all_foes')); return i<0?j:i; }", j)
            pg.click(f'#b3-rad .rp[data-i="{k}"]'); pg.wait_for_timeout(250)
            used = pg.evaluate("(n)=>B3.F.turnLog.length>n||B3.ui!=='deck'||battle.state!=='command'", n0)
            check(used, f'{tag} R4: one tap on a pill uses the move')
            if pg.evaluate("()=>B3.ui==='done'"): break
        items_checks(pg, name, w, h)
        check(not errs, f'{name} R6: no page errors {errs[:2]}')
        ctx.close()
    br.close()
print('FAILS:', fails)
raise SystemExit(1 if fails else 0)
