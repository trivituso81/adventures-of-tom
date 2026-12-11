#!/usr/bin/env python3
"""Make Grace's grey battle anchor from frame N of her own idle video (free, no generation).
  python3 -I tools/clip-bake/grace_anchor.py art/raw/clips/own-grace-idle-t1.mp4 art/raw/stage/studio-grace-idle-grey.png 0
(gracebrief1, 2026-12-10, card c-gracebrief1)
Keys the magenta screen to flat #808080 with edge unmixing (no pink fringe), 720x1280, nothing moved or scaled,
so the anchor lies exactly on her battle idle video. Prints feet row, top row, height, feet x-centre, figure x-centre."""
import sys, subprocess, json
import numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 0
W = int(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width','-of','csv=p=0',src],
  capture_output=True,check=True,text=True).stdout.strip())
raw = subprocess.run(['ffmpeg','-v','error','-i',src,'-vf',f'select=eq(n\\,{n})','-vframes','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(1280, W, 3).astype(np.float32)
crop = 0
if W > 720:
    # tnbbrief1: TNB's own videos are 730 wide. Cut the same number of screen columns off each side (5 and 5), never the figure:
    # nothing is moved or scaled inside the 720 canvas; anchor x = video x - crop.
    crop = (W - 720) // 2
    cut = np.concatenate([a[:, :crop], a[:, crop + 720:]], axis=1)
    assert (np.minimum(cut[..., 0], cut[..., 2]) - cut[..., 1]).min() > 150, 'the crop would cut the figure'
    a = np.ascontiguousarray(a[:, crop:crop + 720])
R, G, B = a[...,0], a[...,1], a[...,2]
m = np.minimum(R, B) - G                      # magenta-ness: about 250 on the screen, below 60 on the figure
alpha = np.clip((150.0 - m) / (150.0 - 40.0), 0, 1)
M = np.array([254., 0., 253.])
fg = (a - (1 - alpha)[..., None] * M) / np.maximum(alpha, 1e-3)[..., None]
fg = np.clip(fg, 0, 255)
# keep only the biggest connected figure (drop specks)
from scipy import ndimage as ndi
lab, k = ndi.label(alpha > 0.5)
if k > 1:
    sizes = ndi.sum(np.ones_like(alpha), lab, range(1, k + 1)); keep = 1 + int(np.argmax(sizes))
    body = ndi.binary_dilation(lab == keep, iterations=3)
    alpha = np.where(body, alpha, 0)
# edge colour bleed: a part-covered edge pixel takes the colour of the nearest fully covered pixel (no magenta tint left)
solid = alpha >= 0.999
_, (iy, ix) = ndi.distance_transform_edt(~solid, return_indices=True)
edge = (alpha > 0) & ~solid
fg[edge] = fg[iy[edge], ix[edge]]
outp = fg * alpha[..., None] + 128.0 * (1 - alpha[..., None])
outp = np.round(outp).astype(np.uint8)
outp[alpha == 0] = 128
Image.fromarray(outp).save(out)
mask = np.abs(outp.astype(int) - 128).max(axis=2) > 14
rows = np.where(mask.sum(1) > 3)[0]; top, feet = int(rows.min()), int(rows.max())
band = mask[feet-40:feet+1]; c = np.where(band.sum(0) > 0)[0]
cols = np.where(mask.sum(0) > 3)[0]
print(json.dumps(dict(frame=n, crop=crop, top=top, feet=feet, height=feet-top+1, feet_x_center=(int(c.min())+int(c.max()))/2,
  feet_x=[int(c.min()), int(c.max())], figure_x=[int(cols.min()), int(cols.max())], figure_x_center=(int(cols.min())+int(cols.max()))/2,
  border_pixels_not_grey=int((np.abs(np.concatenate([outp[0],outp[-1],outp[:,0],outp[:,-1]]).astype(int)-128).max(axis=1)>0).sum()))))
