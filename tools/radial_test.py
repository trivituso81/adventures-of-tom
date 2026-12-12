#!/usr/bin/env python3
"""radialmenu1: the radial ability menu (engine/b3-radial.js, b3-radial.css). Checks, at the Duo unfolded size and the desktop size, in Battle Lab fights opened
for three turns each:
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
 R11 (itemspanel1) Items opens the glass panel (tools/itemspanel_test.py has its checks; radialitems1's R11 to R19 are gone); R20 the first menu's Combo ribbon reads Double Team and opens its screen
 R5 (oldlist1) every fight on a wide screen has the radial menu, and a free Skill's turn is radial too: no storybook list, no Back, no locks, every tile Free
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

def wait_cmd(pg):
    pg.wait_for_function("()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&B3.actor", timeout=90000); pg.wait_for_timeout(450)

def items_checks(pg, name, w, h):
    # itemspanel1 (Tom 2026-12-07): the radial Items screen (R11 to R19) was replaced by the Items panel; its checks are in tools/itemspanel_test.py.
    # What stays here: the first menu's ribbon names (R20) and the Double Team screen opening from it.
    pg.evaluate("()=>b3LabReset()"); pg.evaluate("()=>{ b3Lab(0,{seed:7}); }"); wait_cmd(pg)
    nm = pg.evaluate("()=>[...document.querySelectorAll('#b3-rad .rp.cmd .nm b')].map(e=>e.textContent)")
    check(nm == ['Abilities', 'Double Team', 'Items', 'Guard', 'Escape'], f'{name} R20: the first menu reads Abilities, Double Team, Items, Guard, Escape {nm}')
    pg.evaluate("()=>{ B3.F.ruckus=100; b3Render(); }"); pg.wait_for_timeout(200)
    pg.evaluate("()=>b3CmdPick('combo')"); pg.wait_for_timeout(350)
    c = pg.evaluate("()=>({menu:B3.menu,rad:document.getElementById('b3-rad').className,list:getComputedStyle(document.getElementById('b3-list')).display!=='none'})")
    check(c['menu'] == 'combo' and 'on' in c['rad'].split() and 'dtm' in c['rad'].split() and not c['list'], f'{name} R20: Double Team opens its radial screen and the storybook list stays hidden {c}')
    pg.evaluate("()=>{ B3.menu='cmd'; b3Render(); b3CmdPick('items'); }"); pg.wait_for_timeout(500)
    check(pg.evaluate("()=>B3.menu==='items'&&document.getElementById('b3-itp').classList.contains('on')&&!document.querySelector('#b3-rad .rp')"), f'{name} R11: Items opens the glass panel, not the radial columns (itemspanel1)')



with sync_playwright() as p:
    br = p.chromium.launch()
    for name, w, h in SIZES:
        ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
        # R5 first (oldlist1): any fight on a wide screen is radial, and a free Skill's turn too
        pg.evaluate("()=>{ b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; if(layout.rotated) toggleLayout(); b3Lab(0,{seed:7}); }")
        wait_turn(pg)
        c = pg.evaluate("()=>({menu:B3.menu,on:document.getElementById('b3-rad').classList.contains('on'),list:getComputedStyle(document.getElementById('b3-list')).display!=='none'})")
        check(c['on'] and not c['list'], f'{name} R5: a fight on a wide screen shows the radial menu, never the storybook list {c}')
        pg.evaluate("()=>{ window.__LE.b3Set({free:{maxPep:6,free:true}}); b3OpenDeck(); }"); pg.wait_for_timeout(300)
        fr = pg.evaluate("""()=>({menu:B3.menu,list:getComputedStyle(document.getElementById('b3-list')).display!=='none',on:document.getElementById('b3-rad').classList.contains('on'),
          tiles:[...document.querySelectorAll('#b3-rad .rp[data-i]')].map(p=>p.querySelector('.cp b').textContent),locks:document.querySelectorAll('#b3-rad .rp.lock').length,
          back:!!document.querySelector('#b3-rad .bk')})""")
        check(fr['menu'] == 'moves' and fr['on'] and not fr['list'] and fr['tiles'] and all(t == 'Free' for t in fr['tiles']) and not fr['locks'] and not fr['back'],
              f'{name} R5: a free Skill\'s turn is the radial menu with only Free tiles, no locks and no Back {fr}')
        pg.screenshot(path=os.path.join(OUT, f'radial-{name}-free.png'))
        pg.evaluate("()=>{ window.__LE.b3Set({free:false}); b3LabReset(); b3Lab(0,{seed:7}); }")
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
