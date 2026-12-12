#!/usr/bin/env python3
"""tools/polish/reel_test.py (polishloop1): the Solo REEL (engine/b3-lab.js b3LabSolo with reel, engine/b3-ui.js b3ReelTurn; claude/studio/polish-loop.md section 7).
Opens index.html?go=reel&i=tom_flier at 951 x 648 at double battle speed and checks: R1 the fight is a Solo fight of Tom with the reel's six moves listed in the Vibe's order; R2 Tom plays
all six, in order, one a turn, with no turn left to the player in between; R3 after the sixth the list is empty and the fight is the player's (the deck opens); R4 no page error;
R5 the Battle Lab's Solo list of Tom offers one REEL entry per Vibe.
reellink1 (card c-reellink1, Tom 2026-12-11): battle-lab.html?reel=... plays a whole review reel from ONE link (the links tools/studio/fal_dispatch.py prints): R6 a standard kit's link opens the
person's Vibe in a Solo fight, shows its standard states one after another (the Tier 0 dodge and guard lowering too with &tier0=1), then plays its moves; R7 a kit of three Vibes queues the other two and goes on to
the next in a fight of its own; R8 a batch link plays exactly the moves it names, grouped by the Vibe they belong to; R9 a link the game cannot read falls back to the per-Vibe reel; R10 no page error.
Run (repo root): python3 -I tools/polish/reel_test.py"""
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
    # ---- reellink1
    live = "()=>typeof B3!=='undefined'&&B3.active&&B3.F&&B3.F.party&&B3.F.party.length>0"
    pg.goto(base + '/battle-lab.html?reel=std_deedee&vibes=deedee_nurse&tier0=1'); pg.wait_for_function(live, timeout=120000)
    st = pg.evaluate("()=>({url:location.pathname+location.search,solo:!!B3.cfg.solo,who:B3.F.party[0].id,vibe:B3.F.party[0].vibe,review:B3T0S.review,queue:(splash.reelQueue||[]).length,name:splash.reelName})")
    check('R6 battle-lab.html?reel=std_deedee&vibes=deedee_nurse&tier0=1 goes straight to a Solo fight of Deedee in that Vibe, review switch on, nothing queued', st['solo'] and st['who'] == 'deedee' and st['vibe'] == 'deedee_nurse' and st['review'] is True and st['queue'] == 0 and st['name'] == 'std_deedee', st)
    t0 = time.time(); seen = {}
    while time.time() - t0 < 90:
        seen = pg.evaluate("()=>({drawn:Object.assign({},B3T0S.drawn),log:B3.log.slice(-40),plays:B3.log.filter(t=>/ plays /.test(t)).length,ui:B3.ui})")
        if seen['plays'] >= 1 and seen['drawn'].get('dodge', 0) > 0: break
        pg.wait_for_timeout(700)
    import re as _re; said = [t for t in seen.get('log', []) if _re.fullmatch(r'Deedee: [a-z ]+\.', t)]   # the eight state names; her own spoken move line (Deedee: "..." <move>.) is not one of them
    check('R6 the reel first shows the standard states, each named (guard, hit, dodge, give, cast, knocked out, victory, level up)', [t.replace('Deedee: ', '').rstrip('.') for t in said] == ['guard', 'hit', 'dodge', 'give', 'cast', 'knocked out', 'victory', 'level up'], said)
    check('R6 with &tier0=1 the Tier 0 dodge picture was drawn during it and no other Tier 0 picture (tier0fix1: the hit, the knock-out and the level up are her videos), and then she plays her first move', sorted(k for k, v in seen['drawn'].items() if v > 0) == ['dodge'] and seen['plays'] >= 1, seen.get('drawn'))
    pg.goto(base + '/battle-lab.html?reel=std_deedee'); pg.wait_for_function(live, timeout=120000)
    plan = pg.evaluate("()=>b3ReelPlan('std_deedee',{}).map(s=>[s.id,s.vibe,s.std,s.moves.length])"); st = pg.evaluate("()=>({vibe:B3.F.party[0].vibe,queue:(splash.reelQueue||[]).map(s=>s.vibe),more:!!B3.cfg.reelMore,review:B3T0S.review})")
    check('R7 a kit link with no Vibes named takes all three of the person\'s Vibes: the first is on, the other two are queued, the review switch is off', len(plan) == 3 and all(x[0] == 'deedee' and x[2] and x[3] >= 1 for x in plan) and st['vibe'] == plan[0][1]
          and st['queue'] == [plan[1][1], plan[2][1]] and st['more'] and st['review'] is False, (plan, st))
    pg.evaluate("()=>{ window.__next=b3LabReelNext(); }"); pg.wait_for_function("([v])=>typeof B3!=='undefined'&&B3.active&&B3.F&&B3.F.party[0]&&B3.F.party[0].vibe===v", arg=[plan[1][1]], timeout=60000)
    st = pg.evaluate("()=>({next:window.__next,vibe:B3.F.party[0].vibe,queue:(splash.reelQueue||[]).map(s=>s.vibe),solo:!!B3.cfg.solo})")
    check('R7 when a Vibe\'s reel is over the next Vibe starts in a fight of its own; one is left in the queue', st['next'] is True and st['vibe'] == plan[1][1] and st['queue'] == [plan[2][1]] and st['solo'], st)
    mv = pg.evaluate("()=>[b3ReelMoves('tom_flier')[0],b3ReelMoves('tom_flier')[1],b3ReelMoves('tom_baker')[0]]")
    pg.goto(base + '/battle-lab.html?reel=batch_gg1&moves=' + ','.join(mv) + ',no_such_move'); pg.wait_for_function(live, timeout=120000); pg.wait_for_timeout(600)
    st = pg.evaluate("([m])=>({plan:b3ReelPlan('batch_gg1',{moves:m.join(',')+',no_such_move'}).map(s=>[s.id,s.vibe,s.std,s.moves]),who:B3.F.party[0].id,vibe:B3.F.party[0].vibe,left:(B3.cfg.reel||[]).slice(),std:!!B3.cfg.reelStd,queue:(splash.reelQueue||[]).map(s=>[s.vibe,s.moves]),log:B3.log.filter(t=>/ plays /.test(t))})", [mv])
    check('R8 a batch link plays exactly the moves it names, grouped by their Vibe: two of Frequent Flier now, one of Star Baker queued; a name the game does not know is dropped; no standard-states show',
          st['plan'] == [['tom', 'tom_flier', False, mv[:2]], ['tom', 'tom_baker', False, [mv[2]]]] and st['who'] == 'tom' and st['vibe'] == 'tom_flier' and len(st['left']) + len(st['log']) == 2 and not st['std'] and st['queue'] == [['tom_baker', [mv[2]]]], st)
    pg.goto(base + '/index.html?go=reel&i=tom_flier&reel=nonsense'); pg.wait_for_function(live, timeout=120000)
    st = pg.evaluate("()=>({vibe:B3.F.party[0].vibe,n:(B3.cfg.reel||[]).length+B3.log.filter(t=>/ plays /.test(t)).length})")
    check('R9 a reel name the game cannot read falls back to the per-Vibe link, which still works', st['vibe'] == 'tom_flier' and st['n'] == 6, st)
    check('R10 no page error through the reel links', not errs, errs[:3])
    br.close(); srv.shutdown()
print('FAILS:', fails); sys.exit(1 if fails else 0)
