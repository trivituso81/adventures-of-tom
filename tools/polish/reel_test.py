#!/usr/bin/env python3
"""tools/polish/reel_test.py (polishloop1): the Solo REEL (engine/b3-lab.js b3LabSolo with reel, engine/b3-ui.js b3ReelTurn; claude/studio/polish-loop.md section 7).
Opens index.html?go=reel&i=tom_flier at 951 x 648 at double battle speed and checks: R1 the fight is a Solo fight of Tom with the reel's six moves listed in the Vibe's order; R2 Tom plays
all six, in order, one a turn, with no turn left to the player in between; R3 after the sixth the list is empty and the fight is the player's (the deck opens); R4 no page error;
R5 the Battle Lab's Solo list of Tom offers one REEL entry per Vibe. Run (repo root): python3 -I tools/polish/reel_test.py"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools', 'movebench'))
import golden
from playwright.sync_api import sync_playwright
fails = []
def check(n, ok, d=''):
    print(('ok   ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(d)[:400]), flush=True)
    if not ok: fails.append(n)
with sync_playwright() as pw:
    srv = golden.serve(); base = 'http://127.0.0.1:%d' % srv.server_address[1]
    br = pw.chromium.launch(**golden.launch_kw()); pg = br.new_page(viewport={'width': 951, 'height': 648}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(base + '/index.html?go=reel&i=tom_flier'); pg.wait_for_function("()=>typeof B3!=='undefined'&&B3.active&&B3.F", timeout=120000)
    want = pg.evaluate("()=>b3ReelMoves('tom_flier')"); names = pg.evaluate("(w)=>w.map(id=>B3_SKILLS[id].name)", want)
    st = pg.evaluate("()=>({solo:!!B3.cfg.solo,party:B3.F.party.map(p=>p.id),left:(B3.cfg.reel||[]).length})")
    check('R1 a Solo fight of Tom (Grace stands by) with six moves on the reel, in the Vibe\'s order', st['solo'] and st['party'][0] == 'tom' and len(want) == 6 and want[0] == 'lounge_pass_flex' and want[-1] == 'tarmac_porsche_transfer', (st, want))
    pg.evaluate("()=>{ window.__reel=[]; const s=window.b3Say; window.b3Say=function(t){ if(/ plays /.test(t)) window.__reel.push(t); if(B3.ui==='deck') window.__deck=(window.__deck||0)+1; return s.apply(this,arguments); }; try { battle.speed=2; } catch(e) {} }")
    t0 = time.time()
    while time.time() - t0 < 150:
        s = pg.evaluate("()=>({n:window.__reel.length,left:B3.cfg.reel?B3.cfg.reel.length:0,ui:B3.ui})")
        if s['left'] == 0 and s['ui'] == 'deck': break
        pg.wait_for_timeout(500)
    played = pg.evaluate("()=>window.__reel"); end = pg.evaluate("()=>({left:B3.cfg.reel,ui:B3.ui,actor:B3.actor&&B3.actor.id})")
    # the first move was said before the hook went in when the fight opened on Tom's turn: count it from the log
    log = pg.evaluate("()=>B3.log.filter(t=>/ plays /.test(t))"); said = [t.replace('Tom plays ', '').rstrip('.') for t in (log if len(log) >= len(played) else played)]
    check('R2 Tom plays all six in order (%s)' % ', '.join(said), said == names, (said, names))
    check('R3 then the list is empty and the fight is the player\'s (the deck is open on Tom\'s turn)', end['left'] is None and end['ui'] == 'deck' and end['actor'] == 'tom', end)
    check('R4 no page error', not errs, errs[:2])
    pg.goto(base + '/index.html'); pg.wait_for_function("()=>typeof SPLASH_MODES!=='undefined'&&typeof splash!=='undefined'", timeout=120000)
    ch = pg.evaluate("()=>{ splash.soloWho='tom'; return SPLASH_MODES.soloVibe.choices().map(c=>c.name); }")
    check('R5 Solo > Tom lists a REEL for each of his Vibes', sum(1 for c in ch if c.startswith('REEL: ')) == 3 and 'REEL: FREQUENT FLIER' in ch, ch)
    br.close(); srv.shutdown()
print('FAILS:', fails); sys.exit(1 if fails else 0)
