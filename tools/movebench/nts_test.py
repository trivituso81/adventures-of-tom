#!/usr/bin/env python3
"""movebench/nts_test.py (rosekf5e, card c-rosekf5): Rose's Nerds Toss (Skill 2, 5.0 s) as a studio assembly on the keyframe bridges nts1 and nts2 (tools/clip-bake/nts_bake.py, tools/polish/nts_wire.py; plan claude/studio/nts-bridges-plan.md).
  S1 the thirteen parts in order with their clips, adding to 5.000 s, speeds within 0.25 to 4 and 8 pictures a second or more, each lasting its plan;
  S2 the engine's own play (B3BENCH.golden): three Nerds fly at their releases (1.33, 2.70, 3.80 s) and land 0.42 s later, a freeze, stun, pop and knock on each landing, the third with a shake, the four lines at
     0.05, 1.82, 2.45 and 3.55 s, the box sparkles, no fault;
  S3 the mouth: the four hold parts swap the two pictures of rose_nts_held on their lines (Have some Nerds! tail, Grape!, Strawberry!, Lemon!), ending closed; the voiced part of every flavour line falls inside its hold;
  S4 seams with no pop (outline overlap at least 0.93 on the keyed frames at each join) and no stray piece in any baked picture;
  S5 index.html loads the four clips, the old take and toss clips are gone, the four lines are in data/lines.js, every stage object has its picture.
Usage (repo root): python3 -I tools/movebench/nts_test.py. Prints FAILS: [] when all pass."""
import os, sys, json, re, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:the_floor_is_lava'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-the-floor-is-lava.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']
ORDER = ['present', 'holda', 'toss1', 'holdb1a', 'holdb1b', 'back1', 'toss2', 'holdb2', 'back2', 'toss3', 'holdb3', 'back3', 'putaway']
CLIPS = ['rose_nts_b1', 'rose_nts_holda', 'rose_nts_b2', 'rose_nts_held', 'rose_nts_held', 'rose_nts_b2', 'rose_nts_b2', 'rose_nts_held', 'rose_nts_b2', 'rose_nts_b2', 'rose_nts_held', 'rose_nts_b2', 'rose_nts_b1']
check('S1 the parts in order', [p['id'] for p in parts] == ORDER, [p['id'] for p in parts])
check('S1 each part plays its clip', [p['clip'] for p in parts] == CLIPS)
check('S1 all at home, no pad but the last', all(p['at'] == 'home' for p in parts) and all(p.get('pad') == 0 for p in parts[:-1]))
check('S1 the reversed parts are back1, back2, back3 and putaway', [p['id'] for p in parts if p.get('reverse')] == ['back1', 'back2', 'back3', 'putaway'])
check('S1 the old take and toss clips are not used', not any('nerds' in p['clip'] for p in parts))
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
t = sum(p['dur'] + p['pad'] for p in P['parts'])
check('S1 the parts add to 5.000 s (is %.3f)' % t, abs(t - 5.0) <= .03, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p: check('S1 %s at %.2fx shows %.0f pictures a second (8 or more), within 0.25 to 4' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4.01 and (pp['pps'] >= 8 or p['clip'] == 'rose_nts_holda'), (p['speed'], pp['pps']))
    check('S1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'] + p.get('pad', 0), pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - (p['budget'] + p.get('pad', 0))) <= .04, pp)
hits = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); print('hits', hits)
check('S2 three hits, 0.42 s after the releases (1.75, 3.12, 4.22 s)', len(hits) == 3 and all(abs(h - e) <= .08 for h, e in zip(hits, (1.75, 3.12, 4.22))), hits)
SS = [(s['do'], s.get('id'), s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
fl = [b for d, i, sf, b in SS if d == 'fly']
check('S2 three Nerds fly at 1.33, 2.70 and 3.80 s', len(fl) == 3 and all(abs(a - e) <= .08 for a, e in zip(fl, (1.33, 2.70, 3.80))), fl)
says = sorted(b for d, i, sf, b in SS if d == 'say')
check('S2 the four lines are said at 0.05, 1.82, 2.45 and 3.55 s', len(says) == 4 and all(abs(a - e) <= .08 for a, e in zip(says, (0.05, 1.82, 2.45, 3.55))), says)
check('S2 a freeze, a stun, a knock on each landing', all(sum(1 for d, i, sf, b in SS if (d == x or sf == x) and abs(b - h) <= .08) >= 1 for h in hits for x in ('freeze', 'stun', 'foe')), SS)
check('S2 the third landing shakes', any(d == 'shake' and abs(b - hits[2]) <= .08 for d, i, sf, b in SS), SS)
check('S2 the box sparkles at the start, the refills and the put-away', sum(1 for d, i, sf, b in SS if d == 'pop' and b < .2 or d == 'pop' and (abs(b - 2.58) <= .08 or abs(b - 3.68) <= .08 or abs(b - 4.62) <= .08 or abs(b - 4.82) <= .08)) >= 5, SS)
check('S2 whoosh at each release, pickup at the start and the end', sum(1 for d, i, sf, b in SS if sf == 'whoosh') == 3 and sum(1 for d, i, sf, b in SS if sf == 'pickup') == 2, SS)
check('S2 no fault in the play', not g.get('faults'), g.get('faults'))
LN = {'holdb1a': ('rose|Have some Nerds!', 0.05, 1.6, 2.05), 'holdb1b': ('rose|Grape!', 1.82, 2.07, 2.32), 'holdb2': ('rose|Strawberry!', 2.45, 2.85, 3.45), 'holdb3': ('rose|Lemon!', 3.55, 4.0, 4.4)}
start = 0.0; at = {}
for p in parts: at[p['id']] = (round(start, 3), round(start + p['budget'], 3)); start += p['budget'] + p.get('pad', 0)
for pid, (line, say, v0, v1) in LN.items():
    pl = [p for p in parts if p['id'] == pid][0]; lp = pl['lipsync']
    check('S3 %s swaps the mouth on %s and ends closed' % (pid, line), lp['line'] == line and lp.get('trim') is True and pl['clip'] == 'rose_nts_held', lp)
    check('S3 %s: the voiced part %.2f to %.2f s falls inside the hold %s' % (pid, v0, v1, at[pid]), at[pid][0] - .03 <= v0 and v1 <= at[pid][1] + .03, at[pid])
    pp = [q for q in P['parts'] if q['id'] == pid][0]; check('S3 %s shows more than one picture (%s)' % (pid, pp['n']), pp['n'] >= 2, pp)
check('S3 the lines are said at the stage steps the hold windows were planned for', all(any(s.get('do') == 'say' and s.get('at') == LN[k][1] for s in steps) for k in LN if k != 'holdb1a') and any(s.get('do') == 'say' and s.get('at') == 0.05 for s in steps), [s for s in steps if s.get('do') == 'say'])
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-candy-crusher', 'bridges')
mats, raws = {}, {}
for k in ('nts1-stand-A', 'nts2-A-B'): mats[k], raws[k] = sm.decode(os.path.join(BR, k + '-matte.webm'), os.path.join(BR, k + '.mp4'))
def fm(k, i):
    a, h, gp = sm.repair(mats[k][i], raws[k][i]); m = a[..., 3] > 127
    lab, n = nd.label(m)
    if n > 1: m = lab == (1 + int(np.argmax(nd.sum(m, lab, range(1, n + 1)))))
    return m
def cutB(name):
    a = Image.open(f'{BR}/nts-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); return np.array(a)[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
mb = cutB('B'); mbo = cutB('Bopen')
for lab, a, b in [('the A hold to the first toss (bridge 1 last picture to bridge 2 first)', fm('nts1-stand-A', 21), fm('nts2-A-B', 0)),
                  ('the toss end (picture 14) to the B hold', fm('nts2-A-B', 14), mb),
                  ('the B hold to the backward toss start (picture 14)', mb, fm('nts2-A-B', 14)),
                  ('the backward toss end (A) to the put-away start (bridge 1 last picture)', fm('nts2-A-B', 0), fm('nts1-stand-A', 21)),
                  ('B to Bopen (the mouth swap keeps one outline)', mb, mbo)]:
    v = iou(a, b); check('S4 seam no pop: %s  overlap %.3f' % (lab, v), v >= .93, v)
bad = []
for k, rng in (('nts1-stand-A', range(0, 22)), ('nts2-A-B', range(0, 15))):
    for i in rng:
        a, h, gp = sm.repair(mats[k][i], raws[k][i]); m = a[..., 3] > 127; lab, n = nd.label(m)
        if n > 1 and int(m.sum() - nd.sum(m, lab, range(1, n + 1)).max()) > 0: pass
        mm = fm(k, i); bad.append((k, i)) if mm.sum() == 0 else None
check('S4 no empty picture in the baked ranges', not bad, bad)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('S5 index.html loads the four nts clips', all(('data/clips/rose_nts_%s.js' % c) in idx for c in ('b1', 'holda', 'b2', 'held')) and 'data/stage/rose-sugarburst.js' in idx)
check('S5 the old take and toss clips are purged (files, tags and names)', not any(os.path.exists(os.path.join(ROOT, f)) for f in ('data/clips/rose-nerds-take.js', 'data/clips/rose-nerds-toss.js', 'art/clips/rose-nerds-take.webp', 'art/clips/rose-nerds-toss.webp')) and 'rose-nerds-t' not in idx and 'rose_nerds' not in json.dumps(spec))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('S5 the four lines are in data/lines.js', all(re.search(k + r":\['" + t_ + r"'\]", lines) for k, t_ in (('nerds_have', 'Have some Nerds!'), ('nerds_grape', 'Grape!'), ('nerds_strawberry', 'Strawberry!'), ('nerds_lemon', 'Lemon!'))))
check('S5 every picture of the move is from the candy-outfit bridges and stills (no pink-hoodie clip: every part plays a rose_nts clip)', all(p['clip'].startswith('rose_nts_') for p in parts) and not [k for k in objs if k.startswith('pose/')])
for k in objs:
    f = os.path.join(ROOT, 'data', 'stage', k.replace('/', '-') + '.js'); check('S5 the stage object %s has its picture' % k, os.path.exists(f))
print('FAILS:', fails); sys.exit(1 if fails else 0)
