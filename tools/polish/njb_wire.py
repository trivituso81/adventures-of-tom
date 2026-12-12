#!/usr/bin/env python3
"""tools/polish/njb_wire.py (rosekf7e, card c-rosekf7, 2026-12-11): wire Rose's Nana's Joy-Buzzer High-Five (njb, live id nanas_joy_buzzer_high_five, Prankster Skill 2, 5.0 s) onto Tom's keyframes
(baked by tools/clip-bake/njb_bake.py), free. Writes data/moves/move-nanas-joy-buzzer-high-five.json (rev 1), then run `python3 -I tools/movebench/bundle.py`.
Tom 12-11 09:56: bridge 2a (A to mid2) is dropped (floating buzzer); A cuts straight to bridge 2b (mid2 to B). Lines Up top! and Gotcha! are held: no voice, no mouth swap.
Timeline, move seconds (the run in and home is the engine's own, timing.approach "run"):
  0.00 to 0.45  run to the monster (approachSec 0.45)
  0.45 to 0.70  b1a   standing to mid1: the arm tucks behind her back (clip 0.5 s at 2.0x)
  0.70 to 0.95  b1b   mid1 to A: the buzzer comes up in both hands (0.79 s at 3.17x)
  0.95 to 1.50  holda A held
  1.50 to 1.85  b2b   clean cut from A into mid2 to B: the arm sweeps out, the high five lands at 1.85 (0.625 s at 1.79x)
  1.85 to 2.00  holdb B held: hit stop, shake, squash, the zap burst on the monster
  2.00 to 2.40  b2b backward (B to mid2) at 1.56x, then a cut back to A; the stolen buff arcs high from the monster to the one who got it (2.0 to 2.9, only when a buff was stolen)
  2.40 to 3.60  holda A held
  3.60 to 3.85  b1b backward at 3.17x
  3.85 to 4.10  b1a backward at 2.0x (the buzzer goes behind her back, standing)
  4.10 to 4.50  run home (returnSec 0.4)
  4.50 to 5.00  standing hold (tailSec 0.5)"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-nanas-joy-buzzer-high-five.json')
ID = 'move:nanas_joy_buzzer_high_five'
D = {'b1a': 500, 'b1b': 792, 'holda': 542, 'b2b': 625, 'holdb': 167}   # baked clip lengths, ms
sp = lambda k, sec: round(D[k] / (sec * 1000), 4)
def part(pid, k, sec, **kw):
    q = {'id': pid, 'clip': 'rose_njb_' + k, 'budget': sec, 'at': 'target', 'pad': 0, 'speed': sp(k, sec)}; q.update(kw); return q
parts = [
 part('b1a', 'b1a', .28, first='hero', marks={'start': {'f': 0}}, action='Standing to mid1: her leading arm swings back and tucks behind her back, her trailing arm hangs relaxed (bridge njb1a, pictures 0 to 11; the still tail is cut).'),
 part('b1b', 'b1b', .28, action='Mid1 to A: the arm comes round from behind her back and lifts the small silver buzzer to chest height in both hands, knees bent a little (bridge njb1b, pictures 0 to 18).'),
 part('holda1', 'holda', .49, action='A held: the buzzer in both hands (bridge njb1b, picture 18 held).'),
 part('b2b', 'b2b', .35, action='Clean comic cut from A into the sweep: the arm goes straight out into a flat open palm and she steps into the lunge (bridge njb2b, pictures 0 to 14).'),
 part('holdb', 'holdb', .58, marks={'hit': {'f': 0}}, action='B held: the high five lands on the monster (bridge njb2b, picture 14 held).'),
 part('b2brev', 'b2b', .4, reuse='b2b', reverse=True, action='B back to mid2: bridge 2b backward; the next part cuts straight to A.'),
 part('holda2', 'holda', .71, reuse='holda1', action='A held again.'),
 part('b1brev', 'b1b', .28, reuse='b1b', reverse=True, action='A back to mid1: bridge 1b backward, the buzzer goes round behind her back.'),
 part('b1arev', 'b1a', .28, reuse='b1a', reverse=True, action='Mid1 to standing: bridge 1a backward.'),
]
H = 'holdb.hit'
steps = [
 # rosekf7f (Tom 12-11 10:31, free pass): the zap sits at her palm on the monster's front, 2.2x as big, flickers for 0.58 s with a BZZZT! over it, the monster judders sideways then recoils;
 # a glint pings on the buzzer during the reveal; Rose bobs on the holds and shivers during the shock.
 {'at': 0.73, 'do': 'sway', 'kind': 'bob', 'dur': 0.28, 'amp': 1.0, 'hz': 3, 'in': 0.05, 'out': 0.05},
 {'at': 0.8, 'do': 'pop', 'asset': 'rose/njb_zap', 'on': 'buzzer', 'hold': 0.14, 'fade': 0.05, 'scale': 0.2, 'grow': [0.6, 1.0], 'blend': 'add'},
 {'at': 1.01, 'do': 'sway', 'kind': 'bob', 'dur': 0.49, 'amp': 1.3, 'hz': 2.4, 'in': 0.08, 'out': 0.08},
 {'at': 1.12, 'do': 'pop', 'asset': 'rose/njb_zap', 'on': 'buzzer', 'hold': 0.16, 'fade': 0.08, 'scale': 0.26, 'grow': [0.5, 1.0], 'blend': 'add', 'flip': True},
 {'at': 1.38, 'do': 'pop', 'asset': 'rose/njb_zap', 'on': 'buzzer', 'hold': 0.1, 'fade': 0.05, 'scale': 0.22, 'grow': [0.6, 1.0], 'blend': 'add'},
 {'at': H, 'do': 'freeze', 'ms': 80, 'for_hit': 1},
 {'at': H, 'do': 'sfx', 'sfx': 'ding'},
 {'at': H, 'do': 'foe', 'react': 'squash', 'sy': 0.9, 'sx': 1.05, 'dy': 4, 'dur': 0.14},
 {'at': H, 'do': 'shake', 'amp': 3, 'dur': 0.18},
 {'at': H, 'do': 'sway', 'kind': 'bob', 'dur': 0.58, 'amp': 0.7, 'hz': 3, 'in': 0.05, 'out': 0.1},
 {'at': 1.99, 'do': 'foe', 'react': 'buzz', 'px': 5, 'hz': 28, 'dur': 0.44},
 {'at': 2.43, 'do': 'foe', 'react': 'knock', 'px': 14},
 {'at': 1.86, 'do': 'words', 'text': 'BZZZT!', 'where': 'palm', 'dx': -4, 'dy': -78, 'size': 2.4, 'style': 'story', 'hold': 0.56, 'color': '#fff35a'},
 {'at': 1.99, 'do': 'sfx', 'sfx': 'charge'},
 {'at': 2.17, 'do': 'sfx', 'sfx': 'charge'},
 {'at': 2.0, 'do': 'fly', 'asset': 'rose/njb_zap', 'from': 'target', 'to': 'carrier', 'dur': 0.9, 'arc': 150, 'scale': 0.6, 'if_carrier': True},
 {'at': 2.9, 'do': 'status'},
 {'at': 2.9, 'do': 'sfx', 'sfx': 'pickup', 'if_carrier': True},
 {'at': 2.9, 'do': 'hop', 'on': 'carrier', 'px': 14, 'if_carrier': True},
]
# the zap burst at the palm: a 0.58 s flicker of six pops (flipped and nudged each time), the first the biggest
Z = [(H, .5, 1.0, 0, 0, False), (1.97, .1, 1.0, 4, -4, True), (2.07, .1, 1.0, -4, 3, False), (2.17, .1, 1.0, 3, 4, True), (2.27, .1, 1.0, -3, -3, False), (2.37, .1, 1.0, 2, 2, True)]
for k, (at, hold, gr, dx, dy, fl) in enumerate(Z):
    steps.append({'at': at, 'do': 'pop', 'asset': 'rose/njb_zap', 'on': 'palm', 'dx': dx, 'dy': dy, 'hold': hold + (.02 if k else 0), 'fade': 0.05, 'scale': 'target', 'grow': [0.75 if k else 0.45, gr], 'flip': fl})
steps.sort(key=lambda q: (q['at'] if isinstance(q['at'], (int, float)) else 1.85))
live = {'body': {'motion': 'strike'}, 'timing': {'budget': 5.0, 'impactMs': 1000, 'hitStop': 2}, 'stage': {'steps': []}, 'effects': [],
 'assembly': {'assembling': False, 'budget': 5.0, 'parts': parts,
  'timing': {'approach': 'run', 'approachSec': 0.45, 'returnSec': 0.4, 'settle': 0, 'tailSec': 0.5, 'spark': False, 'hits': [H]},
  'stage': {'anchors': {'palm': [26, 55], 'buzzer': [16, 45]}, 'objects': {'rose/njb_zap': {'name': 'the zap burst', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 1.0, 'ar': 0.981}, 'entry': 'stage-rose-njb_zap',
    'words': "Tom's njb-prop-zap.png: a hand-painted yellow and white lightning burst with sparks, round, no background"}}, 'steps': steps}}}
for q in parts:
    if q.get('reuse') is None: q.pop('reuse', None)
old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
rev = (old['rev'] + 1) if old else 1
d = {'v': 1, 'id': ID, 'rev': rev, 'live': live, 'draft': None, 'finished': None,
 'log': (old['log'] if old else []) + [{'rev': rev, 'at': '2026-12-11T18:30:00Z', 'by': 'claude', 'what': "rosekf7f (free Stage FX pass, Tom 10:31): the zap at her palm, 2.2x, a 0.58 s flicker with BZZZT!, a longer shock hold, a monster buzz then recoil, bob on the holds, a glint on the buzzer; the move stays 5.000 s. Before that rosekf7e (Tom 12-11 09:56): Nana's Joy-Buzzer High-Five on Tom's keyframes: run in 0.45 s, bridge 1a and 1b (the buzzer comes up from behind her back), A held, a clean cut into bridge 2b and the high five at 1.85 s with hit stop, shake, squash and the zap burst, 2b backward and a cut to A, the stolen buff arcs to the one who got it, A held, 1b and 1a backward, run home 0.4 s, standing hold to 5.0 s; 9 parts. Bridge 2a was dropped. The lines Up top! and Gotcha! are held."}]}
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
# data/moves/index.json: the njb row was changed by hand once (status todo, rev 1); bundle.py rebuilds data/move-specs.js
print('wrote', p, 'rev', rev)
