#!/usr/bin/env python3
"""tools/clip-bake/std_roseprankster_bake.py (stdanim3f, card c-stdanim2, 2026-12-11): bake Rose's standard battle states from her keyframe clips (H3 Max, Bria cut-out; studio_matte.py keys them).
Sources: art/raw/clips/std-roseprankster-<code>-t1 (.mp4 + -matte.webm); Clip ids rose_prank_std_<state>:
  hit, dodge, victory, give, cast, levelup  one clip each (kind state)
  ko         ko1 then ko2 (ko2 picture 0 is ko1's last, dropped); ko2 is lowered onto the floor line: her seat ends 39 clip pixels (37 keyframe rows) above the standing feet row, so each ko2 picture is moved down by
             min(39 x ease, floor row minus that picture's lowest row), never below the floor (kind state, the game holds the last picture)
  guard      guard rise, 3 held pictures (guardidle), the rise played backward (kind guard); guardidle the held loop (kind loop, wrap)
  run        runab then runba (kind loop, wrap; a picture whose lowest foot is below the standing feet line, up to 26 px in the strides, is raised until it stands on the line, else the baker cuts the shoe); runstart is baked too (the start of a run; not wired)
  tired      the low-health loop (kind loop, wrap; not wired until a state exists for it)
Rose Prankster differences (stdanim3f): the standing feet row is 1159, same as Cozy (measured on the keyed guard picture 0), her ko2 already ends on it (1160) so the seat lowering does nothing, and ko1, ko2 and run pictures whose shoes swing below the line (up to 37 clip pixels in ko2, 34 in the strides) are raised onto it, else the baker cuts the shoes; levelup is t1 (fist above the head, no clipping, checked).
Every clip is cut with --key exact and --stand from the guard clip's picture 0 (her standing outline), so all share one feet line. Pictures are every 2nd frame for clips of 39 or more frames (phone memory).
Usage (repo root): python3 -I tools/clip-bake/std_roseprankster_bake.py <frames dir with <code>/k0001.png from studio_matte.py frames>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
TAG = 'stdanim3f'; FLOOR = 1159; SEAT = 39
load = lambda p: np.array(Image.open(p).convert('RGB'))
def frames(d, c): return [load(p) for p in sorted(glob.glob(f'{d}/{c}/k*.png'))]
def low(a):
    m = ~((a[..., 0] > 250) & (a[..., 1] < 5) & (a[..., 2] > 250)); r = np.where(m.any(1))[0]; return int(r.max()) + 1 if len(r) else 0
def down(a, s):
    if s <= 0: return a
    o = np.empty_like(a); o[:s] = (255, 0, 255); o[s:] = a[:-s]; return o
def up(a, s):
    if s <= 0: return a
    o = np.empty_like(a); o[-s:] = (255, 0, 255); o[:-s] = a[s:]; return o
def ground(fr): return [up(a, max(0, low(a) - FLOOR)) for a in fr]   # run pictures whose lowest foot is below the standing feet line (the baker cuts there) are raised until it stands on that line
def put(out, part, fr, step):
    while (len(fr) - 1) % step: fr = fr + [fr[-1]]
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(fr): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')
    return len(fr)
def bake(out, part, cid, kind, n, step, stand, what, extra=()):
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', str(step), '--fps', '24',
                    '--kind', kind, '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/std_roseprankster_bake.py; Rose Prankster's keyframe clips, Bria cut-out)", *extra], check=True, cwd=ROOT)
if __name__ == '__main__':
    d = os.path.abspath(sys.argv[1]); out = os.path.join(d, '_baked'); stand = f'{d}/guard/k%04d.png:0'
    F = {c: frames(d, c) for c in 'idle guard guardidle hit dodge ko1 ko2 victory levelup runstart runab runba give cast tired'.split()}
    ko2 = []
    for i, a in enumerate(F['ko2'][1:], 1):
        t = min(1.0, i / 8); e = t * t * (3 - 2 * t); ko2.append(ground([down(a, max(0, min(int(round(SEAT * e)), FLOOR - low(a))))])[0])
    print('ko2 lowest rows after the move:', [low(a) for a in ko2[::6]], 'last', low(ko2[-1]))
    jobs = [('idle', 'rose_prank_std_idle', 'loop', F['idle'], 2, 'idle loop (SILLY shirt)', ('--wrap',)), ('hit', 'rose_prank_std_hit', 'state', F['hit'], 1, 'hit reaction'), ('dodge', 'rose_prank_std_dodge', 'state', F['dodge'], 1, 'dodge'),
            ('victory', 'rose_prank_std_victory', 'state', F['victory'], 2, 'victory'), ('give', 'rose_prank_std_give', 'state', F['give'], 2, 'give'), ('cast', 'rose_prank_std_cast', 'state', F['cast'], 2, 'cast'),
            ('levelup', 'rose_prank_std_levelup', 'state', F['levelup'], 2, 'level up (Rose Prankster, first try)'),
            ('ko', 'rose_prank_std_ko', 'state', ground(F['ko1']) + ko2, 2, 'knocked out: ko1 then ko2 lowered onto the floor line'),
            ('guardidle', 'rose_prank_std_guardidle', 'loop', F['guardidle'], 2, 'guard idle loop', ('--wrap',)),
            ('run', 'rose_prank_std_run', 'loop', ground(F['runab'] + F['runba']), 1, 'run loop: runab then runba', ('--wrap',)),
            ('runstart', 'rose_prank_std_runstart', 'state', ground(F['runstart']), 1, 'run start (not wired)'),
            ('tired', 'rose_prank_std_tired', 'loop', F['tired'], 2, 'tired loop (not wired)', ('--wrap',))]
    for j in jobs:
        part, cid, kind, fr, step, what = j[:6]; n = put(out, part, fr, step); bake(out, part, cid, kind, n, step, stand, what, j[6] if len(j) > 6 else ())
    g = F['guard']; fr = g + F['guardidle'][1:4] + g[::-1]; n = put(out, 'guard', fr, 2)
    bake(out, 'guard', 'rose_prank_std_guard', 'guard', n, 2, stand, 'guard: the rise, 3 held pictures, the rise backward', ('--rise-end', '38', '--lower-start', '42'))
    for a, b in (('runba', 'runab'), ('runab', 'runba')):
        print('seam', a, '->', b, round(float(np.abs(F[a][-1].astype(int) - F[b][0].astype(int)).mean()), 2))
