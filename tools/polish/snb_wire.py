#!/usr/bin/env python3
"""tools/polish/snb_wire.py (rosekf6d, card c-rosekf6, 2026-12-11): wire Rose's Sneaky Nose Boop (snb, live id sneaky_nose_boop, Prankster Basic, 4.0 s) onto Tom's keyframes (baked by tools/clip-bake/snb_bake.py), free.
Rewrites data/moves/move-sneaky-nose-boop.json in place (rev + 1), then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Tom 12-11 08:51: bridge 2 is dropped (two misses); A to B and B to A are crisp snap cuts (a direct cut, no blend); bridge 1 plays forward 0.0 to 0.5 s and reversed 3.4 to 4.0 s; she creeps to the monster in A
0.6 to 1.5 s and home 2.9 to 3.4 s (timing.approach "slide": it glides on the part's first and last pictures, A); the boop is a snap cut to B at 1.8 s with a hit stop, the monster's squash, BOOP! and the
line "Boop!" (B / Bopen mouth swap, 1.8 to 2.3 s); the speed arrow (rose/snb_arrow, Tom's snb-prop-speedarrow.png) slides from the monster to her 2.0 to 2.4 s with a soft pink glow on her (a painted heal-cleanse light tinted pink at her feet, where she stands at the monster: a `glow` step is drawn at the home slot, Tom's feet); snap cut back to A at 2.6 s.
Timeline, move seconds:
  0.000 to 0.600 present  standing to A (the clip 0.5 s at speed 1, the last picture held 0.1 s)
  0.600 to 1.500          slide to the monster on A (approachSec 0.9)
  1.500 to 1.800 holda1   A held at the monster (the clip's last picture, 13 copies, speed 1.807)
  1.800 to 2.600 boopb    snap to B: hit mark at 1.8, B / Bopen on "Boop!" (voiced 0.05 to 0.35 s of the part), ends closed
  2.600 to 2.900 holda2   snap back to A
  2.900 to 3.400          slide home on A (returnSec 0.5)
  3.400 to 4.000 putaway  A to standing: bridge 1 backward at speed 0.833"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-sneaky-nose-boop.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
B1, HA = 500, 542            # baked clip lengths, ms
parts = [
 {'id': 'present', 'clip': 'rose_snb_b1', 'budget': 0.5, 'at': 'home', 'pad': 0.1, 'speed': 1.0, 'first': 'hero', 'marks': {'start': {'f': 0}},
  'action': 'Standing to A: her far hand comes up in front of her with one pointing index finger, knees bent a little, near arm loose (bridge snb1, pictures 0 to 11; the still tail 12 to 21 is cut).'},
 {'id': 'holda1', 'clip': 'rose_snb_holda', 'budget': 0.3, 'at': 'target', 'pad': 0, 'speed': round(HA / 300, 4),
  'action': 'A held at the monster: the far arm raised and pointing, sly closed grin (bridge snb1, picture 11 held).'},
 {'id': 'boopb', 'clip': 'rose_snb_held', 'budget': 0.8, 'at': 'target', 'pad': 0, 'marks': {'hit': {'f': 0}},
  'lipsync': {'line': 'rose|Boop!', 'sec': 0.5, 'hold': 0.8, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.05, 0.35]]},
  'action': 'Snap cut to B: the far arm straight out, the finger on the monster\'s nose, a big grin; Boop! on the snb-B / snb-Bopen mouth swap, ending closed.'},
 {'id': 'holda2', 'clip': 'rose_snb_holda', 'reuse': 'holda1', 'budget': 0.3, 'at': 'target', 'pad': 0, 'speed': round(HA / 300, 4),
  'action': 'Snap cut back to A, the arm raised again.'},
 {'id': 'putaway', 'clip': 'rose_snb_b1', 'reuse': 'present', 'reverse': True, 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(B1 / 600, 4), 'marks': {'start': {'f': 0}},
  'action': 'A to standing: bridge 1 backward, the finger comes in and she settles to a stand.'},
]
for q in parts:
    if q.get('reuse') is None: q.pop('reuse', None)
H = 'boopb.hit'
steps = [
 {'at': H, 'do': 'say', 'kind': 'boop'},
 {'at': H, 'do': 'freeze', 'ms': 80, 'for_hit': 1},
 {'at': H, 'do': 'sfx', 'sfx': 'ding'},
 {'at': H, 'do': 'foe', 'react': 'squash', 'for_hit': 1},
 {'at': H, 'do': 'words', 'text': 'BOOP!', 'where': 'over:target', 'size': 2, 'color': '#ffb3d9', 'hold': 0.8},
 {'at': 2.0, 'do': 'fly', 'asset': 'rose/snb_arrow', 'from': 'target', 'to': 'self_front', 'arc': 24, 'dur': 0.4, 'dy': -30},
 {'at': 2.4, 'do': 'sfx', 'sfx': 'pickup'},
 {'at': 2.4, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'stand_feet', 'h': 1.3, 'dur': 0.6, 'tint': '#ffb3d9', 'dy': -45, 'back': True, 'alpha': 0.35},
]
A = L['assembly']; A['parts'] = parts; A['budget'] = 4.0
A['timing'] = {'approach': 'slide', 'approachSec': 0.9, 'returnSec': 0.5, 'hits': [H], 'reachTall': {'minH': 100, 'px': 28}}
A['stage'] = {'objects': {'rose/snb_arrow': {'name': 'the small pink speed arrow', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.3, 'ar': 1.283}, 'entry': 'stage-rose-snb_arrow',
                                              'words': "Tom's snb-prop-speedarrow.png: a glossy pink and white double chevron pointing right (the family faces left, the arrow flies to her)"}}, 'steps': steps}
L['body'] = {'motion': 'strike'}
d['rev'] += 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T17:30:00Z', 'by': 'claude', 'what': "rosekf6d (Tom 12-11 08:51): Sneaky Nose Boop on Tom's keyframes: bridge 1 (standing to A) forward and backward, A and B as snap cuts, she creeps to the monster in A, the boop at 1.8 s with a hit stop, squash, BOOP! and the Boop! line on the B / Bopen mouth swap, the speed arrow flies from the monster to her with a pink glow, 5 parts over 4.0 s. The old prank-boop clip is gone."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'])
