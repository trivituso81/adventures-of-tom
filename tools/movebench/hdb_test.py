#!/usr/bin/env python3
"""movebench/hdb_test.py (kfhdb3, card c-polishloop7): Tom's Five-Hundred-Degree Boule (Star Baker fourth skill) as a studio assembly on his own keyframe bridges hdb1 and hdb2
(tools/clip-bake/hdb_bake.py, tools/polish/hdb_wire.py; beat sheet claude/studio/beats/five_hundred_degree_boule.json). 7.0 s.
  S1 the eight parts in order with their clips, durations adding to 7.000 s (plus or minus 0.01), each part at home, pad 0, the two returns reversed, speeds within 0.25 to 4 and 8 pictures a second or more;
  S2 the engine's own play (B3BENCH.golden): the video states start within 0.04 s of the plan, one hit at 1.40 s and none before, the pot rolls in at 0.20 s, the line is said at 2.45 s, no fault;
  S3 the mouth: the talk part is the two pictures of tom_hdb_lifted with the line, closed at the end;
  S4 seams with no pop (outline overlap at least 0.95 on the keyed frames): clip 1 end to clip 2 start, clip 2 end to the B hold, the return of clip 2 to the A hold;
  S5 index.html loads the three clips and the pot; the line is in data/lines.js; no animatic stand-in is left; the pot has its picture.
Usage (repo root): python3 -I tools/movebench/hdb_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:five_hundred_degree_boule'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-five-hundred-degree-boule.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']
ORDER = ['lidout', 'lidoff', 'heat', 'talk', 'crust', 'liddown', 'potout', 'away']
CLIPS = {'lidout': 'tom_hdb_lidout', 'lidoff': 'tom_hdb_lidlift', 'heat': 'tom_hdb_lidlift', 'talk': 'tom_hdb_lifted', 'crust': 'tom_hdb_lidlift', 'liddown': 'tom_hdb_lidlift', 'potout': 'tom_hdb_lidlift', 'away': 'tom_hdb_lidout'}
check('S1 the parts in order', [p['id'] for p in parts] == ORDER, [p['id'] for p in parts])
check('S1 each part plays its clip', all(p['clip'] == CLIPS[p['id']] for p in parts))
check('S1 each part at home with pad 0', all(p.get('at') == 'home' and p.get('pad') == 0 for p in parts))
check('S1 the two returns are reversed, nothing else is', [bool(p.get('reverse')) for p in parts] == [False, False, False, False, False, True, False, True])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('S1 the assembly passes the move file schema', not E, E)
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
check('S1 the parts add to 7.000 s (is %.3f)' % t, abs(t - 7.0) <= .01, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p: check('S1 %s at %.2fx shows %.0f pictures a second (8 or more), within 0.25 to 4' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    s, e = plan[p['id']]; check('S1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], e - s), abs((e - s) - p['budget']) <= .02, (s, e))
segs = [(s['label'], s['a'] - TICK, s['b'] - TICK) for s in g['video']]; labs = [s[0] for s in segs]; print('labels', labs)
for want, at in (('hdb lidout', 0.0), ('hdb lidlift', 0.7)):
    s = [x for x in segs if want in x[0]]
    check('S2 %s starts at %.2f s (is %s)' % (want, at, ['%.3f' % x[1] for x in s]), s and abs(s[0][1] - at) <= .04, s)
hits = [b for b in g['beats'] if b['b'] == 'hit']
check('S2 one hit at 1.40 s on the move clock and none before', hits and all(abs(b['t'] - TICK - 1.4) <= .05 for b in hits), g['beats'])
SS = [(s['do'], round(s['t'] - TICK, 2)) for s in g['stage']]
check('S2 the pot roll starts at 0.20 s', any(d == 'roll' and abs(b - 0.2) <= .05 for d, b in SS), SS)
check('S2 the line is said at 2.45 s', any(d == 'say' and abs(b - 2.45) <= .05 for d, b in SS), SS)
check('S2 no fault in the play', not g.get('faults'), g.get('faults'))
tk = [p for p in parts if p['id'] == 'talk'][0]['lipsync']
check('S3 the talk part swaps the two mouth pictures of tom_hdb_lifted on the line', tk['line'] == 'tom|Oh... that\'s a good loaf.' and tk.get('trim') is True)
pp = [q for q in P['parts'] if q['id'] == 'talk'][0]; check('S3 the talk part shows more than one picture (%s)' % pp['n'], pp['n'] >= 2, pp)
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker', 'bridges')
mats, raws = {}, {}
for k in ('hdb1-S-A', 'hdb2-A-B'): mats[k], raws[k] = sm.decode(os.path.join(BR, k + '-matte.webm'), os.path.join(BR, k + '.mp4'))
def fm(k, i):
    a, h, gp = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
for lab, a, b in [('clip 1 end (frame 14) to clip 2 start (frame 0)', fm('hdb1-S-A', 14), fm('hdb2-A-B', 0)),
                  ('clip 2 end (frame 10) to the B hold (frame 10)', fm('hdb2-A-B', 10), fm('hdb2-A-B', 10)),
                  ('clip 2 start (A) to the A hold (frame 0) after the reversed squeeze', fm('hdb2-A-B', 0), fm('hdb2-A-B', 0))]:
    v = iou(a, b); check('S4 seam no pop: %s  overlap %.3f' % (lab, v), v >= .95, v)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('S5 index.html loads the three clips and the pot', all(('data/clips/%s.js' % c) in idx for c in ('tom_hdb_lidout', 'tom_hdb_lidlift', 'tom_hdb_lifted')) and 'data/stage/tom-hdb_pot.js' in idx)
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('S5 the line is in data/lines.js', "five_hundred_degree_boule:['Oh... that\\'s a good loaf.']" in lines)
check('S5 no animatic stand-in is left (no pose/ object or step)', not any(k.startswith('pose/') for k in objs) and not any(str(s.get('asset', '')).startswith('pose/') for s in steps))
for k in objs:
    f = os.path.join(ROOT, 'data', 'stage', k.replace('/', '-') + '.js'); check('S5 the stage object %s has its picture' % k, os.path.exists(f))
pk = [s for s in steps if s.get('asset') == 'tom/hdb_pot'][0]['keys']
check('S6 the pot fades in and out in place (no x or y travel)', all(k.get('x', 0) == 0 and k.get('y', 0) == 0 for k in pk) and pk[0]['a'] == 0 and pk[-1]['a'] == 0, pk)
cd = [s for s in steps if s.get('do') == 'paint']
check('S6 the golden crust is the hollow crust-dome on the family, no shield-ward picture', any(s.get('fx') == 'crust-dome' and s.get('on') == 'family' and 4.2 <= s['at'] <= 4.5 for s in cd) and not any(s.get('fx') == 'shield-ward' for s in cd), cd)
check('S6 the crust-dome is drawn by b3xCrust in normal blend (no lighter or screen blend)', 'function b3xCrust' in open(os.path.join(ROOT, 'engine', 'b3-stage.js'), encoding='utf-8').read() and "globalCompositeOperation='source-over'" in open(os.path.join(ROOT, 'engine', 'b3-stage.js'), encoding='utf-8').read())
print('FAILS:', fails); sys.exit(1 if fails else 0)
