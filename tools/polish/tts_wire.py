#!/usr/bin/env python3
"""tools/polish/tts_wire.py (kfttsx3, card c-polishloop7): wire Three-Tier Showstopper Cake (Star Baker's Capstone, 10.0 s after the 1.5 s banner) onto Tom's own keyframe bridges, free.
Writes the assembly and stage of data/moves/move-three-tier-showstopper.json, then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Timeline (claude/studio/beats/three_tier_showstopper.json; Tom 12-10 17:01): 0 to 2.2 the first picture of bridge 1 held (the cake rolls in on the dark stage), 2.2 to 3.2 bridge 1 (idle to A, arms wide;
833 ms played in 1.0 s), 3.2 to 5.05 A held (cake stops at 3.0, erupts 3.2), 5.05 to 6.35 the line "Cake for everyone!" on the tts-A / tts-Aopen mouth swap while the slices fly, 6.35 to 7.4 A held,
7.4 to 8.8 bridge 2 (A to the bow; 958 ms played in 1.4 s), 8.8 to 9.4 bridge 2 backward, 9.4 to 10.0 bridge 1 backward. The cake and the slice are the game's (cake-cart, tom/cake_slice).
Every held part is a cut of one picture; its speed makes the whole number of pictures fill the budget to the millisecond."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-three-tier-showstopper.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
LINE = 'tom|Cake for everyone!'
REV, BOW, PRES = 833, 958, 83   # clip lengths in ms (tom_tts_reveal 20 pictures, tom_tts_bow 23, tom_tts_present 2)
def held(pid, clip, n, dur, budget, action):
    tick = 42; m = round(budget * 1000 / tick)   # b3cCutTick: the clips are baked at 24 pictures a second, 42 ms apart; m = round(budget * 1000 / tick)   # pictures: the first plus m - 1 repeats; pictures: the first plus m - 1 repeats
    return {'id': pid, 'clip': clip, 'budget': budget, 'at': 'home', 'pad': 0, 'speed': round(m * tick / (budget * 1000), 4),
            'cut': {'n': n, 'lo': 0, 'hi': 0, 'parts': [{'from': 0, 'to': 0, 'speed': 1, 'hold': m - 1}]}, 'action': action}
parts = [
 held('stand', 'tom_tts_reveal', 20, REV, 2.2, 'The first picture of the bridge (his standing pose) held while the lights go down and the cake rolls in.'),
 {'id': 'reveal', 'clip': 'tom_tts_reveal', 'budget': 1.0, 'at': 'home', 'pad': 0, 'speed': round(REV / 1000 / 1.0, 4), 'action': 'Standing to A: both arms swing wide, palms up, as the cake stops (bridge 1).'},
 held('show', 'tom_tts_present', 2, PRES, 1.85, 'A held, the showman grin, through the golden eruption and the slow motion.'),
 {'id': 'talk', 'clip': 'tom_tts_present', 'budget': 1.3, 'at': 'home', 'pad': 0, 'lipsync': {'line': LINE, 'sec': 1.3, 'hold': 1.3, 'toggle': 0.1, 'skip': 0, 'trim': True}, 'action': 'A held; Cake for everyone! on the mouth swap from 5.05 s, ending closed, while the slices fly.'},
 held('show2', 'tom_tts_present', 2, PRES, 1.05, 'A held, the grin, as the last slice lands.'),
 {'id': 'bow', 'clip': 'tom_tts_bow', 'budget': 1.4, 'at': 'home', 'pad': 0, 'speed': round(BOW / 1000 / 1.4, 4), 'action': 'A to B: the deep happy bow under STAR BAKER! (bridge 2).'},
 {'id': 'rise', 'clip': 'tom_tts_bow', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(BOW / 1000 / 0.6, 4), 'reverse': True, 'action': 'B to A: bridge 2 played backward.'},
 {'id': 'down', 'clip': 'tom_tts_reveal', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(REV / 1000 / 0.6, 4), 'reverse': True, 'action': 'A to standing: bridge 1 played backward.'},
]
draft = json.load(open(os.path.join(ROOT, 'claude', 'studio', 'drafts', 'three_tier_showstopper.draft.json'), encoding='utf-8'))['live']['assembly']
D = draft['stage']; keep = lambda s: not str(s.get('asset', '')).startswith('pose/')
steps = [dict(s) for s in D['steps'] if keep(s)]
for s in steps:
    if s.get('asset') == 'cake-cart' and s['do'] == 'roll':
        s['asset'] = 'tom/cake_cart'   # leaves 8.8 to 9.6 s (at 0.6 + 8.2 to 9.0)
        s['keys'] = [{'t': 0, 'x': -330, 'y': 0, 'a': 1}, {'t': 2.4, 'x': 0, 'y': 0, 'a': 1, 'ease': 'out'}, {'t': 8.2, 'x': 0, 'y': 0, 'a': 1}, {'t': 9.0, 'x': -330, 'y': 0, 'a': 1, 'ease': 'lin'}, {'t': 9.02, 'x': -330, 'y': 0, 'a': 0}]
    if s['do'] == 'fly': s['at'] = round(s['at'] + 0.05, 2)
    if s['do'] == 'paint' and s.get('fx') == 'heal-cleanse': s['at'] = round(s['at'] + 0.05, 2)
    if s['do'] == 'words': s['at'] = 7.4
    if s['do'] in ('takeover', 'dim') and s['at'] == 9.3: s['at'] = 9.4
    if s['do'] == 'sfx' and s.get('sfx') == 'heal': s['at'] = 5.35
    if s['do'] == 'status': s['at'] = 5.4
steps.append({'at': 5.05, 'do': 'say', 'kind': 'three_tier_showstopper'})
objs = {k: v for k, v in D['objects'].items() if not k.startswith('pose/')}
objs['tom/cake_cart'] = dict(objs.pop('cake-cart'), entry='stage-tom-cake_cart')   # the cake on its cart is baked as a stage object (art/vfx/cake-cart.webp, bake_stage.py --bg alpha): an assembly plays only when every picture is baked
L['assembly'] = {'assembling': False, 'budget': 10.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False},
                 'stage': {'anchors': D['anchors'], 'objects': objs, 'steps': steps}}
L['timing'] = {'budget': 10.0, 'noHit': True, 'impactMs': 5350}
L['effects'] = []   # the cake is the stage's own roll of cake-cart now; the old set piece would draw a second one
L['stage'] = {'steps': [{'at': 3.0, 'do': 'sfx', 'sfx': 'bump'}]}
d['rev'] += 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-10T18:00:00Z', 'by': 'claude', 'what': "kfttsx3: assembly built from Tom's two bridges (tools/polish/tts_wire.py), the animatic pose stand-ins removed, the line Cake for everyone! on the mouth swap from 5.05 s, four slices from 5.05 s, the cake leaves 8.8 to 9.6 s"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
