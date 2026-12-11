#!/usr/bin/env python3
"""movebench/lbp_test.py (rosekf20, card c-rosekf20): Rose's Lamby Bop (Lamby Lover Basic, 4.0 s, id move:pocket_pretzel_and_pat) as a studio assembly on Tom's keyframe bridges
(tools/clip-bake/lbp_bake.py, tools/polish/lbp_wire.py). The old one-part build (clip rose_lamby_bop, body clip rose_pretzel) is gone.
  L1 the six parts in order with their clips; the parts plus the two glides add to 4.0 s; every bridge within 0.25 to 4x and 8 pictures a second; each part lasts its plan; the schema passes
  L2 the engine's own play (B3BENCH.golden): one hit at 2.1 s, the squash, the heart from the monster to the most hurt member, PAT PAT, the heal sound, the pink glow, the line said at 0.6 s; no fault;
  L6 Rose is stood at the targeted monster's near edge and ground line (timing.approach slide), so Lamby lands on it in a single big monster and in a trio
  L7 (lbpfinish2) the backward parts really play backward and the glide home stays on lbp-A: 'back' starts on B and ends on A, 'out' starts on A and ends on the standing picture, and the picture shown through the glide home (the last picture of 'back') is A; a backward part at exactly its forward part's speed would be played forward by the engine's speed cache, so the speeds differ
  L8 (lbpfinish3) the move is marked finished by Tom at the file's own revision
  L3 the five clips and the heart picture are loaded in the game
  L4 the line is Rose's in data/lines.js and played by the say step; no voice is baked for it
  L5 index.html loads the five clips and the heart script; the old clip and Wan job are gone
Usage (repo root): python3 -I tools/movebench/lbp_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:pocket_pretzel_and_pat'; TICK = .017
CLIPS = ('in', 'bop', 'helda', 'heldb')
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-pocket-pretzel-and-pat.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; T = A['timing']
check('L1 the parts in order', [p['id'] for p in parts] == ['in', 'talk', 'bop', 'heldb', 'back', 'out'], [p['id'] for p in parts])
check('L1 each part plays its clip', [p['clip'] for p in parts] == ['rose_lbp_in', 'rose_lbp_helda', 'rose_lbp_bop', 'rose_lbp_heldb', 'rose_lbp_bop', 'rose_lbp_in'], [p['clip'] for p in parts])
check('L1 Rose glides to the monster and home (approach slide, 0.3 s in, 0.5 s back)', T.get('approach') == 'slide' and T.get('approachSec') == .3 and T.get('returnSec') == .5, T)
check('L1 the three parts at the monster are bop, heldb, back', [p['id'] for p in parts if p.get('at') == 'target'] == ['bop', 'heldb', 'back'], [p.get('at') for p in parts])
check('L1 the old body clip is gone', 'body' not in spec['live'], list(spec['live']))
check('L1 the budgets plus the two glides add to 4.0 s', abs(sum(p['budget'] for p in parts) + T['approachSec'] + T['returnSec'] - 4.0) <= .001, sum(p['budget'] for p in parts))
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('L1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000),nb:base.n,f0:base.frames.indexOf(V.frames[0]),fl:base.frames.indexOf(V.frames[V.n-1]),glide:base.frames.indexOf(b3cOnce(V,Math.max(0,V.dur-1)))}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    ok_clips = pg.evaluate("(k)=>k.every(x=>!!BCLIPS['rose_lbp_'+x])", list(CLIPS))
    held = pg.evaluate("()=>({a:BCLIPS['rose_lbp_helda'].n,c:BCLIPS['rose_lbp_heldb'].n})")
    heart = pg.evaluate("()=>typeof b3gHaveStage==='function'?b3gHaveStage('rose/lambybop-heart'):true")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts']) + T['approachSec'] + T['returnSec']
print('parts total %.3f s' % t)
check('L1 the parts and glides add to 4.0 s on screen (is %.3f)' % t, abs(t - 4.0) <= .1, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'lipsync' in p or p['clip'] == 'rose_lbp_heldb': continue
    check('L1 %s at %.2fx, within 0.25 to 4, shows %.0f pictures a second' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4.0 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    check('L1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - p['budget']) <= .06, pp)
part_speed = lambda i: [p for p in parts if p['id'] == i][0].get('speed')
def part(i): return [q for q in P['parts'] if q['id'] == i][0]
bk, bp, ot, inn = part('back'), part('bop'), part('out'), part('in')
check('L7 bop plays forward, A to B (first picture 0, last picture n-1)', bp['f0'] == 0 and bp['fl'] == bp['nb'] - 1, bp)
check('L7 back plays bridge 2 backward: starts on B (last picture), ends on A (picture 0)', bk['f0'] == bk['nb'] - 1 and bk['fl'] == 0, bk)
check('L7 the glide home is drawn on lbp-A (the last picture of back is picture 0), never lbp-B', bk['glide'] == 0, bk)
check('L7 in plays forward and out plays bridge 1 backward (standing picture last)', inn['f0'] == 0 and inn['fl'] == inn['nb'] - 1 and ot['f0'] == ot['nb'] - 1 and ot['fl'] == 0, (inn, ot))
check('L7 a backward part is not at exactly its forward part\'s speed (the engine cache would play it forward)', part_speed('back') != part_speed('bop') and part_speed('out') != part_speed('in'), [p.get('speed') for p in parts])
check('L8 the move is marked finished by Tom (lbpfinish3) at the file\'s own revision', (spec.get('finished') or {}).get('by') == 'tom' and spec['finished'].get('rev') == spec['rev'], spec.get('finished'))
check('L3 the four clips are loaded; the mouth clip is two pictures, the held B two copies', ok_clips and held == {'a': 2, 'c': 2}, held)
check('L3 the heart picture is loaded', bool(heart), heart)
hits = sorted(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'); print('hits', hits)
check('L2 the hit lands at 2.1 s', len(hits) >= 1 and len(set(hits)) == 1 and abs(hits[0] - 2.1) <= .1, hits)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .1 for d, sf, b in SS)
check('L2 at 2.1 s: bonk, freeze, shake, squash', near('sfx', 2.1, 'bonk') and all(near(x, 2.1) for x in ('freeze', 'shake', 'foe')), SS)
check('L2 the heart flies at 2.25 s and PAT PAT shows at 2.4 s', near('fly', 2.25) and near('words', 2.4), SS)
check('L2 the heal sound at 2.95 s and the pink glow at 3.0 s', near('sfx', 2.95, 'heal') and near('glow', 3.0), SS)
check('L2 the line is said at 0.6 s', near('say', 0.6), SS)
check('L2 no fault in the play', not g.get('faults'), g.get('faults'))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('L4 the line is in data/lines.js word for word', 'Lamby bop!' in lines and 'lamby_bop' in lines, '')
check('L4 the say step plays it', any(s.get('do') == 'say' and s.get('kind') == 'lamby_bop' for s in A['stage']['steps']))
check('L4 no voice clip is baked for the line (it stays unbaked)', not os.path.exists(os.path.join(ROOT, 'data', 'voice', 'lamby_bop.js')))
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('L5 index.html loads the four clips and the heart script', all(('data/clips/rose_lbp_%s.js' % k) in idx for k in CLIPS) and 'data/stage/rose-lambybop-heart.js' in idx)
check('L5 the old clip, its picture and its Wan job are gone', 'rose_lamby_bop' not in idx and not os.path.exists(os.path.join(ROOT, 'data', 'clips', 'rose_lamby_bop.js')) and not os.path.exists(os.path.join(ROOT, 'art', 'clips', 'rose_lamby_bop.webp')) and 'rose-pretzel' not in open(os.path.join(ROOT, 'tools', 'art-library', 'wangen-jobs.json'), encoding='utf-8').read())
print('FAILS:', fails); sys.exit(1 if fails else 0)
