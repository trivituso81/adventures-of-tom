#!/usr/bin/env python3
"""tools/polish/gbp_wire.py (rosekf1f, card c-rosekf1, 2026-12-11): wire Rose's Giant Bubble-Gum POP! (gbp, live id giant_bubble_gum_pop, Candy Crusher Skill 1, 5.0 s) onto Tom's keyframe
bridges (baked by tools/clip-bake/gbp_bake.py), free. Writes data/moves/move-giant-bubble-gum-pop.json (a new file), then run `python3 -I tools/movebench/bundle.py` to rebuild
data/move-specs.js. Plan: claude/studio/gbp-bridges-plan.md. Tom's timeline (12-10 22:39), 5.0 s:
  0.0 to 0.6  b1     standing to A: the pink gumball goes to her lips (17 pictures, 708 ms at 1.18x)
  0.6 to 0.9  holda  A held (4 copies of the last picture)
  0.9 to 1.3  b2     A to B: the lean, eyes close, lips push to an O (13 pictures, 542 ms at 1.355x)
  1.3 to 3.0  holdb  B held while the game blows the bubble (14 copies at 0.343x, 8.2 pictures a second)
  3.0 to 3.4  b3     B to C: she straightens, eyes open, a closed-lip smile, hands behind her back (18 pictures, 750 ms at 1.875x)
  3.4 to 4.5  talk   C held on the gbp-C / gbp-Copen mouth swap; "It was just ONE piece!" from 3.5 s for 1.0 s (ends 4.5 s)
  4.5 to 5.0  b4     C to standing: the hands come out from behind her back and clasp at her waist (16 pictures, 667 ms at 1.334x)
Stage (the game draws it; the videos show only her): the bubble (rose/gbp_bubble) grows from her lips 1.3 to 2.5 s to 1.3x her head height (head 283 of 807 px of the standing figure, so a
diameter of 0.456 of her height; the edge stays at her lips: it flies from `lips` to `bubble_big`, one radius further out, while it grows), floats to the monster 2.5 to 3.2 s, pops at 3.2 s
(rose/gbp_pop, a camera punch, the monster knocked back); the goo (rose/gbp_goo) lies flat around the monster's feet from 3.25 s for the Bubble Gum status (the rules apply it with the hit)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-giant-bubble-gum-pop.json')
LINE = 'rose|It was just ONE piece!'
B1, HA, B2, HB, B3, B4 = 708, 167, 542, 583, 750, 667     # baked clip lengths in ms (17, 4, 13, 14, 18 and 16 pictures at 24 a second)
BUB, POP, GOO = 'rose/gbp_bubble', 'rose/gbp_pop', 'rose/gbp_goo'
POPAT = 3.2
parts = [
 {'id': 'b1', 'clip': 'rose_gbp_b1', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(B1 / 600, 4), 'action': 'Standing to A: her nose-side hand brings a pink gumball to her mouth and the fingertips rest on her closed lips (bridge gbp1, pictures 0 to 16 of 22; the still tail is cut).'},
 {'id': 'holda', 'clip': 'rose_gbp_holda', 'budget': 0.3, 'at': 'home', 'pad': 0, 'speed': round(HA / 300, 4), 'action': 'A held, fingertips on her closed lips (bridge gbp1, picture 16 held).'},
 {'id': 'b2', 'clip': 'rose_gbp_b2', 'budget': 0.4, 'at': 'home', 'pad': 0, 'speed': round(B2 / 400, 4), 'action': 'A to B: the hand drops to her side in a loose fist, she leans in, her eyes close and her lips push into a small round O (bridge gbp2, pictures 0 to 12; the still tail is cut).'},
 {'id': 'holdb', 'clip': 'rose_gbp_holdb', 'budget': 1.7, 'at': 'home', 'pad': 0, 'speed': round(HB / 1700, 4), 'action': 'B held, eyes closed, lips in an O, while the bubble grows at her lips and floats to the monster (bridge gbp2, picture 12 held).'},
 {'id': 'b3', 'clip': 'rose_gbp_b3', 'budget': 0.4, 'at': 'home', 'pad': 0, 'speed': round(B3 / 400, 4), 'action': 'B to C: she straightens, her eyes open toward the viewer, a closed-lip smile, both hands behind her back (bridge gbp3, pictures 0 to 17; the still tail is cut).'},
 {'id': 'talk', 'clip': 'rose_gbp_held', 'budget': 1.1, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.0, 'hold': 1.1, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.14, 0.42], [0.5, 0.7], [0.76, 1.06]]},
  'action': 'C held, the closed-lip smile: It was just ONE piece! from 3.5 s for 1.0 s on the gbp-C / gbp-Copen mouth swap, ending closed.'},
 {'id': 'b4', 'clip': 'rose_gbp_b4', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(B4 / 500, 4), 'action': 'C to standing: both hands come out from behind her back and clasp in front of her waist (bridge gbp4, pictures 1 to 16).'},
]
# anchors (rows left of her middle, rows above her feet; 83 rows is her standing height; 0.1029 rows per picture pixel of the clip frame, middle x 416, feet row 1160):
# lips = the O on picture 12 of gbp2 at pixel (292, 610); bubble_big = the centre of a 1.3 x head bubble whose edge touches her lips (one radius, 19 rows, further out)
LIPS = [12.8, 56.6]; RADIUS = 19.0
steps = [
 {'at': 0.35, 'do': 'sfx', 'sfx': 'pickup'},
 {'at': 1.3, 'do': 'sfx', 'sfx': 'charge'},
 {'at': 1.3, 'do': 'sway', 'kind': 'bob', 'amp': 2.5, 'hz': 1.2, 'dur': 1.2, 'in': 0.2, 'out': 0.2},
 {'id': 'blow', 'at': 1.3, 'do': 'fly', 'asset': BUB, 'from': 'lips', 'to': 'bubble_big', 'dur': 1.2, 'arc': 0, 'grow': [0.3, 1.0], 'flip': True},
 {'id': 'float', 'at': 2.5, 'do': 'fly', 'asset': BUB, 'from': 'bubble_big', 'to': 'target', 'dur': POPAT - 2.5, 'arc': 8, 'flip': True},
 {'at': 2.5, 'do': 'sfx', 'sfx': 'whoosh'},
 {'id': 'hit', 'at': POPAT, 'do': 'pop', 'asset': POP, 'on': 'target', 'hold': 0.55, 'fade': 0.2, 'scale': 'target', 'grow': [0.55, 1.1]},
 {'at': POPAT, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'target', 'h': 0.9, 'dur': 0.4, 'dy': 10, 'tint': '#ff9fcb'},
 {'at': POPAT, 'do': 'sfx', 'sfx': 'splat'},
 {'at': POPAT, 'do': 'words', 'text': 'POP!', 'style': 'story', 'where': 'over:target', 'size': 2, 'color': '#ffc2dd', 'hold': 0.7},
 {'at': POPAT, 'do': 'foe', 'react': 'knock', 'px': 20},
 {'at': POPAT, 'do': 'shake', 'amp': 3, 'dur': 0.18},
 {'at': POPAT, 'do': 'punch', 'zoom': 1.06, 'on': 'target', 'in': 0.05, 'hold': 0.12, 'out': 0.3},
 {'at': POPAT + 0.05, 'do': 'pop', 'asset': GOO, 'on': 'target_feet', 'under': True, 'hold': 1.75, 'fade': 0.4},
 {'at': 3.5, 'do': 'say', 'kind': 'giant_bubble_gum_pop'},
 {'at': 3.5, 'do': 'words', 'text': 'It was just ONE piece!', 'style': 'story', 'where': 'over:self', 'dx': -95, 'dy': 30, 'size': 1, 'color': '#fff1cb', 'hold': 1.0},
 {'at': 3.95, 'do': 'sway', 'kind': 'bob', 'amp': 1.5, 'hz': 3, 'dur': 0.3, 'in': 0.08, 'out': 0.12},
]
objects = {
 BUB: {'name': 'the big pink bubble-gum bubble', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.456}, 'entry': 'stage-rose-gbp_bubble', 'words': "Tom's gbp-prop-bubble.png: one glossy pink bubble-gum bubble with a small knot"},
 POP: {'name': 'the popped bubble-gum splat', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.9}, 'entry': 'stage-rose-gbp_pop', 'words': "Tom's gbp-prop-pop.png: a burst of torn pink bubble-gum strands and drops"},
 GOO: {'name': 'the pink gum goo on the ground', 'kind': 'prop', 'bg': 'alpha', 'size': {'sw': 0.22}, 'entry': 'stage-rose-gbp_goo', 'words': "Tom's gbp-prop-goo.png: a flat puddle of stretchy pink gum seen from the side"},
}
L = {'body': {'clip': 'rose_gbp_b2', 'motion': 'cast'}, 'effects': []}
L['assembly'] = {'assembling': False, 'budget': 5.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [POPAT]},
  'stage': {'anchors': {'lips': LIPS, 'bubble_big': [round(LIPS[0] + RADIUS, 1), LIPS[1]]}, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 5.0, 'contact': {'step': 'hit'}, 'impactMs': int(POPAT * 1000), 'hitStop': 3}   # no beat or slow: none may play during the line (E15)
L['stage'] = {'steps': []}   # the engine plays an assembly only for a move with a stage (msStageRow0)
if os.path.exists(p): d = json.load(open(p, encoding='utf-8')); d['live'] = L; d['rev'] = d.get('rev', 1) + 1
else: d = {'v': 1, 'id': 'move:giant_bubble_gum_pop', 'rev': 1, 'live': L, 'draft': None, 'finished': None, 'log': []}
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T07:30:00Z', 'by': 'claude', 'what': "rosekf1f: Giant Bubble-Gum POP! on Tom's keyframe bridges gbp1 to gbp4 and the stills gbp-C, gbp-Copen (seven parts, 5.0 s: b1, holda, b2, holdb, b3, talk, b4), the bubble growing at her lips 1.3 to 2.5 s to 1.3x her head, floating to the monster, popping at 3.2 s with a camera punch, the goo at the monster's feet, It was just ONE piece! from 3.5 s for 1.0 s"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
