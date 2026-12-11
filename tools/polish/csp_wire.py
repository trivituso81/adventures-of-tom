#!/usr/bin/env python3
"""tools/polish/csp_wire.py (gracekf3a, card c-gracekf3, 2026-12-10): wire Grace's Crunchy Sugar-Cube Pop (csp, live id crunchy_sugar_cube_pop, Squishy Collector Skill 3, 7.0 s)
onto Tom's own keyframe bridges (baked by tools/clip-bake/csp_bake.py), free. Writes the assembly of data/moves/move-crunchy-sugar-cube-pop.json, then run
`python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js. Plan: claude/studio/csp-bridges-plan.md. Tom's locked timeline (12-10 20:31, trim approved 20:49 and 20:55):
  0.0 to 0.6   lift     standing to A: the tangerine sugar cube comes up to her chest (14 pictures, 583 ms at 0.972x)
  0.6 to 1.1   punch    A to B: lunge, wind-up, punch; full reach on its last picture, shown from 1.06 s; crunch at 1.1 s (11 pictures, 458 ms at 0.917x)
  1.1 to 2.2   hit      the punch clip's last picture held (grace_csp_hit: that picture 9 times at 0.34x; a part's pad stops at 0.5 s; not the csp-B still, which differs by the settle)
  2.2 to 2.8   pull     the punch clip backward: the arm pulls back to both hands at her chest (A), moving from its first picture (0.833x)
  2.8 to 5.1   talk     csp-C held, "Crunchy ones are the BEST." from 3.1 s for 1.6 s (ends 4.7 s) on the csp-C / csp-Copen mouth swap (Tom 12-10 21:32)
  5.1 to 7.0   lower    C to standing: the cube goes behind her hip and the arms come down (31 pictures from picture 8, 1292 ms at 0.68x: moving from 5.1 s)
Tom 12-10 21:32: at 1.05 s (FULL, the first full-extension picture of the punch on screen) the crunch burst at her fist and a 0.15 s tangerine and white shockwave ring; sugar-crystal chunks fly from her fist into the monster; at 1.2 s (CONTACT) a larger burst on the monster, CRUNCH! in storybook lettering, the monster knocked back (the rules interrupt its wind-up and push it back on the turn bar: B3_SKILLS
row, unchanged), a camera punch. The cube never leaves her hand. The burst is Tom's csp-prop-crunch.png (grace/csp_crunch) when it is in the repo; until then the two bursts
are the game's own painted bursts tinted tangerine and no chunks fly (STANDIN), swapped by running this script again once the prop is baked."""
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
 {'id': 'talk', 'clip': 'grace_csp_held', 'budget': 2.3, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.6, 'hold': 2.3, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.32, 0.62], [0.72, 1.0], [1.1, 1.34], [1.44, 1.86]]},
  'action': 'csp-C held (the face swap from A), proud smile: Crunchy ones are the BEST. from 3.1 s for 1.6 s on the csp-C / csp-Copen mouth swap, ending closed; a 0.4 s beat after it.'},
 {'id': 'lower', 'clip': 'grace_csp_lower', 'budget': 1.9, 'at': 'home', 'pad': 0, 'speed': round(LO / 1900, 4), 'action': 'C to standing: the cube goes behind her hip, the arms come down and she stands (bridge csp3, pictures 8 to 38; its still start is cut so she moves from 5.1 s).'},
]
FULL, CONTACT = 1.05, 1.2   # the punch's picture 10 (first at full reach) shows from 0.6 + 10 x 41.7 ms / 0.917 = 1.05 s; the ring and chunks take 0.15 s to the monster
TAN, WHITE = '#ffa53a', '#fff3e0'
if PROP:
    burst = [{'at': FULL, 'do': 'pop', 'asset': CRUNCH, 'on': 'fist', 'hold': 0.35, 'scale': 0.55},
             {'id': 'chunks', 'at': FULL, 'do': 'fly', 'asset': CRUNCH, 'from': 'fist', 'to': 'target', 'arc': 10, 'spin': 1, 'dur': CONTACT - FULL, 'scale': 0.3},
             {'at': FULL + 0.02, 'do': 'fly', 'asset': CRUNCH, 'from': 'fist', 'to': 'target', 'arc': -14, 'spin': -1, 'dur': CONTACT - FULL - 0.02, 'scale': 0.22, 'dy': -18},
             {'at': CONTACT, 'do': 'pop', 'asset': CRUNCH, 'on': 'target', 'hold': 0.5, 'scale': 1.25}]
else:   # STANDIN until Tom's csp-prop-crunch.png is baked: painted bursts, no chunks
    burst = [{'at': FULL, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'fist', 'h': 0.3, 'dur': 0.35, 'tint': '#ffb04a'},
             {'at': CONTACT, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.7, 'dur': 0.45, 'tint': TAN}]
steps = [
 {'at': 0.75, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': FULL, 'do': 'paint', 'fx': 'racket-rings', 'on': 'fist', 'h': 0.45, 'dur': 0.15, 'tint': TAN},      # the shockwave ring leaving her fist
 {'at': FULL + 0.05, 'do': 'paint', 'fx': 'racket-rings', 'on': 'fist', 'h': 0.6, 'dur': 0.15, 'tint': WHITE},
 {'at': FULL, 'do': 'sfx', 'sfx': 'bonk'},
 {'id': 'hit', 'at': CONTACT, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'target', 'h': 0.8, 'dur': 0.4, 'dy': 16},
] + burst + [
 {'at': CONTACT, 'do': 'words', 'text': 'CRUNCH!', 'style': 'story', 'where': 'over:target', 'size': 2, 'color': '#ffd08a', 'hold': 0.7},
 {'at': CONTACT, 'do': 'sfx', 'sfx': 'splat'},
 {'at': CONTACT, 'do': 'foe', 'react': 'knock', 'px': 26},
 {'at': CONTACT, 'do': 'punch', 'zoom': 1.05, 'on': 'target', 'in': 0.06, 'hold': 0.14, 'out': 0.3},
 {'at': 2.2, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 3.1, 'do': 'say', 'kind': 'crunchy_sugar_cube_pop'},
]
objects = {}
if PROP:
    objects[CRUNCH] = {'name': 'the crunch burst of tangerine and white sugar crystals', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.5}, 'entry': 'stage-grace-csp_crunch',
                       'words': "Tom's csp-prop-crunch.png: a burst of bright tangerine-orange and white sugar crystals and crumbs flying outward"}
L['assembly'] = {'assembling': False, 'budget': 7.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [CONTACT]},
  'stage': {'anchors': {'fist': [31.1, 56.5]}, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 7.0, 'contact': {'step': 'hit'}, 'impactMs': int(CONTACT * 1000), 'hitStop': 3}   # no beat or slow: none is needed before the line, and none may play during it (E15)
L['stage'] = {'steps': []}   # the engine plays an assembly only for a move with a stage (msStageRow0)
# the old grace_cubepop body stays until Tom's sign-off, then it is purged (as nsp's was); the engine plays the assembly once every clip of it is baked
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T05:20:00Z', 'by': 'claude', 'what': "gracekf3b (Tom 12-10 21:32: fist burst and ring at full reach 1.05 s, chunks to the monster, contact 1.2 s with CRUNCH!, line from 3.1 s, put-away from 5.1 s); gracekf3a (round 1 fixes): assembly built from Tom's keyframe bridges csp1, csp2 (trimmed, also played backward), csp3 and the stills csp-C, csp-Copen: lift, punch with the crunch at 1.1 s (bursts at her fist and on the monster, knock-back), hold to 2.2 s, pullback, C held with Crunchy ones are the BEST. from 2.9 s, lower to standing at 7.0 s" + ('' if PROP else '; the crunch bursts are painted stand-ins until csp-prop-crunch.png arrives')})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's', 'prop' if PROP else 'STANDIN bursts')
