#!/usr/bin/env python3
"""tools/polish/wct_test.py (wctmatte2): Mega Whoopee-Cushion Trap's wiring: the 10.0 s timeline, no drawn rings, every picture it names is baked and loaded, the small cushion handoff."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = lambda f: open(os.path.join(ROOT, f), encoding='utf-8').read()
ok = True
def check(n, c, extra=''):
    global ok; print(('PASS ' if c else 'FAIL ') + n + (' ' + str(extra) if extra else '')); ok = ok and bool(c)
d = json.load(open(os.path.join(ROOT, 'data/moves/move-mega-whoopee-cushion-trap.json'), encoding='utf-8')); A = d['live']['assembly']; P = A['parts']; S = A['stage']['setpiece']
tot = sum(p['budget'] + p.get('pad', 0) for p in P)
check('W1 the parts add to 10.0 s', abs(tot - 10.0) < 1e-6 and A['budget'] == 10.0 and S['dur'] == 10.0, tot)
t = 0; wins = {}
for p in P: wins[p['id']] = (round(t, 3), round(t + p['budget'], 3)); t += p['budget']
check('W2 the timeline is Tom\'s locked one', wins == {'b1': (0, .6), 'talk': (.6, 1.6), 'b2': (1.6, 2.0), 'heldb': (2.0, 3.4), 'b3': (3.4, 3.8), 'heldc': (3.8, 6.8), 'b4': (6.8, 7.2), 'heldd': (7.2, 9.4), 'b5': (9.4, 10.0)}, wins)
check('W3 no part is outside 0.25 to 4x', all(.25 <= p.get('speed', 1) <= 4 for p in P if p['id'] != 'talk'))
steps = S['steps']
check('W4 the drawn rings step is gone', not any(s['do'] == 'rings' for s in steps))
L = [s for s in steps if s.get('beat') == 'launch'][0]; G = [s for s in steps if s.get('beat') == 'blast'][0]; E = [s for s in steps if s.get('beat') == 'exit'][0]
check('W5 the small cushion slides 1.745 to 2.6 and grows to 3.4', L['at'] == 1.745 and abs(L['at'] + L['dur'] - 2.6) < 1e-9 and abs(L['at'] + L['dur'] + L['grow'] - 3.4) < 1e-9 and L['small'] == 'rose/wct_smallcushion')
check('W6 the toot, hit and shake are at 4.2 s', G['at'] == 4.2 and A['timing']['hits'] == [4.2] and any(s['do'] == 'shake' and s['at'] == 4.2 for s in steps))
check('W7 the cushion is gone by 8.0 s', abs(E['at'] + E['dur'] - 8.0) < 1e-9)
say = [s for s in steps if s['do'] == 'say'][0]
check('W8 the line is said at 0.6 s and is a kept line', say['at'] == .6 and say['kind'] == 'whoopee_sit' and 'whoopee_sit' in R('data/lines.js'))
check('W9 Excuse YOU is not wired', 'Excuse YOU' not in json.dumps(d['live']))
check('W10 banner, fart, burst and mega pictures are kept', all(k in A['stage']['objects'] for k in ('rose/proud', 'rose/cushion3q', 'rose/cushionflat', 'rose/wct_tootburst')))
idx = R('index.html')
for p in P:
    c = p['clip']; check('W11 %s is baked and loaded' % c, os.path.exists(os.path.join(ROOT, 'data/clips/%s.js' % c)) and os.path.exists(os.path.join(ROOT, 'art/clips/%s.webp' % c)) and 'data/clips/%s.js' % c in idx)
check('W12 the small cushion is baked and loaded', os.path.exists(os.path.join(ROOT, 'data/stage/rose-wct_smallcushion.js')) and os.path.exists(os.path.join(ROOT, 'art/stage/rose-wct_smallcushion.webp')) and 'data/stage/rose-wct_smallcushion.js' in idx)
check('W13 bridge 2 was baked with the cushion painted out from picture 8', 'Erased: a pink thing from video frame 8' in R('data/clips/rose_wct_b2.js'))
check('W14 the engine draws the small cushion and its growth', 'C.small' in R('engine/b3-whoopee.js') and 'a.small' in R('engine/b3-whoopee.js'))
check('W15 the line has a loudness envelope', 'rose|Everybody sit down!' in R('data/lipsync.js'))
eng = R('engine/b3-whoopee.js')
check('W16 no legacy ring burst anywhere', 'tubaburst' not in eng and 'tubaburst' not in json.dumps(d) and 'tubaburst' not in idx and not os.path.exists(os.path.join(ROOT, 'data/stage/rose-tubaburst.js')))
check('W17 the toot puff is baked and loaded', os.path.exists(os.path.join(ROOT, 'data/stage/rose-wct_tootburst.js')) and 'data/stage/rose-wct_tootburst.js' in idx and "burst:'rose/wct_tootburst'" in eng)
check('W18 the mega cushion is drawn mirrored (nozzle left)', 'const B3WP_FLIP=true' in eng)
check('W19 the toy cushion is in front and full opacity from its first frame', 'C.sw' in eng and 'alpha:1-g' in eng)
_front=eng[eng.index('function b3wpDrawFront'):]; _back=eng[eng.index('function b3wpDrawBack'):eng.index('function b3wpDrawFront')]
check('W21 the toy cushion is in front only while it slides (e<C.dur); the grow is drawn on the ground layer under the monsters', 'e>=0&&e<C.dur) {' in _front and 'e>=C.dur&&g<.98' in _back and 'C.small,C.x,C.y,w' in _back)
check('W22 the toy starts at .39 of Rose height (about 52 px wide at 951, measured on the recording)', 'sw:.39*H' in eng)
check('W20 a damage number is kept under the turn bar', "by=Math.max(by,g.y0+g.TB+10-p.y+56*kk)" in R('engine/b3-book.js'))
print('ALL PASS' if ok else 'FAILED'); sys.exit(0 if ok else 1)
