#!/usr/bin/env python3
"""movebench/konami_test.py (polishloop6e, card c-polishloop6): Tom's Konami Code (Gamer Geek Capstone) as a studio assembly: the engine's 1.5 s banner, then 9.75 s of parts
(claude/studio/beats/konami_code.json). kfkc2 (2026-12-10): the clips are Tom's own keyframe bridges kc1 to kc4 (H3 Max, Bria cut-outs; tools/clip-bake/gg_bake.py kc), the floor controller is his flat picture drawn in floor perspective (sy), and the step-outs are tools/polish/kc_wire.py's.
  K1 the parts in order (stand, hopon, ten hops, breath, wavehold, victory, two fist pumps, lives, down, home) with their clips, and their engine durations plus pads add to 9.750 s (plus or minus 0.01);
  K2 every part at home with pad 0; the hops alternate forward and backward; every sped part shows at least 8 pictures a second and none is faster than 4 times;
  K3 the engine's own play (B3BENCH.golden): the video states start within 0.04 s of the plan, one hit at 5.18 s on the move clock and none before, the line said at 0.90 s, no fault;
  K4 the mouth: every hop names the mouth-open copy tom_kc_hop_talk (the same picture count), ten windows one per word, the last one (A!) the longest, closed after A;
  K5 seams with no pop (outline overlap at least 0.95 on the keyed frames from the mattes): hop on end to hop start, hop start to the victory start (the A hold), victory end to the lives hold,
     the lives hold to the down start, the down end to the standing pose;
  K6 index.html loads the seven clips; the line is Tom's in data/lines.js; no animatic stand-in (pose/...) is left in the file; every stage object has its picture;
  K7 the clips' picture counts and lengths, and their sizes on disk and decoded (printed);
  K8 (polishloop6f, kfkc2) each hop's landing, with the hop's own sideways travel inside its video added, is in the middle of its button of the floor controller (hop on: the D-pad; then up, up, down, down, left, right, left, right, B, A);
  K9 (kfkc2) the landing offsets the wiring uses are the ones measured on the baked bridge frames, and the floor controller is drawn squashed (sy 0.5 to 0.6) at every key.
Usage (repo root): python3 -I tools/movebench/konami_test.py. Prints FAILS: [] when all pass."""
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
ID = 'move:konami_code'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-konami-code.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']
ORDER = ['stand', 'hopon'] + ['hop%d' % i for i in range(1, 11)] + ['breath', 'wavehold', 'victory', 'pump1', 'pump2', 'lives', 'down', 'home']   # polishloop6f: the spring at 5.20 s (critic round 2, L2 and L3), two fist pumps under +30 LIVES (L6), the arms down at 8.00 s (round 3, L3)
CLIPS = {'stand': 'tom_idle', 'hopon': 'tom_kc_hopon', 'breath': 'tom_kc_balance', 'wavehold': 'tom_kc_balance', 'victory': 'tom_kc_victory', 'pump1': 'tom_kc_victory', 'pump2': 'tom_kc_victory', 'lives': 'tom_kc_lives', 'down': 'tom_kc_down', 'home': 'tom_idle'}
check('K1 the parts in order', [p['id'] for p in parts] == ORDER, [p['id'] for p in parts])
check('K1 each part plays its clip', all(p['clip'] == CLIPS.get(p['id'], 'tom_kc_hop') for p in parts), [(p['id'], p['clip']) for p in parts])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('K1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    P = pg.evaluate("""(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          const T=p.talk?BCLIPS[p.talk.clip]:null;
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,talkN:T?T.n:null,baseN:base?base.n:null,pps:V.n/(V.dur/1000)}); }
        return {parts:out,banner:B3G_CAPBANNER.dur}; }""", ID)
    br.close(); srv.shutdown()
BANNER = P['banner']
t = 0.0; plan = {}
for p in P['parts']:
    plan[p['id']] = (round(t, 3), round(t + p['dur'] + p['pad'], 3)); t += p['dur'] + p['pad']
check('K1 the parts add to 9.750 s after the banner (is %.3f)' % t, abs(t - 9.75) <= .01, t)
for pid in ORDER:
    b = [q for q in parts if q['id'] == pid][0]['budget']; s, e = plan[pid]
    check('K1 %s lasts its planned %.2f s (is %.3f)' % (pid, b, e - s), abs((e - s) - b) <= .02, (s, e))
# K2
check('K2 every part at home with pad 0', all(p.get('at') == 'home' and p.get('pad') == 0 for p in parts))
check('K2 the pumps go backward then forward (pump 1 reversed), so the last ends on the V', all(bool(p.get('reverse')) == (int(p['id'][4:]) % 2 == 1) for p in parts if p['id'].startswith('pump')))
check('K2 the hops alternate forward and backward (even hops reversed)', all(bool(p.get('reverse')) == (int(p['id'][3:]) % 2 == 0) for p in parts if re.match(r'hop\d', p['id'])))
for p in parts:
    if 'speed' in p and p['clip'] != 'tom_idle':
        pp = [q for q in P['parts'] if q['id'] == p['id']][0]
        check('K2 %s at %.2fx shows %.0f pictures a second (8 or more) and is not over 4 times' % (p['id'], p['speed'], pp['pps']), p['speed'] <= 4 and pp['pps'] >= 8, (p['speed'], pp['pps']))
# K3
segs = [(s['label'], s['a'] - TICK - BANNER, s['b'] - TICK - BANNER) for s in g['video']]
labs = [s[0] for s in segs]
check('K3 the real play shows the Konami clips (hop on, hops, victory, down)', all(any(x in l for l in labs) for x in ('kc hopon', 'kc hop', 'kc victory', 'kc down')), labs)
for lab, want in (('kc hopon', 0.6), ('kc victory', 5.2), ('kc down', 7.9)):
    s = [x for x in segs if x[0].endswith(lab)]
    check('K3 %s starts at %.2f s (is %s)' % (lab, want, ['%.3f' % x[1] for x in s]), s and abs(s[0][1] - want) <= .04, s)
hits = [b for b in g['beats'] if b['b'] == 'hit']
check('K3 one hit at 5.18 s on the move clock and none before', hits and all(abs(b['t'] - TICK - BANNER - 5.18) <= .05 for b in hits), g['beats'])
SS = [(s['do'], round(s['t'] - TICK - BANNER, 2)) for s in g['stage']]
check('K3 the line is said at 0.90 s', any(d == 'say' and abs(b - .9) <= .05 for d, b in SS), SS)
check('K3 the closing white flash at 9.70 s', any(d == 'flash' and abs(b - 9.7) <= .05 for d, b in SS), SS)
check('K3 he steps home under the flash, done before the move ends (9.68 s in 0.05 s; critic round 3, L12)', [(x['at'], x.get('in'), x['px'], x.get('py', 0)) for x in steps if x['do'] == 'stepout'][-1] == (9.68, 0.05, 0, 0))
check('K3 no fault in the play', not g.get('faults'), g.get('faults'))
# K4
hp = [p for p in parts if re.match(r'hop\d', p['id'])]
check('K4 every hop names the mouth-open copy tom_kc_hop_talk', all(p.get('talk', {}).get('clip') == 'tom_kc_hop_talk' for p in hp))
pp = [q for q in P['parts'] if q['id'] == 'hop1'][0]
check('K4 the copy has the same picture count as the hop (%s and %s)' % (pp['talkN'], pp['baseN']), pp['talkN'] == pp['baseN'] and pp['talkN'] == 28)
win = hp[0]['talk']['windows']
check('K4 ten windows, one per word, in order and apart', len(win) == 10 and all(a < b for a, b in win) and all(win[i][1] <= win[i + 1][0] for i in range(9)), win)
check('K4 the last window (A!) is the longest and ends by 3.7 s into the line', (win[-1][1] - win[-1][0]) == max(b - a for a, b in win) and win[-1][1] <= 3.7, win[-1])
check('K4 each word opens as its hop starts (0.37 s apart, from 0.04 s)', all(abs(win[k][0] - (0.37 * k + .04)) < 1e-6 for k in range(10)))
# K5
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'gamer-geek', 'bridges')
mats, raws = {}, {}
for k in ('kc1-S-A', 'kc2-A-A2', 'kc3-A-B', 'kc4-B-S'): mats[k], raws[k] = sm.decode(os.path.join(BR, k + '-matte.webm'), os.path.join(BR, k + '.mp4'))
def fm(k, i):
    a, h, gp = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
for lab, a, b in [('hop on end (kc1 frame 25) to hop start (kc2 frame 0)', fm('kc1-S-A', 25), fm('kc2-A-A2', 0)),
                  ('the A hold (kc1 frame 38) to hop start (kc2 frame 0)', fm('kc1-S-A', 38), fm('kc2-A-A2', 0)),
                  ('hop start, the A hold (kc2 frame 0), to the victory start (kc3 frame 0)', fm('kc2-A-A2', 0), fm('kc3-A-B', 0)),
                  ('victory end (frame 29) to the first pump (frame 26)', fm('kc3-A-B', 29), fm('kc3-A-B', 26)),
                  ('the last pump (frame 26) to the lives hold (frame 34)', fm('kc3-A-B', 26), fm('kc3-A-B', 34)),
                  ('lives hold (kc3 frame 38) to the down start (kc4 frame 0)', fm('kc3-A-B', 38), fm('kc4-B-S', 0)),
                  ('down end (kc4 frame 23) to the standing pose (kc1 frame 0)', fm('kc4-B-S', 23), fm('kc1-S-A', 0))]:
    v = iou(a, b); check('K5 seam no pop: %s  overlap %.3f' % (lab, v), v >= .95, v)
# K6
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('K6 index.html loads the seven clips', all(('data/clips/%s.js' % c) in idx for c in ('tom_kc_hopon', 'tom_kc_hop', 'tom_kc_hop_talk', 'tom_kc_balance', 'tom_kc_victory', 'tom_kc_lives', 'tom_kc_down')))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check("K6 the line is Tom's in data/lines.js (konami_code)", "konami_code:['Up, up, down, down, left, right, left, right, B, A!']" in lines)
check('K6 no animatic stand-in is left (no pose/ object or step)', not any(k.startswith('pose/') for k in objs) and not any(str(s.get('asset', '')).startswith('pose/') for s in steps))
for k in objs:
    f = os.path.join(ROOT, 'data', 'stage', k.replace('/', '-') + '.js')
    check('K6 the stage object %s has its picture (%s)' % (k, os.path.relpath(f, ROOT)), os.path.exists(f) and ('data/stage/%s.js' % k.replace('/', '-')) in idx)
check('K6 the floor controller at 0.65 of Tom (kfkc2: his flat picture, 514 x 227; kfkc3 smaller)', objs['tom/floorpad']['size'] == {'h': 0.65})
# K8 (kfkc2): the picture (art/stage/tom-floorpad.webp, 514 x 227) is drawn flat (sy) on the floor, centred rest[0]*SC left of Tom's home with its bottom rest[1]*SC below his feet, squashed about its bottom edge.
# Tom's scale 1.14356 and standing height 116.64 are the reel's fight at 951 x 648. A hop's landing is its step-out (px, py) plus where the hop's own video leaves his feet: the forward hop (kc2, A to A2) lands C_A2 px to the right of
# where the backward hop lands (C_A), both measured below (K9). Button centres in the picture's pixels are in tools/polish/kc_wire.py.
SC, TH, PW, PH = 1.14356, 116.64, 514, 227
kw = load('kc_wire', 'tools/polish/kc_wire.py'); BTN, C_A, C_A2 = kw.BTN, kw.C_A, kw.C_A2
roll = [x for x in steps if x['do'] == 'roll' and x.get('id') == 'pad'][0]; ps = TH * objs['tom/floorpad']['size']['h'] / PH; sy = roll['keys'][1]['sy']
outs = [x for x in steps if x['do'] == 'stepout' and x['at'] < 9][:11]
check('K8 eleven step-outs: the hop on and ten hops, each at its hop\'s start', [x['at'] for x in outs] == [.6] + [round(.9 + .37 * k, 2) for k in range(10)], [x['at'] for x in outs])
hopp = [q for q in parts if q['id'] == 'hopon' or re.match(r'hop\d', q['id'])]
for want, x, q in zip(['dpad', 'up', 'up', 'down', 'down', 'left', 'right', 'left', 'right', 'B', 'A'], outs, hopp):
    c = C_A if (q['id'] == 'hopon' or q.get('reverse')) else C_A2          # a backward hop ends at A, a forward one at A2
    relx = roll['rest'][0] * SC - x['px'] + c; u = PW / 2 + relx / ps
    v = PH - (-roll['rest'][1] * SC - x.get('py', 0)) / (ps * sy)
    bu, bv = BTN[want]
    check('K8 %s lands on %s (foot at %.0f, %.0f in the picture; button %.0f, %.0f)' % (q['id'], want, u, v, bu, bv), abs(u - bu) <= 6 and abs(v - bv) <= 8, (u, v, bu, bv))
# K9
def feetx(m):
    ys, xs = np.where(m); sel = ys > ys.max() - .04 * (ys.max() - ys.min()); return float(xs[sel].mean()), float(ys.max() - ys.min())
f0, H0 = feetx(fm('kc1-S-A', 0)); gs = TH / H0
cA = (feetx(fm('kc2-A-A2', 0))[0] - f0) * gs; cA2 = (feetx(fm('kc2-A-A2', 27))[0] - f0) * gs
check('K9 the hop lands at A %.1f px (wired %.1f) and at A2 %.1f px (wired %.1f) from the standing feet, within 1 px' % (cA, C_A, cA2, C_A2), abs(cA - C_A) <= 1 and abs(cA2 - C_A2) <= 1, (cA, cA2))
check('K9 the floor controller is drawn squashed to 0.5 to 0.6 at every key', all(.5 <= k.get('sy', 1) <= .6 for k in roll['keys']), [k.get('sy') for k in roll['keys']])
# K7
def clip(cid):
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    return json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
for cid, n, dur in (('tom_kc_hopon', 26, 1083), ('tom_kc_hop', 28, 1167), ('tom_kc_hop_talk', 28, 1167), ('tom_kc_balance', 2, 83), ('tom_kc_victory', 30, 1250), ('tom_kc_lives', 2, 83), ('tom_kc_down', 24, 1000)):
    d = clip(cid); check('K7 %s has %d pictures and runs %d ms' % (cid, n, dur), d['n'] == n and len(d['rects']) == n and abs(d['dur'] - dur) <= 1, (d['n'], d['dur']))
    kb = (os.path.getsize(os.path.join(ROOT, 'data', 'clips', cid + '.js')) + os.path.getsize(os.path.join(ROOT, 'art', 'clips', cid + '.webp'))) / 1024
    iw, ih = Image.open(os.path.join(ROOT, 'art', 'clips', cid + '.webp')).size; mb = iw * ih * 4 / 1048576.0
    print('size %s: %.0f KB on disk, %.1f MB decoded (packed picture %dx%d)' % (cid, kb, mb, iw, ih))
    check('K7 %s is under 700 KB on disk and under 24 MB decoded' % cid, kb < 700 and mb < 24, (kb, mb))
print('FAILS:', fails); sys.exit(1 if fails else 0)
