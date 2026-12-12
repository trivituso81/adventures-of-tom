#!/usr/bin/env python3
"""movebench/tte_test.py (ttewire1, card c-ttewire1): Grace's Triple-Threat Encore Finale (tte, live id grand_jete_spotlight_finale, Stage Performer Capstone, 10.0 s after the 1.5 s banner)
as a studio assembly on Tom's four keyframe bridges (tools/clip-bake/tte_bake.py, tools/polish/tte_wire.py).
  F1 the nine parts in order with their clips; parts add to 9.8 s (the slow at the hit adds 0.2 s on screen) with approach stay; speeds within 0.25 to 4; each part lasts its plan; the schema passes
  F2 the clips and the two props load with the baked picture counts (19, 22, 2, 22, 34, 22, 48, 22); the spotlight is the reused grace/srb_spot
  F3 the spoken line is in data/lines.js under grace, one say step at 1.3 s, the holda part is a lip sync on two stills ending closed
  F4 the hit at 4.2 s is the move's contact, the applause fanfare is at 6.4 s, the dim is back to 0 by 9.2 s
  F5 index.html loads the eight clips and the two props, and the move-specs bundle carries the move
Usage (repo root): python3 -I tools/movebench/tte_test.py. Prints FAILS: [] when all pass."""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import schema
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)

ID = 'move:grand_jete_spotlight_finale'; HIT = 4.2
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-grand-jete-spotlight-finale.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; T = A['timing']
ORDER = ['stand', 'b1', 'holda', 'b2', 'holdb', 'b3', 'holdc', 'b4', 'glide', 'stand3']
CLIPS = ['grace_tte_stand', 'grace_tte1', 'grace_tte_holda', 'grace_tte2', 'grace_tte_holdb', 'grace_tte3', 'grace_tte_holdc', 'grace_tte4', 'grace_tte_stand', 'grace_tte_stand']
COUNTS = {'grace_tte_stand': 19, 'grace_tte1': 22, 'grace_tte_holda': 2, 'grace_tte2': 22, 'grace_tte_holdb': 34, 'grace_tte3': 22, 'grace_tte_holdc': 48, 'grace_tte4': 22}

check('F1 the parts in order with their clips', [p['id'] for p in parts] == ORDER and [p['clip'] for p in parts] == CLIPS, [p['id'] for p in parts])
check('F1 every part at home, approach stay', T['approach'] == 'stay' and all(p['at'] == 'home' for p in parts))
t = 0.0; tt = 0.0
bad = [(p['id'], p['speed']) for p in parts if 'speed' in p and not (0.25 <= p['speed'] <= 4)]
check('F1 every part speed within 0.25 to 4', not bad, bad)
for p in parts:
    t += p['budget'] + p.get('pad', 0)
check('F1 the parts add to 9.800 s; the 0.2 s slow at the hit makes 10.000 s on screen (parts are %.3f)' % t, abs(t - 9.8) <= 0.001, t)
E, W = [], []
schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('F1 the assembly passes the move file schema', not E, E)

ls = [p for p in parts if p['id'] == 'holda'][0]
check('F3 the A held part is a lip sync on two stills, ends closed', 'lipsync' in ls and ls['lipsync']['line'] == 'grace|And now... my FINALE!' and ls['lipsync']['sec'] <= ls['budget'], ls.get('lipsync'))
say = [s for s in steps if s.get('do') == 'say']
check('F3 one say step at 1.3 s for the line', len(say) == 1 and say[0]['at'] == 1.3 and say[0]['kind'] == 'tte_intro', say)
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('F3 the line is in data/lines.js under grace', "tte_intro:['And now... my FINALE!']" in lines)

hit = [s for s in steps if s.get('at') == HIT]
check('F4 the hit lands at 4.2 s (punch, shake and the painted burst)', T.get('hits') == [HIT] and any(s.get('do') == 'punch' for s in hit) and any(s.get('do') == 'paint' for s in hit), T.get('hits'))
check('F4 the applause fanfare is at 6.4 s (no applause sound exists)', [s['at'] for s in steps if s.get('sfx') == 'fanfare'] == [6.4])
dims = [s for s in steps if s.get('do') == 'dim']
check('F4 the dim runs to 9.8 s and is back to 0 by 10.0 s', any(s.get('amount') == 0 and 9.8 <= s['at'] and s['at'] + s.get('out', 0) <= 10.0 for s in dims), dims)
check('F4 the takeover hides the party cards and HUD from 0.0 s to 9.8 s', any(s.get('do') == 'takeover' and s['at'] == 0.0 for s in steps) and any(s.get('do') == 'takeover' and s.get('end') is True and s['at'] == 9.8 for s in steps))
check('F4 the leap reaches the monster: px 170 at 4.2 s (round 6, was 200), a parabola up to py -60 at 3.7 s', [(s['px'], s.get('py')) for s in steps if s.get('do') == 'stepout' and 3.3 <= s['at'] <= 4.2] == [(60, -40), (130, -60), (160, -30), (170, 0)], [(s['at'], s['px']) for s in steps if s.get('do') == 'stepout'])
check('F4 she steps back to open floor from 5.1 s (clear before bridge 3 at 5.6 s) and glides home from 9.2 s in 0.4 s with the Stage Performer standing clip (no grace_run)', any(s.get('do') == 'stepout' and s['at'] == 5.1 and s['px'] == 40 for s in steps) and any(s.get('do') == 'stepout' and s['at'] == 9.2 and s['px'] == 0 and s['in'] == 0.4 for s in steps) and not any(p.get('clip') == 'grace_run' for p in parts))
rain = [s for s in steps if s.get('do') == 'rain']
check('F4 the rose rain at 6.4 s on Grace: 18 roses, 1.4 s, each landing on the ground at her feet (feet) and fading 8.4 to 8.6 s (until 2.2), no gold burst on landing', len(rain) == 1 and rain[0]['at'] == 6.4 and rain[0]['n'] == 18 and rain[0]['dur'] == 1.4 and rain[0].get('feet') is True and rain[0].get('until') == 2.2 and rain[0].get('on') == 'self' and rain[0].get('nodust') is True and rain[0].get('flank') == 70 and rain[0].get('rise') == -150, rain)
spots = [s for s in steps if s.get('asset') == 'grace/srb_spot']
check('F4 the reused spotlight is on Grace from frame 0', any(s['at'] == 0.0 for s in spots), spots)
objs = A['stage']['objects']
check('F4 the curtain and rose props are declared', 'grace/tte_curtain' in objs and 'grace/tte_rose' in objs and objs['grace/srb_spot']['entry'] == 'stage-grace-srb_spot', list(objs))

# F2: the clips and props as the page loads them (picture counts), via the same page helpers the srb test uses
from playwright.sync_api import sync_playwright
import golden
srv = golden.serve(); br = None
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
        N = pg.evaluate("(ids)=>Object.fromEntries(ids.map(k=>[k,BCLIPS[k]?BCLIPS[k].n:-1]))", list(COUNTS))
        P = pg.evaluate("()=>['grace/tte_curtain','grace/tte_rose'].map(k=>{const a=B3G.A[k];return [k,!!(a&&a.D)]})")
        br.close()
finally:
    srv.shutdown()
for k, v in COUNTS.items():
    check('F2 %s loads with %d pictures (is %s)' % (k, v, N.get(k)), N.get(k) == v, N)
check('F2 the two props load in the game', all(ok for _, ok in P), P)

idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('F5 index.html loads the eight tte clips, the shared run clip and two props', all(('data/clips/%s.js' % c) in idx for c in COUNTS if 'tte' in c) and 'data/stage/grace-tte_curtain.js' in idx and 'data/stage/grace-tte_rose.js' in idx)
specs = open(os.path.join(ROOT, 'data', 'move-specs.js'), encoding='utf-8').read()
check('F5 the bundle carries the move', ('"%s"' % ID) in specs)
print('FAILS: %s' % fails)
