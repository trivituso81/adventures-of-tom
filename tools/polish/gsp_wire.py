#!/usr/bin/env python3
"""tools/polish/gsp_wire.py (gspkf4, card c-gspkf4, 2026-12-11): wire Grace's Good-Scrunchie Pirouette (gsp, live id good_scrunchie_pirouette, Stage Performer Skill 4, 7.0 s, no prop of its own: the
scrunchie is in the video) onto Tom's three keyframe bridges (baked by tools/clip-bake/gsp_bake.py), free. Writes data/moves/move-good-scrunchie-pirouette.json, then run `python3 -I tools/movebench/bundle.py`.
Tom 12-11 12:34: keep all 33 pictures of the spin and all 35 of the return. Grace stays at home (approach stay), no hit (a self buff), so timing.noHit and the contact step is the turn icon jumping forward.
  0.00 to 0.60  intro  standing to A: the far hand brings the lavender scrunchie up from behind her back (bridge 1, 14 pictures, 583 ms at 0.9722x)
  0.60 to 1.75  holda  A held on two stills (mouth closed, open): "My good scrunchie." from 0.7 s for 1.1 s, ending closed
  1.75 to 2.90  turn   A to B: one full pirouette, the arms open to shoulder height (bridge 2, all 33 pictures, 1375 ms at 1.1957x; Tom's 1.9 s start is 0.15 s earlier so the spin plays near 1.2x and not 1.375x)
  2.90 to 5.60  holdb  B held on two stills: "Never fails." from 3.4 s for 0.9 s, ending closed
  5.60 to 7.00  lower  B to standing: the scrunchie goes behind her back, the arms come down (bridge 3, all 35 pictures, 1458 ms at 1.0417x)
Game-drawn: the golden Poise shimmer round her 2.9 to 5.4 s (a soft gold glow and painted heal-cleanse sparkles tinted gold), the Poise arrow lands at 2.95 s, and at 5.4 s the turn icon jumps
forward on the turn bar (the rules' pull of 30, shown by a status step with pull:true instead of after the move). The two lines are in data/lines.js and read by the computer voice: no recording."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-good-scrunchie-pirouette.json')
GOLD = '#ffd45a'
L1, L2 = 'grace|My good scrunchie.', 'grace|Never fails.'
MS = {'intro': 583, 'turn': 1375, 'lower': 1458}   # baked clip lengths, ms
sp = lambda k, sec: round(MS[k] / (sec * 1000), 4)
parts = [
 {'id': 'intro', 'clip': 'grace_gsp_intro', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': sp('intro', .6), 'action': 'Standing to A: the far hand rises from behind her back holding the fluffy lavender scrunchie up to chest height, her eyes on it (bridge 1, all 14 pictures).'},
 {'id': 'holda', 'clip': 'grace_gsp_holda', 'budget': 1.15, 'at': 'home', 'pad': 0,
  'lipsync': {'line': L1, 'sec': 1.1, 'hold': 1.15, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.1, 0.24], [0.3, 0.52], [0.58, 0.8], [0.86, 1.1]]},
  'action': 'A held: My good scrunchie. from 0.7 s on the gsp-A / gsp-Aopen mouth swap, four mouth windows, ending closed (the last picture of bridge 1 and its open-mouth copy).'},
 {'id': 'turn', 'clip': 'grace_gsp_turn', 'budget': 1.15, 'at': 'home', 'pad': 0, 'speed': sp('turn', 1.15), 'action': 'A to B: she rises onto one foot and spins one full turn in place, the arms open to shoulder height as the feet come together (bridge 2, all 33 pictures).'},
 {'id': 'holdb', 'clip': 'grace_gsp_holdb', 'budget': 2.7, 'at': 'home', 'pad': 0,
  'lipsync': {'line': L2, 'sec': 0.9, 'hold': 2.7, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.5, 0.62], [0.68, 0.86], [0.98, 1.36]]},
  'action': 'B held, chin up, proud smile: Never fails. from 3.4 s on the gsp-B / gsp-Bopen mouth swap, ending closed, while the golden Poise shimmer plays round her.'},
 {'id': 'lower', 'clip': 'grace_gsp_lower', 'budget': 1.4, 'at': 'home', 'pad': 0, 'speed': sp('lower', 1.4), 'action': 'B to standing: the far hand goes behind her back with the scrunchie and both arms come down to her sides (bridge 3, all 35 pictures).'},
]
steps = [
 {'at': 0.5, 'do': 'sfx', 'sfx': 'select'},
 {'at': 0.7, 'do': 'say', 'kind': 'good_scrunchie_mine'},
 {'at': 1.8, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 2.9, 'do': 'sfx', 'sfx': 'ding'},
 {'id': 'poise', 'at': 2.95, 'do': 'status'},
 {'at': 2.9, 'do': 'glow', 'on': 'self', 'color': GOLD, 'dur': 2.5, 'under': True, 'alpha': 0.55},
 {'at': 2.9, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'self', 'h': 1.25, 'dur': 1.3, 'tint': GOLD, 'alpha': 0.6},
 {'at': 4.0, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'self', 'h': 1.25, 'dur': 1.3, 'tint': GOLD, 'alpha': 0.5},
 {'at': 3.4, 'do': 'say', 'kind': 'good_scrunchie_never'},
 {'id': 'jump', 'at': 5.4, 'do': 'status', 'pull': True},   # gspkf4: the turn icon jumps forward here (engine: a status step with pull shows the end group's pull beat now)
]
live = {'timing': {'noHit': True, 'contact': {'step': 'poise'}, 'budget': 7.0}, 'effects': [],
 'assembly': {'assembling': False, 'budget': 7.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False},
              'stage': {'anchors': {}, 'objects': {}, 'steps': steps}}, 'stage': {'steps': []}}
old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
if old and old['log'] and old['log'][-1]['what'].startswith('gspkf4:'): old['log'] = old['log'][:-1]; old['rev'] -= 1   # a rerun in the same build replaces its own entry
rev = (old['rev'] + 1) if old else 1
d = {'v': 1, 'id': 'move:good_scrunchie_pirouette', 'rev': rev, 'live': live, 'draft': None, 'finished': None,
 'log': (old['log'] if old else []) + [{'rev': rev, 'at': '2026-12-11T21:00:00Z', 'by': 'claude', 'what': "gspkf4: Good-Scrunchie Pirouette on Tom's keyframe bridges gsp1 to gsp3 (t1) and the stills gsp-A / gsp-Aopen / gsp-B / gsp-Bopen (five parts, 7.0 s: intro 0.0 to 0.6, A held with the line from 0.7, the full 33-picture spin 1.75 to 2.9, B held with Never fails from 3.4, lower 5.6 to 7.0); the golden Poise shimmer 2.9 to 5.4, the turn icon jumps forward at 5.4 s. The two lines are read by the computer voice, no recording."}]}
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', rev, 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
