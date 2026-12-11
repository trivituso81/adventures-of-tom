#!/usr/bin/env python3
"""tools/polish/csp_wire.py (gracekf3a, card c-gracekf3, 2026-12-10): wire Grace's Crunchy Sugar-Cube Pop (csp, live id crunchy_sugar_cube_pop, Squishy Collector Skill 3, 7.0 s)
onto Tom's own keyframe bridges (baked by tools/clip-bake/csp_bake.py), free. Writes the assembly of data/moves/move-crunchy-sugar-cube-pop.json, then run
`python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js. Plan: claude/studio/csp-bridges-plan.md. Tom's locked timeline (12-10 20:31, trim approved 20:49 and 20:55):
  0.0 to 0.6   lift     standing to A: the tangerine sugar cube comes up to her chest (14 pictures, 583 ms at 0.972x)
  0.6 to 1.1   punch    A to B: lunge, wind-up, punch; full reach on its last picture, shown from 1.06 s; crunch at 1.1 s (11 pictures, 458 ms at 0.917x)
  1.1 to 2.2   hit      the punch clip's last picture held (grace_csp_hit: that picture 9 times at 0.34x; a part's pad stops at 0.5 s; not the csp-B still, which differs by the settle)
  2.2 to 2.8   pull     the punch clip backward: the arm pulls back to both hands at her chest (A), moving from its first picture (0.833x)
  2.8 to 5.4   talk     csp-C held, "Crunchy ones are the BEST." from 2.9 s for 1.6 s on the csp-C / csp-Copen mouth swap
  5.4 to 7.0   lower    C to standing: the cube goes behind her hip and the arms come down (31 pictures from picture 8, 1292 ms at 0.81x: moving from 5.4 s)
The hit at 1.1 s: the crunch burst at her fist and on the monster, the monster knocked back (the rules interrupt its wind-up and push it back on the turn bar: B3_SKILLS
row, unchanged), a camera punch. The cube never leaves her hand. The burst is Tom's csp-prop-crunch.png (grace/csp_crunch) when it is in the repo; until then the two bursts
are the game's own painted bursts tinted tangerine (STANDIN), swapped by running this script again once the prop is baked."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-crunchy-sugar-cube-pop.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
LINE = 'grace|Crunchy ones are the BEST.'
LI, PU, HI, LO = 583, 458, 375, 1292          # baked clip lengths in ms (lift 14, punch 11, hit 9, lower 31 pictures)
CRUNCH = 'grace/csp_crunch'
PROP = os.path.exists(os.path.join(ROOT, 'data', 'stage', 'grace-csp_crunch.js'))
parts = [
 {'id': 'lift', 'clip': 'grace_csp_lift', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(LI / 600, 4), 'action': 'Standing pose to A: the bright tangerine sugar cube comes up to her chest in both hands (bridge csp1, pictures 0 to 13 of 22; the still tail is cut).'},
 {'id': 'punch', 'clip': 'grace_csp_punch', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(PU / 500, 4), 'action': 'A to B: she lunges, winds the cube up by her face and punches it out, crushed in her far fist; full reach on the 1.1 s crunch (bridge csp2, the approved trim, pictures 0 to 10).'},
 {'id': 'hit', 'clip': 'grace_csp_hit', 'budget': 1.1, 'at': 'home', 'pad': 0, 'speed': round(HI / 1100, 4), 'action': 'The punch held at full reach from the 1.1 s crunch to 2.2 s (the punch clip\'s last picture).'},
 {'id': 'pull', 'clip': 'grace_csp_punch', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(PU / 600, 4), 'reverse': True, 'action': 'B to A: the same clip backward, the arm pulls back and both hands hold the cube at her chest; moving from 2.2 s with no dead hold.'},
 {'id': 'talk', 'clip': 'grace_csp_held', 'budget': 2.6, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.6, 'hold': 2.6, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.12, 0.42], [0.52, 0.8], [0.9, 1.14], [1.24, 1.66]]},
  'action': 'csp-C held (the face swap from A), proud smile: Crunchy ones are the BEST. from 2.9 s for 1.6 s on the csp-C / csp-Copen mouth swap, ending closed.'},
 {'id': 'lower', 'clip': 'grace_csp_lower', 'budget': 1.6, 'at': 'home', 'pad': 0, 'speed': round(LO / 1600, 4), 'action': 'C to standing: the cube goes behind her hip, the arms come down and she stands (bridge csp3, pictures 8 to 38; its still start is cut so she moves from 5.4 s).'},
]
if PROP:
    burst = [{'at': 1.1, 'do': 'pop', 'asset': CRUNCH, 'on': 'fist', 'hold': 0.45, 'scale': 0.6},
             {'at': 1.1, 'do': 'pop', 'asset': CRUNCH, 'on': 'target', 'hold': 0.5}]
else:   # STANDIN until Tom's csp-prop-crunch.png is baked
    burst = [{'at': 1.1, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'fist', 'h': 0.3, 'dur': 0.35, 'tint': '#ffb04a'},
             {'at': 1.1, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.6, 'dur': 0.45, 'tint': '#ffa53a'}]
steps = [
 {'at': 0.75, 'do': 'sfx', 'sfx': 'whoosh'},
 {'id': 'hit', 'at': 1.1, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'target', 'h': 0.8, 'dur': 0.4, 'dy': 16},
] + burst + [
 {'at': 1.1, 'do': 'sfx', 'sfx': 'bonk'},
 {'at': 1.1, 'do': 'sfx', 'sfx': 'splat'},
 {'at': 1.1, 'do': 'foe', 'react': 'knock', 'px': 26},
 {'at': 1.1, 'do': 'punch', 'zoom': 1.05, 'on': 'target', 'in': 0.06, 'hold': 0.14, 'out': 0.3},
 {'at': 2.2, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 2.9, 'do': 'say', 'kind': 'crunchy_sugar_cube_pop'},
]
objects = {}
if PROP:
    objects[CRUNCH] = {'name': 'the crunch burst of tangerine and white sugar crystals', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.5}, 'entry': 'stage-grace-csp_crunch',
                       'words': "Tom's csp-prop-crunch.png: a burst of bright tangerine-orange and white sugar crystals and crumbs flying outward"}
L['assembly'] = {'assembling': False, 'budget': 7.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [1.1]},
  'stage': {'anchors': {'fist': [31.1, 56.5]}, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 7.0, 'contact': {'step': 'hit'}, 'impactMs': 1100, 'hitStop': 3}   # no beat or slow: none is needed before the line, and none may play during it (E15)
L['stage'] = {'steps': []}   # the engine plays an assembly only for a move with a stage (msStageRow0)
# the old grace_cubepop body stays until Tom's sign-off, then it is purged (as nsp's was); the engine plays the assembly once every clip of it is baked
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T05:20:00Z', 'by': 'claude', 'what': "gracekf3a (round 1 fixes: full reach lands on 1.1 s, the put-away moves from 5.4 s): assembly built from Tom's keyframe bridges csp1, csp2 (trimmed, also played backward), csp3 and the stills csp-C, csp-Copen: lift, punch with the crunch at 1.1 s (bursts at her fist and on the monster, knock-back), hold to 2.2 s, pullback, C held with Crunchy ones are the BEST. from 2.9 s, lower to standing at 7.0 s" + ('' if PROP else '; the crunch bursts are painted stand-ins until csp-prop-crunch.png arrives')})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's', 'prop' if PROP else 'STANDIN bursts')
