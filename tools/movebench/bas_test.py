#!/usr/bin/env python3
"""movebench/bas_test.py (rosekf11, card c-rosekf11): Rose's Backup-Lamby Bait & Switch, turn 1 (Prankster Skill 4, 7.0 s) as a studio assembly on Tom's keyframes (tools/clip-bake/bas_bake.py, tools/polish/bas_wire.py).
  B1 the 8 parts in order, all at home, adding to 7.000 s with the planned starts (line 0.5, release picture 2.35, C hold 3.5, b4 5.6); speeds within 0.25 to 4; the schema passes; turn 2 (later) untouched;
  B2 the engine's own play (B3BENCH.golden): the line at 0.5 s, the lamb flies 2.35 and lands 3.0 s (thud), SHHHH... at 3.6 s, the puff at 4.8 s, the ghost step at 5.0 s, no hit, no fault;
  B3 the mouth: holda swaps the two pictures of rose_bas_holda on the line, ends closed, 0.5 to 2.1 s;
  B4 the pictures: after the release no lamb-white is left out at the left in Bridge 2 pictures 12 to 18 (no second lamb with the game-drawn one);
  B5 index.html loads the eight clips, the lamb has its picture and object (placeholder until bst-prop-backuplambysit lands), the line is in data/lines.js.
Usage (repo root): python3 -I tools/movebench/bas_test.py. Prints FAILS: [] when all pass."""
import os, sys, json, importlib.util, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:backup_lamby_bait_and_switch'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-backup-lamby-bait-and-switch.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; objs = A['stage']['objects']
check('B1 the parts in order', [p['id'] for p in parts] == ['b1', 'holda', 'b2', 'holdb', 'b3', 'holdc', 'b4', 'stand'], [p['id'] for p in parts])
check('B1 all parts at home, she stays put, no hit', all(p['at'] == 'home' for p in parts) and A['timing']['approach'] == 'stay' and A['timing']['hits'] == [3.02])
check('B1 turn 2 (later) is the leap-out, untouched', A['later']['parts'][0]['clip'] == 'rose_prank_leapout' and A['later']['budget'] == 5.5)
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('B1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000)}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    ok_clips = pg.evaluate("()=>['b1','holda','b2','holdb','b3','holdc','b4','stand'].every(c=>!!BCLIPS['rose_bas_'+c])")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts'])
check('B1 the parts add to 7.000 s (is %.3f)' % t, abs(t - 7.0) <= .04, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p: check('B1 %s at %.2fx, within 0.25 to 4' % (p['id'], p['speed']), .25 <= p['speed'] <= 4.01, p)
    check('B1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'] + p.get('pad', 0), pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - (p['budget'] + p.get('pad', 0))) <= .04, pp)
starts = {}; c = 0.0
for p in P['parts']: starts[p['id']] = c; c += p['dur'] + p['pad']
check('B1 starts: holda 0.5, b2 2.1, b3 3.0, holdC 3.5, b4 5.6', all(abs(starts[k] - v) <= .04 for k, v in (('holda', .5), ('b2', 2.1), ('b3', 3.0), ('holdc', 3.5), ('b4', 5.6))), starts)
check('B1 the eight clips are loaded in the game', ok_clips)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .08 for d, sf, b in SS)
_st = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-backup-lamby-bait-and-switch.json')))['live']['assembly']['stage']['steps']
_fly = [x for x in _st if x['do'] == 'fly'][0]; _pop = [x for x in _st if x['do'] == 'pop' and x.get('while_ghost')]
check('B2 bait2: the lamb flies on a flat arc (no turns), ends on the floor in front of the monsters where it then sits (same dx, sit)', 'turns' not in _fly and _fly['to'] == 'foes_floor' and _fly.get('sit') is True and len(_pop) == 1 and _pop[0]['on'] == 'foes_floor' and _pop[0]['dx'] == _fly['dx'] and _pop[0].get('sit') is True and _pop[0]['at'] == 3.02, (_fly, _pop))
check('B2 the line at 0.5 s', near('say', .5), SS)
check('B2 the lamb flies from 2.42 s and lands (thud) at 3.02 s', near('fly', 2.42) and near('sfx', 3.02, 'thud'), SS)
check('B2 SHHHH... at 3.6 s, the puff at 4.8 s, the ghost at 5.0 s', near('words', 3.6) and near('pop', 4.8) and near('ghost', 5.0), SS)
hits = [b for b in g['beats'] if b['b'] == 'hit']
check('B2 no hit in turn 1', not hits, hits)
check('B2 no fault in the play', not g.get('faults'), g.get('faults'))
lp = [q for q in parts if q['id'] == 'holda'][0]['lipsync']
check('B3 holda swaps the mouth on the line, ends closed, holds 1.6 s from 0.5 s', lp['line'] == 'rose|Shh, stay put, Lamby!' and lp.get('trim') is True and abs(lp['hold'] - 1.6) < .02 and lp['sec'] <= lp['hold'], lp)
bp = [q for q in P['parts'] if q['id'] == 'holda'][0]; check('B3 holda shows more than one picture (%s)' % bp['n'], bp['n'] >= 2, bp)
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
bb = load('bas_bake', 'tools/clip-bake/bas_bake.py'); work = tempfile.mkdtemp(prefix='bastest')
K2 = bb.decode(work, 'bas2-A-B')
left = []
for j in range(bb.RELEASE, 19):
    f = bb.erase_lamb(bb.biggest(bb.load('%s/k%04d.png' % (K2, j + 1))))[0]; left.append(int(bb.cream(f)[:, :280].sum()))
check('B4 no lamb-white is left out at the left in Bridge 2 pictures 12 to 18 %s' % left, max(left) <= 400, left)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('B5 index.html loads the eight clips', all(('data/clips/rose_bas_%s.js' % c) in idx for c in ('b1', 'holda', 'b2', 'holdb', 'b3', 'holdc', 'b4', 'stand')))
ln = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('B5 the line is in data/lines.js', "bait_lob:['Shh, stay put, Lamby!']" in ln)
check('B5 the lamb has its picture and object', 'rose/backuplamby' in objs and os.path.exists(os.path.join(ROOT, 'art', 'stage', 'rose-backuplamby.webp')))
print('FAILS:', fails); sys.exit(1 if fails else 0)
