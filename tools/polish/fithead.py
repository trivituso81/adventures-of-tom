#!/usr/bin/env python3
"""Fit a studio picture whose legs change (a hop, a lifted foot) onto the grey anchor by the head, not the legs
(polish6check2o; batch-03.md round 1 did this with a scratch script).

  python3 -I tools/polish/fithead.py <raw-n.png> <out.png> [--anchor art/raw/stage/studio-tom-idle-grey.png]

Scales the raw 768x1376 picture to 1280 rows, centres it on 720x1280 flat #808080, finds the shift (within
+-24 px) that best lines up the head band (rows 330 to 470 of the anchor) and keeps the whole new picture
(no leg lock: its own legs). Prints the shift, the head error and the lowest foot row (the anchor's is 1102;
piccheck.py fails a picture whose feet are off by more than 2, so a hop picture whose planted foot is not on
1102 needs its own decision).
"""
import argparse, json
import numpy as np
from PIL import Image

W, H, BG = 720, 1280, 128
ap = argparse.ArgumentParser()
ap.add_argument('raw'); ap.add_argument('out')
ap.add_argument('--anchor', default='art/raw/stage/studio-tom-idle-grey.png')
a = ap.parse_args()
im = Image.open(a.raw).convert('RGB')
s = H / im.height
im = im.resize((round(im.width * s), H), Image.LANCZOS)
can = Image.new('RGB', (W, H), (BG, BG, BG)); can.paste(im, ((W - im.width) // 2, 0))
R = np.asarray(can).astype(int)
A = np.asarray(Image.open(a.anchor).convert('RGB')).astype(int)
y0, y1 = 330, 470
best = None
for dy in range(-24, 25):
    for dx in range(-24, 25):
        ys, ye = y0 - dy, y1 - dy
        sub = R[ys:ye, max(0, -dx) + 0: W - max(0, dx)]
        ref = A[y0:y1, max(0, dx): W - max(0, -dx)]
        e = np.abs(sub - ref).mean()
        if best is None or e < best[0]:
            best = (e, dx, dy)
e, dx, dy = best
out = np.full_like(R, BG)
src = R[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
out[max(0, dy):max(0, dy) + src.shape[0], max(0, dx):max(0, dx) + src.shape[1]] = src
Image.fromarray(out.astype(np.uint8)).save(a.out)
off = np.abs(out - 128).max(2)
rows = np.where((off > 30).sum(1) > 3)[0]
print(json.dumps({'out': a.out, 'shift': [dx, dy], 'head_err': round(float(e), 2), 'feet': int(rows.max()) if len(rows) else -1}))
