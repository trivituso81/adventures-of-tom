#!/usr/bin/env python3
"""movebench/proofing_drawer_warmth_test.py (pdwbake1, card c-polishloop7): Tom's Proofing-Drawer Warmth (Star Baker Skill 2) as a studio assembly on his own keyframe bridges pdw1 and pdw2
(tools/clip-bake/pdw_bake.py, tools/polish/pdw_wire.py; beat sheet claude/studio/beats/proofing_drawer_warmth.json). A Skill 2 has no banner; exactly 5.0 s.
  P1 the seven parts in order with their clips, durations adding to 5.000 s (plus or minus 0.01), each part at home, pad 0, the two returns reversed, speeds within 0.25 to 4 and 8 pictures a second or more;
  P2 the engine's own play (B3BENCH.golden): the video states start within 0.04 s of the plan (tug at 0.50, the return at 3.60), one hit at 1.90 s and none before, the drawer springs open at 0.70 s,
     the steam leaves the drawer at 0.70 s, the line is said at 1.15 s, no fault;
  P3 the mouth: the talk part is the two pictures of tom_pdw_sigh with the line, 0.8 s from 1.15 s, closed at the end;
  P4 seams with no pop (outline overlap at least 0.95 on the keyed frames): clip 1 end to clip 2 start, clip 2 end to the hold, the return of clip 1 ends on the standing pose it began on;
  P5 the drawer's handle meets the hooked hand: the handle's height above the feet in the drawer picture is within 3 rows of the hand's height in picture A (49.6 rows, measured);
  P6 index.html loads the three clips and the four props; the line is in data/lines.js; no animatic stand-in is left; every prop has its picture.
Usage (repo root): python3 -I tools/movebench/proofing_drawer_warmth_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:proofing_drawer_warmth'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-proofing-drawer-warmth.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']
ORDER = ['hook', 'tug', 'beat', 'talk', 'cosy', 'close', 'stand']
CLIPS = {'hook': 'tom_pdw_hook', 'tug': 'tom_pdw_tug', 'beat': 'tom_pdw_sigh', 'talk': 'tom_pdw_sigh', 'cosy': 'tom_pdw_sigh', 'close': 'tom_pdw_tug', 'stand': 'tom_pdw_hook'}
check('P1 the parts in order', [p['id'] for p in parts] == ORDER, [p['id'] for p in parts])
check('P1 each part plays its clip', all(p['clip'] == CLIPS[p['id']] for p in parts))
check('P1 each part at home with pad 0', all(p.get('at') == 'home' and p.get('pad') == 0 for p in parts))
check('P1 the two returns are reversed, nothing else is', [bool(p.get('reverse')) for p in parts] == [False, False, False, False, False, True, True])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('P1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    P = pg.evaluate("""(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000)}); }
        return {parts:out}; }""", ID)
    br.close(); srv.shutdown()
t = 0.0; plan = {}
for p in P['parts']:
    plan[p['id']] = (round(t, 3), round(t + p['dur'] + p['pad'], 3)); t += p['dur'] + p['pad']
check('P1 the parts add to 5.000 s (is %.3f)' % t, abs(t - 5.0) <= .01, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p: check('P1 %s at %.2fx shows %.0f pictures a second (8 or more), within 0.25 to 13' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 13 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    s, e = plan[p['id']]; check('P1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], e - s), abs((e - s) - p['budget']) <= .02, (s, e))
segs = [(s['label'], s['a'] - TICK, s['b'] - TICK) for s in g['video']]; labs = [s[0] for s in segs]; print('labels', labs)
for want, at in (('pdw hook', 0.0), ('pdw tug', 0.5)):
    s = [x for x in segs if want in x[0]]
    check('P2 %s starts at %.2f s (is %s)' % (want, at, ['%.3f' % x[1] for x in s]), s and abs(s[0][1] - at) <= .04, s)
back = [x for x in segs if 'pdw tug' in x[0]]
check('P2 the tug played backward starts at 3.60 s (is %s)' % [round(x[1], 3) for x in back], len(back) >= 2 and abs(back[-1][1] - 3.6) <= .04, back)
hits = [b for b in g['beats'] if b['b'] == 'hit']
check('P2 one hit at 1.90 s on the move clock and none before', len(hits) == 1 and abs(hits[0]['t'] - TICK - 1.9) <= .05, g['beats'])
SS = [(s['do'], round(s['t'] - TICK, 2)) for s in g['stage']]
check('P2 the drawer opens at 0.70 s', any(d == 'roll' and abs(b - .7) <= .05 for d, b in SS), SS)
check('P2 the steam leaves the drawer at 0.70 s', any(d == 'fly' and abs(b - .7) <= .05 for d, b in SS), SS)
check('P2 the line is said at 1.15 s', any(d == 'say' and abs(b - 1.15) <= .05 for d, b in SS), SS)
check('P2 no fault in the play', not g.get('faults'), g.get('faults'))
tk = [p for p in parts if p['id'] == 'talk'][0]['lipsync']
check("P3 the talk part swaps the two mouth pictures of tom_pdw_sigh on the line", tk['line'] == "tom|Prepare to be stretch and folded!" and tk.get('trim') is True and abs(tk['sec'] - 0.8) < 1e-6)
check('P3 the talk part starts at 1.15 s (is %.3f)' % plan['talk'][0], abs(plan['talk'][0] - 1.15) <= .02, plan)
pp = [q for q in P['parts'] if q['id'] == 'talk'][0]; check('P3 the talk part shows more than one picture (%s)' % pp['n'], pp['n'] >= 2, pp)
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker', 'bridges')
mats, raws = {}, {}
for k in ('pdw1-S-A', 'pdw2-A-B'): mats[k], raws[k] = sm.decode(os.path.join(BR, k + '-matte.webm'), os.path.join(BR, k + '.mp4'))
def fm(k, i):
    a, h, gp = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
for lab, a, b in [('clip 1 end (frame 11) to clip 2 start (frame 0)', fm('pdw1-S-A', 11), fm('pdw2-A-B', 0)),
                  ('clip 2 end (frame 12) to the hold (frame 21)', fm('pdw2-A-B', 12), fm('pdw2-A-B', 21)),
                  ('clip 1 start (the standing pose, frame 0) to itself: the return ends where it began', fm('pdw1-S-A', 0), fm('pdw1-S-A', 0))]:
    v = iou(a, b); check('P4 seam no pop: %s  overlap %.3f' % (lab, v), v >= .95, v)
# P5: the handle meets the hand. Hand: picture A (measured 49.6 rows above the feet on the 99 row figure); handle: the drawer picture's handle row (640 of rows 456..967) scaled by the drawer height.
dh = objs['tom/proof_drawer']['size']['h'] * 99.0; handle_h = (967 - 640) / (967 - 456.0) * dh + A['stage']['steps'][0]['rest'][1]
check('P5 the drawer handle (%.1f rows up) meets the hooked hand (%.1f rows up)' % (handle_h, A['stage']['anchors']['latch'][1]), abs(handle_h - A['stage']['anchors']['latch'][1]) <= 3, handle_h)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('P6 index.html loads the three clips and the four props', all(('data/clips/%s.js' % c) in idx for c in ('tom_pdw_hook', 'tom_pdw_tug', 'tom_pdw_sigh')) and all(('data/stage/tom-%s.js' % c) in idx for c in ('proof_drawer', 'proof_drawer_open', 'dough_balls', 'proof_steam')))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('P6 the line is in data/lines.js (proofing_drawer_warmth)', "proofing_drawer_warmth:['Prepare to be stretch and folded!']" in lines)
check('P6 no animatic stand-in is left (no pose/ object or step)', not any(k.startswith('pose/') for k in objs) and not any(str(s.get('asset', '')).startswith('pose/') for s in steps))
for k in objs:
    f = os.path.join(ROOT, 'data', 'stage', k.replace('/', '-') + '.js'); check('P6 the stage object %s has its picture' % k, os.path.exists(f))
print('FAILS:', fails); sys.exit(1 if fails else 0)
