#!/usr/bin/env python3
"""doubleteam1: the Double Team screen of the radial menu (engine/b3-radial-dt.js, b3-radial-dt.css; card c-doubleteam1, Tom 2026-12-05). Checks, at the Duo unfolded
size (951 x 648) and the desktop size (1440 x 900), in Battle Lab fights opened with cfg.radial:
 D1 the first menu's Double Team pill opens ONE column (a pair header and exactly two tiles, no extra window, no storybook list); the cursor opens on Double Team,
    whatever the gauge says; every part is on the screen and nothing overlaps the acting member
 D2 availability follows the stored gauge (not rounded): below 50 neither tile, 50 to 99 only Double Team, 100 both; a tile that cannot be used shows ONE short reason
    and is still tappable; with no family member next, one shared line and no per-tile reason
 D3 the names: Double Team / Super Double Team on the pill, the tiles, the gauge and the chips; the words Combo, Tag Team and Family Ruckus are on no screen of the fight
 D4 the pair header: both portraits (acting member first), both names, the Bond stars and the pair's Bond title; a tap on it does nothing
 D5 a tile has the two real damage flavors in order (half 1 the Set-Up partner's), a cost "50%" or "100%" with "Charge", never Pep
 D6 one tap on a usable tile uses the move; one tap on an unusable tile spends nothing and opens its card; tap and hold opens the card left of the tile and uses nothing
 D7 the card holds the sections Always, Only sometimes, Limits and use, and Bond rank, and fits without scrolling
 D8 Back returns to the first menu with Double Team still selected and the gauge unchanged; the keys' details action shows the card
 D9 every one of the 45 pairs at Bond I, II and III, in both orders: the pair name, the Bond title, the tile words and the card all fit (no clipped title, no sideways overflow)
 D10 a gain across 50 or 100 queues that tile's flash; nothing is saved
Writes tools/shots/doubleteam-<size>-<what>.png.  Run: python3 tools/doubleteam_test.py   (D9 alone is slow: DT_QUICK=1 skips it, DT_ONLY9=1 runs only it)
"""
import threading, http.server, socketserver, functools, os, sys, itertools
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

BOOT = "()=>{ b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; if(layout.rotated) toggleLayout(); b3Lab(0,Object.assign({seed:7,radial:true},window.__opt||{})); }"
def start(pg, opt=None):
    pg.evaluate("o=>{ window.__opt=o||{}; }", opt)
    pg.evaluate(BOOT)
    pg.wait_for_function("()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&B3.actor", timeout=90000); pg.wait_for_timeout(450)
def gauge(pg, g):
    pg.evaluate("g=>{ B3.F.ruckus=g; if(B3.view) B3.view.ruckus=g; b3Render(); }", g); pg.wait_for_timeout(250)
def open_dt(pg):
    pg.evaluate("()=>{ B3.keys=false; if(B3.menu!=='cmd') b3CmdBack(); b3CmdPick('combo'); }"); pg.wait_for_timeout(600)

STATE = """()=>{
  const R=e=>{ const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,r:r.right,b:r.bottom}; };
  const rad=document.getElementById('b3-rad'),bar=document.getElementById('b3-bar').getBoundingClientRect(),fa=b3StoryFamBoxes(B3SB.g)[B3.actor.key],z=B3SB.g.z||1;
  const tiles=[...document.querySelectorAll('#b3-rad .rp.dt')].map(t=>({k:t.dataset.dt,i:Number(t.dataset.i),off:t.classList.contains('off'),hi:t.classList.contains('hi'),r:R(t),
    name:t.querySelector('.nm b').textContent,sc:t.querySelector('.dsc').textContent,ef:(t.querySelector('.ef')||{}).textContent||'',why:(t.querySelector('.why')||{}).textContent||'',
    cost:t.querySelector('.cp b').textContent,unit:t.querySelector('.cp i').textContent,fx:[...t.querySelectorAll('.wl img.cr')].map(i=>i.getAttribute('src').replace(/.*fx-|\\.webp.*/g,'')),
    clip:[...t.querySelectorAll('.nm b,.dsc,.why,.cp b,.cp i')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.className+':'+e.textContent),
    efClip:t.querySelector('.ef')?t.querySelector('.ef').scrollHeight>t.querySelector('.ef').clientHeight+3:false}));
  const hd=document.querySelector('#b3-rad .hd.pair'),hn=hd&&hd.querySelector('.hn'),ti=hd&&hd.querySelector('.hsx i');
  const card=document.querySelector('#b3-rad .rcw');
  return {menu:B3.menu,on:rad.classList.contains('on'),dtm:rad.classList.contains('dtm'),listShown:getComputedStyle(document.getElementById('b3-list')).display!=='none',
    tiles,heads:document.querySelectorAll('#b3-rad .hdw').length,
    head:hd?{r:R(hd),pf:hd.querySelectorAll('.pf img').length,names:hn.textContent,hnClip:hn.scrollWidth>hn.clientWidth+1,title:ti?ti.textContent:'',tiClip:ti?ti.scrollWidth>ti.clientWidth+1:false,
      stars:hd.querySelectorAll('.st img[src*=star-on]').length,aria:(hd.querySelector('.hsx')||{}).getAttribute&&hd.querySelector('.hsx').getAttribute('aria-label'),strip:R(hd.querySelector('.hsx'))}:null,
    shared:(document.querySelector('#b3-rad .dtn')||{}).textContent||'',card:card?{r:R(card),sh:card.scrollHeight,ch:card.clientHeight,hs:[...card.querySelectorAll('.cs h4')].map(h=>h.textContent),
      sw:card.scrollWidth>card.clientWidth+1,txt:card.innerText}:null,
    back:document.querySelector('#b3-rad .ctl .bk')?R(document.querySelector('#b3-rad .ctl .bk')):null,
    act:{x:bar.left+fa.x*z,y:bar.top+fa.y*z,r:bar.left+(fa.x+fa.w)*z,b:bar.top+(fa.y+fa.h)*z},W:innerWidth,H:innerHeight,sel:B3.sel,selk:B3.deck[B3.sel]&&B3.deck[B3.sel].ruckus||null,
    ruck:B3.F.ruckus,cmdSel:B3.cmdSel,actor:B3.actor.id,z:z,
    gz:document.getElementById('b3-combo').className,gtext:document.getElementById('b3-combo').innerText,ribbon:(document.querySelector('#b3-combo .cpl b')||{}).textContent||'',
    ribClip:(()=>{ const b=document.querySelector('#b3-combo .cpl b'),m=document.querySelector('#b3-combo .cmd'); if(!b||!m) return false; return b.getBoundingClientRect().right>m.getBoundingClientRect().left-2; })(),
    chips:[...document.querySelectorAll('#b3-combo .cchip .cv')].map(e=>e.textContent),
    imgs:[...document.querySelectorAll('#b3-rad img')].filter(i=>!(i.complete&&i.naturalWidth>0)).map(i=>i.getAttribute('src')),
    text:document.getElementById('b3-bar').innerText+' '+document.getElementById('b3-combo').innerText};
}"""
# who acts and who is next: the waits decide the turn bar (engine/b3-timeline.js), so a test sets them; [a, b, monsterNext]
ORDER = """([a,b,mon])=>{ const F=B3.F,mu=F.party.find(x=>x.id===a)||B3.actor,mv=mon?F.foes.find(f=>b3Alive(f)):F.party.find(x=>x.id===b);
  for(const x of F.party.concat(F.foes)) x.wait=100+x.slot; mu.wait=0; mv.wait=1; B3.actor=mu; b3DeckRefresh(); }"""
def S(pg): return pg.evaluate(STATE)
def overlap(a, b, pad=1): return a['x'] + pad < b['r'] and b['x'] + pad < a['r'] and a['y'] + pad < b['b'] and b['y'] + pad < a['b']
def on(r, s): return r['x'] >= -1 and r['y'] >= -1 and r['r'] <= s['W'] + 1 and r['b'] <= s['H'] + 1

with sync_playwright() as p:
    br = p.chromium.launch()
    for name, w, h in ([] if os.environ.get('DT_ONLY9') else SIZES):
        ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
        start(pg, {'bondRank': 3})
        # ---- D1 / D2 / D3 / D4 / D5: gauge 60 (Double Team only)
        pg.evaluate("()=>{ B3.keys=false; b3Render(); }"); pg.wait_for_timeout(200)
        pill = pg.evaluate("()=>(document.querySelector('#b3-rad .rp.cmd.k-combo .nm b')||{}).textContent")
        check(pill == 'Double Team', f'{name} D3: the first menu\'s pill reads "Double Team" ({pill})')
        gauge(pg, 60); open_dt(pg); s = S(pg); tag = f'{name} gauge 60 ({s["actor"]})'
        pg.screenshot(path=os.path.join(OUT, f'doubleteam-{name}-50.png'))
        check(s['menu'] == 'combo' and s['on'] and s['dtm'] and not s['listShown'], f'{tag} D1: the screen is the radial column, the storybook list is hidden')
        check(s['heads'] == 1 and len(s['tiles']) == 2 and [t['k'] for t in s['tiles']] == ['double', 'full'] and not s['card'], f'{tag} D1: one pair header and exactly two tiles, no card or extra window')
        check(s['selk'] == 'double' and s['tiles'][0]['hi'], f'{tag} D1: the cursor opens on Double Team')
        T = s['tiles']
        check(all(on(t['r'], s) for t in T) and on(s['head']['r'], s) and not any(overlap(t['r'], s['act'], 3) for t in T), f'{tag} D1: tiles and header on the screen, none covers {s["actor"]}')
        check(not overlap(T[0]['r'], T[1]['r'], 0) and 0 < (T[1]['r']['y'] - T[0]['r']['b']) / s['z'] <= 10 and T[0]['r']['h'] / s['z'] < 90, f'{tag} D1: the two tiles are close together and compact ({T[0]["r"]["h"] / s["z"]:.0f} design px each, {(T[1]["r"]["y"] - T[0]["r"]["b"]) / s["z"]:.0f} apart)')
        check(not T[0]['off'] and T[1]['off'] and T[1]['why'] == 'Not enough Charge' and T[0]['why'] == '', f'{tag} D2: 60% gives Double Team only; Super shows one reason ({T[1]["why"]})')
        check(T[0]['name'] == 'Double Team' and T[1]['name'] == 'Super Double Team' and T[0]['cost'] == '50%' and T[1]['cost'] == '100%' and T[0]['unit'] == 'Charge' == T[1]['unit'], f'{tag} D3/D5: names and costs {T[0]["name"]}/{T[0]["cost"]} {T[1]["name"]}/{T[1]["cost"]} Charge')
        check(not any(t['clip'] for t in T), f'{tag} D9: no word of a tile is clipped {[t["clip"] for t in T]}')
        hd = s['head']
        check(hd['pf'] == 2 and '+' in hd['names'] and hd['stars'] == 3 and hd['title'] and not hd['tiClip'] and not hd['hnClip'], f'{tag} D4: two portraits, both names ({hd["names"]}), 3 filled stars, the Bond title ({hd["title"]})')
        check(hd['aria'] == 'Bond III: ' + hd['title'], f'{tag} D4: the header says its Bond rank and title to a screen reader ({hd["aria"]})')
        check(all(len(t['fx']) == 2 for t in T) and T[0]['fx'] == T[1]['fx'], f'{tag} D5: each tile shows the two damage flavors in order {T[0]["fx"]}')
        check(not s['imgs'], f'{tag} D5: every graphic of the screen loaded {s["imgs"]}')
        check('double team' in s['gtext'].lower() and 'combo' not in s['gtext'].lower(), f'{tag} D3: the shared gauge speaks of Double Team and never Combo ({s["gtext"][:40]!r})')
        bad = [x for x in s['text'].replace('\n', ' ').split('  ') if False]
        for word in ['Combo ', 'Tag Team', 'Family Ruckus', 'Tag-Team']:
            check(word.lower() not in (s['text'] + ' ').lower().replace('combined', ''), f'{tag} D3: "{word.strip()}" is on no part of this screen')
        # unrounded gauge: 49.6 is below 50
        gauge(pg, 49.6); s = S(pg); check(all(t['off'] for t in s['tiles']) and all(t['why'] == 'Not enough Charge' for t in s['tiles']), f'{tag} D2: 49.6% (not rounded) gives neither tile, each with its reason')
        gauge(pg, 0); s = S(pg); check(len(s['tiles']) == 2 and s['selk'] == 'double' and all(t['off'] for t in s['tiles']), f'{tag} D2: at 0% both tiles still show and the cursor stays on Double Team')
        gauge(pg, 100); s = S(pg); T = s['tiles']
        check(not T[0]['off'] and not T[1]['off'] and T[1]['ef'].startswith('Aura') and T[0]['ef'].startswith('Rider'), f'{tag} D2: 100% gives both tiles ({T[0]["ef"][:40]} / {T[1]["ef"][:40]})')
        pg.screenshot(path=os.path.join(OUT, f'doubleteam-{name}-100.png'))
        # ---- D6: tap and hold opens the card, uses nothing
        t0 = T[1]['r']; hit0 = S(pg)['ruck']
        pg.mouse.move(t0['x'] + t0['w'] / 2, t0['y'] + t0['h'] / 2); pg.mouse.down(); pg.wait_for_timeout(650); pg.mouse.up(); pg.wait_for_timeout(500)
        s = S(pg); c = s['card']
        check(c is not None and s['selk'] == 'full' and s['ruck'] == hit0 and pg.evaluate("()=>B3.ui==='deck'&&battle.state==='command'"), f'{tag} D6: tap and hold opens the card and uses nothing')
        if c:
            t1 = [t for t in s['tiles'] if t['k'] == 'full'][0]['r']
            check(c['r']['r'] <= t1['x'] + 1 and on(c['r'], s), f'{tag} D6: the card is left of the tile and on the screen')
            check(c['hs'] == ['Always', 'Only sometimes', 'Limits and use', 'Bond rank'] and c['sh'] <= c['ch'] + 4 and not c['sw'], f'{tag} D7: the card has its four sections and fits without scrolling ({c["sh"]} of {c["ch"]}, {c["hs"]})')
            for word in ['Combined Attack', 'Composure', 'Pep refunds', 'Priming', 'Bond III']:
                check(word in c['txt'], f'{tag} D7: the card says "{word}"')
            check('Pep' in c['txt'] and 'Charge' in c['txt'] and 'Combo' not in c['txt'].replace('Combined', ''), f'{tag} D7: the card names Pep and Charge, never Combo')
        pg.screenshot(path=os.path.join(OUT, f'doubleteam-{name}-hold.png'))
        # ---- D8: Back returns to the first menu with Double Team selected, gauge unchanged
        pg.mouse.move(5, 5); pg.evaluate("()=>{ B3RAD.peek=null; }")
        pg.click('#b3-rad .ctl .bk'); pg.wait_for_timeout(500); s2 = S(pg) if False else None
        st = pg.evaluate("()=>({menu:B3.menu,ruck:B3.F.ruckus,cmdSel:B3.cmdSel,cmds:[...document.querySelectorAll('#b3-rad .rp.cmd')].map(e=>e.dataset.cmd)})")
        check(st['menu'] == 'cmd' and st['ruck'] == 100 and st['cmdSel'] == 1 and st['cmds'][1] == 'combo', f'{name} D8: Back returns to the first menu with Double Team selected, the gauge still 100% ({st})')
        pg.screenshot(path=os.path.join(OUT, f'doubleteam-{name}-back.png'))
        # keys: details action shows the card; arrows stay inside the two tiles
        open_dt(pg); pg.evaluate("()=>{ B3.keys=true; b3Render(); }"); pg.wait_for_timeout(300)
        pg.evaluate("()=>b3IKey()"); pg.wait_for_timeout(400); s = S(pg)
        check(s['card'] is not None and s['selk'] == 'double', f'{tag} D8: the keys\' details action shows the card of the highlighted tile')
        pg.evaluate("()=>b3Dir('down')"); pg.wait_for_timeout(300); s = S(pg)
        check(s['selk'] == 'full', f'{tag} D8: the down key moves to Super Double Team')
        pg.evaluate("()=>b3Back()"); pg.wait_for_timeout(300)
        check(pg.evaluate("()=>B3.menu") == 'cmd', f'{name} D8: the Back key returns to the first menu')
        # ---- D6: a tap on an unusable tile spends nothing and shows its card; a tap on a usable one uses the move
        gauge(pg, 60); open_dt(pg); s = S(pg)
        pg.evaluate("()=>{ window.__cm=[]; const o=window.b3Commit; window.__o=o; window.b3Commit=function(a,b){ window.__cm.push(a); return true; }; }")
        t1 = s['tiles'][1]['r']; pg.mouse.click(t1['x'] + t1['w'] / 2, t1['y'] + t1['h'] / 2); pg.wait_for_timeout(450); s = S(pg)
        check(pg.evaluate("()=>window.__cm.length") == 0 and s['card'] is not None and s['ruck'] == 60, f'{tag} D6: a tap on Super at 60% spends nothing and opens its card')
        check(s['card'] and 'Not enough Charge' in s['card']['txt'], f'{tag} D6: that card says why (not enough Charge)')
        t0 = [t for t in s['tiles'] if t['k'] == 'double'][0]['r']; pg.evaluate("()=>{ B3RAD.peek=null; b3Render(); }"); pg.wait_for_timeout(200)
        pg.mouse.click(t0['x'] + t0['w'] / 2, t0['y'] + t0['h'] / 2); pg.wait_for_timeout(450)
        cm = pg.evaluate("()=>window.__cm"); check(cm == ['ruckus:double'], f'{tag} D6: one tap on Double Team uses it ({cm})')
        pg.evaluate("()=>{ window.b3Commit=window.__o; }")
        # no family partner next: one shared line, no per-tile reason
        start(pg, {'bondRank': 2}); gauge(pg, 100)
        pg.evaluate(ORDER, [None, None, True])
        open_dt(pg); s = S(pg)
        check(s['shared'].startswith('Needs a family member') and all(t['off'] and t['why'] == '' for t in s['tiles']) and s['head']['names'] and '+' not in s['head']['names'], f'{tag} D2: a monster next gives one shared line and no per-tile reason ({s["shared"]!r})')
        pg.screenshot(path=os.path.join(OUT, f'doubleteam-{name}-nopartner.png'))
        # ---- D10: the tile flash
        start(pg, {'bondRank': 1}); gauge(pg, 40)
        pg.evaluate("()=>{ b3dtCross(40,55); }"); pg.wait_for_timeout(120)
        fl = pg.evaluate("()=>Object.keys(B3DT.pend)")
        check(fl == ['double'], f'{name} D10: a gain over 50 queues the Double Team tile flash ({fl})')
        pg.evaluate("()=>{ b3dtCross(60,70); b3dtCross(99,100); }"); pg.wait_for_timeout(50)
        check(pg.evaluate("()=>Object.keys(B3DT.pend)") == ['double', 'full'] or pg.evaluate("()=>Object.keys(B3DT.pend).includes('full')"), f'{name} D10: a gain over 100 queues the Super tile')
        pg.evaluate("()=>{ B3DT.pend={}; }")
        saved = pg.evaluate("()=>JSON.stringify(Object.keys(localStorage).filter(k=>/dt|double/i.test(k)))")
        check(saved == '[]', f'{name} D10: nothing about the flash is saved ({saved})')
        # a storybook (non-radial) fight keeps the storybook Combo list and its own gauge
        pg.evaluate("()=>{ b3LabReset(); b3Lab(0,{seed:7}); }"); pg.wait_for_function("()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&B3.actor", timeout=90000); pg.wait_for_timeout(400)
        gauge(pg, 60); pg.evaluate("()=>b3CmdPick('combo')"); pg.wait_for_timeout(400)
        sb = pg.evaluate("()=>({menu:B3.menu,rad:document.getElementById('b3-rad')?document.getElementById('b3-rad').classList.contains('on'):false,list:getComputedStyle(document.getElementById('b3-list')).display!=='none'})")
        check(sb['menu'] == 'combo' and not sb['rad'] and sb['list'] , f'{name} D1: a fight without cfg.radial keeps the storybook Combo list ({sb})')
        check(not errs, f'{name}: no page errors {errs[:3]}')
        ctx.close()

    # ---- D9: every pair, every Bond rank, both orders (the Duo unfolded size, the tightest)
    if not os.environ.get('DT_QUICK'):
        errs = []
        def fresh_page():
            c = br.new_context(viewport={'width': 951, 'height': 648}, device_scale_factor=1); q = c.new_page()
            q.on('pageerror', lambda e: errs.append(str(e)))
            q.goto(f'http://127.0.0.1:{PORT}/index.html'); q.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
            return c, q
        ctx, pg = fresh_page()
        ids = pg.evaluate("()=>[...new Set(B3_BONDS.flatMap(b=>[b.a,b.b]))]")
        pairs = list(itertools.combinations(ids, 2)); bad = []; worst = {'title': '', 'names': '', 'ef': ''}; cardscroll = []; n = 0
        for pi, (a, b) in enumerate(pairs):
            if pi and pi % 4 == 0: ctx.close(); ctx, pg = fresh_page()   # a long run of fights in one page runs the browser out of memory
            others = [i for i in ids if i not in (a, b)][:2]
            start(pg, {'party': [a, b] + others, 'bondRank': 3}); gauge(pg, 100)
            for u, v in ((a, b), (b, a)):
                for rank in (1, 2, 3):
                    pg.evaluate("r=>{ B3.F.cfg.bondRank=r; }", rank); pg.evaluate(ORDER, [u, v, False]); pg.evaluate("()=>{ B3.menu='cmd'; B3.sel=-1; b3CmdPick('combo'); }")
                    pg.wait_for_timeout(120)
                    pg.evaluate("()=>{ const i=B3.deck.findIndex(x=>x.ruckus==='full'); B3RAD.peek=i; b3Select(i); }"); pg.wait_for_timeout(120)
                    s = S(pg); n += 1; why = []
                    hd = s['head']
                    if not hd or hd['tiClip'] or hd['hnClip'] or hd['stars'] != rank: why.append(f'header {hd and (hd["names"], hd["title"], hd["tiClip"], hd["hnClip"], hd["stars"])}')
                    if hd and hd['strip']['r'] > s['tiles'][0]['r']['r'] + 30: why.append('title strip passes the tile edge')
                    for t in s['tiles']:
                        if t['clip']: why.append(f'{t["k"]} words {t["clip"]}')
                        if not on(t['r'], s): why.append(f'{t["k"]} off screen')
                    if s['ribClip']: why.append('ribbon hidden')
                    c = s['card']
                    if not c or c['sw']: why.append('card missing or wide')
                    elif c['sh'] > c['ch'] + 4: cardscroll.append(f'{u}+{v} R{rank} +{c["sh"]-c["ch"]}px')
                    if hd and len(hd['title']) > len(worst['title']): worst['title'] = hd['title']
                    if hd and len(hd['names']) > len(worst['names']): worst['names'] = hd['names']
                    if why: bad.append(f'{u}+{v} R{rank}: ' + '; '.join(why))
        check(not bad, f'D9: {n} pair views (45 pairs x 2 orders x 3 Bond ranks) all fit {bad[:4]}')
        check(not cardscroll, f'D9: every card fits without scrolling at 951 x 648 ({len(cardscroll)} scroll: {cardscroll[:5]})')
        print('     biggest card overflow:', sorted(cardscroll, key=lambda x: -int(x.rsplit('+',1)[1][:-2]))[:6])
        print('     longest title:', worst['title'], '| longest names:', worst['names'])
        check(not errs, f'D9: no page errors {errs[:3]}')
        ctx.close()
    br.close()
print('\nFAILED: ' + str(len(fails)) if fails else '\ndoubleteam: ALL PASS')
sys.exit(1 if fails else 0)
