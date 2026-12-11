#!/usr/bin/env python3
"""tools/polish/mpm_wire.py (mpmkf4, card c-mpmkf4, 2026-12-11): wire Grace's Masterpiece Portrait Makeover (mpm, live id masterpiece_portrait_makeover, Craft Artist Capstone, 10.0 s after the 1.5 s banner)
onto Tom's keyframes and the three passed bridges (baked by tools/clip-bake/mpm_bake.py), free. Rewrites the live part of data/moves/move-masterpiece-portrait-makeover.json, then run `python3 -I tools/movebench/bundle.py`.
Plan: claude/studio/mpm-bridges-plan.md. Timeline (Tom 12-11 10:25):
  0.0 to 0.6   reach  standing to A (bridge 1, 22 pictures, 917 ms at 1.5283x)
  0.6 to 2.9   holda  A held with the A / Aopen mouth swap: "Hold that pose. Perfect. Don't move." from 0.8 s
  2.9 to 5.0   paint  mid2 / B stills, four dabs (no video: bridge 2 retired), ends on B at 5.0 s; the game draws four paint dabs on the easel canvas
  5.0 to 5.5   close  B to C (bridge 3, 22 pictures, 917 ms at 1.834x); at 5.4 the easel canvas swaps to the finished portrait
  5.5 to 8.6   heldc  C held, "Ta-da!" at 5.5 s; the glitter blast hits every monster at 5.8 s
  8.6 to 10.0  lower  C to standing (bridge 4, 39 pictures, 1625 ms at 1.1607x)
Game-drawn: the easel stands on open grass in front of Grace from 0.3 to 9.0 s, the paint dabs, the glitter blast roll."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-masterpiece-portrait-makeover.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
HOLD = "grace|Hold that pose. Perfect. Don't move."
EASEL, DONE, GLIT = 'grace/mpm_easel', 'grace/mpm_easel_done', 'grace/mpm_glitter'
HIT = 5.8
EX = float(os.environ.get('MPM_EX', 95))      # px from Grace toward the monsters
CY = float(os.environ.get('MPM_CY', 62))      # px up from the grass to the middle of the canvas
parts = [
 {'id': 'reach', 'clip': 'grace_mpm_reach', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(917 / 600, 4), 'action': 'Standing pose to A: the brush comes up (bridge 1, all 22 pictures).'},
 {'id': 'holda', 'clip': 'grace_mpm_holda', 'budget': 2.3, 'at': 'home', 'pad': 0,
  'lipsync': {'line': HOLD, 'sec': 2.1, 'hold': 2.3, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.2, 0.4], [0.45, 0.6], [0.62, 0.9], [1.0, 1.15], [1.2, 1.4], [1.55, 1.75], [1.8, 2.1]]},
  'action': "A held on the mpm-A / mpm-Aopen mouth swap: Hold that pose. Perfect. Don't move. from 0.8 s."},
 {'id': 'paint', 'clip': 'grace_mpm_paint', 'budget': 2.1, 'at': 'home', 'pad': 0, 'speed': round(2000 / 2100, 4), 'action': 'Four painting dabs: the mpm-mid2 and mpm-B stills alternate, ending on B at 5.0 s; the game draws the brush strokes on the easel.'},
 {'id': 'close', 'clip': 'grace_mpm_close', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(917 / 500, 4), 'action': 'B to C: the arms swing out for the reveal (bridge 3, all 22 pictures).'},
 {'id': 'heldc', 'clip': 'grace_mpm_heldc', 'budget': 3.1, 'at': 'home', 'pad': 0, 'lipsync': {'line': 'grace|Ta-da!', 'sec': 0.6, 'hold': 3.1, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.0, 0.6]]}, 'action': 'C held, mouth open as drawn: Ta-da! The glitter blast hits the monsters.'},
 {'id': 'lower', 'clip': 'grace_mpm_lower', 'budget': 1.4, 'at': 'home', 'pad': 0, 'speed': round(1625 / 1400, 4), 'action': 'C to standing: the brush comes down and she stands (bridge 4, all 39 pictures).'},
]
easel_keys = [{'t': 0, 'x': EX, 'y': 0, 'a': 0}, {'t': 0.5, 'x': EX, 'y': 0, 'a': 1, 'ease': 'out'}, {'t': 5.1, 'x': EX, 'y': 0, 'a': 1}, {'t': 5.2, 'x': EX, 'y': 0, 'a': 0}]   # 0.3 to 5.5 s
done_keys = [{'t': 0, 'x': EX, 'y': 0, 'a': 0}, {'t': 0.1, 'x': EX, 'y': 0, 'a': 1}, {'t': 3.0, 'x': EX, 'y': 0, 'a': 1}, {'t': 3.6, 'x': EX, 'y': 0, 'a': 0}]            # 5.4 to 9.0 s
glit_keys = [{'t': 0, 'x': 330, 'y': 0, 'a': 0, 'sx': 0.5, 'sy': 0.5, 'rot': 0}, {'t': 0.1, 'x': 280, 'y': 0, 'a': 1, 'sx': 0.5, 'sy': 0.5, 'rot': 120},
             {'t': 0.3, 'x': 0, 'y': 0, 'a': 1, 'sx': 0.9, 'sy': 0.9, 'rot': 360, 'ease': 'in'}, {'t': 0.8, 'x': -10, 'y': 0, 'a': 1, 'sx': 1.9, 'sy': 1.9, 'rot': 540, 'ease': 'out'},
             {'t': 1.3, 'x': -10, 'y': 0, 'a': 0, 'sx': 2.4, 'sy': 2.4, 'rot': 640}]
steps = [
 {'at': 0.0, 'do': 'takeover', 'bars': 0.12, 'in': 0.5},
 {'at': 0.0, 'do': 'dim', 'amount': 0.5, 'in': 0.4},
 {'at': 0.0, 'do': 'spot', 'radial': True, 'amount': 0.8, 'rgb': '255,226,150', 'cx': 330, 'cy': 175, 'r': 205, 'in': 0.8},
 {'at': 0.1, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 0.3, 'do': 'roll', 'asset': EASEL, 'rest': [0, 0], 'front': False, 'keys': easel_keys},
 {'at': 0.8, 'do': 'say', 'kind': 'mpm_hold'},
]
for i, (t, col) in enumerate(((3.16, '#ff6fae'), (3.69, '#5fd4c8'), (4.21, '#ffd34a'), (4.74, '#b58cf0'))):
    steps.append({'at': t, 'do': 'paint', 'fx': 'drench-splash', 'on': 'self_feet', 'h': 0.3, 'dur': 0.55, 'tint': col, 'dx': -EX + (-8, 7, -4, 6)[i], 'dy': -CY + (12, 6, -8, -3)[i]})
    steps.append({'at': t, 'do': 'sfx', 'sfx': 'tap'})
steps += [
 {'at': 5.4, 'do': 'roll', 'asset': DONE, 'rest': [0, 0], 'front': False, 'keys': done_keys},
 {'at': 5.4, 'do': 'sfx', 'sfx': 'ding'},
 {'at': 5.5, 'do': 'say', 'kind': 'mpm_tada'},
 {'at': 5.5, 'do': 'roll', 'asset': GLIT, 'on': 'each_target', 'front': True, 'rest': [0, 20], 'keys': glit_keys},
 {'at': 5.5, 'do': 'sfx', 'sfx': 'whoosh'},
 {'id': 'hit', 'at': HIT, 'do': 'sfx', 'sfx': 'fanfare'},
 {'at': HIT, 'do': 'punch', 'zoom': 1.1, 'on': 'foes_body', 'hold': 0.5, 'out': 0.6, 'in': 0.1},
 {'at': HIT, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'each_target', 'h': 0.6, 'dur': 0.5, 'tint': '#ffd34a'},
 {'at': HIT, 'do': 'shake', 'amp': 5, 'dur': 0.5, 'curve': 'rumble'},
 {'at': HIT, 'do': 'glow', 'on': 'each_target', 'color': '#ffd34a', 'dur': 0.8},
 {'at': HIT, 'do': 'foe', 'react': 'squash', 'sy': 0.86, 'sx': 1.08, 'dy': 4, 'dur': 0.35},
 {'at': HIT + 0.02, 'do': 'slow', 'rate': 0.4, 'sec': 0.5},
 {'at': 9.6, 'do': 'takeover', 'end': True, 'out': 0.35},
 {'at': 9.6, 'do': 'dim', 'amount': 0, 'out': 0.35},
 {'at': 9.6, 'do': 'spot', 'amount': 0, 'in': 0.35},
]
objects = {
 EASEL: {'name': 'the blank easel', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 1.25, 'ar': 0.447}, 'entry': 'stage-grace-mpm_easel', 'words': "Tom's Gemini mpm-prop-easel.png: a wooden easel with a blank white canvas"},
 DONE: {'name': 'the easel with the finished portrait', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 1.25, 'ar': 0.447}, 'entry': 'stage-grace-mpm_easel_done', 'words': "the same easel with Tom's mpm-prop-portrait.png (a teal monster with a pink bow) fitted over its canvas"},
 GLIT: {'name': 'the glitter blast', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.6, 'ar': 1.0}, 'entry': 'stage-grace-mpm_glitter', 'words': "Tom's Gemini mpm-prop-glitterblast.png: a pink and silver glitter swirl"},
}
L['assembly'] = {'assembling': False, 'budget': 10.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [HIT]},
  'stage': {'anchors': {}, 'objects': objects, 'steps': steps}}
L['timing'] = {'lift': True, 'budget': 10.0, 'contact': {'step': 'hit'}, 'impactMs': int(HIT * 1000), 'hitStop': 6}
L['stage'] = {'steps': []}
L['effects'] = []
L.pop('body', None)
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T11:00:00Z', 'by': 'claude', 'what': "mpmkf4: Masterpiece Portrait Makeover on Tom's keyframes and the three passed bridges (reach 0.0 to 0.6, hold A with the line from 0.8 s, four dabs on the mid2 / B stills 2.9 to 5.0 s with no video, close 5.0 to 5.5, Ta-da at 5.5 s held to 8.6 s, lower 8.6 to 10.0; the easel stands 0.3 to 9.0 s and swaps to the portrait at 5.4 s; the glitter blast hits at 5.8 s)."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
