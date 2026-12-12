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
 {'id': 'hold', 'clip': 'grace_bbu_hold', 'budget': 2.35, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 0.1, 'hold': 2.35, 'toggle': 0.1, 'skip': 0},
  'action': 'B held, thrilled, box open, while the cards fly and land (bridge bbu2, picture 21 held, no video).'},
 {'id': 'lower', 'clip': 'grace_bbu_lower', 'budget': 1.4, 'at': 'home', 'pad': 0, 'speed': round(LOW / 1400, 4), 'action': 'B to standing: the box goes down behind her hip and the arms come down empty (bridge bbu3, pictures 0 to 28).'},
 {'id': 'settle', 'clip': 'grace_bbu_settle', 'budget': 0.6, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 0.1, 'hold': 0.6, 'toggle': 0.1, 'skip': 0},
  'action': 'Standing, hands empty, on her idle pose until the move ends (bridge bbu3, picture 28 held, no video).'},
]
CARD = 'grace/bbu_holocard'
steps = [
 {'at': 0.12, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 0.7, 'do': 'say', 'kind': 'mystery_blind_box_unbox'},
 {'at': 2.2, 'do': 'sfx', 'sfx': 'bump'},
 {'at': 2.4, 'do': 'sfx', 'sfx': 'whoosh'},
]
# bbu2 (Tom 12-10 22:12): nine small cards in two volleys, card i aimed at live monster i (wrapping), each bursting into rainbow sparkles where it lands;
# volley A (5 cards) leaves at 2.4 s and lands 2.92 to 3.16 s, volley B (4 cards) leaves at 2.9 s and lands 3.45 to 3.6 s; (dx, dy, arc, spin, dur) in pixels off the monster's middle
VA = [(-6, -16, 60, 3, 0.52), (8, 14, 40, -2, 0.52), (-10, 4, 30, 2, 0.52), (10, -8, 50, -3, 0.52), (0, 18, 20, 3, 0.52)]
VB = [(6, -14, 45, -2, 0.55), (-8, 10, 25, 3, 0.55), (10, 2, 35, -3, 0.55), (-4, -4, 55, 2, 0.55)]
TINTS = ['#ff7ad9', '#6fe0ff', '#ffe36b', '#9d8bff', '#7dffb0']
n = 0
for vol, t0, gap in ((VA, 2.4, 0.06), (VB, 2.9, 0.05)):
    for j, (dx, dy, arc, spin, dur) in enumerate(vol):
        at = round(t0 + gap * j, 2); land = round(at + dur, 2)
        steps.append({'id': 'card%d' % (n + 1), 'at': at, 'do': 'fly', 'asset': CARD, 'from': 'boxopen', 'to': 'foe_%d' % n, 'dx': dx, 'dy': dy, 'arc': arc, 'spin': spin, 'dur': dur, 'scale': 1.0})
        steps.append({'at': land, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'foe_%d' % n, 'dx': dx, 'dy': dy, 'h': 0.4, 'dur': 0.3, 'tint': TINTS[n % 5]})
        n += 1
steps += [
 {'id': 'gold', 'at': 2.7, 'do': 'fly', 'asset': CARD, 'from': 'boxopen', 'to': 'lowest_pep', 'arc': 90, 'turns': 6, 'dur': 0.75, 'tint': '#ffd23f', 'scale': 1.36},
 {'at': 2.92, 'do': 'sfx', 'sfx': 'bump'},
 {'id': 'hit', 'at': 3.0, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'target', 'h': 1.2, 'dur': 0.45, 'dy': 16},
 {'at': 3.0, 'do': 'foe', 'react': 'squash', 'sy': 0.88, 'sx': 1.05, 'dy': 4, 'dur': 0.3},
 {'at': 3.0, 'do': 'shake', 'amp': 3, 'dur': 0.18},
 {'at': 3.0, 'do': 'punch', 'zoom': 1.06, 'on': 'target', 'in': 0.05, 'hold': 0.08, 'out': 0.25},
 {'at': 3.5, 'do': 'sfx', 'sfx': 'bump'},
 {'at': 3.5, 'do': 'foe', 'react': 'squash', 'sy': 0.9, 'sx': 1.04, 'dy': 3, 'dur': 0.3},
 {'at': 3.5, 'do': 'shake', 'amp': 3, 'dur': 0.18},
 {'at': 3.45, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'lowest_pep', 'h': 0.7, 'dur': 0.4, 'tint': '#ffd23f'},
 {'at': 3.45, 'do': 'glow', 'on': 'lowest_pep', 'dur': 1.15},
 {'at': 3.45, 'do': 'sfx', 'sfx': 'boing'},
]
objects = {CARD: {'name': "Grace's shiny holographic trading card", 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.22, 'ar': 0.7}, 'entry': 'stage-grace-bbu_holocard',
                  'words': "Tom's bbu-prop-holocard.png: one shiny holographic trading card with rainbow foil and an original sparkly star design"}}
L = {'body': {'clip': 'grace_bbu_rip', 'motion': 'cast'}, 'effects': []}
L['assembly'] = {'assembling': False, 'budget': 7.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [3.0]},
  'stage': {'anchors': {'boxopen': [20.7, 53.6]}, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 7.0, 'contact': {'step': 'hit'}, 'impactMs': 3000, 'hitStop': 3}
L['stage'] = {'steps': []}   # the engine plays an assembly only for a move with a stage (msStageRow0)
if os.path.exists(p): d = json.load(open(p, encoding='utf-8')); d['live'] = L; d['rev'] = d.get('rev', 1) + 1
else: d = {'v': 1, 'id': 'move:mystery_blind_box_unbox', 'rev': 1, 'live': L, 'draft': None, 'finished': None, 'log': []}
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T05:50:00Z', 'by': 'claude', 'what': "gracekf1aa: Mystery Blind-Box Unbox on Tom's keyframe bridges bbu1 to bbu3 (five parts, 7.0 s: lift, talk, rip, open, lower), the fan of nine holo cards at 2.4 s, the golden card flipping to the member who gets the Pep"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] for x in parts), 3), 's')
