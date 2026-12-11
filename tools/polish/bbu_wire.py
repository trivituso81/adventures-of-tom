#!/usr/bin/env python3
"""tools/polish/bbu_wire.py (gracekf1aa, card c-gracekf1): wire Grace's Mystery Blind-Box Unbox (bbu, live id mystery_blind_box_unbox, Squishy Collector Skill 4, 7.0 s)
onto Tom's own keyframe bridges (bbu1 to bbu3, baked by tools/clip-bake/bbu_bake.py), free.
Writes data/moves/move-mystery-blind-box-unbox.json (a new file), then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Timeline (Tom's brief, claude/studio/grace-keyframe-brief.md "Mystery Blind-Box Unbox"; Tom 12-10 21:14 and 21:31):
  0.0 to 0.6  lift   standing to A: the blind box comes up beside her cheek and the far hand waves (13 pictures, 542 ms, played at 0.903x)
  0.6 to 2.0  talk   A held on the bbu-A / bbu-Aopen mouth swap; "Hi guys! Unboxing time!" from 0.7 s for 1.3 s (the mouth opens from 0.1 s into this part)
  2.0 to 2.4  rip    A to the open box: the box comes to her chest and the top is torn open (10 pictures, 417 ms, 1.042x); the flaps are fully open on the next picture, at 2.4 s
  2.4 to 2.65 open  the flaps fully open at 2.4 s (the burst) and the settle (6 pictures, 250 ms); 2.65 to 5.6 hold  B held on one picture while the cards fly and land
  5.6 to 7.0  lower  B to standing: the box goes down behind her hip and the arms come down empty (29 pictures, 1208 ms, 0.863x)
Stage: at 2.4 s a fan of nine holo cards (grace/bbu_holocard, Tom's bbu-prop-holocard.png) spins out of the box opening (anchor boxopen, measured on the rip's last picture)
over the monster row and lands from 2.9 s (the hit: clobber-impact, the monsters squash, damage and the row status show then); one golden card (the same picture, tinted gold)
flips on its way to the family member who gets the Pep (anchor lowest_pep, the member the Pep beat names) and lands with a glow as the +1 Pep shows.
Nothing is drawn in code but the game's own steps; no family move uses rings, puffs or pixel words (polish loop)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-mystery-blind-box-unbox.json')
LINE = 'grace|Hi guys! Unboxing time!'
LIFT, RIP, OPEN, LOW = 542, 417, 250, 1208     # baked clip lengths in ms (grace_bbu_lift 13, grace_bbu_rip 10, grace_bbu_open 6, grace_bbu_lower 29 pictures at 24 a second)
parts = [
 {'id': 'lift', 'clip': 'grace_bbu_lift', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(LIFT / 600, 4), 'action': 'Standing to A: the lilac blind box comes up beside her cheek in the bangle hand and the far hand waves at shoulder height (bridge bbu1, pictures 0 to 12 of 22).'},
 {'id': 'talk', 'clip': 'grace_bbu_held', 'budget': 1.4, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.3, 'hold': 1.4, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.12, 0.34], [0.4, 0.62], [0.78, 1.0], [1.05, 1.36]]},
  'action': 'A held, big smile, waving: Hi guys! Unboxing time! on the bbu-A / bbu-Aopen mouth swap from 0.7 s for 1.3 s, ending closed.'},
 {'id': 'rip', 'clip': 'grace_bbu_rip', 'budget': 0.4, 'at': 'home', 'pad': 0, 'speed': round(RIP / 400, 4), 'action': 'A to the open box: both hands bring the box to her chest and tear its top open toward the monsters (bridge bbu2, pictures 0 to 5 and 12 to 15).'},
 {'id': 'open', 'clip': 'grace_bbu_open', 'budget': 0.25, 'at': 'home', 'pad': 0, 'speed': 1, 'action': 'Flaps fully open at the burst (2.4 s) and she settles on B, thrilled (bridge bbu2, pictures 16 to 21).'},
 {'id': 'hold', 'clip': 'grace_bbu_hold', 'budget': 2.95, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 0.1, 'hold': 2.95, 'toggle': 0.5, 'skip': 0},
  'action': 'B held, thrilled, box open, while the cards fly and land (bridge bbu2, picture 21 held, no video).'},
 {'id': 'lower', 'clip': 'grace_bbu_lower', 'budget': 1.4, 'at': 'home', 'pad': 0, 'speed': round(LOW / 1400, 4), 'action': 'B to standing: the box goes down behind her hip and the arms come down empty (bridge bbu3, pictures 0 to 28).'},
]
CARD = 'grace/bbu_holocard'
steps = [
 {'at': 0.12, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 0.7, 'do': 'say', 'kind': 'mystery_blind_box_unbox'},
 {'at': 2.2, 'do': 'sfx', 'sfx': 'bump'},
 {'at': 2.4, 'do': 'sfx', 'sfx': 'whoosh'},
]
# the fan: nine cards leave the box opening at 2.4 s and spread over the monster row (dx and dy are pixels off the front of the row); each spins on its way
FAN = [(0, -70, 70, 3, 0.52), (30, -45, 50, 2, 0.54), (60, -20, 30, -2, 0.56), (90, 0, 10, 3, 0.58), (40, 15, 0, -3, 0.5), (110, 30, 0, 2, 0.6), (10, -55, 55, -2, 0.52), (70, 5, 20, 3, 0.56), (20, -35, 40, -3, 0.54)]
for i, (dx, dy, arc, spin, dur) in enumerate(FAN):
    steps.append({'id': 'card%d' % (i + 1), 'at': round(2.4 + 0.04 * i, 2), 'do': 'fly', 'asset': CARD, 'from': 'boxopen', 'to': 'foes_body', 'dx': dx, 'dy': dy, 'arc': arc, 'spin': spin, 'dur': dur, 'scale': 1.0})
steps += [
 {'id': 'gold', 'at': 2.45, 'do': 'fly', 'asset': CARD, 'from': 'boxopen', 'to': 'lowest_pep', 'arc': 80, 'turns': 6, 'dur': 0.5, 'tint': '#ffd23f', 'scale': 1.6},
 {'id': 'hit', 'at': 2.9, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'target', 'h': 1.5, 'dur': 0.5, 'dy': 16},
 {'at': 2.9, 'do': 'sfx', 'sfx': 'bump'},
 {'at': 2.9, 'do': 'foe', 'react': 'squash', 'sy': 0.86, 'sx': 1.06, 'dy': 4, 'dur': 0.35},
 {'at': 2.9, 'do': 'punch', 'zoom': 1.12, 'on': 'target', 'in': 0.06, 'hold': 0.14, 'out': 0.3},
 {'at': 2.95, 'do': 'glow', 'on': 'lowest_pep'},
 {'at': 2.95, 'do': 'pop', 'asset': CARD, 'on': 'lowest_pep', 'dy': 34, 'hold': 0.6, 'tint': '#ffd23f', 'scale': 1.6},
 {'at': 2.95, 'do': 'sfx', 'sfx': 'boing'},
]
objects = {CARD: {'name': "Grace's shiny holographic trading card", 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.5, 'ar': 0.7}, 'entry': 'stage-grace-bbu_holocard',
                  'words': "Tom's bbu-prop-holocard.png: one shiny holographic trading card with rainbow foil and an original sparkly star design"}}
L = {'body': {'clip': 'grace_bbu_rip', 'motion': 'cast'}, 'effects': []}
L['assembly'] = {'assembling': False, 'budget': 7.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [2.9]},
  'stage': {'anchors': {'boxopen': [20.7, 53.6]}, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 7.0, 'contact': {'step': 'hit'}, 'impactMs': 2900, 'hitStop': 3}
L['stage'] = {'steps': []}   # the engine plays an assembly only for a move with a stage (msStageRow0)
if os.path.exists(p): d = json.load(open(p, encoding='utf-8')); d['live'] = L; d['rev'] = d.get('rev', 1) + 1
else: d = {'v': 1, 'id': 'move:mystery_blind_box_unbox', 'rev': 1, 'live': L, 'draft': None, 'finished': None, 'log': []}
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T05:50:00Z', 'by': 'claude', 'what': "gracekf1aa: Mystery Blind-Box Unbox on Tom's keyframe bridges bbu1 to bbu3 (five parts, 7.0 s: lift, talk, rip, open, lower), the fan of nine holo cards at 2.4 s, the golden card flipping to the member who gets the Pep"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] for x in parts), 3), 's')
