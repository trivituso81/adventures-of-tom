#!/usr/bin/env python3
"""tools/polish/hdb_wire.py (kfhdb3, card c-polishloop7): wire Five-Hundred-Degree Boule (Star Baker's fourth skill, 7.0 s) onto Tom's own keyframe bridges (hdb1, hdb2), free.
Writes the assembly and stage of data/moves/move-five-hundred-degree-boule.json, then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
The staging (heat wave, hit at 1.4 s, golden shields, camera, sounds) is the approved animatic draft claude/studio/drafts/five_hundred_degree_boule.draft.json with its stand-in pose pictures
swapped for the real clips and the real pot picture (tom/hdb_pot, tools/clip-bake/hdb_bake.py).
Timeline (7.0 s, beat sheet claude/studio/beats/five_hundred_degree_boule.json): lid out 0 to 0.7 (clip 1, 15 pictures = 625 ms), lid off 0.7 to 1.2 (clip 2, 11 pictures = 458 ms), B held closed 1.2 to 2.45
(heat wave rolls out, hit at 1.4), B held with the line on the hdb-B / hdb-Bopen mouth swap 2.45 to 4.0 (1.4 s of speech), B held 4.0 to 5.4 (golden crust shields), clip 2 played backward 5.4 to 6.0,
A held while the pot slides out 6.0 to 6.4, clip 1 played backward 6.4 to 7.0."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-five-hundred-degree-boule.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
dr = json.load(open(os.path.join(ROOT, 'claude', 'studio', 'drafts', 'five_hundred_degree_boule.draft.json'), encoding='utf-8'))['live']['assembly']
LINE = 'tom|Oh... that\'s a good loaf.'
LO, LF = 625, 458          # clip lengths in ms (tom_hdb_lidout 15 pictures, tom_hdb_lidlift 11 pictures)
TICK = 42                  # one picture of tom_hdb_lidlift when a cut holds it
def hold(h): return 'cut', {'n': 11, 'lo': 10, 'hi': 10, 'parts': [{'from': 10, 'to': 10, 'speed': 1, 'hold': h}]}
def hold_ms(h): return TICK * h + (LF - 417)
def heldB(pid, secs, what):
    h = max(1, round((secs * 1000 - (LF - 417)) / TICK)); return {'id': pid, 'clip': 'tom_hdb_lidlift', 'budget': secs, 'at': 'home', 'pad': 0, 'speed': round(hold_ms(h) / 1000 / secs, 4), 'cut': hold(h)[1], 'action': what}
parts = [
 {'id': 'lidout', 'clip': 'tom_hdb_lidout', 'budget': 0.7, 'at': 'home', 'pad': 0, 'speed': round(LO / 700, 4), 'action': 'Standing pose to A: the heavy red lid comes out from behind his back into a level two-handed hold at his waist (clip 1); the pot slides in under it at 0.6 s.'},
 {'id': 'lidoff', 'clip': 'tom_hdb_lidlift', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(LF / 500, 4), 'action': 'A to B: he leans back and heaves the lid up beside his shoulder (clip 2).'},
 heldB('heat', 1.25, 'B held, the lid up, misty-eyed at the loaf while the heat wave rolls out and hits every monster at 1.4 s.'),
 {'id': 'talk', 'clip': 'tom_hdb_lifted', 'budget': 1.55, 'at': 'home', 'pad': 0, 'lipsync': {'line': LINE, 'sec': 1.4, 'hold': 1.55, 'toggle': 0.1, 'skip': 0, 'trim': True}, 'action': 'B held: Oh... that\'s a good loaf. on the mouth swap from 2.45 s, ending closed.'},
 heldB('crust', 1.4, 'B held while the golden crust shields form on the family at 4.0 s.'),
 {'id': 'liddown', 'clip': 'tom_hdb_lidlift', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(LF / 600, 4), 'reverse': True, 'action': 'B to A: clip 2 played backward, the lid back over the pot.'},
 {'id': 'potout', 'clip': 'tom_hdb_lidlift', 'budget': 0.4, 'at': 'home', 'pad': 0, 'speed': round((TICK * 9 + (LF - 417)) / 1000 / 0.4, 4), 'cut': {'n': 11, 'lo': 0, 'hi': 0, 'parts': [{'from': 0, 'to': 0, 'speed': 1, 'hold': 9}]}, 'action': 'A held, the lid level, while the covered pot slides out from under it.'},
 {'id': 'away', 'clip': 'tom_hdb_lidout', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(LO / 600, 4), 'reverse': True, 'action': 'A to standing: clip 1 played backward.'},
]
steps = []
for s in dr['stage']['steps']:
    if str(s.get('asset', '')).startswith('pose/'): continue
    s = json.loads(json.dumps(s))
    if s.get('asset') == 'tom/dutch_oven': s['asset'] = 'tom/hdb_pot'; s['rest'] = [24, 8]
    if s.get('fx') == 'shield-ward': s['fx'] = 'crust-dome'; s['h'] = 0.78; s['at'] = 4.3; s['dur'] = 1.2; s.pop('tint', None)   # kfhdb4: a hollow golden-brown crust dome, no white
    if s.get('asset') == 'tom/hdb_pot': s['keys'] = [{'t': 0, 'x': 0, 'y': 0, 'a': 0}, {'t': 0.4, 'x': 0, 'y': 0, 'a': 1, 'ease': 'out'}, {'t': 5.8, 'x': 0, 'y': 0, 'a': 1}, {'t': 6.2, 'x': 0, 'y': 0, 'a': 0, 'ease': 'in'}]   # kfhdb4: fades in and out in place, never slides across the family
    steps.append(s)
steps.append({'at': 2.45, 'do': 'say', 'kind': 'five_hundred_degree_boule'})
steps.sort(key=lambda s: s['at'])
objects = {'tom/hdb_pot': {'name': 'the giant Dutch oven', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.46, 'ar': 1.298}, 'entry': 'stage-tom-hdb_pot', 'words': 'a giant bright red cast-iron Dutch oven, open, a perfect glowing golden boule inside'}}
L['assembly'] = {'assembling': False, 'budget': 7.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [1.4]},
  'stage': {'anchors': {'pot_mouth': [24, 50], 'field_mid': [150, 70]}, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 7.0, 'contact': {'step': 'hit'}, 'impactMs': 1400, 'hitStop': 3}
L['stage'] = {'steps': [{'at': 0.6, 'do': 'sfx', 'sfx': 'thud'}]}
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T01:40:00Z', 'by': 'claude', 'what': "kfhdb4: golden crust is a hollow translucent crust-dome (b3xCrust), the pot fades in and out in place; kfhdb3: assembly built from Tom's keyframe bridges hdb1 and hdb2 (lid out 15 pictures, lid off 11, B held with the mouth swap; the returns play them backward), the animatic staging kept, the pot is Tom's own picture"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
