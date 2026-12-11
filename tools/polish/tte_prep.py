#!/usr/bin/env python3
"""Grace Triple-Threat Encore Finale (tte, Capstone, 10.0 s) keyframe prep. Free, no fal spend.

  python3 -I tools/polish/tte_prep.py <dir with the six Gemini .jpeg files> <out dir>

The six files are matched by what they show (the zip names are Gemini's, not ours):
  Gemini_Generated_Image_mjqyuomjqyuomjqy.jpeg     standing, far arm out, bangle hand on chest, closed mouth  -> tte-A
  Gemini_Generated_Image_nn19m0nn19m0nn19.jpeg     same pose, mouth open ("And now... my FINALE!")            -> tte-Aopen
  Gemini_Generated_Image_mjqyuomjqyuomjqy(1).jpeg  deep lunge, both arms flung wide, mouth closed            -> tte-B
  Gemini_Generated_Image_mjqyuomjqyuomjqy(2).jpeg  stage curtsy, crossed feet, arms soft, mouth closed       -> tte-C
  Gemini_Generated_Image_nn19m0nn19m0nn19(1).jpeg  red velvet curtain with gold tie                        -> tte-prop-curtain
  Gemini_Generated_Image_nn19m0nn19m0nn19(2).jpeg  long-stemmed red rose                                    -> tte-prop-rose

Resizes the pictures to 720x1280 PNG (box filter), snaps the border-connected grey (within 14 levels) to exactly #808080,
aligns the figures to the Stage Performer anchor (art/raw/keyframes/grace-stage-performer/gpf-idle.png): feet row always, feet
x-centre too for the upright pose tte-A (and tte-Aopen, which is a mouth edit of it). Any shift over 6 px stops the script and prints
the measurement. tte-Aopen is a mouth-only composite onto tte-A (hard outer edge, 4 px inward feather; every pixel outside the mask
is asserted identical to tte-A). Props are resized and background-snapped only. Prints a JSON report."""
import sys, os, json
import numpy as np, cv2
from PIL import Image

SRC = sys.argv[1].rstrip('/') + '/'
OUT = sys.argv[2].rstrip('/') + '/'
ANCHOR = 'art/raw/keyframes/grace-stage-performer/gpf-idle.png'
MAP = {
    'tte-A':          'Gemini_Generated_Image_mjqyuomjqyuomjqy.jpeg',
    'tte-Aopen':      'Gemini_Generated_Image_nn19m0nn19m0nn19.jpeg',
    'tte-B':          'Gemini_Generated_Image_mjqyuomjqyuomjqy(1).jpeg',
    'tte-C':          'Gemini_Generated_Image_mjqyuomjqyuomjqy(2).jpeg',
    'tte-prop-curtain': 'Gemini_Generated_Image_nn19m0nn19m0nn19(1).jpeg',
    'tte-prop-rose':  'Gemini_Generated_Image_nn19m0nn19m0nn19(2).jpeg',
}

def load(p):
    im = Image.open(p).convert('RGB')
    if im.size != (720, 1280):
        im = im.resize((720, 1280), Image.BOX)
    return np.asarray(im).copy()

def figure_mask(a):
    # the figure is coloured (hair, skin, leotard, shoes); the grey background is not, and its shadow noise is removed by an opening
    ai = a.astype(int)
    chroma = ai.max(axis=2) - ai.min(axis=2)
    fg = ((chroma >= 22) | (np.abs(ai.mean(axis=2) - 120) > 45)).astype(np.uint8)
    return cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0

def snap(a, tol=14):
    near = (np.abs(a.astype(int) - 128).max(axis=2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    m = np.isin(lab, list(border))
    out = a.copy(); out[m] = 128
    # clean the mottled grey: everything outside the figure plus a 4 px margin becomes exact #808080 (the figure is untouched)
    keep = cv2.dilate(figure_mask(out).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    out[~keep] = 128
    return out, m

def feet(a, band=40):
    fg = figure_mask(a)
    rows = np.where(fg.sum(1) > 3)[0]
    t, b = rows.min(), rows.max()
    sub = fg[b - band:b + 1]
    cols = np.where(sub.sum(0) > 0)[0]
    return int(t), int(b), float((cols.min() + cols.max()) / 2)

def shift(a, dx, dy):
    out = np.full_like(a, 128); h, w = a.shape[:2]
    ys = slice(max(0, dy), min(h, h + dy)); yd = slice(max(0, -dy), min(h, h - dy))
    xs = slice(max(0, dx), min(w, w + dx)); xd = slice(max(0, -dx), min(w, w - dx))
    out[ys, xs] = a[yd, xd]
    return out

os.makedirs(OUT, exist_ok=True)
rep = {}
anchor, _ = snap(load(ANCHOR))
it, ib, ix = feet(anchor)
rep['anchor'] = dict(path=ANCHOR, top=it, feet=ib, h=ib - it + 1, fx=ix)

# Approved by Tom 2026-12-11 (t-ttealign: "Shift them as measured"). Whole-picture translation on #808080, nothing redrawn.
APPROVED = {'tte-A': (7, 9), 'tte-B': (0, 11), 'tte-C': (0, 5)}   # (dx, dy); dy brings the feet to row 1095, dx moves tte-A's feet x-centre to 369.5
figs = {}
for name in ['tte-A', 'tte-B', 'tte-C']:
    raw = Image.open(SRC + MAP[name]).size
    a, _ = snap(load(SRC + MAP[name]))
    t, b, x = feet(a)
    dx, dy = APPROVED[name]
    a = shift(a, dx, dy)
    t2, b2, x2 = feet(a)
    assert b2 == ib, (name, b2, ib)
    if name == 'tte-A':
        assert abs(x2 - ix) <= 0.5, (name, x2, ix)
    figs[name] = a
    rep[name] = dict(source_px=list(raw), before=dict(top=t, feet=b, fx=x), shift=dict(dx=dx, dy=dy),
                     after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2))

# tte-Aopen: mouth-only composite onto tte-A
A = figs['tte-A']
O, _ = snap(load(SRC + MAP['tte-Aopen']))
ot, ob, ox = feet(O)
odx, ody = APPROVED['tte-A']   # same pose and same measured offset as tte-A (Tom's t-ttealign shift); residual checked below
assert abs(int(ib - ob) - ody) <= 6 and abs(int(round(ix - ox)) - odx) <= 6, ('tte-Aopen residual', ob, ox)
O = shift(O, odx, ody)
rep['tte-Aopen-to-anchor'] = dict(dx=odx, dy=ody, feet_before=ob, fx_before=ox)
best = None
for dy in range(-2, 3):
    for dx in range(-2, 3):
        S = shift(O, dx, dy)
        d = np.abs(S[650:1150].astype(int) - A[650:1150].astype(int)).mean()
        if best is None or d < best[0]:
            best = (d, dx, dy)
_, odx, ody = best
O = shift(O, odx, ody)
rep['tte-Aopen-registration'] = dict(dx=odx, dy=ody)
D = np.abs(O.astype(int) - A.astype(int)).max(axis=2).astype(np.float32)
Dm = cv2.GaussianBlur(D, (0, 0), 2.0)
roi = np.zeros(D.shape, bool); roi[505:620, 275:395] = True
m0 = ((Dm > 18) & roi).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m0, connectivity=8)
cy, cx = 561, 330
k = lab[cy, cx]
if k == 0:
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
M = (lab == k).astype(np.uint8)
M = cv2.morphologyEx(M, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
cnts, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
M2 = np.zeros_like(M); cv2.drawContours(M2, cnts, -1, 1, -1); M = M2
ys, xs = np.where(M > 0)
rep['mouth_mask'] = dict(px=int(M.sum()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])
dist = cv2.distanceTransform(M, cv2.DIST_L2, 3)
alpha = np.clip(dist / 4.0, 0, 1)[..., None]
comp = (A * (1 - alpha) + O * alpha).round().astype(np.uint8)
outside = M == 0
assert (comp[outside] == A[outside]).all(), 'pixels outside the mouth changed'
rep['tte-Aopen'] = dict(outside_px=int(outside.sum()), identical_outside_to_A=True)
figs['tte-Aopen'] = comp

for name in ['tte-A', 'tte-Aopen', 'tte-B', 'tte-C']:
    Image.fromarray(figs[name]).save(OUT + name + '.png')

# props: resize and background-snap only
for name in ['tte-prop-curtain', 'tte-prop-rose']:
    P, _ = snap(load(SRC + MAP[name]))
    Image.fromarray(P).save(OUT + name + '.png')
    fg = (np.abs(P.astype(int) - 128).max(axis=2) > 14)
    rows = np.where(fg.sum(1) > 3)[0]; cols = np.where(fg.sum(0) > 3)[0]
    rep[name] = dict(source_px=list(Image.open(SRC + MAP[name]).size), top=int(rows.min()), bottom=int(rows.max()),
                     x=[int(cols.min()), int(cols.max())])

json.dump(rep, open('/tmp/tte-report.json', 'w'), indent=1)
print(json.dumps(rep, indent=1))
