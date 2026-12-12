#!/usr/bin/env python3
"""tools/polish/lgh_wire.py (lghmatte2, card c-lgh4, 2026-12-11): wire Rose's Lamby Group Hug (lgh, move id kingdom_of_ten_thousand_blankets, Lamby Lover Capstone, 10.0 s after the engine's 1.5 s banner)
onto Tom's keyframe bridges and stills (baked by tools/clip-bake/lgh_bake.py), free. Edits data/moves/move-kingdom-of-ten-thousand-blankets.json in place (the banner, the hug beats of engine/b3-hug.js,
the hearts and the cut-in bust of lambyhug1 are kept; the old one-clip assembly and the old Lamby lunge picture are replaced); then run `python3 -I tools/movebench/bundle.py`.
  0.0 to 0.5    b1     Bridge 1 (22 pictures, 1.83x): standing to A
  0.5 to 2.2    talk   A / A open mouth swap while the line plays (0.6 to 1.9 s)
  4.6 / 6.4     the camera comes back to Rose for the hearts and the care beats, then whips to the monsters for the brace and the smash
  2.0 to 4.0    the giant Lambies hop in (lghlamby on the left, the Backup Lamby on the right) and stand on the ground line
  2.2 to 2.6    b2     Bridge 2 (2.29x): A to B
  2.6 to 5.3    holdb  B held
  4.0 to 5.5    hearts (4.0 and 4.7)
  5.0 to 7.0    heal, cleanse and shield: the quilt badges land on each of the family, Rose first, 0.25 s apart; the callout "Group Hug!" at 4.0
  5.3 to 5.7    b3     Bridge 3 (2.29x): B to C
  5.7 to 7.6    holdc  C held (the 2nd line "Lamby loves you!" is not in data/lines.js yet, so no mouth swap: heldc is baked and waits for it)
  6.33 / 7.0    the Lambies brace, then slam in on the monsters: the Sizzle hit at 7.07
  7.6 to 8.0    b3 backward;  8.1 to 8.5  b2 backward;  8.5 to 9.4  holda;  9.4 to 10.0  b1 backward
  8.0 to 9.0    the giant Lambies fade out and hop back out
Every bridge is within 0.25 to 4x; backward plays are free."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-kingdom-of-ten-thousand-blankets.json')
MS = {'b1': 917, 'b2': 917, 'b3': 917, 'helda': 83, 'holda': 2000, 'holdb': 2000, 'holdc': 2000}
sp = lambda clip, w: round(MS[clip] / (w * 1000), 4)
LINE = 'rose|A hug from Lamby AND Backup Lamby!'
parts = [
 {'id': 'b1', 'clip': 'rose_lgh_b1', 'budget': .5, 'at': 'home', 'pad': 0, 'speed': sp('b1', .5), 'first': 'hero',
  'action': 'Standing to A: Lamby comes round from behind her back and she holds it up (bridge lgh1, all 22 pictures).'},
 {'id': 'talk', 'clip': 'rose_lgh_helda', 'budget': 1.7, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.4, 'hold': 1.7, 'toggle': 0.1, 'skip': 0, 'trim': True,
              'windows': [[0.1, 0.25], [0.3, 0.5], [0.55, 0.65], [0.7, 0.9], [0.95, 1.1], [1.15, 1.3], [1.35, 1.4]]},
  'action': 'A held, Lamby up: the mouth swaps open and closed on lgh-A / lgh-Aopen from 0.6 s to 1.9 s, ending closed. The line is baked at 3.63 s and keeps playing after the mouth stops.'},
 {'id': 'b2', 'clip': 'rose_lgh_b2', 'budget': .4, 'at': 'home', 'pad': 0, 'speed': sp('b2', .4),
  'action': 'A to B: up on her toes, Lamby held higher (bridge lgh2, all 22 pictures).'},
 {'id': 'holdb', 'clip': 'rose_lgh_holdb', 'budget': 2.7, 'at': 'home', 'pad': 0, 'speed': sp('holdb', 2.7),
  'action': 'B held while the giant Lambies stand around and the hearts fly.'},
 {'id': 'b3', 'clip': 'rose_lgh_b3', 'budget': .4, 'at': 'home', 'pad': 0, 'speed': sp('b3', .4),
  'action': 'B to C: tiptoes, Lamby forward (bridge lgh3, all 22 pictures).'},
 {'id': 'holdc', 'clip': 'rose_lgh_holdc', 'budget': 1.9, 'at': 'home', 'pad': 0, 'speed': sp('holdc', 1.9),
  'action': 'C held, Lamby forward, while the Lambies brace and slam in. No mouth swap until the second line is in data/lines.js (rose_lgh_heldc is baked).'},
 {'id': 'b3back', 'clip': 'rose_lgh_b3', 'reuse': 'b3', 'reverse': True, 'budget': .4, 'at': 'home', 'pad': .1, 'speed': sp('b3', .4),
  'action': 'C to B: bridge 3 played backward.'},
 {'id': 'b2back', 'clip': 'rose_lgh_b2', 'reuse': 'b2', 'reverse': True, 'budget': .4, 'at': 'home', 'pad': 0, 'speed': sp('b2', .4),
  'action': 'B to A: bridge 2 played backward.'},
 {'id': 'holda', 'clip': 'rose_lgh_holda', 'budget': .9, 'at': 'home', 'pad': 0, 'speed': sp('holda', .9),
  'action': 'A held, Lamby up, mouth closed.'},
 {'id': 'b1back', 'clip': 'rose_lgh_b1', 'reuse': 'b1', 'reverse': True, 'budget': .6, 'at': 'home', 'pad': 0, 'speed': sp('b1', .6),
  'action': 'A to standing: bridge 1 played backward, Lamby goes behind her back.'},
]
steps = [
 {'at': 0, 'do': 'dim', 'amount': 0.4, 'in': 0.25, 'solo': True},
 {'at': 0.5, 'do': 'say', 'kind': 'lamby_hug'},
 {'at': 0.0, 'do': 'cam', 'zoom': 1.32, 'on': 'self', 'in': 0.45},
 {'at': 0.0, 'do': 'stepout', 'px': 150, 'in': 0.5, 'clear': 110},
 {'at': 0.0, 'do': 'spot', 'amount': 0.7, 'rgb': '255,184,92', 'in': 0.4},
 {'at': 0.0, 'do': 'sfx', 'sfx': 'charge'},
 {'at': 2.0, 'do': 'hug', 'beat': 'widen'},
 {'at': 2.0, 'do': 'spot', 'amount': 0.55, 'wide': True, 'in': 0.3},
 {'at': 2.0, 'do': 'hug', 'beat': 'lambs'},
 {'at': 2.6, 'do': 'cam', 'zoom': 1.22, 'on': 'targets', 'in': 0.22, 'free': True},
 {'at': 2.6, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 4.6, 'do': 'cam', 'zoom': 1.32, 'on': 'self', 'in': 0.4},
 {'at': 6.4, 'do': 'cam', 'zoom': 1.22, 'on': 'targets', 'in': 0.22, 'free': True},
 {'at': 4.0, 'do': 'hug', 'beat': 'callout', 'text': 'Group Hug!', 'ms': 800},
 {'at': 4.0, 'do': 'heart', 'from': 'self', 'to': 'family', 'dur': 0.8, 'arc': 50},
 {'at': 4.7, 'do': 'heart', 'from': 'self', 'to': 'family', 'dur': 0.8, 'arc': 60, 'color': '#ffd27a'},
 {'at': 5.0, 'do': 'hug', 'beat': 'care', 'each': 0.25},
 {'at': 6.33, 'do': 'hug', 'beat': 'brace'},
 {'at': 7.0, 'do': 'hug', 'beat': 'smash', 'stop': 2.8, 'pop': 1.5},
 {'at': 8.0, 'do': 'hug', 'beat': 'exit', 'dur': 1.0},
 {'at': 8.0, 'do': 'stepout', 'px': 0, 'in': 0.5},
 {'at': 8.7, 'do': 'dim', 'amount': 0, 'out': 0.35},
 {'at': 8.7, 'do': 'spot', 'amount': 0, 'out': 0.35},
 {'at': 8.7, 'do': 'cam', 'zoom': 1, 'in': 0.35},
]
d = json.load(open(p, encoding='utf-8'))
L = d['live']; A = L['assembly']
A['parts'] = parts; A['budget'] = 10.0
A['timing'] = {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'hits': [7.07], 'stagger': 0.14, 'wrap': 0}
sp_ = A['stage']['setpiece']; sp_['dur'] = 9.97; sp_['steps'] = steps
objs = A['stage']['objects']; objs.pop('rose/lambylunge', None)
objs['rose/lghlamby'] = {'name': 'Giant Lamby (standing)', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.9},
  'video': "art/raw/keyframes/rose-lamby-lover/lgh-prop-giantlamby-cut.png (Tom's standalone Lamby picture, cut out locally, no Bria), baked by bake_stage.py --bg alpha"}
L['timing']['budget'] = 10.0
what = ("lghmatte2: Lamby Group Hug (10.0 s after the banner) on Tom's keyframe bridges lgh1 to lgh3 (22 pictures each, Bria mattes fitted to 720 x 1280, all six endpoints within 1 px) and the stills lgh-A, lgh-Aopen, "
        "lgh-B, lgh-C: ten parts, the standing giant Lamby (rose/lghlamby) and the Backup Lamby crowd from 2.0 s, hearts 4.0 and 4.7, care beats from 5.0, brace 6.33, smash 7.0 and the Sizzle hit at 7.07, "
        "the crowd out 8.0 to 9.0, bridge 1 backward 9.4 to 10.0. The banner, the cut-in, the hearts and the hug beats of lambyhug1 are kept. data/lines.js is unchanged.")
d['rev'] += 1
d['log'] = [x for x in d['log'] if x.get('rev') != d['rev']] + [{'rev': d['rev'], 'at': '2026-12-11T20:30:00Z', 'by': 'claude', 'what': what}]
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
