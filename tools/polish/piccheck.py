#!/usr/bin/env python3
"""Free checks on a fitted studio picture before any critic sees it, and the critic's packet (Tom's eye E73, 2026-12-07).

  python3 -I tools/polish/piccheck.py <fitted.png> [--anchor art/raw/stage/studio-tom-idle-grey.png] [--out DIR]

Checks (each PASS or FAIL, printed as one JSON line):
  ghost   : faint shapes on the background (a shadow or a silhouette of the old pose). Pixels 5 to 45 off flat grey,
            away from the figure, in flat neutral blobs of 400 px or more (painted parts have texture). Any blob fails.
  bg      : the background is flat #808080 where it touches the border.
  feet    : the lowest foot row is the anchor's (1102; --feet 1090 for a one-foot balance, the anchor's near foot).
Writes <out>/full.png (the whole picture at phone size, what Tom sees) and <out>/zoom.png (the upper body),
which are what the critic is given, full picture first. A picture that fails here never goes to a critic or to Tom.
"""
import sys, os, json, argparse
import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument('pic')
ap.add_argument('--anchor', default='art/raw/stage/studio-tom-idle-grey.png')
ap.add_argument('--out', default=None)
ap.add_argument('--feet', type=int, default=1102, help='expected lowest foot row: 1102 standing; 1090 for a one-foot balance (the anchor\'s near foot)')
a = ap.parse_args()
im = Image.open(a.pic).convert('RGB')
p = np.asarray(im).astype(int)
off = np.abs(p - 128).max(2)
fig = ndimage.binary_dilation(off > 45, iterations=10)
faint = (off >= 5) & (off <= 45) & ~fig
faint = ndimage.binary_opening(faint, iterations=1)
lab, n = ndimage.label(faint)
sizes = ndimage.sum(faint, lab, range(1, n + 1)) if n else []
keep = []
for i, sz in enumerate(sizes):
    if sz < 400: continue
    px = p[lab == i + 1]
    if px.std(0).max() < 6 and np.abs(px.mean(0) - 128).max() < 30:  # flat, neutral, near grey: a shadow, not paint
        keep.append(i)
blobs = [int(sizes[i]) for i in keep]
border = np.concatenate([off[0], off[-1], off[:, 0], off[:, -1]])
rows = np.where((off > 30).sum(1) > 3)[0]
feet = int(rows.max()) if len(rows) else -1
res = {
    'pic': a.pic,
    'ghost': 'FAIL' if blobs else 'PASS', 'ghost_blobs': sorted(blobs, reverse=True)[:5],
    'bg': 'PASS' if (border <= 4).mean() > 0.98 else 'FAIL',
    'feet': 'PASS' if abs(feet - a.feet) <= 2 else 'FAIL', 'feet_row': feet,
}
res['verdict'] = 'PASS' if all(res[k] == 'PASS' for k in ('ghost', 'bg', 'feet')) else 'FAIL'
out = a.out or os.path.splitext(a.pic)[0] + '-check'
os.makedirs(out, exist_ok=True)
im.resize((360, 640), Image.LANCZOS).save(os.path.join(out, 'full.png'))
im.crop((40, 200, 680, 900)).save(os.path.join(out, 'zoom.png'))
if blobs:
    m = np.isin(lab, [i + 1 for i in keep])
    show = p.copy(); show[m] = [255, 0, 255]
    Image.fromarray(show.astype(np.uint8)).resize((360, 640)).save(os.path.join(out, 'ghost.png'))
res['packet'] = out
print(json.dumps(res))
sys.exit(0 if res['verdict'] == 'PASS' else 1)
