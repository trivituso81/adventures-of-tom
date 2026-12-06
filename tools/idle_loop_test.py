#!/usr/bin/env python3
"""tools/idle_loop_test.py: the nine family idles keep one breath and one blink rhythm (idlerate1, 2026-12-05), and so do the nine guard idles (guardidlerate1).

  python3 -I tools/idle_loop_test.py          fast checks (no picture work): the stored schedules and sequences, the installed clip files, the engine; standing idles, then guard idles
  python3 -I tools/idle_loop_test.py --measure   also play every installed idle for 120 s with tools/idle_rate.py (about 10 minutes) and check the table

Checks: L1 the schedule file (gaps between blink starts 3.2 to 4.8 s apart from the double's inner gap, all different, one double per loop, any two blink starts of any
two people at least 150 ms apart); L2 each stored sequence is 20 s of positive times; L3 each installed idle is a forward-only 20 s loop built from that sequence;
L4 engine/b3-clips.js plays the nine without a slot shift and engine/clips.js shares repeated pictures; L5 (--measure) every idle 15 breaths a minute (14 to 16),
gaps 3 to 5 s, blinks 0.14 to 0.25 s long, every person's blinks within the table."""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PEOPLE = ['tom', 'tnb', 'rose', 'amy', 'olivia', 'grace', 'deedee', 'boppy', 'justin']
bad = []
LOOP = 20000
LEN = {'grace': 15740}   # graceidle1b: Grace's standing loop is her upload's own pictures in order, four blinks in 15.74 s (a blink every 3.9 s); her guard idle is a 20 s loop like the rest


def check(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what)
    if not ok: bad.append(what)


def idles(guard):
    tag = 'guard ' if guard else ''; suf = '-guardidle' if guard else '-idle'; sdir = 'idle_loop_guard' if guard else 'idle_loop'
    sch = json.load(open(os.path.join(ROOT, 'tools', 'idle_schedule_guard.json' if guard else 'idle_schedule.json')))
    allon = []
    for p in PEOPLE:
        s = sch['people'][p]; on = sorted(t for t, k in s['ev']); allon += [(t, p) for t in on]
        gaps = [(on[(i + 1) % len(on)] - on[i]) % LOOP for i in range(len(on))]
        inner = [g for g in gaps if g < 1200]; norm = sorted(g for g in gaps if g >= 1200)
        check(len(inner) == 1 and 3200 <= norm[0] and norm[-1] <= 4800 and all(b - a >= 50 for a, b in zip(norm, norm[1:])),
              'L1 %s%s: %d blinks a loop, one double, other gaps %d to %d ms, all different' % (tag, p, len(on), norm[0], norm[-1]))
        if guard: check(on[0] >= 1000, 'L1 guard %s: the first blink comes %d ms after the rise ends (at least 1000)' % (p, on[0]))
    allon.sort(); close = min(((allon[(i + 1) % len(allon)][0] - allon[i][0]) % LOOP) for i in range(len(allon)))
    check(close >= (100 if guard else 150), 'L1 %sthe two closest blink starts of anyone are %d ms apart (at least %d)' % (tag, close, 100 if guard else 150))
    for p in PEOPLE:
        sq = json.load(open(os.path.join(ROOT, 'tools', sdir, p + '.json')))
        check(len(sq['frames']) == len(sq['ms']) and min(sq['ms']) > 0 and sum(sq['ms']) == (LEN.get(p, LOOP) if not guard else LOOP), 'L2 %s%s: sequence of %d pictures adds up to %d ms' % (tag, p, len(sq['frames']), sum(sq['ms'])))
        if guard: check(sq['frames'][0] == 0, 'L2 guard %s: the loop starts on video frame 0, the pose the guard rise ends on' % p)
        js = open(os.path.join(ROOT, 'data', 'clips', p + suf + '.js'), encoding='utf-8').read()
        d = json.loads(js[js.index('{', js.index('bclipDefine')):js.rindex('}') + 1])
        check(d['dur'] == (LEN.get(p, LOOP) if not guard else LOOP) and d.get('wrap') == 1 and d['n'] == len(sq['frames']) and '(--seq)' in js, 'L3 %s%s: installed idle is the %d-picture forward-only 20 s loop' % (tag, p, d['n']))


idles(False); idles(True)
b3 = open(os.path.join(ROOT, 'engine', 'b3-clips.js'), encoding='utf-8').read(); cl = open(os.path.join(ROOT, 'engine', 'clips.js'), encoding='utf-8').read()
check(all(re.search(r'B3C_IDLE_SET=\{[^}]*\b%s:1' % p, b3) for p in PEOPLE) and 'B3C_IDLE_SET[u.id]?0:u.slot*700' in b3, 'L4 the nine idles play with no party slot shift')
check('shown[key]' in cl, 'L4 repeated pictures of a loop share one frame (engine/clips.js)')
if '--measure' in sys.argv:
    for guard in (False, True):
        env = dict(os.environ, IDLE_MODE='guard') if guard else dict(os.environ)
        r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'idle_rate.py')], capture_output=True, text=True, cwd=ROOT, env=env).stdout; print(r)
        for line in r.splitlines()[1:]:
            c = [x.strip() for x in line.split('|')]
            if len(c) < 11: continue
            bpm, gmin, gmax, ln = float(c[2]), float(c[6]), float(c[7]), float(c[8])
            check(14 <= bpm <= 16 and 3.0 <= gmin and gmax <= 5.0 and 0.14 <= ln <= 0.25, 'L5 %s%s: %.1f breaths a minute, gaps %.2f to %.2f s, blink %.2f s' % ('guard ' if guard else '', c[0], bpm, gmin, gmax, ln))
print('\n%d check(s) failed' % len(bad) if bad else '\nall idle loop checks passed'); sys.exit(1 if bad else 0)
