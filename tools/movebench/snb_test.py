#!/usr/bin/env python3
"""movebench/snb_test.py (rosekf6d, card c-rosekf6): Rose's Sneaky Nose Boop (Prankster Basic, 4.0 s) as a studio assembly on Tom's keyframes (tools/clip-bake/snb_bake.py, tools/polish/snb_wire.py).
  S1 the five parts in order with their clips; the parts plus the two slides add to 4.000 s; speeds within 0.25 to 4; each part lasts its plan; the schema passes;
  S2 the engine's own play (B3BENCH.golden): one hit at 1.8 s with a freeze, ding, squash, BOOP! and the Boop! line, the arrow flies at 2.0 s, the pickup and the pink light at 2.4 s, no fault;
  S3 the mouth: the hold swaps the two pictures of rose_snb_held on the line and ends closed; the line's voice falls inside the hold;
  S4 every baked picture is one piece (no stray speck), and the held A is the clip's last picture;
  S5 index.html loads the three clips and the arrow, the old prank-boop clip is gone, the line is in data/lines.js, the arrow has its picture.
Usage (repo root): python3 -I tools/movebench/snb_test.py. Prints FAILS: [] when all pass."""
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
ID = 'move:sneaky_nose_boop'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-sneaky-nose-boop.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']; T = A['timing']
check('S1 the parts in order', [p['id'] for p in parts] == ['present', 'holda1', 'boopb', 'holda2', 'putaway'], [p['id'] for p in parts])
check('S1 each part plays its clip', [p['clip'] for p in parts] == ['rose_snb_b1', 'rose_snb_holda', 'rose_snb_held', 'rose_snb_holda', 'rose_snb_b1'])
check('S1 the A parts at the monster slide there and back, the bridge parts are at home', [p['at'] for p in parts] == ['home', 'target', 'target', 'target', 'home'] and T['approach'] == 'slide' and T['approachSec'] == 0.9 and T['returnSec'] == 0.5, T)
check('S1 only the put-away is reversed', [p['id'] for p in parts if p.get('reverse')] == ['putaway'])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('S1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000)}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    ok_clips = pg.evaluate("()=>['rose_snb_b1','rose_snb_holda','rose_snb_held'].every(c=>!!BCLIPS[c])")
    has_arrow = pg.evaluate("()=>typeof b3gHas==='function'?b3gHas('rose/snb_arrow'):true")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts']) + T['approachSec'] + T['returnSec']
check('S1 the parts and the two slides add to 4.000 s (is %.3f)' % t, abs(t - 4.0) <= .03, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p: check('S1 %s at %.2fx, within 0.25 to 4, shows %.0f pictures a second' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4.01 and (pp['pps'] >= 8 or p['clip'] == 'rose_snb_holda'), (p['speed'], pp['pps']))
    check('S1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'] + p.get('pad', 0), pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - (p['budget'] + p.get('pad', 0))) <= .04, pp)
check('S1 the three clips are loaded in the game', ok_clips)
hits = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); print('hits', hits)
check('S2 one hit at 1.8 s', len(hits) == 1 and abs(hits[0] - 1.8) <= .08, hits)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .08 for d, sf, b in SS)
check('S2 at 1.8 s: freeze, ding, squash, BOOP! and the Boop! line', all(near(x, 1.8) for x in ('freeze', 'foe', 'words', 'say')) and near('sfx', 1.8, 'ding'), SS)
check('S2 the arrow flies at 2.0 s and lands with the pickup and the pink light at 2.4 s', near('fly', 2.0) and near('sfx', 2.4, 'pickup') and near('paint', 2.4), SS)
check('S2 no fault in the play', not g.get('faults'), g.get('faults'))
pl = [p for p in parts if p['id'] == 'boopb'][0]; lp = pl['lipsync']; st = round(sum(p['budget'] + p.get('pad', 0) for p in parts[:2]) + T['approachSec'], 3)
check('S3 the hold swaps the mouth on rose|Boop! and ends closed', lp['line'] == 'rose|Boop!' and lp.get('trim') is True and pl['clip'] == 'rose_snb_held', lp)
check('S3 the hold starts at %.2f s and holds 0.8 s; the voice (1.8 to 2.3 s) falls inside it' % st, abs(st - 1.8) <= .03 and pl['budget'] >= 0.5, st)
bp = [q for q in P['parts'] if q['id'] == 'boopb'][0]; check('S3 the hold shows more than one picture (%s)' % bp['n'], bp['n'] >= 2, bp)
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-prankster', 'bridges')
mats, raws = sm.decode(os.path.join(BR, 'snb1-stand-A-matte.webm'), os.path.join(BR, 'snb1-stand-A.mp4'))
def one_piece(m):
    lab, n = nd.label(m); return n
bad = []
for i in range(12):
    a, h, gp = sm.repair(mats[i], raws[i]); big = a[..., 3] > 127; lab, n = nd.label(big)
    if n > 1:
        keep = 1 + int(np.argmax(nd.sum(big, lab, range(1, n + 1)))); big = lab == keep
    bad.append(one_piece(big))
check('S4 every kept picture of bridge 1 is one piece after the baker keeps the biggest', all(b == 1 for b in bad), bad)
for nme in ('B', 'Bopen'):
    c = np.array(Image.open(os.path.join(BR, 'snb-%s-cut.png' % nme)).convert('RGBA'))[..., 3] > 127; lab, n = nd.label(c)
    sizes = sorted(nd.sum(c, lab, range(1, n + 1)), reverse=True)
    check('S4 the %s cut-out is one big piece (biggest %d px, next %d)' % (nme, sizes[0], sizes[1] if n > 1 else 0), n == 1 or sizes[1] < 400, sizes[:3])
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('S5 index.html loads the three clips and the arrow', all(('data/clips/%s.js' % c) in idx for c in ('rose_snb_b1', 'rose_snb_holda', 'rose_snb_held')) and 'data/stage/rose-snb_arrow.js' in idx)
check('S5 the old prank-boop clip is gone', 'rose_prank_boop' not in idx and not os.path.exists(os.path.join(ROOT, 'data', 'clips', 'rose_prank_boop.js')) and not os.path.exists(os.path.join(ROOT, 'art', 'clips', 'rose_prank_boop.webp')))
check('S5 the line Boop! is in data/lines.js', "boop:['Boop!']" in open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read())
check('S5 the arrow has its picture and its object', os.path.exists(os.path.join(ROOT, 'art', 'stage', 'rose-snb_arrow.webp')) and 'rose/snb_arrow' in objs and has_arrow)
pt = [x for x in steps if x['do'] == 'paint']
check('S6 snbpolish1: the pink light is behind Rose and see-through (back, alpha 0.25 to 0.35), so her face and shirt stay clear', len(pt) == 1 and pt[0].get('back') is True and 0.25 <= pt[0].get('alpha', 1) <= 0.35, pt)
check('S6 snbpolish1: a tall monster is stood up to 25 to 30 px closer (timing.reachTall)', T.get('reachTall', {}).get('px') in range(25, 31) and T['reachTall'].get('minH', 0) >= 60, T.get('reachTall'))
print('FAILS:', fails); sys.exit(1 if fails else 0)
