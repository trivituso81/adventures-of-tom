#!/usr/bin/env python3
"""tools/polish/lps_wire.py (deedeekf5, card c-deedeekf5, 2026-12-11): wire Deedee's "Little Pinch!" Syringe Poke (Registered Nut Basic, move id little_pinch_syringe_poke, exactly 4.0 s) onto Tom's
locked bridge 2 (baked by tools/clip-bake/lps_bake.py) and the stills lps-A, lps-Aopen, lps-B, on Tom's locked timeline (12-11 18:55 and 19:03). Bridge 1 is dropped: a 0.1 s white flash covers the entrance and the exit.
  0.00 to 0.45  run in (the engine's approach 'run')           2.80 to 3.05  poke   bridge 2 forward (the lunge)
  0.45 to 0.55  white flash 0.1 s                              3.05 to 3.15  heldb  lps-B held 0.1 s (the schema floor, Tom locked 0.05): the hit (punch, Pinched, burst at the needle tip)
  0.45 to 0.95  holda  lps-A held                              3.15 to 3.35  back   bridge 2 played backward
  0.95 to 2.80  talk   lps-A / lps-Aopen: "Retired registered nurse! Little pinch!" 0.95 to 2.75 s, ending closed
  3.35 to 3.52  holda  lps-A held; 3.52 to 3.62 white flash 0.1 s (the pad); 3.62 to 4.00 run home
Run `python3 -I tools/movebench/bundle.py` afterwards."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-little-pinch-syringe-poke.json')
LINE = "deedee|Retired registered nurse! Little pinch!"
MS = {'poke': 917, 'holda': 2000, 'heldb': 100}
REV = .0002
sp = lambda clip, w: round(MS[clip] / (w * 1000), 4)
def part(i, clip, w, **k):
    d = {'id': i, 'clip': clip, 'budget': w, 'at': 'target', 'pad': 0}; d.update(k); return d
parts = [
 part('talk', 'deedee_lps_helda', 2.35, first='hero', lipsync={'line': LINE, 'sec': 2.35, 'hold': 2.35, 'toggle': 0.1, 'skip': 0, 'trim': True}, action='A held, mouth swapping with the baked line from 0.45 s, ending closed; Little pinch! is spoken on the lunge.'),
 part('poke', 'deedee_lps_poke', .25, speed=sp('poke', .25), dx0=0, dx=-27, action='Bridge 2 forward, A to B: the lunge, near arm out, needle level (22 pictures, 2.8 to 3.05 s).'),
 part('heldb', 'deedee_lps_heldb', .1, speed=sp('heldb', .1), marks={'hit': {'f': 0}}, dx0=-27, dx=-27, action='lps-B held 0.1 s: the needle reaches the monster, the hit.'),
 part('back', 'deedee_lps_poke', round(.2 - REV, 4), reuse='poke', reverse=True, speed=sp('poke', .2 - REV), dx0=-27, dx=0, action='Bridge 2 played backward, B to A (3.15 to 3.35 s).'),
 part('hold2', 'deedee_lps_holda', .17, pad=0.1, speed=sp('holda', .17), action='lps-A held 3.35 to 3.52 s, then the 0.1 s white flash hides the join to the run home.'),
]
d = json.load(open(p, encoding='utf-8'))
L = d['live']
L['assembly'] = {
 'assembling': False, 'budget': 4.0, 'parts': parts,
 'timing': {'approach': 'run', 'approachSec': 0.45, 'returnSec': 0.38, 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': ['heldb.hit'], 'standoff': 40, 'plant': True},
 'stage': {
  'anchors': {'needle': [28.1, 55.6], 'torso': [0, 42]},
  'objects': {'deedee/lps_burst': {'name': "Tom's lps-prop-pinch burst: a white and gold starburst", 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.51, 'ar': 0.992}, 'entry': 'stage-deedee-lps_burst', 'words': "Tom's lps-prop-pinch.png: the white and gold starburst at the needle tip"}},
  'steps': [
   {'at': 0.45, 'do': 'flash', 'on': 'anchor', 'anchor': 'torso', 'r': 0.5, 'color': '#ffffff', 'dur': 0.1},
   {'at': 0.2, 'do': 'sfx', 'sfx': 'whoosh'},
   {'at': 0.45, 'do': 'say', 'kind': 'nurse'},
   {'at': 2.8, 'do': 'sfx', 'sfx': 'whoosh'},
   {'id': 'hit', 'at': 'heldb.hit', 'do': 'pop', 'asset': 'deedee/lps_burst', 'on': 'needle', 'hold': 0.3, 'fade': 0.15, 'grow': [0.6, 1.3]},
   {'at': 'heldb.hit', 'do': 'words', 'text': 'Pinched!', 'where': 'needle', 'dx': 0, 'dy': -90, 'size': 2.2, 'style': 'story', 'hold': 0.5, 'color': '#fff35a'},
   {'at': 'heldb.hit', 'do': 'foe', 'react': 'squash', 'sy': 0.88, 'sx': 1.06, 'dy': 3, 'dur': 0.3},
   {'at': 'heldb.hit', 'do': 'punch', 'zoom': 1.05, 'on': 'target', 'in': 0.05, 'hold': 0.1, 'out': 0.25},
   {'at': 'heldb.hit', 'do': 'freeze', 'ms': 80, 'for_hit': 1},
   {'at': 'heldb.hit', 'do': 'shake', 'amp': 3, 'dur': 0.18},
   {'at': 'heldb.hit', 'do': 'sfx', 'sfx': 'bump'},
   {'at': 3.52, 'do': 'flash', 'on': 'anchor', 'anchor': 'torso', 'r': 0.5, 'color': '#ffffff', 'dur': 0.1},
  ]}}
L['timing'] = {'budget': 4.0, 'contact': {'step': 'hit'}, 'impactMs': 3050, 'hitStop': 3}
L.pop('body', None); L['stage'] = {'steps': []}; L['effects'] = []
d['rev'] = d.get('rev', 0) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T19:30:00-08:00', 'by': 'claude', 'what': "lpspolish1: standoff 40 px, plant, burst 1.7x, local flashes; deedeekf5: Little Pinch! Syringe Poke (Basic, 4.0 s) on Tom's locked bridge 2 and the stills lps-A, lps-Aopen, lps-B, on his locked timeline: run in 0.45, flash, A held, the line from 0.45 (the baked line is 3.6 s, not 1.8), bridge 2 forward 2.8 to 3.05, hit at 3.05 (punch, Pinched, burst at the needle tip), B held to 3.15 (the schema's 0.1 s floor), bridge 2 backward, A held, flash 3.52, run home 3.62 to 4.0. Bridge 1 dropped."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's + 0.45 + 0.38')
