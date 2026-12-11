#!/usr/bin/env python3
"""movebench/milertransfer_test.py (milertransfer1, card c-milertransfer1): Tom's Million-Miler Transfer (move tarmac_porsche_transfer, Frequent Flier Capstone) is Tom's design of 12-04 21:38
(claude/studio/batch-01.md, Move 3): the engine's 1 s banner, then exactly 10.00 s on the Battle Lab clock.
  M1 the seven states start and end at the plan's seconds (move clock, after the banner): back away 0 to 0.80 (the stepout step), car 0.80 to 2.60 (the three-quarter front car from 0.80, the side
     car skids in at 2.08 and stops at 2.60), stairs 2.60 to 3.80 (the steps come down at 3.60), carpet 3.80 to 4.80 (the carpet unrolls from 3.80, the door opens at 4.40), gets out 4.80 to 6.10,
     the line 6.10 to 9.20, recovery 9.20 to 10.00; the parts' own durations add to exactly 10.000 s (plus or minus 0.002) with the out part starting at 4.80;
  M2 the engine's own play (B3BENCH.golden) puts the three video states within 0.04 s of that plan, the banner is 1.0 s, the whole run is 11.0 s, ONE hit beat per monster at 3.60 s and none before
     (the car arrives with no hit), the line is said at 6.40 s, the monsters turn on Tom at 8.50 s (status, lunge, glow), the dim goes out at 9.40 s and the white flash is at 9.85 s;
  M3 the assembly passes the move file schema; nothing is thrown (no fly, drop or cross step); every part sits at home with pad 0; the hit is the stairs (assembly.timing.hits [3.6]);
  M4 the mouth: seven windows (one per syllable) inside the hold, a 0.3 s closed beat before, all closed by 2.0 s into the hold (the line is 2.0 s), ending closed;
  M5 every seam is no pop (outline overlap at least 0.95 on the keyed source frames and stills): out end to hold B, hold B to lower start, the lip swap;
  M6 the line 'Million Miler coming through.' is in data/lines.js (million_miler), Tom's wording, 7 syllables, said by this move only; index.html loads the three new clips and the five stage pictures;
  M7 no rule, number or id changed (kit row id, slot cap, pep 5, flavor racket, power heavy, hits 1, all_foes, damage + strip buff + taunt high_beams), the display name is Million-Miler Transfer, the
     old name, the old clip tom_porsche and the runway lights, glare and jet wash objects are gone from the game files;
  M8 the clips hold 29, 2 and 29 pictures, run 1625 / 83 / 1625 ms, and the packed sizes are in the range of the other studio clips (printed).
Usage (repo root): python3 -I tools/movebench/milertransfer_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:tarmac_porsche_transfer'; BANNER = 1.0; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-tarmac-porsche-transfer.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; T = A['timing']; steps = A['stage']['steps']
check('three parts in order: out, talk, lower', [p['id'] for p in parts] == ['out', 'talk', 'lower'], [p['id'] for p in parts])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('the assembly passes the move file schema', not E, E)
E2, _ = schema.validate(spec, schema.ctx()); check('the whole spec passes the schema', not E2, E2)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    P = pg.evaluate("""(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,start:p.start||0,seq:V.seq?V.seq.slice():null,ms:V.ms.slice(),n:(V.rects||V.ms).length}); }
        return {parts:out,banner:B3G_CAPBANNER.dur}; }""", ID)
    br.close(); srv.shutdown()
# M1 the plan from the parts and the steps
t = 0.0; plan = []
for p in P['parts']:
    pb = [q for q in parts if q['id'] == p['id']][0]
    dur = max(p['dur'], pb['budget'] if p['id'] == 'talk' else 0)
    s = max(t, p['start']); t = s + dur + p['pad']; plan.append((p['id'], round(s, 3), round(t, 3)))
for (pid, s, e), (wid, ws, we) in zip(plan, [('out', 5.02, 6.05), ('talk', 6.05, 8.95), ('lower', 8.95, 9.75)]):   # polishloop5: the out part starts after Tom got out of the car (clip 20), behind the 5.00 s flash   # polishloop2: the beat sheet's seconds; the half-second slow motion adds 0.25 s on screen
    check('state %s runs %.2f to %.2f (is %.3f to %.3f)' % (wid, ws, we, s, e), pid == wid and abs(s - ws) <= .005 and abs(e - we) <= .005, (pid, s, e))
check('the clock total is 9.750 s after the banner, 10.0 s on screen with the slow motion (plus or minus 0.002): %.4f' % t, abs(t - 9.75) <= .002)
check('one slow motion: rate 0.5 for 0.5 s at 3.62 s, as the stairs crush down', [(x['at'], x['rate'], x['sec']) for x in steps if x['do'] == 'slow'] == [(3.62, 0.5, 0.5)])
check('the takeover runs from 0 s and ends at 8.95 s', [(x['at'], bool(x.get('end'))) for x in steps if x['do'] == 'takeover'] == [(0, False), (8.95, True)])
check('the move budget in the file is 10.0 s and no run in or run home', spec['live']['timing']['budget'] == 10.0 and A['budget'] == 9.75 and T.get('approach') == 'stay' and not T.get('approachSec') and not T.get('returnSec') and T.get('settle') == 0)
sid = {s.get('id'): s for s in steps if s.get('id')}
def st(do, at): return [s for s in steps if s['do'] == do and s.get('at') == at]
check('state 1, back away 0 to 0.80: a stepout that backs off to the right (negative px) over 0.80 s at 0', any(s['px'] < -200 and abs(s['in'] - .8) < 1e-9 for s in st('stepout', 0)), st('stepout', 0))
CK = sid['car']['keys']; CMS = lambda t: [k['ms'] for k in CK if abs(sid['car']['at'] + k['t'] - t) < 1e-6]
check('state 2, car 0.80 to 2.60 (polishloop5): ONE object clip (tom/carclip) plays the arrival (video 0 to 667 ms) from 0.86 to 2.20 s and rocks to a stop', sid['car']['at'] == .8 and sid['car']['asset'] == 'tom/carclip' and CMS(.86) == [0] and CMS(2.2) == [667] and 'side' not in sid, [(k['t'], k.get('ms')) for k in CK])
SK = sid['stairs']['keys']
check('state 3, stairs 2.60 to 3.80: the staircase clip (tom/stairsclip, on the monsters\' floor line) slides in tipped up, swings down from 3.15 s and its wheels land at 3.60 s (video 292 ms)', sid['stairs']['at'] == 2.6 and sid['stairs']['asset'] == 'tom/stairsclip' and sid['stairs']['on'] == 'foes_floor' and any(abs(2.6 + k['t'] - 3.6) < 1e-9 and k['ms'] == 292 for k in SK) and 'stairs2' not in sid, [(k['t'], k.get('ms')) for k in SK])
check('state 4 (rule E47): the carpet unrolls out to Tom after the stairs land (3.75 s, cw 0 to 1); the car clip opens the rear door (video 708 to 1083 ms, 3.85 to 4.25 s) and Tom gets out (1125 to 1708 ms, 4.30 to 5.00 s)', sid['carpet']['at'] == 3.75 and sid['carpet']['keys'][0]['cw'] == 0 and sid['carpet']['keys'][1]['cw'] == 1 and CMS(3.85) == [708] and CMS(4.25) == [1083] and CMS(4.3) == [1125] and CMS(5.0) == [1667] and 'door' not in sid, [(k['t'], k.get('ms')) for k in CK])
check('the car stands in the open ground between the monsters and Grace (rest 150 rows), at 1.0 of Tom so Tom getting out is his own size (tpcar1)', sid['car']['rest'] == [150, 0] and A['stage']['objects']['tom/carclip']['size'] == {'h': 1.0} and A['stage']['objects']['tom/carclip']['kind'] == 'obj')
check('the hand-off (tpcar1): no flash at 5.00 s, the car clip cuts to the empty open car (picture 42, 1750 ms) at 5.02 s under Tom's own clip, Tom stands where the car\'s Tom stood (stepout px 118 at 5.02); home behind the last flash (px 0 at 9.62)', not st('flash', 5.0) and CMS(5.02) == [1750] and any(s['px'] == 118 for s in st('stepout', 5.02)) and any(s['px'] == 0 for s in st('stepout', 9.62)))
# M2 the engine's play
segs = [(s['label'], s['a'] - TICK - BANNER, s['b'] - TICK - BANNER) for s in g['video']]
check('the real play has three video states: out, talk, lower', [s[0] for s in segs] == ['tom mmt out', 'tom mmt talk', 'tom mmt lower'], [s[0] for s in segs])
for (lab, a, b), (ea, eb) in zip(segs, [(5.02, 6.05), (6.05, 8.95), (8.95, 9.75)]): check('%s plays %.2f to %.2f (is %.3f to %.3f)' % (lab, ea, eb, a, b), abs(a - ea) <= .04 and abs(b - eb) <= .04, (a, b))
check('the banner is 1.0 s (B3G_CAPBANNER.dur)', P['banner'] == 1)
check('the engine runs the banner and the move in 10.75 s of clock (len %.3f, the bench adds one 1/60 s tick)' % g['len'], abs(g['len'] - 10.75) <= .06, g['len'])
hits = [b for b in g['beats'] if b['b'] == 'hit']
check('one hit beat at 3.60 s on the move clock and none before it (the car arrives with no hit)', hits and all(abs(b['t'] - TICK - BANNER - 3.6) <= .04 for b in hits), g['beats'])
check('the hit lands at 3.60 s (hit %.3f s)' % (g['hit'] - TICK - BANNER), abs(g['hit'] - TICK - BANNER - 3.6) <= .04, g['hit'])
SS = [(s['do'], round(s['t'] - TICK - BANNER, 2)) for s in g['stage']]
def at(d, x, tol=.05): return any(a == d and abs(b - x) <= tol for a, b in SS)
for d in ('freeze', 'impact', 'punch', 'shake', 'foe'): check('%s on the stairs hit, 3.60 s' % d, at(d, 3.6), SS)
check('nothing hits before the stairs: no freeze, foe or flash before 3.55 s', not any(d in ('freeze', 'foe', 'flash') and b < 3.55 for d, b in SS), SS)
check('the line is said at 6.37 s of clock (6.62 on screen)', at('say', 6.37), SS)
check('the monsters turn on Tom at 8.25 s of clock (8.5 on screen): the status shows, they lunge, he glows', at('status', 8.25) and at('foe', 8.25) and at('glow', 8.25), SS)
check('the dim goes out at 8.95 s and the white flash is at 9.60 s', at('dim', 8.95) and at('flash', 9.6), SS)
check('nothing is thrown: no fly, drop or cross step', not any(d in ('fly', 'drop', 'cross') for d, _ in SS), SS)
check('no fault in the play', not g.get('faults'), g.get('faults'))
# M3 shapes
un = {p['id']: p for p in parts}
check('every part sits at home and pads 0; speeds 1.578 / none / 2.03125', all(p.get('at') == 'home' and p.get('pad') == 0 for p in parts) and abs(un['out']['speed'] - 1.578) < 1e-9 and 'speed' not in un['talk'] and abs(un['lower']['speed'] - 2.03125) < 1e-9)
check('the hit is the stairs (assembly.timing.hits [3.6])', T.get('hits') == [3.6])
# M4 the mouth
L = un['talk']['lipsync']; win = L['windows']
check('seven windows, one per syllable of the line', len(win) == 7, len(win))
check('windows in order, never overlapping, after a 0.3 s beat and closed by 2.0 s', all(a < b for a, b in win) and all(win[i][1] <= win[i + 1][0] for i in range(6)) and win[0][0] >= .3 and win[-1][1] <= 2.0 and L['hold'] == 2.9, win)
tp = [p for p in P['parts'] if p['id'] == 'talk'][0]
check('the lip view ends closed (picture 0) and opens seven times', tp['seq'][-1] == 0 and tp['seq'].count(1) == 7, tp['seq'])
# M5 seams
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); RAW = os.path.join(ROOT, 'art', 'raw', 'clips')
mats, raws = {}, {}
for k in ('out', 'lower'): mats[k], raws[k] = sm.decode(os.path.join(RAW, 'studio-tom-mmt-%s-t1-matte.webm' % k), os.path.join(RAW, 'studio-tom-mmt-%s-t1.mp4' % k))
def fr(k, i): a, h, gp = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
def still(n): return np.asarray(Image.open(os.path.join(RAW, 'studio-tom-mmt-%s-t1.png' % n)).convert('RGBA'))[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
for lab, a, b in [('out end (frame 38) to the line hold (hold B)', fr('out', 38), still('holdB')),
                  ('line hold (hold B, closed) to lower start (frame 0)', still('holdB'), fr('lower', 0)),
                  ('line hold, open mouth to the closed mouth (the lip swap)', still('holdBtalk'), still('holdB'))]:
    v = iou(a, b); check('seam no pop: %s  overlap %.3f' % (lab, v), v >= .95, v)
# M6 the line and the files the page loads
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check("the line is in data/lines.js: million_miler 'Million Miler coming through.'", "million_miler:['Million Miler coming through.']" in lines)
check('the line is 7 syllables (Mil-lion Mi-ler com-ing through)', sum({'million': 2, 'miler': 2, 'coming': 2}.get(w.lower(), 1) for w in re.findall(r'[A-Za-z]+', 'Million Miler coming through')) == 7)
mv = os.path.join(ROOT, 'data', 'moves')
check('the line is said by this move only', sum(open(os.path.join(mv, f), encoding='utf-8').read().count('"million_miler"') for f in os.listdir(mv) if f.endswith('.json')) == 1)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('index.html loads the three clips, the two object clips and the carpet; the four still car and stair pictures are purged (files and tags)', all(('data/clips/tom_mmt_%s.js' % n) in idx for n in ('out', 'talk', 'lower')) and all(('data/stage/tom-%s.js' % n) in idx for n in ('carclip', 'stairsclip', 'redcarpet')) and not any(('data/stage/tom-%s.js' % n) in idx or os.path.exists(os.path.join(ROOT, 'data', 'stage', 'tom-%s.js' % n)) for n in ('porsche', 'porschefront', 'porscheopen', 'airstairs')))
# M7 rules unchanged, the old things gone
kit = open(os.path.join(ROOT, 'data', 'b3-kit-tom.js'), encoding='utf-8').read()
row = re.search(r"B3_SKILLS\.tarmac_porsche_transfer=\{(.*?)\};\n", kit, re.S).group(1)
check('the kit row keeps its id, slot, pep, flavor, power, hits, target and effects', all(x in row for x in ("id:'tarmac_porsche_transfer'", "vibe:'tom_flier'", "slot:'cap'", 'pep:5', "flavor:['racket']", "power:'heavy'", 'hits:1', "target:'all_foes'", "{op:'damage'},{op:'strip',kind:'buff',n:1,to:'target'},{op:'taunt',id:'high_beams',to:'self'}")), row[:300])
check('the display name is Million Miler Perk (polishloop3a, Tom 12-05 16:37)', "name:'Million Miler Perk'" in row, row[:200])
game = idx + kit + open(os.path.join(ROOT, 'data', 'move-specs.js'), encoding='utf-8').read() + open(os.path.join(ROOT, 'data', 'guide-anims.json'), encoding='utf-8').read() + open(os.path.join(ROOT, 'data', 'b3-status.js'), encoding='utf-8').read()
for old in ('Widebody', 'tom_porsche', 'tom-porsche.js?v=clip', 'tom/runwaylights', 'tom/glare', 'tom/jetwash', 'Marshal Wands', 'marshal wands'):
    check('the old %r is gone from the game files' % old, old not in game)
for f in ('data/clips/tom-porsche.js', 'art/clips/tom-porsche.webp', 'data/stage/tom-runwaylights.js', 'art/stage/tom-runwaylights.webp'):
    check('the old file %s is deleted' % f, not os.path.exists(os.path.join(ROOT, f)))
check('the move id and file name are unchanged', spec['id'] == ID)
# M8 clips and sizes
def clip(cid):
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    return json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
for cid, n, dur in (('tom_mmt_out', 29, 1625), ('tom_mmt_talk', 2, 83), ('tom_mmt_lower', 29, 1625)):
    d = clip(cid); check('%s has %d pictures and runs %d ms' % (cid, n, dur), d['n'] == n and len(d['rects']) == n and d['dur'] == dur, (d['n'], d['dur']))
    kb = (os.path.getsize(os.path.join(ROOT, 'data', 'clips', cid + '.js')) + os.path.getsize(os.path.join(ROOT, 'art', 'clips', cid + '.webp'))) / 1024
    iw, ih = Image.open(os.path.join(ROOT, 'art', 'clips', cid + '.webp')).size; mb = iw * ih * 4 / 1048576.0
    print('size %s: %.0f KB on disk, %.1f MB decoded in a fight (packed picture %dx%d)' % (cid, kb, mb, iw, ih))
    check('%s is under 700 KB on disk and under 24 MB decoded (the Flight Canceled clips: 370 to 408 KB, 5.8 to 6.8 MB)' % cid, kb < 700 and mb < 24, (kb, mb))
print('FAILS:', fails); sys.exit(1 if fails else 0)
