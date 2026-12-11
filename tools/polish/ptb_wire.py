#!/usr/bin/env python3
"""tools/polish/ptb_wire.py (kfptb3, card c-polishloop7): wire Pastry-Torch Creme Brulee (Star Baker's second skill, 7.0 s) onto Tom's own keyframe bridges (ptb1, ptb2), free.
Writes the assembly and stage of data/moves/move-pastry-torch-creme-brulee.json, then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Timeline (7.0 s, beat sheet claude/studio/beats/pastry_torch_creme_brulee.json): torch out 0 to 0.6 (clip 1, 16 pictures = 667 ms), squeeze 0.6 to 1.0 (clip 2, 10 pictures = 417 ms),
B held 1.0 to 3.1 with the line from 1.0 on the ptb-B / ptb-Bopen mouth swap (flame on the nozzle 1.0 to 3.1, hit at 2.1), squeeze played backward 3.1 to 3.6, A held 3.6 to 6.3
(spark 3.1 to 3.8, sugar-glass dome 3.8 to 4.8, shine to 6.3), torch out played backward 6.3 to 7.0.
Nozzle anchor [rows left of middle, rows above feet]: ptb-B nozzle tip (70, 601) in the 720 x 1280 frame, feet row 1101, middle 361, 7.75 pixels a row (767 px = 99 rows):
(361 - 70) / 7.75 = 37.5 and (1101 - 601) / 7.75 = 64.5 (the bake reports the same reach, 37.5 and 64.9 for the braced clip).
Flame: ptb-prop-flame.png cut to 672 x 254 of the 720 x 1280 frame, the blue base at its right end, so it is 0.331 of the standing height tall and 0.876 wide at natural size;
a roll that grows from its base: sx grows the width about the centre, so the key x moves the centre forward by (sx - 1) / 2 widths and the base stays on the nozzle."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STEP = int(os.environ.get('PTB_STEP', '150'))   # kfptb5: Tom steps this far out of the line toward the monsters during the draw and back during the stow
SC = float(os.environ.get('PTB_SC', '1.0')); SX_END = float(os.environ.get('PTB_SX', '1.35'))
p = os.path.join(ROOT, 'data', 'moves', 'move-pastry-torch-creme-brulee.json')
NEW = not os.path.exists(p)
d = {'v': 1, 'id': 'move:pastry_torch_creme_brulee', 'rev': 1, 'live': {'body': {'motion': 'cast'}, 'timing': {}, 'effects': [], 'assembly': {}, 'stage': {}}, 'draft': None, 'finished': None, 'log': []} if NEW else json.load(open(p, encoding='utf-8'))
L = d['live']
LINE = 'tom|A perfectly crispy coating!'
TO, SQ = 667, 417   # clip lengths in ms
parts = [
 {'id': 'torchout', 'clip': 'tom_ptb_torchout', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(TO / 1000 / 0.6, 4), 'action': 'Standing pose to A: the giant torch swings out from his side into both hands at his chest (clip 1).'},
 {'id': 'squeeze', 'clip': 'tom_ptb_squeeze', 'budget': 0.4, 'at': 'home', 'pad': 0, 'speed': round(SQ / 1000 / 0.4, 4), 'action': 'A to B: he squeezes the trigger, widens his stance and leans back (clip 2).'},
 {'id': 'talk', 'clip': 'tom_ptb_braced', 'budget': 2.1, 'at': 'home', 'pad': 0, 'lipsync': {'line': LINE, 'sec': 1.2, 'hold': 2.1, 'toggle': 0.1, 'windows': [[0.0, 0.1], [0.45, 0.7], [0.75, 0.9]], 'skip': 0, 'trim': True}, 'action': 'B held, braced, the flame roaring (the game draws it); A perfectly crispy coating! on the mouth swap from 1.0 s, ending closed.'},
 {'id': 'down', 'clip': 'tom_ptb_squeeze', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(SQ / 1000 / 0.5, 4), 'reverse': True, 'action': 'B to A: clip 2 played backward, the torch back upright.'},
 {'id': 'proud', 'clip': 'tom_ptb_squeeze', 'budget': 2.7, 'at': 'home', 'pad': 0, 'speed': 0.9956, 'cut': {'n': 10, 'lo': 0, 'hi': 0, 'parts': [{'from': 0, 'to': 0, 'speed': 1, 'hold': 63}]}, 'action': 'A held while the spark flies, the sugar-glass dome forms and the shine sweeps it.'},
 {'id': 'away', 'clip': 'tom_ptb_torchout', 'budget': 0.7, 'at': 'home', 'pad': 0, 'speed': round(TO / 1000 / 0.7, 4), 'reverse': True, 'action': 'A to standing: clip 1 played backward.'},
]
WR, HR = 0.876 * 99, 0.331 * 99      # flame width and height in rows
REST = [round(37.5 + WR / 2, 2), round(64.5 - HR / 2, 2)]
wpx = WR * SC
def kx(sx): return round((sx - 1) * wpx / 2, 1)
keys = [{'t': 0.0, 'x': kx(0.2), 'sx': 0.2, 'a': 1}, {'t': 0.1, 'x': kx(1.0), 'sx': 1.0, 'a': 1, 'ease': 'out'}, {'t': 1.1, 'x': kx(SX_END), 'sx': SX_END, 'a': 1},
        {'t': 1.4, 'x': kx(SX_END), 'sx': SX_END, 'a': 1}, {'t': 1.7, 'x': kx(1.2), 'sx': 1.2, 'a': 0}]   # kfptb3 r2: the flame tapers off between 2.4 and 2.7 s so the hit has the room; Tom holds B to 3.1
L['assembly'] = {'assembling': False, 'budget': 7.0, 'parts': parts,
  'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [2.1]},
  'stage': {'anchors': {'nozzle': [37.5, 64.5]},
    'objects': {'tom/ptb_flame': {'name': 'Torch flame jet', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.331, 'ar': 2.586}, 'words': 'one roaring jet of blue and orange kitchen blowtorch flame, blue at the nozzle end', 'entry': 'stage-tom-ptb_flame'}},
    'steps': [
      {'at': 0.0, 'do': 'stepout', 'px': STEP, 'in': 0.6},
      {'at': 6.15, 'do': 'stepout', 'px': 0, 'in': 0.8},
      {'at': 0.6, 'do': 'sfx', 'sfx': 'charge'},
      {'at': 1.0, 'do': 'sfx', 'sfx': 'fireball'},
      {'at': 1.0, 'do': 'roll', 'asset': 'tom/ptb_flame', 'rest': REST, 'front': True, 'keys': keys},
      {'at': 2.1, 'do': 'paint', 'fx': 'sizzle-wave', 'on': 'target', 'h': 0.9, 'dur': 0.6, 'dy': -22},
      {'at': 2.1, 'id': 'hit', 'do': 'freeze', 'ms': 80},
      {'at': 2.1, 'do': 'foe', 'react': 'knock', 'px': 12},
      {'at': 2.1, 'do': 'shake', 'dur': 0.22, 'amp': 8, 'curve': 'jolt'},
      {'at': 2.1, 'do': 'punch', 'zoom': 1.04, 'on': 'screen_center', 'in': 0.06, 'hold': 0.3, 'out': 0.4},
      {'at': 2.1, 'do': 'sfx', 'sfx': 'thud'},
      {'at': 2.15, 'do': 'status'},
      {'at': 3.1, 'do': 'sfx', 'sfx': 'vapor'},
      {'at': 3.1, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'nozzle', 'h': 0.2, 'dur': 0.4, 'tint': '#ffe7a8'},
      {'at': 1.0, 'do': 'say', 'kind': 'pastry_torch_creme_brulee'},
      {'at': 3.8, 'do': 'paint', 'fx': 'shield-ward', 'on': 'most_hurt', 'h': 0.85, 'dur': 2.5, 'tint': '#c27a1e', 'back': True},
      {'at': 3.8, 'do': 'sfx', 'sfx': 'guard'}]}}
L['timing'] = {'budget': 7.0, 'impactMs': 2100, 'hitStop': 3}
L['stage'] = {'steps': [{'at': 0.6, 'do': 'sfx', 'sfx': 'charge'}]}   # the shell the engine reads for the move; the timeline is assembly.stage
d['rev'] = d.get('rev', 1) + (0 if NEW else 1)
d['log'].append({'rev': d['rev'], 'at': '2026-12-10T23:55:00Z', 'by': 'claude', 'what': "kfptb5 r4 (free): Tom steps out 150 px, punch 1.04 about the screen centre, burst 0.9 up 22, dome behind the people at 0.85, mouth windows; kfptb3 r2 (free): flame tapers off 2.4 to 2.7 s, dome tint #f2a33a to #b8651a (it showed as a white disc); kfptb3 r1 critic fixes (free): punch zoom 1.12 to 1.08 (cut Tom off the right edge), the 4.8 s heal-cleanse removed (whited out Grace); "+"kfptb3: assembly built from Tom's keyframe bridges ptb1 and ptb2 (torch out 16 pictures, squeeze 10, braced 2 with the mouth swap; the returns play them backward; the flame is a roll on the nozzle)"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
