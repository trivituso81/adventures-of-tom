#!/usr/bin/env python3
"""tools/polish/jhc_wire.py (jhckf3, card c-jhckf3, 2026-12-11): wire Grace's Jazz-Hands Cartwheel (jhc, live id jazz_hands_cartwheel, Stage Performer Basic, 4.0 s) onto Tom's own keyframe bridges
(baked by tools/clip-bake/jhc_bake.py), free. Writes the live part of data/moves/move-jazz-hands-cartwheel.json; then run `python3 -I tools/movebench/bundle.py`.
Plan: claude/studio/jhc-bridges-plan.md. Tom's timeline (12-11 11:08, all five bridges passed, 2a trimmed of its still hold), 4.0 s, all parts at the monster (timing.approach "run"):
  0.00 to 0.17  the run-up to the monster (the game's own run video, timing.approachSec)
  0.17 to 0.37  launch  jhc1a pictures 6 to 22 (17, sped 3.54x)
  0.37 to 0.50  apex    jhc1b pictures 2 to 12 (11, sped 3.52x); picture 12 is the inverted V over the monster, the HIT at 0.50 s: painted burst, glow, squash, Airborne
  0.50 to 0.67  exit    jhc2a pictures 11 to 22 (12, sped 2.92x); the 10 still pictures at its start are cut
  0.67 to 0.90  land    jhc2b pictures 2 to 17 (16, sped 2.92x); ends on C
  0.90 to 2.90  talk    jhc-C held with the jhc-C / jhc-Copen mouth swap; "Ta-Ta, are you WATCHING?" from 1.0 s for 1.6 s, ending closed
  2.90 to 3.30  lower   jhc3 pictures 2 to 14 (13, sped 1.35x): hands down, she stands
  3.30 to 3.70  the run home (timing.returnSec, the game's run video); 3.70 to 4.00 the idle video (timing.tailSec)
Every bridge is under the 4x limit."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-jazz-hands-cartwheel.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
LINE = 'grace|Ta-Ta, are you WATCHING?'
PINK, GOLD = '#ff8fd0', '#ffe08a'
W = {'launch': .2004, 'apex': .1296, 'exit': .1714, 'land': .2286, 'lower': .4}
MS = {'launch': 708, 'apex': 458, 'exit': 500, 'land': 667, 'lower': 542}   # baked clip lengths, ms
sp = lambda k: round(MS[k] / (W[k] * 1000), 4)
parts = [
 {'id': 'launch', 'clip': 'grace_jhc_launch', 'budget': round(W['launch'], 3), 'at': 'target', 'pad': 0, 'speed': sp('launch'), 'action': 'Run-up done: she tilts sideways, one hand plants on the floor and the far leg rises (bridge jhc1a, pictures 6 to 22 of 22; the first five are the run-up).'},
 {'id': 'apex', 'clip': 'grace_jhc_apex', 'budget': round(W['apex'], 3), 'at': 'target', 'pad': 0, 'speed': sp('apex'), 'marks': {'hit': {'f': 0.97}},
  'action': 'A to the inverted V over the monster (bridge jhc1b, pictures 2 to 12; the still hold is cut). The last picture is the apex, the hit.'},
 {'id': 'exit', 'clip': 'grace_jhc_exit', 'budget': round(W['exit'], 3), 'at': 'target', 'pad': 0, 'speed': sp('exit'), 'action': 'The V turns down sideways, both hands planted (bridge jhc2a, the t2 pass, pictures 11 to 22; the 10 still pictures at its start are cut).'},
 {'id': 'land', 'clip': 'grace_jhc_land', 'budget': round(W['land'], 3), 'at': 'target', 'pad': 0, 'speed': sp('land'), 'action': 'She springs upright, hands lift to shoulder height with fingers spread (bridge jhc2b, the t2 pass, pictures 2 to 17).'},
 {'id': 'talk', 'clip': 'grace_jhc_held', 'budget': 2.0, 'at': 'target', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.6, 'hold': 2.0, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.10, 0.26], [0.30, 0.46], [0.58, 0.70], [0.74, 0.86], [0.98, 1.18], [1.22, 1.38], [1.44, 1.66]]},
  'action': 'jhc-C held, jazz hands: Ta-Ta, are you WATCHING? from 1.0 s (0.1 s into this part) for 1.6 s on the jhc-C / jhc-Copen mouth swap, ending closed.'},
 {'id': 'lower', 'clip': 'grace_jhc_lower', 'budget': round(W['lower'], 3), 'at': 'target', 'pad': 0, 'speed': sp('lower'), 'action': 'C to standing: the hands come down (bridge jhc3, pictures 2 to 14; the still tail is cut). The run home follows.'},
]
steps = [
 {'at': 0.02, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 'apex.hit', 'do': 'sfx', 'sfx': 'ding'},
 {'id': 'hit', 'at': 'apex.hit', 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.5, 'dur': 0.45, 'tint': PINK},
 {'at': {'step': 'hit', 'plus': 0.06}, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.26, 'dur': 0.4, 'tint': GOLD, 'dx': -26, 'dy': -24},
 {'at': {'step': 'hit', 'plus': 0.1}, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.26, 'dur': 0.4, 'tint': GOLD, 'dx': 28, 'dy': -12},
 {'at': 'apex.hit', 'do': 'shake', 'amp': 3, 'dur': 0.3},
 {'at': 'apex.hit', 'do': 'glow', 'on': 'target', 'color': PINK, 'dur': 0.7},
 {'at': 'apex.hit', 'do': 'foe', 'react': 'squash', 'sy': 0.9, 'sx': 1.05, 'dy': 3, 'dur': 0.3},
 {'at': 'apex.hit', 'do': 'status'},
 {'at': 1.0, 'do': 'say', 'kind': 'jazz_hands_cartwheel'},
]
L['assembly'] = {'assembling': False, 'budget': 4.0, 'parts': parts, 'timing': {'approach': 'run', 'approachSec': 0.17, 'returnSec': 0.4, 'settle': 0, 'tailSec': 0.3, 'spark': False, 'hits': ['apex.hit'], 'reachTall': {'minH': 100, 'px': -30}},
  'stage': {'anchors': {}, 'objects': {}, 'steps': steps}}
L['timing'] = {'budget': 4.0, 'impactMs': 500, 'hitStop': 3}
L['stage'] = {'steps': []}
L['effects'] = []
L.pop('body', None)   # an assembly move has no single body clip
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T19:55:00Z', 'by': 'claude', 'what': "jhckf4 (free fix, Tom 11:34: big monsters stand Grace 30 px further out via timing.reachTall px -30) on jhckf3: Jazz-Hands Cartwheel on Tom's keyframe bridges jhc1a, jhc1b, jhc2a, jhc2b (t2), jhc3 and the stills jhc-C, jhc-Copen (six parts, 4.0 s: run-up 0.0 to 0.17, launch, apex and hit at 0.5 s, exit, land, C held with the line from 1.0 s, lower to 3.3 s, run home to 3.7 s, idle to 4.0 s)."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's + run in 0.17 + run home 0.4 + tail 0.3')
