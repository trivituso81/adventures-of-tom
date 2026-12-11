#!/usr/bin/env python3
"""tools/polish/pmu_wire.py (pmu1d, card c-pickmeup1): wire Tom's Pick-Me-Up (5.0 s) onto his keyframe bridge clip, free. Writes data/moves/move-pick-me-up.json; then run `python3 -I tools/movebench/bundle.py`.
Plays only when Tom casts it (stage.only); every other family member keeps their own give motion. Beat sheet: claude/studio/beats/pick_me_up.json.
Timeline: reach 0 to 0.8 (38 pictures = 1583 ms at 1.979x: look down, near hand rises palm up), talk 0.8 to 2.0 (A held, the line 'You've got this!' on the pmu-A / pmu-Aopen mouth swap),
hold 2.0 to 3.0 (A held, closed mouth; the sparkle lifts off the palm at 2.0 and lands on the family member at 3.0), lower 3.0 to 3.9 (reach played backward), rest 3.9 to 5.0 (the standing picture; the revive beat swaps the knocked-out
video for the idle video under the flash at 3.0).
Palm anchor [rows left of middle, rows above feet]: the open hand in the held picture spans x 236 to 320, y about 760 of the 768 x 1344 frame, feet row 1162, middle 384, 8.27 pixels a row: (384 - 270) / 8.27 = 13.8 and (1162 - 740) / 8.27 = 51."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-pick-me-up.json'); d = json.load(open(p, encoding='utf-8')); L = d['live']
RE = 1583
parts = [
 {'id': 'reach', 'clip': 'tom_pmu_reach', 'budget': 0.8, 'at': 'home', 'pad': 0, 'speed': round(RE / 1000 / 0.8, 4), 'action': 'Standing pose to A: he looks down with a gentle smile and his near hand rises palm up (far hand at his side).'},
 {'id': 'talk', 'clip': 'tom_pmu_held', 'budget': 1.2, 'at': 'home', 'pad': 0, 'lipsync': {'line': "tom|You've got this!", 'sec': 1.0, 'hold': 1.2, 'toggle': 0.1, 'windows': [[0.05, 0.22], [0.3, 0.48], [0.56, 0.86]], 'skip': 0, 'trim': True}, 'action': 'A held, hand out, mouth moving on the line then closed.'},
 {'id': 'hold', 'clip': 'tom_pmu_reach', 'budget': 1.0, 'at': 'home', 'pad': 0, 'speed': 1, 'cut': {'n': 38, 'lo': 0, 'hi': 0, 'parts': [{'from': 37, 'to': 37, 'speed': 1, 'hold': 24}]}, 'action': 'A held, hand out, mouth closed, while the sparkle flies.'},
 {'id': 'lower', 'clip': 'tom_pmu_reach', 'budget': 0.9, 'at': 'home', 'pad': 0, 'speed': round(RE / 1000 / 0.9, 4), 'reverse': True, 'action': 'A to standing: the reach clip played backward, the hand comes down.'},
 {'id': 'rest', 'clip': 'tom_pmu_reach', 'budget': 1.1, 'at': 'home', 'pad': 0, 'speed': 1, 'cut': {'n': 38, 'lo': 0, 'hi': 0, 'parts': [{'from': 0, 'to': 0, 'speed': 1, 'hold': 26}]}, 'action': 'Standing, until the idle video takes over; the heal number and BACK UP! show.'},
]
steps = [
 {'at': 0.8, 'do': 'say', 'kind': 'pick_me_up'},
 {'at': 2.0, 'id': 'fly', 'do': 'fly', 'asset': 'tom/sparkle', 'from': 'palm', 'to': 'target', 'arc': 22, 'dur': 1.0},
 {'at': 3.0, 'id': 'land', 'do': 'flash', 'dur': 0.15},
 {'at': 3.0, 'do': 'hop', 'on': 'target', 'px': 14, 'dur': 0.35},
 {'at': 3.0, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'target', 'h': 0.7, 'dur': 0.9}]
objs = (d.get('draft') or {}).get('stage', {}).get('objects') or L['stage']['objects']
L['assembly'] = {'assembling': False, 'budget': 5.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'late': 'land'},
                 'stage': {'anchors': {'palm': [13.8, 51]}, 'objects': objs, 'steps': steps}}
L['timing'] = {'budget': 5.0, 'impactMs': 3000, 'contact': {'step': 'land'}}
L['stage'] = {'only': ['tom'], 'anchors': {'palm': [13.8, 51]}, 'objects': objs, 'steps': [{'at': 2.0, 'do': 'sfx', 'sfx': 'charge'}]}
L['body'] = {'motion': 'give'}
d['draft'] = None
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T05:00:00Z', 'by': 'claude', 'what': "pmu1d (free): Tom's Pick-Me-Up wired on his keyframe bridge (reach, talk, hold, lower, rest = 5.0 s), plays only for Tom; the sparkle is the approved Art Library picture stage-tom-sparkle."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
