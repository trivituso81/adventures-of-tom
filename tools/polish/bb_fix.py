"""bbfix1 (card c-bbfix1): free fixes to Baggage Blockade after the round 4 critique. Zero fal spend, the shrug clip is not touched.
Idempotent: re-running sets the same values."""
import json, sys
P = 'data/moves/move-zone-one-blockade.json'
d = json.load(open(P))
L = d['live']
A = L['assembly']
talk = [p for p in A['parts'] if p['id'] == 'talk'][0]
# L4: the mouth opens and shuts on each of the six syllables (the baked line's envelope is one long open stretch). Seconds from the part's start; the voice starts 0.25 s in.
talk['lipsync']['windows'] = [[0.25, 0.38], [0.43, 0.62], [0.68, 0.85], [0.91, 1.02], [1.06, 1.19], [1.27, 1.5]]
talk['lipsync']['force'] = True
# L12 / L6: the last picture dissolves into the battle guard idle over 0.2 s instead of snapping.
A['timing']['blendSec'] = 0.2
# L11: a soft ground shadow under each bag.
for e in A['stage']['lasting']:
    e['shadow'] = True
if not d['log'][-1]['what'].startswith('bbfix1'):
    d['rev'] += 1
    d['log'].append({'rev': d['rev'], 'at': '2026-12-10T21:00:00-08:00', 'by': 'claude', 'what': 'bbfix1 (card c-bbfix1): free fixes for round 4: the mouth opens and shuts on each syllable of I may have overpacked. (lipsync windows with force), the last picture dissolves into the guard idle over 0.2 s (timing.blendSec), a ground shadow under each bag (shadow: true). No fal spend, the shrug clip is untouched.'})
json.dump(d, open(P, 'w'), indent=1, ensure_ascii=False)
print('rev', d['rev'])
