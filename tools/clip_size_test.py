#!/usr/bin/env python3
"""gracefit1 (Tom 2026-12-06: Grace changes size between her idle and her guard): a person is the same size in every battle clip they play.

Every body clip is baked so the STANDING figure is as many sprite rows tall as the person's own battle idle (tools/clip-bake/bake_clip.py --fig-rows),
and the game draws all of a person's clips at one scale, so the number of rows is the size on screen. This reads data/clips/<id>-<state>.js and checks,
for every person with an idle clip, that the standing picture of their guard (first picture and last) and of their hit, dodge and run clips is within 3 percent
of the median figure height of their idle loop. The guard idle is not checked against the idle: the stance bends the knees (the join with the guard's pose
is what guardidle_test.py and the rise pose check cover).

KNOWN are people whose guard is still baked at the wrong size, found by the same measure in the running game on 2026-12-06 (Rose +17.5 percent (fixed by stdanim2c's new guard),
Boppy +47.8, Justin -47, Olivia -53). They are listed with their card; the test FAILS when one of them is now within 3 percent (remove it from KNOWN)
so the list only ever shrinks. Usage (repo root): python3 tools/clip_size_test.py   prints FAILS: [] when all pass."""
import json, os, re, statistics, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TOL = .03
KNOWN = {'boppy': 'c-gracefit2', 'justin': 'c-gracefit2', 'olivia': 'c-gracefit2'}
fails, known_seen = [], {}

def clip(person, state):
    p = os.path.join(R, 'data', 'clips', '%s-%s.js' % (person, state))
    if not os.path.exists(p): return None
    return json.loads(re.search(r'bclipDefine\("[^"]+",(\{.*\})\);', open(p, encoding='utf-8').read(), re.S).group(1))

def rows(D, i): return D['rects'][i][3] / D['k']

FAMILY = ['tom', 'tnb', 'grace', 'rose', 'amy', 'deedee', 'boppy', 'justin', 'olivia']   # monsters are other kinds of clip
people = [w for w in FAMILY if os.path.exists(os.path.join(R, 'data', 'clips', '%s-idle.js' % w))]
for who in people:
    I = clip(who, 'idle'); G = clip(who, 'guard')
    if not I: continue
    idle = statistics.median(r[3] for r in I['rects']) / I['k']
    checks = []
    if G: checks += [('guard first', rows(G, 0)), ('guard last', rows(G, G['n'] - 1))]
    for st in ('hit', 'dodge', 'run'):
        D = clip(who, st)
        if D: checks.append((st, rows(D, 0)))
    bad = [(n, v) for n, v in checks if abs(v / idle - 1) > TOL]
    if who in KNOWN:
        known_seen[who] = bad
        if not bad: fails.append('%s is within %d%% now: remove it from KNOWN (%s)' % (who, TOL * 100, KNOWN[who]))
        continue
    for n, v in bad: fails.append('%s %s is %.1f rows tall, idle is %.1f (%+.1f%%)' % (who, n, v, idle, (v / idle - 1) * 100))
for who in KNOWN:
    if who not in known_seen: fails.append('%s is in KNOWN but has no idle clip' % who)
print('checked', len(people), 'people; known faults', ', '.join('%s (%s)' % (w, c) for w, c in KNOWN.items()))
print('FAILS:', fails)
sys.exit(1 if fails else 0)
