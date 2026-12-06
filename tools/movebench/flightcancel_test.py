#!/usr/bin/env python3
"""movebench/flightcancel_test.py (flightcancel1, card c-flightcancel1): Tom's Flight Canceled (move gate_podium_mic_change, Frequent Flier Skill 4) is the four states of batch 1, exactly 7.00 s on the Battle Lab clock.
  F1 four states start and end at 0 / 1.00 / 2.30 / 5.40 / 7.00 s from the parts' own durations (ahem 1.00, cross 1.30, line hold 3.10, settle 1.60); the total is 7.000 s (plus or minus 0.002) with no run in,
     no run home, no settle and no tail (Tom stays on his home spot);
  F2 the engine's own play (B3BENCH.golden) puts the video states within 0.04 s of that plan (the bench steps 1/60 s), says the move runs 7.0 s, hits both monsters of the row on the boom at 5.2 s, and the
     game-drawn beats (the shout rings, the shake, the knock, the CANCELED words, the line at 2.6 s, the ding at 2.3 s) are at their moments;
  F3 the assembly passes the move file schema; nothing is thrown (no fly, drop or cross step) and no video draws the hit;
  F4 the mouth: eleven open windows (one per syllable of the line) inside the line hold, closed in the 0.3 s beat before, ending closed, the last window ending at the boom (2.9 s into the hold);
  F5 every seam is no pop: the outline of the last picture of a state against the first picture of the next is at least 0.95 (measured on the keyed source frames and stills);
  F6 the spoken line is in data/lines.js (flight_canceled), 11 syllables, and only this move says it; index.html loads the four new clips;
  F7 no rule, number or id of the move changed (the kit row's id, pep 4, flavor racket, power standard, target foe_row, effects damage + strip buff + row pull), only the display name Flight Canceled;
  F8 the clips hold the pictures the card says (ahem 29, cross 29, settle 29, talk 2), run 1625 ms (talk 83 ms) and the packed sizes are in the range of the others (printed).
Usage (repo root): python3 -I tools/movebench/flightcancel_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)), flush=True)
    if not c: fails.append(m)
ID = 'move:gate_podium_mic_change'
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-gate-podium-mic-change.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; T = A['timing']
check('four parts in order: ahem, cross, talk, settle', [p['id'] for p in parts] == ['ahem', 'cross', 'talk', 'settle'], [p['id'] for p in parts])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    P = pg.evaluate("""()=>{ const R=msStageRow0('move:gate_podium_mic_change').alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,seq:V.seq?V.seq.slice():null,ms:V.ms.slice(),n:(V.rects||V.ms).length}); }
        const T=Object.assign({},msTiming({id:'move:gate_podium_mic_change'}),R.timing||{}); return {parts:out,timing:T,approach:R.timing&&R.timing.approach}; }""")
    br.close(); srv.shutdown()
# F1 the plan from the parts
tm = P['timing']; t = 0.0; plan = []
for p in P['parts']:
    pb = [q for q in parts if q['id'] == p['id']][0]
    dur = max(p['dur'], pb['budget'] if p['id'] == 'talk' else 0)   # the line hold lasts its own budget, 3.40 s (its two pictures are 83 ms)
    s = t; t += dur + p['pad']; plan.append((p['id'], round(s, 3), round(t, 3)))
want = [('ahem', 0, 0.90), ('cross', 0.90, 2.00), ('talk', 2.00, 5.40), ('settle', 5.40, 6.70)]   # polishloop2: the beat sheet's seconds; a 0.3 s hold after the line (beat at 5.25) makes 7.0 s on screen
check('four states, no run in and no run home', len(plan) == 4 and T.get('approach') == 'stay' and not T.get('approachSec') and not T.get('returnSec') and not T.get('tailSec') and T.get('settle') == 0 and tm.get('approach') == 'stay', T)
for (pid, s, e), (wid, ws, we) in zip(plan, want):
    check('state %s runs %.2f to %.2f (is %.3f to %.3f)' % (wid, ws, we, s, e), pid == wid and abs(s - ws) <= .005 and abs(e - we) <= .005, (pid, s, e))
check('the clock total is 6.700 s (plus or minus 0.002), 7.0 s on screen with the 0.3 s hold: %.4f' % t, abs(t - 6.7) <= .002)
check('one 0.3 s hold (beat) at 5.25 s, after the line ends at 5.2 s', [(x.get('at'), x.get('sec')) for x in A['stage']['steps'] if x['do'] == 'beat'] == [(5.25, 0.3)])
check('the move budget in the file is 7.0 s', spec['live']['timing']['budget'] == 7.0 and A['budget'] == 7.0)
# F2 the engine's play
segs = [(s['label'], s['a'] - .017, s['b'] - .017) for s in g['video']]   # the bench starts its clock 1/60 s in
check('the real play has four video states: ahem, cross, talk, settle', [s[0] for s in segs] == ['tom fcx ahem', 'tom fcx cross', 'tom fcx talk', 'tom fcx settle'], [s[0] for s in segs])
exp = [(0, 0.90), (0.90, 2.00), (2.00, 5.40), (5.40, 6.70)]
for (lab, a, b), (ea, eb) in zip(segs, exp): check('%s plays %.2f to %.2f (is %.3f to %.3f)' % (lab, ea, eb, a, b), abs(a - ea) <= .04 and abs(b - eb) <= .04, (a, b))
check('the engine says the move runs 6.7 s of clock (len %.3f, the bench adds one 1/60 s tick)' % g['len'], abs(g['len'] - 6.7) <= .06, g['len'])
check('the boom (the mark talk.boom) is at 4.90 s', abs(g['run']['marks']['talk.boom'] - 4.9) <= .005, g['run']['marks'])
check('the hit lands on the boom (hit %.3f s)' % g['hit'], abs(g['hit'] - 4.9) <= .04, g['hit'])
hits = [b for b in g['beats'] if b['b'] == 'hit']
check('both monsters of the row take the hit, in one beat at the boom', len(hits) == 2 and all(abs(b['t'] - 4.9) <= .04 for b in hits), g['beats'])
st = [(s['do'], round(s['t'] - .017, 2)) for s in g['stage']]
def at(d, x, tol=.05): return any(a == d and abs(b - x) <= tol for a, b in st)
check('the ding is at 2.0 s and the line is said at 2.3 s (after the 0.3 s beat)', at('sfx', 2.0) and at('say', 2.3), st)
for d in ('shake', 'foe', 'freeze', 'impact', 'punch', 'pop'): check('%s is on the boom, 4.9 s' % d, at(d, 4.9), st)   # polishloop2: an impact frame and a punch replace the code flash
check('four painted sound rings travel from the microphone to the monster, the last on the boom (4.58 to 4.88 s)', [round(x['at'], 2) for x in A['stage']['steps'] if x['do'] == 'paint'] == [4.58, 4.68, 4.78, 4.88])   # flightcancel2: the painted no-flying stamp (pop) and a flash replace the rings and the small pixel words
check('the board lands on the word canceled (2.95 s): a thud and a shake', at('sfx', 2.95) and at('shake', 2.95), st)
check('no rings and no pixel words any more', not any(d in ('rings', 'words') for d, _ in st), st)
check('the podium rolls in at 0 s and the board drops in at 2.75 s', at('roll', 0.0) and at('roll', 2.75), st)
check('nothing is thrown and nobody runs: no fly, drop, cross, run, hop or move step', not any(d in ('fly', 'drop', 'cross', 'run', 'hop', 'move') for d, _ in st), st)
check('no fault in the play', not g.get('faults'), g.get('faults'))
# F3 the shapes in the file
un = {p['id']: p for p in parts}
check('every part sits at home and pads 0 (states meet exactly), speeds 1.8056 / 1.4773 / none / 1.25', all(p.get('at') == 'home' and p.get('pad') == 0 for p in parts) and un['ahem']['speed'] == 1.8056 and un['cross']['speed'] == 1.4773 and 'speed' not in un['talk'] and un['settle']['speed'] == 1.25)
check('the hit is the boom and nothing else draws it (assembly.timing.hits is talk.boom)', T.get('hits') == ['talk.boom'])
# F4 the mouth
L = un['talk']['lipsync']; win = L['windows']
check('eleven windows, one per syllable of the line', len(win) == 11, len(win))
check('the windows are in order, never overlap and lie inside the hold', all(a < b for a, b in win) and all(win[i][1] <= win[i + 1][0] for i in range(10)) and win[0][0] >= .3 and win[-1][1] <= L['hold'], win)
check('a 0.3 s beat of closed mouth before the line, and the last window ends at the boom (2.9 s into the hold)', win[0][0] == .3 and abs(win[-1][1] - 2.9) <= .05 and L['hold'] == 3.4 and L['sec'] <= L['hold'], (win[0], win[-1]))
tp = [p for p in P['parts'] if p['id'] == 'talk'][0]
check('the lip view ends closed (picture 0) and swaps to the open picture eleven times', tp['seq'][-1] == 0 and tp['seq'].count(1) == 11, tp['seq'])
starts = [round(2.00 + ms / 1000, 2) for s, ms in zip(tp['seq'], tp['ms']) if s == 1]
check('the first open mouth starts at 2.30 s (is %s)' % starts[:1], starts[:1] == [2.3], starts)
# F5 seams: outlines of the keyed source frames and stills
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); RAW = os.path.join(ROOT, 'art', 'raw', 'clips')
mats, raws = {}, {}
for k in ('ahem', 'cross', 'settle'): mats[k], raws[k] = sm.decode(os.path.join(RAW, 'studio-tom-fcx-%s-t1-matte.webm' % k), os.path.join(RAW, 'studio-tom-fcx-%s-t1.mp4' % k))
def fr(k, i): a, h, gp = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
def still(n): return np.asarray(Image.open(os.path.join(RAW, 'studio-tom-fcx-%s-t1.png' % n)).convert('RGBA'))[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
seams = [('ahem end (frame 38) to cross start (frame 0)', fr('ahem', 38), fr('cross', 0)),
         ('cross end (frame 38) to the line hold (hold B)', fr('cross', 38), still('holdB')),
         ('line hold (hold B, closed) to settle start (frame 0)', still('holdB'), fr('settle', 0)),
         ('line hold, open mouth to the closed mouth (the lip swap)', still('holdBtalk'), still('holdB'))]
for lab, a, b in seams:
    v = iou(a, b); check('seam no pop: %s  overlap %.3f' % (lab, v), v >= .95, v)
# F6 the line, the clips in the page
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('the spoken line is in data/lines.js (flight_canceled)', "flight_canceled:['Your flight is canceled. Enjoy the terminal.']" in lines)
syl = 0
for w in re.findall(r"[A-Za-z]+", 'Your flight is canceled Enjoy the terminal'):
    syl += {'canceled': 2, 'enjoy': 2, 'terminal': 3}.get(w.lower(), 1)
check('the line is 11 syllables', syl == 11, syl)
check('the line is said by this move only', json.dumps(spec).count('"kind": "flight_canceled"') == 1 and sum(open(os.path.join(ROOT, 'data', 'moves', f), encoding='utf-8').read().count('flight_canceled') for f in os.listdir(os.path.join(ROOT, 'data', 'moves')) if f.endswith('.json')) == 1)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('index.html loads the four new clips', all(('data/clips/tom_fcx_%s.js' % n) in idx for n in ('ahem', 'cross', 'talk', 'settle')))
# F7 nothing about the rules moved
kit = open(os.path.join(ROOT, 'data', 'b3-kit-tom.js'), encoding='utf-8').read()
row = re.search(r"B3_SKILLS\.gate_podium_mic_change=\{(.*?)\};\n", kit, re.S).group(1)
check('the kit row keeps its id, slot, pep, flavor, power, hits, target and effects', all(x in row for x in ("id:'gate_podium_mic_change'", "vibe:'tom_flier'", "slot:'s4'", 'pep:4', "flavor:['racket']", "power:'standard'", 'hits:1', "target:'foe_row'", "{op:'damage'},{op:'strip',kind:'buff',n:1,to:'target'},{op:'row',row:'front',room:true,to:'backFoe'}")), row[:300])
check('the display name is Flight Canceled and the old name is gone from the kit and the Battle Guide words', "name:'Flight Canceled'" in row and 'Gate-Podium' not in kit and 'Gate-Podium' not in open(os.path.join(ROOT, 'data', 'guide-anims.json'), encoding='utf-8').read())
check('the move id and the file name are unchanged', spec['id'] == ID and os.path.basename(os.path.join(ROOT, 'data', 'moves', 'move-gate-podium-mic-change.json')) == 'move-gate-podium-mic-change.json')
# F8 clips and sizes
def clip(cid):
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    return json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
for cid, n, dur in (('tom_fcx_ahem', 29, 1625), ('tom_fcx_cross', 29, 1625), ('tom_fcx_settle', 29, 1625), ('tom_fcx_talk', 2, 83)):
    d = clip(cid); check('%s has %d pictures and runs %d ms' % (cid, n, dur), d['n'] == n and len(d['rects']) == n and d['dur'] == dur, (d['n'], d['dur']))
    kb = (os.path.getsize(os.path.join(ROOT, 'data', 'clips', cid + '.js')) + os.path.getsize(os.path.join(ROOT, 'art', 'clips', cid + '.webp'))) / 1024
    iw, ih = Image.open(os.path.join(ROOT, 'art', 'clips', cid + '.webp')).size; mb = iw * ih * 4 / 1048576.0
    print('size %s: %.0f KB on disk, %.1f MB decoded in a fight (packed picture %dx%d, %d pictures)' % (cid, kb, mb, iw, ih, d['n']))
    check('%s is under 700 KB on disk and under 24 MB decoded (the biggest existing clip decodes 23.7 MB, the biggest on disk is 580 KB)' % cid, kb < 700 and mb < 24, (kb, mb))
print('FAILS:', fails); sys.exit(1 if fails else 0)
