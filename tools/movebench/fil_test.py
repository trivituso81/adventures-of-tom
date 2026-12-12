#!/usr/bin/env python3
"""movebench/fil_test.py (rosekf16, card c-rosekf16): Rose's The Floor Is Lava! (Lamby Lover Skill 3, 7.0 s, id move:lamby_floor_is_lava) as a studio assembly on Tom's keyframe bridges
(tools/clip-bake/fil_bake.py, tools/polish/fil_wire.py). It never reads data/moves/move-the-floor-is-lava.json (that file is Nerds Toss).
  F1 the seven parts in order with their clips; budgets add to 7.0 s; every bridge within 0.25 to 4x and 8 pictures a second; each part lasts its plan; the schema passes
  F2 the engine's own play (B3BENCH.golden): one hit at 3.4 s, the lava, cushion and splash pops, the foe hop and buzz, glow, status, the line said at 0.5 s; no fault
  F3 the four clips and three stage pictures are loaded in the game
  F4 the line is Rose's in data/lines.js and played by the say step; no voice is baked for it
  F2b (filfix1) the gold glow is under and soft, the splash has a tboost, lava follows the targets; the move is a one-row hit (target foe_row) and Overpep widens it to all monsters
  F5 index.html loads the four clips and the three stage scripts; the Nerds Toss file is not this move
Usage (repo root): python3 -I tools/movebench/fil_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:lamby_floor_is_lava'; TICK = .017
CLIPS = ('in', 'hop', 'helda', 'holda'); STAGE = ('lava', 'cushion', 'splash')
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-lamby-floor-is-lava.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; T = A['timing']
check('F1 the parts in order', [p['id'] for p in parts] == ['in', 'talk', 'hop', 'bounce1', 'bounce2', 'bounce3', 'bounce4', 'back', 'holda', 'out'], [p['id'] for p in parts])
check('F1 each part plays its clip', [p['clip'] for p in parts] == ['rose_fil_in', 'rose_fil_helda', 'rose_fil_hop', 'rose_fil_hop', 'rose_fil_hop', 'rose_fil_hop', 'rose_fil_hop', 'rose_fil_hop', 'rose_fil_holda', 'rose_fil_in'], [p['clip'] for p in parts])
check('F1 Rose stays home (no run in)', T.get('approach') == 'stay', T)
check('F1 the budgets add to 7.0 s', abs(sum(p['budget'] for p in parts) - 7.0) <= .001, sum(p['budget'] for p in parts))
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
    ok_clips = pg.evaluate("(k)=>k.every(x=>!!BCLIPS['rose_fil_'+x])", list(CLIPS))
    held = pg.evaluate("()=>({a:BCLIPS['rose_fil_helda'].n,b:BCLIPS['rose_fil_holda'].n})")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts'])
print('parts total %.3f s' % t)
check('F1 the parts add to 7.0 s on screen (is %.3f)' % t, abs(t - 7.0) <= .1, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'lipsync' in p or p['clip'] == 'rose_fil_holda': continue
    check('F1 %s at %.2fx, within 0.25 to 4, shows %.0f pictures a second' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4.0 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    check('F1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - p['budget']) <= .06, pp)
check('F3 the four clips are loaded; the mouth clip is two pictures, the held ones two copies', ok_clips and held == {'a': 2, 'b': 2}, held)
hits = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); print('hits', hits)
check('F2 the hit lands at 3.4 s (one per monster, all at the same moment)', len(hits) >= 1 and len(set(hits)) == 1 and abs(hits[0] - 3.4) <= .1, hits)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .1 for d, sf, b in SS)
check('F2 the lava floor pops at 1.0 s with a whoosh', near('pop', 1.0) and near('sfx', 1.0, 'whoosh'), SS)
check('F2 the cushion pops at 2.4 s with a pickup', near('pop', 2.4) and near('sfx', 2.4, 'pickup'), SS)
check('F2 Rose is lifted at 2.86 s and set down at 5.3 s', near('stepout', 2.86) and near('stepout', 5.3), SS)
check('F2 at 3.4 s: splash pop, stun, shake, glow, foe hop and buzz', all(near(x, 3.4) for x in ('pop', 'shake', 'glow', 'foe', 'hop')) and near('sfx', 3.4, 'stun'), SS)
G = [x for x in A['stage']['steps'] if x.get('do') == 'glow' and x.get('on') == 'self']
check('F2 filfix1: the gold shield glow is in the back layer (under) and soft (alpha at most 0.5)', len(G) == 1 and G[0].get('under') is True and .05 <= G[0].get('alpha', 1) <= .5, G)
SP = [x for x in A['stage']['steps'] if x.get('id') == 'splash']
check('F2 filfix1: the splash grows more on a big target (tboost)', len(SP) == 1 and SP[0].get('tboost', 1) > 1, SP)
check('F2 filfix1: the lava is drawn under every target the move hits (each_target_feet), so a one-row hit shows lava only on that row', all(x.get('on') == 'each_target_feet' for x in A['stage']['steps'] if x.get('do') == 'pop' and x.get('asset') in ('rose/floorlava-lava', 'rose/floorlava-splash')))
kit = open(os.path.join(ROOT, 'data', 'b3-kit-rose.js'), encoding='utf-8').read(); ovr = open(os.path.join(ROOT, 'data', 'b3-overpep.js'), encoding='utf-8').read()
check('F2 filfix1: the move is a one-row hit (target foe_row) and its Overpep row widens it to all monsters', "B3_SKILLS.lamby_floor_is_lava={" in kit and "target:'foe_row'" in kit.split("B3_SKILLS.lamby_floor_is_lava={")[1].split('\n')[1] and "ov('lamby_floor_is_lava'" in ovr and 'ALL' in [l for l in ovr.split('\n') if "ov('lamby_floor_is_lava'" in l][0])
check('F2 the status shows at the hit and the gold glow at 3.6 s', near('status', 3.45) and near('glow', 3.6), SS)
check('F2 the line is said at 0.5 s', near('say', 0.5), SS)
check('F2 no fault in the play', not g.get('faults'), g.get('faults'))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('F4 the line is in data/lines.js word for word', 'The floor is LAVA! Get on a cushion!' in lines and 'floor_is_lava' in lines, '')
check('F4 the say step plays it', any(s.get('do') == 'say' and s.get('kind') == 'floor_is_lava' for s in A['stage']['steps']))
check('F4 no voice clip is baked for the line (it stays unbaked)', not os.path.exists(os.path.join(ROOT, 'data', 'voice', 'floor_is_lava.js')))
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('F6 the move was signed off by Tom (filfinish1, rev 6); a later revision waits for his next watch', (spec.get('finished') or {}).get('by') == 'tom' and spec['finished'].get('rev') <= spec['rev'], spec.get('finished'))
OBJ = A['stage']['objects']; STP = A['stage']['steps']
check('F7 filbig1: the lava is 50% bigger (h 0.93) and the cushion too (h 0.6)', abs(OBJ['rose/floorlava-lava']['size']['h'] - .93) < 1e-9 and abs(OBJ['rose/floorlava-cushion']['size']['h'] - .6) < 1e-9, (OBJ['rose/floorlava-lava']['size'], OBJ['rose/floorlava-cushion']['size']))
BP = [q for q in parts if q['id'].startswith('bounce')]; t0 = 0.0; BT = []
for q in parts:
    if q['id'].startswith('bounce'): BT.append((round(t0, 3), round(t0 + q['budget'], 3)))
    t0 += q['budget'] + q.get('pad', 0)
check('F7 filbig2 (Tom 12-11 20:57): Rose jumps four times on the cushion with her own hop video, played backward, forward, backward, forward, from 3.0 s to 5.2 s', len(BP) == 4 and all(q['clip'] == 'rose_fil_hop' for q in BP) and [bool(q.get('reverse')) for q in BP] == [True, False, True, False] and BT[0][0] == 3.0 and abs(BT[-1][1] - 5.2) < 1e-6, BT)
check('F7 filbig2: the picture is never moved up and down by the game (no hop step on her)', not [x for x in STP if x.get('do') == 'hop' and x.get('on') in ('self', None)], '')
CU = [x for x in STP if x.get('do') == 'pop' and x.get('asset') == 'rose/floorlava-cushion']
check('F7 filbig1: the cushion squashes at every landing (squishAt), the last squash within its stay', len(CU) == 1 and len(CU[0].get('squishAt', [])) == 4 and max(CU[0]['squishAt']) + .3 <= CU[0]['hold'], CU)
check('F7 filbig2: a boing inside each bounce part', sorted(x['at'] for x in STP if x.get('do') == 'sfx' and x.get('sfx') == 'boing') != [] and all(sum(1 for x in STP if x.get('do') == 'sfx' and x.get('sfx') == 'boing' and a < x['at'] < b) == 1 for a, b in BT), BT)
check('F5 index.html loads the four clips and the three stage scripts', all(('data/clips/rose_fil_%s.js' % k) in idx for k in CLIPS) and all(('data/stage/rose-floorlava-%s.js' % k) in idx for k in STAGE))
check('F5 the Nerds Toss file is a different move', json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-the-floor-is-lava.json'), encoding='utf-8'))['id'] == 'move:the_floor_is_lava')
print('FAILS:', fails); sys.exit(1 if fails else 0)
