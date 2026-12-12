#!/usr/bin/env python3
"""movebench/flb_test.py (rosekf30, card c-rosekf30): Rose's Fort Lamby (Lamby Lover Skill 4, 7.0 s, id move:sofa_cushion_citadel) as a studio assembly on Tom's keyframe bridges
(tools/clip-bake/flb_bake.py, tools/polish/flb_wire.py), on Tom's locked timeline of 12-11 18:06 and 18:25. Tom's own clip rose_lamby_fort is gone.
  B1 the seven parts in order with their clips and start times (0, 0.5, 3.1, 3.6, 5.4, 5.9, 6.4); budgets add to 7.0 s; every bridge within 0.25 to 4x and 8 pictures a second; each part lasts its plan; the schema passes
  B2 the engine's own play (B3BENCH.golden): no fault; the line said at 0.5 s; the cozyrosie3 steps are all there at their times (dim, charge, ding, glows, rain, thud and shield status, shake, FORT!, the shield tag)
  B3 the five clips are loaded in the game; the lip sync part is two pictures, the held parts two copies
  B4 the line is Rose's, word for word, in data/lines.js, and its baked clip and mouth envelope are there (nothing was generated or baked for this card)
  B5 the backward parts really play backward: 'back' starts on B and ends on A, 'out' starts on A and ends on the standing picture
  B6 the cozyrosie3 pieces that Tom did not change: the wall and lookout pillow, the effect, the setpiece, the body clip fallback and the timing; B8 (rosekf31) the new look: pillow sizes, no pixel dust, storybook words, painted light
  B7 index.html loads the five clips; Tom's old clip rose_lamby_fort is gone
Usage (repo root): python3 -I tools/movebench/flb_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:sofa_cushion_citadel'; TICK = .017
CLIPS = ('in', 'sit', 'helda', 'holda', 'heldb')
LINE = "Let's build a pillow fort, Lambys!"
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-sofa-cushion-citadel.json'), encoding='utf-8'))
L = spec['live']; A = L['assembly']; parts = A['parts']; T = A['timing']; S = A['stage']
check('B1 the parts in order', [p['id'] for p in parts] == ['in', 'talk', 'sit', 'heldb', 'back', 'holda', 'out'], [p['id'] for p in parts])
check('B1 each part plays its clip', [p['clip'] for p in parts] == ['rose_flb_in', 'rose_flb_helda', 'rose_flb_sit', 'rose_flb_heldb', 'rose_flb_sit', 'rose_flb_holda', 'rose_flb_in'], [p['clip'] for p in parts])
starts = []; t0 = 0
for p in parts: starts.append(round(t0, 3)); t0 += p['budget'] + p['pad']
check('B1 the parts start at 0, 0.5, 3.1, 3.6, 5.4, 5.9, 6.4 s (Tom, 18:06)', all(abs(a - b) <= .01 for a, b in zip(starts, [0, .5, 3.1, 3.6, 5.4, 5.9, 6.4])), starts)
check('B1 Rose stays home (no run in)', T.get('approach') == 'stay', T)
check('B1 the budgets add to 7.0 s', abs(sum(p['budget'] for p in parts) - 7.0) <= .001, sum(p['budget'] for p in parts))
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
    ok_clips = pg.evaluate("(k)=>k.every(x=>!!BCLIPS['rose_flb_'+x])", list(CLIPS))
    held = pg.evaluate("()=>({a:BCLIPS['rose_flb_helda'].n,b:BCLIPS['rose_flb_holda'].n,c:BCLIPS['rose_flb_heldb'].n})")
    lipsec = pg.evaluate("(k)=>typeof B3LIP!=='undefined'&&B3LIP[k]?B3LIP[k].sec:null", 'rose|' + LINE)
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts'])
print('parts total %.3f s' % t)
check('B1 the parts add to 7.0 s on screen (is %.3f)' % t, abs(t - 7.0) <= .1, t)
def part(i): return [q for q in P['parts'] if q['id'] == i][0]
for p in parts:
    pp = part(p['id'])
    if 'lipsync' in p or p['clip'] in ('rose_flb_holda', 'rose_flb_heldb'): continue
    check('B1 %s at %.2fx, within 0.25 to 4, shows %.0f pictures a second' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4.0 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    check('B1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - p['budget']) <= .06, pp)
check('B3 the five clips are loaded; the mouth clip is two pictures, the held ones two copies', ok_clips and held == {'a': 2, 'b': 2, 'c': 2}, held)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .12 for d, sf, b in SS)
check('B2 the line is said at 0.5 s', near('say', 0.5), SS)
check('B2 the dim and the charge at 0', near('dim', 0.0) and near('sfx', 0.0, 'charge'), SS)
check('B2 the ding and the painted gold light at 2.1 s', near('paint', 2.1) and near('sfx', 2.1, 'ding'), SS)
check('B2 the lamb pillows rain at 2.7 s', near('rain', 2.7), SS)
check('B2 the thud, the shield status and the shake at 4.5 s', near('sfx', 4.5, 'thud') and near('status', 4.5) and near('shake', 4.5) and near('paint', 4.5), SS)
check('B2 the painted blue light at 5.2 s and the dim is lifted at 5.7 s', near('paint', 5.2) and near('sfx', 5.2, 'heal') and near('dim', 5.7), SS)
check('B2 no fault in the play', not g.get('faults'), g.get('faults'))
WORDS = sorted(s['text'] for s in S['steps'] if s.get('do') == 'words')
check('B2 the FORT! tag is there (the stat line was dropped in rosekf31, the SHIELD pills say it)', WORDS == ['FORT!'], WORDS)
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check("B4 the line is in data/lines.js word for word as lamby_fort", 'lamby_fort:["%s"]' % LINE in lines, '')
check('B4 the say step plays it', any(s.get('do') == 'say' and s.get('kind') == 'lamby_fort' and s.get('at') == 0.5 for s in S['steps']))
rose = open(os.path.join(ROOT, 'data', 'voice', 'rose.js'), encoding='utf-8').read()
check('B4 the baked clip of the line is still in data/voice/rose.js and no voice file was added for this card', json.dumps(LINE) in rose and not os.path.exists(os.path.join(ROOT, 'data', 'voice', 'lamby_fort.js')))
tk = parts[1]['lipsync']
check('B4 the mouth part follows the baked line (%.2f s envelope) for its whole length' % (lipsec or 0), tk['line'] == 'rose|' + LINE and lipsec and 2.4 <= lipsec <= 2.6 and tk['sec'] >= 2.5 and parts[1]['budget'] >= tk['sec'], (tk, lipsec))
bk, ot, inn, sit = part('back'), part('out'), part('in'), part('sit')
check('B5 sit plays forward, A to B (first picture 0, last picture n-1)', sit['f0'] == 0 and sit['fl'] == sit['nb'] - 1, sit)
check('B5 back plays bridge 2 backward: starts on B (last picture), ends on A (picture 0)', bk['f0'] == bk['nb'] - 1 and bk['fl'] == 0, bk)
check('B5 out plays bridge 1 backward: starts on A (last picture), ends on the standing picture (picture 0)', ot['f0'] == ot['nb'] - 1 and ot['fl'] == 0, ot)
check('B5 in plays bridge 1 forward', inn['f0'] == 0 and inn['fl'] == inn['nb'] - 1, inn)
check('B6 the body clip fallback and the timing are as cozyrosie3 left them', L['body']['clip'] == 'rose_citadel' and L['timing'] == {'contact': {'mark': 'sweep'}, 'budget': 4.3, 'noHit': True, 'impactMs': 1950}, (L['body'], L['timing']))
check('B6 the effect and the setpiece are unchanged', L['effects'] == [{'fx': 'setpiece_sofa_cushion_fort'}] and S['setpiece'] == {'dur': 6.4, 'steps': []}, (L['effects'], S.get('setpiece')))
LS = S['lasting']
check('B6 the wall and the lookout pillow are lasting pieces of the pillow_fort', [(x['asset'], x['while']) for x in LS] == [('rose/cushionwall', 'pillow_fort'), ('rose/lambypillow', 'pillow_fort')], LS)
RAIN = [x for x in S['steps'] if x.get('do') == 'rain'][0]; SZ = [S['objects'][k]['size']['h'] for k in RAIN['assets']]
check('B8 (rosekf31, Tom 12-11) the falling pillows are medium, large and extra large (h %s of Rose, was .22), nine of them, no pixel dust' % SZ, sorted(SZ) == [.4, .62, .9] and RAIN['n'] == 9 and RAIN.get('nodust') is True, RAIN)
check('B8 FORT! is storybook lettering over Rose, one set, as Snuggle Tuck', all(x.get('style') == 'story' and x.get('where') == 'over:carrier' for x in S['steps'] if x.get('do') == 'words'), [x for x in S['steps'] if x.get('do') == 'words'])
check('B8 no flat glow step is left, the light is painted (shield ward, heal cleanse)', not [x for x in S['steps'] if x.get('do') == 'glow'] and sorted(x['fx'] for x in S['steps'] if x.get('do') == 'paint') == ['heal-cleanse', 'heal-cleanse', 'shield-ward'], '')
check('B6 the stage objects and their stage pictures are there', sorted(S['objects']) == ['rose/cushionwall', 'rose/lambypillow', 'rose/lambypillow_l', 'rose/lambypillow_xl'] and all(os.path.exists(os.path.join(ROOT, 'art', 'stage', 'rose-%s.webp' % k)) for k in ('cushionwall', 'lambypillow')), list(S['objects']))
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('B7 index.html loads the five clips', all(('data/clips/rose_flb_%s.js' % k) in idx for k in CLIPS))
check('B7 Tom\'s old clip rose_lamby_fort is gone from index.html and data/clips', 'rose_lamby_fort' not in idx and not os.path.exists(os.path.join(ROOT, 'data', 'clips', 'rose_lamby_fort.js')))
print('FAILS:', fails); sys.exit(1 if fails else 0)
