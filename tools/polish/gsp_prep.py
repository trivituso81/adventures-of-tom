#!/usr/bin/env python3
"""Good-Scrunchie Pirouette keyframe prep (gsp, Grace Stage Performer Skill 4; gspkf1, 2026-12-11). Free, no fal spend.

  python3 -I tools/polish/gsp_prep.py --A a.jpeg --Aopen aopen.jpeg --B b.jpeg --Bopen bopen.jpeg --idle anchor.jpeg \
      --ref art/raw/keyframes/grace-stage-performer/gpf-idle.png --out <dir> [--report r.json] [--sheet sheet.jpg] [--zoomA a.jpg] [--zoomB b.jpg]

Same method as srb_prep.py, fse_prep.py and jhc_prep.py, with a mouth-only paste for BOTH pairs (A and Aopen, B and Bopen). Per picture:
  1. box-filter resize to 720x1280 (PIL BOX), PNG;
  2. background: the grey of a Gemini picture is 111 to 129, so it is measured as the median of the border; every pixel within 14 levels of THAT
     grey that touches the border (4-connected) becomes exactly #808080, and so does every flat enclosed pocket of it of 150 px or more;
  3. the performer idle anchor goes through the same steps and gives ONE transform T (a uniform scale about its feet row, then a shift). A, Aopen, B and
     Bopen get T. A then gets the automatic residual shift (at most +-6 px, else STOP) onto feet row 1095 and feet x 369.5. B gets the residual shift on
     the FEET ROW ONLY (at most +-6 px, else STOP): its x is left as drawn (Tom, t-gspb-x, 12-11: her feet are together, so their middle is 26 px left
     of the anchor's while head and shorts sit within 2 px of gsp-A; same as fse-C and hip-C). The anchor reproduced is asserted pixel-identical to --ref;
  4. Aopen and Bopen: T, then registered on A (B) over the upper face (eyes, brows, nose: no mouth rows), then ONLY the mouth and jaw (a convex hull of
     the changes inside a box, clipped --inset px inside the closed picture's silhouette so its jaw and cheek outline never change) is pasted onto A (B):
     alpha exactly 0 outside the hull (hard outer edge), a 4 px ramp inside it. Asserts every pixel outside the hull is byte-identical to A (B).
Prints a JSON report."""
import sys, os, json, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
for k in ('A', 'Aopen', 'B', 'Bopen', 'idle', 'ref', 'out'): ap.add_argument('--' + k, required=True)
ap.add_argument('--report', default=None)
ap.add_argument('--sheet', default=None)
ap.add_argument('--zoomA', default=None)
ap.add_argument('--zoomB', default=None)
ap.add_argument('--boxA', default='292,552,384,628', help='mouth and jaw box x0,y0,x1,y1 on the aligned A; the hull must not touch its top, left or right')
ap.add_argument('--boxB', default='292,552,384,628')
ap.add_argument('--fore', default='270,430,440,540', help='upper-face box (eyes, brows, nose) used to register an open picture on its closed one')
ap.add_argument('--thr', type=int, default=110)
ap.add_argument('--seed', type=int, default=300)
ap.add_argument('--grow', type=int, default=12)
ap.add_argument('--maxshift', type=int, default=6)
ap.add_argument('--chinA', type=int, default=608)
ap.add_argument('--chinB', type=int, default=608)
ap.add_argument('--inset', type=int, default=6)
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
assert anchor_diff_px == 0, 'the anchor did not reproduce gpf-idle.png'
anchor_img = y

def fit(name, path, mode):
    """mode: 'full' residual dx and dy (at most maxshift each); 'row' residual dy only, x as drawn; 'none' anchor transform only."""
    x, src = load(path); x, snapped, bg, pocket = snap(x); t, b, fx = feet(x)
    y = scale_about(x, S, 360, b); y = shift(y, TDX, TDY); t1, b1, f1 = feet(y)
    rdy = FEET_ROW - b1; rdx = int(np.floor(FEET_X - f1 + 0.5))
    r = dict(source_size=src, bg_median=bg, border_grey_snapped_px=snapped, enclosed_grey_snapped_px=pocket,
             before_raw=dict(top=t, feet_row=b, height=b - t + 1, feet_x=fx),
             after_anchor_transform=dict(top=t1, feet_row=b1, height=b1 - t1 + 1, feet_x=f1))
    if mode != 'none':
        if abs(rdy) > a.maxshift or (mode == 'full' and abs(rdx) > a.maxshift):
            rep[name] = r; raise Stop(f'{name}: residual shift dx {rdx}, dy {rdy} exceeds +-{a.maxshift} px')
        y = shift(y, rdx if mode == 'full' else 0, rdy)
    t2, b2, f2 = feet(y)
    r.update(residual_shift=dict(dx=rdx if mode == 'full' else 0, dy=rdy if mode != 'none' else 0, x_left_as_drawn=(mode == 'row'), x_would_need=rdx),
             after=dict(top=t2, feet_row=b2, height=b2 - t2 + 1, feet_x=f2, feet_row_off_anchor=b2 - FEET_ROW, feet_x_off_anchor=f2 - FEET_X, height_off_anchor=b2 - t2 + 1 - HEIGHT))
    rep[name] = r
    return y

try:
    A = fit('gsp-A', a.A, 'full'); B = fit('gsp-B', a.B, 'row')
    AO = fit('gsp-Aopen (anchor transform only, before the mouth paste)', a.Aopen, 'none')
    BO = fit('gsp-Bopen (anchor transform only, before the mouth paste)', a.Bopen, 'none')
except Stop as e:
    print(json.dumps({'STOP': str(e), 'report': rep}, indent=1)); sys.exit(2)

def mouth_paste(name, C, O0, box_s, chin):
    x0, y0, x1, y1 = [int(v) for v in a.fore.split(',')]
    best = None
    for dy in range(-14, 15):
        for dx in range(-14, 15):
            s = np.abs(shift(O0, dx, dy)[y0:y1, x0:x1].astype(int) - C[y0:y1, x0:x1].astype(int)).mean()
            if best is None or s < best[0]: best = (s, dx, dy)
    O = shift(O0, best[1], best[2])
    diff = np.abs(O.astype(int) - C.astype(int)).sum(2)
    bx0, by0, bx1, by1 = [int(v) for v in box_s.split(',')]
    by1 = min(by1, chin)
    box = np.zeros(C.shape[:2], bool); box[by0:by1, bx0:bx1] = True
    seed = ((diff > a.seed) & box).astype(np.uint8)
    near = cv2.dilate(seed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.grow + 1, 2 * a.grow + 1)))
    d = (diff > a.thr) & box & (near > 0)
    m = cv2.dilate(d.astype(np.uint8), np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] > 60: keep[lab == i] = 1
    assert keep.any(), name + ': no mouth difference found'
    hull = np.zeros_like(keep); cv2.fillConvexPoly(hull, cv2.convexHull(cv2.findNonZero(keep)), 1); hull &= box.astype(np.uint8)
    if a.inset > 0:
        face = cv2.erode(cv2.morphologyEx(fg(C).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.inset + 1, 2 * a.inset + 1)))
        hull &= face
    alpha = np.clip(cv2.distanceTransform(hull, cv2.DIST_L2, 3) / 4.0, 0, 1)[..., None]
    out = (C * (1 - alpha) + O * alpha).round().astype(np.uint8)
    outside = hull == 0
    assert (out[outside] == C[outside]).all(), name + ': a pixel outside the mouth and jaw changed'
    ys, xs = np.where(hull > 0); chg = np.abs(out.astype(int) - C.astype(int)).sum(2) > 0
    touches = bool(hull[by0, bx0:bx1].any() or hull[by0:by1, bx0].any() or hull[by0:by1, bx1 - 1].any())
    cut = bool(hull[by1 - 1, bx0:bx1].any())
    ring = cv2.dilate(hull, np.ones((9, 9), np.uint8)) - cv2.erode(hull, np.ones((9, 9), np.uint8))
    seam = np.abs(O.astype(int) - C.astype(int)).mean(2)[ring > 0]
    rep[name] = dict(
        register_on_closed=dict(dx=best[1], dy=best[2], upper_face_mean_diff=float(best[0]), box=a.fore),
        mouth_hull=dict(x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max()), px=int(hull.sum())),
        box=dict(x0=bx0, x1=bx1 - 1, y0=by0, y1=by1 - 1), hull_touches_box_edge_top_left_right=touches, hull_cut_by_chin_row=cut, chin_row_limit=by1,
        hull_inset_px_inside_closed_silhouette=a.inset,
        changed_px=int(chg.sum()), changed_px_outside_hull=int((chg & outside).sum()), outside_hull_px_checked=int(outside.sum()), byte_identical_outside_hull=True,
        rows_touched_by_changes=[int(np.where(chg)[0].min()), int(np.where(chg)[0].max())],
        seam_ring_mean_abs_diff_open_vs_closed=float(seam.mean()), seam_ring_p95=float(np.percentile(seam, 95)),
        residual_vs_open_inside_hull_over_25=int(((np.abs(O.astype(int) - out.astype(int)).max(2) > 25) & (hull > 0)).sum()))
    return out, O, hull

AOUT, AO_reg, hullA = mouth_paste('gsp-Aopen', A, AO, a.boxA, a.chinA)
BOUT, BO_reg, hullB = mouth_paste('gsp-Bopen', B, BO, a.boxB, a.chinB)

def specks(x):
    f = fg(x).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(f, connectivity=8)
    big = max(range(1, n), key=lambda i: st[i, 4]); res = []
    for i in range(1, n):
        if i != big and st[i, 4] >= 1: res.append(dict(px=int(st[i, 4]), x=int(st[i, 0]), y=int(st[i, 1]), w=int(st[i, 2]), h=int(st[i, 3])))
    return sorted(res, key=lambda r: -r['px'])[:6]
rep['specks_outside_main_figure'] = {'gsp-A': specks(A), 'gsp-Aopen': specks(AOUT), 'gsp-B': specks(B), 'gsp-Bopen': specks(BOUT)}
for nm, im_ in (('gsp-A', A), ('gsp-B', B), ('gsp-Aopen', AOUT), ('gsp-Bopen', BOUT)):
    cols = fg(im_).any(0); xs_ = np.where(cols)[0]
    rep[nm + '-extent'] = dict(x0=int(xs_.min()), x1=int(xs_.max()), margin_left=int(xs_.min()), margin_right=int(719 - xs_.max()))

for n_, x in (('A', A), ('Aopen', AOUT), ('B', B), ('Bopen', BOUT)):
    nm = 'gsp-' + n_
    Image.fromarray(x).save(f'{a.out}/{nm}.png')
    c = [tuple(int(v) for v in x[yy, xx]) for yy, xx in ((0, 0), (0, 719), (1279, 0), (1279, 719))]
    assert all(v == (128, 128, 128) for v in c), (nm, c)

if a.sheet:
    cols = [('anchor gpf-idle', anchor_img), ('gsp-A', A), ('gsp-Aopen', AOUT), ('gsp-B', B), ('gsp-Bopen', BOUT)]
    tiles = []
    for nm, im_ in cols:
        t = Image.fromarray(im_).convert('RGB'); dr = ImageDraw.Draw(t)
        dr.line([(0, FEET_ROW), (719, FEET_ROW)], fill=(255, 0, 255), width=1)
        dr.line([(int(FEET_X), 0), (int(FEET_X), 1279)], fill=(0, 200, 255), width=1)
        dr.text((8, 8), nm, fill=(255, 255, 255)); tiles.append(t.resize((360, 640), Image.LANCZOS))
    sheet = Image.new('RGB', (360 * len(tiles), 640))
    for i, t in enumerate(tiles): sheet.paste(t, (360 * i, 0))
    sheet.save(a.sheet, quality=88)

def zoom(path, C, out, O, hull):
    cx0, cy0, cx1, cy1 = 240, 470, 440, 650
    def c_(x): return Image.fromarray(x).crop((cx0, cy0, cx1, cy1)).resize(((cx1 - cx0) * 3, (cy1 - cy0) * 3), Image.LANCZOS)
    ov = C.copy(); cnt, _ = cv2.findContours(hull.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(ov, cnt, -1, (255, 0, 255), 1)
    tiles = [c_(C), c_(out), c_(O), c_(ov)]
    w = tiles[0].size[0]; z = Image.new('RGB', (w * 4, tiles[0].size[1]))
    for i, t in enumerate(tiles): z.paste(t, (w * i, 0))
    z.save(path, quality=90)
if a.zoomA: zoom(a.zoomA, A, AOUT, AO_reg, hullA)
if a.zoomB: zoom(a.zoomB, B, BOUT, BO_reg, hullB)
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep, indent=1))
