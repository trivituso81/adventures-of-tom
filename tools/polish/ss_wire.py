#!/usr/bin/env python3
"""tools/polish/ss_wire.py (ssbake1, card c-polishloop7): wire Starter Splash (Star Baker's Basic) onto Tom's own keyframe bridges (ss1, ss2), free.
Writes the assembly and stage of data/moves/move-starter-splash.json, then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Timeline (4.0 s): jar out 0 to 0.5 (clip 1 at 1.92x), fling 0.5 to 1.25 (clip 2 at 0.89x, the glob leaves the jar mouth at 0.85, lands 1.23, the hit at 1.3), the cringe held 1.25 to 3.0
with the line from 1.35 on the ss-B / ss-Bopen mouth swap, then clip 2 and clip 1 played backward 3.0 to 4.0 (0.5 s each).
Clip frames (tools/clip-bake/sb_bake.py): jarout 23 pictures = 958 ms, fling 16 = 667 ms, cringe 2. Mouth anchor: the jar mouth at 0.85 s (fling picture 9), [rows left of middle, rows above feet]."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-starter-splash.json'); d = json.load(open(p, encoding='utf-8')); L = d['live']
LINE = "tom|Sorry. He's very active today."
parts = [
 {'id': 'jarout', 'clip': 'tom_ss_jarout', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(0.958 / 0.5, 4), 'action': 'Standing pose to A: the giant starter jar swings out from behind his back to his chest (clip 1).'},
 {'id': 'fling', 'clip': 'tom_ss_fling', 'budget': 0.75, 'at': 'home', 'pad': 0, 'speed': round(0.667 / 0.75, 4), 'marks': {'release': {'f': 0.4667}}, 'action': 'A to B: both arms push the jar forward to full reach; the starter stays in the jar in the video, the game launches the glob at 0.85 s.'},
 {'id': 'pause', 'clip': 'tom_ss_cringe', 'budget': 0.1, 'at': 'home', 'pad': 0, 'speed': 0.83, 'cut': {'n': 2, 'lo': 0, 'hi': 0, 'parts': [{'from': 0, 'to': 0, 'speed': 1, 'hold': 0}]}, 'action': 'B held, mouth closed, for the beat before the line.'},
 {'id': 'talk', 'clip': 'tom_ss_cringe', 'budget': 1.65, 'at': 'home', 'pad': 0, 'lipsync': {'line': LINE, 'sec': 1.6, 'hold': 1.65, 'toggle': 0.1, 'skip': 0, 'trim': True}, 'action': "B held: the apologetic cringe; Sorry. He's very active today. on the mouth swap, ending closed."},
 {'id': 'back', 'clip': 'tom_ss_fling', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(0.667 / 0.5, 4), 'reverse': True, 'action': 'B to A: clip 2 played backward.'},
 {'id': 'away', 'clip': 'tom_ss_jarout', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(0.958 / 0.5, 4), 'reverse': True, 'action': 'A to standing: clip 1 played backward.'},
]
L['assembly'] = {'assembling': False, 'budget': 4.0, 'parts': parts,
  'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [1.3]},
  'stage': {'anchors': {'mouth': [27, 75]},
    'objects': {'tom/starter_glob': {'name': 'Starter glob', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.5, 'ar': 1.14}, 'words': 'one huge bubbly cream-coloured sourdough starter glob', 'entry': 'stage-tom-starter_glob'}},
    'steps': [
      {'at': 0.0, 'do': 'stepout', 'px': 200, 'in': 0.5},   # Tom 12-10 16:29: he approaches the enemy and spills it on them (the member slides toward the monsters with the jar out clip playing)
      {'at': 3.0, 'do': 'stepout', 'px': 0, 'in': 0.5},
      {'at': 0.5, 'do': 'sfx', 'sfx': 'whoosh'},
      {'id': 'glob', 'at': 0.85, 'do': 'fly', 'asset': 'tom/starter_glob', 'from': 'mouth', 'to': 'target', 'arc': 18, 'spin': 0.4, 'dur': 0.45, 'dy': 34},
      {'at': 1.26, 'do': 'paint', 'fx': 'drench-splash', 'on': 'target', 'h': 0.8, 'dur': 0.75, 'tint': '#f1dfb4'},
      {'at': 1.3, 'id': 'hit', 'do': 'freeze', 'ms': 80},
      {'at': 1.3, 'do': 'foe', 'react': 'knock', 'px': 14},
      {'at': 1.3, 'do': 'shake', 'dur': 0.2, 'amp': 8, 'curve': 'jolt'},
      {'at': 1.3, 'do': 'sfx', 'sfx': 'splat'},
      {'at': 1.3, 'do': 'punch', 'zoom': 1.12, 'on': 'target', 'in': 0.06, 'hold': 0.25, 'out': 0.4},
      {'at': 1.35, 'do': 'status'},
      {'at': 1.35, 'do': 'say', 'kind': 'starter_splash'}]}}
L['timing'] = {'budget': 4.0, 'impactMs': 1300, 'hitStop': 3}
L['stage'] = {'steps': [{'at': 0.5, 'do': 'sfx', 'sfx': 'whoosh'}]}   # the shell the engine reads for the move; the timeline is assembly.stage
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-10T23:30:00Z', 'by': 'claude', 'what': "ssbake1: assembly built from Tom's keyframe bridges ss1 and ss2 (jar out 23 pictures, fling 16, cringe 2 with the mouth swap; the return plays them backward)"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
