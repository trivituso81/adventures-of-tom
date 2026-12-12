#!/usr/bin/env python3
"""tools/polish/lbp_wire.py (rosekf20, card c-rosekf20, 2026-12-11): wire Rose's Lamby Bop (Lamby Lover Basic, ledger id pocket_pretzel_and_pat, move id pocket_pretzel_and_pat, 4.0 s) onto Tom's own
keyframe bridges and stills (baked by tools/clip-bake/lbp_bake.py), free. It REPLACES the whole of data/moves/move-pocket-pretzel-and-pat.json (rev 4 was a one-part build on the clip rose_lamby_bop, with a
top-level body clip rose_pretzel); then run `python3 -I tools/movebench/bundle.py`. Plan: claude/studio/lbp-keyframes-prep.md. The spoken line "Lamby bop!" is not baked (no voice).
  0.0 to 0.5   in     Bridge 1, 19 pictures (0.792 s, played 1.58x): standing, Lamby comes round to her belly (A)
  0.5 to 1.5   talk   lbp-A / lbp-Aopen mouth swap: the line from 0.6 s for 0.8 s, ending closed; no lamb in front of her chin
  1.5 to 1.8   slide  the game glides Rose to the targeted monster's near edge and ground line on A (timing.approach "slide", approachSec 0.3; rosekf20b, Tom 12-11 12:49)
  1.8 to 2.1   bop    Bridge 2 (18 pictures, played 2.5x): A to B, the lean and the swing of Lamby, at the monster
  2.1 to 2.7   heldb  lbp-B held; the game bops the monster at 2.1 (short stop, small shake, squash), flies the heart from the monster in a high arc over everyone's heads to the most hurt member 2.25 to 2.95, PAT PAT from 2.4
  2.7 to 3.0   back   Bridge 2 played backward (2.5x), at the monster
  3.0 to 3.5   slide  the game glides Rose home on A (returnSec 0.5); the pink glow on the member 3.0 to 4.0
  3.5 to 4.0   out    Bridge 1 played backward (1.58x), at home
Every bridge is within 0.25 to 4x."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-pocket-pretzel-and-pat.json')
PINK = '#ff9ec2'
MS = {'in': 792, 'bop': 750, 'helda': 83, 'heldb': 2000}   # baked clip lengths, ms
W = {'in': .5, 'talk': 1.0, 'bop': .3, 'heldb': .6, 'back': .3, 'out': .5}
SLIDE_IN, SLIDE_HOME = .3, .5   # the glides to and from the monster, in the move's seconds (timing.approachSec and returnSec)
sp = lambda clip, w: round(MS[clip] / (w * 1000), 4)
# lbpfinish2: b3cRev copies the clip's speed cache, so a backward part at EXACTLY the speed of a forward part of the same clip is played FORWARD (b3cSpeed returns the cached forward view).
# Here that put Rose back in lunge pose B during the glide home and replayed bridge 1 forward at home. A backward part's window is 0.2 ms shorter, a different speed key, so it is really reversed.
# (The engine's cache is not changed: about fifteen other move files have a backward part at its forward part's speed, and their play would change without anyone having looked at it.)
REV = .0002
parts = [
 {'id': 'in', 'clip': 'rose_lbp_in', 'budget': W['in'], 'at': 'home', 'pad': 0, 'speed': sp('in', W['in']), 'first': 'hero',
  'action': 'Standing to A: Lamby comes round from behind her back to her belly (bridge lbp1, pictures 1 to 19; the still tail is cut).'},
 {'id': 'talk', 'clip': 'rose_lbp_helda', 'budget': W['talk'], 'at': 'home', 'pad': 0,
  'lipsync': {'line': 'rose|Lamby bop!', 'sec': 0.8, 'hold': W['talk'], 'toggle': 0.1, 'skip': 0, 'trim': True,
              'windows': [[0.1, 0.28], [0.34, 0.5], [0.6, 0.86]]},
  'action': 'A held, Lamby at her belly: Lamby bop! from 0.6 s for 0.8 s on the lbp-A / lbp-Aopen mouth swap, ending closed. The line is not baked yet. The game glides her to the monster from 1.5 s.'},
 {'id': 'bop', 'clip': 'rose_lbp_bop', 'budget': W['bop'], 'at': 'target', 'pad': 0, 'speed': sp('bop', W['bop']), 'marks': {'start': {'f': 0}, 'swing': {'f': 0.8}},
  'action': 'A to B: she leans and steps into the lunge and swings Lamby out in front (bridge lbp2, all 18 pictures; the still tail is cut).'},
 {'id': 'heldb', 'clip': 'rose_lbp_heldb', 'budget': W['heldb'], 'at': 'target', 'pad': 0, 'speed': sp('heldb', W['heldb']),
  'action': 'B held: Lamby swung out in front of her, a gentle plush flop on the monster. The game bops the monster and flies the heart from it to the most hurt family member.'},
 {'id': 'back', 'clip': 'rose_lbp_bop', 'reuse': 'bop', 'reverse': True, 'budget': round(W['back'] - REV, 4), 'at': 'target', 'pad': 0, 'speed': sp('bop', W['back'] - REV),
  'action': 'B to A: bridge 2 played backward, Lamby comes back to her belly.'},
 {'id': 'out', 'clip': 'rose_lbp_in', 'reuse': 'in', 'reverse': True, 'budget': round(W['out'] - REV, 4), 'at': 'home', 'pad': 0, 'speed': sp('in', W['out'] - REV),
  'action': 'A to standing: bridge 1 played backward, Lamby goes behind her back.'},
]
steps = [
 {'at': 0.6, 'do': 'say', 'kind': 'lamby_bop'},
 {'id': 'bop', 'at': 2.1, 'do': 'sfx', 'sfx': 'bonk'},
 {'at': 2.1, 'do': 'freeze', 'ms': 70, 'for_hit': 1},
 {'at': 2.1, 'do': 'shake', 'amp': 2, 'dur': 0.15},
 {'at': 2.1, 'do': 'foe', 'react': 'squash', 'for_hit': 1},
 {'at': 2.25, 'do': 'fly', 'asset': 'rose/lambybop-heart', 'from': 'target', 'to': 'most_hurt', 'dur': 0.7, 'arc': 85},
 {'at': 2.4, 'do': 'words', 'text': 'PAT PAT', 'where': 'over:ally', 'style': 'story', 'dy': -30, 'size': 2, 'color': '#ffe9b0', 'hold': 0.9},
 {'at': 2.95, 'do': 'sfx', 'sfx': 'heal'},
 {'at': 3.0, 'do': 'glow', 'on': 'most_hurt', 'color': PINK, 'dur': 1.0},
]
objects = {
 'rose/lambybop-heart': {'name': 'Heart', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.3, 'ar': 1.152}, 'video': "art/raw/keyframes/rose-lamby-lover/lbp-prop-heart-cut.png (Tom's keyframe lbp-prop-heart, Bria cut-out), baked by bake_stage.py --bg alpha"},
}
live = {'timing': {'budget': 4.0, 'impactMs': 2100, 'hitStop': 3}, 'stage': {'steps': []}, 'effects': [],
        'assembly': {'assembling': False, 'budget': 4.0, 'parts': parts,
                     'timing': {'approach': 'slide', 'approachSec': SLIDE_IN, 'returnSec': SLIDE_HOME, 'settle': 0, 'tailSec': 0, 'hits': [{'step': 'bop', 'plus': 0}]},
                     'stage': {'anchors': {}, 'objects': objects, 'steps': steps}}}
what = ("rosekf20: Lamby Bop (Basic, 4.0 s) on Tom's keyframe bridges lbp1 (19 pictures) and lbp2 (18) and the stills lbp-A, lbp-Aopen, lbp-B, with the heart drawn by the game (six parts and two glides, "
        "Rose glides to the targeted monster's edge and ground line (rosekf20b): in 0.0 to 0.5, the line from 0.6 s, the glide out 1.5 to 1.8, the lunge 1.8 to 2.1, the bop at 2.1 s, the heart from the monster to the most hurt member 2.25 to 2.95, PAT PAT from 2.4, "
        "the lunge backward 2.7 to 3.0, the glide home 3.0 to 3.5, the pink glow 3.0 to 4.0, bridge 1 backward 3.5 to 4.0). Replaces the old one-part build on rose_lamby_bop. The spoken line is not baked.")
d = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'v': 1, 'id': 'move:pocket_pretzel_and_pat', 'rev': 0, 'live': None, 'draft': None, 'finished': None, 'log': []}
d['live'] = live; d['rev'] = d.get('rev', 0) + 1
d['log'] = [x for x in d['log'] if x.get('rev') != d['rev']] + [{'rev': d['rev'], 'at': '2026-12-11T20:30:00Z', 'by': 'claude', 'what': what}]
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
