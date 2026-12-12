#!/usr/bin/env python3
"""tools/polish/lgh_fit.py (lghmatte2, card c-lgh4, 2026-12-11): fit Rose's Lamby Group Hug bridge clips (768x1344 keyed frames made by tools/clip-bake/studio_matte.py from the Bria mattes) onto the 720x1280 keyframe canvas.
Rule (claude/studio/lgh-matte-plan.md): one uniform scale 0.9375 (the clip becomes 720x1260), 10 rows of padding above and below, then ONE integer shift per clip that puts its two endpoints as close as possible to their
keyframes (feet row, foot x-centre). Measured again on all six endpoints; any endpoint more than 3 px off (feet row or foot x-centre) stops the run (exit 1).
Usage (repo root): python3 -I tools/polish/lgh_fit.py <in dir with b1 b2 b3> <out dir> [report json]"""
import sys, os, json, glob
import numpy as np, cv2
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); KF = ROOT + '/art/raw/keyframes/rose-lamby-lover/'
KEY = {'stand': ROOT + '/art/raw/stage/studio-rose-cozy-idle-grey.png', 'A': KF + 'lgh-A.png', 'B': KF + 'lgh-B.png', 'C': KF + 'lgh-C.png'}
ENDS = {1: ('stand', 'A'), 2: ('A', 'B'), 3: ('B', 'C')}; MAG = np.array([255, 0, 255]); LIM = 3
def fgk(a): return (np.abs(a.astype(int) - MAG).max(2) > 40)
def fgg(a): return cv2.morphologyEx((np.abs(a.astype(int) - 128).max(2) > 14).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
def met(m):
    ys, xs = np.where(m); bot = ys.max(); fx = np.where(m[bot - 40:bot + 1].any(0))[0]
    return int(bot), (fx.min() + fx.max()) / 2
def fit(a):
    r = cv2.resize(a, (720, 1260), interpolation=cv2.INTER_AREA); c = np.zeros((1280, 720, 3), np.uint8); c[:] = MAG; c[10:1270] = r; return c
def shift(a, dx, dy):
    h, w = a.shape[:2]; M = np.float32([[1, 0, dx], [0, 1, dy]]); return cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_NEAREST, borderValue=tuple(int(v) for v in MAG))
if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]; rep = {}; bad = []
    for i, (s, e) in ENDS.items():
        fs = [np.array(Image.open(p).convert('RGB')) for p in sorted(glob.glob(f'{src}/b{i}/k*.png'))]; fs = [fit(f) for f in fs]
        ks = [np.array(Image.open(KEY[k]).convert('RGB')) for k in (s, e)]; kk = [met(fgg(k)) for k in ks]
        m0, m1 = met(fgk(fs[0])), met(fgk(fs[-1]))
        dy = round(np.mean([kk[0][0] - m0[0], kk[1][0] - m1[0]])); dx = round(np.mean([kk[0][1] - m0[1], kk[1][1] - m1[1]]))
        fs = [shift(f, dx, dy) for f in fs]; m0, m1 = met(fgk(fs[0])), met(fgk(fs[-1])); d = os.path.join(out, f'b{i}'); os.makedirs(d, exist_ok=True)
        for j, f in enumerate(fs): Image.fromarray(f).save(f'{d}/k{j + 1:04d}.png')
        rep[f'bridge{i}'] = {'shift': [dx, dy]}
        for tag, mm, kmm, kname in (('first', m0, kk[0], s), ('last', m1, kk[1], e)):
            r = {'keyframe': kname, 'feet_row_err': int(mm[0] - kmm[0]), 'foot_x_err': round(mm[1] - kmm[1], 1)}; rep[f'bridge{i}'][tag] = r
            if abs(r['feet_row_err']) > LIM or abs(r['foot_x_err']) > LIM: bad.append((i, tag, r))
    json.dump(rep, open(sys.argv[3] if len(sys.argv) > 3 else '/tmp/lgh-fit.json', 'w'), indent=1)
    for k, v in rep.items(): print(k, json.dumps(v))
    print('FAIL' if bad else 'all six endpoints within %d px' % LIM, bad if bad else '')
    sys.exit(1 if bad else 0)
