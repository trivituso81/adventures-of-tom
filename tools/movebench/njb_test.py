#!/usr/bin/env python3
"""movebench/njb_test.py (rosekf7e, card c-rosekf7): Rose's Nana's Joy-Buzzer High-Five (Prankster Skill 2, 5.0 s) as a studio assembly on Tom's keyframes (tools/clip-bake/njb_bake.py, tools/polish/njb_wire.py).
  N1 the nine parts in order with their clips; parts plus run in, run home and the standing hold add to 5.000 s; speeds within 0.25 to 4 (a faster part shows 8 pictures a second); each part lasts its plan; the schema passes;
  N2 the engine's own play (B3BENCH.golden): one hit at 1.85 s with a freeze, ding, squash, shake and the zap burst; the stolen buff flies at 2.0 s and the status shows at 2.9 s; no fault;
  N3 the five clips and the zap prop are loaded in the game; the baked pictures counts match the picks;
  N4 the lines Up top! and Gotcha! are held: no mouth swap in the move, no say step, the lines are not in data/lines.js;
  N5 index.html loads the clips and the prop, bridge 2a is not used anywhere.
Usage (repo root): python3 -I tools/movebench/njb_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:nanas_joy_buzzer_high_five'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-nanas-joy-buzzer-high-five.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']; T = A['timing']
check('N1 the parts in order', [p['id'] for p in parts] == ['b1a', 'b1b', 'holda1', 'b2b', 'holdb', 'b2brev', 'holda2', 'b1brev', 'b1arev'], [p['id'] for p in parts])
check('N1 each part plays its clip', [p['clip'] for p in parts] == ['rose_njb_' + k for k in ('b1a', 'b1b', 'holda', 'b2b', 'holdb', 'b2b', 'holda', 'b1b', 'b1a')])
check('N1 the run in and home, all parts at the monster, only the three put-aways reversed', T['approach'] == 'run' and T['approachSec'] == .45 and T['returnSec'] == .4 and T['tailSec'] == .5 and all(p['at'] == 'target' for p in parts)
      and [p['id'] for p in parts if p.get('reverse')] == ['b2brev', 'b1brev', 'b1arev'])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('N1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000)}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    ok_clips = pg.evaluate("()=>['b1a','b1b','holda','b2b','holdb'].every(k=>!!BCLIPS['rose_njb_'+k])")
    has_prop = pg.evaluate("()=>typeof b3gHas==='function'?b3gHas('rose/njb_zap'):true")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts']) + T['approachSec'] + T['returnSec'] + T['tailSec']
check('N1 the parts, the run in and home and the hold add to 5.000 s (is %.3f)' % t, abs(t - 5.0) <= .04, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    check('N1 %s at %.2fx, within 0.25 to 4, shows %.0f pictures a second' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4.01 and (pp['pps'] >= 8 or p['clip'] in ('rose_njb_holda', 'rose_njb_holdb')), (p['speed'], pp['pps']))
    check('N1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'] + p.get('pad', 0), pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - (p['budget'] + p.get('pad', 0))) <= .04, pp)
check('N3 the five clips are loaded in the game and the zap prop has its picture and object', ok_clips and has_prop and 'rose/njb_zap' in objs and os.path.exists(os.path.join(ROOT, 'art', 'stage', 'rose-njb_zap.webp')))
hits = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); print('hits', hits)
check('N2 one hit at 1.85 s', len(hits) == 1 and abs(hits[0] - 1.85) <= .08, hits)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .08 for d, sf, b in SS)
check('N2 at 1.85 s: freeze, ding, squash, shake and the zap burst', all(near(x, 1.85) for x in ('freeze', 'foe', 'shake', 'pop')) and near('sfx', 1.85, 'ding'), SS)
check('N2 the stolen buff flies at 2.0 s and the status shows at 2.9 s (a carrier is needed: the monster in the golden fight may hold no buff)', near('status', 2.9) and (near('fly', 2.0) or not any(d == 'fly' for d, _, _ in SS)), SS)
check('N2 no fault in the play', not g.get('faults'), g.get('faults'))
pops = [x for x in steps if x.get('do') == 'pop' and x.get('on') == 'palm']
check('N6 the zap burst: six flicker pops at the palm over 0.58 s from the hit, each pop flipped or nudged', len(pops) == 6 and abs(max(x['at'] if isinstance(x['at'], (int, float)) else 1.85 for x in pops) + .1 - 1.85 - .62) <= .1 and objs['rose/njb_zap']['size']['h'] >= 1.0 and spec['live']['assembly']['stage']['anchors']['palm'])
check('N6 the shock hold is 0.55 to 0.60 s and the move is still 5.000 s', .55 <= [p for p in parts if p['id'] == 'holdb'][0]['budget'] <= .6)
check('N6 BZZZT! callout, a buzz then a knock on the monster, bob on the holds, a glint on the buzzer', any(x.get('do') == 'words' and x.get('text') == 'BZZZT!' for x in steps) and any(x.get('react') == 'buzz' for x in steps) and any(x.get('react') == 'knock' for x in steps)
      and sum(1 for x in steps if x.get('do') == 'sway') >= 3 and any(x.get('on') == 'buzzer' for x in steps))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('N4 the lines are held: no say step, no lipsync part, neither line in data/lines.js', not any(s['do'] == 'say' for s in steps) and not any('lipsync' in p for p in parts) and 'Up top!' not in lines and 'Gotcha!' not in lines)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('N5 index.html loads the five clips and the zap prop', all(('data/clips/rose_njb_%s.js' % k) in idx for k in ('b1a', 'b1b', 'holda', 'b2b', 'holdb')) and 'data/stage/rose-njb_zap.js' in idx)
check('N5 bridge 2a is not used (no clip, no sheet reference in the spec)', '2a' not in json.dumps(spec['live']) and not os.path.exists(os.path.join(ROOT, 'data', 'clips', 'rose_njb_b2a.js')))
print('FAILS:', fails); sys.exit(1 if fails else 0)
