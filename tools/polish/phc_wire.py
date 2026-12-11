#!/usr/bin/env python3
"""tools/polish/phc_wire.py (rosekf3c, card c-rosekf3): wire Piping-Hot Cocoa Splash (Rose, Skill 3, 7.0 s) onto the keyframe bridges phc1 to phc4, free.
Writes data/moves/move-piping-hot-cocoa-splash.json, then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Timeline (7.0 s, plan claude/studio/phc-bridges-plan.md): mugup 0 to 0.6 (bridge 1: standing to A), A held 0.6 to 1.3 (steam rises from the mug from 0.6), sip 1.3 to 1.7 (A to B),
B held 1.7 to 2.3 (the slurp), jerk 2.3 to 2.7 (B to C, the mug pushed out; cocoa leaves the rim at 2.6), C held 2.7 to 4.4 with "HOT! Hot hot hot!" from 2.8 s on the phc-C / phc-Copen
mouth swap (the wave rolls the ground line from 2.8 and bursts on every monster at 3.3), settle 4.4 to 4.9 (bridge 4: C to A), A held 4.9 to 6.4 (Cocoa Rush glow at 5.0),
bridge 1 played backward 6.4 to 7.0 (A to standing). Rose never leaves her spot.
Rows (99 = standing height; 758 px in the 720 x 1280 frame = 7.656 px a row, feet row 1097, middle x 357): mug rim in phc-A at about (220, 625) = 17.9 rows toward the monsters, 61.7 rows up."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-piping-hot-cocoa-splash.json')
NEW = not os.path.exists(p)
d = {'v': 1, 'id': 'move:piping_hot_cocoa_splash', 'rev': 1, 'live': {'body': {'motion': 'cast'}, 'timing': {}, 'effects': [], 'assembly': {}, 'stage': {}}, 'draft': None, 'finished': None, 'log': []} if NEW else json.load(open(p, encoding='utf-8'))
L = d['live']
LINE = 'rose|HOT! Hot hot hot!'
TICK = 1000 / 24 / 1000   # every clip is cut at 24 pictures a second
def play(pid, clip, n, budget, action, **kw):
    q = {'id': pid, 'clip': clip, 'budget': budget, 'at': 'home', 'pad': 0, 'speed': round(n * TICK / budget, 4), 'action': action}; q.update(kw); return q
def still(pid, clip, n, idx, budget, action):   # one picture of a clip held for `budget` seconds
    k = round(budget / TICK) - 1
    return play(pid, clip, 2, budget, action, speed=round((k + 1) * 0.042 / budget, 4), cut={'n': n, 'lo': idx, 'hi': idx, 'parts': [{'from': idx, 'to': idx, 'speed': 1, 'hold': k}]})
parts = [
 play('mugup', 'rose_phc_mugup', 12, 0.6, 'Standing pose to A: the pink cocoa mug comes up from her side to her chest in both hands (bridge 1).'),
 still('holda', 'rose_phc_mugup', 12, 11, 0.7, 'A held, the mug at her chest; steam rises from it (the game draws it).'),
 play('sip', 'rose_phc_sip', 11, 0.4, 'A to B: the mug goes to her lips (bridge 2).'),
 still('holdb', 'rose_phc_sip', 11, 10, 0.6, 'B held: the slurp.'),
 play('jerk', 'rose_phc_jerk', 15, 0.4, 'B to C: the mug jerks away and she pushes it out onto her toes (bridge 3).'),
 play('hot', 'rose_phc_hot', 2, 1.7, 'C held, mouth closed and open; HOT! Hot hot hot! from 2.8 s on the mouth swap, ending closed.',
      lipsync={'line': LINE, 'sec': 1.2, 'hold': 1.7, 'toggle': 0.1, 'windows': [[0.1, 0.4], [0.45, 0.65], [0.7, 0.9], [0.95, 1.15]], 'skip': 0, 'trim': True},),
 play('settle', 'rose_phc_settle', 11, 0.5, 'C to A: the mug comes back to her chest and her heels settle (bridge 4).'),
 still('holda2', 'rose_phc_settle', 11, 10, 1.5, 'A held, a happy sip face; Cocoa Rush glows around her.'),
 play('back', 'rose_phc_mugup', 12, 0.6, 'A to standing: bridge 1 played backward.', reverse=True),
]
for q in parts:
    if q['id'] == 'hot': q.pop('cut', None); q.pop('speed', None)
L['assembly'] = {'assembling': False, 'budget': 7.0, 'parts': parts,
  'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [3.3]},
  'stage': {'anchors': {'rim': [19.0, 61.0], 'mugtop': [17.9, 62.0]},
    'objects': {
      'rose/phc_steam': {'name': 'Cocoa steam', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.6, 'ar': 0.472}, 'words': 'a soft curl of white steam rising from a hot mug', 'entry': 'stage-rose-phc_steam'},
      'rose/phc_wave': {'name': 'Cocoa wave', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.42, 'ar': 1.776}, 'words': 'a low wave of hot chocolate with marshmallows', 'entry': 'stage-rose-phc_wave'},
      'rose/phc_splash': {'name': 'Cocoa splash', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.5, 'ar': 1.013}, 'words': 'a burst of hot chocolate and marshmallows', 'entry': 'stage-rose-phc_splash'}},
    'steps': [
      {'at': 0.6, 'do': 'sfx', 'sfx': 'vapor'},
      {'at': 0.6, 'do': 'roll', 'asset': 'rose/phc_steam', 'home': True, 'rest': [17.9, 91.0], 'front': True,
       'keys': [{'t': 0.0, 'x': 0, 'y': -6, 'a': 0}, {'t': 0.35, 'x': 0, 'y': 0, 'a': 0.9, 'ease': 'out'}, {'t': 1.35, 'x': 4, 'y': 10, 'a': 0.9}, {'t': 1.7, 'x': 6, 'y': 14, 'a': 0}]},
      {'at': 1.7, 'do': 'sfx', 'sfx': 'ding'},
      {'at': 2.6, 'do': 'pop', 'asset': 'rose/phc_splash', 'on': 'rim', 'scale': 0.3, 'hold': 0.3, 'fade': 0.15},
      {'at': 2.8, 'do': 'say', 'kind': 'piping_hot_cocoa_splash'},
      {'at': 2.8, 'do': 'sfx', 'sfx': 'charge'},
      {'at': 2.8, 'do': 'cross', 'asset': 'rose/phc_wave', 'from': 'self_front', 'stop': 'foes_floor', 'lane': 'foes', 'dur': 0.5, 'under': True},
      {'at': 3.3, 'id': 'hit', 'do': 'freeze', 'ms': 80},
      {'at': 3.3, 'do': 'pop', 'asset': 'rose/phc_splash', 'on': 'each_target', 'hold': 0.7, 'fade': 0.3},
      {'at': 3.3, 'do': 'paint', 'fx': 'sizzle-wave', 'on': 'target', 'h': 0.9, 'dur': 0.6, 'dy': -22},
      {'at': 3.3, 'do': 'foe', 'react': 'knock', 'px': 12},
      {'at': 3.3, 'do': 'shake', 'dur': 0.22, 'amp': 8, 'curve': 'jolt'},
      {'at': 3.3, 'do': 'punch', 'zoom': 1.04, 'on': 'screen_center', 'in': 0.06, 'hold': 0.3, 'out': 0.4},
      {'at': 3.3, 'do': 'sfx', 'sfx': 'thud'},
      {'at': 3.35, 'do': 'status'},
      {'at': 5.0, 'do': 'sfx', 'sfx': 'heal'},
      {'at': 5.0, 'do': 'glow', 'on': 'self', 'color': '#ffd1a1', 'dur': 0.9}]}}
L['timing'] = {'budget': 7.0, 'impactMs': 3300, 'hitStop': 3}
L['stage'] = {'steps': [{'at': 0.6, 'do': 'sfx', 'sfx': 'vapor'}]}   # the shell the engine reads for the move; the timeline is assembly.stage
d['rev'] = d.get('rev', 1) + (0 if NEW else 1)
d['log'].append({'rev': d['rev'], 'at': '2026-12-10T23:30:00Z', 'by': 'claude', 'what': "rosekf3c: assembly built from the keyframe bridges phc1 to phc4 (bridge 1 reused backward for the return; the mug steam, the cocoa wave and the splash are three props; HOT! Hot hot hot! on the C / Copen mouth swap)"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
