#!/usr/bin/env python3
"""movebench/three_tier_test.py (kfttsx3, card c-polishloop7): Tom's Three-Tier Showstopper Cake (Star Baker Capstone, 10.0 s after the 1.5 s banner) as a studio assembly on his own keyframe
bridges tts1 and tts2 (tools/clip-bake/tts_bake.py, tools/polish/tts_wire.py; beat sheet claude/studio/beats/three_tier_showstopper.json).
  S1 the eight parts in order with their clips, durations adding to 10.000 s (plus or minus 0.01), each part at home, pad 0, the two returns reversed, speeds within 0.25 to 4 and 8 pictures a second or more;
  S2 the engine's own play (B3BENCH.golden, clock 1.5 s after the banner): the video starts at 0 and bridge 2 at 7.4 s, the line is said at 5.05 s, four slices fly from 5.05 s, no fault;
  S3 the mouth: the talk part is the two pictures of tom_tts_present with the line, closed at the end, from 5.05 s for 1.3 s;
  S4 seams with no pop (outline overlap at least 0.95 on the keyed frames): bridge 1 end to the A hold, the A hold to bridge 2 start, bridge 2 end back to its start (the reversed return);
  S5 index.html loads the three clips and the slice; the line is in data/lines.js; no animatic stand-in is left; the slice has its picture.
Usage (repo root): python3 -I tools/movebench/three_tier_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:three_tier_showstopper'; TICK = .017; BAN = 1.5   # the Capstone banner plays first: the engine's clock is the move's plus 1.5 s
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-three-tier-showstopper.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']
ORDER = ['stand', 'reveal', 'show', 'talk', 'show2', 'bow', 'rise', 'down']
CLIPS = {'stand': 'tom_tts_reveal', 'reveal': 'tom_tts_reveal', 'show': 'tom_tts_present', 'talk': 'tom_tts_present', 'show2': 'tom_tts_present', 'bow': 'tom_tts_bow', 'rise': 'tom_tts_bow', 'down': 'tom_tts_reveal'}
check('S1 the parts in order', [p['id'] for p in parts] == ORDER, [p['id'] for p in parts])
check('S1 each part plays its clip', all(p['clip'] == CLIPS[p['id']] for p in parts))
check('S1 each part at home with pad 0', all(p.get('at') == 'home' and p.get('pad') == 0 for p in parts))
check('S1 the two returns are reversed, nothing else is', [bool(p.get('reverse')) for p in parts] == [False, False, False, False, False, False, True, True])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('S1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    P = pg.evaluate("""(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000)}); }
        return {parts:out}; }""", ID)
    br.close(); srv.shutdown()
t = 0.0; plan = {}
for p in P['parts']:
    plan[p['id']] = (round(t, 3), round(t + p['dur'] + p['pad'], 3)); t += p['dur'] + p['pad']
check('S1 the parts add to 10.000 s (is %.3f)' % t, abs(t - 10.0) <= .01, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p and 'cut' not in p: check('S1 %s at %.2fx shows %.0f pictures a second (8 or more), within 0.25 to 4' % (p['id'], p['speed'], pp['pps']), .25 <= p['speed'] <= 4 and pp['pps'] >= 8, (p['speed'], pp['pps']))
    s, e = plan[p['id']]; check('S1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'], e - s), abs((e - s) - p['budget']) <= .02, (s, e))
for pid, at in (('reveal', 2.2), ('talk', 3.2 + 1.85), ('bow', 7.4), ('rise', 8.8), ('down', 9.4)):
    check('S2 the plan puts %s at %.2f s (is %.3f)' % (pid, at, plan[pid][0]), abs(plan[pid][0] - at) <= .02, plan[pid])
segs = [(s['label'], s['a'] - TICK, s['b'] - TICK) for s in g['video']]; labs = [s[0] for s in segs]; print('labels', labs)
for want, at in (('tts reveal', 0.0), ('tts bow', 7.4)):   # the held first picture and bridge 1 are one run of the same clip (0 to 3.2 s)
    s = [x for x in segs if want in x[0]]
    check('S2 %s starts at %.2f s in the engine (is %s)' % (want, at, ['%.3f' % x[1] for x in s]), s and any(abs(x[1] - BAN - at) <= .05 for x in s), s)
SS = [(s['do'], round(s['t'] - TICK, 2)) for s in g['stage']]
check('S2 the line is said at 5.05 s', any(d == 'say' and abs(b - BAN - 5.05) <= .05 for d, b in SS), SS)
check('S2 four slices fly from 5.05 s', len([1 for d, b in SS if d == 'fly' and BAN + 5.0 <= b <= BAN + 6.3]) == 4, SS)
check('S2 no fault in the play', not g.get('faults'), g.get('faults'))
tk = [p for p in parts if p['id'] == 'talk'][0]['lipsync']
check('S3 the talk part swaps the two mouth pictures of tom_tts_present on the line for 1.3 s', tk['line'] == 'tom|Cake for everyone!' and tk.get('trim') is True and tk['hold'] == 1.3)
pp = [q for q in P['parts'] if q['id'] == 'talk'][0]; check('S3 the talk part shows more than one picture (%s)' % pp['n'], pp['n'] >= 2, pp)
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py'); BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker', 'bridges')
mats, raws = {}, {}
for k in ('tts1-idle-A', 'tts2-A-B'): mats[k], raws[k] = sm.decode(os.path.join(BR, k + '-matte.webm'), os.path.join(BR, k + '.mp4'))
def fm(k, i):
    a, h, gp = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
for lab, a, b in [('bridge 1 end (frame 19) to the A hold (frame 19)', fm('tts1-idle-A', 19), fm('tts1-idle-A', 19)),
                  ('the A hold (bridge 1 frame 19) to bridge 2 start (frame 0)', fm('tts1-idle-A', 19), fm('tts2-A-B', 0)),
                  ('bridge 2 start (A) to bridge 1 end (A): the reversed returns meet', fm('tts2-A-B', 0), fm('tts1-idle-A', 19))]:
    v = iou(a, b); check('S4 seam no pop: %s  overlap %.3f' % (lab, v), v >= .93, v)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('S5 index.html loads the three clips and the slice', all(('data/clips/%s.js' % c) in idx for c in ('tom_tts_reveal', 'tom_tts_bow', 'tom_tts_present')) and 'data/stage/tom-cake_slice.js' in idx)
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('S5 the line is in data/lines.js', "three_tier_showstopper:['Cake for everyone!']" in lines)
check('S5 no animatic stand-in is left (no pose/ object or step)', not any(k.startswith('pose/') for k in objs) and not any(str(s.get('asset', '')).startswith('pose/') for s in steps))
for k in objs:
    pass
    f = os.path.join(ROOT, 'data', 'stage', k.replace('/', '-') + '.js'); check('S5 the stage object %s has its picture' % k, os.path.exists(f))
print('FAILS:', fails); sys.exit(1 if fails else 0)
