#!/usr/bin/env python3
"""tools/polish/nsp_wire.py (gracekf1o, card c-gracekf1, 2026-12-10): wire Grace's NeeDoh Stretch Pass (nsp, live id needoh_stretch_pass, Squishy Collector Skill 1, 5.0 s)
onto Tom's own keyframe bridges (baked by tools/clip-bake/nsp_bake.py), free. Writes the assembly of data/moves/move-needoh-stretch-pass.json, then run
`python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js. Plan: claude/studio/nsp-wiring-plan.md. Tom 12-10 19:33: no video for bridge 3b; the 0.18 s after the release is
the game-drawn ball plus the still nsp-B2 (held 0.1 s, the shortest a part may be).
Timeline (5.0 s):
  0.0 to 0.5   reach    standing to A0, hands tucked behind her waist (11 pictures, 458 ms at 0.916x)
  0.44 sparkle  a small painted teal sparkle at her hands hides the cut from A0 to A (nspfix1: no full-screen flash)
  0.5 to 1.5   stretch  A to B: she pulls the ball wide (22 pictures, 917 ms at 0.917x)
  1.5 to 1.72  gather   B to B1: the stretch is gathered into a ball that floats up, hands below her chin (21 pictures, 875 ms at 3.98x = 95 pictures a second)
  1.72         release  the game's ball (grace/nsp_ball) launches from where the video's ball is in B1 (anchor ballhand) and flies high over the family to the chosen member; a small teal flash
  1.72 to 1.82 beat     nsp-B2 held (hands halfway out, open, empty; no video; a part is 0.1 s at the least, so 0.1 s and not Tom's 0.09 s)
  1.82 to 3.25 talk     nsp-C held, "Tag! You're it!" from 2.0 s for 1.1 s on the nsp-C / nsp-Copen mouth swap
  3.25 to 4.65 lower    C to standing (22 pictures, 917 ms at 0.655x)
The ball lands at 2.27 s on the member: a soft squish (the game's own sound), a green glow and a hop; the rules (the member jumps up the turn bar) are unchanged. Nothing is drawn in
code but the game's own steps."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-needoh-stretch-pass.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
LINE = "grace|Tag! You're it!"
RE, ST, GA, BE, LO = 458, 917, 875, 42, 917          # baked clip lengths in ms (reach 11, stretch 22, gather 21, beat 1, lower 22 pictures)
parts = [
 {'id': 'reach', 'clip': 'grace_nsp_reach', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(RE / 500, 4), 'action': 'Standing pose to A0: the arms bend and both hands tuck behind her waist (bridge nsp1a, pictures 0 to 10 of 22; the still tail is cut). The game flash at 0.44 s covers the cut to the ball in her hands.'},
 {'id': 'stretch', 'clip': 'grace_nsp_stretch', 'budget': 1.0, 'at': 'home', 'pad': 0, 'speed': round(ST / 1000, 4), 'action': 'A to B: the teal NeeDoh ball is held at her chest and both hands pull it wide (bridge nsp2, all 22 pictures).'},
 {'id': 'gather', 'clip': 'grace_nsp_gather', 'budget': 0.22, 'at': 'home', 'pad': 0, 'speed': round(GA / 220, 4), 'action': 'B to B1: the stretch is gathered back into a ball that floats up, both hands below her chin (bridge nsp3a, pictures 0 to 20 of 22).'},
 {'id': 'beat', 'clip': 'grace_nsp_beat', 'budget': 0.1, 'at': 'home', 'pad': 0, 'speed': round(BE / 100, 4), 'action': 'nsp-B2 held 0.1 s: both hands halfway out, open and empty, eyes up. No video (Tom 12-10 19:33); the game launches the ball at the start of this part.'},
 {'id': 'talk', 'clip': 'grace_nsp_held', 'budget': 1.43, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.1, 'hold': 1.43, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.19, 0.45], [0.59, 0.85], [0.96, 1.26]]},
  'action': "nsp-C held, open palms out to her sides, smiling: Tag! You're it! from 2.0 s for 1.1 s on the nsp-C / nsp-Copen mouth swap (the mouth opens from 0.19 s into this part), ending closed."},
 {'id': 'lower', 'clip': 'grace_nsp_lower', 'budget': 1.4, 'at': 'home', 'pad': 0, 'speed': round(LO / 1400, 4), 'action': 'C to standing: the hands come down and she stands (bridge nsp4, all 22 pictures).'},
]
BALL = 'grace/nsp_ball'
steps = [
 {'at': 0.44, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'hands_a', 'h': 0.3, 'dur': 0.28, 'tint': '#bff7f0'},   # nspfix1: a small teal sparkle at her hands hides the cut to the ball; the whole screen no longer washes out
 {'at': 0.95, 'do': 'sfx', 'sfx': 'boing'},
 {'at': 1.65, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 1.72, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'ballhand', 'h': 0.34, 'dur': 0.3, 'tint': '#a8fff0'},   # nspfix1: the release pop at her hands (was a full-screen flash)
 {'id': 'pass', 'at': 1.72, 'do': 'fly', 'asset': BALL, 'from': 'ballhand', 'to': 'target', 'arc': 150, 'spin': 1, 'dur': 0.55},
 {'at': 2.0, 'do': 'say', 'kind': 'needoh_stretch_pass'},
 {'id': 'land', 'at': 2.27, 'do': 'glow', 'on': 'target', 'color': '#7ff0d8', 'dur': 0.45},
 {'at': 2.27, 'do': 'pop', 'asset': BALL, 'on': 'target', 'hold': 0.45, 'squish': True},   # nspfix1: the teal ball squashes flat on the ally, springs tall, settles
 {'at': 2.27, 'do': 'paint', 'fx': 'racket-rings', 'on': 'target', 'h': 0.55, 'dur': 0.45, 'tint': '#4fe8d2'},   # nspfix1: crisp teal pop ring round the ally's hop
 {'at': 2.33, 'do': 'paint', 'fx': 'racket-rings', 'on': 'target', 'h': 0.8, 'dur': 0.45, 'tint': '#ffd25a'},   # and a gold one just behind it
 {'at': 2.27, 'do': 'hop', 'on': 'target', 'px': 14, 'dur': 0.3},
 {'at': 2.27, 'do': 'sfx', 'sfx': 'boing'},
]
objects = {BALL: {'name': 'the teal NeeDoh stress ball', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.3, 'ar': 1.017}, 'entry': 'stage-grace-nsp_ball',
                  'words': "Tom's nsp-prop-needoh.png: a round, squishy teal NeeDoh stress ball"}}
L['assembly'] = {'assembling': False, 'budget': 4.65, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False},
  'stage': {'anchors': {'ballhand': [9.8, 53.8], 'hands_a': [11.6, 53.8]}, 'objects': objects, 'steps': steps}}
L['timing'] = {'noHit': True, 'contact': {'step': 'land'}, 'budget': 4.65}
L['stage'] = {'steps': []}   # the engine plays an assembly only for a move with a stage (msStageRow0)
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T04:30:00Z', 'by': 'claude', 'what': "nspfix1: staging polish (localized sparkles, ball 0.3 and a higher arc, squish and two rings at the landing, Bridge 4 from 3.25 s, so the move runs 4.65 s). gracekf1o: assembly built from Tom's keyframe bridges nsp1a, nsp2, nsp3a, nsp4 and the stills nsp-B2, nsp-C, nsp-Copen (reach, flash, stretch, gather, game ball released at 1.72 s with nsp-B2 held 0.09 s, C held with Tag! You're it! from 2.0 s, lower); the ball flies high over the family to the member, lands at 2.27 s with a glow and a hop. Bridge 3b video dropped (Tom 12-10 19:33)"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
