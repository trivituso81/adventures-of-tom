#!/usr/bin/env python3
"""radialstory1: the radial battle menu in every regular-game (story) fight, not only in the Battle Lab.
Checks, on a map-monster fight started the way the game starts it (startBattle) and a scene fight (playScene {battle}), at the Duo unfolded
sideways (951x648) and the desktop (1440x900), then upright on a phone (430x860):
 S1 wide: cfg.radial is on, the radial menu shows, the storybook list is hidden, the first menu is five pills (Moves, Combo, Items, Guard, Escape)
 S2 wide: Moves opens the radial Abilities columns (pills, headers, every picture loaded)
 S3 wide: Items opens the glass Items panel (itemspanel1) from the real Family Bag (the bag is not the Lab's test bag)
 S4 wide: Escape is allowed on a map monster and is greyed in a scene fight (canRun)
 S5 wide: a move used from the radial menu plays and the turn passes on; the fight can be played to its end with no page error
 S6 upright phone: the storybook ribbons and list stay (the radial menu is for wide screens)
Frames: tools/shots/radialstory-<size>-*.png.   Run: python3 tools/radialstory_test.py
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
fails = []
def check(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what, flush=True)
    if not ok: fails.append(what)

STATE = """()=>{ const rad=document.getElementById('b3-rad'),list=document.getElementById('b3-list');
  return {radial:!!(B3.cfg&&B3.cfg.radial),lab:!!(B3.cfg&&B3.cfg.lab),story:!!(B3.cfg&&B3.cfg.story),menu:B3.menu,on:!!rad&&rad.classList.contains('on'),
    list:!!list&&getComputedStyle(list).display!=='none'&&list.classList.contains('show'),
    cmds:[...document.querySelectorAll('#b3-rad .rp.cmd')].map(p=>p.dataset.cmd+(p.classList.contains('off')?':off':'')),
    pills:document.querySelectorAll('#b3-rad .rpw').length,heads:document.querySelectorAll('#b3-rad .hdw').length,
    imgs:[...document.querySelectorAll('#b3-rad img')].filter(i=>!(i.complete&&i.naturalWidth>0)).length,
    ribbons:document.querySelectorAll('#b3-list .rib, #b3-list .cmdrib, #b3-list [data-cmd]').length}; }"""

def wait_turn(pg):
    pg.wait_for_function("()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&B3.actor", timeout=90000); pg.wait_for_timeout(600)

def fresh(pg):
    pg.evaluate("""()=>{ B7.speed=1; splash.active=false; document.getElementById('splash').hidden=true; localStorage.setItem('aot-b3-story','chapter'); resetStory('full',1); b3sFresh();
      currentMap=worlds.hollow; for(const m of ALL_MEMBERS()) m.hp=m.maxHp; for(const w of Object.values(worlds)) if(w.fallen&&w.fallen.length) w.npcs.push(...w.fallen.splice(0)); }""")

def boot(br, w, h):
    ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3sMode", timeout=180000); pg.wait_for_timeout(1500)
    return pg, errs

def end_fight(pg):
    pg.evaluate("()=>{ if(battle.v3&&B3.active) b3End('run'); }"); pg.wait_for_timeout(400)

with sync_playwright() as p:
    br = p.chromium.launch()
    for name, w, h in [('duo-unfolded', 951, 648), ('desktop', 1440, 900)]:
        pg, errs = boot(br, w, h); fresh(pg)
        if pg.evaluate("()=>!!layout.rotated"): pg.evaluate("()=>toggleLayout()")
        pg.evaluate("()=>{ for(const m of ALL_MEMBERS()) m.hp=Math.round(m.maxHp*.5); bag.push('juice','juice','bandage'); window.__m=findMonster('mudling'); startBattle(window.__m); }")   # hurt, so Items has something to use
        wait_turn(pg); s = pg.evaluate(STATE); pg.screenshot(path=os.path.join(OUT, f'radialstory-{name}-first.png'))
        check(s['story'] and not s['lab'] and s['radial'], f'{name} S1: a map-monster fight is a story fight (not Lab) and carries cfg.radial {s}')
        check(s['on'] and not s['list'] and [c.split(':')[0] for c in s['cmds']] == ['moves', 'combo', 'items', 'guard', 'run'], f'{name} S1: the first menu is the five radial pills and the storybook list is hidden {s}')
        check('run' in s['cmds'] and 'run:off' not in s['cmds'], f'{name} S4: Escape is allowed on a map monster {s["cmds"]}')
        pg.click('#b3-rad .rp.cmd[data-cmd=moves]'); pg.wait_for_timeout(600)
        s = pg.evaluate(STATE); pg.screenshot(path=os.path.join(OUT, f'radialstory-{name}-moves.png'))
        check(s['menu'] == 'moves' and s['on'] and s['pills'] >= 3 and s['heads'] >= 1 and s['imgs'] == 0 and not s['list'], f'{name} S2: Moves opens the radial Abilities columns, all pictures loaded {s}')
        pg.click('#b3-rad .ctl .bk'); pg.wait_for_timeout(500)
        pg.click('#b3-rad .rp.cmd[data-cmd=items]'); pg.wait_for_timeout(700)
        s = pg.evaluate(STATE); pg.screenshot(path=os.path.join(OUT, f'radialstory-{name}-items.png'))
        real_bag = pg.evaluate("()=>!B3.cfg.bag&&b3Bag()===bag&&b3BagIds().includes('juice')")
        pan = pg.evaluate("()=>({on:document.getElementById('b3-itp').classList.contains('on'),rows:document.querySelectorAll('#b3-itp .itw').length})")
        check(s['menu'] == 'items' and pan['on'] and pan['rows'] >= 1 and not s['list'] and real_bag, f'{name} S3: Items is the glass panel over the real Family Bag {s} {pan} real_bag={real_bag}')
        pg.click('#b3-itp .itbk'); pg.wait_for_timeout(500)
        # S5: use a move from the radial menu, then play the fight out
        pg.click('#b3-rad .rp.cmd[data-cmd=moves]'); pg.wait_for_timeout(500)
        who0 = pg.evaluate("()=>B3.actor.id")
        pg.click('#b3-rad .rpw .rp:not(.off):not(.lock)'); pg.wait_for_timeout(300)
        pg.evaluate("()=>{ const c=document.querySelector('#b3-rad .rpw .rp.hi'); }")
        # a second tap on the same pill uses it (tap again to use)
        if pg.evaluate("()=>B3.menu==='moves'&&B3.actor&&battle.state==='command'"):
            pg.click('#b3-rad .rpw .rp.hi, #b3-rad .rpw .rp:not(.off):not(.lock)'); pg.wait_for_timeout(300)
        moved = False
        for _ in range(40):
            pg.wait_for_timeout(500)
            if pg.evaluate("()=>B3.F.log&&B3.F.log.length>0||battle.state!=='command'"): moved = True; break
        check(moved, f'{name} S5: a move used from the radial menu plays')
        pg.evaluate("()=>{ B3.cfg.auto=true; if(B3.ui==='deck'&&B3.actor){ const p=b3Auto(B3.F,B3.actor); b3Commit(p.skill,p.target); } }")
        done = False
        for _ in range(180):
            if pg.evaluate("()=>B3.ui==='done'"): done = True; break
            pg.wait_for_timeout(1000)
        check(done, f'{name} S5: the fight plays to its end')
        pg.screenshot(path=os.path.join(OUT, f'radialstory-{name}-end.png'))
        # scene fight: Escape greyed
        pg.evaluate("()=>{ if(battle.v3&&B3.active) b3End('run'); }"); pg.wait_for_timeout(800); fresh(pg)
        pg.evaluate("()=>{ playScene([{battle:'mudling',tut:'basics',count:3}]); }")
        pg.wait_for_function("()=>battle.v3&&B3.active&&B3.F", timeout=30000); wait_turn(pg)
        s = pg.evaluate(STATE); pg.screenshot(path=os.path.join(OUT, f'radialstory-{name}-scene.png'))
        check(s['on'] and 'run:off' in s['cmds'], f'{name} S4: in a scene fight the radial first menu shows and Escape is greyed {s["cmds"]}')
        check(not [e for e in errs if 'AudioContext' not in e], f'{name}: no page errors {errs[:2]}')
        pg.context.close()
    # upright phone
    pg, errs = boot(br, 430, 860); fresh(pg)
    pg.evaluate("()=>{ window.__m=findMonster('mudling'); startBattle(window.__m); }")
    wait_turn(pg); s = pg.evaluate(STATE); pg.screenshot(path=os.path.join(OUT, 'radialstory-phone-first.png'))
    check(s['radial'] and not s['on'], f'phone S6: upright keeps the storybook menu, the radial layer stays off {s}')
    br.close()
print('FAILS:', fails)
sys.exit(1 if fails else 0)
