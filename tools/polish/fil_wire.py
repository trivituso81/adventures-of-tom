#!/usr/bin/env python3
"""tools/polish/fil_wire.py (rosekf16, card c-rosekf16, 2026-12-11): wire Rose's The Floor Is Lava! (Lamby Lover Skill 3, ledger id lamby_floor_is_lava, move id lamby_floor_is_lava, 7.0 s) onto Tom's own
keyframe bridges and stills (baked by tools/clip-bake/fil_bake.py), free. Writes data/moves/move-lamby-floor-is-lava.json (a NEW file: data/moves/move-the-floor-is-lava.json is Nerds Toss and is never touched);
then run `python3 -I tools/movebench/bundle.py`. Plan: Tom's brief entry in claude/studio/rose-keyframe-brief.md and the beat sheet claude/studio/beats/lamby_floor_is_lava.json. Rose stays home (timing.approach "stay").
  0.0 to 0.5   in     Bridge 1, 19 pictures (0.792 s, played 1.58x): she stands, closes her eyes, Lamby comes round, she points ahead (A)
  0.5 to 2.6   talk   fil-A / fil-Aopen mouth swap: "The floor is LAVA! Get on a cushion!" from 0.5 s for 2.0 s, ending closed, A held 0.1 s more
  1.0          the game turns the monsters' floor to lava (under every monster, spreads in 0.4 s, then holds, fades 5.2 to 6.0)
  2.4          a couch cushion plops down beside her feet (toward the monsters)
  2.6 to 3.0   hop    Bridge 2 (all 22 pictures, played 2.29x): the crouch and the hop; in the air the game slides her onto the cushion (stepout, 9 px up); she lands on B on the cushion at 3.0 s
  3.0 to 5.2   bounce1 to bounce4  filbig2 (Tom 12-11 20:57: the jump is her own hop video, not the picture moving): Bridge 2 played backward, forward, backward, forward, 0.55 s each (1.67x), she springs up and lands four times on the cushion; a boing at each take-off, and the cushion squashes a little at each landing (squishAt)
  3.4          the lava splashes up under every monster: the hit (Sizzle, Toasty), the monsters hop and buzz
  3.6 to 4.4   a soft gold pool of light on the ground under her cushion, behind her (filfix1: under, alpha 0.45; the pillow shield)
  5.2 to 5.6   back   Bridge 2 played backward (2.29x): the hop down; in the air the game slides her back off the cushion (stepout 0)
  5.6 to 6.4   holda  fil-A held
  6.4 to 7.0   out    Bridge 1 played backward (1.32x): Lamby goes behind her back, the arm comes down; the cushion is gone by 6.4
Every bridge is within 0.25 to 4x."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-lamby-floor-is-lava.json')
LINE = 'rose|The floor is LAVA! Get on a cushion!'
GOLD, LAVA = '#ffe08a', '#ff7a2a'
MS = {'in': 792, 'hop': 917, 'helda': 83, 'holda': 2000}   # baked clip lengths, ms
W = {'in': .5, 'talk': 2.1, 'hop': .4, 'bounce': .55, 'back': .4, 'holda': .8, 'out': .6}
sp = lambda clip, w: round(MS[clip] / (w * 1000), 4)
parts = [
 {'id': 'in', 'clip': 'rose_fil_in', 'budget': W['in'], 'at': 'home', 'pad': 0, 'speed': sp('in', W['in']), 'first': 'hero',
  'action': 'Standing to A: her eyes close, Lamby comes round from behind her back to her chest and her far arm points ahead and down at the floor (bridge fil1, pictures 1 to 19; the still tail is cut).'},
 {'id': 'talk', 'clip': 'rose_fil_helda', 'budget': W['talk'], 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 2.0, 'hold': W['talk'], 'toggle': 0.1, 'skip': 0, 'trim': True,
              'windows': [[0.0, 0.14], [0.18, 0.38], [0.42, 0.5], [0.56, 0.76], [0.8, 0.98], [1.12, 1.26], [1.3, 1.4], [1.44, 1.5], [1.54, 1.72], [1.76, 1.94]]},
  'action': 'A held, pointing at the floor: The floor is LAVA! Get on a cushion! from 0.5 s for 2.0 s on the fil-A / fil-Aopen mouth swap, ending closed. The line is not baked yet.'},
 {'id': 'hop', 'clip': 'rose_fil_hop', 'budget': W['hop'], 'at': 'home', 'pad': 0, 'speed': sp('hop', W['hop']), 'marks': {'start': {'f': 0}, 'air': {'f': 0.5}},
  'action': 'A to B: she crouches and hops straight up and lands on her toes, both feet together (bridge fil2, all 22 pictures). In the air the game slides her onto the cushion.'},
] + [
 {'id': 'bounce%d' % (n + 1), 'clip': 'rose_fil_hop', 'reuse': 'hop', **({'reverse': True} if n % 2 == 0 else {}), 'budget': W['bounce'], 'at': 'home', 'pad': 0, 'speed': sp('hop', W['bounce']), 'marks': {'air': {'f': 0.5}},
  'action': ('B to A: the hop played backward, she springs up off the cushion and comes down in the pointing pose, still on the cushion (filbig2).' if n % 2 == 0
             else 'A to B: the hop played forward, she crouches, springs up and lands on her toes on the cushion (filbig2).')} for n in range(4)
] + [
 {'id': 'back', 'clip': 'rose_fil_hop', 'reuse': 'hop', 'reverse': True, 'budget': W['back'], 'at': 'home', 'pad': 0, 'speed': sp('hop', W['back']), 'marks': {'air': {'f': 0.5}},
  'action': 'B to A: the hop played backward, she hops down off the cushion into the pointing pose. In the air the game slides her back onto the grass.'},
 {'id': 'holda', 'clip': 'rose_fil_holda', 'budget': W['holda'], 'at': 'home', 'pad': 0, 'speed': sp('holda', W['holda']),
  'action': 'A held, pointing at the floor ahead, mouth closed.'},
 {'id': 'out', 'clip': 'rose_fil_in', 'reuse': 'in', 'reverse': True, 'budget': W['out'], 'at': 'home', 'pad': 0, 'speed': sp('in', W['out']),
  'action': 'A to standing: bridge 1 played backward, Lamby goes behind her back and her pointing arm comes down.'},
]
steps = [
 {'at': 0.5, 'do': 'say', 'kind': 'floor_is_lava'},
 {'at': 1.0, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 1.0, 'do': 'shake', 'amp': 2, 'dur': 0.4},
 {'at': 1.0, 'do': 'pop', 'asset': 'rose/floorlava-lava', 'on': 'each_target_feet', 'scale': 'target', 'dy': 14, 'under': True, 'grow': [0.25, 1], 'hold': 0.5, 'fade': 0.1},
 {'at': 1.38, 'do': 'pop', 'asset': 'rose/floorlava-lava', 'on': 'each_target_feet', 'scale': 'target', 'dy': 14, 'under': True, 'hold': 4.62, 'fade': 0.8},
 {'at': 2.4, 'do': 'sfx', 'sfx': 'pickup'},
 {'at': 2.4, 'do': 'pop', 'asset': 'rose/floorlava-cushion', 'on': 'self_feet', 'dx': 0, 'dy': 3, 'under': True, 'squish': True, 'squishAt': [0.6, 1.15, 1.7, 2.25], 'hold': 4.0, 'fade': 0.5},
 {'at': 2.86, 'do': 'stepout', 'px': 0, 'py': -13, 'in': 0.1},
 {'at': 3.2, 'do': 'sfx', 'sfx': 'boing'},
 {'at': 3.75, 'do': 'sfx', 'sfx': 'boing'},
 {'at': 4.3, 'do': 'sfx', 'sfx': 'boing'},
 {'at': 4.85, 'do': 'sfx', 'sfx': 'boing'},
 {'id': 'splash', 'at': 3.4, 'do': 'pop', 'asset': 'rose/floorlava-splash', 'on': 'each_target_feet', 'scale': 'target', 'tboost': 1.7, 'dy': -22, 'hold': 1.0, 'fade': 0.3},
 {'at': 3.4, 'do': 'sfx', 'sfx': 'stun'},
 {'at': 3.4, 'do': 'freeze', 'ms': 70},
 {'at': 3.4, 'do': 'shake', 'amp': 3, 'dur': 0.3},
 {'at': 3.4, 'do': 'glow', 'on': 'target', 'color': LAVA, 'dur': 0.7},
 {'at': 3.4, 'do': 'hop', 'on': 'target', 'px': 12, 'dur': 0.35},
 {'at': 3.4, 'do': 'foe', 'react': 'buzz', 'px': 3, 'hz': 26, 'dur': 0.5},
 {'at': 3.45, 'do': 'status'},
 {'at': 3.6, 'do': 'glow', 'on': 'self', 'color': GOLD, 'dur': 0.8, 'under': True, 'alpha': 0.45},
 {'at': 5.3, 'do': 'stepout', 'px': 0, 'py': 0, 'in': 0.1},
]
objects = {
 'rose/floorlava-lava': {'name': 'Lava floor', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.93}, 'video': "art/raw/keyframes/rose-lamby-lover/fil-prop-lava-cut.png (Tom's keyframe fil-prop-lava, Bria cut-out), baked by bake_stage.py --bg alpha"},
 'rose/floorlava-cushion': {'name': 'Couch cushion', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.6}, 'video': "art/raw/keyframes/rose-lamby-lover/fil-prop-cushion-cut.png (Tom's keyframe fil-prop-cushion, Bria cut-out), baked by bake_stage.py --bg alpha"},
 'rose/floorlava-splash': {'name': 'Lava splash', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.5}, 'video': "art/raw/keyframes/rose-lamby-lover/fil-prop-lavasplash-cut.png (Tom's keyframe fil-prop-lavasplash, Bria cut-out), baked by bake_stage.py --bg alpha"},
}
live = {'timing': {'budget': 7.0, 'impactMs': 3400, 'hitStop': 3}, 'stage': {'steps': []}, 'effects': [],
        'assembly': {'assembling': False, 'budget': 7.0, 'parts': parts,
                     'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [{'step': 'splash', 'plus': 0}]},
                     'stage': {'anchors': {}, 'objects': objects, 'steps': steps}}}
what = ("rosekf16: The Floor Is Lava! (Skill 3, 7.0 s) on Tom's keyframe bridges fil1 (19 pictures) and fil2 (22) and the stills fil-A, fil-Aopen, fil-B, with the lava floor, cushion and splash drawn by the game (seven parts, "
        "Rose stays home: in 0.0 to 0.5, the line from 0.5 s, the floor turns to lava at 1.0 s, the cushion at 2.4 s, the hop 2.6 to 3.0 onto the cushion, the splash and the hit at 3.4 s, the cushion glows 3.6 to 4.4, "
        "four bounces of the hop video on the cushion 3.0 to 5.2 (filbig2), the hop back 5.2 to 5.6, bridge 1 backward 6.4 to 7.0). The spoken line is not baked. filbig1 (rev 7, Tom 12-11 20:31): the lava floor is 50% bigger (h 0.62 to 0.93) and the cushion too (h 0.4 to 0.6, Rose lifted 13 px), Rose jumps four times on the cushion, the cushion squashes at each landing.")
d = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'v': 1, 'id': 'move:lamby_floor_is_lava', 'rev': 0, 'live': None, 'draft': None, 'finished': None, 'log': []}
d['live'] = live; d['rev'] = d.get('rev', 0) + 1
d['log'] = [x for x in d['log'] if x.get('rev') != d['rev']] + [{'rev': d['rev'], 'at': '2026-12-11T20:40:00-08:00', 'by': 'claude', 'what': what}]
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
