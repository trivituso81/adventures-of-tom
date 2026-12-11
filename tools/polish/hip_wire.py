#!/usr/bin/env python3
"""tools/polish/hip_wire.py (hipkf3, card c-hipkf3, 2026-12-11): wire Grace's Hip-Hop Isolation Pop (hip, live id hip_hop_isolation_pop, Stage Performer Skill 2, 5.0 s, 0 props) onto Tom's four bridges
(baked by tools/clip-bake/hip_bake.py), free. Writes data/moves/move-hip-hop-isolation-pop.json, then run `python3 -I tools/movebench/bundle.py`.
Tom 12-11 11:18 and 11:30: bridge 1 0.2 to 0.6 s (beat 1 at 0.6), bridge 2 (t2) 0.7 to 1.4 s (beat 2 at 1.4), bridge 3 1.5 to 2.2 s with the far foot landing on beat 3 at 2.2 and C held from there (static tail trimmed: far foot lands
at frame 10, static from frame 19), bridge 4 3.8 to 5.0 s. Grace stays on her spot (timing.approach "stay", every part at home, no run in or home). The words Pop! Wave! STOMP! are three lines in data/lines.js, one say step each at
0.6, 1.3 and 2.2 s (a single line cannot land on three beats); they are NOT recorded (no ElevenLabs). STOMP! opens her mouth by a hip-C / hip-Copen mouth-only swap (talk windows on settle and holdc).
Timeline, move seconds (all parts at home, pad 0):
  0.00 to 0.20  lead    standing (bridge 1 picture 0, held)
  0.20 to 0.60  stand   bridge 1, standing to A: the chest pops, the fists settle at hip height (11 pictures at 1.15x); hit 1 at 0.60
  0.60 to 0.70  holda   A held (mouth open): Pop!
  0.70 to 1.40  wave    bridge 2 (t2), A to B: the arms sweep across and out to shoulder height (19 pictures at 1.13x, 10.6 pictures a second); hit 2 at 1.40
  1.40 to 1.70  holdb   B held, arms out
  1.70 to 2.20  stomp   bridge 3 pictures 0 to 9, B to the landing: the far knee lifts and the hop (10 pictures at 0.83x)
  2.20 to 2.617 settle  bridge 3 pictures 10 to 19: the far foot lands on picture 10, the first picture of the part, so the beat is a part boundary and the hit stop (hit 3 at 2.20) falls inside a part (the far arm points ahead, the bangle hand goes to the hip; static from original frame 19), STOMP! mouth swap
  2.617 to 3.80 holdc   C held (hip-C), STOMP! mouth swap to 2.7 s
  3.80 to 4.425 land    bridge 4, C to standing (0.625 s at 1x)
  4.425 to 5.00 holdi   the settled standing picture held"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-hip-hop-isolation-pop.json')
ID = 'move:hip_hop_isolation_pop'
D = {'lead': 125, 'stand': 458, 'holda': 125, 'wave': 792, 'holdb': 125, 'stomp': 417, 'settle': 417, 'settleo': 417, 'holdc': 333, 'holdco': 333, 'land': 625, 'holdi': 333}   # baked clip lengths, ms
sp = lambda k, sec: round(D[k] / (sec * 1000), 4)
STOMP = 'grace|STOMP!'
def part(pid, k, sec, **kw):
    q = {'id': pid, 'clip': 'grace_hip_' + k, 'budget': sec, 'at': 'home', 'pad': 0, 'speed': sp(k, sec)}; q.update(kw); return q
TS = lambda c: {'clip': 'grace_hip_' + c, 'line': STOMP, 'at': 2.2, 'sec': 0.5, 'toggle': 0.1, 'windows': [[0.0, 0.5]]}
parts = [
 part('lead', 'lead', .2, first='hero', marks={'start': {'f': 0}}, action='Standing on her spot, ready (bridge 1, picture 0 held).'),
 part('stand', 'stand', .4, action='Standing to A: the chest pops and both fists settle at hip height, eyes open (bridge 1, pictures 0 to 10).'),
 part('holda', 'holda', .1, action='A held: the pop, mouth open (bridge 1, picture 10 held).'),
 part('wave', 'wave', .7, action='A to B: the far arm sweeps across her chest, then the bangle arm opens and the wave ripples out until both arms are straight out at shoulder height (bridge 2 try 2, pictures 0 to 18).'),
 part('holdb', 'holdb', .3, action='B held: both arms out at shoulder height (bridge 2 try 2, picture 18 held).'),
 part('stomp', 'stomp', .5, action='B to the landing: the far knee lifts and a small hop (bridge 3, pictures 0 to 9).'),
 part('settle', 'settle', .417, talk=TS('settleo'), action='The landing at 2.2 s: the far foot lands, the far arm points ahead and the bangle hand goes to the hip (bridge 3, pictures 10 to 19). STOMP! mouth.'),
 part('holdc', 'holdc', 1.183, marks={'hit': {'f': 0}}, talk=TS('holdco'), action='C held: the far arm pointing ahead, the bangle hand on the hip (bridge 3, picture 19 held). STOMP! mouth to 2.7 s.'),
 part('land', 'land', .625, action='C to standing: the arm comes down, the stance narrows (bridge 4, pictures 0 to 14).'),
 part('holdi', 'holdi', .575, action='Standing, settled (bridge 4, picture 14 held).'),
]
for q in parts:
    if q.get('reuse') is None: q.pop('reuse', None)
def burst(at, n, h, dur): return [
 {'at': at, 'do': 'freeze', 'ms': 80, 'for_hit': n},
 {'at': at, 'do': 'sfx', 'sfx': 'ding'},
 {'at': at, 'do': 'foe', 'react': 'squash', 'for_hit': n},
 {'at': at, 'do': 'punch', 'zoom': 1.08 if n < 3 else 1.12, 'on': 'target', 'in': 0.05, 'hold': 0.15, 'out': 0.25},
 {'at': at, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'target', 'h': h, 'dur': dur}]
steps = [{'at': 0.6, 'do': 'say', 'kind': 'hip_pop'}, {'at': 1.3, 'do': 'say', 'kind': 'hip_wave'}, {'at': 2.2, 'do': 'say', 'kind': 'hip_stomp'}]
steps += burst(0.6, 1, .55, .3) + burst(1.4, 2, .6, .3) + burst(2.2, 3, .9, .4)
steps += [{'at': 2.2, 'do': 'shake', 'amp': 6, 'dur': 0.3}, {'at': 2.2, 'do': 'sfx', 'sfx': 'step'}, {'at': 2.2, 'do': 'status'}, {'at': 1.75, 'do': 'sfx', 'sfx': 'whoosh'}]
steps.sort(key=lambda s: s['at'])
live = {'body': {'motion': 'strike'}, 'timing': {'budget': 5.0, 'impactMs': 2200, 'hitStop': 3}, 'stage': {'steps': []}, 'effects': [],
 'assembly': {'assembling': False, 'budget': 5.0, 'parts': parts,
  'timing': {'approach': 'stay', 'hits': [0.6, 1.4, 2.2], 'settle': 0, 'tailSec': 0, 'spark': False},
  'stage': {'objects': {}, 'steps': steps}}}
old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
rev = (old['rev'] + 1) if old else 1
d = {'v': 1, 'id': ID, 'rev': rev, 'live': live, 'draft': None, 'finished': None,
 'log': (old['log'] if old else []) + [{'rev': rev, 'at': '2026-12-11T19:30:00Z', 'by': 'claude', 'what': "hipkf3 (Tom 12-11 11:30): Hip-Hop Isolation Pop on Tom's four bridges, on her spot: lead, bridge 1 0.2 to 0.6 s, bridge 2 (try 2) 0.7 to 1.4 s, bridge 3 landing on beat 3 at 2.2 s and C held, bridge 4 3.8 to 5.0 s; three hits at 0.6, 1.4 and 2.2 s (hit stop, ding, squash, punch-in, painted burst), the stomp shakes the ground; Pop! Wave! STOMP! as three lines (not recorded), STOMP! mouth swap; 10 parts, no prop."}]}
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', rev)
