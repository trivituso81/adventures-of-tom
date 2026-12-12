#!/usr/bin/env python3
"""tools/polish/wct_wire.py (wctmatte2, card c-wctmatte2, 2026-12-11): wire Rose's Mega Whoopee-Cushion Trap (Prankster Capstone, move id mega_whoopee_cushion_trap, 10.0 s after the kept 1.5 s banner)
onto Tom's five bridges and the stills wct-A, wct-Aopen, wct-B, wct-C, wct-D (baked by tools/clip-bake/wct_bake.py), free. Run `python3 -I tools/movebench/bundle.py` afterwards. Tom's locked timeline (18:45):
  0.0 to 0.6   b1     Bridge 1: stand to A, the cushion comes round
  0.6 to 1.6   talk   wct-A / wct-Aopen mouth swap: "Everybody sit down!" (whoopee_sit) from 0.6 s, following the baked line's loudness, A held to 1.6
  1.6 to 2.0   b2     Bridge 2: A to B. The cushion leaves her hands at picture 8 (1.745 s) and is painted out from there; the game draws the small cushion sliding 1.75 to 2.6 s
  2.0 to 3.4   heldb  wct-B held; the small cushion arrives under the monsters at 2.6 s and grows into the mega cushion by 3.4 s
  3.4 to 3.8   b3     Bridge 3: B to C
  3.8 to 6.8   heldc  wct-C held (small shake at 4.2 s); the toot, hit, camera punch and shake are at 4.2 s, the monsters drop onto the cushion 4.2 to 6.0 s
  6.8 to 7.2   b4     Bridge 4: C to D
  7.2 to 9.4   heldd  wct-D held; the mega cushion fades out by 8.0 s
  9.4 to 10.0  b5     Bridge 5: D to standing
The old drawn `rings` step (2.4 s) is dropped (E12: zero drawn sound rings). Every bridge is within 0.25 to 4x."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-mega-whoopee-cushion-trap.json')
LINE = "rose|Everybody sit down!"
BR = 917   # baked bridge length, ms (22 pictures at 24 fps)
HELD = 2000
sp = lambda ms, w: round(ms / (w * 1000), 4)
def part(i, clip, w, action, **kw): return dict({'id': i, 'clip': clip, 'budget': w, 'at': 'home', 'pad': 0, 'action': action}, **kw)
parts = [
 part('b1', 'rose_wct_b1', .6, 'Standing to A: hands go behind her back and the pink cushion comes round; she ends crouched holding it (bridge wct1, 22 pictures).', speed=sp(BR, .6), first='hero'),
 part('talk', 'rose_wct_helda', 1.0, 'A held, crouched with the cushion: "Everybody sit down!" from 0.6 s on the wct-A and wct-Aopen mouth swap, following the baked line, held to 1.6 s.',
      lipsync={'line': LINE, 'sec': 1.92, 'hold': 1.0, 'toggle': 0.1, 'skip': 0, 'trim': True}),
 part('b2', 'rose_wct_b2', .4, 'A to B: she lets go of the cushion, which slides away along the ground (painted out of the clip from picture 8; the game draws it), and she ends with open empty palms (bridge wct2).', speed=sp(BR, .4)),
 part('heldb', 'rose_wct_heldb', 1.4, 'B held: crouched, open empty palms, watching the cushion go.', speed=sp(HELD, 1.4)),
 part('b3', 'rose_wct_b3', .4, 'B to C: she stands and covers her ears, laughing (bridge wct3).', speed=sp(BR, .4)),
 part('heldc', 'rose_wct_heldc', 3.0, 'C held: hands over her ears, eyes shut, laughing, while the trap goes off.', speed=sp(HELD, 3.0)),
 part('b4', 'rose_wct_b4', .4, 'C to D: hands come down to her hips (bridge wct4).', speed=sp(BR, .4)),
 part('heldd', 'rose_wct_heldd', 2.2, 'D held: hands on hips, proud smirk.', speed=sp(HELD, 2.2)),
 part('b5', 'rose_wct_b5', .6, 'D to standing: hands off her hips and clasped in front of her waist, standing (bridge wct5).', speed=sp(BR, .6)),
]
S = [
 {'at': 0, 'do': 'dim', 'amount': 0.6, 'in': 0.25, 'solo': True},
 {'at': 0.0, 'do': 'cam', 'zoom': 1.34, 'on': 'self', 'in': 0.45},
 {'at': 0.0, 'do': 'stepout', 'px': 150, 'in': 0.5, 'clear': 110},
 {'at': 0.0, 'do': 'spot', 'amount': 0.7, 'rgb': '255,184,92', 'in': 0.4},
 {'at': 0.6, 'do': 'say', 'kind': 'whoopee_sit'},
 {'at': 1.745, 'do': 'whoopee', 'beat': 'launch', 'small': 'rose/wct_smallcushion', 'dur': 0.855, 'grow': 0.8},
 {'at': 2.0, 'do': 'cam', 'zoom': 1.22, 'on': 'targets', 'in': 0.22, 'free': True},
 {'at': 2.0, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 3.4, 'do': 'whoopee', 'beat': 'callout', 'text': 'Whoopee Trap!', 'ms': 1050},
 {'at': 3.7, 'do': 'whoopee', 'beat': 'sit'},
 {'at': 4.2, 'do': 'whoopee', 'beat': 'blast', 'stop': 2.8, 'pop': 1.5},
 {'at': 4.2, 'do': 'shake', 'amp': 14, 'dur': 0.3},
 {'at': 7.4, 'do': 'whoopee', 'beat': 'exit', 'dur': 0.6},
 {'at': 8.4, 'do': 'stepout', 'px': 0, 'in': 1.0},
 {'at': 9.3, 'do': 'dim', 'amount': 0, 'out': 0.6},
 {'at': 9.3, 'do': 'spot', 'amount': 0, 'out': 0.6},
 {'at': 9.3, 'do': 'cam', 'zoom': 1, 'in': 0.6},
]
d = json.load(open(p, encoding='utf-8'))
A = d['live']['assembly']
old = [x['clip'] for x in A['parts']]
A['parts'] = parts; A['assembling'] = False; A['budget'] = 10.0; A['timing']['hits'] = [4.2]
A['stage']['setpiece']['dur'] = 10.0; A['stage']['setpiece']['steps'] = S
A['stage']['objects'].pop('rose/tubaburst', None)   # wctpolish1: the legacy gold-rings burst is purged; the ring-free puff replaces it
A['stage']['objects']['rose/wct_tootburst'] = {'name': 'Toot puff (no rings)', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.3},
    'video': "art/raw/keyframes/rose-prankster/wct-prop-tootburst-cut.png (Tom's image wct-prop-tootburst, Bria cut-out), baked by bake_stage.py --bg alpha"}
A['stage']['objects']['rose/wct_smallcushion'] = {'name': 'Small whoopee cushion (slides in)', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.2},
    'video': "art/raw/keyframes/rose-prankster/wct-prop-smallcushion-cut.png (Tom's keyframe wct-prop-smallcushion, Bria cut-out), baked by bake_stage.py --bg alpha"}
what = ("wctpolish1: the small cushion launch is at 1.745 s (dur 0.855, ends 2.6 s), the ring-free toot puff replaces the legacy burst. wctmatte2: Mega Whoopee-Cushion Trap on Tom's five bridges (22 pictures each) and the stills wct-A, wct-Aopen, wct-B, wct-C, wct-D, on his locked 10.0 s timeline after the kept 1.5 s banner: "
        "bridge 1 0.0 to 0.6, the line Everybody sit down! from 0.6 to 1.6 on the A mouth swap, bridge 2 1.6 to 2.0, B held to 3.4, bridge 3 3.4 to 3.8, C held to 6.8, bridge 4 6.8 to 7.2, D held to 9.4, bridge 5 9.4 to 10.0. "
        "The small cushion (baked prop rose/wct_smallcushion) slides from her hands from 1.75 s (the cushion leaves her hands at picture 8 of bridge 2 and is painted out of the clip from there, bake_clip.py --erase pink:8) "
        "to under the monsters by 2.6 s and grows into the kept mega cushion by 3.4 s; the toot, hit, camera punch and shake are at 4.2 s; the cushion fades out by 8.0 s; the drawn rings step is dropped. "
        "Replaces the clips rose_prank_slide and rose_prank_pose.")
d['rev'] = d.get('rev', 0) + 1
d['log'] = [x for x in d['log'] if x.get('rev') != d['rev']] + [{'rev': d['rev'], 'at': '2026-12-11T19:40:00-08:00', 'by': 'claude', 'what': what}]
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's, old clips', old)
