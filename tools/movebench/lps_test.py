#!/usr/bin/env python3
"""movebench/lps_test.py (deedeekf5, card c-deedeekf5): Deedee's "Little Pinch!" Syringe Poke (Registered Nut Basic, 4.0 s, id move:little_pinch_syringe_poke) as a studio assembly on Tom's locked bridge 2
(tools/clip-bake/lps_bake.py, tools/polish/lps_wire.py), on his locked timeline of 12-11 18:55 and 19:03, with one change: the baked line is 3.6 s, so it starts at 0.45 s.
  B1 the parts in order with their clips; the run in 0.45 s, the run home 0.38 s; the parts add to 4.0 s on screen; every part within 0.25 to 13x and 8 pictures a second above 4x; the schema passes
  B2 the engine's own play (B3BENCH.golden): no fault; the say step at 0.45 s; the two 0.1 s flashes at 0.45 and 3.52 s; the burst, the Pinched! tag, the freeze, the shake and the squash at the hit (3.05 s)
  B3 the four clips and the burst are loaded in the game; the mouth clip is two pictures; the line is baked and its mouth envelope is there (nothing was generated for this card)
  B4 the backward part really plays backward (starts on B, ends on A); the forward poke starts on A and ends on B
  B5 index.html loads the four clips and the burst
Usage (repo root): python3 -I tools/movebench/lps_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:little_pinch_syringe_poke'; TICK = .017
CLIPS = ('poke', 'helda', 'holda', 'heldb')
LINE = "Retired registered nurse! Little pinch!"
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-little-pinch-syringe-poke.json'), encoding='utf-8'))
L = spec['live']; A = L['assembly']; parts = A['parts']; T = A['timing']; S = A['stage']
check('B1 the parts in order', [p['id'] for p in parts] == ['talk', 'poke', 'heldb', 'back', 'hold2'], [p['id'] for p in parts])
check('B1 each part plays its clip', [p['clip'] for p in parts] == ['deedee_lps_helda', 'deedee_lps_poke', 'deedee_lps_heldb', 'deedee_lps_poke', 'deedee_lps_holda'], [p['clip'] for p in parts])
check('B1 run in 0.45 s, run home 0.38 s', T.get('approach') == 'run' and T['approachSec'] == .45 and T['returnSec'] == .38, T)
starts = []; t0 = .45
for p in parts: starts.append(round(t0, 3)); t0 += p['budget'] + p['pad']
check('B1 the parts start at 0.45, 2.8, 3.05, 3.15, 3.35 s and the last ends at 3.62 s (Tom, 19:03)', all(abs(a - b) <= .01 for a, b in zip(starts + [t0], [.45, 2.8, 3.05, 3.15, 3.35, 3.62])), (starts, t0))
check('B1 the whole move is 4.0 s', abs(t0 + T['returnSec'] - 4.0) <= .005, t0 + T['returnSec'])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('B1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000),nb:base.n,f0:base.frames.indexOf(V.frames[0]),fl:base.frames.indexOf(V.frames[V.n-1])}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    ok_clips = pg.evaluate("(k)=>k.every(x=>!!BCLIPS['deedee_lps_'+x])", list(CLIPS))
    held = pg.evaluate("()=>BCLIPS['deedee_lps_helda'].n")
    burst = pg.evaluate("()=>!!(typeof B3G_ASSETS!=='undefined'?B3G_ASSETS['deedee/lps_burst']:msStageRow0('%s').alt.assets['deedee/lps_burst'])" % ID)
    lipsec = pg.evaluate("(k)=>typeof B3LIP!=='undefined'&&B3LIP[k]?B3LIP[k].sec:null", 'deedee|' + LINE)
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts']) + .45 + .38
check('B1 the parts add to 4.0 s on screen (is %.3f)' % t, abs(t - 4.0) <= .1, t)
def part(i): return [q for q in P['parts'] if q['id'] == i][0]
for p in parts:
    pp = part(p['id'])
    if 'lipsync' in p: continue
    sp = p['speed']
    check('B1 %s at %.2fx, within 0.25 to 13, %.0f pictures a second' % (p['id'], sp, pp['pps']), .25 <= sp <= 13 and (sp <= 4 or pp['pps'] >= 8), (sp, pp['pps']))
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .12 for d, sf, b in SS)
check('B2 the line is said at 0.45 s', near('say', 0.45), SS)
check('B2 the two white flashes at 0.45 and 3.52 s', near('flash', .45) and near('flash', 3.52), SS)
for k in ('pop', 'words', 'freeze', 'shake', 'foe'): check('B2 %s at the hit (3.05 s)' % k, near(k, 3.05), SS)
check('B2 no fault in the play', not g.get('faults'), g.get('faults'))
check('B2 the tag is Pinched!', [s['text'] for s in S['steps'] if s.get('do') == 'words'] == ['Pinched!'])
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('B3 the line is in data/lines.js word for word (kind nurse)', 'nurse: ["%s"]' % LINE in lines.replace('"nurse"', 'nurse') or ('"nurse": ["%s"]' % LINE) in lines, '')
check('B3 the four clips are loaded; the mouth clip is two pictures; the burst is an object', ok_clips and held == 2 and burst, (ok_clips, held, burst))
vo = open(os.path.join(ROOT, 'data', 'voice', 'deedee.js'), encoding='utf-8').read()
check('B3 the line is baked and its mouth envelope is there (%.2f s); no new voice file' % (lipsec or 0), json.dumps(LINE) in vo and lipsec and 3.4 <= lipsec <= 3.8 and not os.path.exists(os.path.join(ROOT, 'data', 'voice', 'little_pinch.js')), lipsec)
bk, pk = part('back'), part('poke')
check('B4 the poke plays A to B (first picture 0, last n-1)', pk['f0'] == 0 and pk['fl'] == pk['nb'] - 1, pk)
check('B4 back plays backward: starts on B, ends on A', bk['f0'] == bk['nb'] - 1 and bk['fl'] == 0, bk)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('B5 index.html loads the four clips and the burst', all(('data/clips/deedee_lps_%s.js' % k) in idx for k in CLIPS) and 'data/stage/deedee-lps_burst.js' in idx)
check('B6 lpspolish1: standoff 40 and plant, the poke steps 27 px toward the monster and back, the burst is 0.51 of her height, the flashes are local on the torso', T.get('standoff') == 40 and T.get('plant') is True and [(p.get('dx0'), p.get('dx')) for p in parts if p['id'] in ('poke', 'heldb', 'back')] == [(0, -27), (-27, -27), (-27, 0)] and S['objects']['deedee/lps_burst']['size']['h'] == 0.51 and all(s.get('on') == 'anchor' and s.get('anchor') == 'torso' for s in S['steps'] if s.get('do') == 'flash'), (T, S['objects']))
print('FAILS:', fails); sys.exit(1 if fails else 0)
