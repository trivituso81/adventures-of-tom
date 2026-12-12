#!/usr/bin/env python3
"""tools/polish/smb_wire.py (gracekf1q, card c-gracekf1): wire Grace's Sparkle-Gel Mochi Bounce (smb, live id sparkle_gel_mochi_bounce, Squishy Collector Skill 2, 5.0 s)
onto Tom's keyframe bridges (baked by tools/clip-bake/smb_bake.py), free. Creates data/moves/move-sparkle-gel-mochi-bounce.json, then run `python3 -I tools/movebench/bundle.py`.
Timeline (Tom's brief and his 12-10 orders; the ball never falls into the picture from above, the game draws it):
  0.00 to 0.20  reach    standing to A0, the far hand goes behind her back (bridge 1a, pictures 0 to 11, speed 2.5)
  0.20 to 0.35  a0       A0 held; the game's squishy comes out from behind her (drawn behind her) and flies to where she will hold it
  0.33 to 0.49  flash    a white flash hides the A0 to A swap (the two outlines overlap 0.86, under the 0.95 rule)
  0.35 to 0.50  a        A held: the squishy is in her near hand beside her shoulder (bridge 2 picture 0)
  0.50 to 0.85  windup   the far arm swings down, the squishy rests on her open palm in the last picture (bridge 2 pictures 0 to 5, 0.7x)
  0.85 to 1.14  follow   the release: the squishy is cleared from the video; B (bridge 2 pictures 6 to 21, 2.3x)
  1.14 to 4.10  talk     B held, "Did you guys SEE that?" from 1.6 s for 1.4 s on the smb-B / smb-Bopen mouth swap
  4.10 to 5.00  lower    both arms come down and she stands (bridge 3, 22 pictures)
Stage: the squishy (grace/smb_mochi, Tom's smb-prop-mochi.png) takes over at the 0.85 s release, bounces off the ground at 1.0 s, arcs to the monster's forehead for the hit at 1.45 s,
squashes on it, bounces off toward the family and fades. Nothing is drawn in code but the game's own steps."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-sparkle-gel-mochi-bounce.json')
anc = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {}
d = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'v': 1, 'id': 'move:sparkle_gel_mochi_bounce', 'rev': 0, 'live': {}, 'draft': None, 'finished': None, 'log': []}
L = d['live']
LINE = 'grace|Did you guys SEE that?'
MS = {'reach': 500, 'a': 83, 'a0': 83, 'windup': 250, 'follow': 708, 'lower': 917}   # baked clip lengths in ms (12, 1, 6, 17 and 22 pictures)
parts = [
 {'id': 'reach', 'clip': 'grace_smb_reach', 'budget': 0.2, 'at': 'home', 'pad': 0, 'speed': round(MS['reach'] / 200, 4), 'action': 'Standing pose to A0: she steps her weight and the far hand goes behind her back (bridge 1a, pictures 0 to 11; Tom trimmed the video to its moving frames).'},
 {'id': 'a0', 'clip': 'grace_smb_a0', 'budget': 0.15, 'at': 'home', 'pad': 0, 'speed': round(83 / 150, 4), 'action': 'A0 held: the far hand is behind her back and the near hand is open. The game draws the squishy coming out from behind her to the near hand.'},
 {'id': 'a', 'clip': 'grace_smb_a', 'budget': 0.15, 'at': 'home', 'pad': 0, 'speed': round(83 / 150, 4), 'action': 'A held: the squishy rests in her near hand beside her shoulder (bridge 2, picture 0). The change from A0 is hidden behind the white flash.'},
 {'id': 'windup', 'clip': 'grace_smb_windup', 'budget': 0.35, 'at': 'home', 'pad': 0, 'speed': round(MS['windup'] / 350, 4), 'action': 'The far arm swings down and back; the squishy rests on her open palm in the last picture (bridge 2, pictures 0 to 5).'},
 {'id': 'follow', 'clip': 'grace_smb_follow', 'budget': 0.29, 'at': 'home', 'pad': 0, 'speed': round(MS['follow'] / 290, 4), 'action': 'The throw: the video squishy is cleared from picture 5 on (Tom 12-10), the game draws it from the 0.85 s release; she ends on B (bridge 2, pictures 5 to 21).'},
 {'id': 'talk', 'clip': 'grace_smb_held', 'budget': 2.96, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.4, 'hold': 2.96, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.48, 0.74], [0.84, 1.1], [1.2, 1.5], [1.6, 1.86]]},
  'action': 'B held, proud: "Did you guys SEE that?" from 1.6 s for 1.4 s on the smb-B / smb-Bopen mouth swap, ending closed.'},
 {'id': 'lower', 'clip': 'grace_smb_lower', 'budget': 0.9, 'at': 'home', 'pad': 0, 'speed': round(MS['lower'] / 900, 4), 'action': 'B to standing: both arms come down and she stands (bridge 3, 22 pictures).'},
]
SM = BIG = 'grace/smb_mochi'; K = 1.5   # the object is 0.20 of her height; the early flights are drawn at 0.55 of that (0.11, the video squishy's size), the roll at the full size on the monster (0.30) is the keys' sx and sy times 1.5
H = 1.45   # the hit
steps = [
 {'at': 0.2, 'do': 'fly', 'asset': SM, 'from': 'backhand', 'to': 'balla', 'arc': 18, 'dur': 0.15, 'under': True, 'scale': 0.55},
 {'at': 0.33, 'do': 'flash', 'color': '#ffffff', 'dur': 0.16},
 {'at': 0.5, 'do': 'sfx', 'sfx': 'bump'},
 {'at': 0.84, 'do': 'sfx', 'sfx': 'whoosh'},
 {'id': 'drop', 'at': 0.85, 'do': 'fly', 'asset': SM, 'from': 'ballhand', 'to': 'bounce', 'arc': 0, 'dur': 0.15, 'scale': 0.55},
 {'at': 1.0, 'do': 'sfx', 'sfx': 'bump'},
 {'id': 'ball', 'at': 1.0, 'do': 'fly', 'asset': SM, 'from': 'bounce', 'to': 'target', 'arc': 60, 'dur': 0.45, 'scale': 0.55, 'grow': [1, 2.727]},
 {'at': 1.6, 'do': 'say', 'kind': 'sparkle_gel_mochi_bounce'},
 {'id': 'hit', 'at': H, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'target', 'h': 0.9, 'dur': 0.45, 'dy': 16},
 {'at': H, 'do': 'sfx', 'sfx': 'splat'},
 {'at': H, 'do': 'foe', 'react': 'squash', 'sy': 0.84, 'sx': 1.08, 'dy': 4, 'dur': 0.4},
 {'at': H, 'do': 'punch', 'zoom': 1.05, 'on': 'target', 'in': 0.06, 'hold': 0.14, 'out': 0.3},
 {'id': 'bounce', 'at': H, 'do': 'roll', 'asset': BIG, 'front': True, 'on': 'target_feet', 'rest': [0, 0], 'keys': [
   {'t': 0, 'x': 0, 'y': 'face', 'yo': -20, 'rot': 0, 'a': 1, 'sx': 1.45, 'sy': 0.55},
   {'t': 0.08, 'x': 0, 'y': 'face', 'yo': -20, 'rot': 0, 'a': 1, 'ease': 'lin', 'sx': 1.45, 'sy': 0.55},
   {'t': 0.22, 'x': 'near', 'xo': 0, 'y': 'face', 'yo': 12, 'rot': -14, 'a': 1, 'ease': 'out', 'sx': 0.88, 'sy': 1.16},
   {'t': 0.42, 'x': 'near', 'xo': 30, 'y': 0, 'rot': 0, 'a': 1, 'ease': 'in', 'sx': 1.32, 'sy': 0.68},
   {'t': 0.56, 'x': 'near', 'xo': 30, 'y': 0, 'rot': 0, 'a': 1, 'ease': 'out', 'sx': 0.92, 'sy': 1.12},
   {'t': 0.7, 'x': 'near', 'xo': 30, 'y': 0, 'rot': 0, 'a': 1, 'ease': 'out', 'sx': 1, 'sy': 1},
   {'t': 1.0, 'x': 'near', 'xo': 30, 'y': 0, 'rot': 0, 'a': 1, 'sx': 1, 'sy': 1},
   {'t': 1.3, 'x': 'near', 'xo': 30, 'y': 0, 'rot': 0, 'a': 0, 'ease': 'in', 'sx': 1, 'sy': 1}]},
 {'at': H + 0.22, 'do': 'sfx', 'sfx': 'boing'},
 {'at': H + 0.42, 'do': 'sfx', 'sfx': 'bump'},
]
for st in steps:
    for k in st.get('keys', []): k['sx'] = round(k['sx'] * K, 3); k['sy'] = round(k['sy'] * K, 3)
words = "Tom's smb-prop-mochi.png: the sparkle-gel mochi squishy, a round, glittery gel-and-mochi ball"
objects = {SM: {'name': 'the sparkle-gel mochi squishy', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.20, 'ar': 1.024}, 'entry': 'stage-grace-smb_mochi', 'words': words}}
anchors = {k: anc[k] for k in ('backhand', 'balla', 'ballhand', 'bounce') if k in anc} if 'release' not in anc else {
  'backhand': [-6.0, anc['backhand'][1]], 'balla': anc['balla'], 'ballhand': anc['release'], 'bounce': anc['floor']}
L['assembly'] = {'assembling': False, 'budget': 5.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [H]},
  'stage': {'anchors': anchors, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 5.0, 'contact': {'step': 'hit'}, 'impactMs': int(H * 1000), 'hitStop': 3}
L['effects'] = []; L['stage'] = {'steps': []}
d['rev'] = d.get('rev', 0) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T03:30:00Z', 'by': 'claude', 'what': "gracekf1q: assembly built from Tom's keyframe bridges 1a, 2 and 3 (reach, A0 with the game's squishy coming out from behind her, a white flash over the A0 to A swap, windup, release with the video squishy cleared from picture 6, B held with the line from 1.6 s, lower); the squishy takes over at the 0.85 s release, bounces off the ground at 1.0 s and hits the monster at 1.45 s"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] for x in parts), 3), 's')
