#!/usr/bin/env python3
"""tools/polish/fse_wire.py (fsekf3, card c-fsekf3, 2026-12-11): wire Grace's Five-Six-Seven-Eight! (fse, live id five_six_seven_eight, Stage Performer Skill 1, 5.0 s, 0 props) onto Tom's four bridges
(baked by tools/clip-bake/fse_bake.py), free. Writes data/moves/move-five-six-seven-eight.json (rev 5), then run `python3 -I tools/movebench/bundle.py`.
Tom 12-11 10:40 (bake timing): bridge 1 frames 0 to 10 in 0.25 s; bridge 2 frames 0 to 5 at about 1x per 0.2 s pass, a reversed copy for the back passes; bridge 3 frames 0 to 13 in 0.4 s;
bridge 4 frames 0 to 14 at about 1x (0.625 s), then the settled picture held (not stretched, so the mid-landing blink stays quick). The line "Five, six, seven, EIGHT!" is NOT recorded (no ElevenLabs): it is in data/lines.js and played by the say step.
Timeline, move seconds (the run in and home is the engine's own, timing.approach "run"):
  0.00 to 0.45  run to the monster (approachSec 0.45)
  0.45 to 0.70  stand  standing to A, the arms swing up and the hands meet (0.25 s)
  0.70 to 1.70  clap   five 0.2 s passes of bridge 2 (forward, back, forward, back, forward): the palms meet at 0.9, 1.3 and 1.7; the line starts at 0.70
  1.70 to 1.80  holdb  B held (0.1 s)
  1.80 to 2.20  kick   bridge 3, B to C: the knee dip with the eyes shut, the kick, the eyes pop open (0.4 s)
  2.20 to 3.00  holdc  C held, the leg out and the mouth open: the hit at 2.20 (hit stop, shake, punch-in, painted burst, squash), the turn-bar swap is the rules op swapGap
  3.00 to 3.625 land   bridge 4, C to standing (0.625 s at 1x)
  3.625 to 4.10 holdi  the settled standing picture held (0.475 s)
  4.10 to 4.50  run home (returnSec 0.4)
  4.50 to 5.00  standing hold (tailSec 0.5, its largest)
The count words open the mouth by talk windows (seconds from the line start, 0.70): Five 0.1 to 0.35, six 0.5 to 0.75, seven 0.9 to 1.15, EIGHT 1.25 to 1.5 (the kick: fsekf4 gave it the open-mouth copy kicko, pictures 0 to 9 pasted, so EIGHT opens at 1.95 s instead of the kick's own grin at about 2.1 s)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-five-six-seven-eight.json')
ID = 'move:five_six_seven_eight'
D = {'stand': 458, 'clap': 250, 'clapo': 250, 'holdb': 125, 'holdbo': 125, 'kick': 583, 'kicko': 583, 'holdc': 333, 'land': 625, 'holdi': 208}   # baked clip lengths, ms
sp = lambda k, sec: round(D[k] / (sec * 1000), 4)
LINE = 'grace|Five, six, seven, EIGHT!'; AT = 0.7
TALK = lambda c: {'clip': 'grace_fse_' + c, 'line': LINE, 'at': AT, 'sec': 1.5, 'toggle': 0.1, 'windows': [[0.1, 0.35], [0.5, 0.75], [0.9, 1.15], [1.25, 1.5]]}
def part(pid, k, sec, **kw):
    q = {'id': pid, 'clip': 'grace_fse_' + k, 'budget': sec, 'at': 'target', 'pad': 0, 'speed': sp(k, sec)}; q.update(kw); return q
parts = [
 part('stand', 'stand', .25, first='hero', marks={'start': {'f': 0}}, action='Standing to A: both arms swing out and up and the hands meet in front of her chest (bridge 1, pictures 0 to 10).'),
 part('clap1', 'clap', .2, talk=TALK('clapo'), action='Clap 1, A to B: the palms meet (bridge 2, pictures 0 to 5).'),
 part('clap2', 'clap', .2, reuse='clap1', reverse=True, talk=TALK('clapo'), action='Back pass: bridge 2 backward, the palms part.'),
 part('clap3', 'clap', .2, reuse='clap1', talk=TALK('clapo'), action='Clap 2: the palms meet.'),
 part('clap4', 'clap', .2, reuse='clap1', reverse=True, talk=TALK('clapo'), action='Back pass: the palms part.'),
 part('clap5', 'clap', .2, reuse='clap1', talk=TALK('clapo'), action='Clap 3: the palms meet.'),
 part('holdb', 'holdb', .1, talk=TALK('holdbo'), action='B held: the hands together (bridge 2, picture 5 held).'),
 part('kick', 'kick', .4, talk=TALK('kicko'), action='B to C: a knee dip with her eyes shut, then the kick and the arms wide, the eyes pop open (bridge 3, pictures 0 to 13).'),
 part('holdc', 'holdc', .8, marks={'hit': {'f': 0}}, action='C held: the leg out, the arms wide, the mouth open; the hit lands (bridge 3, picture 13 held).'),
 part('land', 'land', .625, action='C to standing: the leg comes down, a quick blink in the dip, the arms lower (bridge 4, pictures 0 to 14).'),
 part('holdi', 'holdi', .475, action='Standing, settled (bridge 4, picture 14 held).'),
]
for q in parts:
    if q.get('reuse') is None: q.pop('reuse', None)
H = 'holdc.hit'
steps = [
 {'at': AT, 'do': 'say', 'kind': 'five_six_seven_eight'},
 {'at': 0.9, 'do': 'sfx', 'sfx': 'select'}, {'at': 1.3, 'do': 'sfx', 'sfx': 'select'}, {'at': 1.7, 'do': 'sfx', 'sfx': 'select'},
 {'at': 1.85, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': H, 'do': 'freeze', 'ms': 80, 'for_hit': 1},
 {'at': H, 'do': 'sfx', 'sfx': 'ding'},
 {'at': H, 'do': 'foe', 'react': 'squash', 'for_hit': 1},
 {'at': H, 'do': 'shake', 'amp': 3, 'dur': 0.18},
 {'at': H, 'do': 'punch', 'zoom': 1.1, 'on': 'target', 'in': 0.06, 'hold': 0.2, 'out': 0.3},
 {'at': H, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'stand_feet', 'dx': -38, 'dy': -34, 'h': 0.6, 'dur': 0.35},   # fsekf4 (Tom 12-11 11:20): the burst is at her kicked slipper (her strike-slot feet, 38 px toward the monster and 34 up), not on the monster's forehead
 {'at': 3.45, 'do': 'sfx', 'sfx': 'step'},
]
live = {'body': {'motion': 'strike'}, 'timing': {'budget': 5.0, 'impactMs': 2200, 'hitStop': 3}, 'stage': {'steps': []}, 'effects': [],
 'assembly': {'assembling': False, 'budget': 5.0, 'parts': parts,
  'timing': {'approach': 'run', 'approachSec': 0.45, 'returnSec': 0.4, 'settle': 0, 'tailSec': 0.5, 'spark': False, 'hits': [H], 'reachTall': {'minH': 100, 'px': -20}},
  'stage': {'objects': {}, 'steps': steps}}}
old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
rev = (old['rev'] + 1) if old else 1   # run once per build: a rerun adds a rev and a log entry (fsekf4 ran it three times and collapsed them by hand)
d = {'v': 1, 'id': ID, 'rev': rev, 'live': live, 'draft': None, 'finished': None,
 'log': (old['log'] if old else []) + [{'rev': rev, 'at': '2026-12-11T19:00:00Z', 'by': 'claude', 'what': "fsekf4 (Tom 12-11 11:20, t-fsewatch Something is wrong): the burst is anchored at her kicked slipper (stand_feet with dx -38, dy -34, h .6); the stand-off is pulled back 20 px on a tall monster (timing.reachTall minH 100, px -20: a negative px stands her farther from it); the kick part has the open-mouth copy kicko so EIGHT opens at 1.95 s. fsekf3 (Tom 12-11 10:40): Five-Six-Seven-Eight! on Tom's four bridges: run in 0.45 s, stand to A, five 0.2 s clap passes (forward, back, forward, back, forward) with the count-word mouth swaps, B held, the kick, C held with the hit at 2.2 s (hit stop, shake, punch-in, painted burst, squash; no prop), landing to standing, settled hold, run home 0.4 s, standing hold to 5.0 s; 11 parts. The line is in data/lines.js and is not recorded."}]}
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', rev)
