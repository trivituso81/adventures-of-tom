#!/usr/bin/env python3
"""tools/polish/kc_wire.py (kfkc2, card c-polishloop6): wire Konami Code onto Tom's own keyframe bridges (kc1 to kc4), free.
Rewrites the clip speeds, the pump cut, the floor controller (the new flat picture drawn in floor perspective: roll keys carry sy) and the ten step-outs of data/moves/move-konami-code.json,
then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
The step-outs: hop k lands at the end of hop k on its button. The hop clip travels sideways inside the video (kc2: A to A2), so a forward hop lands c_A2 game px to the right of where a backward hop lands (c_A),
measured on the baked frames (feet cluster centre against the standing figure's, 768 px video, 0.1428 game px per video px); each step-out slides by the opposite amount, so every landing sits in the middle of its pad.
  px_k = rest0 * SC + c_k - relx_k   relx_k = (u_k - 257) * ps    py_k = 33 * SC - (227 - v_k) * ps * sy     (SC 1.14356 and TH 116.64: the reel's fight at 951 x 648; ps = TH * size.h / 227)
Usage (repo root): python3 -I tools/polish/kc_wire.py [--sy 0.55] [--h 0.65] [--rest 101] [--rest1 -18]"""
import json, os, sys, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap = argparse.ArgumentParser(); ap.add_argument('--sy', type=float, default=.55); ap.add_argument('--h', type=float, default=.65); ap.add_argument('--rest', type=float, default=101); ap.add_argument('--rest1', type=float, default=-18)
A = ap.parse_args()
SC, TH, PW, PH = 1.14356, 116.64, 514, 227
C_A, C_A2 = -1.9, 10.6                        # landing offsets of the hop's two ends, game px (right is plus)
# button centres in the baked picture (514 x 227): D-pad centre, up, down, left, right arms, B and A
BTN = {'dpad': (102.5, 101.5), 'up': (102.5, 75), 'down': (102.5, 129), 'left': (66.5, 101.5), 'right': (131, 101.5), 'B': (357.5, 125), 'A': (424, 125)}
ps = TH * A.h / PH; ybot = -A.rest1 * SC
SEQ = [('hopon', 'dpad', C_A)] + [('hop%d' % (i + 1), b, C_A2 if (i + 1) % 2 else C_A) for i, b in enumerate(['up', 'up', 'down', 'down', 'left', 'right', 'left', 'right', 'B', 'A'])]
def stepout(at, b, c):
    u, v = BTN[b]; relx = (u - PW / 2) * ps
    return {'at': round(at, 2), 'do': 'stepout', 'px': round(A.rest * SC + c - relx), 'in': 0.3, 'py': round(ybot - (PH - v) * ps * A.sy)}
if __name__ == '__main__':
    p = os.path.join(ROOT, 'data', 'moves', 'move-konami-code.json'); d = json.load(open(p, encoding='utf-8')); L = d['live']; asm = L['assembly']
    clip = {'hopon': (1.083, .3), 'victory': (1.25, .8), 'down': (1.0, 1.0)}      # native seconds of the baked clip, budget
    for q in asm['parts']:
        if q['id'] in clip: q['speed'] = round(clip[q['id']][0] / clip[q['id']][1], 4)
        if q['id'] in ('pump1', 'pump2'):
            q['cut'] = {'n': 30, 'lo': 12, 'hi': 26, 'parts': [{'from': 0, 'to': 29, 'speed': 1, 'hold': 0}]}; q['speed'] = round(.625 / .675, 4)
    for q in asm['parts']:
        if q['id'] == 'lives': q['budget'] = .55; q['speed'] = round(1.0323 * .65 / .55, 4)   # kfkc3 (L12): the arms start down at 7.90 s
        if q['id'] == 'down': q['budget'] = .7; q['speed'] = round(1.0 / .7, 4)   # standing by 8.48 s
        if q['id'] == 'home': q['budget'] = 1.15; q['speed'] = round(1.2827 * .75 / 1.15, 4)
    for s_ in asm['stage']['steps']:
        if s_.get('asset') == 'tom/staticwave': s_['dx'] = 20   # kfkc3 (L8): the wave stays inside the left screen edge (was -60)
    st = asm['stage']; steps = st['steps']; new = []; first = True
    for s in steps:
        if s['do'] == 'stepout' and s['at'] < 8:
            if first:
                first = False
                for k, (pid, b, c) in enumerate(SEQ): new.append(stepout(.6 if k == 0 else .9 + .37 * (k - 1), b, c))
                relx = 0; new.append({'at': 5.0, 'do': 'stepout', 'px': round(A.rest * SC + .4), 'in': 0.25, 'py': round(ybot - (PH - 100) * ps * A.sy)})   # kfkc3 (L8): under the negative flash he steps to the middle of the controller, away from the family
                new.append({'at': 8.0, 'do': 'stepout', 'px': 0, 'in': 0.3, 'py': 0})   # kfkc3 (L12): he walks home while the arms come down, before the controller clears
            continue
        if s.get('id') == 'pad':
            s['rest'] = [A.rest, A.rest1]
            s['keys'] = [{'t': 0, 'x': 0, 'y': 300, 'a': 1, 'sy': A.sy}, {'t': 0.3, 'x': 0, 'y': 0, 'a': 1, 'ease': 'in', 'sy': A.sy}, {'t': 7.95, 'x': 0, 'y': 0, 'a': 1, 'sy': A.sy}, {'t': 8.2, 'x': 0, 'y': 0, 'a': 0, 'sy': A.sy}]   # kfkc3 (L12): it clears by 8.4 s (the roll starts at 0.2), not 9.55
        new.append(s)
    st['steps'] = new
    st['objects']['tom/floorpad'].update({'size': {'h': A.h}, 'words': 'a giant retro game controller lying flat on the floor, with a D-pad, B and A buttons'})
    left = A.rest * SC + 112 * 0                  # nothing else here: the wave leaves from the pad's far edge, set below
    st['anchors']['padedge'] = [round((A.rest * SC + PW / 2 * ps) / SC), round(-(ybot - PH * ps * A.sy / 2) / SC)]
    L['assembly'] = asm; d['rev'] = d['rev'] + 1
    d['log'].append({'at': '2026-12-10', 'who': 'claude', 'what': 'kfkc3 (free): the controller is 0.65 and 18 rows up, Tom lands further from the family, the wave dx +20, he steps to the middle of the controller under the flash, the arms are down by 8.48 s and the controller clears by 8.55 s; kfkc2: wired on Tom\'s keyframe bridges kc1 to kc4 (free): the seven clips rebaked, speeds and the pump cut set, the floor controller is his flat picture drawn at sy %.2f, the ten step-outs put each landing in the middle of its pad (the hop travels about 12.5 game px sideways between A and A2).' % A.sy})
    json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
    print('pad drawn %.0f x %.0f px; steps:' % (PW * ps, PH * ps * A.sy)); [print(' ', x) for x in new if x['do'] == 'stepout']; print('padedge', st['anchors']['padedge'])
