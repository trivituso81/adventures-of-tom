#!/usr/bin/env python3
"""tools/clip-bake/std_grace_bake.py (stdanim5w, card c-stdanim-gracewire, 2026-12-11): bake Grace's standard battle states for ONE Vibe (perf = Grace Performer, Vibe grace_stage; art = Grace Artist, Vibe grace_craft)
from her keyframe clips (H3 Max, Bria v3 cut-out; studio_matte.py keys them). Same recipe as std_rosecozy_bake.py (stdanim3e) and std_tom_bake.py (stdanim3), with Grace's figure size (--fig-rows 90, as every Grace clip: gbf, jhc, ovs, scb, gss, grace_ca_idle).
Sources: art/raw/clips/std-<graceperf|graceart>-<code>-t1 (.mp4 + -matte.webm). Clip ids grace_<perf|art>_std_<state> (owner grace):
  idle       the 4 s idle to idle loop (kind loop, wrap)
  hit, dodge, give, cast, levelup, victory  one clip each (kind state)
  ko         ko1 then ko2 (ko2 picture 0 is ko1's last, dropped); ko2 is lowered onto the floor line: its seat ends SEAT clip pixels above the standing feet row (measured from the guard clip's standing
             figure and ko2's last picture), so each ko2 picture is moved down by min(SEAT x ease, floor row minus that picture's lowest row), never below the floor; a ko1 or ko2 picture whose
             legs swing below the standing feet line is raised onto it, else the baker cuts the shoe (kind state, the game holds the last picture)
  guard      guard rise, 3 held pictures (guardidle), the rise played backward (kind guard); guardidle the held loop (kind loop, wrap)
  run        runab then runba (kind loop, wrap; a picture whose lowest foot is below the standing feet line is raised until it stands on the line); runstart is baked too (not wired)
  tired      the low-health loop (kind loop, wrap; not wired until a state exists for it)
Every clip is cut with --key exact and --stand from the guard clip's picture 0 (her standing outline), so all share one feet line. Pictures are every 2nd frame for clips of 39 or more frames (phone memory).
Usage (repo root): python3 -I tools/clip-bake/std_grace_bake.py <perf|art> <frames dir with <code>/k0001.png from studio_matte.py frames>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
TAG = 'stdanim5w'; FLOOR = None; SEAT = None   # both measured per Vibe from the guard clip's standing figure and ko2's last picture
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
def put(out, part, fr, step):
    while (len(fr) - 1) % step: fr = fr + [fr[-1]]
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(fr): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')
    return len(fr)
def bake(out, part, cid, kind, n, step, stand, what, extra=()):
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', str(step), '--fps', '24',
                    '--kind', kind, '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/std_grace_bake.py; Grace's keyframe clips, Bria v3 cut-out)", *extra], check=True, cwd=ROOT)
if __name__ == '__main__':
    V = sys.argv[1]; assert V in ('perf', 'art'); d = os.path.abspath(sys.argv[2]); out = os.path.join(d, '_baked'); stand = f'{d}/guard/k%04d.png:0'; P = f'grace_{V}_std_'
    F = {c: frames(d, c) for c in 'idle guard guardidle hit dodge ko1 ko2 victory levelup runstart runab runba give cast tired'.split()}
    FLOOR = low(F['guard'][0]); SEAT = FLOOR - low(F['ko2'][-1]); print('standing feet row', FLOOR, 'ko2 seat gap', SEAT)
    def groundf(fr): return [up(a, max(0, low(a) - FLOOR)) for a in fr]
    ko1 = groundf(F['ko1']); ko2 = []
    for i, a in enumerate(F['ko2'][1:], 1):
        t = min(1.0, i / 8); e = t * t * (3 - 2 * t); ko2.append(up(down(a, max(0, min(int(round(SEAT * e)), FLOOR - low(a)))), max(0, low(a) - FLOOR)))
    print('ko1 lowest rows (raised onto the line):', [low(a) for a in ko1[::6]], ' ko2 lowest rows after the move:', [low(a) for a in ko2[::6]], 'last', low(ko2[-1]))
    jobs = [('idle', P + 'idle', 'loop', F['idle'], 2, 'idle loop (4 s, idle to idle)', ('--wrap',)),
            ('hit', P + 'hit', 'state', F['hit'], 1, 'hit reaction'), ('dodge', P + 'dodge', 'state', F['dodge'], 1, 'dodge'),
            ('victory', P + 'victory', 'state', F['victory'], 2, 'victory'), ('give', P + 'give', 'state', F['give'], 2, 'give'), ('cast', P + 'cast', 'state', F['cast'], 2, 'cast'),
            ('levelup', P + 'levelup', 'state', F['levelup'], 2, 'level up'),
            ('ko', P + 'ko', 'state', ko1 + ko2, 2, 'knocked out: ko1 then ko2 lowered onto the floor line'),
            ('guardidle', P + 'guardidle', 'loop', F['guardidle'], 2, 'guard idle loop', ('--wrap',)),
            ('run', P + 'run', 'loop', groundf(F['runab'] + F['runba']), 1, 'run loop: runab then runba', ('--wrap',)),
            ('runstart', P + 'runstart', 'state', groundf(F['runstart']), 1, 'run start (not wired)'),
            ('tired', P + 'tired', 'loop', F['tired'], 2, 'tired loop (not wired)', ('--wrap',))]
    for j in jobs:
        part, cid, kind, fr, step, what = j[:6]; n = put(out, part, fr, step); bake(out, part, cid, kind, n, step, stand, what, j[6] if len(j) > 6 else ())
    g = F['guard']; fr = g + F['guardidle'][1:4] + g[::-1]; n = put(out, 'guard', fr, 2)
    bake(out, 'guard', P + 'guard', 'guard', n, 2, stand, 'guard: the rise, 3 held pictures, the rise backward', ('--rise-end', '38', '--lower-start', '42'))
    for a, b in (('runba', 'runab'), ('runab', 'runba'), ('idle', 'idle')):
        print('seam', a, '->', b, round(float(np.abs(F[a][-1].astype(int) - F[b][0].astype(int)).mean()), 2))
