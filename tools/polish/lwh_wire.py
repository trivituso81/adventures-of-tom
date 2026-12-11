#!/usr/bin/env python3
"""tools/polish/lwh_wire.py (rosekf4c, card c-rosekf4): wire Lollipop Whack (Rose, Candy Crusher Basic, 4.0 s) onto the keyframe bridges lwh1 to lwh3, free.
Rewrites the assembly of data/moves/move-lamb-tuck-ankle-tackle.json, then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Timeline (4.0 s, plan claude/studio/lwh-bridges-plan.md): pull 0 to 0.5 (bridge 1), A held to 0.6, lick 0.6 to 1.0 (bridge 2), B held to 1.1, bridge 2 backward 1.1 to 1.3,
slide to the monster 1.3 to 1.6 (rosekf4d: timing.approach 'slide', no run video: she glides in her candy pose on the first picture of the whack, A, holding the lollipop), whack 1.6 to 1.9 (bridge 3, hit 1.9), C held to 2.1,
bridge 3 backward to 2.4, whack again 2.4 to 2.7 (hit 2.7), C held with the line 'Lollipop WHACK!' on the lwh-C / lwh-Copen mouth swap 2.7 to 3.4, bridge 3 backward (C to A) 3.4 to 3.6 at the monster,
slide home 3.6 to 3.8 on that last picture (A), bridge 1 backward at home 3.8 to 4.0 (the lollipop goes behind her back). Tom (12-11 00:35): no run video, candy outfit all the way."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-lamb-tuck-ankle-tackle.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
LINE = 'rose|Lollipop WHACK!'
TICK = 1000 / 24 / 1000
def play(pid, clip, n, budget, action, **kw):
    q = {'id': pid, 'clip': clip, 'budget': budget, 'at': 'home', 'pad': 0, 'speed': round(n * TICK / budget, 4), 'action': action}; q.update(kw); return q
def still(pid, clip, n, idx, budget, action, **kw):
    k = round(budget / TICK) - 1
    return play(pid, clip, 2, budget, action, speed=round((k + 1) * 0.042 / budget, 4), cut={'n': n, 'lo': idx, 'hi': idx, 'parts': [{'from': idx, 'to': idx, 'speed': 1, 'hold': k}]}, **kw)
parts = [
 play('pull', 'rose_lwh_pull', 16, 0.5, 'Standing to A: the lollipop comes out from behind her back to her chest (bridge 1).'),
 still('holda', 'rose_lwh_pull', 16, 15, 0.1, 'A held, the lollipop at her chest.'),
 play('lick', 'rose_lwh_lick', 10, 0.4, 'A to B: the lollipop goes to her mouth and she licks it once (bridge 2).', marks={'lick': {'f': 0.9}}),
 still('holdb', 'rose_lwh_lick', 10, 9, 0.1, 'B held, the swirl against her lips.'),
 play('unlick', 'rose_lwh_lick', 10, 0.2, 'B to A: the lollipop comes down (bridge 2 backward).', reverse=True),
 play('whack1', 'rose_lwh_whack', 14, 0.3, 'A to C: she leans into the lunge and thrusts the lollipop out (bridge 3).', at='target', marks={'hit': {'f': 1.0}}),
 still('holdc', 'rose_lwh_whack', 14, 13, 0.2, 'C held, the arm out.', at='target'),
 play('back', 'rose_lwh_whack', 14, 0.3, 'C to A: the lollipop swings back (bridge 3 backward).', at='target', reverse=True),
 play('whack2', 'rose_lwh_whack', 14, 0.3, 'A to C again: the second whack (bridge 3).', at='target', marks={'hit': {'f': 1.0}}),
 play('hot', 'rose_lwh_hot', 2, 0.7, 'C held, mouth closed and open; Lollipop WHACK! on the mouth swap, ending closed.',
      at='target', lipsync={'line': LINE, 'sec': 0.7, 'hold': 0.7, 'toggle': 0.1, 'windows': [[0.0, 0.12], [0.17, 0.29], [0.34, 0.46], [0.5, 0.66]], 'skip': 0, 'trim': True}),
 play('back2', 'rose_lwh_whack', 14, 0.2, 'C to A: the lollipop swings back before she glides home (bridge 3 backward).', at='target', reverse=True),
 play('unpull', 'rose_lwh_pull', 16, 0.2, 'A to standing: the lollipop goes behind her back (bridge 1 backward).', reverse=True),
]
for q in parts:
    if q['id'] == 'hot': q.pop('cut', None); q.pop('speed', None)
def burst(at, hit, px, ms, amp):
    return [{'at': at, 'do': 'freeze', 'ms': ms, 'for_hit': 1}, {'at': at, 'do': 'sfx', 'sfx': 'bonk'}, {'at': at, 'do': 'shake', 'amp': amp, 'dur': 0.15},
            {'at': at, 'do': 'pop', 'asset': 'rose/sugarburst', 'on': 'target', 'scale': 2.3, 'hold': 0.5, 'fade': 0.2, 'for_hit': 1}, {'at': at, 'do': 'foe', 'react': 'knock', 'px': px, 'for_hit': 1}]
steps = [{'at': 'lick.lick', 'do': 'sfx', 'sfx': 'pickup'}] + burst('whack1.hit', 1, 8, 70, 2) + burst('whack2.hit', 2, 16, 90, 3) + [
         {'at': 'whack2.hit', 'do': 'say', 'kind': 'lamb_tuck_ankle_tackle'},
         {'at': 'whack2.hit', 'do': 'words', 'text': 'LOLLIPOP WHACK!', 'where': 'over:target', 'size': 2, 'color': '#ffe08a', 'hold': 0.7}]
objects = L['assembly']['stage']['objects']
L['assembly'] = {'assembling': False, 'budget': 4.0, 'parts': parts,
  'timing': {'approach': 'slide', 'approachSec': 0.3, 'returnSec': 0.2, 'hits': ['whack1.hit', 'whack2.hit']},
  'stage': {'steps': steps, 'objects': objects}}
L['timing'] = {'budget': 4.0, 'impactMs': 1900, 'hitStop': 3}
L['stage'] = {'steps': [{'at': 'whack1.hit', 'do': 'sfx', 'sfx': 'bonk'}]}
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T00:50:00Z', 'by': 'claude', 'what': 'rosekf4d: no run video (approach slide), candy pose all the way, bursts 2.3x; rosekf4c: assembly rebuilt from Tom\'s keyframe bridges lwh1 to lwh3 (4.0 s: pull, lick, run, whack at 1.9 s, back, whack at 2.7 s with Lollipop WHACK!, run home, put away); every part baked from Bria cut-outs'})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
