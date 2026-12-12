#!/usr/bin/env python3
"""tools/polish/flb_wire.py (rosekf30, card c-rosekf30, 2026-12-11): wire Rose's Fort Lamby (Lamby Lover Skill 4, ledger id sofa_cushion_citadel, move id sofa_cushion_citadel, 7.0 s) onto Tom's own
keyframe bridges and stills (baked by tools/clip-bake/flb_bake.py), free. It changes ONLY the body of data/moves/move-sofa-cushion-citadel.json (rev 3, a one-part build on Tom's own clip rose_lamby_fort):
the assembly's parts are replaced and the `say` step is moved to 0.5 s. Everything cozyrosie3 made stays as it was, word for word: the dim, the charge, the ding and the family glows, the pillow rain,
the shield and its tag, the shake, the FORT! tag, the lasting cushion wall and lookout pillow with their two objects (art/stage/rose-cushionwall.webp and rose-lambypillow.webp), the effect and the setpiece (Tom 12-11 18:25).
Run `python3 -I tools/movebench/bundle.py` afterwards. Tom's locked timeline (18:06 and 18:25):
  0.0 to 0.5   in     Bridge 1, 19 pictures (0.792 s, played 1.58x): standing, Lamby comes round, hugged, far hand out palm up (A)
  0.5 to 3.1   talk   flb-A / flb-Aopen mouth swap: "Let's build a pillow fort, Lambys!" from 0.5 s for its whole 2.51 s, following the baked line's loudness, ending closed; A held to 3.1
  3.1 to 3.6   sit    Bridge 2 retry, 16 pictures (0.667 s, played 1.33x): A to B, straight down to sit cross-legged
  3.6 to 5.4   heldb  flb-B held, seated, Lamby hugged
  5.4 to 5.9   back   Bridge 2 played backward (1.33x): B to A, she rises
  5.9 to 6.4   holda  flb-A held
  6.4 to 7.0   out    Bridge 1 played backward (1.32x): Lamby goes behind her back
Every bridge is within 0.25 to 4x."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-sofa-cushion-citadel.json')
LINE = "rose|Let's build a pillow fort, Lambys!"
MS = {'in': 792, 'sit': 667, 'helda': 83, 'holda': 2000, 'heldb': 2000}   # baked clip lengths, ms
W = {'in': .5, 'talk': 2.6, 'sit': .5, 'heldb': 1.8, 'back': .5, 'holda': .5, 'out': .6}
REV = .0002   # b3cRev copies the clip's speed cache: a backward part at EXACTLY a forward part's speed would play FORWARD (lbpfinish2); its window is 0.2 ms shorter
sp = lambda clip, w: round(MS[clip] / (w * 1000), 4)
parts = [
 {'id': 'in', 'clip': 'rose_flb_in', 'budget': W['in'], 'at': 'home', 'pad': 0, 'speed': sp('in', W['in']), 'first': 'hero',
  'action': 'Standing to A: Lamby comes round from behind her back to her chest, hugged in the near arm, and the far hand is held out at chest height, palm up (bridge flb1, pictures 1 to 19).'},
 {'id': 'talk', 'clip': 'rose_flb_helda', 'budget': W['talk'], 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 2.51, 'hold': W['talk'], 'toggle': 0.1, 'skip': 0, 'trim': True},
  'action': "A held, Lamby hugged, far hand out palm up: the line from 0.5 s for its whole 2.51 s on the flb-A and flb-Aopen mouth swap, ending closed, held to 3.1 s."},
 {'id': 'sit', 'clip': 'rose_flb_sit', 'budget': W['sit'], 'at': 'home', 'pad': 0, 'speed': sp('sit', W['sit']),
  'action': 'A to B: her knees bend and she lowers straight down to sit cross-legged, Lamby hugged in the near arm, the far hand lowering onto her knee (bridge flb2 retry, pictures 1 to 16).'},
 {'id': 'heldb', 'clip': 'rose_flb_heldb', 'budget': W['heldb'], 'at': 'home', 'pad': 0, 'speed': sp('heldb', W['heldb']),
  'action': 'B held: seated cross-legged, Lamby hugged against her chest, far hand on her knee, a closed smile.'},
 {'id': 'back', 'clip': 'rose_flb_sit', 'reuse': 'sit', 'reverse': True, 'budget': round(W['back'] - REV, 4), 'at': 'home', 'pad': 0, 'speed': sp('sit', W['back'] - REV),
  'action': 'B to A: bridge 2 played backward, she rises straight up from sitting, far hand out again.'},
 {'id': 'holda', 'clip': 'rose_flb_holda', 'budget': W['holda'], 'at': 'home', 'pad': 0, 'speed': sp('holda', W['holda']),
  'action': 'A held, Lamby hugged, far hand out palm up, mouth closed.'},
 {'id': 'out', 'clip': 'rose_flb_in', 'reuse': 'in', 'reverse': True, 'budget': round(W['out'] - REV, 4), 'at': 'home', 'pad': 0, 'speed': sp('in', W['out'] - REV),
  'action': 'A to standing: bridge 1 played backward, Lamby goes behind her back and her hand comes down.'},
]
d = json.load(open(p, encoding='utf-8'))
A = d['live']['assembly']
old = A['parts']; A['parts'] = parts; A['assembling'] = False; A['budget'] = 7.0
n = 0
for s in A['stage']['steps']:
    if s.get('do') == 'say' and s.get('kind') == 'lamby_fort': s['at'] = 0.5; n += 1
assert n == 1
what = ("rosekf30: Fort Lamby (Skill 4, 7.0 s) on Tom's keyframe bridges flb1 (19 pictures) and the flb2 retry (16) and the stills flb-A, flb-Aopen, flb-B, on Tom's locked timeline: "
        "bridge 1 0.0 to 0.5, the line from 0.5 s for its whole 2.51 s with the mouth following the baked line, A held to 3.1, bridge 2 3.1 to 3.6, B held 3.6 to 5.4, bridge 2 backward 5.4 to 5.9, A held 5.9 to 6.4, "
        "bridge 1 backward 6.4 to 7.0. Replaces the one part on Tom's own clip rose_lamby_fort. The cozyrosie3 stage steps, wall and lookout pillow, effect and setpiece are unchanged; only the say step moved to 0.5 s.")
d['rev'] = d.get('rev', 0) + 1
d['log'] = [x for x in d['log'] if x.get('rev') != d['rev']] + [{'rev': d['rev'], 'at': '2026-12-11T18:50:00-08:00', 'by': 'claude', 'what': what}]
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's', 'old part', old[0]['clip'])
