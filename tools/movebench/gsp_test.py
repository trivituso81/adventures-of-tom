#!/usr/bin/env python3
"""movebench/gsp_test.py (gspkf4, card c-gspkf4): Grace's Good-Scrunchie Pirouette (Stage Performer Skill 4, 7.0 s) as a studio assembly on Tom's three bridges (tools/clip-bake/gsp_bake.py, tools/polish/gsp_wire.py).
  F1 the five parts in order with their clips; parts add to 7.000 s with approach stay; speeds within 0.25 to 4; each part lasts its plan; the schema passes;
  F2 the engine's own play (B3BENCH.golden): no hit beat (a self buff), the Poise glow and the painted sparkles at 2.9 s, the status step at 2.95 s, the turn icon contact at 5.4 s; no fault;
  F3 the five clips are loaded with the baked picture counts (14, 2, 33, 2, 35: every picture of the spin and of the return is kept);
  F4 both lines are in data/lines.js under grace, two say steps (0.7 s and 3.4 s), both held parts are lip syncs on two stills ending closed; no recording was added;
  F6 (gspkf5) the return clip's last pictures carry open eyes; a fork status pill is not cut to ten letters;
  F7 (gspkf6) the move is marked finished by Tom (12-11 14:01) at the file's own revision;
  F5 index.html loads the five clips; the rules keep Poise and the turn-bar pull of 30 and the move holds no prop of its own (the scrunchie is in the video).
Usage (repo root): python3 -I tools/movebench/gsp_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:good_scrunchie_pirouette'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-good-scrunchie-pirouette.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; T = A['timing']
check('F1 the parts in order with their clips', [p['id'] for p in parts] == ['intro', 'holda', 'turn', 'holdb', 'lower'] and [p['clip'] for p in parts] == ['grace_gsp_' + k for k in ('intro', 'holda', 'turn', 'holdb', 'lower')], [p['id'] for p in parts])
check('F1 she stays at home (approach stay), every part at home', T['approach'] == 'stay' and all(p['at'] == 'home' for p in parts))
check('F1 a self buff: noHit, contact is the Poise status step at 2.95 s, the turn-bar jump is a status step with pull at 5.4 s', spec['live']['timing'].get('noHit') is True and spec['live']['timing']['contact'] == {'step': 'poise'} and [(s['at'], s.get('pull')) for s in steps if s.get('id') == 'jump'] == [(5.4, True)])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('F1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    N = pg.evaluate("()=>Object.fromEntries(['intro','holda','turn','holdb','lower'].map(k=>[k,BCLIPS['grace_gsp_'+k]?BCLIPS['grace_gsp_'+k].n:-1]))")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts'])
check('F1 the parts add to 7.000 s (is %.3f)' % t, abs(t - 7.0) <= .04, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p: check('F1 %s at %.2fx, within 0.25 to 4' % (p['id'], p['speed']), .25 <= p['speed'] <= 4.01, p['speed'])
    check('F1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - (p['budget'] + p.get('pad', 0))) <= .05, pp)
check('F3 the five clips are loaded with the baked picture counts (all 33 spin and all 35 return pictures kept)', N == {'intro': 14, 'holda': 2, 'turn': 33, 'holdb': 2, 'lower': 35}, N)
hits = [b for b in g['beats'] if b['b'] == 'hit']
check('F2 no hit beat on a monster (a self buff)', not hits, hits)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .08 for d, sf, b in SS)
check('F2 at 2.9 s: the Poise glow, the painted sparkles and the ding; the status step at 2.95 s', near('glow', 2.9) and near('paint', 2.9) and near('sfx', 2.9, 'ding') and near('status', 2.95), SS)
check('F2 two status steps: the Poise arrow at 2.95 s and the turn-bar jump at 5.4 s', near('status', 2.95) and near('status', 5.4), SS)
check('F2 no fault in the play', not g.get('faults'), g.get('faults'))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('F4 both lines are in data/lines.js under grace', "good_scrunchie_mine:['My good scrunchie.']" in lines and "good_scrunchie_never:['Never fails.']" in lines)
says = [(s['at'], s['kind']) for s in steps if s['do'] == 'say']
check('F4 two say steps: the first line at 0.7 s and Never fails at 3.4 s', sorted(says) == [(0.7, 'good_scrunchie_mine'), (3.4, 'good_scrunchie_never')], says)
for pid, line in (('holda', 'grace|My good scrunchie.'), ('holdb', 'grace|Never fails.')):
    lp = [p for p in parts if p['id'] == pid][0].get('lipsync') or {}
    check('F4 %s is a lip sync of two stills, the last window ends before the hold ends (ends closed)' % pid, lp.get('line') == line and lp.get('windows') and lp['windows'][-1][1] < lp['hold'], lp)
vc = open(os.path.join(ROOT, 'data', 'voice-clips.js'), encoding='utf-8').read(5000000)
check('F4 no recording was added for either line', 'My good scrunchie.' not in vc and 'Never fails.' not in vc)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('F5 index.html loads the five clips', all(('data/clips/grace_gsp_%s.js' % k) in idx for k in ('intro', 'holda', 'turn', 'holdb', 'lower')))
kit = open(os.path.join(ROOT, 'data', 'b3-kit-grace.js'), encoding='utf-8').read().split('B3_SKILLS.good_scrunchie_pirouette=')[1][:600]
check('F5 the rules keep Poise and the turn-bar pull of 30 and no prop of its own', "id:'poise'" in kit and "{op:'pull',n:30" in kit and 'prop' not in kit.split("short:")[0], kit[:400])
bk = open(os.path.join(ROOT, 'tools', 'clip-bake', 'gsp_bake.py'), encoding='utf-8').read()
check('F6 (gspkf5) the return clip ends on the open eyes of gsp1 picture 1 (the last two pictures at full share), nothing is generated', 'def open_eyes' in bk and 'EYE_FADE = {-3: .6, -2: 1.0, -1: 1.0}' in bk and 'open_eyes(lower, intro[0])' in bk)
fk = open(os.path.join(ROOT, 'data', 'b3-forks.js'), encoding='utf-8').read()
check('F6 (gspkf5) a fork status pill shows the whole name (Double Turn is not cut to DOUBLE TUR)', 'short:name.toUpperCase(),' in fk and 'slice(0,10)' not in fk)
check('F7 (gspkf6) the move is marked finished by Tom at the file\'s own revision', (spec.get('finished') or {}).get('by') == 'tom' and spec['finished'].get('rev') == spec['rev'], spec.get('finished'))
print('FAILS:', fails); sys.exit(1 if fails else 0)
