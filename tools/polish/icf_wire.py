#!/usr/bin/env python3
"""tools/polish/icf_wire.py (icfwire1, card c-rosekf1, 2026-12-11): wire Rose's Ice Cream Fling (icf, live id double_lamby_return_cart_blitz, Candy Crusher Capstone) onto Tom's keyframe
bridges (baked by tools/clip-bake/icf_bake.py), free. Rewrites the parts of data/moves/move-double-lamby-return-cart-blitz.json; every stage step after the release, the banner, the scoops,
the cone, the bursts and the exit stay as icfbanner1 made them (Tom 12-11 00:13: keep the live timeline, the fling release stays at 3.583 s of the body). Then run
`python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js. Parts (body seconds, the cut-in banner comes first and shifts everything by its 1.5 s):
  b1    0.000 to 1.000  standing to A: the cone comes out from behind her back (13 pictures, 542 ms at .542x)
  holda 1.000 to 2.583  A held (13 copies at .342x, 8.2 pictures a second)
  b2a   2.583 to 3.417  the lean and the wind-up (10 pictures, 417 ms at .5x)
  b2b   3.417 to 3.875  the toss, real speed (11 pictures, 458 ms); the cone leaves her hand at picture 4 (video picture 14) = fling.release 3.583 s, and is erased from there: the game draws the
                        scoops and the cone
  talk  3.875 to 6.675  B held on the icf-B / icf-Bopen mouth swap: "Ice cream for EVERYBODY!" from the hold's first picture (voiced 0.09 to 1.11 s and 1.30 to 2.64 s of the 2.8 s clip)
  b3    6.675 to 7.217  B to standing, hands together in front of her waist (13 pictures, 542 ms)
Anchors (rows left of her middle, rows above her feet; 0.1029 rows per picture pixel of the clip frame, middle x 416, feet row 1160): the released cone on video picture 14 sits at x 69 to 165,
y 170 to 396; its scoops are at about (125, 239) and its waffle at about (107, 293)."""
import json, os, copy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-double-lamby-return-cart-blitz.json')
LINE = 'rose|Ice cream for EVERYBODY!'
MS = {'b1': 542, 'holda': 542, 'b2a': 417, 'b2b': 458, 'b3': 542}
BUD = {'b1': 1.0, 'holda': 1.583, 'b2a': 0.833, 'b2b': 0.458, 'talk': 2.8, 'b3': 0.542}
sp = lambda k: round(MS[k] / (BUD[k] * 1000), 4)
parts = [
 {'id': 'b1', 'clip': 'rose_icf_b1', 'budget': BUD['b1'], 'at': 'home', 'pad': 0, 'speed': sp('b1'), 'action': 'Standing to A: from behind her back her far hand brings out an ice cream cone with three scoops and a cherry and holds it up at her chest (bridge icf1, pictures 0 to 12 of 22; the still tail is cut).'},
 {'id': 'holda', 'clip': 'rose_icf_holda', 'budget': BUD['holda'], 'at': 'home', 'pad': 0, 'speed': sp('holda'), 'action': 'A held, the cone up at her chest (bridge icf1, picture 12 held).'},
 {'id': 'b2a', 'clip': 'rose_icf_b2a', 'budget': BUD['b2a'], 'at': 'home', 'pad': 0, 'speed': sp('b2a'), 'action': 'A to B: she leans in, her near hand goes to her hip and the cone swings back for the toss (bridge icf2, pictures 0 to 9).'},
 {'id': 'b2b', 'clip': 'rose_icf_b2b', 'budget': BUD['b2b'], 'at': 'home', 'pad': 0, 'speed': sp('b2b'), 'marks': {'release': {'pic': 4}},
  'action': 'The toss: her far arm swings forward and up and the cone leaves her hand at picture 4 (bridge icf2, pictures 10 to 20); the cone is erased from the release on and the game draws it.'},
 {'id': 'talk', 'clip': 'rose_icf_held', 'budget': BUD['talk'], 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 2.8, 'hold': BUD['talk'], 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.09, 1.11], [1.3, 2.64]]},
  'action': 'B held, her open palm out and the other hand on her hip: Ice cream for EVERYBODY! on the icf-B / icf-Bopen mouth swap, ending closed.'},
 {'id': 'b3', 'clip': 'rose_icf_b3', 'budget': BUD['b3'], 'at': 'home', 'pad': 0, 'speed': sp('b3'), 'action': 'B to standing: her far arm comes down, her hand leaves her hip and both hands come together in front of her waist (bridge icf3, pictures 0 to 12).'},
]
TOWER, CONE = [30.0, 94.8], [31.8, 89.2]
SAY_AT = round(sum(BUD[k] for k in ('b1', 'holda', 'b2a', 'b2b')), 3)
d = json.load(open(p, encoding='utf-8')); L = d['live']; A = L['assembly']
A['parts'] = parts
st = A['stage']; st['anchors'] = {'tower': TOWER, 'cone': CONE}
for s in st['steps']:
    if s.get('at') == 'take.cone': s['at'] = 0.25
    elif s.get('at') == 'take.mouth': s['at'] = SAY_AT
    elif s.get('at') in ('fling.release', 'coneto.release'): s['at'] = 'b2b.release'
L['body'] = {'clip': 'rose_icf_b2b', 'motion': 'throw', 'marks': {'release': {'pic': 4}}, 'until': 'rose_icf_b2b'}
L['timing']['contact'] = {'mark': 'release'}
d['rev'] += 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T08:40:00Z', 'by': 'claude', 'what': "icfwire1 (Tom 12-11 00:13): Ice Cream Fling on Tom's keyframe bridges icf1 to icf3 and the stills icf-B and icf-Bopen (six parts: b1, holda, b2a, b2b, talk, b3, linear, no reverse plays). The live timeline is kept: the fling release stays at 3.583 s, the scoops, cone, bursts, banner, 1.35 camera and exit are unchanged. The cone is erased from the toss picture on and the game draws it from tower and cone anchors; \"Ice cream for EVERYBODY!\" now starts on the B hold on the B / Bopen mouth swap."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'body', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's, say at', SAY_AT)
