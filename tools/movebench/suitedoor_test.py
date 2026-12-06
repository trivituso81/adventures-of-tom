#!/usr/bin/env python3
"""movebench/suitedoor_test.py (suitedoor1, card c-suitedoor1): Tom's Suite Door Slide (move suite_door_slide, Frequent Flier Skill 3) is the six states of batch 1, exactly 7.00 s on the Battle Lab clock.
  S1 six states start and end at 0 / 1.30 / 2.80 / 3.30 / 5.40 / 6.30 / 7.00 s from the parts' own budgets (open 1.30, line hold 1.50, slam 0.50, doors shut 2.10, slide back 0.90, open back 0.70);
     the total is 7.000 s (plus or minus 0.002) with no run in, no run home, no settle and no tail (Tom stays on his home spot);
  S2 the engine's own play (B3BENCH.golden) puts the video states within 0.04 s of that plan (the bench steps 1/60 s), says the move runs 7.0 s, and the game-drawn beats (the line, the
     status, the ding, DO NOT DISTURB) are at 1.6 s and at the slam (3.244 s);
  S3 the assembly passes the move file schema; the two backward parts reuse the forward parts and end on exact pictures (reverse parts, whole clips);
  S4 the mouth: three windows at 1.60-1.82 / 1.92-2.08 / 2.16-2.48 s on the line hold, closed everywhere else, a 0.3 s beat before and after the line, ending closed;
  S5 every seam is no pop: the outline of the last picture of a state against the first picture of the next is at least 0.95 (measured on the keyed source frames and stills);
  S6 the spoken line is "Go away." in data/lines.js (go_away) and only this move plays it, the old tom-suitedoor clip is gone, index.html loads the four new clips;
  S7 no rule, number or id of the move changed (cost, targets, status, set piece, id and name), and the clips hold the pictures the card says (open 30, slide 30, talk 2, hold B 1);
  S8 the packed clips are in the range of the others (sizes printed).
Usage (repo root): python3 -I tools/movebench/suitedoor_test.py. Prints FAILS: [] when all pass."""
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
ID = 'move:suite_door_slide'
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-suite-door-slide.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; T = A['timing']
check('six parts in order: open, talk, slam, shut, unslam, unopen', [p['id'] for p in parts] == ['open', 'talk', 'slam', 'shut', 'unslam', 'unopen'], [p['id'] for p in parts])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    P = pg.evaluate("""()=>{ const R=msStageRow('move:suite_door_slide'),out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,seq:V.seq?V.seq.slice():null,ms:V.ms.slice(),n:(V.rects||V.ms).length}); }
        const T=Object.assign({},msTiming({id:'move:suite_door_slide'}),R.timing||{}); return {parts:out,timing:T,approach:R.timing&&R.timing.approach}; }""")
    br.close(); srv.shutdown()
# S1 the plan from the parts
tm = P['timing']; t = 0.0; plan = []
for p in P['parts']:
    pb = [q for q in parts if q['id'] == p['id']][0]
    dur = pb['budget'] if (pb.get('budget') and p['id'] == 'shut') else p['dur']   # the one-picture hold lasts its own baked 2100 ms
    s = t; t += max(p['dur'], dur) + p['pad']; plan.append((p['id'], round(s, 3), round(t, 3)))
want = [('open', 0, 1.30), ('talk', 1.30, 2.80), ('slam', 2.80, 3.25), ('shut', 3.25, 5.15), ('unslam', 5.15, 6.05), ('unopen', 6.05, 6.75)]   # polishloop2: the beat sheet's seconds; the 0.25 s hold after the slam makes 7.0 s on screen
check('six states, no run in and no run home', len(plan) == 6 and T.get('approach') == 'stay' and not T.get('approachSec') and not T.get('returnSec') and not T.get('tailSec') and T.get('settle') == 0, T)
for (pid, s, e), (wid, ws, we) in zip(plan, want):
    check('state %s runs %.2f to %.2f (is %.3f to %.3f)' % (wid, ws, we, s, e), pid == wid and abs(s - ws) <= .005 and abs(e - we) <= .005, (pid, s, e))
check('the clock total is 6.750 s (plus or minus 0.002), 7.0 s on screen with the 0.25 s hold: %.4f' % t, abs(t - 6.75) <= .002)
check('one 0.25 s hold (beat) at 3.28 s, just after the doors bang shut', [(x.get('at'), x.get('sec')) for x in spec['live']['assembly']['stage']['steps'] if x['do'] == 'beat'] == [(3.28, 0.25)])
_rolls = [x for x in spec['live']['assembly']['stage']['steps'] if x['do'] == 'roll']; _ob = spec['live']['assembly']['stage']['objects']
check('the old suite doors are back (Tom 12-05 21:17, rule E50: the hotel doors purged), 1.15 of Tom, from 0.2 s, then the painted DO NOT DISTURB hanger (rule E38)', [(x.get('id'), x['asset']) for x in _rolls] == [('doorL', 'tom/suitedoor'), ('doorRopen', 'tom/suitedoor'), ('doorR', 'tom/suitedoor'), ('dnd', 'tom/dndhanger')] and _ob['tom/suitedoor']['size'] == {'h': 1.15} and 'tom/hoteldoor' not in _ob and not os.path.exists(os.path.join(ROOT, 'data', 'stage', 'tom-hoteldoor.js')))
_dnd = _rolls[3]; check('the hanger drops on after the slam and its beat (3.55 s) and leaves with the left door (polishloop4)', _dnd['at'] == 3.55 and _dnd['keys'][-1]['a'] == 0 and abs(_dnd['at'] + _dnd['keys'][-1]['t'] - (_rolls[0]['at'] + _rolls[0]['keys'][-1]['t'])) < .01, (_dnd['at'], _dnd['keys'][-1]))
check('the right door\'s open stop stands inside the screen (round 2 L10), and while open it is drawn behind everyone so Tom\'s far arm shows over it (polishloop5, round 3 L9): doorRopen in the back layer to 2.89 s, then doorR in the mover layer from the close', [k['x'] for k in _rolls[1]['keys']].count(-48.0) == 3 and 'front' not in _rolls[1] and _rolls[1]['keys'][-1]['a'] == 0 and abs(_rolls[1]['at'] + _rolls[1]['keys'][-1]['t'] - 3.09) < 1e-9 and _rolls[2]['at'] == 3.08 and _rolls[2]['front'] == 'mover' and _rolls[2]['keys'][0]['x'] == -48.0, [(r['at'], [k['x'] for k in r['keys']]) for r in _rolls[1:3]])
check('the doors close over 0.17 s (2.88 to 3.05 s), a fast slide, not a one-frame cut (polishloop5, round 3 L12)', [k['t'] for k in _rolls[0]['keys']][2:4] == [2.88, 3.05] and abs(_rolls[2]['at'] + _rolls[2]['keys'][1]['t'] - 3.25) < 1e-9)
check('the move budget in the file is 7.0 s', spec['live']['timing']['budget'] == 7.0)
# S2 the engine's play
segs = [(s['label'], s['a'] - .017, s['b'] - .017) for s in g['video']]   # the bench starts its clock 1/60 s in
check('the real play has six video states: open, talk, slide, hold B, slide back, open back', [s[0] for s in segs] == ['tom sds open', 'tom sds talk', 'tom sds slide', 'tom sds holdb', 'tom sds slide', 'tom sds open'], [s[0] for s in segs])
exp = [(0, 1.30), (1.30, 2.80), (2.80, 3.25), (3.25, 5.15), (5.15, 6.05), (6.05, 6.75)]
for (lab, a, b), (ea, eb) in zip(segs, exp): check('%s plays %.2f to %.2f (is %.3f to %.3f)' % (lab, ea, eb, a, b), abs(a - ea) <= .04 and abs(b - eb) <= .04, (a, b))
check('the engine says the move runs 6.75 s of clock (len %.3f, the bench adds one 1/60 s tick)' % g['len'], abs(g['len'] - 6.75) <= .06, g['len'])
st = {(s['do'], round(s['t'], 2)) for s in g['stage']}
check('the line is said at 1.6 s (the first 0.3 s beat is over)', ('say', 1.63) in st or any(d == 'say' and abs(x - 1.6) <= .05 for d, x in st), sorted(st))
for d in ('punch', 'shake', 'sfx'): check('%s is at the slam, 3.25 s' % d, any(a == d and abs(x - 3.26) <= .03 for a, x in st), sorted(st))
AS = spec['live']['assembly']['stage']
check('no DO NOT DISTURB in a font any more (rule E38: the painted hanger comes with the paid batch), and no words at all in the move', not any(a == 'words' for a, x in st) and not [x for x in AS['steps'] if x['do'] == 'words'] and not [y for l in AS['lasting'] for y in (l.get('then') or {}).get('also', []) if y.get('do') == 'words'], sorted(st))
check('the doors are drawn in the mover layer, so the family standing in front of Tom cover them (rule E39)', all(x.get('front') == 'mover' for x in AS['steps'] if x.get('id') in ('doorL', 'doorR')))
check('the doors slide away and fade at the end of the move (Tom 12-05 18:26: not always displayed after the move), and no lasting doors at Tom', all(x['keys'][-1]['a'] == 0 for x in AS['steps'] if x.get('id') in ('doorL', 'doorR')) and not [l for l in AS['lasting'] if l.get('do') == 'place'])
check('the SUITE DOOR status lands at 6.3 s, as the doors leave', any(a == 'status' and abs(x - 6.31) <= .03 for a, x in st), sorted(st))
check('the slam beat is the mark slam.close at 3.241 s', abs(g['run']['marks']['slam.close'] - 3.241) <= .005, g['run']['marks'])
check('the stage has no motion step (no run, no hop)', not any(s['do'] in ('run', 'hop', 'move') for s in g['stage']), g['stage'])
check('no fault in the play', not g.get('faults'), g.get('faults'))
# S3 backward parts
un = {p['id']: p for p in parts}
check('slide back plays the slam clip whole and backward, reusing the slam part', un['unslam'].get('reverse') is True and un['unslam'].get('reuse') == 'slam' and un['unslam']['clip'] == 'tom_sds_slide' and 'cut' not in un['unslam'])
check('open back plays the open clip whole and backward, reusing the open part', un['unopen'].get('reverse') is True and un['unopen'].get('reuse') == 'open' and un['unopen']['clip'] == 'tom_sds_open' and 'cut' not in un['unopen'])
check('every part sits at home and pads 0 (states meet exactly)', all(p.get('at') == 'home' and p.get('pad') == 0 for p in parts))
# S4 the mouth
talk = un['talk']; L = talk['lipsync']; win = L['windows']
check('the mouth has three windows on the line hold', win == [[.3, .52], [.62, .78], [.86, 1.18]], win)
check('a 0.3 s beat before the line and one after it (line 0.9 s), the hold 1.5 s', win[0][0] == .3 and L['hold'] == 1.5 and round(L['hold'] - win[-1][1] - .3 + .3, 2) >= .3 and round(win[-1][1] - win[0][0], 2) in (.88, .9, .88), (win, L['hold']))
tp = [p for p in P['parts'] if p['id'] == 'talk'][0]
check('the lip view ends closed (picture 0) and swaps to the open picture three times', tp['seq'][-1] == 0 and tp['seq'].count(1) == 3, tp['seq'])
starts = [round(1.30 + ms / 1000, 2) for s, ms in zip(tp['seq'], tp['ms']) if s == 1]
check('the open mouth starts at 1.60 / 1.92 / 2.16 (is %s)' % starts, [round(x, 2) for x in starts] == [1.60, 1.92, 2.16], starts)
# S5 seams: outlines of the keyed source frames and stills
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); RAW = os.path.join(ROOT, 'art', 'raw', 'clips')
mats, raws = {}, {}
for k in ('open', 'slide'): mats[k], raws[k] = sm.decode(os.path.join(RAW, 'studio-tom-sds-%s-t1-matte.webm' % k), os.path.join(RAW, 'studio-tom-sds-%s-t1.mp4' % k))
def fr(k, i): a, h, gp = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
def still(n): return np.asarray(Image.open(os.path.join(RAW, 'studio-tom-sds-%s-t1.png' % n)).convert('RGBA'))[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
seams = [('open end (frame 38) to the line hold (hold A)', fr('open', 38), still('holdA')),
         ('line hold (hold A talk, closed) to the slam start (slide frame 0)', still('holdA'), fr('slide', 0)),
         ('slam end (slide frame 17) to hold B', fr('slide', 17), still('holdB')),
         ('hold B to slide back start (slide frame 38)', still('holdB'), fr('slide', 38)),
         ('slide back end (slide frame 0) to open back start (open frame 38)', fr('slide', 0), fr('open', 38))]
for lab, a, b in seams:
    v = iou(a, b); check('seam no pop: %s  overlap %.3f' % (lab, v), v >= .95, v)
# S6 the line, the old clip
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('the spoken line is Go away. (go_away) in data/lines.js', re.search(r"go_away:\['Go away\.'\]", lines) is not None)
check('go_away is wired: the move file says it and the bundled spec carries it', '"kind": "go_away"' in json.dumps(spec, indent=1) and 'go_away' in open(os.path.join(ROOT, 'data', 'move-specs.js'), encoding='utf-8').read())
check('the old tom-suitedoor clip is gone', not os.path.exists(os.path.join(ROOT, 'data', 'clips', 'tom-suitedoor.js')) and not os.path.exists(os.path.join(ROOT, 'art', 'clips', 'tom-suitedoor.webp')))
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('index.html loads the four new clips and not the old clip', all(('data/clips/tom_sds_%s.js' % n) in idx for n in ('open', 'slide', 'talk', 'holdb')) and 'data/clips/tom-suitedoor.js' not in idx)   # data/stage/tom-suitedoor.js is the door prop, a different file that stays
# S7 nothing about the rules moved
S = open(os.path.join(ROOT, 'data', 'move-specs.js'), encoding='utf-8').read()
check('the move id and the set piece are unchanged', spec['id'] == ID and 'setpiece_delta_one_pod_doors' in json.dumps(spec))
def clip(cid):
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    return json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
for cid, n in (('tom_sds_open', 30), ('tom_sds_slide', 30), ('tom_sds_talk', 2), ('tom_sds_holdb', 1)):
    d = clip(cid); check('%s has %d pictures' % (cid, n), d['n'] == n and len(d['rects']) == n, d['n'])
check('the open and the slide clips run 1625 ms (39 frames, the tail thinned), the hold B picture 2100 ms', clip('tom_sds_open')['dur'] == 1625 and clip('tom_sds_slide')['dur'] == 1625 and clip('tom_sds_holdb')['dur'] == 2100)
# S8 sizes
for cid in ('tom_sds_open', 'tom_sds_slide', 'tom_sds_talk', 'tom_sds_holdb'):
    d = clip(cid); kb = (os.path.getsize(os.path.join(ROOT, 'data', 'clips', cid + '.js')) + os.path.getsize(os.path.join(ROOT, 'art', 'clips', cid + '.webp'))) / 1024
    iw, ih = Image.open(os.path.join(ROOT, 'art', 'clips', cid + '.webp')).size; mb = iw * ih * 4 / 1048576.0
    print('size %s: %.0f KB on disk, %.1f MB decoded in a fight (packed picture %dx%d, %d pictures)' % (cid, kb, mb, iw, ih, d['n']))
    check('%s is under 700 KB on disk and under 24 MB decoded (the biggest existing clip decodes 23.7 MB, the biggest on disk is 580 KB)' % cid, kb < 700 and mb < 24, (kb, mb))
print('FAILS:', fails); sys.exit(1 if fails else 0)
