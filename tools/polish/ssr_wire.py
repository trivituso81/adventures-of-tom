#!/usr/bin/env python3
"""tools/polish/ssr_wire.py (rosekf25, card c-rosekf25, 2026-12-11): wire Rose's Supersonic Raspberry (Prankster Skill 1, ledger id supersonic_raspberry, move id supersonic_raspberry, 5.0 s) onto Tom's own
keyframe bridges and stills (baked by tools/clip-bake/ssr_bake.py), free. It REPLACES the whole of data/moves/move-supersonic-raspberry.json (rev 4 was a two-clip build with code-drawn ripple rings); then run
`python3 -I tools/movebench/bundle.py`. Plan: claude/studio/ssr-keyframes-prep.md. Tom's E12 call (12-11 17:52): no concentric rings, no new shockwave prop; both blasts are carried by the PBBBBBT lettering,
a decaying shake, a camera punch on the monster, a knock-back and the existing raspberry and whoosh sounds. Rose stays at home (timing.approach "stay"). "Nyah nyah!" is a new line, not baked (speech synthesis).
  0.0 to 0.5   in      Bridge 1 forward (22 pictures at 1.83x): standing to A, hands up, thumbs at the ears
  0.5 to 1.6   talk    ssr-A / ssr-Aopen mouth swap: "Nyah nyah!" 0.7 to 1.5 s, ending closed; a small bob (sway) stands in for the finger wiggle
  1.6 to 1.9   lean    Bridge 2 forward (3.06x): A to B, the lean in, cheeks puffed, tongue out
  1.9 to 2.6   heldb   B held; BLAST 1 at 1.9 (the hit: line "Pbbbbbt!" with its raspberry sound, PBBBBBT, shake, punch, impact frame, knock-back)
  2.6 to 2.9   back    Bridge 2 backward: B to A
  2.9 to 3.2   lean2   Bridge 2 forward again: A to B
  3.2 to 4.0   heldb2  B held; BLAST 2 at 3.2 (bigger: more shake, more punch, a longer knock, no damage)
  4.0 to 4.3   back2   Bridge 2 backward: B to A
  4.3 to 4.4   holda   A held
  4.4 to 5.0   out     Bridge 1 backward (1.53x): A to standing
Every bridge is within 0.25 to 4x."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-supersonic-raspberry.json')
MS = {'in': 917, 'lean': 917, 'helda': 83, 'heldb': 2000}   # baked clip lengths, ms
REV = .0002   # a backward part's window is 0.2 ms shorter (kept from lbp_wire.py: a different speed key; harmless with the fixed engine)
sp = lambda clip, w: round(MS[clip] / (w * 1000), 4)
def part(pid, clip, w, **kw):
    q = {'id': pid, 'clip': 'rose_ssr_' + clip, 'budget': w, 'at': 'home', 'pad': 0, 'speed': sp(clip, w)}; q.update(kw); return q
parts = [
 part('in', 'in', .5, first='hero', action='Standing to A: both hands lift to her ears, thumbs at the ears, fingers spread wide (bridge ssr1, all 22 pictures).'),
 {'id': 'talk', 'clip': 'rose_ssr_helda', 'budget': 1.1, 'at': 'home', 'pad': 0,
  'lipsync': {'line': 'rose|Nyah nyah!', 'sec': 0.8, 'hold': 1.1, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.2, 0.45], [0.55, 0.75], [0.85, 1.0]]},
  'action': 'A held, thumbs at the ears: "Nyah nyah!" from 0.7 s for 0.8 s on the ssr-A / ssr-Aopen mouth swap, ending closed. The line is not baked yet.'},
 part('lean', 'lean', .3, marks={'start': {'f': 0}, 'blow': {'f': 1}}, action='A to B: she leans in, cheeks puffed, tongue out (bridge ssr2, all 22 pictures).'),
 part('heldb', 'heldb', .7, action='B held, blowing the raspberry. Blast 1 at its start.'),
 part('back', 'lean', .3 - REV, reuse='lean', reverse=True, action='B to A: bridge ssr2 played backward.'),
 part('lean2', 'lean', .3, reuse='lean', action='A to B again: bridge ssr2 forward.'),
 part('heldb2', 'heldb', .8, reuse='heldb', action='B held, a longer raspberry. Blast 2 at its start.'),
 part('back2', 'lean', .3 - REV, reuse='lean', reverse=True, action='B to A: bridge ssr2 played backward.'),
 part('holda', 'helda', .1, action='A held (mouth closed).'),
 part('out', 'in', .6 - REV, reuse='in', reverse=True, action='A to standing: bridge ssr1 played backward.'),
]
B1, B2 = 1.9, 3.2
steps = [
 {'at': 0.7, 'do': 'say', 'kind': 'ssr_tease'},
 {'at': 0.7, 'do': 'sway', 'kind': 'bob', 'dur': 0.8, 'amp': 0.8, 'hz': 3, 'in': 0.1, 'out': 0.1},
 {'at': 1.65, 'do': 'sfx', 'sfx': 'whoosh'},
 {'id': 'blast1', 'at': B1, 'do': 'say', 'kind': 'raspberry_blow'},
 {'at': B1, 'do': 'impact', 'frames': 1, 'style': 'white'},
 {'at': B1, 'do': 'freeze', 'ms': 70, 'for_hit': 1},
 {'at': B1, 'do': 'words', 'text': 'PBBBBBT!', 'where': 'over:target', 'style': 'story', 'size': 3, 'color': '#ffb3d9', 'hold': 0.9, 'dy': 95},
 {'at': B1, 'do': 'shake', 'amp': 5, 'dur': 0.5, 'curve': 'jolt'},
 {'at': B1, 'do': 'punch', 'zoom': 1.12, 'on': 'target', 'in': 0.05, 'hold': 0.15, 'out': 0.3},
 {'at': B1, 'do': 'foe', 'react': 'knock', 'px': 14, 'for_hit': 1},
 {'at': 2.95, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': B2, 'do': 'say', 'kind': 'raspberry_blow'},
 {'at': B2, 'do': 'words', 'text': 'PBBBBBT!', 'where': 'over:target', 'style': 'story', 'size': 4, 'color': '#ffb3d9', 'hold': 0.9, 'dy': 95},
 {'at': B2, 'do': 'shake', 'amp': 7, 'dur': 0.6, 'curve': 'jolt'},
 {'at': B2, 'do': 'punch', 'zoom': 1.2, 'on': 'target', 'in': 0.05, 'hold': 0.2, 'out': 0.35},
 {'at': B2, 'do': 'foe', 'react': 'knock', 'px': 22},
]
live = {'timing': {'budget': 5.0, 'impactMs': 1900, 'hitStop': 4}, 'stage': {'steps': []}, 'effects': [],
        'assembly': {'assembling': False, 'budget': 5.0, 'parts': parts,
                     'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'hits': [{'step': 'blast1', 'plus': 0}]},
                     'stage': {'anchors': {}, 'objects': {}, 'steps': steps}}}
what = ("rosekf27 (Tom 12-11 18:19, t-ssr-play): both PBBBBBT words moved 95 px down so they no longer sit on the damage number. rosekf25: Supersonic Raspberry (Skill 1, 5.0 s) on Tom's keyframe bridges ssr1 and ssr2 and the stills ssr-A, ssr-Aopen, ssr-B. Ten parts: in 0.0 to 0.5, the tease 0.5 to 1.6 (Nyah nyah!, mouth swap), "
        "the lean 1.6 to 1.9, blast 1 at 1.9 (the hit), back 2.6 to 2.9, the lean again 2.9 to 3.2, blast 2 at 3.2, back 4.0 to 4.3, A 4.3 to 4.4, bridge 1 backward 4.4 to 5.0. E12 (Tom 12-11 17:52): the ripple rings, "
        "the code-drawn rings of the set piece and the rose/ripple prop are gone; both blasts are PBBBBBT story lettering, a decaying shake, a camera punch, a knock-back, the existing raspberry and whoosh sounds. "
        "Replaces the old two-clip build. The line Nyah nyah! is not baked.")
d = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'v': 1, 'id': 'move:supersonic_raspberry', 'rev': 0, 'live': None, 'draft': None, 'finished': None, 'log': []}
d['live'] = live; d['rev'] = d.get('rev', 0) + 1
d['log'] = [x for x in d['log'] if x.get('rev') != d['rev']] + [{'rev': d['rev'], 'at': '2026-12-12T02:30:00Z', 'by': 'claude', 'what': what}]
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
