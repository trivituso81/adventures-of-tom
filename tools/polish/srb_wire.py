#!/usr/bin/env python3
"""tools/polish/srb_wire.py (srbkf3, card c-srbkf3, 2026-12-11): wire Grace's Showstopper Ringmaster Belt (srb, live id showstopper_ringmaster_belt, Stage Performer Skill 3, 7.0 s, one held brush)
onto Tom's three keyframe bridges (baked by tools/clip-bake/srb_bake.py), free. Writes data/moves/move-showstopper-ringmaster-belt.json, then run `python3 -I tools/movebench/bundle.py`.
Tom's timeline (12-11 08:xx plan, bridges passed 11:50), 7.0 s, Grace stays at home (approach stay; the lights come to the monsters):
  0.0 to 0.6   intro  standing to A: the brush appears, the far arm sweeps out (bridge 1, 15 pictures, 625 ms at 1.0417x)
  0.6 to 2.8   holda  A held on two stills (mouth closed, open): "Ladies and gentlemen... and MONSTERS!" from 0.7 s, nine mouth windows, ends closed
  2.8 to 3.3   turn   A to B: the fling, the mouth opens (bridge 2, 12 pictures, 500 ms at 1.0x)
  3.3 to 5.6   holdb  B held, mouth open: "Laaaa!" from 3.3 s (the picture is already belting; 14 identical pictures at 0.2535x)
  5.6 to 7.0   lower  B to standing, the brush goes behind her hip (bridge 3 from its 14th picture, the 0.54 s hold dropped, 34 pictures with the standing picture held, 1417 ms at 1.0121x)
Game-drawn: the stage dims 3.2 to 4.9; two soft spotlights (Tom's srb-prop-spotlight.png as an additive light, grace/srb_spot) sweep from one monster to the other 3.3 to 3.9 and settle over every
monster until 4.9 s; the hit lands at 3.9 s on every monster (the rules give damage, Dazzled and the turn-bar pull of 15). The two lines are in data/lines.js and read by the computer voice: no recording."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-showstopper-ringmaster-belt.json')
ID = 'move:showstopper_ringmaster_belt'
LINE = "grace|Ladies and gentlemen... and MONSTERS!"; SPOT = 'grace/srb_spot'; HIT = 3.9
GOLD = '#ffe9a8'
parts = [
 {'id': 'intro', 'clip': 'grace_srb_intro', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(625 / 600, 4), 'action': 'Standing to A: the pink hairbrush appears at the bangle hand and the far arm sweeps out to present the room (bridge 1, pictures 0 to 14).'},
 {'id': 'holda', 'clip': 'grace_srb_holda', 'budget': 2.2, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 2.0, 'hold': 2.2, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.1, 0.28], [0.3, 0.45], [0.5, 0.6], [0.64, 0.78], [0.8, 0.92], [0.94, 1.08], [1.4, 1.52], [1.56, 1.8], [1.84, 2.08]]},
  'action': 'A held: Ladies and gentlemen... and MONSTERS! from 0.7 s on the srb-A / srb-Aopen mouth swap, ending closed (the last picture of bridge 1 and its open-mouth copy).'},
 {'id': 'turn', 'clip': 'grace_srb_turn', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': 1.0, 'action': 'A to B: the fling, the brush held up like a microphone and the mouth opens (bridge 2, all 12 pictures).'},
 {'id': 'holdb', 'clip': 'grace_srb_holdb', 'budget': 2.3, 'at': 'home', 'pad': 0, 'speed': round(583 / 2300, 4), 'action': 'B held, mouth open: Laaaa! belted over the lit monsters (the last picture of bridge 2 held).'},
 {'id': 'lower', 'clip': 'grace_srb_lower', 'budget': 1.4, 'at': 'home', 'pad': 0, 'speed': round(1417 / 1400, 4), 'action': 'B to standing: the shoulders drop, the brush sinks behind her hip and the hand comes down (bridge 3 from picture 13, then the standing picture held).'},
]
steps = [
 {'at': 0.7, 'do': 'say', 'kind': 'showstopper_intro'},
 {'at': 3.2, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 3.2, 'do': 'dim', 'amount': 0.5, 'in': 0.3},
 {'at': 3.3, 'do': 'say', 'kind': 'showstopper_laaa'},
 {'id': 'sweepa', 'at': 3.3, 'do': 'fly', 'asset': SPOT, 'from': 'foe_0', 'to': 'foe_2', 'dur': 0.6, 'blend': 'add', 'scale': 1.1},
 {'id': 'sweepb', 'at': 3.3, 'do': 'fly', 'asset': SPOT, 'from': 'foe_2', 'to': 'foe_0', 'dur': 0.6, 'blend': 'add', 'scale': 1.1},
 {'id': 'lit', 'at': 3.9, 'do': 'pop', 'asset': SPOT, 'on': 'each_target', 'hold': 1.0, 'blend': 'add', 'scale': 'target', 'fade': 0.25},
 {'at': HIT, 'do': 'sfx', 'sfx': 'ding'},
 {'id': 'hit', 'at': HIT, 'do': 'paint', 'fx': 'racket-rings', 'on': 'each_target', 'h': 0.5, 'dur': 0.5, 'tint': GOLD},
 {'at': HIT, 'do': 'shake', 'amp': 3, 'dur': 0.4},
 {'at': HIT, 'do': 'glow', 'on': 'each_target', 'color': GOLD, 'dur': 0.6},
 {'at': HIT, 'do': 'foe', 'react': 'squash', 'sy': 0.9, 'sx': 1.05, 'dy': 3, 'dur': 0.3},
 {'at': 4.9, 'do': 'dim', 'amount': 0, 'out': 0.4},
]
objects = {SPOT: {'name': 'the spotlight cone', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 2.0, 'ar': 0.5}, 'entry': 'stage-grace-srb_spot',
                  'words': "Tom's Gemini srb-prop-spotlight.png with its soft fade, made into an additive light: a warm cone that widens downward"}}
live = {'timing': {'lift': True, 'budget': 7.0, 'contact': {'step': 'hit'}, 'impactMs': int(HIT * 1000), 'hitStop': 3}, 'effects': [],
 'assembly': {'assembling': False, 'budget': 7.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [HIT]},
              'stage': {'anchors': {}, 'objects': objects, 'steps': steps}}, 'stage': {'steps': []}}
old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
rev = (old['rev'] + 1) if old else 1   # run once per build
d = {'v': 1, 'id': ID, 'rev': rev, 'live': live, 'draft': None, 'finished': None,
 'log': (old['log'] if old else []) + [{'rev': rev, 'at': '2026-12-11T20:30:00Z', 'by': 'claude', 'what': "srbkf3: Showstopper Ringmaster Belt on Tom's keyframe bridges srb1 to srb3 (t1) and the stills srb-A / srb-Aopen (five parts, 7.0 s: intro 0.0 to 0.6, A held with the line from 0.7, turn 2.8 to 3.3, B held with Laaaa 3.3 to 5.6, lower 5.6 to 7.0); the soft spotlight sweeps and lights every monster, hit at 3.9 s. The two lines are read by the computer voice, no recording."}]}
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', rev, 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
