#!/usr/bin/env python3
"""movebench/fse_test.py (fsekf3, card c-fsekf3): Grace's Five-Six-Seven-Eight! (Stage Performer Skill 1, 5.0 s) as a studio assembly on Tom's four bridges (tools/clip-bake/fse_bake.py, tools/polish/fse_wire.py).
  F1 the eleven parts in order with their clips; parts plus run in, run home and the standing hold add to 5.000 s; speeds within 0.25 to 4; each part lasts its plan; the schema passes; no part is a prop (0 props, no stage objects);
  F2 the engine's own play (B3BENCH.golden): one hit at 2.2 s with a freeze, ding, squash, shake, punch-in and the painted burst; the claps tick at 0.9, 1.3 and 1.7 s; no fault;
  F3 the ten clips are loaded in the game; the baked picture counts match the picks (11, 6, 6, 3, 3, 14, 14, 8, 15, 5);
  F4 the line Five, six, seven, EIGHT! is in data/lines.js under grace, one say step at 0.7 s, seven parts (fsekf4: the kick too) carry the count-word mouth swap (talk windows) and each talk clip has the same picture count as its closed clip; no recording was added;
  F5 index.html loads the ten clips; F6 (fsekf4) the burst is on her kicked slipper, EIGHT opens at 1.95 s, the stand-off is 20 px back; the rules still have the turn-bar swap (effects damage + swapGap 25) and no prop is held.
Usage (repo root): python3 -I tools/movebench/fse_test.py. Prints FAILS: [] when all pass."""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:five_six_seven_eight'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-five-six-seven-eight.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']; T = A['timing']
CL = ('stand', 'clap', 'clap', 'clap', 'clap', 'clap', 'holdb', 'kick', 'holdc', 'land', 'holdi')
check('F1 the parts in order', [p['id'] for p in parts] == ['stand', 'clap1', 'clap2', 'clap3', 'clap4', 'clap5', 'holdb', 'kick', 'holdc', 'land', 'holdi'], [p['id'] for p in parts])
check('F1 each part plays its clip', [p['clip'] for p in parts] == ['grace_fse_' + k for k in CL])
check('F1 the run in and home, all parts at the monster, only the two back passes reversed, no prop', T['approach'] == 'run' and T['approachSec'] == .45 and T['returnSec'] == .4 and T['tailSec'] == .5 and all(p['at'] == 'target' for p in parts)
      and [p['id'] for p in parts if p.get('reverse')] == ['clap2', 'clap4'] and not objs)
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('F1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000)}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    N = pg.evaluate("()=>Object.fromEntries(['stand','clap','clapo','holdb','holdbo','kick','kicko','holdc','land','holdi'].map(k=>[k,BCLIPS['grace_fse_'+k]?BCLIPS['grace_fse_'+k].n:-1]))")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts']) + T['approachSec'] + T['returnSec'] + T['tailSec']
check('F1 the parts, the run in and home and the hold add to 5.000 s (is %.3f)' % t, abs(t - 5.0) <= .04, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    check('F1 %s at %.2fx, within 0.25 to 4' % (p['id'], p['speed']), .25 <= p['speed'] <= 4.01, (p['speed'], pp['pps']))
    check('F1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'] + p.get('pad', 0), pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - (p['budget'] + p.get('pad', 0))) <= .04, pp)
check('F3 the ten clips are loaded with the picked picture counts', N == {'stand': 11, 'clap': 6, 'clapo': 6, 'holdb': 3, 'holdbo': 3, 'kick': 14, 'kicko': 14, 'holdc': 8, 'land': 15, 'holdi': 5}, N)
hits = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); print('hits', hits)
check('F2 one hit at 2.2 s', len(hits) == 1 and abs(hits[0] - 2.2) <= .08, hits)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .08 for d, sf, b in SS)
check('F2 at 2.2 s: freeze, ding, squash, shake, punch-in and the painted burst', all(near(x, 2.2) for x in ('freeze', 'foe', 'shake', 'punch', 'paint')) and near('sfx', 2.2, 'ding'), SS)
check('F2 the claps tick at 0.9, 1.3 and 1.7 s', all(near('sfx', x, 'select') for x in (.9, 1.3, 1.7)), SS)
check('F2 no fault in the play', not g.get('faults'), g.get('faults'))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('F4 the line is in data/lines.js under grace', "five_six_seven_eight:['Five, six, seven, EIGHT!']" in lines)
says = [s for s in steps if s['do'] == 'say']
check('F4 one say step at 0.7 s with the kind five_six_seven_eight', len(says) == 1 and says[0]['at'] == .7 and says[0]['kind'] == 'five_six_seven_eight', says)
tk = [p for p in parts if 'talk' in p]
check('F4 seven parts carry the count-word mouth swap (clap1 to clap5, holdb and the kick, fsekf4) with four windows each', len(tk) == 7 and all(len(p['talk']['windows']) == 4 and p['talk']['at'] == .7 for p in tk), [p['id'] for p in tk])
check('F4 each open-mouth copy has the picture count of its closed clip', all(N[p['talk']['clip'].replace('grace_fse_', '')] == N[p['clip'].replace('grace_fse_', '')] for p in tk), N)
check('F4 no recording was added for the line (no mp3 in the baked clips for it)', 'Five, six, seven, EIGHT' not in open(os.path.join(ROOT, 'data', 'voice-clips.js'), encoding='utf-8').read(5000000))
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('F5 index.html loads the ten clips', all(('data/clips/grace_fse_%s.js' % k) in idx for k in ('stand', 'clap', 'clapo', 'holdb', 'holdbo', 'kick', 'kicko', 'holdc', 'land', 'holdi')))
# F6 fsekf4 (Tom 12-11 11:20, t-fsewatch): the burst is at her kicked slipper, EIGHT opens at 1.95 s, the stand-off is 20 px farther back on a tall monster
kp = [p for p in parts if p['id'] == 'kick'][0]; K = kp.get('talk') or {}
check('F6 the kick has the open-mouth copy, and the EIGHT window opens 1.25 s into the line (1.95 s of the move)', K.get('clip') == 'grace_fse_kicko' and [1.25, 1.5] in K.get('windows', []) and abs(K.get('at', 0) + 1.25 - 1.95) < 1e-6, K)
bp = [x for x in spec['live']['assembly']['stage']['steps'] if x.get('do') == 'paint'][0]
check('F6 the painted burst is on her strike-slot feet, 34 px up and toward the monster, not on the monster', bp.get('on') == 'stand_feet' and bp.get('dx', 0) < 0 and bp.get('dy', 0) < 0, bp)
rt = spec['live']['assembly']['timing'].get('reachTall') or {}
check('F6 a tall monster has her stand 20 px farther back (reachTall px -20)', rt.get('px') == -20 and rt.get('minH', 0) >= 60, rt)
kit = open(os.path.join(ROOT, 'data', 'b3-kit-grace.js'), encoding='utf-8').read()
check('F5 the rules keep the turn-bar swap (damage then swapGap 25)', "effects:[{op:'damage'},{op:'swapGap',max:25}]" in kit.split('B3_SKILLS.five_six_seven_eight')[1][:400])
print('FAILS:', fails); sys.exit(1 if fails else 0)
