#!/usr/bin/env python3
"""tools/polish/chs_wire.py (rosekf1i, card c-rosekf1, 2026-12-11): wire Rose's Chocolate Sharesies (chs, live id giddyup_tata_launch, Candy Crusher Skill 4, 7.0 s) onto Tom's keyframe
bridges (baked by tools/clip-bake/chs_bake.py), free. Edits data/moves/move-giddyup-tata-launch.json in place (rev + 1), then run `python3 -I tools/movebench/bundle.py` to rebuild
data/move-specs.js. Plan: claude/studio/chs-bridges-plan.md. Tom's pre-authorized wiring call (12-10 23:55): Ms. Cathy, the first bar, the glows, the sounds and the spoken lines of sharesiesbake
stay as they were; only the second bar's flight and its catch pop are dropped (Rose already holds a bar). Timeline, 7.0 s (the two runs of 0.3 s are inside it):
  0.00 to 0.55 b1    standing to A: the far hand brings the red bar out to chest height (15 pictures at 1.136x)
  0.55 to 3.55 talk  A held on the chs-A / chs-Aopen mouth swap; "Miss Cathy, can I have a snack?" starts at 0.05 s as before, so the mouth follows it from 0.5 s in (skip 0.5)
  3.55 to 3.85       the run to the monster (sprite movement, A held)
  3.85 to 4.43 smack A to B: the lean into the lunge and the swing; the hit lands at 4.43 s (rosekf1j: 0.7 s earlier, the dead gap is gone) (15 pictures at 1.06x)
  4.43 to 5.58 holdb B held: freeze, chocolate splat, shake, knock back
  5.60 to 6.20 pull  the same clip backward, B to A
  6.20 to 6.50       the run home
  6.50 to 6.95 tuck  b1 backward: the bar goes behind her back, standing
The bar's splat anchor was measured on the last picture of chs2 (red wrapper at pixels 95 to 187 by 651 to 747 of the 768 x 1344 frame; 0.1029 rows a pixel, middle x 416, feet row 1160)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-giddyup-tata-launch.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']; A = L['assembly']
LINE = 'rose|Miss Cathy, can I have a snack?'
B1, B2, HB = 625, 625, 417          # baked clip lengths in ms (15, 15 and 10 pictures at 24 a second)
A['parts'] = [
 {'id': 'ask', 'clip': 'rose_chs_b1', 'budget': 0.55, 'at': 'home', 'pad': 0, 'speed': round(B1 / 550, 4), 'first': 'hero', 'marks': {'line': {'f': 0.1}}, 'action': 'Standing to A: her far hand brings the half-unwrapped red-wrapped chocolate bar out to chest height, her near hand loose at her side (bridge chs1, pictures 0 to 14 of 22; the still tail is cut).'},
 {'id': 'talk', 'clip': 'rose_chs_held', 'budget': 3.0, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 2.4, 'hold': 3.0, 'toggle': 0.1, 'skip': 0.5, 'trim': True, 'windows': [[0.05, 0.3], [0.4, 0.65], [0.75, 1.0], [1.1, 1.35], [1.45, 1.7], [1.8, 2.05], [2.1, 2.35]]},
  'action': 'A held, the bar out at chest height, sweet asking face: Miss Cathy, can I have a snack? on the chs-A / chs-Aopen mouth swap (the line starts at 0.05 s, the mouth follows it from 0.5 s in), ending closed.'},
 {'id': 'smack', 'clip': 'rose_chs_b2', 'budget': 0.59, 'at': 'target', 'start': 3.55, 'pad': 0, 'speed': round(B2 / 590, 4), 'marks': {'hit': {'f': 0.99}},
  'action': 'A to B: she leans forward into a lunge, her far arm swings straight forward at shoulder height with the bar, the near hand goes to her hip; the part ends on the hit (bridge chs2, pictures 0 to 14 of 22; the still tail is cut).'},
 {'id': 'holdb', 'clip': 'rose_chs_holdb', 'budget': 1.15, 'at': 'target', 'pad': 0, 'speed': round(HB / 1150, 4), 'action': 'B held, the lunge, while the game freezes, shakes and splats the bar (bridge chs2, picture 14 held).'},
 {'id': 'pull', 'clip': 'rose_chs_b2', 'reuse': 'smack', 'reverse': True, 'budget': 0.6, 'at': 'target', 'pad': 0, 'speed': round(B2 / 600, 4), 'action': 'B to A: the lunge played backward, the arm comes back and she stands up with the bar.'},
 {'id': 'tuck', 'clip': 'rose_chs_b1', 'reuse': 'ask', 'reverse': True, 'budget': 0.45, 'at': 'home', 'pad': 0, 'speed': round(B1 / 450, 4), 'action': 'A to standing: the bar goes behind her back (the first clip played backward).'},
]
A['timing'] = {'approach': 'run', 'approachSec': 0.3, 'returnSec': 0.3, 'settle': 0, 'tailSec': 0, 'hits': ['smack.hit']}
A['budget'] = 7.0
st = A['stage']; st['anchors'] = {'bar': [24.0, 50.0]}
drop_ids = {'bar2'}; steps = []
for s in st['steps']:
    at = s.get('at')
    on_bar2 = isinstance(at, dict) and at.get('step') in drop_ids
    if s.get('id') in drop_ids or on_bar2:
        if s.get('do') == 'say': steps.append(dict(s, at=4.06))    # You get one too! stays where it was: toss2 + 0.76 + 0.35 + 0.4 s
        continue
    if s.get('id') == 'toss2' or (isinstance(at, dict) and at.get('step') == 'toss2' and s.get('do') == 'sfx'): 
        if s.get('do') == 'sfx': continue                           # the whoosh of the dropped second flight
    steps.append(s)
for s_ in steps:   # one free polish pass after the critic's round 1 (L7, L10): the splat bigger and held longer, anchor moved up onto the monster's belly side
    if s_.get('do') == 'pop' and s_.get('asset') == 'rose/chocosplat': s_['scale'] = 1.3; s_['hold'] = 1.2
for s_ in steps:
    if s_.get('do') == 'words' and s_.get('text') == 'POWER UP!': s_['style'] = 'story'    # rosekf1j: storybook lettering, not pixel words drawn in code
steps.insert(0, {'at': 0.6, 'do': 'punch', 'zoom': 1.12, 'on': 'self', 'in': 0.3, 'hold': 1.6, 'out': 0.5})    # rosekf1j: the camera comes in on Rose while she asks
steps.append({'at': 'smack.hit', 'do': 'punch', 'zoom': 1.08, 'on': 'target', 'in': 0.05, 'hold': 0.15, 'out': 0.35})
st['steps'] = steps
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T08:10:00Z', 'by': 'claude', 'what': "rosekf1i: Chocolate Sharesies on Tom's keyframe bridges chs1 and chs2 and the stills chs-A, chs-Aopen (six parts, 7.0 s: ask, talk, smack, holdb, pull, tuck); Ms. Cathy, the first bar, the glows, the sounds and the lines unchanged; the second bar's flight, whoosh, catch pop and pickup dropped because Rose already holds a bar; the splat anchor re-measured on chs-B"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] for x in A['parts']) + 0.6, 3), 's;', len(steps), 'steps')
