#!/usr/bin/env python3
"""tools/polish/bbp_wire.py (gracekf1c, card c-gracekf1): wire Grace's Bao-Bun Squishy Pop (bbp, live id soup_dumpling_squeeze, Squishy Collector Basic, 4.0 s)
onto Tom's own keyframe bridges (bbp1 to bbp4, baked by tools/clip-bake/bbp_bake.py), free.
Writes the assembly of data/moves/move-soup-dumpling-squeeze.json, then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Timeline (Tom's brief, claude/studio/grace-keyframe-brief.md "Bao-Bun Squishy Pop"; Tom 12-10 18:05):
  0.0 to 0.5  lift      standing to A: the sparkling pink bao-bun squishy comes up to her chest (11 pictures, 458 ms)
  0.5 to 1.3  squeeze   A to B, back, A to B again: two squeezes (11 pictures each way, 0.267 s a pass)
  1.3 to 1.7  fling     B to C: the far hand flings the squishy underhand; her hand opens at 1.6 s (picture 15 of 20) and the game takes the bun from there
  1.7 to 3.1  talk      C held; "So satisfying!" from 1.8 s for 1.0 s on the bbp-C / bbp-Copen mouth swap
  3.1 to 4.0  lower     C to standing
Stage: the bun (grace/bbp_bun, Tom's bbp-prop-bun.png) flies from where the video's bun was at the release (anchor bunhand, measured on frame 15) to the monster,
lands at 1.9 s (the hit: clobber-impact, the monster squashes), squashes flat on the monster, bounces off back toward the family, lands on the floor squashed and
puffs back to full size, then fades. Nothing is drawn in code but the game's own steps; no family move uses rings, puffs or pixel words (polish loop)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-soup-dumpling-squeeze.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
LINE = 'grace|So satisfying!'
LIFT, SQ, FL, LO = 458, 458, 833, 625          # baked clip lengths in ms (grace_bbp_lift 11, grace_bbp_squeeze 11, grace_bbp_fling 20, grace_bbp_lower 15 pictures)
PASS = [0.267, 0.267, 0.266]
parts = [
 {'id': 'lift', 'clip': 'grace_bbp_lift', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(LIFT / 500, 4), 'action': 'Standing pose to A: the sparkling pink bao-bun squishy comes up from her waist and is cupped at her chest, bangle hand underneath (bridge bbp1, pictures 0 to 10 of 22; the still tail is cut).'},
 {'id': 'squeeze1', 'clip': 'grace_bbp_squeeze', 'budget': PASS[0], 'at': 'home', 'pad': 0, 'speed': round(SQ / (PASS[0] * 1000), 4), 'action': 'A to B: both palms press the squishy flat (bridge bbp2, pictures 3 to 13 of 22). First squeeze.'},
 {'id': 'squeeze2', 'clip': 'grace_bbp_squeeze', 'budget': PASS[1], 'at': 'home', 'pad': 0, 'speed': round(SQ / (PASS[1] * 1000), 4), 'reverse': True, 'action': 'B to A: the same clip backward, the squishy puffs back up between her palms.'},
 {'id': 'squeeze3', 'clip': 'grace_bbp_squeeze', 'budget': PASS[2], 'at': 'home', 'pad': 0, 'speed': round(SQ / (PASS[2] * 1000), 4), 'action': 'A to B again: second squeeze, toothy grin.'},
 {'id': 'fling', 'clip': 'grace_bbp_fling', 'budget': 0.4, 'at': 'home', 'pad': 0, 'speed': round(FL / 400, 4), 'action': 'B to C: the far hand takes the squishy and flings it underhand; the hand opens empty at shoulder height at 1.6 s (picture 15 of 20), where the video\'s bun is cleared and the game\'s bun takes over.'},
 {'id': 'talk', 'clip': 'grace_bbp_held', 'budget': 1.4, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.0, 'hold': 1.4, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.12, 0.3], [0.4, 0.6], [0.7, 1.05]]},
  'action': 'C held, delighted: So satisfying! on the bbp-C / bbp-Copen mouth swap from 1.8 s for 1.0 s (the mouth opens from 0.1 s into this part), ending closed.'},
 {'id': 'lower', 'clip': 'grace_bbp_lower', 'budget': 0.9, 'at': 'home', 'pad': 0, 'speed': round(LO / 900, 4), 'action': 'C to standing: the far arm comes down and she stands (bridge bbp4, pictures 0 to 14 of 22; the still tail is cut).'},
]
BUN = 'grace/bbp_bun'
steps = [
 {'at': 0.62, 'do': 'sfx', 'sfx': 'bump'},
 {'at': 1.15, 'do': 'sfx', 'sfx': 'bump'},
 {'at': 1.45, 'do': 'sfx', 'sfx': 'whoosh'},
 {'id': 'bun', 'at': 1.6, 'do': 'fly', 'asset': BUN, 'from': 'bunhand', 'to': 'target', 'arc': 28, 'dur': 0.24},
 {'at': 1.8, 'do': 'say', 'kind': 'soup_dumpling_squeeze'},
 {'id': 'hit', 'at': 1.9, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'target', 'h': 0.9, 'dur': 0.45, 'dy': 16},
 {'at': 1.9, 'do': 'sfx', 'sfx': 'splat'},
 {'at': 1.9, 'do': 'foe', 'react': 'squash', 'sy': 0.84, 'sx': 1.08, 'dy': 4, 'dur': 0.4},
 {'at': 1.9, 'do': 'punch', 'zoom': 1.05, 'on': 'target', 'in': 0.06, 'hold': 0.14, 'out': 0.3},
 {'id': 'bounce', 'at': 1.9, 'do': 'roll', 'asset': BUN, 'front': True, 'on': 'target_feet', 'rest': [0, 0], 'keys': [
   {'t': 0, 'x': 0, 'y': 'face', 'yo': -20, 'rot': 0, 'a': 1, 'sx': 1.45, 'sy': 0.55},
   {'t': 0.08, 'x': 0, 'y': 'face', 'yo': -20, 'rot': 0, 'a': 1, 'ease': 'lin', 'sx': 1.45, 'sy': 0.55},
   {'t': 0.22, 'x': 'near', 'xo': 0, 'y': 'face', 'yo': 12, 'rot': -14, 'a': 1, 'ease': 'out', 'sx': 0.88, 'sy': 1.16},
   {'t': 0.42, 'x': 'near', 'xo': 30, 'y': 0, 'rot': 0, 'a': 1, 'ease': 'in', 'sx': 1.32, 'sy': 0.68},
   {'t': 0.56, 'x': 'near', 'xo': 30, 'y': 0, 'rot': 0, 'a': 1, 'ease': 'out', 'sx': 0.92, 'sy': 1.12},
   {'t': 0.7, 'x': 'near', 'xo': 30, 'y': 0, 'rot': 0, 'a': 1, 'ease': 'out', 'sx': 1, 'sy': 1},
   {'t': 1.0, 'x': 'near', 'xo': 30, 'y': 0, 'rot': 0, 'a': 1, 'sx': 1, 'sy': 1},
   {'t': 1.3, 'x': 'near', 'xo': 30, 'y': 0, 'rot': 0, 'a': 0, 'ease': 'in', 'sx': 1, 'sy': 1}]},
 {'at': 2.12, 'do': 'sfx', 'sfx': 'boing'},
 {'at': 2.32, 'do': 'sfx', 'sfx': 'bump'},
]
objects = {BUN: {'name': 'the sparkling pink bao-bun squishy', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.4, 'ar': 1.106}, 'entry': 'stage-grace-bbp_bun',
                 'words': "Tom's bbp-prop-bun.png: a round, plump sparkling pink bao-bun squishy with a pinched top and a small smiley face"}}
L['assembly'] = {'assembling': False, 'budget': 4.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [1.9]},
  'stage': {'anchors': {'bunhand': [32.1, 81.1]}, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 4.0, 'contact': {'step': 'hit'}, 'impactMs': 1900, 'hitStop': 3}   # 3/24 s = 0.125 s hold on the picture at contact; a beat step would slow the clock inside the spoken line (E15), so none
L['stage'] = {'steps': []}   # the engine plays an assembly only for a move with a stage (msStageRow0)
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T02:30:00Z', 'by': 'claude', 'what': "gracekf1k: one bun (fly ends before the roll starts; the roll starts on the monster and lands on the grass in front of it); gracekf1j: bun 0.4, burst 0.9 lower, ghost bun gone by 3.2 s; earlier gracekf1c: assembly built from Tom's keyframe bridges bbp1 to bbp4 (lift, two squeezes, fling with the bun released at 1.6 s, C held with So satisfying! from 1.8 s, lower); the bun flies from her hand, squashes on the monster at 1.9 s, bounces off and puffs back to full size"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] for x in parts), 3), 's')
