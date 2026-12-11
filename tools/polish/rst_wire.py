#!/usr/bin/env python3
"""tools/polish/rst_wire.py (rosekf10, card c-rosekf10, 2026-12-11): wire Rose's Rubber-Snake Toss (rst, live id rubber_snake_toss, Prankster Skill 3, 7.0 s) onto Tom's keyframes
(baked by tools/clip-bake/rst_bake.py), free. Writes data/moves/move-rubber-snake-toss.json (rev + 1 if it exists), then run `python3 -I tools/movebench/bundle.py`.
Tom's schedule (rose-keyframe-brief-silly.md, 12-11), move seconds, all at home (she stays where she stands, the snake flies to the monsters):
  0.00 to 0.60 b1     standing to A (the clip 0.583 s at speed 0.9717), A held to 0.70
  0.70 to 2.50 w1..w6 Bridge 2 played forward and back 3 times, 0.3 s each (speed 3.0567), ends on A, A held to 2.60
  2.60 to 2.90 b3pre  A to B, the snake still in her near hand (0.208 s at speed 0.6933)
  2.90 to 3.00 b3post the snake has left the hand (erased from the pictures); B reached (0.375 s at speed 3.75)
  3.00 to 4.40 talk1  B / Bopen on "SNAAAKE!" (0.8 s)    4.40 to 5.40 talk2  B / Bopen on "It's FAKE!" (0.7 s)
  5.40 to 5.90 b4     B back to standing (0.5 s, speed 1), standing held to 7.00
The game draws the snake (rose/rst_snake): it flies low from her hand 2.9 to 3.6 s, flopping (mirrored every few pictures), lands among the monsters at 3.6 s (the hit: camera punch,
shake, freeze, squash, thud, the monsters jump back on the turn bar by the rules), the guard pills drop at 4.0 s, it lies there until it fades 6.2 to 6.8 s."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-rubber-snake-toss.json')
if os.path.exists(p): d = json.load(open(p, encoding='utf-8'))
else:
    d = {'v': 1, 'id': 'move:rubber_snake_toss', 'rev': 0, 'live': {'body': {'motion': 'cast'}, 'effects': [], 'timing': {'budget': 7.0, 'contact': {'step': 'hit'}, 'impactMs': 3600, 'hitStop': 3}, 'stage': {'steps': []}, 'assembly': {}}, 'draft': None, 'finished': None, 'log': []}
L = d['live']
def ms(n): return n
B1, B2, B3P, B3Q, B4 = 583, 917, 208, 375, 500
def part(i, clip, secs, clipms, at='home', pad=0, **kw):
    q = {'id': i, 'clip': clip, 'budget': secs, 'at': at, 'pad': pad}
    if 'lipsync' not in kw: q['speed'] = round(clipms / (secs * 1000), 4)
    q.update(kw); return q
parts = [part('b1', 'rose_rst_b1', 0.6, B1, pad=0.1, first='hero', marks={'start': {'f': 0}},
              action='Standing to A: the snake dangles from her near hand, she knees bent a little, eyes on it (bridge rst1, pictures 0 to 13; the still tail is cut).')]
for n in range(6):
    q = part('w%d' % (n + 1), 'rose_rst_b2', 0.3, B2, pad=0.1 if n == 5 else 0,
             action='Bridge 2 (A to A2): the near hand drops and shakes briskly while the dangling snake whips side to side; %s, all 22 pictures.' % ('forward' if n % 2 == 0 else 'backward'))
    if n: q['reuse'] = 'w1'
    if n % 2: q['reverse'] = True
    parts.append(q)
parts += [part('b3pre', 'rose_rst_b3pre', 0.3, B3P, action='A to B: the near hand swings the snake out; it is still in her hand (bridge rst3, pictures 0 to 4).'),
          part('b3post', 'rose_rst_b3post', 0.1, B3Q, marks={'release': {'f': 0}}, action='The snake has left her hand (erased from the pictures, the game draws it), A settles into B (bridge rst3, pictures 5 to 13).'),
          part('talk1', 'rose_rst_held', 1.4, 83, lipsync={'line': 'rose|SNAAAKE!', 'sec': 0.8, 'hold': 1.4, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.0, 0.35], [0.42, 0.75]]},
               action='Held on B: arm out, wide eyes, she shouts SNAAAKE! on the B / Bopen mouth swap, ending closed.'),
          part('talk2', 'rose_rst_held', 1.0, 83, reuse='talk1', lipsync={'line': "rose|It's FAKE!", 'sec': 0.7, 'hold': 1.0, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.0, 0.25], [0.32, 0.62]]},
               action="Held on B: a big silly grin, It's FAKE! on the B / Bopen mouth swap, ending closed."),
          part('b4', 'rose_rst_b4', 0.5, B4, pad=0.05, action='B back to standing (bridge rst4, pictures 0 to 11).'),
          part('stand', 'rose_rst_stand', 0.55, 542, pad=0.5, action='Standing held (bridge rst4, picture 11 held, 13 copies) to the end of the move while the snake fades; the part holds its last picture 0.5 s more.')]
A = L['assembly']; A['assembling'] = False; A['budget'] = 7.0; A['parts'] = parts
A['timing'] = {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [3.6]}
A['stage'] = {'objects': {'rose/rst_snake': {'name': 'the rubber snake', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.8, 'ar': 0.717}, 'entry': 'stage-rose-rst_snake',
                                             'words': "Tom's rst-prop-snake.png: a green rubber snake with yellow bands in an S curve, a smiling face and a pink forked tongue"}},
 'steps': [
  {'at': 2.9, 'do': 'sfx', 'sfx': 'whoosh'},
  {'id': 'toss', 'at': 2.9, 'do': 'fly', 'asset': 'rose/rst_snake', 'from': 'hand', 'to': 'foes_floor', 'dx': 35, 'dur': 0.7, 'arc': 18, 'flip': True, 'turns': 4},
  {'at': 3.0, 'do': 'say', 'kind': 'snake_shout'},
  {'id': 'hit', 'at': 3.6, 'do': 'pop', 'asset': 'rose/rst_snake', 'on': 'foes_floor', 'dx': 35, 'dy': -9, 'hold': 2.6, 'fade': 0.6, 'rot': 90, 'flat': 0.6},
  {'at': 3.6, 'do': 'sfx', 'sfx': 'thud'},
  {'at': 3.6, 'do': 'sfx', 'sfx': 'boing'},
  {'at': 3.6, 'do': 'freeze', 'ms': 80, 'for_hit': 1},
  {'at': 3.6, 'do': 'foe', 'react': 'knock', 'px': 18},
  {'at': 3.6, 'do': 'shake', 'amp': 3, 'dur': 0.2},
  {'at': 3.6, 'do': 'punch', 'zoom': 1.06, 'on': 'targets', 'in': 0.05, 'hold': 0.12, 'out': 0.3},
  {'at': 3.6, 'do': 'words', 'text': 'EEEK!', 'style': 'story', 'where': 'over:target', 'dy': -28, 'size': 2, 'color': '#c9f06b', 'hold': 0.7},
  {'at': 4.0, 'do': 'status', 'strip': True},
  {'at': 4.4, 'do': 'say', 'kind': 'snake_fake'}]}
L['body'] = {'clip': 'rose_rst_b3pre', 'motion': 'cast', 'hand': [38, 41]}
d['rev'] += 1
d['log'] = [x for x in d['log'] if not x['what'].startswith('rosekf')]
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T18:30:00Z', 'by': 'claude', 'what': "rosekf10 (Tom 12-11 09:48): Rubber-Snake Toss on Tom's keyframes: bridge 1, bridge 2 played forward and back 3 times (0.7 to 2.5 s), bridge 3 split at the release (the snake erased after it), B / Bopen held for SNAAAKE! (3.0 s) and It's FAKE! (4.4 s), bridge 4 back to standing; the game draws the snake flying low 2.9 to 3.6 s, the Racket hit at 3.6 s, the guard pills at 4.0 s and the fade 6.2 to 6.8 s. 13 parts over 7.0 s."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'])
