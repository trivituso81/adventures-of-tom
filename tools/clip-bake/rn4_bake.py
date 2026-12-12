#!/usr/bin/env python3
"""tools/clip-bake/rn4_bake.py (deedeekf7, card c-deedeekf7, 2026-12-11): bake the body clips of Deedee's four Registered Nut moves, Alcohol-Swab Wipe (asw), Cherry-Cup Liquid
Medicine (ccm), Warm-Blanket Triage Ward (wbt) and To the Moon & Back (tmb), from Tom's 11 passed H3 Max bridges (claude/studio/rn4-bridges-run1.md), each trimmed to its moving pictures
(art/raw/clips/<bridge>-t1-trimN.mp4) and matted once with Bria v3 (<same>-matte.webm; studio_matte.py repairs and keys it). Nothing is generated here.

Holds are the matte's own pictures, so a hold and the clip beside it are one outline: the last picture of the clip that ends on the pose (A, B, C, B2), or for ccm-B and wbt-B the first
picture of the clip that starts there (their own bridges failed Tom's QA). A mouth-open hold is that picture with only the mouth box of Tom's mouth-open keyframe pasted in (registered on
the face, 4 px feather); every pixel outside the box is the hold's.

The two failed bridges (ccm2, wbt2; Tom 20:37) are free canvas transitions made from the two holds: the upper body (from the hips up) dips down and snaps up past rest, a vertical warp
of the held pictures (cv2.remap, nearest, so the key stays exact), 6 pictures at 24 a second. The game spawns the cups (ccm) and the blankets (wbt) at the snap.

Usage (repo root): python3 -I tools/clip-bake/rn4_bake.py <work dir> [asw ccm wbt tmb]"""
import sys, os, subprocess, glob, shutil
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'deedee-registered-nut'); CL = os.path.join(ROOT, 'art', 'raw', 'clips')
TAG = 'deedeekf7'; MAG = np.array([255, 0, 255], np.uint8); FIG_ROWS = '99.8'
TRIM = {'asw1-idle-A': 16, 'asw2-A-B': 14, 'asw3-B-B2': 12, 'ccm1-idle-A': 14, 'ccm3-B-idle': 18, 'wbt1-idle-A': 14, 'wbt3-B-idle': 16,
        'tmb1-idle-A': 13, 'tmb2-A-B': 9, 'tmb3-B-C': 12, 'tmb4-C-idle': 14}
MOUTH = {'asw-Aopen': (262, 516, 410, 593), 'ccm-Aopen': (301, 526, 393, 592), 'wbt-Aopen': (300, 520, 414, 601),
         'tmb-Aopen': (301, 522, 403, 593), 'tmb-Bopen': (303, 530, 416, 595)}   # mouth-mask boxes of the prep (claude/studio/<code>-keyframes-prep-report.json), 720 x 1280
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, b):
    name = f'{b}-t1-trim{TRIM[b]}'; d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{CL}/{name}-matte.webm', f'{CL}/{name}.mp4', d], check=True)
    fs = sorted(glob.glob(d + '/k*.png')); assert len(fs) == TRIM[b], (b, len(fs)); return [load(f) for f in fs]

def clipframe(p):
    """a 720 x 1280 keyframe in the clip's 768 x 1344 frame (scaled 1.0667x, rows 10 to 1354), as the video model framed it"""
    return np.array(Image.open(p).convert('RGB').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354))).astype(int)

def talk(still, closed_png, open_png, box):
    """the hold `still` (keyed) with the mouth box of the open keyframe pasted in, registered on the face against the closed keyframe"""
    c, o = clipframe(closed_png), clipframe(open_png)
    x0, y0, x1, y1 = [round(v * 768 / 720) for v in box]; y0 -= 10; y1 -= 10; x0 -= 6; y0 -= 6; x1 += 6; y1 += 6
    fy0, fy1, fx0, fx1 = y0 - 120, y1 + 20, x0 - 40, x1 + 40; best = None
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d = np.abs(np.roll(np.roll(c, dy, 0), dx, 1)[fy0:fy1, fx0:fx1] - still[fy0:fy1, fx0:fx1]).mean()
            if best is None or d < best[0]: best = (d, dx, dy)
    _, dx, dy = best; o = np.roll(np.roll(o, dy, 0), dx, 1)
    m = np.zeros(still.shape[:2], np.float32); m[y0 + dy:y1 + dy, x0 + dx:x1 + dx] = 1
    a = np.clip(cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 3) / 4.0, 0, 1)[..., None]
    fig = (np.abs(o - 128) > 12).any(2)                       # the open picture's figure inside the box (flat #808080 behind it)
    out = still.astype(float).copy(); body = (still != MAG).any(2)
    w = a[..., 0] * (fig | body); w = w[..., None]
    out = out * (1 - w) + o * w
    out[(a[..., 0] > .5) & ~fig] = MAG                        # a jaw that rises with the open mouth leaves the box as background
    res = out.round().astype(np.uint8); outside = m == 0; assert (res[outside] == still[outside]).all()
    return res, (dx, dy, round(best[0], 2))

def warp(img, d, top, hip):
    """the figure from the hips up moved d rows (plus = down), ramped smoothly from 0 at `hip` to d at `top`+40% of the way; nearest, so the magenta key stays exact"""
    h, w = img.shape[:2]; y = np.arange(h, dtype=np.float32); chest = hip - (hip - top) * .45
    k = np.clip((hip - y) / max(1, hip - chest), 0, 1); k = k * k * (3 - 2 * k)
    my = (y - d * k)[:, None].repeat(w, 1).astype(np.float32); mx = np.arange(w, dtype=np.float32)[None, :].repeat(h, 0)
    return cv2.remap(img, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 0, 255))

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what, fps=24):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'deedee', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', str(fps),
                    '--kind', 'state', '--fig-rows', FIG_ROWS, '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/rn4_bake.py; Tom's keyframes and bridges, Bria v3 mattes)"], check=True, cwd=ROOT)

def mask(a): return (a != MAG).any(2)
def iou(x, y): return float((x & y).sum() / max(1, (x | y).sum()))
def box(a):
    ys = np.where(mask(a).any(1))[0]; return int(ys.min()), int(ys.max())

def move(code, work):
    out = os.path.join(work, 'bake-' + code); kf = lambda n: os.path.join(KF, n + '.png'); parts = []   # (part, cid, frames, fps, what)
    J = []
    if code == 'asw':
        b1, b2, b3 = decode(work, 'asw1-idle-A'), decode(work, 'asw2-A-B'), decode(work, 'asw3-B-B2')
        A, B = b1[-1], b2[-1]; Ao, reg = talk(A, kf('asw-A'), kf('asw-Aopen'), MOUTH['asw-Aopen'])
        parts = [('b1', b1, 24, 'asw1 pictures 1 to 16: standing to A, the swab out of the pocket'), ('helda', [A, Ao], 24, 'A held and its mouth-open twin (lip sync)'),
                 ('b2', b2, 24, 'asw2 pictures 1 to 14: A to B, the swab passed across and pressed out'), ('heldb', [B, B], 1, 'B held'),
                 ('wipe', b3, 24, 'asw3 pictures 1 to 12: B to B2, one downward wipe'), ('holda', [A, A], 1, 'A held')]
        J = [('b1 last = A', b1[-1], A), ('A to b2 first', A, b2[0]), ('b2 last = B', b2[-1], B), ('B to wipe first', B, b3[0]), ('wipe last to B (played back)', b3[0], B)]
    if code == 'ccm':
        b1, b3 = decode(work, 'ccm1-idle-A'), decode(work, 'ccm3-B-idle')
        A, B = b1[-1], b3[0]; Ao, reg = talk(A, kf('ccm-A'), kf('ccm-Aopen'), MOUTH['ccm-Aopen'])
        top, feet = box(A); hip = top + (feet - top) * .55
        bump = [warp(A, 4, top, hip), warp(A, 9, top, hip), warp(B, -10, top, hip), warp(B, -6, top, hip), warp(B, -2, top, hip), B]
        parts = [('b1', b1, 24, 'ccm1 pictures 1 to 14: standing to A, the tray of four cups'), ('helda', [A, Ao], 24, 'A held and its mouth-open twin (lip sync)'),
                 ('bump', bump, 24, 'free canvas tray bump (Tom 20:37, replaces ccm2): A dips 4 and 9 px, then B snaps 10 px up and settles'), ('heldb', [B, B], 1, 'B held, the empty tray'),
                 ('b3', b3, 24, 'ccm3 pictures 1 to 18: B back to standing, the tray behind her back')]
        J = [('b1 last = A', b1[-1], A), ('bump last = B', bump[-1], B), ('B = b3 first', B, b3[0])]
    if code == 'wbt':
        b1, b3 = decode(work, 'wbt1-idle-A'), decode(work, 'wbt3-B-idle')
        A, B = b1[-1], b3[0]; Ao, reg = talk(A, kf('wbt-A'), kf('wbt-Aopen'), MOUTH['wbt-Aopen'])
        top, feet = box(A); hip = top + (feet - top) * .58
        flip = [warp(A, 5, top, hip), warp(A, 11, top, hip), warp(A, 14, top, hip), warp(B, -9, top, hip), warp(B, -4, top, hip), B]
        parts = [('b1', b1, 24, 'wbt1 pictures 1 to 14: standing to A, the folded blankets'), ('helda', [A, Ao], 24, 'A held and its mouth-open twin (lip sync)'),
                 ('flip', flip, 24, 'free canvas low-waist dip (Tom 20:37, replaces wbt2): A dips 5, 11 and 14 px, then B snaps 9 px up and settles'), ('heldb', [B, B], 1, 'B held, empty hands open'),
                 ('b3', b3, 24, 'wbt3 pictures 1 to 16: B back to standing')]
        J = [('b1 last = A', b1[-1], A), ('flip last = B', flip[-1], B), ('B = b3 first', B, b3[0])]
    if code == 'tmb':
        b1, b2, b3, b4 = decode(work, 'tmb1-idle-A'), decode(work, 'tmb2-A-B'), decode(work, 'tmb3-B-C'), decode(work, 'tmb4-C-idle')
        A, B, C = b1[-1], b2[-1], b3[-1]
        Ao, reg = talk(A, kf('tmb-A'), kf('tmb-Aopen'), MOUTH['tmb-Aopen']); Bo, regb = talk(B, kf('tmb-B'), kf('tmb-Bopen'), MOUTH['tmb-Bopen'])
        parts = [('b1', b1, 24, 'tmb1 pictures 1 to 13: standing to A, arms open'), ('helda', [A, Ao], 24, 'A held and its mouth-open twin (lip sync)'),
                 ('b2', b2, 24, 'tmb2 pictures 1 to 9: A to B, hands to the heart'), ('heldb', [B, Bo], 24, 'B held and its mouth-open twin (lip sync, AND BACK!)'),
                 ('b3', b3, 24, 'tmb3 pictures 1 to 12: B to C, hands clasped'), ('heldc', [C, C], 1, 'C held'), ('b4', b4, 24, 'tmb4 pictures 1 to 14: C back to standing')]
        J = [('b1 last = A', b1[-1], A), ('A to b2 first', A, b2[0]), ('b2 last = B', b2[-1], B), ('B to b3 first', B, b3[0]), ('b3 last = C', b3[-1], C), ('C to b4 first', C, b4[0])]
        print('tmb-Bopen paste: dx %d dy %d face diff %.2f' % regb)
    print('%s-Aopen paste: dx %d dy %d face diff %.2f' % ((code,) + reg))
    stand = None
    for part, frames, fps, what in parts: put(out, part, frames)
    stand = f'{out}/b1/k0001.png:0'
    for part, frames, fps, what in parts: bake(out, part, f'deedee_{code}_{part}', stand, what, fps)
    for n, x, y in J: print('JOIN %s %-30s overlap %.4f %s' % (code, n, iou(mask(x), mask(y)), 'OK' if iou(mask(x), mask(y)) >= .95 else 'BELOW 0.95'))
    for part, frames, fps, what in parts:
        Image.fromarray(np.hstack([f[260:1220, 80:690] for f in (frames[0], frames[len(frames) // 2], frames[-1])])).resize((915, 480)).save(f'{work}/sheet-{code}-{part}.jpg', quality=85)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True)
    for code in (sys.argv[2:] or ['asw', 'ccm', 'wbt', 'tmb']): move(code, work)
