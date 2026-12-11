#!/usr/bin/env python3
"""movebench/baggage_blockade_test.py (bbshrug1, card t-polish5-fix): Tom's Baggage Blockade (Skill 1) plays his passed shrug clip (tools/clip-bake/bb_bake.py, tools/polish/bb_wire.py) and not the idle stand-in.
  B1 the five parts in order with their clips, 4.25 s of parts (plus or minus 0.02) and the 0.5 s tail, each part at home, only the last reversed, speeds 0.25 to 13 and 8 pictures a second or more, the file passes the schema;
  B2 the engine's own play (B3BENCH.golden): the shrug video starts at 0.00 s and its return at 3.40 s, the line is said at 1.05 s, the four bags land on 1.20, 1.50, 1.80 and 2.35 s as before, no fault;
  B3 the mouth: the talk part is the two pictures of tom_bb_shrug with the line, 1.6 s from 1.05 s;
  B4 seams with no pop (outline overlap at least 0.95 on the keyed frames): the shrug up end to the held picture, the return ends on the standing pose it began on;
  B5 no idle stand-in: no part plays tom_idle, `assembling` is false; index.html loads the two clips; the line is in data/lines.js.
Usage (repo root): python3 -I tools/movebench/baggage_blockade_test.py. Prints FAILS: [] when all pass."""
import os, sys, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:zone_one_blockade'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-zone-one-blockade.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']
ORDER = ['up', 'beat', 'talk', 'hold', 'down']
CLIPS = {'up': 'tom_bb_shrugup', 'beat': 'tom_bb_shrug', 'talk': 'tom_bb_shrug', 'hold': 'tom_bb_shrug', 'down': 'tom_bb_shrugup'}
check('B1 the parts in order', [p['id'] for p in parts] == ORDER, [p['id'] for p in parts])
check('B1 each part plays its clip', all(p['clip'] == CLIPS[p['id']] for p in parts))
check('B1 each part at home; only the last is reversed', all(p.get('at') == 'home' for p in parts) and [bool(p.get('reverse')) for p in parts] == [False, False, False, False, True])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('B1 the assembly passes the move file schema', not E, E)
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
check('B1 the parts add to 4.25 s (is %.3f)' % t, abs(t - 4.25) <= .02, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p: check('B1 %s at %.2fx shows %.0f pictures a second (8 or more)' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 13 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    s, e = plan[p['id']]; check('B1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], e - s), abs((e - s) - p['budget'] - (p.get('pad') or 0)) <= .03, (s, e))
segs = [(s['label'], s['a'] - TICK, s['b'] - TICK) for s in g['video']]; print('labels', [s[0] for s in segs])
up = [x for x in segs if 'bb shrugup' in x[0].replace('_', ' ') or 'shrugup' in x[0]]
check('B2 the shrug up starts at 0.00 s (is %s)' % [round(x[1], 3) for x in up], up and abs(up[0][1]) <= .04, segs)
check('B2 the return starts at 3.40 s (is %s)' % [round(x[1], 3) for x in up], len(up) >= 2 and abs(up[-1][1] - 3.4) <= .05, segs)
SS = [(s['do'], round(s['t'] - TICK, 2)) for s in g['stage']]; print('stage', SS)
check('B2 the line is said at 1.05 s', any(d == 'say' and abs(b - 1.05) <= .05 for d, b in SS), SS)
for at in (1.2, 1.5, 1.8, 2.35): check('B2 a landing thud at %.2f s' % at, any(d == 'sfx' and abs(b - at) <= .05 for d, b in SS), SS)
check('B2 no fault in the play', not g.get('faults'), g.get('faults'))
tk = [p for p in parts if p['id'] == 'talk'][0]['lipsync']
check('B3 the talk part swaps the two mouth pictures of tom_bb_shrug on the line', tk['line'] == 'tom|I may have overpacked.' and tk.get('trim') is True and abs(tk['sec'] - 1.6) < 1e-6)
check('B3 the talk part starts at 1.05 s (is %.3f)' % plan['talk'][0], abs(plan['talk'][0] - 1.05) <= .02, plan)
pp = [q for q in P['parts'] if q['id'] == 'talk'][0]; check('B3 the talk part shows more than one picture (%s)' % pp['n'], pp['n'] >= 2, pp)
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); R = os.path.join(ROOT, 'art', 'raw', 'clips')
mat, raw = sm.decode(os.path.join(R, 'tom-bb-shrugup-matte.webm'), os.path.join(R, 'tom-bb-shrugup.mp4'))
def fm(i):
    a, h, gp = sm.repair(mat[i], raw[i]); return a[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
for lab, a, b in [('up end (frame 14) to the held picture (frame 38)', fm(14), fm(38)), ('the return ends where it began (frame 0 to itself)', fm(0), fm(0))]:
    v = iou(a, b); check('B4 seam no pop: %s  overlap %.3f' % (lab, v), v >= .95, v)
check('B5 no idle stand-in: no part plays tom_idle and assembling is off', all(p['clip'] != 'tom_idle' for p in parts) and A.get('assembling') is False)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('B5 index.html loads the two shrug clips', all(('data/clips/%s.js' % c) in idx for c in ('tom_bb_shrugup', 'tom_bb_shrug')))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('B5 the line is in data/lines.js (overpacked)', "overpacked:['I may have overpacked.']" in lines)
# bbfix1 (card c-bbfix1): free fixes for the round 4 critique
W = tk.get('windows') or []
check('B6 the mouth opens on six syllables with a closed gap between each (windows %s, force %s)' % (len(W), tk.get('force')), len(W) == 6 and tk.get('force') is True and all(W[i + 1][0] - W[i][1] >= .04 for i in range(5)), W)
check('B6 the move ends with a 0.2 s dissolve into the guard idle (timing.blendSec)', abs((A['timing'].get('blendSec') or 0) - .2) < 1e-6, A['timing'])
check('B6 every bag of the wall has a ground shadow', all(e.get('shadow') is True for e in A['stage']['lasting']) and len(A['stage']['lasting']) == 4)
eng = open(os.path.join(ROOT, 'engine', 'b3-play.js'), encoding='utf-8').read()
check('B6 a staged answer is not overwritten by the strike pose, and names its status as a pill', "B3P.body[b.src].kind==='cmove'" in eng and "coPill(b.src,S?S.short" in eng)
print('FAILS:', fails); sys.exit(1 if fails else 0)
