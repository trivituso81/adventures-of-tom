#!/usr/bin/env python3
"""Prep the five Konami Code keyframes (Tom's rules, 2026-12-10).

usage: python3 -I prep.py <zip_dir> <anchor.png> <out_dir>

1. Resize each 1530x2720 JPEG to 720x1280 (exact 9:16, LANCZOS), set the border-connected background to flat 128.
2. Four character frames: lock feet row (dy) and x-center (dx) to the anchor, at most +-6 px, filled with flat 128.
   x offset = mean of (head-center error, upper-body centroid error); skipped under 2 px. kc-Aopen takes kc-A's shift.
3. kc-Aopen: only the mouth and jaw region is pasted onto the shifted kc-A (feathered inside the region only).
   Every pixel outside the region is kc-A's, bit for bit.
4. kc-prop-floorpad: bounding box centred on the canvas, whole, flat 128 around it.
Writes the five PNGs and qa.json.
"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage

W, H, BG = 720, 1280, 128
zip_dir, anchor_path, out_dir = sys.argv[1:4]
os.makedirs(out_dir, exist_ok=True)
MAXSHIFT = 6


def load_raw(name):
    im = Image.open(os.path.join(zip_dir, name + '.jpeg')).convert('RGB')
    assert im.size[0] * 16 == im.size[1] * 9, im.size
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.int16)


def flat_bg(a, tol=7):
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    med = np.median(border, 0)
    near = np.abs(a - med).max(2) <= tol
    lab, _ = ndimage.label(near)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    out = a.copy()
    out[bg] = BG
    return out, int(bg.sum())


def fg_mask(a, thr=14, minpx=1500):
    off = np.abs(a - BG).max(2)
    m = off > thr
    m = ndimage.binary_opening(m, iterations=1)
    m = ndimage.binary_closing(m, iterations=3)
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    return np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= minpx])


def measure(a):
    m = fg_mask(a)
    ys, xs = np.where(m)
    top = int(ys.min())
    hx = np.where(m[top:top + 150].any(0))[0]
    ub = float(np.where(m[333:700])[1].mean())
    low = m[ys.max() - 14:ys.max() + 1]
    lx = np.where(low.any(0))[0]
    return dict(top=top, feet_row=int(ys.max()), head_cx=(hx.min() + hx.max()) / 2, ub_cx=round(ub, 1),
                feet_cx=(lx.min() + lx.max()) / 2, bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])


def translate(a, dx, dy):
    out = np.full_like(a, BG)
    ys, yd = (slice(0, H - dy), slice(dy, H)) if dy >= 0 else (slice(-dy, H), slice(0, H + dy))
    xs, xd = (slice(0, W - dx), slice(dx, W)) if dx >= 0 else (slice(-dx, W), slice(0, W + dx))
    out[yd, xd] = a[ys, xs]
    return out


def save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(out_dir, name + '.png'))


anc = np.asarray(Image.open(anchor_path).convert('RGB')).astype(np.int16)
am = measure(anc)
qa = {'anchor': am, 'frames': {}}

# ---- character frames
shifts = {}
frames = {}
for name in ['kc-A', 'kc-A2', 'kc-B']:
    a, nbg = flat_bg(load_raw(name))
    m = measure(a)
    e_head = am['head_cx'] - m['head_cx']
    e_ub = am['ub_cx'] - m['ub_cx']
    dx = (e_head + e_ub) / 2
    dx = 0 if abs(dx) < 2 else int(np.clip(round(dx), -MAXSHIFT, MAXSHIFT))
    dy = am['feet_row'] - m['feet_row']
    dy = 0 if abs(dy) < 1 else int(np.clip(dy, -MAXSHIFT, MAXSHIFT))
    shifts[name] = (dx, dy)
    frames[name] = (a, m, e_head, e_ub, nbg)
shifts['kc-Aopen'] = shifts['kc-A']
a_open, nbg_o = flat_bg(load_raw('kc-Aopen'))
frames['kc-Aopen'] = (a_open, measure(a_open), None, None, nbg_o)

final = {}
for name, (a, m, e_head, e_ub, nbg) in frames.items():
    dx, dy = shifts[name]
    b = translate(a, dx, dy) if (dx or dy) else a
    final[name] = b
    mm = measure(b)
    qa['frames'][name] = dict(size=[W, H], raw=m, shift_dx_dy=[dx, dy], bg_px_flattened=nbg, after=mm,
                              head_cx_error=round(mm['head_cx'] - am['head_cx'], 1),
                              ub_cx_error=round(mm['ub_cx'] - am['ub_cx'], 1),
                              feet_row_error=mm['feet_row'] - am['feet_row'])

# ---- mouth-only composite of kc-Aopen onto kc-A
A, O = final['kc-A'], final['kc-Aopen']
d = np.abs(A - O).max(2)
core = d > 20
face_box = np.zeros_like(core)
face_box[470:625, 250:430] = True          # the face below the eyes down to the neck, inside the head
core &= face_box
lab, n = ndimage.label(ndimage.binary_dilation(core, iterations=3))
sizes = ndimage.sum(core, lab, range(1, n + 1))
keep = [i + 1 for i, s in enumerate(sizes) if s >= 20]
region = np.isin(lab, keep)
region = ndimage.binary_dilation(region, iterations=5)
region = ndimage.binary_closing(region, iterations=6)
region = ndimage.binary_fill_holes(region) & face_box
inner = ndimage.binary_erosion(region, iterations=4)
alpha = ndimage.gaussian_filter(inner.astype(float), 2.0) * region
comp = np.rint(A * (1 - alpha[..., None]) + O * alpha[..., None]).astype(np.int16)
outside = ~region
identical_outside = bool((comp[outside] == A[outside]).all())
ys, xs = np.where(region)
qa['mouth_composite'] = dict(region_bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                             region_px=int(region.sum()), px_outside_region_differing_from_kcA=int((comp[outside] != A[outside]).sum()),
                             bit_identical_outside=identical_outside,
                             px_changed_inside=int((comp != A).any(2).sum()))
final['kc-Aopen'] = comp
np.save(os.path.join(out_dir, 'mouth_region.npy'), region)

# ---- floor pad: centred whole on flat grey
p, nbg = flat_bg(load_raw('kc-prop-floorpad'))
m = (np.abs(p - BG).max(2) > 3)
m = ndimage.binary_opening(m, iterations=2)
lab, n = ndimage.label(m)
sizes = ndimage.sum(m, lab, range(1, n + 1))
m = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= 300])
ys, xs = np.where(m)
x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
dx = int(round(W / 2 - (x0 + x1 + 1) / 2)); dy = int(round(H / 2 - (y0 + y1 + 1) / 2))
pc = translate(p, dx, dy)
m2 = np.abs(pc - BG).max(2) > 3
ys2, xs2 = np.where(ndimage.binary_opening(m2, iterations=2))
final['kc-prop-floorpad'] = pc
qa['kc-prop-floorpad'] = dict(size=[W, H], bbox_before=[x0, y0, x1, y1], shift_dx_dy=[dx, dy],
                              bbox_after=[int(xs2.min()), int(ys2.min()), int(xs2.max()), int(ys2.max())],
                              margins_lrtb=[int(xs2.min()), int(W - 1 - xs2.max()), int(ys2.min()), int(H - 1 - ys2.max())],
                              bg_px_flattened=nbg)

for k, v in final.items():
    save(v, k)
json.dump(qa, open(os.path.join(out_dir, 'qa.json'), 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print(json.dumps(qa, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)))
