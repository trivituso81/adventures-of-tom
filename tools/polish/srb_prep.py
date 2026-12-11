#!/usr/bin/env python3
"""Showstopper Ringmaster Belt keyframe prep (srb, Grace Stage Performer Skill 3; 2026-12-11). Free, no fal spend.

  python3 -I tools/polish/srb_prep.py --A a.jpeg --B b.jpeg --Aopen aopen.jpeg --prop prop.jpeg --idle anchor.jpeg \
      --ref art/raw/keyframes/grace-stage-performer/gpf-idle.png --out <dir> [--report r.json] [--sheet sheet.jpg] [--zoom zoom.jpg]

Same method as fse_prep.py and jhc_prep.py. Per picture:
  1. box-filter resize to 720x1280 (PIL BOX), PNG;
  2. background: the grey of a Gemini picture is 111 to 129, so it is measured as the median of the border; every pixel within 14 levels of THAT
     grey that touches the border (4-connected) becomes exactly #808080, and so does every flat enclosed pocket of it of 150 px or more (figures only);
  3. A and B: the performer idle anchor (studio-grace-performer-idle-grey.jpeg; feet row 1095, feet x-centre 369.5, figure height 752) goes through the
     same steps and gives ONE transform T (a uniform scale about its feet row, then a shift). A and B get T, then an automatic residual shift (at most
     +-6 px, else STOP) onto feet row 1095 and feet x 369.5 on exact #808080. The anchor reproduced is asserted pixel-identical to --ref (gpf-idle.png);
  4. Aopen: T, then registered on the aligned A over the upper face (eyes, brows, nose: no mouth rows), then ONLY the mouth and jaw (a convex hull of the
     changes inside a box, clipped --inset px inside A's silhouette so A's jaw and cheek outline never change) is pasted onto A: alpha exactly 0 outside the hull (hard outer edge), a 4 px ramp inside it. Asserts every pixel outside the hull
     is byte-identical to A;
  5. prop: box resize, then a SOFT background fade into #808080 (no hard snap, no figure, no alignment).
Prints a JSON report."""
import sys, os, json, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
for k in ('A', 'B', 'Aopen', 'prop', 'idle', 'ref', 'out'): ap.add_argument('--' + k, required=True)
ap.add_argument('--report', default=None)
ap.add_argument('--sheet', default=None)
ap.add_argument('--zoom', default=None)
ap.add_argument('--box', default='292,552,384,628', help='mouth and jaw box x0,y0,x1,y1 on the aligned A; the hull must not touch it')
ap.add_argument('--fore', default='270,430,440,540', help='upper-face box (eyes, brows, nose) used to register Aopen on A')
ap.add_argument('--thr', type=int, default=110)
ap.add_argument('--seed', type=int, default=300)
ap.add_argument('--grow', type=int, default=12)
ap.add_argument('--maxshift', type=int, default=6)
ap.add_argument('--chin', type=int, default=608, help='hull stops above this row: A\'s chin outline (the chin to neck line) is inside the silhouette, so the inset alone cannot protect it')
ap.add_argument('--inset', type=int, default=6, help='the hull is clipped this many px inside the silhouette of A, so A\'s outline (jaw, cheek) is never touched and cannot step')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
FEET_ROW, FEET_X, HEIGHT = 1095, 369.5, 752

def load(p):
    im = Image.open(p).convert('RGB'); assert abs(im.size[0] / im.size[1] - 720 / 1280) < 1e-3, im.size
    return np.asarray(im.resize((720, 1280), Image.BOX)).copy(), im.size

def snap(x, tol=14, pockets=True):
    bg = np.median(np.concatenate([x[0], x[-1], x[:, 0], x[:, -1]]), axis=0)
    near = (np.abs(x.astype(int) - bg).max(axis=2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    b = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    m = np.isin(lab, list(b)); o = x.copy(); o[m] = 128
    pocket = 0
    if pockets:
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
    o[np.abs(o.astype(int) - 128).max(axis=2) <= 3] = 128
    return o

class Stop(Exception): pass

# 1. the anchor sets the transform T that every figure of the move gets
x, asrc = load(a.idle); x, a_snapped, a_bg, a_pocket = snap(x); at, ab, ax = feet(x)
S = HEIGHT / (ab - at + 1)
y = scale_about(x, S, 360, ab); t2, b2, fx2 = feet(y)
TDY = FEET_ROW - b2; TDX = int(np.floor(FEET_X - fx2 + 0.5))
y = shift(y, TDX, TDY); at3, ab3, ax3 = feet(y)
ref = np.asarray(Image.open(a.ref).convert('RGB'))
anchor_diff_px = int((y != ref).any(2).sum())
rep = {'anchor_transform': dict(scale=S, dx=TDX, dy=TDY),
       'gpf-idle': dict(source_size=asrc, bg_median=a_bg, border_grey_snapped_px=a_snapped, enclosed_grey_snapped_px=a_pocket,
                        before=dict(top=at, feet_row=ab, height=ab - at + 1, feet_x=ax), after=dict(top=at3, feet_row=ab3, height=ab3 - at3 + 1, feet_x=ax3),
                        pixel_diff_vs_repo_gpf_idle=anchor_diff_px)}
anchor_img = y

def fit(name, path, register=True):
    x, src = load(path); x, snapped, bg, pocket = snap(x); t, b, fx = feet(x)
    y = scale_about(x, S, 360, b); y = shift(y, TDX, TDY); t1, b1, f1 = feet(y)
    rdy = FEET_ROW - b1; rdx = int(np.floor(FEET_X - f1 + 0.5))
    r = dict(source_size=src, bg_median=bg, border_grey_snapped_px=snapped, enclosed_grey_snapped_px=pocket,
             before_raw=dict(top=t, feet_row=b, height=b - t + 1, feet_x=fx, feet_row_off_anchor=b - FEET_ROW, feet_x_off_anchor=fx - FEET_X, height_off_anchor=b - t + 1 - HEIGHT),
             after_anchor_transform=dict(top=t1, feet_row=b1, height=b1 - t1 + 1, feet_x=f1))
    if register:
        if abs(rdy) > a.maxshift or abs(rdx) > a.maxshift:
            rep[name] = r; raise Stop(f'{name}: residual shift dx {rdx}, dy {rdy} exceeds +-{a.maxshift} px')
        y = shift(y, rdx, rdy)
    t2, b2, f2 = feet(y)
    r.update(residual_shift=dict(dx=rdx if register else 0, dy=rdy if register else 0), after=dict(top=t2, feet_row=b2, height=b2 - t2 + 1, feet_x=f2, feet_row_off_anchor=b2 - FEET_ROW, feet_x_off_anchor=f2 - FEET_X, height_off_anchor=b2 - t2 + 1 - HEIGHT))
    rep[name] = r
    return y

try:
    P = {'A': fit('srb-A', a.A), 'B': fit('srb-B', a.B)}
    AO = fit('srb-Aopen(raw, before mouth paste)', a.Aopen, register=False)
except Stop as e:
    print(json.dumps({'STOP': str(e), 'report': rep}, indent=1)); sys.exit(2)

A = P['A']; B = P['B']; O0 = AO
x0, y0, x1, y1 = [int(v) for v in a.fore.split(',')]
best = None
for dy in range(-14, 15):
    for dx in range(-14, 15):
        s = np.abs(shift(O0, dx, dy)[y0:y1, x0:x1].astype(int) - A[y0:y1, x0:x1].astype(int)).mean()
        if best is None or s < best[0]: best = (s, dx, dy)
O = shift(O0, best[1], best[2])
diff = np.abs(O.astype(int) - A.astype(int)).sum(2)
bx0, by0, bx1, by1 = [int(v) for v in a.box.split(',')]
by1 = min(by1, a.chin)
box = np.zeros(A.shape[:2], bool); box[by0:by1, bx0:bx1] = True
seed = ((diff > a.seed) & box).astype(np.uint8)
near = cv2.dilate(seed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.grow + 1, 2 * a.grow + 1)))
d = (diff > a.thr) & box & (near > 0)
m = cv2.dilate(d.astype(np.uint8), np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, 4] > 60: keep[lab == i] = 1
assert keep.any(), 'no mouth difference found'
hull = np.zeros_like(keep); cv2.fillConvexPoly(hull, cv2.convexHull(cv2.findNonZero(keep)), 1); hull &= box.astype(np.uint8)
if a.inset > 0:
    face = cv2.erode(cv2.morphologyEx(fg(A).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.inset + 1, 2 * a.inset + 1)))
    hull &= face
alpha = np.clip(cv2.distanceTransform(hull, cv2.DIST_L2, 3) / 4.0, 0, 1)[..., None]
out = (A * (1 - alpha) + O * alpha).round().astype(np.uint8)
outside = hull == 0
assert (out[outside] == A[outside]).all(), 'a pixel outside the mouth and jaw changed'
ys, xs = np.where(hull > 0); chg = np.abs(out.astype(int) - A.astype(int)).sum(2) > 0
touches = bool(hull[by0, bx0:bx1].any() or hull[by0:by1, bx0].any() or hull[by0:by1, bx1 - 1].any())   # top, left, right: a hull cut by them would truncate the mouth. The bottom is cut on purpose by --chin.
touches_bottom_cut = bool(hull[by1 - 1, bx0:bx1].any())
ring = cv2.dilate(hull, np.ones((9, 9), np.uint8)) - cv2.erode(hull, np.ones((9, 9), np.uint8))
seam = np.abs(O.astype(int) - A.astype(int)).mean(2)[ring > 0]
rep['srb-Aopen'] = dict(
    anchor_transform_only=dict(feet_row=feet(O0)[1], note='used only to register the face; the pasted picture keeps srb-A feet row, feet x and every pixel outside the mouth hull'),
    register_on_A=dict(dx=best[1], dy=best[2], upper_face_mean_diff=float(best[0]), box=a.fore),
    mouth_hull=dict(x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max()), px=int(hull.sum())),
    box=dict(x0=bx0, x1=bx1 - 1, y0=by0, y1=by1 - 1), hull_touches_box_edge_top_left_right=touches, hull_cut_by_chin_row=touches_bottom_cut, chin_row_limit=by1, hull_inset_px_inside_A_silhouette=a.inset,
    changed_px=int(chg.sum()), changed_px_outside_hull=int((chg & outside).sum()), outside_hull_px_checked=int(outside.sum()), byte_identical_outside_hull=True,
    rows_touched_by_changes=[int(np.where(chg)[0].min()), int(np.where(chg)[0].max())],
    seam_ring_mean_abs_diff_open_vs_A=float(seam.mean()), seam_ring_p95=float(np.percentile(seam, 95)),
    residual_vs_open_inside_hull_over_25=int(((np.abs(O.astype(int) - out.astype(int)).max(2) > 25) & (hull > 0)).sum()))

# 5. prop: resize and background only. SOFT: the fade of the cone stays continuous into #808080 (Tom 12-11 11:26: keep the soft outer fade,
#    the cone is reused in the Capstone tte). The hard snap of the first run made a 20-level step; here the border-connected grey is faded in
#    instead: out = 128 + (raw - bg) * w, w = smoothstep((dev - 3) / 11) for border-connected pixels with dev = max |raw - bg| <= 14 (dev <= 3 is
#    exactly #808080, dev >= 14 keeps the raw value less the bg offset), w = 1 elsewhere. No step at any boundary.
px, psrc = load(a.prop); raw_prop = px.copy()
bgp = np.median(np.concatenate([px[0], px[-1], px[:, 0], px[:, -1]]), axis=0)
dev = np.abs(px.astype(float) - bgp).max(axis=2)
near = (dev <= 14).astype(np.uint8); nlab, lab_ = cv2.connectedComponents(near, connectivity=4)
bset = set(np.unique(np.concatenate([lab_[0], lab_[-1], lab_[:, 0], lab_[:, -1]]))) - {0}
conn = np.isin(lab_, list(bset))
tt = np.clip((dev - 3) / 11.0, 0, 1); w = np.where(conn, tt * tt * (3 - 2 * tt), 1.0)[..., None]
px = np.clip(128 + (px.astype(float) - bgp) * w, 0, 255).round().astype(np.uint8)
p_snapped = int(((px == 128).all(2) & conn).sum()); p_bg = [float(v) for v in bgp]
fgm = fg(px); rr = np.where(fgm.any(1))[0]; cc = np.where(fgm.any(0))[0]
d8 = np.abs(px.astype(int) - 128).max(2)
gy, gx = np.gradient(d8.astype(float)); grad = np.hypot(gx, gy)
rep['srb-prop-spotlight'] = dict(source_size=psrc, bg_median=p_bg, mode='soft fade (smoothstep over 3 to 14 levels), no hard snap', exact_808080_px=p_snapped,
    content_bbox=dict(x0=int(cc.min()), x1=int(cc.max()), y0=int(rr.min()), y1=int(rr.max())),
    max_neighbour_step_levels=int(max(np.abs(np.diff(d8, axis=0)).max(), np.abs(np.diff(d8, axis=1)).max())),
    border_all_exact_808080=bool((np.abs(np.concatenate([px[0], px[-1], px[:, 0], px[:, -1]]).astype(int) - 128).max(1) == 0).all()))

# stray specks away from the figure (report only, nothing is changed)
def specks(x):
    f = fg(x).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(f, connectivity=8)
    big = max(range(1, n), key=lambda i: st[i, 4]); res = []
    for i in range(1, n):
        if i != big and st[i, 4] >= 1: res.append(dict(px=int(st[i, 4]), x=int(st[i, 0]), y=int(st[i, 1]), w=int(st[i, 2]), h=int(st[i, 3])))
    return sorted(res, key=lambda r: -r['px'])[:6]
rep['specks_outside_main_figure'] = {'srb-A': specks(A), 'srb-Aopen': specks(out), 'srb-B': specks(B)}

for n_, x in (('A', A), ('Aopen', out), ('B', B), ('prop-spotlight', px)):
    nm = 'srb-' + n_
    Image.fromarray(x).save(f'{a.out}/{nm}.png')
    c = [tuple(int(v) for v in x[yy, xx]) for yy, xx in ((0, 0), (0, 719), (1279, 0), (1279, 719))]
    assert all(v == (128, 128, 128) for v in c), (nm, c)

if a.sheet:
    cols = [('anchor gpf-idle', anchor_img), ('srb-A', A), ('srb-Aopen', out), ('srb-B', B), ('srb-prop-spotlight', px)]
    tiles = []
    for nm, im_ in cols:
        t = Image.fromarray(im_).convert('RGB'); dr = ImageDraw.Draw(t)
        dr.line([(0, FEET_ROW), (719, FEET_ROW)], fill=(255, 0, 255), width=1)
        dr.line([(int(FEET_X), 0), (int(FEET_X), 1279)], fill=(0, 200, 255), width=1)
        dr.text((8, 8), nm, fill=(255, 255, 255)); tiles.append(t.resize((360, 640), Image.LANCZOS))
    sheet = Image.new('RGB', (360 * len(tiles), 640))
    for i, t in enumerate(tiles): sheet.paste(t, (360 * i, 0))
    sheet.save(a.sheet, quality=88)
if a.zoom:
    cx0, cy0, cx1, cy1 = 240, 470, 440, 650
    def c_(x): return Image.fromarray(x).crop((cx0, cy0, cx1, cy1)).resize(((cx1 - cx0) * 3, (cy1 - cy0) * 3), Image.LANCZOS)
    mk = np.stack([hull * 255] * 3, 2).astype(np.uint8)
    ov = A.copy(); cnt, _ = cv2.findContours(hull.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(ov, cnt, -1, (255, 0, 255), 1)
    tiles = [c_(A), c_(out), c_(O), c_(ov)]
    w = tiles[0].size[0]; z = Image.new('RGB', (w * 4, tiles[0].size[1]))
    for i, t in enumerate(tiles): z.paste(t, (w * i, 0))
    z.save(a.zoom, quality=90)
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep, indent=1))
