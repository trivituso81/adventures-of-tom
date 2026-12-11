"""jhc-A and jhc-B2 (sideways 90-degree midpoints of the Jazz-Hands Cartwheel): box resize to 720x1280, snap the connected
background and enclosed flat grey pockets to #808080, scale by the same 0.9869 the performer idle needed (same anchor, same
generator canvas; a sideways figure has no standing height to measure), shift vertically so the lowest floor contact is row 1095.
Usage: python3 -I tools/polish/jhc_mid_prep.py --A <file> --B2 <file> --out <dir> [--report <json>]"""
import sys, os, json, argparse
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
for k in ('A', 'B2', 'out'): ap.add_argument('--' + k, required=True)
ap.add_argument('--report', default=None); ap.add_argument('--scale', type=float, default=0.9869)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
ROW = 1095
def load(p):
    im = Image.open(p).convert('RGB'); assert abs(im.size[0] / im.size[1] - 720 / 1280) < 1e-3, im.size
    return np.asarray(im.resize((720, 1280), Image.BOX)).copy(), im.size
def snap(x, tol=14):
    bg = np.median(np.concatenate([x[0], x[-1], x[:, 0], x[:, -1]]), axis=0)
    near = (np.abs(x.astype(int) - bg).max(axis=2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    b = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    m = np.isin(lab, list(b)); o = x.copy(); o[m] = 128; pocket = 0
    for i in range(1, n):
        if i in b: continue
        comp = lab == i
        if comp.sum() >= 150 and x[comp].astype(int).std(0).max() < 6: o[comp] = 128; pocket += int(comp.sum())
    return o, int(m.sum()), [float(v) for v in bg], pocket
def fg(x): return np.abs(x.astype(int) - 128).max(axis=2) > 14
def ext(x):
    f = fg(x); r = np.where(f.sum(1) > 3)[0]; c = np.where(f.sum(0) > 3)[0]
    return int(r.min()), int(r.max()), int(c.min()), int(c.max())
rep = {}
for name, path in (('jhc-A', a.A), ('jhc-B2', a.B2)):
    x, src = load(path); x, sn, bg, pk = snap(x); t, b, l, r = ext(x)
    M = np.float32([[a.scale, 0, 360 - a.scale * 360], [0, a.scale, b - a.scale * b]])
    y = cv2.warpAffine(x, M, (720, 1280), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=(128, 128, 128))
    y[np.abs(y.astype(int) - 128).max(axis=2) <= 3] = 128
    t2, b2, l2, r2 = ext(y); dy = ROW - b2; o = np.full_like(y, 128)
    o[max(0, dy):1280 + min(0, dy)] = y[max(0, -dy):1280 - max(0, dy)]
    t3, b3, l3, r3 = ext(o); Image.fromarray(o).save(f'{a.out}/{name}.png')
    rep[name] = dict(source_file=os.path.basename(path), source_size=src, bg_median=bg, border_grey_snapped_px=sn, enclosed_grey_snapped_px=pk,
        scale=a.scale, shift_dy=dy, before=dict(top=t, lowest_row=b, x0=l, x1=r), after=dict(top=t3, lowest_row=b3, height=b3 - t3 + 1, x0=l3, x1=r3, margin_left=l3, margin_right=719 - r3))
print(json.dumps(rep, indent=1))
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
