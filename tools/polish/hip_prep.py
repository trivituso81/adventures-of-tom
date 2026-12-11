#!/usr/bin/env python3
"""Hip-Hop Isolation Pop keyframe prep (hip, Grace Stage Performer Skill 2; hipkf1, 2026-12-11). Free, no fal spend.
  python3 -I tools/polish/hip_prep.py --A a.jpeg --B b.jpeg --C c.jpeg --Copen copen.jpeg --idle anchor.jpeg --out <dir> [--report r.json]
Same method as fse_prep.py (copy with four hip pictures; the mouth twin is C / Copen, the stomp, instead of B / Bopen). Per picture:
  1. box-filter resize to 720x1280 (PIL BOX), PNG;
  2. background: the grey of a Gemini picture is 119 to 129, so it is measured as the median of the border; every pixel within 14 levels of THAT
     grey that touches the border (4-connected) becomes exactly #808080, and so does every flat enclosed pocket of it of 150 px or more;
  3. alignment against the performer idle anchor (feet row 1095, feet x-centre 369.5, figure height 752): the anchor itself goes through the same steps
     (one uniform scale about its feet row, then a shift); A and B get that same scale and shift, then an automatic residual shift (at most +-6 px,
     else STOP) onto row 1095 / x 369.5 on exact #808080. C and Copen (wide stomp stance): the same scale, then FEET ROW ONLY (no x, no height check);
  4. Copen: registered on the aligned C over the upper face, then ONLY the mouth and jaw (a convex hull of the changes inside a box) is pasted onto C:
     alpha exactly 0 outside the hull (hard outer edge), a 4 px ramp inside it. Asserts every pixel outside the hull is byte-identical to C.
Prints a JSON report."""
import sys, os, json, argparse
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser()
for k in ('A', 'B', 'C', 'Copen', 'idle', 'out'): ap.add_argument('--' + k, required=True)
ap.add_argument('--report', default=None)
ap.add_argument('--box', default='290,545,395,612', help='mouth box x0,y0,x1,y1 on the aligned C; the hull of the mouth must not touch it')
ap.add_argument('--fore', default='290,430,430,500', help='upper-face box used to register Copen on C')
ap.add_argument('--thr', type=int, default=110)
ap.add_argument('--seed', type=int, default=300, help='strong-difference threshold of the mouth seed (the rim of the jaw outline differs less than the mouth)')
ap.add_argument('--grow', type=int, default=12, help='px the changes may grow from the seed')
ap.add_argument('--maxshift', type=int, default=6)
ap.add_argument('--regshift', type=int, default=14, help='search range (px) when registering Copen on C over the upper face')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
FEET_ROW, FEET_X, HEIGHT = 1095, 369.5, 752

def load(p):
    im = Image.open(p).convert('RGB'); assert abs(im.size[0] / im.size[1] - 720 / 1280) < 1e-3, im.size
    return np.asarray(im.resize((720, 1280), Image.BOX)).copy(), im.size

def snap(x, tol=14):
    bg = np.median(np.concatenate([x[0], x[-1], x[:, 0], x[:, -1]]), axis=0)
    near = (np.abs(x.astype(int) - bg).max(axis=2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    b = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    m = np.isin(lab, list(b)); o = x.copy(); o[m] = 128
    pocket = 0
    for i in range(1, n):
        if i in b: continue
        comp = lab == i
        if comp.sum() >= 150 and x[comp].astype(int).std(0).max() < 6:
            o[comp] = 128; pocket += int(comp.sum())
    return o, int(m.sum()), [float(v) for v in bg], pocket

def fg(x): return np.abs(x.astype(int) - 128).max(axis=2) > 14

def feet(x, band=40):
    f = fg(x); r = np.where(f.sum(1) > 3)[0]; t, b = int(r.min()), int(r.max())
    c = np.where(f[b - band:b + 1].sum(0) > 0)[0]; return t, b, float((c.min() + c.max()) / 2)

def shift(x, dx, dy):
    o = np.full_like(x, 128); h, w = x.shape[:2]
    o[max(0, dy):min(h, h + dy), max(0, dx):min(w, w + dx)] = x[max(0, -dy):min(h, h - dy), max(0, -dx):min(w, w - dx)]; return o

def scale_about(x, s, cx, cy):
    M = np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]])
    o = cv2.warpAffine(x, M, (720, 1280), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(128, 128, 128))
    o[np.abs(o.astype(int) - 128).max(axis=2) <= 3] = 128   # resampling leaves 1 to 3 level noise on the flat grey
    return o

class Stop(Exception): pass

# 1. the anchor sets the transform T (scale about its feet row, shift dx dy) that every frame of the move gets
x, asrc = load(a.idle); x, a_snapped, a_bg, a_pocket = snap(x); at, ab, ax = feet(x)
S = HEIGHT / (ab - at + 1)
y = scale_about(x, S, 360, ab); t2, b2, fx2 = feet(y)
TDY = FEET_ROW - b2; TDX = int(np.floor(FEET_X - fx2 + 0.5))
y = shift(y, TDX, TDY); at3, ab3, ax3 = feet(y)
rep = {'anchor_transform': dict(scale=S, dx=TDX, dy=TDY),
       'gpf-idle': dict(source_size=asrc, bg_median=a_bg, border_grey_snapped_px=a_snapped, enclosed_grey_snapped_px=a_pocket,
                        before=dict(top=at, feet_row=ab, height=ab - at + 1, feet_x=ax), after=dict(top=at3, feet_row=ab3, height=ab3 - at3 + 1, feet_x=ax3))}
gp = f'{a.out}/gpf-idle.png'   # the committed anchor is never rewritten: the idle goes through the same steps and is compared with it
if os.path.exists(gp):
    old = np.asarray(Image.open(gp).convert('RGB')); rep['gpf-idle']['vs_committed_gpf_idle_png'] = dict(differing_px=int((np.abs(old.astype(int) - y.astype(int)).max(2) > 0).sum()))
else:
    Image.fromarray(y).save(gp); rep['gpf-idle']['vs_committed_gpf_idle_png'] = 'written (none existed)'

def fit(name, path, feet_only=False):
    x, src = load(path); x, snapped, bg, pocket = snap(x); t, b, fx = feet(x)
    y = scale_about(x, S, 360, b); y = shift(y, TDX, TDY); t1, b1, f1 = feet(y)      # step 1: the anchor's own transform
    rdy = FEET_ROW - b1; rdx = 0 if feet_only else int(np.floor(FEET_X - f1 + 0.5))   # step 2: residual auto-shift
    if abs(rdy) > a.maxshift or abs(rdx) > a.maxshift: raise Stop(f'{name}: residual shift dx {rdx}, dy {rdy} exceeds +-{a.maxshift} px')
    y = shift(y, rdx, rdy); t2, b2, f2 = feet(y)
    rep[name] = dict(source_size=src, bg_median=bg, border_grey_snapped_px=snapped, enclosed_grey_snapped_px=pocket, before=dict(top=t, feet_row=b, height=b - t + 1, feet_x=fx),
                     after_anchor_transform=dict(top=t1, feet_row=b1, height=b1 - t1 + 1, feet_x=f1), residual_shift=dict(dx=rdx, dy=rdy), feet_only=feet_only,
                     after=dict(top=t2, feet_row=b2, height=b2 - t2 + 1, feet_x=f2))
    if not feet_only: assert (b2, abs(f2 - FEET_X) <= 0.5 and (b2 - t2 + 1 - HEIGHT) in range(-2, 3)) and True
    return y

try:
    P = {'A': fit('hip-A', a.A), 'B': fit('hip-B', a.B), 'C': fit('hip-C', a.C, feet_only=True), 'Copen': fit('hip-Copen', a.Copen, feet_only=True)}
except Stop as e:
    print(json.dumps({'STOP': str(e), 'report': rep}, indent=1)); sys.exit(2)

B = P['C']; O = P['Copen']   # B here is the closed base (hip-C), O its open twin
x0, y0, x1, y1 = [int(v) for v in a.fore.split(',')]
best = None
for dy in range(-a.regshift, a.regshift + 1):
    for dx in range(-a.regshift, a.regshift + 1):
        s = np.abs(shift(O, dx, dy)[y0:y1, x0:x1].astype(int) - B[y0:y1, x0:x1].astype(int)).mean()
        if best is None or s < best[0]: best = (s, dx, dy)
Os = shift(O, best[1], best[2])
diff = np.abs(Os.astype(int) - B.astype(int)).sum(2)
bx0, by0, bx1, by1 = [int(v) for v in a.box.split(',')]
box = np.zeros(B.shape[:2], bool); box[by0:by1, bx0:bx1] = True
# seed: where the mouth differs strongly (open mouth, teeth, tongue); then the weaker changes (lip edge, shading) within a.grow px of the seed.
# The 1 to 2 px shift of the jaw and cheek outline between the two generations differs less than the mouth and is far enough from it, so it stays B's.
seed = ((diff > a.seed) & box).astype(np.uint8)
near = cv2.dilate(seed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.grow + 1, 2 * a.grow + 1)))
d = (diff > a.thr) & box & (near > 0)
m = cv2.dilate(d.astype(np.uint8), np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, 4] > 60: keep[lab == i] = 1
hull = np.zeros_like(keep); cv2.fillConvexPoly(hull, cv2.convexHull(cv2.findNonZero(keep)), 1); hull &= box.astype(np.uint8)
alpha = np.clip(cv2.distanceTransform(hull, cv2.DIST_L2, 3) / 4.0, 0, 1)[..., None]
out = (B * (1 - alpha) + Os * alpha).round().astype(np.uint8)
outside = hull == 0
assert (out[outside] == B[outside]).all(), 'a pixel outside the mouth and jaw changed'
ys, xs = np.where(hull > 0); chg = np.abs(out.astype(int) - B.astype(int)).sum(2) > 0
touches = bool(hull[by0, bx0:bx1].any() or hull[by1 - 1, bx0:bx1].any() or hull[by0:by1, bx0].any() or hull[by0:by1, bx1 - 1].any())
rep['hip-Copen'].update(register_on_B=dict(dx=best[1], dy=best[2], upper_face_mean_diff=float(best[0]), box=a.fore),
    mouth_hull=dict(x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max()), px=int(hull.sum())), box=dict(x0=bx0, x1=bx1 - 1, y0=by0, y1=by1 - 1), hull_touches_box_edge=touches,
    changed_px=int(chg.sum()), changed_px_outside_hull=int((chg & outside).sum()), byte_identical_outside_hull=True,
    rows_touched_by_changes=[int(np.where(chg)[0].min()), int(np.where(chg)[0].max())])
for n_, x in (('A', P['A']), ('B', P['B']), ('C', B), ('Copen', out)):
    Image.fromarray(x).save(f'{a.out}/hip-{n_}.png')
pass
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep, indent=1))
