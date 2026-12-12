#!/usr/bin/env python3
"""movebench/srb_test.py (srbkf3, card c-srbkf3): Grace's Showstopper Ringmaster Belt (Stage Performer Skill 3, 7.0 s) as a studio assembly on Tom's three bridges (tools/clip-bake/srb_bake.py, tools/polish/srb_wire.py).
  F1 the five parts in order with their clips; parts add to 7.000 s with approach stay; speeds within 0.25 to 4; each part lasts its plan; the schema passes;
  F2 the engine's own play (B3BENCH.golden): the hit at 3.9 s on every monster with a ding, squash, shake and the painted ring burst; the two lights and the dim are drawn; no fault;
  F3 the five clips and the spotlight are loaded with the baked picture counts (15, 2, 12, 14, 34); the spotlight is a prop with its own transparency;
  F4 both lines are in data/lines.js under grace, two say steps (0.7 s and 3.3 s), the A held part is a lip sync on two stills ending closed; no recording was added;
  F5 index.html loads the five clips and the spotlight; the rules keep Dazzled and the turn-bar pull of 15 and the move holds no prop of its own (the brush is in the video).
Usage (repo root): python3 -I tools/movebench/srb_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:showstopper_ringmaster_belt'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-showstopper-ringmaster-belt.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; T = A['timing']
check('F1 the parts in order with their clips', [p['id'] for p in parts] == ['intro', 'holda', 'turn', 'holdb', 'lower'] and [p['clip'] for p in parts] == ['grace_srb_' + k for k in ('intro', 'holda', 'turn', 'holdb', 'lower')], [p['id'] for p in parts])
check('F1 she stays at home (approach stay), every part at home', T['approach'] == 'stay' and all(p['at'] == 'home' for p in parts))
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
    N = pg.evaluate("()=>Object.fromEntries(['intro','holda','turn','holdb','lower'].map(k=>[k,BCLIPS['grace_srb_'+k]?BCLIPS['grace_srb_'+k].n:-1]))")
    S = pg.evaluate("()=>{const a=B3G.A['grace/srb_spot'];return a&&a.D?{kind:a.D.kind,bg:a.D.bg,n:a.D.n}:null}")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts'])
check('F1 the parts add to 7.000 s (is %.3f)' % t, abs(t - 7.0) <= .04, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p: check('F1 %s at %.2fx, within 0.25 to 4' % (p['id'], p['speed']), .25 <= p['speed'] <= 4.01, p['speed'])
    check('F1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - (p['budget'] + p.get('pad', 0))) <= .05, pp)
check('F3 the five clips are loaded with the baked picture counts', N == {'intro': 15, 'holda': 2, 'turn': 12, 'holdb': 14, 'lower': 34}, N)
check('F3 the spotlight is a baked prop with its own transparency', S and S['kind'] == 'prop' and S['bg'] == 'alpha', S)
hits = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); print('hits', hits)
check('F2 the hit lands at 3.9 s on every monster (a row move: one hit beat each, all at the same moment)', len(hits) >= 1 and all(abs(h - 3.9) <= .08 for h in hits), hits)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .08 for d, sf, b in SS)
check('F2 at 3.9 s: ding, squash, shake, glow and the painted burst', all(near(x, 3.9) for x in ('foe', 'shake', 'glow', 'paint')) and near('sfx', 3.9, 'ding'), SS)
check('F2 the dim at 3.2 s, the two lights at 3.3 s and the lit monsters at 3.9 s', near('dim', 3.2) and sum(1 for d, sf, b in SS if d == 'fly' and abs(b - 3.3) <= .08) == 2 and near('pop', 3.9), SS)
check('F2 no fault in the play', not g.get('faults'), g.get('faults'))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('F4 both lines are in data/lines.js under grace', "showstopper_intro:['Ladies and gentlemen... and MONSTERS!']" in lines and "showstopper_laaa:['Laaaa!']" in lines)
says = [(s['at'], s['kind']) for s in steps if s['do'] == 'say']
check('F4 two say steps: the intro at 0.7 s and Laaaa at 3.3 s', sorted(says) == [(0.7, 'showstopper_intro'), (3.3, 'showstopper_laaa')], says)
ha = [p for p in parts if p['id'] == 'holda'][0]; lp = ha.get('lipsync') or {}
check('F4 the A held part is a lip sync of two stills with nine windows, the last ending before the hold ends (ends closed)', lp.get('line') == 'grace|Ladies and gentlemen... and MONSTERS!' and len(lp.get('windows', [])) == 9 and lp['windows'][-1][1] < lp['hold'], lp)
check('F4 no recording was added for either line', 'MONSTERS!' not in open(os.path.join(ROOT, 'data', 'voice-clips.js'), encoding='utf-8').read(5000000))
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('F5 index.html loads the five clips and the spotlight', all(('data/clips/grace_srb_%s.js' % k) in idx for k in ('intro', 'holda', 'turn', 'holdb', 'lower')) and 'data/stage/grace-srb_spot.js' in idx)
kit = open(os.path.join(ROOT, 'data', 'b3-kit-grace.js'), encoding='utf-8').read().split('B3_SKILLS.showstopper_ringmaster_belt=')[1][:700]
check('F5 the rules keep damage, Dazzled and the turn-bar pull of 15', "{op:'damage'}" in kit and "id:'dazzled'" in kit and "{op:'pull',n:15" in kit, kit[:400])
print('FAILS:', fails); sys.exit(1 if fails else 0)
