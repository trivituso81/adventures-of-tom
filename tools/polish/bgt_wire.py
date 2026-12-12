#!/usr/bin/env python3
"""tools/polish/bgt_wire.py (bgtpolish1, card c-bgtkf2, 2026-12-11): wire Grace's Bedazzle-Gun Glue Trap (bgt, live id bedazzle_gun_glue_trap, Craft Artist Skill 4, 7.0 s) onto Tom's keyframe
bridges (baked by tools/clip-bake/bgt_bake.py), free. Rewrites the live section of data/moves/move-bedazzle-gun-glue-trap.json, then run `python3 -I tools/movebench/bundle.py`.
Tom's timeline (12-11), 7.0 s:
  0.0 to 0.6   reach  standing to A: the glue gun comes from behind her back up to her chest, nozzle down (bridge bgt1, 22 pictures, 917 ms at 1.5283x)
  0.6 to 2.0   sweep  A to B: both hands push the nozzle down and it sweeps in one wide arc (bridge bgt2, the t3 retry, 39 pictures, 1625 ms at 1.1607x)
  2.0 to 4.6   talk   B held: "Careful! It's still wet!" from 2.1 s for 1.5 s on the bgt-B / bgt-Bopen mouth swap, ending closed (no Ivy take yet: speech synthesis, estimated syllable windows)
  4.6 to 6.0   lower  B to standing: the gun goes behind her back (bridge bgt3, 39 pictures, 1625 ms at 1.1607x); then she holds standing to 7.0 (pad 1.0)
Game-drawn: Tom's glue line (bgt-prop-glue.png, grace/bgt_glue, a wavy plan-view line with pink, teal and silver rhinestones) spreads across the monsters' floor from 0.7 to 2.0 s (squashed for
floor perspective), then stays and twinkles, and fades out by 7.0 s. The glue trap hazard itself is the skill's rule (effects hazard glue_trap)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-bedazzle-gun-glue-trap.json')
LINE = 'grace|Careful! It\'s still wet!'
RE, SW, LO = 917, 1625, 2792   # lower: 39 pictures + 28 holds of the last (67 at 24 a second)
GP = 'grace/bgt_glue'; SH = 'grace/bgt_shadow'
parts = [
 {'id': 'reach', 'clip': 'grace_bgt_reach', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(RE / 600, 4), 'action': 'Standing pose to A: the pink glue gun comes from behind her back up to her chest, nozzle down (bridge bgt1, all 22 pictures).'},
 {'id': 'sweep', 'clip': 'grace_bgt_sweep', 'budget': 1.4, 'at': 'home', 'pad': 0, 'speed': round(SW / 1400, 4), 'action': 'A to B: both hands push the nozzle down toward knee height and swing it in one wide arc in front of her slippers, the head following the tip (bridge bgt2, the retry t3, all 39 pictures).'},
 {'id': 'talk', 'clip': 'grace_bgt_held', 'budget': 2.6, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.5, 'hold': 2.6, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.1, 0.28], [0.34, 0.5], [0.62, 0.82], [0.92, 1.12], [1.2, 1.42]]},
  'action': 'B held, the gun low in both hands: Careful! It\'s still wet! from 2.1 s for 1.5 s on the bgt-B / bgt-Bopen mouth swap, ending closed.'},
 {'id': 'lower', 'clip': 'grace_bgt_lower', 'budget': 2.4, 'at': 'home', 'pad': 0, 'speed': round(LO / 2400, 4), 'action': 'B to standing: the gun goes behind her back and she stands with her arms at her sides (bridge bgt3, all 39 pictures, then the last picture held to 7.0 s).'},
]
SX, XEND = 0.97, '118%'   # the glue line spans to the monsters' feet line (bgtpolish1, Tom 12-11 12:27)
def keys(shadow):
    k = [{'t': 0.0, 'x': '0%', 'y': 0, 'a': 0, 'sx': 0.3, 'sy': 0.7}, {'t': 1.3, 'x': XEND, 'y': 0, 'a': 1.0, 'sx': SX, 'sy': 0.7, 'ease': 'out'}]
    t = 1.3; i = 0
    while t < 5.0:   # twinkle: the glue breathes 0.8 to 1.0 from 2.0 s to 5.7 s (the sparkle pops below do the glints)
        t += 0.4; i += 1; k.append({'t': round(t, 2), 'x': XEND, 'y': 0, 'a': 0.82 if i % 2 else 1.0, 'sx': SX, 'sy': 0.7})
    k.append({'t': 5.4, 'x': XEND, 'y': 0, 'a': 1.0, 'sx': SX, 'sy': 0.7})   # 6.1 s: the fade starts
    k.append({'t': 6.15, 'x': XEND, 'y': 0, 'a': 0, 'sx': SX, 'sy': 0.7})   # 6.85 s: fully cleared
    if shadow:
        for q in k: q['a'] = round(q['a'] * 0.9, 3); q['y'] = 3
    return k
RHI = ['#ff8fd0', '#7fe8e0', '#e8eef2', '#ffe08a']   # the rhinestone colours: pink, teal, silver, gold
def spark(at, dx, dy, h, tint, dur=0.35): return {'at': round(at, 2), 'do': 'paint', 'fx': 'detonation-pops', 'on': 'foes_floor', 'h': h, 'dur': dur, 'tint': tint, 'dx': dx, 'dy': dy}
steps = [
 {'at': 0.15, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 0.7, 'do': 'sfx', 'sfx': 'vapor'},
 {'at': 0.7, 'do': 'roll', 'asset': SH, 'to': 'foes_floor', 'rest': [0, 0], 'front': True, 'keys': keys(True)},
 {'at': 0.7, 'do': 'roll', 'asset': GP, 'to': 'foes_floor', 'rest': [0, 0], 'front': True, 'keys': keys(False)},
]
# glints along the growing edge, 0.7 s to 2.0 s: the edge runs from Grace's feet to the monsters' feet line
for j in range(7):
    steps.append(spark(0.8 + j * 0.18, 470 - j * 75, -30, 0.14, RHI[j % 4], 0.3))
# the landing beat at 2.0 s: sticky foot-wobble, a sparkle burst at their feet, the hazard feedback
steps += [
 {'id': 'land', 'at': 2.0, 'do': 'sfx', 'sfx': 'ding'},
 {'at': 2.0, 'do': 'status', 'strip': True},
 {'at': 2.0, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'each_target_feet', 'h': 0.5, 'dur': 0.5, 'tint': RHI[0]},
 {'at': 2.06, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'each_target_feet', 'h': 0.34, 'dur': 0.5, 'tint': RHI[1], 'dx': -30},
 {'at': 2.12, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'each_target_feet', 'h': 0.3, 'dur': 0.5, 'tint': RHI[3], 'dx': 30},
 {'at': 2.0, 'do': 'glow', 'on': 'target', 'color': '#7fe8e0', 'dur': 0.8},
 {'at': 2.0, 'do': 'foe', 'react': 'squash', 'sy': 0.93, 'sx': 1.04, 'dy': 3, 'dur': 0.12},
 {'at': 2.14, 'do': 'foe', 'react': 'squash', 'sy': 1.05, 'sx': 0.97, 'dy': -2, 'dur': 0.12},
 {'at': 2.28, 'do': 'foe', 'react': 'squash', 'sy': 0.95, 'sx': 1.03, 'dy': 2, 'dur': 0.12},
 {'at': 2.42, 'do': 'foe', 'react': 'squash', 'sy': 1.03, 'sx': 0.98, 'dy': -1, 'dur': 0.14},
 {'at': 2.0, 'do': 'shake', 'dur': 0.3, 'amp': 3, 'curve': 'jolt'},
 {'at': 2.1, 'do': 'words', 'text': 'STUCK!', 'style': 'story', 'where': 'over:target', 'dy': 70, 'size': 2, 'color': '#7fe8e0', 'hold': 1.3},
 {'at': 2.1, 'do': 'say', 'kind': 'bedazzle_gun_glue_trap'},
]
# the hold, 2.0 s to 6.0 s: alternating rhinestone twinkles along the strand
for j in range(10):
    steps.append(spark(2.6 + j * 0.38, [380, 90, 250, 20, 450, 170, 320, 50, 410, 130][j], -30, 0.17, RHI[j % 4], 0.4))
objects = {GP: {'name': 'the glue line', 'kind': 'prop', 'bg': 'flat', 'size': {'h': 0.5, 'ar': 5.51}, 'entry': 'stage-grace-bgt_glue',
                'words': "Tom's bgt-prop-glue.png: a wavy plan-view line of wet glue with pink, teal and silver rhinestones"},
           SH: {'name': 'the glue line shadow', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.5, 'ar': 5.38}, 'entry': 'stage-grace-bgt_shadow',
                'words': 'a soft dark contact shadow cut from the glue picture, so the line sits on the grass'}}
L = {'effects': []}
L['assembly'] = {'assembling': False, 'budget': 7.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False},
  'stage': {'anchors': {}, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 7.0, 'noHit': True, 'contact': {'step': 'land'}, 'impactMs': 2000}
L['stage'] = {'steps': []}
d = json.load(open(p, encoding='utf-8')); d['live'] = L; d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T11:30:00Z', 'by': 'claude', 'what': "bgtpolish1: Bedazzle-Gun Glue Trap on Tom's keyframe bridges bgt1 to bgt3 (t1, t3 retry, t1) and the stills bgt-B, bgt-Bopen (four parts, 7.0 s: reach 0.0 to 0.6, sweep 0.6 to 2.0, talk 2.0 to 4.6 with Careful! It's still wet! from 2.1 s for 1.5 s, lower 4.6 to 6.0, standing to 7.0); the glue line is drawn across the monsters' floor 0.7 to 2.0 s, twinkles to 7.0 s. No Ivy take yet (speech synthesis)."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
