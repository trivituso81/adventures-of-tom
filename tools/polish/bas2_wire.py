#!/usr/bin/env python3
"""tools/polish/bas2_wire.py (bas2kf4, card c-bas2kf4, 2026-12-11): wire Rose's Backup-Lamby Bait & Switch, turn 2 (the leap-out, `assembly.later` of backup_lamby_bait_and_switch, 7.0 s) onto Tom's keyframes
bas-C, bas-D, bas-Dopen, bas-E (baked by tools/clip-bake/bas2_bake.py; turn 1's bas-C hold, C-to-standing bridge played backward and the run video are reused). Free. Turn 1 is left exactly as it is.
Schedule (move seconds):
  0.00 to 0.50 b4r     standing to C (turn 1's bridge bas4 played backward: free), she is see-through (ghost, hard, ends at 1.5 s)
  0.50 to 1.30 slide   the game slides her, on picture C, from home to the monster, behind Backup Lamby (he sits in front of the monster)
  1.30 to 1.50 holdc   C held        1.50 puff (turn 1's kept puff) clears the see-through
  1.50 to 1.90 b5      C to D (up on her toes, claws beside her face)
  1.90 to 3.20 holdd   D and Dopen: the mouth swap on BOOOOO! 2.0 to 3.0 s; the hit and the monster's jump at 2.0 s; the lettering beside the monster 2.0 to 3.2 s
  3.20 to 3.60 b6      D to E (flat feet, hands over her mouth)
  3.60 to 4.50 holde   E held with a small vertical giggle jiggle; Backup Lamby sits beside her until 4.5 s
  4.50 to 5.00 b7      E to standing      4.50 to 6.00 Backup Lamby flies up over the gap between Tom and Deedee (to 5.25), drops behind Rose (to 5.75) and tucks out (to 6.0), under the people
  5.00 to 5.65 a brisk hop-slide home on the standing picture (no run video: it is the pink-hoodie outfit)      5.65 to 7.00 stand2 standing"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-backup-lamby-bait-and-switch.json')
d = json.load(open(p, encoding='utf-8')); A = d['live']['assembly']; Lt = A['later']
def part(i, clip, secs, clipms=None, at='home', pad=0, **kw):
    q = {'id': i, 'clip': clip, 'budget': secs, 'at': at, 'pad': pad}
    if clipms and 'lipsync' not in kw: q['speed'] = round(clipms / (secs * 1000), 4)
    q.update(kw); return q
parts = [part('b4r', 'rose_bas_b4', 0.5, 542, reverse=True, first='hero', action='Standing to C: turn 1\'s bridge bas4 (C back to standing) played backward, free; she is see-through.'),
         part('holdc', 'rose_bas_holdc', 0.2, 542, at='target', action='C held: the game has slid her to the monster on this picture (0.5 to 1.3 s), behind Backup Lamby.'),
         part('b5', 'rose_bas_b5', 0.4, 875, at='target', action='C to D (bridge bas5, pictures 0 to 20): she springs up onto her toes, claws beside her face.'),
         part('holdd', 'rose_bas_holdd', 1.3, at='target', lipsync={'line': 'rose|BOOOOO!', 'sec': 1.0, 'hold': 1.3, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.1, 0.4], [0.5, 0.8], [0.9, 1.1]]},
              action='Held on D / Dopen: the mouth swap on BOOOOO! 2.0 to 3.0 s, ending closed.'),
         part('b6', 'rose_bas_b6', 0.4, 792, at='target', action='D to E (bridge bas6, pictures 0 to 18): flat feet, eyes shut, both hands over her mouth.'),
         part('holde', 'rose_bas_holde', 0.9, 542, at='target', action='Held on E: giggling behind her hands (the game jiggles her a few pixels).'),
         part('b7', 'rose_bas_b7', 0.5, 917, at='target', pad=0, action='E to standing (bridge bas7, pictures 0 to 21): hands clasped at her waist.'),
         part('stand2', 'rose_bas_stand2', 1.35, 542, action='Standing held to the end of the move (bridge bas7, last picture held, 13 copies).')]
puff = Lt['stage']['objects']['cathy/puff']; lamb = A['stage']['objects']['rose/backuplamby']
steps = [
  {'at': 0, 'do': 'ghost', 'a': 0.45, 'in': 0.05, 'dur': 1.5, 'hard': True},
  {'at': 0, 'do': 'pop', 'asset': 'rose/backuplamby', 'on': 'foes_floor', 'dx': 22, 'sit': True, 'hold': 4.5, 'fade': 0.1},
  {'at': 1.5, 'do': 'pop', 'asset': 'cathy/puff', 'on': 'stand_feet', 'hold': 0.6, 'fade': 0.3, 'scale': 0.8},
  {'at': 1.5, 'do': 'sfx', 'sfx': 'pickup'},
  {'at': 2.0, 'do': 'say', 'kind': 'bait_boo'},
  {'at': 2.0, 'do': 'freeze', 'ms': 80, 'for_hit': 1},
  {'at': 2.0, 'do': 'sfx', 'sfx': 'thud'},
  {'at': 2.0, 'do': 'shake', 'amp': 5, 'dur': 0.25, 'curve': 'jolt'},
  {'at': 2.0, 'do': 'punch', 'on': 'target', 'zoom': 1.12, 'in': 0.05, 'hold': 0.1, 'out': 0.2},
  {'at': 2.0, 'do': 'foe', 'react': 'knock', 'px': 18, 'for_hit': 1},
  {'at': 2.0, 'do': 'words', 'text': 'BOOOOO!', 'style': 'story', 'where': 'foes_front', 'dx': 0, 'dy': -26, 'size': 2, 'color': '#fff1cb', 'hold': 1.2},
  {'at': 4.5, 'do': 'fly', 'asset': 'rose/backuplamby', 'from': 'foes_floor', 'to': 'self', 'dx': 18, 'dy': -200, 'dur': 0.75, 'arc': 40, 'spin': 0.15, 'under': True},
  {'at': 5.25, 'do': 'fly', 'asset': 'rose/backuplamby', 'from': 'self', 'fdx': 18, 'fdy': -200, 'to': 'self', 'dx': 18, 'dy': -30, 'dur': 0.5, 'arc': 0, 'under': True},
  {'at': 5.75, 'do': 'pop', 'asset': 'rose/backuplamby', 'on': 'self', 'dx': 18, 'dy': -30, 'hold': 0.25, 'fade': 0.2, 'under': True},
]
for k in range(6):   # the giggle: eight small hops of her own picture while she is hunched behind her hands, 3.6 to 4.8 s
    steps.append({'at': round(3.7 + 0.15 * k, 2), 'do': 'hop', 'on': 'self', 'px': 4, 'dur': 0.12})
for k, at in enumerate((5.0, 5.3)): steps.append({'at': at, 'do': 'hop', 'on': 'self', 'px': 10, 'dur': 0.25})   # the brisk playful hop-slide home, two hops while she glides 5.4 to 5.9 s
Lt['assembling'] = False; Lt['budget'] = 7.0; Lt['parts'] = parts
Lt['timing'] = {'approach': 'slide', 'approachSec': 0.8, 'returnSec': 0.65, 'standoff': 48, 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [2.0]}
Lt['stage'] = {'objects': {'rose/backuplamby': lamb, 'cathy/puff': puff}, 'steps': steps}
d['rev'] += 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T22:00:00Z', 'by': 'claude', 'what': "bas2kf4 + bas2fix1 (Tom 12-11 18:20 and 18:56): Backup-Lamby Bait & Switch turn 2 on Tom's keyframes: turn 1's bridge bas4 played backward to C, she slides behind Backup Lamby, puff at 1.5 s, bridge C to D, D / Dopen hold with BOOOOO! 2.0 to 3.0 s and the hit at 2.0 s, bridge D to E, E giggle with Backup Lamby arcing home 3.6 to 4.4 s, bridge E to standing, hop-slide home on the standing picture 5.4 to 5.9 s (no run video), see-through 0.45 stays to 1.5 s, she stops clear of the monster's paddle (standoff 48), Backup Lamby arcs home high, puff 0.6 s, camera punch and shake on the 2.0 s hit, standing to 7.0 s. BOOOOO! is storybook lettering beside the monster 2.0 to 3.2 s, no sound rings (E12)."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('turn 2 wired, rev', d['rev'])
