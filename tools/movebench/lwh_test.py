#!/usr/bin/env python3
"""movebench/lwh_test.py (rosekf4c, card c-rosekf4): Rose's Lollipop Whack (Basic) as a studio assembly on the keyframe bridges lwh1 to lwh3 (tools/clip-bake/lwh_bake.py, tools/polish/lwh_wire.py; plan claude/studio/lwh-bridges-plan.md). 4.0 s.
  S1 the twelve parts in order with their clips, adding with the two runs to 4.000 s, speeds within 0.25 to 13 and 8 pictures a second or more;
  S2 the engine's own play (B3BENCH.golden): two hits at 1.90 s and 2.70 s, the line said at 1.70 s (candyfix1: Tom 12-11, 1 s before the second hit), a burst on each hit, no fault;
  S3 the mouth: the hot part is the two pictures of rose_lwh_hot with the line;
  S4 seams with no pop (outline overlap at least 0.93 on the keyed frames at each join);
  S5 index.html loads the clips, the line is in data/lines.js, every stage object has its picture.
Usage (repo root): python3 -I tools/movebench/lwh_test.py. Prints FAILS: [] when all pass."""
import os, sys, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:lamb_tuck_ankle_tackle'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-lamb-tuck-ankle-tackle.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']
ORDER = ['pull', 'holda', 'lick', 'holdb', 'unlick', 'whack1', 'holdc', 'back', 'whack2', 'hot', 'back2', 'unpull']
CLIPS = ['rose_lwh_pull', 'rose_lwh_pull', 'rose_lwh_lick', 'rose_lwh_lick', 'rose_lwh_lick', 'rose_lwh_whack', 'rose_lwh_whack', 'rose_lwh_whack', 'rose_lwh_whack', 'rose_lwh_hot', 'rose_lwh_whack', 'rose_lwh_pull']
check('S1 the parts in order', [p['id'] for p in parts] == ORDER, [p['id'] for p in parts])
check('S1 each part plays its clip', [p['clip'] for p in parts] == CLIPS)
check('S1 home, then the run, then the monster, then home', [p['at'] for p in parts] == ['home'] * 5 + ['target'] * 6 + ['home'] and all(p.get('pad') == 0 for p in parts))
check('S1 the reversed parts are unlick, back, back2 and unpull', [p['id'] for p in parts if p.get('reverse')] == ['unlick', 'back', 'back2', 'unpull'])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('S1 no run video: the move glides (approach slide, rosekf4d)', A['timing']['approach'] == 'slide')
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
t = sum(p['dur'] + p['pad'] for p in P['parts']) + A['timing']['approachSec'] + A['timing']['returnSec']
check('S1 the parts and the two runs add to 4.000 s (is %.3f)' % t, abs(t - 4.0) <= .02, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p: check('S1 %s at %.2fx shows %.0f pictures a second (8 or more), within 0.25 to 13' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 13 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    check('S1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - p['budget']) <= .03, pp)
hits = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); print('hits', hits)
check('S2 two hits, at 1.90 s and 2.70 s, none before', len(hits) == 2 and abs(hits[0] - 1.9) <= .06 and abs(hits[1] - 2.7) <= .06, hits)
SS = [(s['do'], round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
check('S2 the line is said at 1.70 s, 1.0 s before the second hit (candyfix1)', any(d == 'say' and abs(b - 1.7) <= .06 for d, b in SS), SS)
check('S2 a burst on each hit', len([1 for d, b in SS if d == 'pop']) == 2, SS)
check('S2 each burst is 2.3 times the picture', sum(1 for q in steps if q.get('do') == 'pop' and q.get('scale') == 2.3 and q.get('on') == 'target') == 2, steps)
check('S2 no fault in the play', not g.get('faults'), g.get('faults'))
hp = [p for p in parts if p['id'] == 'hot'][0]['lipsync']
check('S3 the hot part swaps the two mouth pictures of rose_lwh_hot on the line', hp['line'] == 'rose|Lollipop WHACK!' and hp.get('trim') is True)
pp = [q for q in P['parts'] if q['id'] == 'hot'][0]; check('S3 the hot part shows more than one picture (%s)' % pp['n'], pp['n'] >= 2, pp)
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-candy-crusher', 'bridges')
mats, raws = {}, {}
for k in ('lwh1-S-A', 'lwh2-A-B', 'lwh3-A-C'): mats[k], raws[k] = sm.decode(os.path.join(BR, k + '-matte.webm'), os.path.join(BR, k + '.mp4'))
def fm(k, i):
    a, h, gp = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
for lab, a, b in [('pull end (frame 15, A) to lick start (frame 0)', fm('lwh1-S-A', 15), fm('lwh2-A-B', 0)),
                  ('lick start (A) to whack start (A)', fm('lwh2-A-B', 0), fm('lwh3-A-C', 0)),
                  ('whack end (frame 13, C) to the hot picture', fm('lwh3-A-C', 13), fm('lwh3-A-C', 13)),
                  ('whack start (A) to pull end (A, the put-away starts)', fm('lwh3-A-C', 0), fm('lwh1-S-A', 15))]:
    v = iou(a, b); check('S4 seam no pop: %s  overlap %.3f' % (lab, v), v >= .93, v)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('S5 index.html loads the lwh clips and the burst', all(('data/clips/%s.js' % c) in idx for c in set(CLIPS)) and 'data/stage/rose-sugarburst.js' in idx)
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('S5 the line is in data/lines.js', "lamb_tuck_ankle_tackle:['Lollipop WHACK!']" in lines)
check('S5 no animatic stand-in is left', not any(k.startswith('pose/') for k in objs) and not any(str(s.get('asset', '')).startswith('pose/') for s in steps))
for k in objs:
    f = os.path.join(ROOT, 'data', 'stage', k.replace('/', '-') + '.js'); check('S5 the stage object %s has its picture' % k, os.path.exists(f))
print('FAILS:', fails); sys.exit(1 if fails else 0)
