#!/usr/bin/env python3
"""tools/polish/nts_wire.py (rosekf5e, card c-rosekf5, 2026-12-11): wire Rose's Nerds Toss (nts, live id the_floor_is_lava, Candy Crusher Skill 2, 5.0 s) onto Tom's keyframe bridges (baked by
tools/clip-bake/nts_bake.py), free. Edits data/moves/move-the-floor-is-lava.json in place (rev + 1), then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Tom 12-11 (01:49 and 07:59): keep every nerdstoss5 effect (the three flying Nerds, the candy pops, the sounds, the freezes, the knock-backs, the shake) and the four spoken lines; replace the
old take and toss clips. Timeline, body seconds (speeds: b1 2.41x, tosses 2.5x, pull-backs 4x, put-away 3x):
  0.000 to 0.380 present  standing to A: the box comes out from behind her back; "Have some Nerds!" starts at 0.05 s on closed-smile A (no open-mouth A exists)
  0.380 to 1.200 holda    A held
  1.200 to 1.450 toss1    A to B: the lean and the toss; the grape Nerd leaves her fingers at 1.317 s (picture 7)
  1.450 to 2.070 holdb1a  B held on the B / Bopen mouth swap: the end of "Have some Nerds!" ("Nerds!", voiced 1.6 to 2.05 s)
  2.070 to 2.420 holdb1b  B held: "Grape!" said at 1.82 s, voiced 2.07 to 2.32 s (after "Nerds!", never over it); the grape Nerd lands at 1.737 s
  2.420 to 2.576 back1    the toss backward, B to A
  2.576 to 2.826 toss2    the strawberry Nerd leaves at 2.693 s; "Strawberry!" is said at 2.45 s so its voiced part (0.4 to 1.0 s of the clip) falls on the hold
  2.826 to 3.520 holdb2   B held, mouth swap
  3.520 to 3.676 back2
  3.676 to 3.926 toss3    the lemon Nerd leaves at 3.793 s; "Lemon!" said at 3.55 s (voiced 4.0 to 4.4 s)
  3.926 to 4.450 holdb3   B held, mouth swap; the third Nerd's bigger pop and shake land inside it
  4.450 to 4.606 back3
  4.606 to 4.912 putaway  A to standing: the first clip backward, the box goes behind her back
  4.912 to 5.000          standing (the last picture held)
Anchors, rows left of her middle and rows above her feet at 0.1029 rows per picture pixel of the 768 x 1344 frame (middle x 416, feet row 1160): the box on picture 21 of bridge 1 (A) is at
pixels (260, 830); it comes out from behind her back at (190, 840); the Nerd leaves her fingers on picture 7 of bridge 2 where the cloud of Nerds sits (centre pixel (142, 422))."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-the-floor-is-lava.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']; A = L['assembly']
SC, MX, FY = 0.1029, 416, 1160
pt = lambda x, y: [round((MX - x) * SC, 1), round((FY - y) * SC, 1)]
B1, HA, B2, HELD = 917, 542, 625, 83            # baked clip lengths, ms
TOSS, BACK, PUT = 0.25, 0.157, 0.306
T = {}
t = 0.0
def add(k, dur): 
    global t
    T[k] = (round(t, 3), round(t + dur, 3)); t = round(t + dur, 3)
add('present', 0.38); add('holda', 0.82)
add('toss1', TOSS); add('holdb1a', 0.62); add('holdb1b', 0.35); add('back1', BACK)
add('toss2', TOSS); add('holdb2', 0.694); add('back2', BACK)
add('toss3', TOSS); add('holdb3', 0.524); add('back3', BACK)
add('putaway', PUT)
TAIL = round(5.0 - t, 3)
sp = lambda ms, sec: round(ms / (sec * 1000), 4)
dur = lambda k: round(T[k][1] - T[k][0], 3)
def lip(line, sec, start, say, windows, k):
    return {'line': line, 'sec': sec, 'hold': dur(k), 'toggle': 0.1, 'skip': round(T[k][0] - say, 3), 'trim': True, 'windows': windows}
SAY = {'have': 0.05, 'grape': 1.82, 'strawberry': 2.45, 'lemon': 3.55}
parts = [
 {'id': 'present', 'clip': 'rose_nts_b1', 'budget': dur('present'), 'at': 'home', 'pad': 0, 'speed': sp(B1, dur('present')), 'first': 'hero', 'marks': {'start': {'f': 0}, 'box': {'f': 0.28}},
  'action': 'Standing to A: from behind her back her far hand brings out the open box of Nerds and holds it at her waist, her near hand on its side (bridge nts1, pictures 0 to 21).'},
 {'id': 'holda', 'clip': 'rose_nts_holda', 'budget': dur('holda'), 'at': 'home', 'pad': 0, 'speed': sp(HA, dur('holda')), 'action': 'A held, the box at her waist, closed-smile face: Have some Nerds! is said over it (bridge nts1, picture 21 held).'},
]
for n in (1, 2, 3):
    parts.append({'id': 'toss%d' % n, 'clip': 'rose_nts_b2', 'budget': dur('toss%d' % n), 'at': 'home', 'pad': 0, 'speed': sp(B2, dur('toss%d' % n)), 'marks': {'start': {'f': 0}, 'release': {'pic': 7}}, 'reuse': 'toss1' if n > 1 else None,
                  'action': 'A to B: she leans onto her front knee and her far hand swings forward at shoulder height with the Nerd leaving her fingers at picture 7; the box stays at her waist (bridge nts2, pictures 0 to 14).'})
    if n == 1:
        parts.append({'id': 'holdb1a', 'clip': 'rose_nts_held', 'budget': dur('holdb1a'), 'at': 'home', 'pad': 0, 'lipsync': lip('rose|Have some Nerds!', 2.64, 0, SAY['have'], [[1.5, 1.55], [1.6, 2.05]], 'holdb1a'),
                      'action': 'B held, her far hand open and empty: the end of Have some Nerds! on the nts-B / nts-Bopen mouth swap, ending closed.'})
        parts.append({'id': 'holdb1b', 'clip': 'rose_nts_held', 'budget': dur('holdb1b'), 'at': 'home', 'pad': 0, 'lipsync': lip('rose|Grape!', 1.12, 0, SAY['grape'], [[0.25, 0.5]], 'holdb1b'),
                      'action': 'B held: Grape! on the nts-B / nts-Bopen mouth swap, ending closed.'})
    else:
        w = {'2': ('rose|Strawberry!', 1.52, [[0.4, 1.0]], 'strawberry'), '3': ('rose|Lemon!', 1.44, [[0.45, 0.85]], 'lemon')}[str(n)]
        parts.append({'id': 'holdb%d' % n, 'clip': 'rose_nts_held', 'budget': dur('holdb%d' % n), 'at': 'home', 'pad': 0, 'lipsync': lip(w[0], w[1], 0, SAY[w[3]], w[2], 'holdb%d' % n),
                      'action': 'B held: %s on the nts-B / nts-Bopen mouth swap, ending closed.' % w[0].split('|')[1]})
    parts.append({'id': 'back%d' % n, 'clip': 'rose_nts_b2', 'reuse': 'toss1', 'reverse': True, 'budget': dur('back%d' % n), 'at': 'home', 'pad': 0, 'speed': sp(B2, dur('back%d' % n)),
                  'action': 'B to A: the toss played backward, she stands up with the box at her waist.'})
parts.append({'id': 'putaway', 'clip': 'rose_nts_b1', 'reuse': 'present', 'reverse': True, 'budget': dur('putaway'), 'at': 'home', 'pad': TAIL, 'speed': sp(B1, dur('putaway')), 'marks': {'start': {'f': 0}, 'gone': {'f': 0.65}},
              'action': 'A to standing: the first clip backward, the box goes behind her back; she stands for the last moments.'})
for q in parts:
    if q.get('reuse') is None: q.pop('reuse', None)
A['parts'] = parts
A['budget'] = 5.0
st = A['stage']; st['anchors'] = {'pocket': pt(190, 840), 'box': pt(260, 830), 'refill': pt(260, 830)}
for s in st['steps']:
    at = s.get('at')
    if at == 'present.box': s['at'] = 0.1
    elif at == 'present.start' and s.get('do') == 'say': s['at'] = SAY['have']
    elif s.get('do') == 'say' and s.get('kind') == 'nerds_grape': s['at'] = SAY['grape']
    elif s.get('do') == 'say' and s.get('kind') == 'nerds_strawberry': s['at'] = SAY['strawberry']
    elif s.get('do') == 'say' and s.get('kind') == 'nerds_lemon': s['at'] = SAY['lemon']
L['body'] = {'motion': 'strike', 'hand': pt(142, 422)}
d['rev'] += 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T09:30:00Z', 'by': 'claude', 'what': "rosekf5e (Tom 12-11 01:49 and 07:59): Nerds Toss on Tom's keyframe bridges nts1 and nts2 (despeckled) and the stills nts-B and nts-Bopen: 13 parts over 5.0 s (present, holda, three tosses each followed by a B hold on the B / Bopen mouth swap and a backward toss, then the put-away). The old take and toss clips are gone. Every nerdstoss5 effect is as it was: the three Nerds, pops, sounds, freezes, knock-backs, the shake, the Toasty and Dazzled gold; the four lines are the same, 'Grape!' now said at 1.82 s (after 'Nerds!' ends) instead of at the landing, 'Strawberry!' and 'Lemon!' 0.22 s before their toss's release so their voiced part falls on the hold."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'sum', round(sum(x['budget'] + x['pad'] for x in parts), 3), 'tail', TAIL)
for k, v in T.items(): print(k, v)
print('releases', [round(T['toss%d' % n][0] + 7 / 24 / (15 / 24 / TOSS), 3) for n in (1, 2, 3)])
