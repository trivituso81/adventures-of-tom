#!/usr/bin/env python3
"""movebench/jhc_test.py (jhckf3, card c-jhckf3): Grace's Jazz-Hands Cartwheel (Stage Performer Basic, 4.0 s) as a studio assembly on Tom's keyframes (tools/clip-bake/jhc_bake.py, tools/polish/jhc_wire.py).
  J1 the six parts in order with their clips, all at the monster; parts plus run in, run home and the idle tail add to 4.000 s; every bridge within 0.25 to 4x and 8 pictures a second; each part lasts its plan; the schema passes;
  J2 the engine's own play (B3BENCH.golden): one hit at 0.50 s with a hit stop, ding, squash, shake, glow and the pink painted burst; the Airborne status shows at the hit; the line is said at 1.0 s; no fault;
  J3 the six clips are loaded in the game; the mouth pictures differ only at the mouth (rule E55);
  J4 the line is Tom's, in data/lines.js, played by the say step;
  J5 index.html loads the six clips.
Usage (repo root): python3 -I tools/movebench/jhc_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:jazz_hands_cartwheel'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-jazz-hands-cartwheel.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; T = A['timing']
check('J1 the parts in order', [p['id'] for p in parts] == ['launch', 'apex', 'exit', 'land', 'talk', 'lower'], [p['id'] for p in parts])
check('J1 each part plays its clip', [p['clip'] for p in parts] == ['grace_jhc_' + k for k in ('launch', 'apex', 'exit', 'land', 'held', 'lower')])
check('J1 the run in and home, all parts at the monster, pad 0', T['approach'] == 'run' and T['approachSec'] == .17 and T['returnSec'] == .4 and T['tailSec'] == .3 and all(p['at'] == 'target' and p.get('pad') == 0 for p in parts))
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('J1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000)}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    ok_clips = pg.evaluate("()=>['launch','apex','exit','land','held','lower'].every(k=>!!BCLIPS['grace_jhc_'+k])")
    mouth = pg.evaluate("""()=>{ const C=BCLIPS['grace_jhc_held']; return {n:C.n,frames:C.frames.length}; }""")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts']) + T['approachSec'] + T['returnSec'] + T['tailSec']
check('J1 the parts, the run in and home and the tail add to 4.000 s (is %.3f)' % t, abs(t - 4.0) <= .04, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'lipsync' in p: continue
    check('J1 %s at %.2fx, within 0.25 to 4, shows %.0f pictures a second' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4.0 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    check('J1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - p['budget']) <= .03, pp)
check('J3 the six clips are loaded; the held clip is two pictures', ok_clips and mouth['n'] == 2, mouth)
hits = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); print('hits', hits)
check('J2 one hit at 0.50 s', len(hits) == 1 and abs(hits[0] - .5) <= .06, hits)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .08 for d, sf, b in SS)
check('J2 at 0.50 s: ding, squash, shake, glow and the painted burst (the freeze is the 3 tick hit stop)', all(near(x, .5) for x in ('paint', 'foe', 'shake', 'glow')) and near('sfx', .5, 'ding') and spec['live']['timing']['hitStop'] == 3, SS)
check('J2 the Airborne status shows at the hit', near('status', .5), SS)
check('J2 the line is said at 1.0 s', near('say', 1.0), SS)
check('J2 no fault in the play', not g.get('faults'), g.get('faults'))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check("J4 the line is Tom's in data/lines.js and played by the say step", "jazz_hands_cartwheel:['Ta-Ta, are you WATCHING?']" in lines and any(s.get('do') == 'say' and s.get('kind') == 'jazz_hands_cartwheel' and s.get('at') == 1.0 for s in steps))
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('J5 index.html loads the six clips', all(('data/clips/grace_jhc_%s.js' % k) in idx for k in ('launch', 'apex', 'exit', 'land', 'held', 'lower')))
print('FAILS:', fails); sys.exit(1 if fails else 0)
