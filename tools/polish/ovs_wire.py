#!/usr/bin/env python3
"""tools/polish/ovs_wire.py (ovskf3, card c-ovskf3, 2026-12-11): wire Grace's Open-String Violin Screech (ovs, live id open_string_violin_screech, Craft Artist Skill 2, 5.0 s) onto Tom's own keyframe
bridges (baked by tools/clip-bake/ovs_bake.py), free. Rewrites the live part of data/moves/move-open-string-violin-screech.json, then run `python3 -I tools/movebench/bundle.py`.
Plan: claude/studio/ovs-bridges-plan.md. Tom's timeline (12-11 08:56, bridges 1, 2, 4 t1 and 3 t3 passed), 5.0 s:
  0.0 to 0.7   reach   standing (gca-idle) to A: the violin and the bow come out from behind her back (bridge ovs1, 22 pictures, 917 ms at 1.3101x)
  0.7 to 1.2   draw    A to B: the long draw of the bow, shoulders up (bridge ovs2, 22 pictures, 917 ms at 1.8333x)
  1.2 to 2.2   holdb   B held: the screech (ovs-B cut-out)
  2.2 to 2.7   close   B to C: bow and violin come down, shoulders drop (bridge ovs3, the t3 retry, 22 pictures, 917 ms at 1.8333x)
  2.7 to 4.4   talk    C held: "I've only had six lessons, okay?" from 2.8 s for 1.6 s on the ovs-C / ovs-Copen mouth swap, ending closed; C is held through the end of the line (4.4 s)
  4.4 to 5.0   lower   C to standing: violin and bow behind her back (bridge ovs4, 22 pictures, 917 ms at 1.5283x), so she never speaks with a closed mouth over bridge 4
Game-drawn: Tom's Gemini sound wave (ovs-prop-screech.png, grace/ovs_wave) rolls across the monster row from 0.8 to 2.2 s; the hit lands at 1.5 s on every monster (the rules give Off Key / Fatigue)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-open-string-violin-screech.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
LINE = "grace|I've only had six lessons, okay?"
RE, DR, CL, LO = 917, 917, 917, 917
WAVE = 'grace/ovs_wave'; HIT = 1.5
LIME, PURPLE = '#c6f03c', '#7a2fd0'   # ovskf4: sour lime green and royal purple, the wave's own colours
parts = [
 {'id': 'reach', 'clip': 'grace_ovs_reach', 'budget': 0.7, 'at': 'home', 'pad': 0, 'speed': round(RE / 700, 4), 'action': 'Standing pose to A: the child violin and the bow come out from behind her back and the violin settles on her near shoulder (bridge ovs1, all 22 pictures).'},
 {'id': 'draw', 'clip': 'grace_ovs_draw', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(DR / 500, 4), 'action': 'A to B: the far arm draws the bow out to full reach and both shoulders scrunch up (bridge ovs2, all 22 pictures).'},
 {'id': 'holdb', 'clip': 'grace_ovs_holdb', 'budget': 1.0, 'at': 'home', 'pad': 0, 'speed': 0.5, 'action': 'B held: the screech, shoulders up, bow at full reach (the ovs-B cut-out); the sound wave rolls across the monsters.'},
 {'id': 'close', 'clip': 'grace_ovs_close', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(CL / 500, 4), 'action': 'B to C: the shoulders drop and the bow and the violin come down to her sides (bridge ovs3, the retry t3, all 22 pictures).'},
 {'id': 'talk', 'clip': 'grace_ovs_held', 'budget': 1.7, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.6, 'hold': 1.7, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.1, 0.24], [0.28, 0.4], [0.42, 0.54], [0.58, 0.7], [0.74, 0.88], [0.92, 1.04], [1.06, 1.18], [1.26, 1.38], [1.42, 1.62]]},
  'action': "C held: I've only had six lessons, okay? from 2.8 s on the ovs-C / ovs-Copen mouth swap, ending closed, held to 4.4 s."},
 {'id': 'lower', 'clip': 'grace_ovs_lower', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(LO / 600, 4), 'action': 'C to standing: the violin and the bow go behind her back and the arms come down (bridge ovs4, all 22 pictures).'},
]
steps = [
 {'at': 0.15, 'do': 'sfx', 'sfx': 'whoosh'},
 {'id': 'wave', 'at': 0.8, 'do': 'roll', 'asset': WAVE, 'on': 'each_target_near', 'front': True, 'rest': [0, 90],
  'keys': [{'t': 0, 'x': -170, 'y': -112, 'a': 0, 'sx': 0.5, 'sy': 0.5}, {'t': 0.15, 'x': -130, 'y': -112, 'a': 1, 'sx': 0.6, 'sy': 0.6, 'ease': 'out'},
           {'t': 0.9, 'x': -30, 'y': -112, 'a': 1, 'sx': 1.1, 'sy': 1.1, 'ease': 'lin'}, {'t': 1.4, 'x': 70, 'y': -112, 'a': 0, 'sx': 1.5, 'sy': 1.5, 'ease': 'in'}]},
 {'at': HIT, 'do': 'sfx', 'sfx': 'ding'},
 {'id': 'hit', 'at': HIT, 'do': 'paint', 'fx': 'racket-rings', 'on': 'each_target', 'h': 0.5, 'dur': 0.5, 'tint': LIME},
 {'at': HIT + 0.08, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'each_target', 'h': 0.26, 'dur': 0.4, 'tint': PURPLE, 'dx': -26, 'dy': -24},
 {'at': HIT, 'do': 'shake', 'amp': 3, 'dur': 0.4},
 {'at': HIT, 'do': 'glow', 'on': 'each_target', 'color': LIME, 'dur': 0.7},
 {'at': HIT, 'do': 'foe', 'react': 'squash', 'sy': 0.9, 'sx': 1.05, 'dy': 3, 'dur': 0.3},
 {'at': 2.8, 'do': 'say', 'kind': 'open_strings'},
]
objects = {WAVE: {'name': 'the screech sound wave', 'kind': 'prop', 'bg': 'flat', 'size': {'h': 0.5, 'ar': 3.5}, 'entry': 'stage-grace-ovs_wave',
                 'words': "Tom's Gemini ovs-prop-screech.png: a purple and lime-green zigzag sound wave of a violin screech"}}
L['assembly'] = {'assembling': False, 'budget': 5.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [HIT]},
  'stage': {'anchors': {}, 'objects': objects, 'steps': steps}}
L['timing'] = {'lift': True, 'budget': 5.0, 'contact': {'step': 'hit'}, 'impactMs': int(HIT * 1000), 'hitStop': 3}
L['stage'] = {'steps': []}
L['effects'] = []
L.pop('body', None)   # an assembly move has no single body clip
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T09:10:00Z', 'by': 'claude', 'what': "ovskf3: Open-String Violin Screech on Tom's keyframe bridges ovs1 to ovs4 (t1, t1, t3 retry, t1) and the stills ovs-B, ovs-C, ovs-Copen (six parts, 5.0 s: reach 0.0 to 0.7, draw 0.7 to 1.2, B held 1.2 to 2.2, close 2.2 to 2.7, line from 2.8 s on the C / Copen swap held to 4.4 s, lower 4.4 to 5.0; the sound wave rolls 0.8 to 2.2 s, hit at 1.5 s)."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
