#!/usr/bin/env python3
"""tools/polish/scb_wire.py (scbkf3, card c-scbkf3, 2026-12-11): wire Grace's Sticker-Book Collage Bomb (scb, live id sticker_book_collage_bomb, Craft Artist Skill 3, 7.0 s) onto Tom's own
keyframe bridges (baked by tools/clip-bake/scb_bake.py), free. Writes data/moves/move-sticker-book-collage-bomb.json, then run `python3 -I tools/movebench/bundle.py`.
Tom's timeline (12-11 08:30):
  0.0 to 0.6   lift    standing to A: the book comes out from behind her back and opens at her chest (17 pictures, 708 ms at 1.18x)
  0.6 to 1.0   shake   A to B: both arms thrust the open book toward the monsters in one hard shake (14 pictures, 583 ms at 1.4575x)
  1.0 to 2.6   heldb   B held (the shake's last picture 13 times, 542 ms at 0.339x = 8 pictures a second; a part's pad stops at 0.5 s)
  2.6 to 3.1   snap    B to C: the book comes back to her chest and snaps shut (17 pictures, 708 ms at 1.416x)
  3.1 to 5.8   talk    scb-C held; "Everyone gets googly eyes!" from 3.2 s for 1.6 s on the scb-C / scb-Copen mouth swap, ending closed
  5.8 to 7.0   lower   C to standing: the closed book goes behind her back, the arms come down (28 pictures, 1167 ms at 0.9725x)
The game draws the sticker storm (googly eyes and stars flying from the open book to the monsters, 0.9 to 2.4 s); nothing is stuck on a monster's body (pops stand in the air in front of each)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-sticker-book-collage-bomb.json')
d = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'v': 1, 'id': 'move:sticker_book_collage_bomb', 'rev': 0, 'live': {'timing': {}, 'effects': []}, 'draft': None, 'finished': None, 'log': []}
L = d['live']
LINE = 'grace|Everyone gets googly eyes!'
LI, SH, HB, SN, LO = 708, 583, 542, 708, 1167   # baked clip lengths in ms (17, 14, 13, 17, 28 pictures)
GOOG, STAR = 'grace/scb_googly', 'grace/scb_star'
parts = [
 {'id': 'lift', 'clip': 'grace_scb_lift', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(LI / 600, 4), 'action': 'Standing pose to A: the pastel teal sticker book comes out from behind her back and opens at her chest (bridge scb1, 17 pictures).'},
 {'id': 'shake', 'clip': 'grace_scb_shake', 'budget': 0.4, 'at': 'home', 'pad': 0, 'speed': round(SH / 400, 4), 'action': 'A to B: both arms thrust the open book toward the monsters in one hard shake (bridge scb2, 14 pictures).'},
 {'id': 'heldb', 'clip': 'grace_scb_heldb', 'budget': 1.6, 'at': 'home', 'pad': 0, 'speed': round(HB / 1600, 4), 'action': 'The thrust held at full reach from 1.0 s to 2.6 s (the shake clip\'s last picture), while the game throws the stickers.'},
 {'id': 'snap', 'clip': 'grace_scb_snap', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(SN / 500, 4), 'action': 'B to C: the book comes back to her chest and snaps shut (bridge scb3, 17 pictures).'},
 {'id': 'talk', 'clip': 'grace_scb_held', 'budget': 2.7, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.6, 'hold': 2.7, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.14, 0.5], [0.62, 0.82], [0.92, 1.28], [1.38, 1.66]]},
  'action': 'scb-C held, the closed book flat on her chest: Everyone gets googly eyes! from 3.2 s for 1.6 s on the scb-C / scb-Copen mouth swap, ending closed.'},
 {'id': 'lower', 'clip': 'grace_scb_lower', 'budget': 1.2, 'at': 'home', 'pad': 0, 'speed': round(LO / 1200, 4), 'action': 'C to standing: the closed book goes behind her back and the arms come down (bridge scb4, 28 pictures).'},
]
HIT = 1.25
steps = [{'at': 0.15, 'do': 'sfx', 'sfx': 'whoosh'}, {'at': 0.62, 'do': 'sfx', 'sfx': 'whoosh'}]
# the sticker storm, 0.9 to 2.4 s: six stickers fly from the open book to the front monster, then land in the air in front of every monster in the row
fl = [(0.9, GOOG, 10, 1, 0.8, 0), (1.0, STAR, 14, -1, 0.7, -14), (1.05, GOOG, 8, 1, 0.6, 10), (1.1, STAR, 16, -1, 0.8, -8), (1.15, GOOG, 12, 1, 0.55, 6), (1.2, STAR, 10, -1, 0.6, -18), (1.3, GOOG, 14, -1, 0.7, 14), (1.4, STAR, 12, 1, 0.65, -4)]
for at, a, arc, sp, sc, dy in fl:
    steps.append({'at': at, 'do': 'fly', 'asset': a, 'from': 'book', 'to': 'target', 'arc': arc, 'spin': sp, 'dur': 0.34, 'scale': sc, 'dy': dy})
steps += [
 {'id': 'hit', 'at': HIT, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'target', 'h': 0.7, 'dur': 0.35, 'dy': 16},
 {'at': HIT, 'do': 'sfx', 'sfx': 'splat'},
 {'at': HIT, 'do': 'pop', 'asset': GOOG, 'on': 'each_target', 'dy': 36, 'hold': 1.2, 'scale': 1.0},
 {'at': 1.5, 'do': 'pop', 'asset': STAR, 'on': 'each_target', 'dx': -36, 'dy': 40, 'hold': 0.9, 'scale': 0.8},
 {'at': 1.7, 'do': 'pop', 'asset': GOOG, 'on': 'each_target', 'dx': 36, 'dy': 38, 'hold': 0.7, 'scale': 0.7},
 {'at': 1.85, 'do': 'sfx', 'sfx': 'bump'},
 {'at': HIT, 'do': 'words', 'text': 'STICKERED!', 'style': 'story', 'where': 'over:target', 'size': 2, 'color': '#ffd0ec', 'hold': 0.8},
 {'at': HIT, 'do': 'foe', 'react': 'knock', 'px': 12},
 {'at': HIT, 'do': 'punch', 'zoom': 1.04, 'on': 'targets', 'in': 0.06, 'hold': 0.14, 'out': 0.3},
 {'at': 2.6, 'do': 'sfx', 'sfx': 'bump'},
 {'at': 3.2, 'do': 'say', 'kind': 'sticker_book_collage_bomb'},
]
objects = {
 GOOG: {'name': 'the puffy googly-eye sticker', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.4}, 'entry': 'stage-grace-scb_googly', 'words': "Tom's scb-prop-googly.png: a puffy white googly-eye sticker with a black pupil"},
 STAR: {'name': 'the puffy pink star sticker', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.4}, 'entry': 'stage-grace-scb_star', 'words': "Tom's scb-prop-star.png: a puffy pink star sticker"},
}
L['assembly'] = {'assembling': False, 'budget': 7.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [HIT]},
  'stage': {'anchors': {'book': [22.8, 63.4]}, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 7.0, 'contact': {'step': 'hit'}, 'impactMs': int(HIT * 1000), 'hitStop': 3}
L['stage'] = {'steps': []}   # the engine plays an assembly only for a move with a stage
L.setdefault('effects', [])
d['rev'] = d.get('rev', 0) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T17:30:00Z', 'by': 'claude', 'what': "scbkf3: assembly built from Tom's keyframe bridges scb1 to scb4 (Bria mattes, trims 17, 14, 17, 28 pictures) and the stills scb-C, scb-Copen: lift, shake, B held 1.0 to 2.6 s while the game throws googly-eye and star stickers from the book, snap shut, C held with Everyone gets googly eyes! from 3.2 s, lower to standing at 7.0 s"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
