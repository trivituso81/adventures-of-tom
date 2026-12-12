#!/usr/bin/env python3
"""movebench/ssr_test.py (rosekf25, card c-rosekf25): Rose's Supersonic Raspberry (Prankster Skill 1, 5.0 s, id move:supersonic_raspberry) as a studio assembly on Tom's keyframe bridges
(tools/clip-bake/ssr_bake.py, tools/polish/ssr_wire.py). The old two-clip build and its code-drawn ripple rings are gone (E12, Tom 12-11 17:52).
  S1 the ten parts in order with their clips; they add to 5.0 s; every bridge within 0.25 to 4x and 8 pictures a second; each part lasts its plan; the schema passes
  S2 the engine's own play (B3BENCH.golden): one hit at 1.9 s, blast 2 at 3.2 s, PBBBBBT lettering twice, a decaying shake, a punch and a knock-back at each blast, no fault
  S3 E12: no `rings`, `fly` or `pop` step, no setpiece, no objects; the whoosh sounds stay
  S4 the backward parts really play backward (back and back2 start on B and end on A; out starts on A and ends standing)
  S5 the four clips are loaded and index.html loads them; the old clips, the ripple and the Wan jobs are gone
  S6 "Nyah nyah!" is Rose's line in data/lines.js, said at 0.7 s, not baked; Pbbbbbt! is said at both blasts
Usage (repo root): python3 -I tools/movebench/ssr_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:supersonic_raspberry'; TICK = .017
CLIPS = ('in', 'lean', 'helda', 'heldb')
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-supersonic-raspberry.json'), encoding='utf-8'))
L = spec['live']; A = L['assembly']; parts = A['parts']; T = A['timing']
check('S1 the parts in order', [p['id'] for p in parts] == ['in', 'talk', 'lean', 'heldb', 'back', 'lean2', 'heldb2', 'back2', 'holda', 'out'], [p['id'] for p in parts])
check('S1 Rose stays home (approach stay)', T.get('approach') == 'stay', T)
check('S1 the budgets add to 5.0 s', abs(sum(p['budget'] for p in parts) - 5.0) <= .002, sum(p['budget'] for p in parts))
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('S1 the assembly passes the move file schema', not E, E)
check('S3 E12: no rings, fly or pop step, no objects, no set piece, no old body clip', not any(s.get('do') in ('rings', 'fly', 'pop', 'poof', 'ribbon', 'heart') for s in A['stage']['steps']) and not A['stage'].get('objects') and 'setpiece' not in A['stage'] and 'body' not in L, A['stage'])
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000),nb:base.n,f0:base.frames.indexOf(V.frames[0]),fl:base.frames.indexOf(V.frames[V.n-1])}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    ok_clips = pg.evaluate("(k)=>k.every(x=>!!BCLIPS['rose_ssr_'+x])", list(CLIPS))
    held = pg.evaluate("()=>({a:BCLIPS['rose_ssr_helda'].n,c:BCLIPS['rose_ssr_heldb'].n})")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts'])
check('S1 the parts add to 5.0 s on screen (is %.3f)' % t, abs(t - 5.0) <= .1, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'lipsync' in p or p['clip'] in ('rose_ssr_heldb', 'rose_ssr_helda'): continue
    check('S1 %s at %.2fx, within 0.25 to 4, shows %.0f pictures a second' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4.0 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    check('S1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - p['budget']) <= .06, pp)
def part(i): return [q for q in P['parts'] if q['id'] == i][0]
for b in ('back', 'back2'):
    check('S4 %s plays bridge 2 backward: starts on B, ends on A' % b, part(b)['f0'] == part(b)['nb'] - 1 and part(b)['fl'] == 0, part(b))
check('S4 lean and lean2 play forward; in forward; out backward ending standing', all(part(x)['f0'] == 0 and part(x)['fl'] == part(x)['nb'] - 1 for x in ('lean', 'lean2', 'in')) and part('out')['f0'] == part('out')['nb'] - 1 and part('out')['fl'] == 0, [part(x) for x in ('in', 'out')])
check('S5 the four clips are loaded; the mouth clip is two pictures, the held B two copies', ok_clips and held == {'a': 2, 'c': 2}, held)
SS = [(s['do'], s.get('sfx'), s.get('text'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
hits = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); print('hits', hits)
check('S2 one hit, at 1.9 s', len(hits) >= 1 and len(set(hits)) == 1 and abs(hits[0] - 1.9) <= .12, hits)
near = lambda do, at, text=None: any(d == do and (text is None or tx == text) and abs(b - at) <= .12 for d, sf, tx, b in SS)
for at in (1.9, 3.2):
    check('S2 at %.1f s: PBBBBBT lettering, shake, punch, knock-back, the line' % at, all(near(x, at) for x in ('words', 'shake', 'punch', 'foe', 'say')), SS)
check('S2 one white impact frame at 1.9 s only', near('impact', 1.9) and not near('impact', 3.2), SS)
check('S3 the whoosh sounds stay (1.65 s and 2.95 s)', near('sfx', 1.65) and near('sfx', 2.95), SS)
check('S2 no fault in the play', not g.get('faults'), g.get('faults'))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('S6 Nyah nyah! is in data/lines.js, said at 0.7 s, not baked', "ssr_tease:['Nyah nyah!']" in lines and near('say', 0.7) and not os.path.exists(os.path.join(ROOT, 'data', 'voice', 'ssr_tease.js')), '')
check('S6 Pbbbbbt! is said at both blasts', sum(1 for s in A['stage']['steps'] if s.get('do') == 'say' and s.get('kind') == 'raspberry_blow') == 2)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
wj = open(os.path.join(ROOT, 'tools', 'art-library', 'wangen-jobs.json'), encoding='utf-8').read()
check('S5 index.html loads the four clips', all(('data/clips/rose_ssr_%s.js' % k) in idx for k in CLIPS))
check('S5 the old clips, the ripple and their Wan jobs are gone', 'rose_prank_raspberry' not in idx and 'rose-raspberry.js' not in idx and 'rose-ripple' not in idx and '"rose-raspberry"' not in wj and '"stage-rose-ripple"' not in wj and not os.path.exists(os.path.join(ROOT, 'data', 'stage', 'rose-ripple.js')) and not os.path.exists(os.path.join(ROOT, 'data', 'clips', 'rose_prank_raspberry.js')))
print('FAILS:', fails); sys.exit(1 if fails else 0)
