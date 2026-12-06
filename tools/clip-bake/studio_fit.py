#!/usr/bin/env python3
"""Fit and region-paste a studio picture of a family member onto its grey anchor (claude/animation-studio.md section 6).

The picture model returns 768x1376; the anchor is 720x1280 on flat #808080. This tool:
  1. scales the raw picture by 1280/1376 and centres it on a 720x1280 #808080 canvas,
  2. finds the shift (within +-12 px) that best lines its legs up with the anchor's (rows FROM and below),
  3. keeps rows FROM and below from the anchor exactly (legs, shoes), and above them takes from the new picture
     only the changed region (difference above DIFF, closed and widened by GROW px); the rest is the anchor's pixels,
  4. sets the background to flat 128 wherever it connects to the border.
A talk picture (mouth open) is pasted onto its fitted base picture inside a feathered box where the two differ.

  python3 -I tools/clip-bake/studio_fit.py pose <raw.png> <anchor.png> <out.png> [--from 900]
  python3 -I tools/clip-bake/studio_fit.py talk <raw_talk.png> <fitted_base.png> <out.png> [--from 900]

Prints one JSON line per picture: shift, feet row of the anchor and of the result, changed pixels above FROM,
pixels below FROM that differ from the anchor (0 by construction), the talk box.
"""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage

W, H, BG = 720, 1280, 128
DIFF, GROW = 28, 6


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.int16)


def scaled(raw_path):
    im = Image.open(raw_path).convert('RGB')
    w, h = im.size
    s = H / h
    im = im.resize((round(w * s), H), Image.LANCZOS)
    can = Image.new('RGB', (W, H), (BG, BG, BG))
    can.paste(im, ((W - im.width) // 2, 0))
    return np.asarray(can).astype(np.int16)


def shift(a, dx, dy):
    out = np.full_like(a, BG)
    ys, yd = (slice(0, H - dy), slice(dy, H)) if dy >= 0 else (slice(-dy, H), slice(0, H + dy))
    xs, xd = (slice(0, W - dx), slice(dx, W)) if dx >= 0 else (slice(-dx, W), slice(0, W + dx))
    out[yd, xd] = a[ys, xs]
    return out


def feet_row(a):
    fg = np.abs(a - BG).sum(2) > 30
    rows = np.where(fg.sum(1) > 3)[0]
    return int(rows.max()) if len(rows) else -1


def flat_bg(a):
    """Pixels close to grey that connect to the border become exactly 128."""
    near = (np.abs(a - BG).max(2) <= 6)
    lab, _ = ndimage.label(near)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    m = np.isin(lab, list(edge))
    a = a.copy(); a[m] = BG
    return a


def pose(raw, anchor, out, frm=900):
    A = load(anchor); R = scaled(raw)
    best = None
    for dy in range(-12, 13):
        for dx in range(-12, 13):
            S = shift(R, dx, dy)
            e = np.abs(S[frm:] - A[frm:]).mean()
            if best is None or e < best[0]: best = (e, dx, dy)
    _, dx, dy = best
    R = shift(R, dx, dy)
    d = np.abs(R - A).max(2) > DIFF
    d[frm:] = False
    d = ndimage.binary_closing(d, iterations=4)
    d = ndimage.binary_fill_holes(d)
    d = ndimage.binary_opening(d, iterations=2)
    d = ndimage.binary_dilation(d, iterations=GROW)
    d[frm:] = False
    res = A.copy(); res[d] = R[d]
    res = flat_bg(res)
    res[frm:] = A[frm:]
    Image.fromarray(res.astype(np.uint8)).save(out)
    print(json.dumps({'out': out, 'shift': [dx, dy], 'legs_error': round(float(best[0]), 2), 'feet_anchor': feet_row(A), 'feet': feet_row(res),
                      'changed_px': int(d.sum()), 'below_from_differs': int((np.abs(res[frm:] - A[frm:]).max(2) > 0).sum())}))


def talk(raw, base, out, frm=900):
    B = load(base); R = scaled(raw)
    best = None
    for dy in range(-12, 13):
        for dx in range(-12, 13):
            e = np.abs(shift(R, dx, dy)[frm:] - B[frm:]).mean()
            if best is None or e < best[0]: best = (e, dx, dy)
    R = shift(R, best[1], best[2])
    d = np.abs(R - B).max(2) > 24
    d[frm:] = False
    # the mouth: the largest changed blob in the face band (rows 380 to 700)
    d[:380] = False; d[700:] = False
    d = ndimage.binary_opening(d, iterations=1)
    lab, n = ndimage.label(ndimage.binary_dilation(d, iterations=8))
    if not n:
        raise SystemExit('talk: no mouth change found')
    sizes = ndimage.sum(d, lab, range(1, n + 1)); k = int(np.argmax(sizes)) + 1
    ys, xs = np.where(lab == k)
    y0, y1, x0, x1 = ys.min() - 6, ys.max() + 6, xs.min() - 6, xs.max() + 6
    m = np.zeros((H, W), float); m[y0:y1, x0:x1] = 1
    m = ndimage.gaussian_filter(m, 3)[..., None]
    res = (B * (1 - m) + R * m).round().astype(np.int16)
    res = flat_bg(res)
    keep = m[..., 0] < 0.01
    res[keep] = B[keep]
    Image.fromarray(res.astype(np.uint8)).save(out)
    print(json.dumps({'out': out, 'shift': [best[1], best[2]], 'box': [int(x0), int(y0), int(x1), int(y1)],
                      'outside_box_differs': int(((np.abs(res - B).max(2) > 2) & (m[..., 0] < 0.01)).sum())}))


if __name__ == '__main__':
    a = sys.argv[1:]
    frm = 900
    if '--from' in a:
        i = a.index('--from'); frm = int(a[i + 1]); del a[i:i + 2]
    if len(a) != 4 or a[0] not in ('pose', 'talk'):
        raise SystemExit(__doc__)
    (pose if a[0] == 'pose' else talk)(a[1], a[2], a[3], frm)
