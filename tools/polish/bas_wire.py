#!/usr/bin/env python3
"""tools/polish/bas_wire.py (rosekf11, card c-rosekf11, 2026-12-11): wire Rose's Backup-Lamby Bait & Switch, turn 1 (bas, live id backup_lamby_bait_and_switch, Prankster Skill 4, 7.0 s) onto Tom's keyframes
(baked by tools/clip-bake/bas_bake.py), free. Rewrites turn 1 of data/moves/move-backup-lamby-bait-and-switch.json as an assembly; `assembly.later` (turn 2, the leap-out) is left exactly as it is.
Schedule (rose-keyframe-brief-silly.md, 12-11), move seconds, all at home (she stays where she stands, Backup Lamby flies to the monsters):
  0.00 to 0.50 b1     standing to A (video 0.833 s at 1.67x), the lamb pulled from behind her back into both arms
  0.50 to 2.10 holda  A held, mouth swap on "Shh, stay put, Lamby!" from 0.5 s for 1.4 s, ends closed
  2.10 to 2.50 b2     A to B (0.792 s at 1.98x); the lamb leaves her hands at picture 12 (2.35 s), erased from those pictures
  2.50 to 3.00 holdB  B held, arms out, empty          3.00 to 3.50 b3  B to C, the squat with a finger at her lips
  3.50 to 5.60 holdC  C held ("SHHHH..." 3.6 to 4.8 s, the puff at 4.8 s, see-through from 5.0 s)      5.60 to 6.20 b4  C back to standing     6.20 to 7.00 stand held
The game draws Backup Lamby (rose/backuplamby; the placeholder picture until bst-prop-backuplambysit lands): it flies from her hands 2.35 to 3.0 s and sits in front of the monster from 3.0 s (a soft thud) until the
hiding status ends (the lasting entry); the game draws the lettering, the puff and the stealth (step `ghost`)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-backup-lamby-bait-and-switch.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']; A = L['assembly']; old = L['stage'] if 'lasting' in L['stage'] else A['stage']
def part(i, clip, secs, clipms, pad=0, **kw):
    q = {'id': i, 'clip': clip, 'budget': secs, 'at': 'home', 'pad': pad}
    if 'lipsync' not in kw: q['speed'] = round(clipms / (secs * 1000), 4)
    q.update(kw); return q
parts = [part('b1', 'rose_bas_b1', 0.5, 833, first='hero', marks={'start': {'f': 0}}, action='Standing to A: she unclasps her hands and pulls the white plush lamb from behind her back into both arms, looking down at it (bridge bas1, pictures 0 to 19).'),
         part('holda', 'rose_bas_holda', 1.6, 83, lipsync={'line': 'rose|Shh, stay put, Lamby!', 'sec': 1.4, 'hold': 1.6, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.0, 0.3], [0.4, 0.65], [0.75, 1.0], [1.1, 1.35]]},
              action='Held on A: the lamb in both arms, she says "Shh, stay put, Lamby!" on the A / Aopen mouth swap, ending closed.'),
         part('b2', 'rose_bas_b2', 0.4, 792, action='A to B: she swings the lamb out and lets go (bridge bas2, pictures 0 to 18); the lamb leaves her hands at picture 12 and is erased from those pictures, the game flies it.'),
         part('holdb', 'rose_bas_holdb', 0.5, 542, action='Held on B: both arms out, empty, watching the lamb land.'),
         part('b3', 'rose_bas_b3', 0.5, 542, action='B to C: she drops into a squat and puts a finger to her lips (bridge bas3, pictures 0 to 12).'),
         part('holdc', 'rose_bas_holdc', 2.1, 542, action='Held on C: the squat, a finger at her lips, while the game draws SHHHH..., the puff and the stealth.'),
         part('b4', 'rose_bas_b4', 0.6, 542, action='C back to standing (bridge bas4, pictures 0 to 12).'),
         part('stand', 'rose_bas_stand', 0.55, 542, pad=0.25, action='Standing held to the end of the move (bridge bas4, picture 12 held, 13 copies).')]
A['assembling'] = False; A['budget'] = 7.0; A['parts'] = parts
A['timing'] = {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [3.02]}
puff = A['later']['stage']['objects']['cathy/puff']
A['stage'] = {'objects': dict(old['objects'], **{'cathy/puff': puff}),
 'steps': [
  {'at': 0.5, 'do': 'say', 'kind': 'bait_lob'},
  {'at': 2.42, 'do': 'sfx', 'sfx': 'whoosh'},
  {'id': 'toss', 'at': 2.42, 'do': 'fly', 'asset': 'rose/backuplamby', 'from': 'hand', 'to': 'foes_floor', 'dx': 22, 'sit': True, 'dur': 0.6, 'arc': 40, 'spin': 0.15},
  {'id': 'land', 'at': 3.02, 'do': 'sfx', 'sfx': 'thud'},
  {'at': 3.6, 'do': 'words', 'text': 'SHHHH...', 'style': 'story', 'where': 'over:self', 'dy': 4, 'size': 1, 'color': '#ffe9b0', 'hold': 1.2},
  {'at': 4.8, 'do': 'pop', 'asset': 'cathy/puff', 'on': 'self', 'hold': 0.5, 'fade': 0.3, 'scale': 0.5},
  {'at': 4.8, 'do': 'sfx', 'sfx': 'pickup'},
  {'at': 3.02, 'do': 'pop', 'asset': 'rose/backuplamby', 'on': 'foes_floor', 'dx': 22, 'sit': True, 'hold': 60, 'fade': 0.3, 'while_ghost': True},
  {'at': 5.0, 'do': 'ghost', 'a': 0.38, 'in': 0.3, 'dur': 2.5}]}
A['stage']['objects']['rose/backuplamby'] = dict(A['stage']['objects']['rose/backuplamby'], size={'h': 0.3})
L['stage'] = {'steps': []}
L['body'] = {'clip': 'rose_bas_b3', 'motion': 'cast', 'hand': [24, 41]}
L['timing'] = {'budget': 7.0, 'noHit': True, 'contact': {'step': 'land'}, 'impactMs': 3020, 'hitStop': 0}
d['rev'] += 1
d['log'] = [x for x in d['log'] if not x['what'].startswith('rosekf')]
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T20:00:00Z', 'by': 'claude', 'what': "rosekf11 (Tom 12-11 10:32): Backup-Lamby Bait & Switch turn 1 on Tom's keyframes: bridge 1 (the lamb from behind her back), the line on the A / Aopen mouth swap 0.5 to 2.1 s, bridge 2 with the lamb let go at 2.35 s (the game flies it and seats it at 3.0 s), bridge 3 to the squat, SHHHH... 3.6 to 4.8 s, the puff at 4.8 s, see-through from 5.0 s, bridge 4 back to standing; 7.0 s. Turn 2 untouched. The lamb picture is the placeholder rose-backuplamby until bst-prop-backuplambysit lands."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'])
