#!/usr/bin/env python3
"""tools/polish/gbf_wire.py (gracekf4f, card c-gracekf4, 2026-12-11): wire Grace's Glitter-Brush Flick (gbf, live id glitter_brush_flick, Craft Artist Basic, 4.0 s) onto Tom's own keyframe
bridges (baked by tools/clip-bake/gbf_bake.py), free. Writes the assembly of data/moves/move-glitter-brush-flick.json, then run `python3 -I tools/movebench/bundle.py`.
Plan: claude/studio/gbf-bridges-plan.md. Tom's timeline (12-10, matte approved 23:44):
  0.0 to 0.6   reach    standing to A: the brush comes up beside her shoulder (bridge 1, 22 pictures, 917 ms at 1.528x)
  0.6 to 0.9   flick    A to B: the flick (bridge 2, 22 pictures, 917 ms at 3.056x)
  0.9 to 3.1   talk     B held: "Do NOT smudge it!" said from 0.85 s (gbfopenb: the real Ivy take, voiced 1.15 to 3.0 s) on the gbf-B / gbf-Bopen mouth swap, ending closed
  3.1 to 4.0   lower    B to standing: the brush goes behind her waist, the arms come down (bridge 3, 22 pictures, 917 ms at 1.019x)
Game-drawn: the glitter splat (Tom's gbf-prop-splat.png, grace/gbf_splat) leaves the bristles (anchor `bristles`, the brush tip in gbf-B) at 0.85 s, flies to the monster and lands at
1.05 s: a splat, pink glitter pops and the monster's Dazzled glow (the rules apply Dazzled; the skill row is unchanged)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-glitter-brush-flick.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
LINE = 'grace|Do NOT smudge it!'
RE, FL, LO = 917, 917, 917
SPL = 'grace/gbf_splat'; HIT = 1.05
PINK, GOLD = '#ff8fd0', '#ffe08a'
parts = [
 {'id': 'reach', 'clip': 'grace_gbf_reach', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(RE / 600, 4), 'action': 'Standing pose to A: the paintbrush comes from behind her waist up beside her far shoulder, the near hand on her hip (bridge gbf1, the retry t2, all 22 pictures).'},
 {'id': 'flick', 'clip': 'grace_gbf_flick', 'budget': 0.3, 'at': 'home', 'pad': 0, 'speed': round(FL / 300, 4), 'action': 'A to B: one flick, the far arm out in front with the brush (bridge gbf2, all 22 pictures); the splat leaves the bristles at 0.85 s.'},
 {'id': 'talk', 'clip': 'grace_gbf_held', 'budget': 2.2, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 2.2, 'hold': 2.2, 'toggle': 0.1, 'skip': 0, 'trim': True},
  'action': 'gbf-B held: Do NOT smudge it! (the baked Ivy take, voiced 0.3 to 2.15 s into the line) on the gbf-B / gbf-Bopen mouth swap following the real audio envelope, ending closed.'},
 {'id': 'lower', 'clip': 'grace_gbf_lower', 'budget': 0.9, 'at': 'home', 'pad': 0, 'speed': round(LO / 900, 4), 'action': 'B to standing: the brush goes behind her waist, the arms come down and she stands (bridge gbf3, the retry t2, all 22 pictures).'},
]
steps = [
 {'at': 0.2, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 0.8, 'do': 'sfx', 'sfx': 'whoosh'},
 {'id': 'splat', 'at': 0.85, 'do': 'fly', 'asset': SPL, 'from': 'bristles', 'to': 'target', 'arc': 24, 'spin': 0, 'dur': HIT - 0.85, 'scale': 0.5, 'grow': [0.8, 1.2]},
 {'id': 'land', 'at': HIT, 'do': 'pop', 'asset': SPL, 'on': 'target', 'hold': 0.6, 'scale': 1.5, 'fade': 0.3},
 {'at': HIT, 'do': 'sfx', 'sfx': 'splat'},
 {'id': 'hit', 'at': HIT, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.5, 'dur': 0.4, 'tint': PINK},
 {'at': HIT + 0.06, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.26, 'dur': 0.4, 'tint': GOLD, 'dx': -26, 'dy': -24},
 {'at': HIT + 0.1, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.26, 'dur': 0.4, 'tint': GOLD, 'dx': 28, 'dy': -12},
 {'at': HIT, 'do': 'glow', 'on': 'target', 'color': PINK, 'dur': 0.9},
 {'at': HIT, 'do': 'foe', 'react': 'squash', 'sy': 0.9, 'sx': 1.05, 'dy': 3, 'dur': 0.3},
 {'at': 0.85, 'do': 'say', 'kind': 'glitter_brush_flick'},
]
objects = {SPL: {'name': 'the pink glitter paint splat', 'kind': 'prop', 'bg': 'flat', 'size': {'h': 0.45, 'ar': 1.08}, 'entry': 'stage-grace-gbf_splat',
                 'words': "Tom's gbf-prop-splat.png: a big splat of pink glitter paint flicked off the brush"}}
L['assembly'] = {'assembling': False, 'budget': 4.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [HIT]},
  'stage': {'anchors': {'bristles': [38.7, 63.1]}, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 4.0, 'contact': {'step': 'hit'}, 'impactMs': int(HIT * 1000), 'hitStop': 3}
L['stage'] = {'steps': []}
L['effects'] = []
L.pop('body', None)   # an assembly move has no single body clip
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T08:55:00Z', 'by': 'claude', 'what': "gbfopenb: the line Do NOT smudge it! is said from 0.85 s (Tom's Ivy take r1796978388056-c17, 2.72 s, speech 0.3 to 2.15 s into the line, then a fade; sec 2.2 is the spoken length, the engine reads the real 2.72 s and its envelope) and the mouth swap follows the baked audio envelope (no hand windows). Timeline otherwise as gracekf4f."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
