#!/usr/bin/env python3
"""movebench/phc_test.py (rosekf3c, card c-rosekf3): Rose's Piping-Hot Cocoa Splash (Skill 3) as a studio assembly on the keyframe bridges phc1 to phc4
(tools/clip-bake/phc_bake.py, tools/polish/phc_wire.py; plan claude/studio/phc-bridges-plan.md). 7.0 s.
  S1 the nine parts in order with their clips, adding to 7.000 s, each at home, pad 0, only the return reversed, speeds within 0.25 to 13 and 8 pictures a second or more;
  S2 the engine's own play (B3BENCH.golden): the clips start on plan, one hit at 3.30 s and none before, the wave crosses from 2.80 s, the line is said at 2.80 s, no fault;
  S3 the mouth: the hot part is the two pictures of rose_phc_hot with the line, closed at the end;
  S4 seams with no pop (outline overlap at least 0.93 on the keyed frames at each join of two bridges);
  S5 index.html loads the clips, the props and the candy idle; the line is in data/lines.js; the idle plays rose_candy_idle; every stage object has its picture.
Usage (repo root): python3 -I tools/movebench/phc_test.py. Prints FAILS: [] when all pass."""
import os, sys, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:piping_hot_cocoa_splash'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-piping-hot-cocoa-splash.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']
ORDER = ['mugup', 'holda', 'sip', 'holdb', 'jerk', 'hot', 'settle', 'holda2', 'back']
CLIPS = ['rose_phc_mugup', 'rose_phc_mugup', 'rose_phc_sip', 'rose_phc_sip', 'rose_phc_jerk', 'rose_phc_hot', 'rose_phc_settle', 'rose_phc_settle', 'rose_phc_mugup']
check('S1 the parts in order', [p['id'] for p in parts] == ORDER, [p['id'] for p in parts])
check('S1 each part plays its clip', [p['clip'] for p in parts] == CLIPS)
check('S1 each part at home with pad 0', all(p.get('at') == 'home' and p.get('pad') == 0 for p in parts))
check('S1 only the return is reversed', [bool(p.get('reverse')) for p in parts] == [False] * 8 + [True])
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
    if 'speed' in p: check('S1 %s at %.2fx shows %.0f pictures a second (8 or more), within 0.25 to 13' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 13 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    s, e = plan[p['id']]; check('S1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], e - s), abs((e - s) - p['budget']) <= .03, (s, e))
segs = [(s['label'], s['a'] - TICK, s['b'] - TICK) for s in g['video']]; print('labels', [s[0] for s in segs])
hits = [b for b in g['beats'] if b['b'] == 'hit']
check('S2 one hit at 3.30 s on the move clock and none before', hits and all(abs(b['t'] - TICK - 3.3) <= .05 for b in hits), g['beats'])
SS = [(s['do'], round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
check('S2 the wave crosses from 2.80 s', any(d == 'cross' and abs(b - 2.8) <= .05 for d, b in SS), SS)
check('S2 the steam rolls from 0.60 s', any(d == 'roll' and abs(b - 0.6) <= .05 for d, b in SS), SS)
check('S2 the line is said at 2.80 s', any(d == 'say' and abs(b - 2.8) <= .05 for d, b in SS), SS)
check('S2 no fault in the play', not g.get('faults'), g.get('faults'))
hp = [p for p in parts if p['id'] == 'hot'][0]['lipsync']
check('S3 the hot part swaps the two mouth pictures of rose_phc_hot on the line', hp['line'] == 'rose|HOT! Hot hot hot!' and hp.get('trim') is True)
pp = [q for q in P['parts'] if q['id'] == 'hot'][0]; check('S3 the hot part shows more than one picture (%s)' % pp['n'], pp['n'] >= 2, pp)
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-candy-crusher', 'bridges')
mats, raws = {}, {}
for k in ('phc1-S-A', 'phc2-A-B', 'phc3-B-C', 'phc4-C-A'): mats[k], raws[k] = sm.decode(os.path.join(BR, k + '-matte.webm'), os.path.join(BR, k + '.mp4'))
def fm(k, i):
    a, h, gp = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
for lab, a, b in [('bridge 1 end (frame 11) to bridge 2 start (frame 0)', fm('phc1-S-A', 11), fm('phc2-A-B', 0)),
                  ('bridge 2 end (frame 10) to bridge 3 start (frame 0)', fm('phc2-A-B', 10), fm('phc3-B-C', 0)),
                  ('bridge 3 end (frame 14) to bridge 4 start (frame 0)', fm('phc3-B-C', 14), fm('phc4-C-A', 0)),
                  ('bridge 4 end (frame 10) to bridge 1 end (A, the return starts)', fm('phc4-C-A', 10), fm('phc1-S-A', 11))]:
    v = iou(a, b); check('S4 seam no pop: %s  overlap %.3f' % (lab, v), v >= .93, v)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('S5 index.html loads the phc clips, the candy idle and the three props', all(('data/clips/%s.js' % c) in idx for c in set(CLIPS) | {'rose_candy_idle'}) and all(('data/stage/rose-%s.js' % n) in idx for n in ('phc_steam', 'phc_wave', 'phc_splash')))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('S5 the line is in data/lines.js', "piping_hot_cocoa_splash:['HOT! Hot hot hot!']" in lines)
idle = json.load(open(os.path.join(ROOT, 'data', 'moves', 'body-rose-idle.json'), encoding='utf-8'))
check('S5 the Rose idle plays rose_candy_idle', idle['live']['body']['clip'] == 'rose_candy_idle')
check('S5 no animatic stand-in is left', not any(k.startswith('pose/') for k in objs) and not any(str(s.get('asset', '')).startswith('pose/') for s in steps))
for k in objs:
    f = os.path.join(ROOT, 'data', 'stage', k.replace('/', '-') + '.js'); check('S5 the stage object %s has its picture' % k, os.path.exists(f))
print('FAILS:', fails); sys.exit(1 if fails else 0)
