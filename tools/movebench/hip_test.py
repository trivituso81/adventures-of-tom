#!/usr/bin/env python3
"""movebench/hip_test.py (hipkf3, card c-hipkf3): Grace's Hip-Hop Isolation Pop (Stage Performer Skill 2, 5.0 s) as a studio assembly on Tom's four bridges (tools/clip-bake/hip_bake.py, tools/polish/hip_wire.py).
  H1 the ten parts in order with their clips; parts add to 5.000 s; stays on her spot (approach stay, every part at home, no run); speeds within 0.25 to 4; the schema passes; no prop (0 props, no stage objects);
  H2 the engine's own play (B3BENCH.golden): three hit groups (each two flavor numbers, clobber and racket, at one moment) at 0.6, 1.4 and 2.2 s, each with a freeze, ding, squash, punch-in and painted burst; the stomp shakes the ground once at 2.2 s; no fault;
  H3 the twelve clips are loaded with the picked picture counts; the bridge starts match Tom's brief (stand 0.2 to 0.6, wave 0.7 to 1.4, the landing picture starts the settle part at 2.2, land 3.8 to 5.0);
  H4 the three words are in data/lines.js under grace, one say step each at 0.6, 1.3 and 2.2 s; the STOMP! mouth swap is on settle and holdc and each open copy has the picture count of its closed clip; nothing recorded;
  H5 index.html loads the twelve clips; the kit keeps three hits, Ruckus 3 and the Popped status.
Usage (repo root): python3 -I tools/movebench/hip_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:hip_hop_isolation_pop'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-hip-hop-isolation-pop.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']; T = A['timing']
CL = ('lead', 'stand', 'holda', 'wave', 'holdb', 'stomp', 'settle', 'holdc', 'land', 'holdi')
check('H1 the parts in order', [p['id'] for p in parts] == list(CL), [p['id'] for p in parts])
check('H1 each part plays its clip', [p['clip'] for p in parts] == ['grace_hip_' + k for k in CL])
check('H1 on her spot: stay, every part at home, no run, no prop', T['approach'] == 'stay' and all(p['at'] == 'home' for p in parts) and not objs and T['hits'] == [0.6, 1.4, 2.2])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('H1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000)}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    KS = ('lead', 'stand', 'holda', 'wave', 'holdb', 'stomp', 'settle', 'settleo', 'holdc', 'holdco', 'land', 'holdi')
    N = pg.evaluate("(ks)=>Object.fromEntries(ks.map(k=>[k,BCLIPS['grace_hip_'+k]?BCLIPS['grace_hip_'+k].n:-1]))", list(KS))
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts']) + T.get('approachSec', 0) + T.get('returnSec', 0) + T.get('tailSec', 0)
check('H1 the parts add to 5.000 s (is %.3f)' % t, abs(t - 5.0) <= .04, t)
starts = {}; acc = 0.0
for q in P['parts']: starts[q['id']] = acc; acc += q['dur'] + q['pad']
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    check('H1 %s at %.2fx, within 0.25 to 4, %.1f pictures a second' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4.01 and (p['speed'] <= 1.5 or pp['pps'] >= 8), (p['speed'], pp['pps']))
    check('H1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - p['budget']) <= .04, pp)
want = {'stand': .2, 'wave': .7, 'land': 3.8}
check('H3 bridge starts: stand 0.2, wave 0.7, land 3.8 s', all(abs(starts[k] - v) <= .04 for k, v in want.items()), starts)
land_t = starts['settle']
check('H3 the far foot lands on the first picture of settle, a part boundary, at 2.2 s (is %.3f)' % land_t, abs(land_t - 2.2) <= .03, land_t)
check('H3 the twelve clips are loaded with the picked picture counts', N == {'lead': 3, 'stand': 11, 'holda': 3, 'wave': 19, 'holdb': 3, 'stomp': 10, 'settle': 10, 'settleo': 10, 'holdc': 8, 'holdco': 8, 'land': 15, 'holdi': 8}, N)
allh = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); hits = sorted(set(allh)); print('hit beats', allh)   # the kit has two flavors (clobber, racket): each hit group lands as two numbers at one moment
check('H2 three hit groups at 0.6, 1.4 and 2.2 s, two flavor numbers each', len(hits) == 3 and len(allh) == 6 and all(abs(a - b) <= .08 for a, b in zip(hits, (.6, 1.4, 2.2))), hits)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .08 for d, sf, b in SS)
check('H2 at each hit: freeze, ding, squash, punch-in and the painted burst', all(near(x, h) for h in (.6, 1.4, 2.2) for x in ('freeze', 'foe', 'punch', 'paint')) and all(near('sfx', h, 'ding') for h in (.6, 1.4, 2.2)), SS)
check('H2 the stomp shakes the ground once at 2.2 s', sum(1 for d, _, b in SS if d == 'shake') == 1 and near('shake', 2.2), SS)
check('H2 no fault in the play', not g.get('faults'), g.get('faults'))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('H4 the three words are in data/lines.js under grace', all(x in lines for x in ("hip_pop:['Pop!']", "hip_wave:['Wave!']", "hip_stomp:['STOMP!']")))
says = [(s['at'], s['kind']) for s in steps if s['do'] == 'say']
check('H4 one say step each at 0.6, 1.3 and 2.2 s', says == [(0.6, 'hip_pop'), (1.3, 'hip_wave'), (2.2, 'hip_stomp')], says)
tk = [p for p in parts if 'talk' in p]
check('H4 the STOMP! mouth swap is on settle and holdc', [p['id'] for p in tk] == ['settle', 'holdc'] and all(p['talk']['at'] == 2.2 for p in tk), [p['id'] for p in tk])
check('H4 each open-mouth copy has the picture count of its closed clip', all(N[p['talk']['clip'].replace('grace_hip_', '')] == N[p['clip'].replace('grace_hip_', '')] for p in tk), N)
check('H4 no recording was added for the words', 'STOMP!' not in open(os.path.join(ROOT, 'data', 'voice-clips.js'), encoding='utf-8').read(5000000))
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('H5 index.html loads the twelve clips', all(('data/clips/grace_hip_%s.js' % k) in idx for k in KS))
kit = open(os.path.join(ROOT, 'data', 'b3-kit-grace.js'), encoding='utf-8').read().split('B3_SKILLS.hip_hop_isolation_pop')[1][:600]
check('H5 the kit keeps three hits, Ruckus 3 and the Popped status', 'hits:3' in kit and "{op:'ruckus',n:3}" in kit and "id:'isolation_pop'" in kit)
print('FAILS:', fails); sys.exit(1 if fails else 0)
