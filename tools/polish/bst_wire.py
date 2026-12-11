#!/usr/bin/env python3
"""tools/polish/bst_wire.py (rosekf13, card c-rosekf13, 2026-12-11): wire Rose's Backup-Lamby Snuggle Tuck (bst, live id backup_lamby_snuggle_tuck, Lamby Lover Skill 2, 5.0 s, an ally move: a 20% heal,
a cleanse and Snuggle Tuck) onto Tom's keyframes (baked by tools/clip-bake/bst_bake.py), free. Writes data/moves/move-backup-lamby-snuggle-tuck.json (rev + 1 if it exists), then run
`python3 -I tools/movebench/bundle.py` and `node tools/guidegen/build_map.js`.
Tom's schedule (rose-keyframe-brief.md, 12-11; the bridges were measured, claude/studio/bst-bridges-run1.md), move seconds, all at home (she stays where she stands):
  0.00 to 0.60 b1     standing to A (the clip 0.792 s at 1.32x), the lamb from behind her back into both arms
  0.60 to 2.10 holda  A held, the A / Aopen mouth swap for the DRAFT line "You can borrow Backup Lamby!" (0.6 s for 1.4 s), ends closed. the line is in data/lines.js (rose.lamby_borrow) and a say step at 0.6 s (Tom 12-11 11:40 approved); the voice is made on card t-bst-voice
  2.10 to 2.50 b2     A to B (0.792 s at 1.98x): the lamb is in her hands to picture 10 (2.32 s), pops up, erased from picture 11 on; the game draws it from 2.33 s
  2.50 to 3.40 holdb  B held, both hands open and empty, looking up          3.40 to 3.90 b3  B to standing (15 pictures, 0.625 s at 1.25x)        3.90 to 5.00 stand held
The game draws Backup Lamby (rose/bst_lamb, Tom's bst-prop-backuplambysit, matted) from her hands at 2.33 s up and in a high arc to the ally's feet by 3.4 s, and the fleece blanket (rose/bst_blanket) from 2.8 s,
unfolding as it flies; at 3.4 s the heal and cleanse show (heal-cleanse light, a hop, the Snuggle Tuck arrow), the blanket settles round the ally for a moment, and Backup Lamby sits beside the ally's
feet for as long as the Snuggle Tuck lasts (the lasting entry)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-backup-lamby-snuggle-tuck.json')
if os.path.exists(p): d = json.load(open(p, encoding='utf-8'))
else: d = {'v': 1, 'id': 'move:backup_lamby_snuggle_tuck', 'rev': 0, 'live': {'body': {}, 'effects': [], 'timing': {}, 'stage': {'steps': []}, 'assembly': {}}, 'draft': None, 'finished': None, 'log': []}
L = d['live']
B1, B2, B3, HOLD = 792, 792, 625, 542   # clip lengths in ms at 24 a second (19, 19, 15 and 13 pictures)
def part(i, clip, secs, clipms, pad=0, **kw):
    q = {'id': i, 'clip': clip, 'budget': secs, 'at': 'home', 'pad': pad}
    if 'lipsync' not in kw: q['speed'] = round(clipms / (secs * 1000), 4)
    q.update(kw); return q
LINE = 'rose|You can borrow Backup Lamby!'
parts = [part('b1', 'rose_bst_b1', 0.6, B1, first='hero', marks={'start': {'f': 0}}, action='Standing to A: she brings the white plush lamb out from behind her back and up to her chest in both hands (bridge bst1, pictures 0 to 18).'),
         part('holda', 'rose_bst_holda', 1.5, 83, lipsync={'line': LINE, 'sec': 1.4, 'hold': 1.5, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.0, 0.2], [0.3, 0.5], [0.6, 0.8], [0.9, 1.1], [1.2, 1.4]]},
              action='Held on A: the lamb at her chest, a warm smile; the mouth swaps on the draft line "You can borrow Backup Lamby!" (silent, the line is held), ending closed.'),
         part('b2', 'rose_bst_b2', 0.4, B2, action='A to B: both hands lift and pop the lamb straight up (bridge bst2, pictures 0 to 18); the lamb plays through picture 10 and is erased from picture 11 on, the game flies it.'),
         part('holdb', 'rose_bst_holdb', 0.9, HOLD, action='Held on B: both hands open and empty at shoulder height, chin up, watching the lamb go.'),
         part('b3', 'rose_bst_b3', 0.5, B3, action='B to standing: both hands come down and clasp in front of her waist (bridge bst3, pictures 0 to 14; the static hold after it is cut).'),
         part('stand', 'rose_bst_stand', 1.1, HOLD, action='Standing held to the end of the move (bridge bst3, picture 14 held, 13 copies).')]
A = L['assembly']; A['assembling'] = False; A['budget'] = 5.0; A['parts'] = parts
A['timing'] = {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [3.4]}
A['stage'] = {'anchors': {'release': [11.9, 82.9]},
 'objects': {'rose/bst_lamb': {'name': 'Backup Lamby', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.3, 'ar': 0.797}, 'entry': 'stage-rose-bst_lamb',
                               'words': "Tom's bst-prop-backuplambysit.png: Backup Lamby sitting up, legs out front, cream curly wool, tan ears and hooves"},
             'rose/bst_blanket': {'name': 'Fleece blanket', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.4, 'ar': 1.149}, 'entry': 'stage-rose-bst_blanket',
                                  'words': "Tom's bst-prop-blanket.png: a pastel lilac fleece blanket spread open, rumpled, a small white lamb print"}},
 'steps': [
  {'at': 0.6, 'do': 'say', 'kind': 'lamby_borrow'},
  {'at': 2.33, 'do': 'sfx', 'sfx': 'whoosh'},
  {'id': 'toss', 'at': 2.33, 'do': 'fly', 'asset': 'rose/bst_lamb', 'from': 'release', 'to': 'target_feet', 'dx': -24, 'dy': -15, 'dur': 0.97, 'arc': 70},
  {'id': 'wrap', 'at': 2.33, 'do': 'fly', 'asset': 'rose/bst_blanket', 'from': 'release', 'to': 'target', 'dy': -8, 'dur': 0.9, 'arc': 70, 'scale': 2.3, 'grow': [0.05, 1.0], 'under': True},
  {'id': 'touch', 'at': 3.3, 'do': 'sfx', 'sfx': 'thud'},
  {'id': 'land', 'at': 3.4, 'do': 'sfx', 'sfx': 'heal'},
  {'at': 3.25, 'do': 'pop', 'asset': 'rose/bst_blanket', 'on': 'target', 'dy': -8, 'scale': 2.3, 'hold': 1.15, 'fade': 0.4, 'under': True},
  {'at': 3.4, 'do': 'hop', 'on': 'target', 'px': 10, 'dur': 0.35},
  {'at': 3.4, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'target', 'h': 1.05, 'dur': 1.0},
  {'at': 3.4, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'target', 'h': 1.45, 'dur': 1.0, 'tint': '#ffc65a', 'alpha': 0.85, 'back': True},
  {'at': {'step': 'land'}, 'do': 'status', 'all': True},
  {'at': 3.5, 'do': 'words', 'text': 'SNUGGLE TUCK!', 'style': 'story', 'where': 'over:target', 'dy': -24, 'size': 2, 'color': '#ffd6e8', 'hold': 1.0}],
 'lasting': [{'while': 'snuggled', 'on': 'carrier', 'do': 'place', 'asset': 'rose/bst_lamb', 'offset': [-14, 0], 'shadow': True,
              'enter': {'at': {'step': 'touch'}, 'from': 'above', 'dur': 0.22, 'rise': 16}, 'exit': {'do': 'fade', 'dur': 0.4}}]}
L['stage'] = {'steps': []}
L['body'] = {'clip': 'rose_bst_b2', 'motion': 'give', 'hand': [12, 83]}
L['timing'] = {'budget': 5.0, 'noHit': True, 'contact': {'step': 'land'}, 'impactMs': 3400, 'hitStop': 0}
L['effects'] = []
d['rev'] += 1
d['log'] = [x for x in d['log'] if not x['what'].startswith('rosekf')]
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T20:55:00Z', 'by': 'claude', 'what': "rosekf18 (Tom 12-11 11:40): the blanket unfolds beside the lamb in the air from 2.33 s, drawn behind the people, and settles behind the ally's shoulders 3.4 to 4.4 s with the heal glow, then fades; the line is wired with a say step at 0.6 s."})
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T20:30:00Z', 'by': 'claude', 'what': "rosekf13 (Tom 12-11 11:14): Backup-Lamby Snuggle Tuck on Tom's keyframes: bridge 1 (the lamb from behind her back), A held with the mouth swap for the draft line (held, no voice, no say step) 0.6 to 2.1 s, bridge 2 (the lamb popped up, erased from picture 11, the game flies it from 2.33 s), B held, bridge 3 trimmed to 15 pictures back to standing; 5.0 s. Backup Lamby is the matted bst-prop-backuplambysit, the blanket the matted bst-prop-blanket; the lamb sits beside the ally's feet while Snuggle Tuck lasts."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'])
