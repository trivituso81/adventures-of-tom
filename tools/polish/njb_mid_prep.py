#!/usr/bin/env python3
"""njb midpoint keyframes prep (2026-12-11). Free. Same steps as njb_prep.py for njb-A:
resize 720x1280 (box), snap border grey within 14 to #808080, shift (dx on feet x-centre, dy on feet row) to the anchor, at most 6 px, else STOP.
  python3 -I tools/polish/njb_mid_prep.py <anchor png> <mid1 file> <mid2 file> <out dir>"""
import sys, json, os
import numpy as np, cv2
from PIL import Image
ANCHOR, F1, F2, OUT = sys.argv[1:5]; FEET = 1097
def load(p):
    im = Image.open(p).convert('RGB'); return np.asarray(im.resize((720, 1280), Image.BOX)).copy()
def snap(a, tol=14):
    near = (np.abs(a.astype(int) - 128).max(axis=2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    o = a.copy(); o[np.isin(lab, list(border))] = 128; return o
def feet(a, band=40):
    fg = np.abs(a.astype(int) - 128).max(axis=2) > 14
    r = np.where(fg.sum(1) > 3)[0]; t, b = int(r.min()), int(r.max())
    c = np.where(fg[b - band:b + 1].sum(0) > 0)[0]; return t, b, float((c.min() + c.max()) / 2)
def shift(a, dx, dy):
    o = np.full_like(a, 128); h, w = a.shape[:2]
    o[max(0,dy):min(h,h+dy), max(0,dx):min(w,w+dx)] = a[max(0,-dy):min(h,h-dy), max(0,-dx):min(w,w-dx)]; return o
anchor = np.asarray(Image.open(ANCHOR).convert('RGB')); it, ib, ix = feet(anchor)
rep = {'anchor': dict(top=it, feet=ib, fx=ix)}; res = {}
for k, f in (('njb-mid1', F1), ('njb-mid2', F2)):
    a = snap(load(f)); t, b, x = feet(a); dy = FEET - b; dx = int(round(ix - x))
    rep[k] = dict(before=dict(top=t, feet=b, h=b-t+1, fx=x), want_shift=dict(dx=dx, dy=dy))
    if abs(dx) > 6 or abs(dy) > 6: print(json.dumps(rep, indent=1)); sys.exit('STOP %s: dx %d dy %d' % (k, dx, dy))
    a = shift(a, dx, dy); t2, b2, x2 = feet(a); res[k] = a
    rep[k].update(shift=dict(dx=dx, dy=dy), after=dict(top=t2, feet=b2, h=b2-t2+1, fx=x2))
    c = [tuple(int(v) for v in a[y, x_]) for y, x_ in ((0,0),(0,719),(1279,0),(1279,719))]
    assert all(v == (128,128,128) for v in c); rep[k]['corners_exact_grey'] = True
    Image.fromarray(a).save(f'{OUT}/{k}.png')
json.dump(rep, open('/tmp/njb-mid-report.json', 'w'), indent=1); print(json.dumps(rep, indent=1))
