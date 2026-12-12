#!/usr/bin/env python3
"""Make a grey battle anchor from a character's approved Hero picture (free, no generation, nothing redrawn).
  python3 -I tools/clip-bake/hero_anchor.py art-factory/refs/nara.png art/raw/stage/studio-nara-idle-grey.png --height 764 --feet 1097
(narabrief1, 2026-12-10, card c-narabrief1)
For a character with no battle idle video (Nara), the anchor cannot come from grace_anchor.py. The Hero picture (flat magenta background) is cut out with the same
edge unmixing as grace_anchor.py, scaled as ONE piece by a single factor so the figure is --height rows tall (top of head to lowest paw), set on flat #808080
at 720 x 1280 with the lowest paw on row --feet and the figure's x-extent centred on column 360. The Direct-Hero rule (CLAUDE.md, tools/movebench/herolock.py):
no pixel of the figure is repainted. Prints the same measurements as grace_anchor.py."""
import sys, json, argparse
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ap = argparse.ArgumentParser()
ap.add_argument('hero'); ap.add_argument('out')
ap.add_argument('--height', type=int, default=764)
ap.add_argument('--feet', type=int, default=1097)
ap.add_argument('--cx', type=float, default=360.0)
a_ = ap.parse_args()
src = np.asarray(Image.open(a_.hero).convert('RGB')).astype(np.float32)
H, W = src.shape[:2]; p = max(4, min(H, W) // 100)
cs = np.concatenate([src[:p, :p].reshape(-1, 3), src[:p, -p:].reshape(-1, 3), src[-p:, :p].reshape(-1, 3), src[-p:, -p:].reshape(-1, 3)])
M = np.median(cs, 0)                                   # the Hero's own background colour (a little under pure magenta)
m = np.minimum(src[..., 0], src[..., 2]) - src[..., 1]  # magenta-ness: about 165 to 200 on the background, below 60 on the dog
alpha = np.clip((150.0 - m) / (150.0 - 40.0), 0, 1)
fg = (src - (1 - alpha)[..., None] * M) / np.maximum(alpha, 1e-3)[..., None]
fg = np.clip(fg, 0, 255)
lab, k = ndi.label(alpha > 0.5)
if k > 1:
    sizes = ndi.sum(np.ones_like(alpha), lab, range(1, k + 1)); keep = 1 + int(np.argmax(sizes))
    alpha = np.where(ndi.binary_dilation(lab == keep, iterations=3), alpha, 0)
solid = ndi.binary_erosion(alpha >= 0.999, iterations=3)   # the outer 3 rows of the outline take the colour of the fur just inside (no pink rim)
_, (iy, ix) = ndi.distance_transform_edt(~solid, return_indices=True)
edge = (alpha > 0) & ~solid
fg[edge] = fg[iy[edge], ix[edge]]
ys, xs = np.where(alpha > 0.5)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
fg, alpha = fg[y0:y1], alpha[y0:y1]
fg, alpha = fg[:, x0:x1], alpha[:, x0:x1]
s = a_.height / fg.shape[0]
nh, nw = a_.height, int(round(fg.shape[1] * s))
pm = (fg * alpha[..., None])
import cv2
pm = cv2.resize(pm, (nw, nh), interpolation=cv2.INTER_AREA); al = cv2.resize(alpha, (nw, nh), interpolation=cv2.INTER_AREA)
fgs = pm / np.maximum(al, 1e-3)[..., None]
canvas = np.full((1280, 720, 3), 128.0, np.float32)
top = a_.feet - nh + 1; left = int(round(a_.cx - nw / 2))
assert top >= 0 and left >= 0 and left + nw <= 720, 'the figure does not fit the canvas'
reg = canvas[top:top + nh, left:left + nw]
canvas[top:top + nh, left:left + nw] = fgs * al[..., None] + reg * (1 - al[..., None])
outp = np.round(np.clip(canvas, 0, 255)).astype(np.uint8)
Image.fromarray(outp).save(a_.out)
mask = np.abs(outp.astype(int) - 128).max(axis=2) > 14
rows = np.where(mask.sum(1) > 3)[0]; t, f = int(rows.min()), int(rows.max())
band = mask[f - 40:f + 1]; c = np.where(band.sum(0) > 0)[0]
cols = np.where(mask.sum(0) > 3)[0]
print(json.dumps(dict(scale=round(float(s), 4), top=t, feet=f, height=f - t + 1, feet_x_center=(int(c.min()) + int(c.max())) / 2,
  feet_x=[int(c.min()), int(c.max())], figure_x=[int(cols.min()), int(cols.max())], figure_x_center=(int(cols.min()) + int(cols.max())) / 2,
  border_pixels_not_grey=int((np.abs(np.concatenate([outp[0], outp[-1], outp[:, 0], outp[:, -1]]).astype(int) - 128).max(axis=1) > 0).sum()))))
