#!/usr/bin/env python3
"""movebench/rst_test.py (rosekf10, card c-rosekf10): Rose's Rubber-Snake Toss (Prankster Skill 3, 7.0 s) as a studio assembly on Tom's keyframes (tools/clip-bake/rst_bake.py, tools/polish/rst_wire.py).
  R1 the 13 parts in order; Bridge 2 plays forward and back three times from 0.7 to 2.5 s (0.3 s each, 3.06x) and ends on A; the parts add to 7.000 s; speeds within 0.25 to 4; the schema passes;
  R2 the engine's own play (B3BENCH.golden): one hit at 3.6 s with freeze, squash, thud and camera punch; the snake flies 2.9 to 3.6 s and lands at 3.6 s; the guard pills drop at 4.0 s; both lines are said at 3.0 s and 4.4 s; no fault;
  R3 the mouth: both talk parts swap the two pictures of rose_rst_held on their line and end closed; SNAAAKE! 3.0 to 4.4 s, It's FAKE! 4.4 to 5.4 s;
  R4 the pictures: the matte keeps the snake's nose on Bridge 2 pictures 4 to 6 (at least 85 percent of the video's green), and after the release no snake-green is left in Bridge 3 pictures 5 to 13 (nothing doubles with the game-drawn snake);
  R5 index.html loads the seven clips and the snake, the snake has its picture and object, both lines are in data/lines.js.
Usage (repo root): python3 -I tools/movebench/rst_test.py. Prints FAILS: [] when all pass."""
import os, sys, json, importlib.util, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
import numpy as np
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:rubber_snake_toss'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-rubber-snake-toss.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; objs = A['stage']['objects']; T = A['timing']
check('R1 the parts in order', [p['id'] for p in parts] == ['b1', 'w1', 'w2', 'w3', 'w4', 'w5', 'w6', 'b3pre', 'b3post', 'talk1', 'talk2', 'b4', 'stand'], [p['id'] for p in parts])
check('R1 Bridge 2 is six 0.3 s halves, backward on the even ones, so it ends on A', [p['id'] for p in parts if p.get('reverse')] == ['w2', 'w4', 'w6'] and all(p['clip'] == 'rose_rst_b2' and abs(p['budget'] - .3) < 1e-6 for p in parts if p['id'].startswith('w')))
check('R1 all parts at home, she stays put', all(p['at'] == 'home' for p in parts) and T['approach'] == 'stay')
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('R1 the assembly passes the move file schema', not E, E)
St = {x.get('id') or x['do']: x for x in A['stage']['steps']}
fl = [x for x in A['stage']['steps'] if x['do'] == 'fly'][0]; pp_ = [x for x in A['stage']['steps'] if x['do'] == 'pop' and x['asset'] == 'rose/rst_snake'][0]
check('R6 the snake leaves the near hand tip at knee height (rosesize1: [38, 41] x99/83; body.hand = %s) and flies low (arc %s px, at most 25)' % (spec['live']['body'].get('hand'), fl.get('arc')), fl['from'] == 'hand' and spec['live']['body']['hand'] == [45.3, 48.9] and 0 < fl['arc'] <= 25, fl)
check('R6 it lands on the grass in front of the monsters (foes_floor), never on a monster body (target or target_feet)', fl['to'] == 'foes_floor' and pp_['on'] == 'foes_floor', (fl['to'], pp_['on']))
check('R6 it lies flat: turned 90 degrees, width squashed 0.55 to 0.65, held to the fade at 6.2 to 6.8 s', pp_.get('rot') == 90 and .55 <= pp_.get('flat', 0) <= .65 and abs(pp_['at'] + pp_['hold'] + pp_['fade'] - 6.8) <= .05 or abs(pp_['at'] + pp_['hold'] - 6.2) <= .05, pp_)
sx = [x for x in A['stage']['steps'] if x['do'] == 'status']
check('R6 the Guard Stance strip beat is held to 4.0 s (status step with strip)', len(sx) == 1 and sx[0].get('strip') is True and abs(sx[0]['at'] - 4.0) < .01, sx)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000)}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    ok_clips = pg.evaluate("()=>['b1','b2','b3pre','b3post','b4','stand','held'].every(c=>!!BCLIPS['rose_rst_'+c])")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts'])
check('R1 the parts add to 7.000 s (is %.3f)' % t, abs(t - 7.0) <= .04, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p and not p.get('lipsync'): check('R1 %s at %.2fx, within 0.25 to 4, shows %.0f pictures a second' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4.01 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    check('R1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'] + p.get('pad', 0), pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - (p['budget'] + p.get('pad', 0))) <= .04, pp)
starts = {}; c = 0.0
for p in P['parts']: starts[p['id']] = c; c += p['dur'] + p['pad']
check('R1 Bridge 2 runs 0.7 to 2.5 s (starts %.2f, w6 ends %.2f)' % (starts['w1'], starts['w6'] + .3), abs(starts['w1'] - .7) <= .03 and abs(starts['w6'] + .3 - 2.5) <= .04, starts)
check('R1 the release part starts at 2.9 s and the talk parts at 3.0 and 4.4 s', abs(starts['b3post'] - 2.9) <= .03 and abs(starts['talk1'] - 3.0) <= .03 and abs(starts['talk2'] - 4.4) <= .03 and abs(starts['b4'] - 5.4) <= .03, starts)
check('R1 the seven clips are loaded in the game', ok_clips)
hits = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); print('hits', hits)
check('R2 the Racket hits every monster of the row (%d) at 3.6 s, none at another time' % len(hits), len(hits) >= 1 and all(abs(h - 3.6) <= .08 for h in hits), hits)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .08 for d, sf, b in SS)
check('R2 at 3.6 s: freeze, squash, thud and the camera punch', all(near(x, 3.6) for x in ('freeze', 'foe', 'punch')) and near('sfx', 3.6, 'thud'), SS)
check('R2 the snake flies from 2.9 s and lands (pop) at 3.6 s', near('fly', 2.9) and near('pop', 3.6), SS)
check('R2 the guard pills drop at 4.0 s (status step)', near('status', 4.0), SS)
check('R2 SNAAAKE! at 3.0 s and It\'s FAKE! at 4.4 s', near('say', 3.0) and near('say', 4.4), SS)
check('R2 no fault in the play', not g.get('faults'), g.get('faults'))
for pid, line, st, en in (('talk1', 'rose|SNAAAKE!', 3.0, 4.4), ('talk2', "rose|It's FAKE!", 4.4, 5.4)):
    p = [q for q in parts if q['id'] == pid][0]; lp = p['lipsync']
    check('R3 %s swaps the mouth on %s, ends closed, holds %.1f s' % (pid, line, en - st), lp['line'] == line and lp.get('trim') is True and p['clip'] == 'rose_rst_held' and abs(lp['hold'] - (en - st)) < .02 and lp['sec'] <= lp['hold'], lp)
    bp = [q for q in P['parts'] if q['id'] == pid][0]; check('R3 %s shows more than one picture (%s)' % (pid, bp['n']), bp['n'] >= 2, bp)
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
rb = load('rst_bake', 'tools/clip-bake/rst_bake.py'); work = tempfile.mkdtemp(prefix='rsttest')
K2, R2 = rb.decode(work, 'rst2-A-A2'), rb.raw_frames(work, 'rst2-A-A2'); K3 = rb.decode(work, 'rst3-A-B')
ratios = []
for j in (4, 5, 6):
    kept = rb.repair(rb.load('%s/k%04d.png' % (K2, j + 1)), rb.load('%s/f%02d.png' % (R2, j + 1)))[0]
    ratios.append(int(rb.lime(kept).sum()) / max(1, int(rb.lime(rb.load('%s/f%02d.png' % (R2, j + 1))).sum())))
check('R4 Bridge 2 pictures 4 to 6 keep the snake (green kept %s of the video)' % [round(r, 2) for r in ratios], all(r >= .85 for r in ratios), ratios)
left = [int(rb.lime(rb.biggest(rb.erase_green(rb.load('%s/k%04d.png' % (K3, j + 1)))[0])).sum()) for j in range(5, 14)]
check('R4 no snake-green is left in Bridge 3 pictures 5 to 13 %s' % left, sum(left) == 0, left)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('R5 index.html loads the seven clips and the snake', all(('data/clips/rose_rst_%s.js' % c) in idx for c in ('b1', 'b2', 'b3pre', 'b3post', 'b4', 'stand', 'held')) and 'data/stage/rose-rst_snake.js' in idx)
ln = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('R5 both lines are in data/lines.js', "snake_shout:['SNAAAKE!']" in ln and 'snake_fake:["It\'s FAKE!"]' in ln)
check('R5 the snake has its picture and object', os.path.exists(os.path.join(ROOT, 'art', 'stage', 'rose-rst_snake.webp')) and 'rose/rst_snake' in objs)
print('FAILS:', fails); sys.exit(1 if fails else 0)
