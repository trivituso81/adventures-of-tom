#!/usr/bin/env python3
"""tools/clip-bake/std_deedee_bake.py (stdanimdeedeew, card c-stdanim-deedee-wire, 2026-12-11): bake Deedee's standard battle states for ONE Vibe (cook = Home Cook, Vibe deedee_cook; neat = Neat Freak, deedee_neat; nurse = School Nurse "Registered Nut", deedee_nurse)
from her keyframe clips (H3 Max, Bria v3 cut-out; studio_matte.py keys them). Same recipe as std_grace_bake.py (stdanim5w), std_rosecozy_bake.py and std_tom_bake.py, with the clip owner 'deedee' and --fig-rows 99 (the guardidle bake of Deedee used 99).
Sources: art/raw/clips/std-deedee-<cook|neat|nurse>-<code>-<t> (.mp4 + cutout/...-bria.webm). Clip ids deedee_<cook|neat|nurse>_std_<state>:
  idle, hit, dodge, give, cast, levelup, victory, ko (ko1 then ko2), guard, guardidle, run (runab then runba), runstart and tired (baked, not wired): exactly as in std_grace_bake.py.
Home Cook ko1 to ko2 join (Tom 12-11 18:32, free scale fix): Home Cook's ko2 starts from koa.png, whose kneeling figure is 1/0.93 = 7.5% bigger than the ko1 end frame (koa-ko1fit.png, 0.93). The ratio r = (ko1 last picture height) / (ko2 first picture height) is MEASURED
on the keyed frames (0.930); each ko2 picture i is scaled about its lowest row and its horizontal middle by r + (1 - r) x smoothstep(i / 12), so ko2 starts at ko1's size and is back at its own size by picture 12 (no pop on the join). Neat Freak and School Nurse already join at 1.00 and are not scaled.
Usage (repo root): python3 -I tools/clip-bake/std_deedee_bake.py <cook|neat|nurse> <frames dir with <code>/k0001.png from studio_matte.py frames>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
TAG = 'stdanimdeedeew'; FLOOR = None; SEAT = None   # both measured per Vibe from the guard clip's standing figure and ko2's last picture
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
def high(a):
    m = ~((a[..., 0] > 250) & (a[..., 1] < 5) & (a[..., 2] > 250)); r = np.where(m.any(1))[0]; return int(r.max()) + 1 - int(r.min()) if len(r) else 0
def scale_feet(a, s):
    """Scale one keyed picture by s about its lowest row and its horizontal middle (premultiplied, so no magenta fringe); the result is keyed again."""
    if abs(s - 1) < 1e-4: return a
    m = ~((a[..., 0] > 250) & (a[..., 1] < 5) & (a[..., 2] > 250)); ys, xs = np.where(m); y1 = int(ys.max()) + 1; cx = (int(xs.min()) + int(xs.max()) + 1) / 2.0
    pm = np.zeros(a.shape[:2] + (4,), np.float32); pm[..., :3] = a * m[..., None]; pm[..., 3] = m * 255.0
    H, W = m.shape; M = np.array([[1 / s, 0, cx - cx / s], [0, 1 / s, y1 - y1 / s]], np.float32)
    import cv2
    r = cv2.warpAffine(pm, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
    al = r[..., 3]; keep = al > 127; o = np.empty_like(a); o[...] = (255, 0, 255)
    o[keep] = np.clip(r[..., :3][keep] / (al[keep, None] / 255.0), 0, 255).astype(np.uint8); return o
def put(out, part, fr, step):
    while (len(fr) - 1) % step: fr = fr + [fr[-1]]
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(fr): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')
    return len(fr)
def bake(out, part, cid, kind, n, step, stand, what, extra=()):
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'deedee', '--first', '0', '--last', str(n - 1), '--step', str(step), '--fps', '24',
                    '--kind', kind, '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/std_deedee_bake.py; Deedee's keyframe clips, Bria v3 cut-out)", *extra], check=True, cwd=ROOT)
if __name__ == '__main__':
    V = sys.argv[1]; assert V in ('cook', 'neat', 'nurse'); d = os.path.abspath(sys.argv[2]); out = os.path.join(d, '_baked'); stand = f'{d}/guard/k%04d.png:0'; P = f'deedee_{V}_std_'
    F = {c: frames(d, c) for c in 'idle guard guardidle hit dodge ko1 ko2 victory levelup runstart runab runba give cast tired'.split()}
    FLOOR = low(F['guard'][0]); SEAT = FLOOR - low(F['ko2'][-1]); print('standing feet row', FLOOR, 'ko2 seat gap', SEAT)
    def groundf(fr): return [up(a, max(0, low(a) - FLOOR)) for a in fr]
    R = high(F['ko1'][-1]) / float(high(F['ko2'][0])); R = 1.0 if abs(R - 1) < 0.02 else R; print('ko1 last / ko2 first height ratio', round(R, 3), '(scale ease applied)' if R != 1.0 else '(already seamless)')
    def fit(i, a): u = min(1.0, i / 12.0); return scale_feet(a, R + (1 - R) * u * u * (3 - 2 * u))
    ko1 = groundf(F['ko1']); ko2 = []
    for i, a in enumerate(F['ko2'][1:], 1):
        a = fit(i, a); t = min(1.0, i / 8); e = t * t * (3 - 2 * t); ko2.append(up(down(a, max(0, min(int(round(SEAT * e)), FLOOR - low(a)))), max(0, low(a) - FLOOR)))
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
