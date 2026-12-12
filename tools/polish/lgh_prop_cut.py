#!/usr/bin/env python3
"""tools/polish/lgh_prop_cut.py (lghmatte2, card c-lgh4, 2026-12-11): free local cut-out of Rose's giant Lamby prop (art/raw/keyframes/rose-lamby-lover/lgh-prop-giantlamby.png, already on exact #808080).
Alpha: the figure is everything not border-connected grey (tolerance 14); small enclosed grey pockets are filled; the mask is eroded 1 px and feathered (gaussian 1.1 px). Colour: every pixel outside the 2 px eroded core takes the colour
of its nearest core pixel, so no grey from the old background is left at the edge (no halo). Writes <name>-cut.png (RGBA 720x1280) and prints the halo numbers. Usage: python3 -I tools/polish/lgh_prop_cut.py <in.png> <out-cut.png>"""
import sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
a = np.array(Image.open(sys.argv[1]).convert('RGB')); d = np.abs(a.astype(int) - 128).max(2); grey = d <= 14
lab, k = nd.label(grey); border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(border)); fig = ~bg; fig = nd.binary_fill_holes(fig)
lab2, n = nd.label(fig); sizes = nd.sum(fig, lab2, range(1, n + 1)); fig = lab2 == (1 + int(np.argmax(sizes)))
core = nd.binary_erosion(fig, iterations=2); idx = nd.distance_transform_edt(~core, return_distances=False, return_indices=True)
col = a[idx[0], idx[1]]; col[core] = a[core]
al = cv2.GaussianBlur(nd.binary_erosion(fig, iterations=1).astype(np.float32), (0, 0), 1.1); al = np.clip(al, 0, 1)
rgba = np.dstack([col, (al * 255).round().astype(np.uint8)]); Image.fromarray(rgba).save(sys.argv[2])
ring = (al > 0.02) & (al < 0.98); gm = np.abs(col.astype(int) - 128).max(2) <= 20
print('figure px', int(fig.sum()), 'bbox', [int(v) for v in (np.where(fig.any(0))[0].min(), np.where(fig.any(1))[0].min(), np.where(fig.any(0))[0].max(), np.where(fig.any(1))[0].max())],
      'edge ring px', int(ring.sum()), 'ring px still grey-coloured (within 20 of 808080):', int((ring & gm).sum()), 'enclosed pockets filled', int(fig.sum() - (~bg).sum()))
