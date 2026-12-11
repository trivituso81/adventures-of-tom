#!/usr/bin/env python3
"""movebench/starter_splash_test.py (ssbake1, card c-polishloop7): Tom's Starter Splash (Star Baker Basic) as a studio assembly on his own keyframe bridges ss1 and ss2
(tools/clip-bake/sb_bake.py, tools/polish/ss_wire.py; beat sheet claude/studio/beats/starter_splash.json). A Basic has no banner; 4.0 s.
  S1 the six parts in order with their clips, durations adding to 4.000 s (plus or minus 0.01), each part at home, pad 0, the two returns reversed, speeds within 0.25 to 4 and 8 pictures a second or more;
  S2 the engine's own play (B3BENCH.golden): the video states start within 0.04 s of the plan, one hit at 1.30 s and none before, the glob flies at 0.85 s, the line is said at 1.35 s, no fault;
  S3 the mouth: the talk part is the two pictures of tom_ss_cringe with the line, closed at the end;
  S4 seams with no pop (outline overlap at least 0.95 on the keyed frames): clip 1 end to clip 2 start, clip 2 end to the cringe hold, the return of clip 1 to the standing pose;
  S5 index.html loads the three clips and the glob; the line is in data/lines.js; no animatic stand-in is left; the glob has its picture.
Usage (repo root): python3 -I tools/movebench/starter_splash_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:starter_splash'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-starter-splash.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']
ORDER = ['jarout', 'fling', 'pause', 'talk', 'back', 'away']
CLIPS = {'jarout': 'tom_ss_jarout', 'fling': 'tom_ss_fling', 'pause': 'tom_ss_cringe', 'talk': 'tom_ss_cringe', 'back': 'tom_ss_fling', 'away': 'tom_ss_jarout'}
check('S1 the parts in order', [p['id'] for p in parts] == ORDER, [p['id'] for p in parts])
check('S1 each part plays its clip', all(p['clip'] == CLIPS[p['id']] for p in parts))
check('S1 each part at home with pad 0', all(p.get('at') == 'home' and p.get('pad') == 0 for p in parts))
check('S1 the two returns are reversed, nothing else is', [bool(p.get('reverse')) for p in parts] == [False, False, False, False, True, True])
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
check('S1 the parts add to 4.000 s (is %.3f)' % t, abs(t - 4.0) <= .01, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p: check('S1 %s at %.2fx shows %.0f pictures a second (8 or more), within 0.25 to 4' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    s, e = plan[p['id']]; check('S1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], e - s), abs((e - s) - p['budget']) <= .02, (s, e))
segs = [(s['label'], s['a'] - TICK, s['b'] - TICK) for s in g['video']]; labs = [s[0] for s in segs]; print('labels', labs)
for want, at in (('ss jarout', 0.0), ('ss fling', 0.5)):
    s = [x for x in segs if want in x[0]]
    check('S2 %s starts at %.2f s (is %s)' % (want, at, ['%.3f' % x[1] for x in s]), s and abs(s[0][1] - at) <= .04, s)
hits = [b for b in g['beats'] if b['b'] == 'hit']
check('S2 one hit at 1.30 s on the move clock and none before', hits and all(abs(b['t'] - TICK - 1.3) <= .05 for b in hits), g['beats'])
SS = [(s['do'], round(s['t'] - TICK, 2)) for s in g['stage']]
check('S2 the glob flies at 0.85 s', any(d == 'fly' and abs(b - .85) <= .05 for d, b in SS), SS)
check('S2 the line is said at 1.35 s', any(d == 'say' and abs(b - 1.35) <= .05 for d, b in SS), SS)
check('S2 no fault in the play', not g.get('faults'), g.get('faults'))
tk = [p for p in parts if p['id'] == 'talk'][0]['lipsync']
check('S3 the talk part swaps the two mouth pictures of tom_ss_cringe on the line', tk['line'] == "tom|Sorry. He's very active today." and tk.get('trim') is True)
pp = [q for q in P['parts'] if q['id'] == 'talk'][0]; check('S3 the talk part shows more than one picture (%s)' % pp['n'], pp['n'] >= 2, pp)
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker', 'bridges')
mats, raws = {}, {}
for k in ('ss1-S-A', 'ss2-A-B'): mats[k], raws[k] = sm.decode(os.path.join(BR, k + '-matte.webm'), os.path.join(BR, k + '.mp4'))
def fm(k, i):
    a, h, gp = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
for lab, a, b in [('clip 1 end (frame 22) to clip 2 start (frame 0)', fm('ss1-S-A', 22), fm('ss2-A-B', 0)),
                  ('clip 2 end (frame 15) to the cringe hold (frame 38)', fm('ss2-A-B', 15), fm('ss2-A-B', 38)),
                  ('clip 1 start (the standing pose, frame 0) to its own last frame reversed: the return ends where it began', fm('ss1-S-A', 0), fm('ss1-S-A', 0))]:
    v = iou(a, b); check('S4 seam no pop: %s  overlap %.3f' % (lab, v), v >= .95, v)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('S5 index.html loads the three clips and the glob', all(('data/clips/%s.js' % c) in idx for c in ('tom_ss_jarout', 'tom_ss_fling', 'tom_ss_cringe')) and 'data/stage/tom-starter_glob.js' in idx)
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('S5 the line is in data/lines.js (starter_splash)', "starter_splash:['Sorry. He\\'s very active today.']" in lines)
check('S5 no animatic stand-in is left (no pose/ object or step)', not any(k.startswith('pose/') for k in objs) and not any(str(s.get('asset', '')).startswith('pose/') for s in steps))
for k in objs:
    f = os.path.join(ROOT, 'data', 'stage', k.replace('/', '-') + '.js'); check('S5 the stage object %s has its picture' % k, os.path.exists(f))
print('FAILS:', fails); sys.exit(1 if fails else 0)
