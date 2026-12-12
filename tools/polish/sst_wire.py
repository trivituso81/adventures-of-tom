#!/usr/bin/env python3
"""tools/polish/sst_wire.py (sstmatte1, card c-sstmatte1, 2026-12-11): wire Grace's Safety-Scissor Trim (sst, live id safety_scissor_trim, Craft Artist Skill 1, 5.0 s) onto Tom's own keyframe
bridges (baked by tools/clip-bake/sst_bake.py), free. Writes data/moves/move-safety-scissor-trim.json (a new file), then run `python3 -I tools/movebench/bundle.py`. Plan: claude/studio/sst-bridges-plan.md.
Tom's timeline (12-11 08:03), 5.0 s:
  0.0 to 0.5   reach   standing (gca-idle) to A: the open scissors come up from behind her waist (bridge sst1, 22 pictures, 917 ms at 1.8333x)
  0.5 to 1.8   snip    A to B played forward and back: the blades shut at 0.8, 1.2 and 1.6 s (bridge sst2, a path of 52 pictures, 2167 ms at 1.6667x); B is held 1.7 to 1.8 in the clip itself
  1.8 to 2.2   close   B to C: the closed scissors come up beside her cheek (bridge sst3, the t2 retry, 22 pictures, 917 ms at 2.2917x)
  2.2 to 4.0   talk    C held: "Just a little off the top!" from 2.3 s for 1.5 s on the sst-C / sst-Copen mouth swap, ending closed (no Ivy take exists yet: the line is speech synthesis, the mouth follows
               estimated syllable windows; the take is open)
  4.0 to 5.0   lower   C to standing: the scissors go behind her waist and the arms come down (bridge sst4, 22 pictures, 917 ms at 0.9167x)
Game-drawn: Tom's Gemini zigzag (sst-prop-snip.png, grace/sst_snip) is drawn across the target on each snip (0.8, 1.2, 1.6 s); the third is the hit (the rules take the shield or buff off and lower Defense)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-safety-scissor-trim.json')
LINE = 'grace|Just a little off the top!'
RE, SN, CL, LO = 917, 2167, 917, 917
SNP = 'grace/sst_snip'; HIT = 1.6
PINK, GOLD = '#ff8fd0', '#ffe08a'
parts = [
 {'id': 'reach', 'clip': 'grace_sst_reach', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(RE / 500, 4), 'action': 'Standing pose to A: the open blue-handled safety scissors come from behind her waist up and forward to shoulder height, the near hand with the bangles on her hip (bridge sst1, all 22 pictures).'},
 {'id': 'snip', 'clip': 'grace_sst_snip', 'budget': 1.3, 'at': 'home', 'pad': 0, 'speed': round(SN / 1300, 4), 'action': 'A to B, forward and back: only the fingers move, the blades shut at 0.8, 1.2 and 1.6 s and open between, the third ends on B, held to 1.8 s (bridge sst2, a path of 52 pictures).'},
 {'id': 'close', 'clip': 'grace_sst_close', 'budget': 0.4, 'at': 'home', 'pad': 0, 'speed': round(CL / 400, 4), 'action': 'B to C: the far arm lifts the closed scissors up beside her cheek, blades up and away from her face (bridge sst3, the retry t2, all 22 pictures).'},
 {'id': 'talk', 'clip': 'grace_sst_held', 'budget': 1.8, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.5, 'hold': 1.8, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.1, 0.3], [0.36, 0.46], [0.5, 0.7], [0.74, 0.86], [0.92, 1.12], [1.18, 1.28], [1.34, 1.58]]},
  'action': 'C held, the scissors beside her cheek: Just a little off the top! from 2.3 s for 1.5 s on the sst-C / sst-Copen mouth swap, ending closed.'},
 {'id': 'lower', 'clip': 'grace_sst_lower', 'budget': 1.0, 'at': 'home', 'pad': 0, 'speed': round(LO / 1000, 4), 'action': 'C to standing: the far arm lowers the closed scissors behind her waist and the arms come down (bridge sst4, all 22 pictures).'},
]
def snip(at, i, hit):
    s = [{'id': 'hit' if hit else f'snip{i}', 'at': at, 'do': 'pop', 'asset': SNP, 'on': 'target', 'hold': 0.5 if hit else 0.3, 'fade': 0.2 if hit else 0.12, 'scale': 1.0, 'dy': [-30, 0, 30][i - 1], 'grow': [0.7, 1.0]},
         {'at': at, 'do': 'sfx', 'sfx': 'pickup'}]
    return s
steps = [{'at': 0.15, 'do': 'sfx', 'sfx': 'whoosh'}] + snip(0.8, 1, False) + snip(1.2, 2, False) + snip(HIT, 3, True) + [
 {'at': HIT, 'do': 'sfx', 'sfx': 'ding'},
 {'at': HIT, 'do': 'status', 'strip': True},   # the strip beat (the monster loses a shield or buff) and the Defense pill show on the third snip, not at the start
 {'at': HIT, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.5, 'dur': 0.4, 'tint': PINK},
 {'at': HIT + 0.06, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.26, 'dur': 0.4, 'tint': GOLD, 'dx': -26, 'dy': -24},
 {'at': HIT, 'do': 'glow', 'on': 'target', 'color': PINK, 'dur': 0.7},
 {'at': HIT, 'do': 'foe', 'react': 'squash', 'sy': 0.9, 'sx': 1.05, 'dy': 3, 'dur': 0.3},
 {'at': 2.3, 'do': 'say', 'kind': 'safety_scissor_trim'},
]
objects = {SNP: {'name': 'the zigzag snip line', 'kind': 'prop', 'bg': 'flat', 'size': {'h': 0.3, 'ar': 3.2}, 'entry': 'stage-grace-sst_snip',
                 'words': "Tom's Gemini sst-prop-snip.png: a white zigzag cut with a pink edge, one long tail and a spike"}}
L = {'effects': []}
L['assembly'] = {'assembling': False, 'budget': 5.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [HIT]},
  'stage': {'anchors': {}, 'objects': objects, 'steps': steps}}
L['timing'] = {'budget': 5.0, 'contact': {'step': 'hit'}, 'impactMs': int(HIT * 1000), 'hitStop': 3}
L['stage'] = {'steps': []}
if os.path.exists(p): d = json.load(open(p, encoding='utf-8')); d['live'] = L; d['rev'] = d.get('rev', 1) + 1
else: d = {'v': 1, 'id': 'move:safety_scissor_trim', 'rev': 1, 'live': L, 'draft': None, 'finished': None, 'log': []}
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T09:00:00Z', 'by': 'claude', 'what': "sstmatte1: Safety-Scissor Trim on Tom's keyframe bridges sst1 to sst4 (t1, t1, t2 retry, t1) and the stills sst-C, sst-Copen (five parts, 5.0 s: reach 0.0 to 0.5, snip 0.5 to 1.7 with the blades shut at 0.8, 1.2 and 1.6 s, close 1.8 to 2.2, talk 2.2 to 4.0 with Just a little off the top! from 2.3 s for 1.5 s, lower 4.0 to 5.0); the zigzag is drawn across the monster on each snip and the third is the hit. The line has no Ivy take yet (speech synthesis, estimated syllable windows)."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
