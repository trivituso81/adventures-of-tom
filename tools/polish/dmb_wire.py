#!/usr/bin/env python3
"""tools/polish/dmb_wire.py (deedeekf1f, card c-deedeekf1, 2026-12-11): wire Deedee's Registered Nut Skill 1, Deedee Makes It Better (deedee_makes_it_better, 5.0 s, an ally move: a standard heal, a cleanse and
the All Better status when something was cleansed; the rules are in data/b3-kit-deedee.js) onto Tom's keyframes (baked by tools/clip-bake/dmb_bake.py), free. Writes data/moves/move-deedee-makes-it-better.json (rev + 1),
then run `python3 -I tools/movebench/bundle.py` and `node tools/guidegen/build_map.js`.
Tom's schedule (12-11 19:04), move seconds, all at home (she stays where she stands):
  0.00 to 0.50 b1     standing to A (0.667 s at 1.33x)
  0.50 to 2.70 helda  A held, the A / Aopen mouth swap for the existing line "Registered nut, reporting. Let me see that." (deedee.registered_nut, baked, no new voice), 2.6 to 2.7 closed
  2.70 to 3.05 b2a    A to the middle keyframe M, the palm kiss (0.500 s at 1.43x)
  3.05 to 3.35 b2b    M to B, palm up under the chin (0.458 s at 1.53x)
  3.35 to 4.40 heldb  B held, empty hand, watching the bandage fly
  4.40 to 5.00 b3     B to standing (0.625 s at 1.04x)
The game draws the bandage (deedee/dmb_bandage, Tom's dmb-prop-bandage, matted) from the palm at 3.35 s in a high arc over the party and lands it small on the ally's shoulder at 4.2 s, where it stays 0.6 s with the
heal glow and the cleanse; the All Better badge is the rules' own status pop (the `status` step holds it to the landing)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-deedee-makes-it-better.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
LINE = 'deedee|Registered nut, reporting. Let me see that.'
def part(i, clip, secs, clipms, **kw):
    q = {'id': i, 'clip': clip, 'budget': secs, 'at': 'home', 'pad': 0}
    if 'lipsync' not in kw: q['speed'] = round(clipms / (secs * 1000), 4)
    q.update(kw); return q
parts = [part('b1', 'deedee_dmb_b1', 0.5, 667, first='hero', marks={'start': {'f': 0}}, action='Standing to A: she steps up with a bright nurse smile, one hand to her hip (bridge dmb1, pictures 0 to 15).'),
         part('helda', 'deedee_dmb_helda', 2.2, 83, lipsync={'line': LINE, 'sec': 2.2, 'hold': 2.2, 'toggle': 0.1, 'skip': 0.3, 'trim': True, 'windows': [[0.0, 0.15], [0.25, 0.45], [0.55, 1.0], [1.3, 1.6], [1.75, 2.1]]},
              action='Held on A: the line "Registered nut, reporting. Let me see that." with the A / Aopen mouth swap, ending closed at 2.7 s.'),
         part('b2a', 'deedee_dmb_b2a', 0.35, 500, action='A to M: the near hand lifts to just beneath puckered lips, eyes wide open, nothing over the nose or mouth (bridge dmb2a, pictures 0 to 11).'),
         part('b2b', 'deedee_dmb_b2b', 0.3, 458, action='M to B: the hand lowers to a flat palm up under her chin, fingers forward (bridge dmb2b, pictures 0 to 10); the game draws the bandage from the palm from 3.35 s.'),
         part('heldb', 'deedee_dmb_heldb', 1.05, 2000, action='Held on B: palm up, empty, watching the bandage go.'),
         part('b3', 'deedee_dmb_b3', 0.6, 625, action='B to standing (bridge dmb3, pictures 0 to 14).')]
A = L.setdefault('assembly', {}); A['assembling'] = False; A['budget'] = 5.0; A['parts'] = parts
A['timing'] = {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [4.2]}
A['stage'] = {'anchors': {'palm': [1.3, 60.0]},
 'objects': {'deedee/dmb_bandage': {'name': 'Bandage', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.2, 'ar': 0.284}, 'entry': 'stage-deedee-dmb_bandage',
                                    'words': "Tom's dmb-prop-bandage.png: a pink polka-dot adhesive bandage, long side up, white pad in the middle, Bria cut-out"}},
 'steps': [
  {'at': 0.2, 'do': 'say', 'kind': 'registered_nut'},
  {'at': 3.35, 'do': 'sfx', 'sfx': 'whoosh'},
  {'id': 'toss', 'at': 3.35, 'do': 'fly', 'asset': 'deedee/dmb_bandage', 'from': 'palm', 'to': 'target', 'dx': -8, 'dy': -5, 'dur': 0.85, 'arc': 150, 'grow': [0.3, 0.75]},
  {'id': 'land', 'at': 4.2, 'do': 'sfx', 'sfx': 'heal'},
  {'at': 4.2, 'do': 'pop', 'asset': 'deedee/dmb_bandage', 'on': 'target', 'dx': -8, 'dy': -5, 'scale': 0.75, 'hold': 0.6, 'fade': 0.2},
  {'at': 4.2, 'do': 'hop', 'on': 'target', 'px': 8, 'dur': 0.3},
  {'at': 4.2, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'target', 'h': 1.05, 'dur': 0.9},
  {'at': {'step': 'land'}, 'do': 'status', 'all': True}]}
L['stage'] = {'steps': []}
L['body'] = {'clip': 'deedee_dmb_b2b', 'motion': 'give', 'hand': [1.3, 60.0]}
L['timing'] = {'budget': 5.0, 'noHit': True, 'contact': {'step': 'land'}, 'impactMs': 4200, 'hitStop': 0}
L['effects'] = []
d['rev'] += 1
d.setdefault('log', []).append({'rev': d['rev'], 'at': '2026-12-12T03:30:00Z', 'by': 'claude', 'what': "deedeekf1f (Tom 12-11 19:04): Deedee Makes It Better on Tom's keyframes: bridge 1 to A 0 to 0.5 s, A held with the mouth swap for the existing line 0.5 to 2.7 s, the palm kiss (2a) and the palm-up hand (2b) 2.7 to 3.35 s, the bandage flown by the game from the palm at 3.35 s to the ally's shoulder at 4.2 s with the heal glow, B held, bridge 3 back to standing 4.4 to 5.0 s."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'])
