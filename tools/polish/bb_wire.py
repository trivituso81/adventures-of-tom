#!/usr/bin/env python3
"""tools/polish/bb_wire.py (bbshrug1, card t-polish5-fix): wire Baggage Blockade's shrug (Tom, Skill 1, 5.0 s) in place of the idle stand-in, free.
Edits data/moves/move-zone-one-blockade.json: only assembly.parts changes (the stage steps, the bags, the counter and the answer stay), then run `python3 -I tools/movebench/bundle.py`.
Timeline (4.25 s of parts, then the 0.5 s tail): up 0 to 0.625 (idle to the shrug, clip tom_bb_shrugup), a closed beat 0.625 to 1.05, the line "I may have overpacked."
1.05 to 2.65 on the two shrug pictures (tom_bb_shrug, mouth swap, closed at the end), the shrug held closed 2.65 to 3.4, then the up clip played backward 3.4 to 4.2 (0.625 s at speed 0.78125)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LINE = 'tom|I may have overpacked.'
HOLD = {'n': 2, 'lo': 0, 'hi': 0, 'parts': [{'from': 0, 'to': 0, 'speed': 1, 'hold': 20}]}   # one closed picture held (the engine needs 2 or more entries in a cut)
parts = [
 {'id': 'up', 'clip': 'tom_bb_shrugup', 'budget': 0.625, 'at': 'home', 'pad': 0, 'speed': 1.0, 'action': 'Idle to the sheepish shrug: shoulders up, palms turned up at his hips, brows pinched, a guilty lopsided smile (the passed shrug clip, frames 0 to 14).'},
 {'id': 'beat', 'clip': 'tom_bb_shrug', 'budget': 0.425, 'at': 'home', 'pad': 0, 'cut': HOLD, 'speed': 2.075, 'action': 'The shrug held, mouth closed, for the beat before the line.'},
 {'id': 'talk', 'clip': 'tom_bb_shrug', 'budget': 1.6, 'at': 'home', 'pad': 0, 'lipsync': {'line': LINE, 'sec': 1.6, 'hold': 1.6, 'toggle': 0.1, 'skip': 0, 'trim': True}, 'action': 'The shrug held: I may have overpacked. on the mouth swap, a bag drops on each word, ending closed at 2.65 s.'},
 {'id': 'hold', 'clip': 'tom_bb_shrug', 'budget': 0.75, 'at': 'home', 'pad': 0, 'cut': HOLD, 'speed': 1.176, 'action': 'The shrug held, mouth closed, while the wall stands and he winces at it.'},
 {'id': 'down', 'clip': 'tom_bb_shrugup', 'budget': 0.8, 'at': 'home', 'pad': 0.05, 'speed': 0.78125, 'reverse': True, 'action': 'Shrug down: the up clip played backward to his standing pose, a guilty little look at the wall.'},
]
if __name__ == '__main__':
    p = os.path.join(ROOT, 'data', 'moves', 'move-zone-one-blockade.json')
    d = json.load(open(p, encoding='utf-8')); A = d['live']['assembly']
    assert [x['id'] for x in A['parts']] in (['stand'], [x['id'] for x in parts]), 'unexpected parts'
    A['parts'] = parts; A['budget'] = 4.75; A['assembling'] = False
    if d['log'][-1]['what'].startswith('bbshrug1'): d['log'].pop(); d['rev'] -= 1   # re-running replaces its own entry
    d['rev'] += 1
    d['log'].append({'rev': d['rev'], 'at': '2026-12-10T19:50:00-08:00', 'by': 'claude', 'what': 'bbshrug1 (card t-polish5-fix): the idle stand-in is replaced by the shrug: up (tom_bb_shrugup, 0.625 s), a closed beat, the line on the two-picture mouth swap (tom_bb_shrug, 1.6 s from 1.05 s), the shrug held to 3.4 s, then the up clip played backward (0.8 s). Bria cut-out $0.23.'})
    json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
