#!/usr/bin/env python3
"""tools/studio/preexec_gate_v2.py (pipev2, card c-pipev2; the three-stage ladder pipev2fix1, card c-pipev2fix1; gatefind1, card c-gatefind1; Tom 2026-12-11): the automated QA gate every Animation Studio clip passes BEFORE Tom (the executive) sees it.
Six deterministic checks, no vision model, no network, $0.00. Same input, same answer.

  a) ENDPOINT LOCK   the clip's first frame against the start picture and its last frame against the end picture: foreground RMSE 9.0 or less (0..255, over
                     the pixels that are figure in either, edges 2 px in ignored) and the foot baseline (lowest figure row) within 4 px.
  b) MASS            the opaque area of every frame within 82% to 118% of the straight line from the first frame's area to the last frame's; no jump of 4.0%
                     or more between two frames.
  c) DEBRIS, WEBBING no floating opaque island of 20 to 400 px outside a named prop zone; every enclosed backdrop gap (flat as the backdrop and walled by
                     figure, the rule of local_matte_v2.py) has mean alpha under 0.15.
  d) HALO            the cut-out over #0a0a12 and over #f5f0e6: at most 1.5% of the outer 3 px still reads as neutral backdrop grey on BOTH swatches
                     (halofix1, Tom 2026-12-11: a border pixel is residual #808080 only when it is grey over the dark AND over the light swatch. A
                     soft edge of dark clothing turns mid-grey over the light swatch alone; that is anti-aliasing, not a halo).
                     gatefind1 (Tom 2026-12-11 22:46): a grey that belongs to the picture itself is not residual backdrop and is not counted. Two kinds:
                     grey that Stage 0 itself locks as interior grey (backdrop-coloured in the raw frame but closed in, not reachable from the corners:
                     the see-through glass of a jar behind its outline), and a grey of the locked start or end picture's own border (a glass rim, grey
                     shoes), matched by colour. A cut-out made too wide holds backdrop the flood DOES reach, which is never set aside.
  e) FACE CORRIDOR   the eye-nose-mouth box of the start picture is followed through the clip; a frame where it is covered (a sleeve or a hand wiped across
                     the face) for 2 frames or more fails. The same pass measures the nearest a bare limb comes to the face.
                     gatefind1 (Tom 2026-12-11 22:46): the NOSE AND MOUTH have a box of their own, placed under the two eyes of the start picture (and of
                     the end picture) and followed forward and backward. A frame is covered when that box matches neither picture's (under 0.50) and
                     the change came abruptly (it matches the frame before under 0.65: something moved in front; a mouth that opens arrives smoothly
                     and is not a cover), or when it matches under 0.30 however it came. Covered for 2 frames or more fails (face_wipe).
  f) BATTLE 3 SMOKE  (after the bake, before the push) the game is loaded headless: 0 console errors and 0 missing files, each baked clip's length on
                     screen within 0.15 s of the planned length, and a clip with a talking mouth really swaps to its *open picture and ends closed.

THE MATTING LADDER (claude/studio/standard-animations-brief.md v2.0; CLAUDE.md "Animation pipeline 2.0"). The gate decides every step; it sends nothing.
  Stage 0  stage0_local        tools/studio/local_matte_v2.py, $0.00. Every clip starts here.
  Stage 1  stage1_birefnet_v2  the hosted fal-ai/birefnet/v2/video (MIT BiRefNet), about $0.002 a clip, cleared by `fal_dispatch.py escalate --stage 1`.
                               ONLY when the Stage 0 cut-out fails a MATTE check (silhouette erosion above 3.5%, enclosed webbing above 0.15 alpha,
                               boundary chatter above 2.2% or a flicker island under 64 px, halo above 1.5%, an island only the cut-out detached), or when
                               neural edge refinement is asked for by name (--request-neural). The mask goes back through local_matte_v2.py
                               (--refine frames:<mask>): Stage 0's interior-grey protection and despill run again, then this gate runs again.
  Stage 2  stage2_bria_v3      bria/video/background-removal/v3, $0.05 a second, cleared by `fal_dispatch.py escalate --stage 2`. ONLY when the Stage 1
                               cut-out ALSO fails a matte check. There is no Stage 3: a Stage 2 cut-out that fails is a FAIL for Tom.
A failure of a, b, the debris half of c, or e is a fault of the VIDEO (fault_layer bridge): no cut-out can fix it, it is never sent up the ladder, and it is
never re-rolled blind (tools/studio/fal_dispatch.py allows one run per picture pair). Verdicts: PASS, ESCALATE_BIREFNET_V2 (go to Stage 1),
ESCALATE_BRIA_V3 (go to Stage 2), FAIL.

Usage (repo root):
  python3 -I tools/studio/preexec_gate_v2.py check <clip.mp4> --start <start.png> --end <end.png> --code guard [--matte <local_matte_v2 outdir | bria matte.webm>]
        [--request-neural] [--tier 2] [--batch <id>] [--cost 0.0736] [--face-box x0,y0,x1,y1] [--mouth-box x0,y0,x1,y1] [--prop-zone x0,y0,x1,y1 ...] [--out report.json]
        [--telemetry-dir <dir>]                 one cut-out, judged. With no --matte it makes the Stage 0 cut-out itself.
  python3 -I tools/studio/preexec_gate_v2.py ladder <clip.mp4> --start <start.png> --end <end.png> --code guard [--mask <the Stage 1 mask video or folder>]
        [--bria <the Stage 2 matte.webm>] [--request-neural] [--workdir <dir>] [same options as check]
                                                the whole ladder on one clip, as far as the results on hand allow: Stage 0, then Stage 1 only if Stage 0
                                                said so and --mask is given, then Stage 2 only if Stage 1 said so and --bria is given. It stops at the first
                                                paid step it has no result for and prints the dispatcher command that clears it. Nothing is sent from here.
  python3 -I tools/studio/preexec_gate_v2.py smoke <manifest.json>     {"clips":[{"id":"rose_prank_std_guard","expect_s":1.6,"lipsync":{...}|null}]}
Exit code: 0 PASS, 3 ESCALATE_BIREFNET_V2 (the Stage 1 quote is printed), 4 ESCALATE_BRIA_V3 (the Stage 2 quote is printed), 1 FAIL.
Test: python3 -I tools/studio/preexec_gate_test.py"""
import argparse, functools, glob, hashlib, http.server, json, os, socketserver, subprocess, sys, tempfile, threading, time
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import local_matte_v2 as LM
import fal_dispatch as FD      # the one table of endpoints and prices; nothing of it sends

LIMITS = {'endpoint_rmse': 9.0, 'foot_drift_px': 4, 'mass_lo': 0.82, 'mass_hi': 1.18, 'mass_jump': 0.04, 'island_lo': 20, 'island_hi': 400, 'webbing_alpha': 0.15,
          'halo_pct': 1.5, 'erosion_pct': 3.5, 'chatter_pct': 2.2, 'flicker_px': 64, 'face_ncc': 0.30, 'face_frames': 2, 'smoke_s': 0.15, 'mouth_ncc': 0.50, 'mouth_step': 0.65}
# e) mouth_ncc and mouth_step (gatefind1, 2026-12-11) are set on a replay of 84 stored clips, named in docs/CHANGES.md "gatefind1": in the 7 clips where a hand or forearm
# crosses the mouth the nose-and-mouth box matches 0.25 to 0.47 and the frame it arrives on matches the frame before 0.22 to 0.49; in the 4 clips where the
# mouth only opens wide it matches 0.41 to 0.49 but every frame matches the one before 0.84 or more; every other clip stays at 0.50 or more.
OWN_ZONE_PX, OWN_DE = 8.0, 3.0     # d) a picture's own border greys: taken from the outer 8 px of the start and end pictures' cut-outs, matched within Delta-E 3
# b) The 4.0% frame-to-frame limit is Tom's (2026-12-11). Replay of 21 accepted clips (Rose Prankster's 15, Deedee's ko1 and guard takes, 2026-12-11): the codes
# below jump 4.9% to 10.1% in their accepted takes, because an arm or leg leaving the body adds outline area in one frame with no change of mass. They get 12%;
# every other code keeps 4.0%. Change a number here only on a replay, and say so in docs/CHANGES.md.
MASS_JUMP_FAST = {'hit': 0.12, 'dodge': 0.12, 'ddg': 0.12, 'ko1': 0.12, 'ko2': 0.12, 'runstart': 0.12, 'runab': 0.12, 'runba': 0.12}
SWATCHES = {'dark #0a0a12': (0x12, 0x0a, 0x0a), 'light #f5f0e6': (0xe6, 0xf0, 0xf5)}   # BGR; dark first (halo_swatches reads them in this order)
# The matting ladder. The names are what telemetry's matte_stage_used holds and what fal_dispatch.py's `escalate` reads from a report.
STAGE0, STAGE1, STAGE2 = 'stage0_local', 'stage1_birefnet_v2', 'stage2_bria_v3'
STAGE_OF = {'stage0': STAGE0, 'local': STAGE0, 'stage1': STAGE1, 'stage2': STAGE2, 'bria_v3': STAGE2, STAGE0: STAGE0, STAGE1: STAGE1, STAGE2: STAGE2}   # frames.json of local_matte_v2.py says stage0 or stage1; 'local' and 'bria_v3' are pipev2's first names
BIREFNET_V2 = (FD.STAGE1, FD.STAGE1_CLIP_USD)       # Stage 1: per clip
BRIA_V3 = (FD.STAGE2, FD.price(FD.STAGE2))         # Stage 2: per second delivered
MATTE_CODES = ('silhouette_erosion', 'webbing', 'chatter', 'halo', 'matte_island')   # the failures a better cut-out can fix; anything else is the video's


# ---------- inputs ----------
def fit_key(path, w, h):
    """A 720 x 1280 start or end picture in the clip's frame, the way H3 Max follows its first picture: scaled to the clip's width, centre-cropped (or padded
    with the picture's own border colour) to the clip's height."""
    a = cv2.imread(path, cv2.IMREAD_COLOR)
    if a is None: sys.exit('cannot read ' + path)
    s = w / a.shape[1]; hh = int(round(a.shape[0] * s)); a = cv2.resize(a, (w, hh), interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
    if hh >= h: y0 = (hh - h) // 2; return a[y0:y0 + h]
    pad = np.empty((h, w, 3), np.uint8); pad[...] = np.median(LM.border_px(a), axis=0).round().astype(np.uint8); y0 = (h - hh) // 2; pad[y0:y0 + hh] = a; return pad


def read_matte(src, frames):
    """Returns (RGBA per clip frame, stage name, the matte's report). None: the Stage 0 cut-out is made here. A folder: a local_matte_v2.py outdir (Stage 0,
    or Stage 1 when it was made with a mask). A .webm: a finished Stage 2 matte."""
    if src is None:
        d = tempfile.mkdtemp(prefix='gate_'); rep, rgbas, use, _, _ = LM.matte_frames(frames, True, d, refine='none', quiet=True); return [rgbas[j] for j in use], STAGE0, rep
    if os.path.isdir(src):
        rep = json.load(open(os.path.join(src, 'frames.json'))); pics = {}
        for j in set(rep['map']): pics[j] = cv2.imread(os.path.join(src, 'a%04d.png' % j), cv2.IMREAD_UNCHANGED)
        if len(rep['map']) != len(frames): sys.exit('the matte has %d frames, the clip %d' % (len(rep['map']), len(frames)))
        return [pics[j] for j in rep['map']], STAGE_OF.get(rep.get('stage', 'stage0'), STAGE0), rep
    d = tempfile.mkdtemp(prefix='gatem_'); subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-i', src, '-pix_fmt', 'rgba', os.path.join(d, 'm%05d.png')], check=True)
    fs = sorted(glob.glob(os.path.join(d, 'm*.png')))
    if len(fs) != len(frames): sys.exit('the matte has %d frames, the clip %d' % (len(fs), len(frames)))
    out = []
    for f in fs:
        m = cv2.imread(f, cv2.IMREAD_UNCHANGED); out.append(m); os.remove(f)
    os.rmdir(d); return out, STAGE2, {'stage': STAGE2}


def silhouette(a):
    """The flood silhouette of a frame or picture on the backdrop (figure True), by the Stage 0 rule."""
    try: return ~LM.flood(a)[0]
    except ValueError: return np.ones(a.shape[:2], bool)


def y_max(m):
    r = np.nonzero(m.any(1))[0]; return int(r.max()) if len(r) else -1


# ---------- a) endpoint lock ----------
def endpoint(frame, key):
    """RMSE (0..255) between a clip frame and its picture over every pixel that is figure in either, the 2 px along the outline left out. Both are blurred by
    1.2 px first: an H.264 frame is softer than the PNG it was made from, and the unblurred RMSE of a clip that IS locked measures only that softness
    (10 to 12 on the accepted Rose Prankster set, kept in the report as rmse_raw). The blurred figure is what moves when the pose or the place moves."""
    sf, sk = silhouette(frame), silhouette(key); u = sf | sk
    edge = cv2.dilate((sf ^ cv2.erode(sf.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)   # 2 px each side of the outline
    m = u & ~edge
    def rm(x, y):
        d = x[m].astype(np.float32) - y[m].astype(np.float32); return float(np.sqrt((d * d).mean())) if d.size else 0.0
    return {'rmse': round(rm(cv2.GaussianBlur(frame, (0, 0), 1.2), cv2.GaussianBlur(key, (0, 0), 1.2)), 2), 'rmse_raw': round(rm(frame, key), 2), 'foot_drift_px': abs(y_max(sf) - y_max(sk)),
            'iou': round(float((sf & sk).sum()) / max(1.0, float(u.sum())), 4)}


# ---------- d) halo on two swatches ----------
def own_greys(keys, workdir=None):
    """The neutral greys that belong to the locked start and end pictures' own subject or prop (gatefind1, Tom 2026-12-11: a glass jar's rim, grey shoes), as
    a colour table. From each picture's own Stage 0 cut-out: the opaque pixels within OWN_ZONE_PX of its border that read neutral grey by the halo
    check's own measure AND are over the flood's Delta-E from the backdrop (a colour the matte itself calls backdrop is never the picture's own, so a
    cut-out made too wide can never hide behind this table). Returns a boolean table over Lab (L 0..100, a and b -16..16), grown by OWN_DE."""
    T = np.zeros((101, 33, 33), bool); grey = LM.to_lab(np.uint8([[(128, 128, 128)]]))[0, 0]; r = int(np.ceil(OWN_DE))
    off = [(i, j, k) for i in range(-r, r + 1) for j in range(-r, r + 1) for k in range(-r, r + 1) if i * i + j * j + k * k <= OWN_DE * OWN_DE]
    for key in keys:
        try: _, rg, use, _, _ = LM.matte_frames([key], False, workdir or tempfile.mkdtemp(prefix='gatek_'), refine='none', quiet=True)
        except ValueError: continue
        c = rg[use[0]]; op = c[..., 3] > 127; lab = LM.to_lab(c[..., :3]); bl = np.median(LM.border_px(LM.to_lab(key)), axis=0)
        m = op & (cv2.distanceTransform(op.astype(np.uint8), cv2.DIST_L2, 5) <= OWN_ZONE_PX) & (np.sqrt((lab[..., 1] - grey[1]) ** 2 + (lab[..., 2] - grey[2]) ** 2) < 6.0) \
            & (np.abs(lab[..., 0] - grey[0]) < 12.0) & (np.sqrt(((lab - bl) ** 2).sum(-1)) > LM.DE_FLOOD)
        for l, a, b in np.unique(np.round(lab[m]).astype(int), axis=0):
            for i, j, k in off:
                li, ai, bi = l + i, a + 16 + j, b + 16 + k
                if 0 <= li < 101 and 0 <= ai < 33 and 0 <= bi < 33: T[li, ai, bi] = True
    return T


def in_table(T, lab):
    q = np.round(lab).astype(int); li = np.clip(q[..., 0], 0, 100); ai = q[..., 1] + 16; bi = q[..., 2] + 16; ok = (ai >= 0) & (ai < 33) & (bi >= 0) & (bi < 33)
    out = np.zeros(lab.shape[:-1], bool); out[ok] = T[li[ok], ai[ok], bi[ok]]; return out


def halo_swatches(rgba, interior=None, own=None, backdrop=None):
    """Share (%) of the outer 3 px that reads as neutral backdrop grey after compositing, and is at least 10 Delta-E nearer to backdrop grey than to the
    figure colour further in (so grey clothes and grey hair are not a halo): over the dark swatch, over the light swatch, over EITHER (the larger of the
    two) and over BOTH at once. BOTH is the figure the gate decides by (halofix1, Tom 2026-12-11, card t-halofix-go): residual #808080 in an edge pixel
    reads the same grey whatever is behind it, while a semi-transparent edge pixel of dark clothing turns mid-grey over the light swatch alone (and one
    of light clothing over the dark swatch alone). The other three are reported for information.
    gatefind1 (Tom 2026-12-11 22:46, card t-gatefind-go): a pixel that reads grey on both swatches is still NOT counted when the grey is the picture's own:
      interior  a mask of the RAW frame's pixels that are backdrop-like but closed in (LM.flood: like and not outside): the grey Stage 0 locks at alpha 1.0;
      own       the colour table of own_greys(): a grey of the locked start or end picture's own border, over the flood's Delta-E from `backdrop`.
    `both` is then what is left (residual backdrop), `own_grey` what was set aside, `before_own_grey` the halofix1 count. With neither given they are equal."""
    al = rgba[..., 3].astype(np.float32) / 255.0; op = al > 0.5; out = {'dark': 0.0, 'light': 0.0, 'either': 0.0, 'both': 0.0, 'own_grey': 0.0, 'before_own_grey': 0.0}
    if not op.any(): return out
    d = cv2.distanceTransform(op.astype(np.uint8), cv2.DIST_L2, 5); ring = op & (d <= 3.0); core = (op & (d > 5.0)).astype(np.uint8)
    grey = LM.to_lab(np.uint8([[(128, 128, 128)]]))[0, 0]; hs = []
    lab_f = LM.to_lab(rgba[..., :3])
    if core.any():
        _, idx = cv2.distanceTransformWithLabels(1 - core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(core)
        lut = np.zeros((idx.max() + 1, 3), np.float32); lut[idx[ys, xs]] = lab_f[ys, xs]; inner = lut[idx]
    else: inner = None
    for bgr in SWATCHES.values():
        comp = (rgba[..., :3].astype(np.float32) * al[..., None] + np.float32(bgr) * (1 - al[..., None])).round().astype(np.uint8); lab = LM.to_lab(comp)
        de_g = np.sqrt(((lab - grey) ** 2).sum(-1)); chroma = np.sqrt((lab[..., 1] - grey[1]) ** 2 + (lab[..., 2] - grey[2]) ** 2)
        h = ring & (chroma < 6.0) & (np.abs(lab[..., 0] - grey[0]) < 12.0)
        if inner is not None: h &= (np.sqrt(((lab - inner) ** 2).sum(-1)) - de_g) >= 10.0
        hs.append(h)
    n = float(max(1, ring.sum())); sh = lambda m: 100.0 * float(m.sum()) / n; both = hs[0] & hs[1]; mine = np.zeros(both.shape, bool)
    if interior is not None: mine |= both & interior
    if own is not None: mine |= both & in_table(own, lab_f) & (np.sqrt(((lab_f - (grey if backdrop is None else backdrop)) ** 2).sum(-1)) > LM.DE_FLOOD)
    out.update(dark=sh(hs[0]), light=sh(hs[1]), both=sh(both & ~mine), own_grey=sh(mine), before_own_grey=sh(both)); out['either'] = max(out['dark'], out['light']); return out


def halo_dual(rgba):
    """The halo figure the gate decides by: the share that reads as backdrop grey on BOTH swatches (see halo_swatches)."""
    return halo_swatches(rgba)['both']


# ---------- e) face corridor ----------
def skin_mask(a, fig):
    y = cv2.cvtColor(a, cv2.COLOR_BGR2YCrCb); return fig & (y[..., 1] >= 135) & (y[..., 1] <= 180) & (y[..., 2] >= 85) & (y[..., 2] <= 135) & (y[..., 0] >= 60)


def auto_face_box(a, fig):
    """The eye-nose-mouth box of a standing picture: the middle of the biggest skin area in the top half of the figure. Returns (x0, y0, x1, y1, how)."""
    rows = np.nonzero(fig.any(1))[0]
    if not len(rows): return None
    top, bot = int(rows.min()), int(rows.max()); half = top + (bot - top) // 2
    sk = skin_mask(a, fig); sk[half:] = False
    n, lbl, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(sk.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), connectivity=8)
    if n > 1:
        k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); x, y, w, h, area = [int(v) for v in st[k]]
        if area >= 0.004 * fig.sum() and w >= 24 and h >= 24:
            return (x + int(0.12 * w), y + int(0.22 * h), x + int(0.88 * w), y + int(0.95 * h), 'skin')
    cols = np.nonzero(fig[top:top + max(8, (bot - top) // 4)].any(0))[0]
    if not len(cols): return None
    x0, x1 = int(cols.min()), int(cols.max()); hh = (bot - top) * 0.28; w = x1 - x0
    return (x0 + int(0.2 * w), top + int(0.38 * hh), x1 - int(0.2 * w), top + int(0.92 * hh), 'outline')


def track(frames, box, order):
    """Follows the grey patch of `box` (taken from the first frame of `order`) through the frames in that order. Returns {frame: (score, x, y)}."""
    x0, y0, x1, y1 = box; g0 = cv2.cvtColor(frames[order[0]], cv2.COLOR_BGR2GRAY); tpl = g0[y0:y1, x0:x1]; out = {}; px, py = x0, y0; H, W = g0.shape; th, tw = tpl.shape
    for i in order:
        g = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY); r = 40
        sx0, sy0, sx1, sy1 = max(0, px - r), max(0, py - r), min(W, px + tw + r), min(H, py + th + r)
        res = cv2.matchTemplate(g[sy0:sy1, sx0:sx1], tpl, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(res)
        if mx >= 0.5: px, py = sx0 + loc[0], sy0 + loc[1]      # follow only a confident match; a covered face keeps its last place
        out[i] = (float(mx), px, py)
    return out


def find_eyes(a, fig):
    """The two eyes of a picture: the two strongest dark round blobs in the head (iris and pupil), each with the white of the eye or its glint beside it,
    that mirror each other. Returns ((x, y, scale), (x, y, scale)), the one nearer the picture's left edge first, or None when no such pair is there
    (a profile, shut eyes, a covered face). Deterministic: a Laplacian-of-Gaussian blob search, no model."""
    rows = np.nonzero(fig.any(1))[0]
    if not len(rows): return None
    top, bot = int(rows.min()), int(rows.max()); H = bot - top
    g8 = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); g = g8.astype(np.float32); inside = cv2.erode(fig.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    R = np.zeros(g.shape, np.float32); S = np.zeros(g.shape, np.float32); k = a.shape[0] / 1344.0      # the scales are for a 768 x 1344 clip
    for s0 in (5.0, 7.0, 9.5, 13.0, 17.0):
        sc = max(1.2, s0 * k); r = (sc * sc) * cv2.Laplacian(cv2.GaussianBlur(g, (0, 0), sc), cv2.CV_32F, ksize=3); m = r > R; R[m] = r[m]; S[m] = sc
    R[~inside] = 0; R[top + int(0.34 * H):] = 0; R[:top + int(0.04 * H)] = 0          # the eyes sit in the upper third of the figure
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.int16); white = (lab[..., 0] >= 205) & (np.abs(lab[..., 1] - 128) <= 12) & ((lab[..., 2] - 128) <= 28) & ((lab[..., 2] - 128) >= -12)
    g2 = cv2.GaussianBlur(g, (0, 0), 2.0); w = max(5, int(round(25 * k)) | 1); pk = np.argwhere((R == cv2.dilate(R, np.ones((w, w), np.uint8))) & (R > 0)); cand = []
    for y, x in pk:
        sc = float(S[y, x]); rad = int(round(2.4 * sc))
        if int(white[max(0, y - rad):y + rad + 1, max(0, x - rad):x + rad + 1].sum()) < 4 or float(g2[y, x]) > 150: continue    # no white of the eye beside it, or not dark: a fist, a button, hair
        cand.append((float(R[y, x]), int(x), int(y), sc))
    cand.sort(reverse=True); cand = cand[:10]; best = None
    for i in range(len(cand)):
        for j in range(i + 1, len(cand)):
            r1, xa, ya, sa = cand[i]; r2, xb, yb, sb = cand[j]; dx = abs(xa - xb); dy = abs(ya - yb)
            if dx < 0.045 * H or dx > 0.17 * H or dy > 0.30 * dx or max(sa, sb) / min(sa, sb) > 2.0 or min(r1, r2) < 0.30 * cand[0][0]: continue
            r = int(round(2.2 * max(sa, sb))); pa = g8[ya - r:ya + r + 1, xa - r:xa + r + 1]; pb = g8[yb - r:yb + r + 1, xb - r:xb + r + 1]
            if pa.shape != pb.shape or pa.size == 0: continue
            mir = max(float(cv2.matchTemplate(pa, cv2.flip(pb, 1), cv2.TM_CCOEFF_NORMED)[0, 0]), float(cv2.matchTemplate(pa, pb, cv2.TM_CCOEFF_NORMED)[0, 0]))
            if mir < 0.30: continue                                                    # the two eyes look like each other
            sc = (r1 + r2 - 0.5 * abs(r1 - r2)) * (0.5 + mir)
            if best is None or sc > best[0]: best = (sc, (xa, ya, sa), (xb, yb, sb))
    return sorted(best[1:]) if best else None


def mouth_box(eyes, shape):
    """The nose-and-mouth box under a pair of eyes d apart: 1.5 d wide, centred between them, from 0.38 d to 1.30 d below the eye line."""
    (xa, ya, _), (xb, yb, _) = eyes; d = xb - xa; cx = (xa + xb) / 2.0; ey = (ya + yb) / 2.0; h, w = shape[:2]
    return (max(0, int(cx - 0.75 * d)), max(0, int(ey + 0.38 * d)), min(w, int(cx + 0.75 * d)), min(h, int(ey + 1.30 * d)))


def ncc_at(g, tpl, x, y, r):
    """The best match of a grey patch within r px of (x, y)."""
    th, tw = tpl.shape; H, W = g.shape; x0, y0, x1, y1 = max(0, x - r), max(0, y - r), min(W, x + tw + r), min(H, y + th + r)
    if th < 4 or tw < 4 or x1 - x0 < tw or y1 - y0 < th: return 1.0
    return float(cv2.matchTemplate(g[y0:y1, x0:x1], tpl, cv2.TM_CCOEFF_NORMED).max())


def mouth_corridor(frames, start, end, box=None):
    """gatefind1 (Tom 2026-12-11 22:46, card t-gatefind-go): the nose and mouth, on their own. The whole face box keeps matching while the eyes stay in
    view, so a forearm over the mouth and nose passed it (pictures 10 and 11 of both Deedee guard clips of the bake-off).
    The box is placed under the eyes of the start picture (or `box`, given in the start picture) and followed forward from that picture; the end
    picture's own box (under its own eyes, else where the forward track ended) is followed backward. A frame's match is the better of the two, so a face
    that changes on purpose still matches the picture it is heading for. step is how well a frame's box matches the frame before it.
    A run of frames under LIMITS['mouth_ncc'] is COVERED when a step into or inside it is under LIMITS['mouth_step'] (something moved in front); a run
    that came and went smoothly is a face that changed (a mouth opened wide) and only its frames under LIMITS['face_ncc'] count."""
    n = len(frames); es = None if box else find_eyes(start, silhouette(start)); ee = find_eyes(end, silhouette(end))
    if not box and not es and not ee:
        return {'placed': False, 'why': 'no pair of eyes found in the start or the end picture (a profile, shut eyes): give --mouth-box x0,y0,x1,y1 in the start picture, or look at the frames'}
    if box or es:
        mb = tuple(box[:4]) if box else mouth_box(es, start.shape); bwid, bhei = mb[2] - mb[0], mb[3] - mb[1]
        fw = track([start] + list(frames), mb, list(range(n + 1))); _, ex, ey = fw[n]
        mbe = mouth_box(ee, end.shape) if ee else (ex, ey, ex + bwid, ey + bhei); bw = track(list(frames) + [end], mbe, list(range(n, -1, -1)))
        how = 'given' if box else ('eyes of the start and end pictures' if ee else 'eyes of the start picture')
    else:       # only the end picture shows two eyes: its box, followed backward, then forward again from where that track reached the first frame
        mbe = mouth_box(ee, end.shape); bwid, bhei = mbe[2] - mbe[0], mbe[3] - mbe[1]; bw = track(list(frames) + [end], mbe, list(range(n, -1, -1)))
        _, sx, sy = bw[0]; mb = (sx, sy, sx + bwid, sy + bhei); f0 = track(list(frames), mb, list(range(n))); fw = {i + 1: f0[i] for i in range(n)}; how = 'eyes of the end picture'
    score = [max(fw[i + 1][0], bw[i][0]) for i in range(n)]; pos = [(fw[i + 1][1], fw[i + 1][2]) if fw[i + 1][0] >= bw[i][0] else (bw[i][1], bw[i][2]) for i in range(n)]
    G_ = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]; bwid, bhei = mb[2] - mb[0], mb[3] - mb[1]; step = [1.0]
    for i in range(1, n):
        qx, qy = pos[i - 1]; tpl = G_[i - 1][qy:qy + bhei, qx:qx + bwid]; step.append(ncc_at(G_[i], tpl, pos[i][0], pos[i][1], 8) if tpl.shape == (bhei, bwid) else 1.0)
    T, S, HARD = LIMITS['mouth_ncc'], LIMITS['mouth_step'], LIMITS['face_ncc']; cov = [False] * n; i = 0
    while i < n:
        if score[i] >= T: i += 1; continue
        j = i
        while j + 1 < n and score[j + 1] < T: j += 1
        abrupt = min(step[i:j + 1]) < S
        for q in range(i, j + 1): cov[q] = abrupt or score[q] < HARD
        i = j + 1
    run = worst = 0; first = None
    for i, c in enumerate(cov):
        run = run + 1 if c else 0
        if run > worst: worst = run
        if run >= LIMITS['face_frames'] and first is None: first = i - run + 2
    return {'placed': True, 'box': [int(v) for v in mb], 'box_from': how, 'min_match': round(min(score), 3), 'min_step': round(min(step), 3), 'covered_run_frames': worst, 'first_covered_frame': first,
            'covered_frames': [i + 1 for i, c in enumerate(cov) if c], 'match': [round(x, 2) for x in score], 'step': [round(x, 2) for x in step]}


def face_corridor(frames, figs, box):
    n = len(frames); x0, y0, x1, y1 = box[:4]; fw = track(frames, (x0, y0, x1, y1), list(range(n)))
    # the end picture's own face, found where the forward track ended, followed backward (a face that legitimately changes, eyes shut or head bowed, matches this one)
    _, ex, ey = fw[n - 1]; bw = track(frames, (ex, ey, ex + (x1 - x0), ey + (y1 - y0)), list(range(n - 1, -1, -1)))
    score = [max(fw[i][0], bw[i][0]) for i in range(n)]; pos = [(fw[i][1], fw[i][2]) if fw[i][0] >= bw[i][0] else (bw[i][1], bw[i][2]) for i in range(n)]
    run = worst_run = 0; first_bad = None
    for i, s in enumerate(score):
        run = run + 1 if s < LIMITS['face_ncc'] else 0
        if run > worst_run: worst_run = run
        if run >= LIMITS['face_frames'] and first_bad is None: first_bad = i - run + 2
    # nearest bare limb: skin outside the face box (grown by 15%) of at least 80 px, distance to the box
    mind = None; bwid, bhei = x1 - x0, y1 - y0; gx, gy = int(0.15 * bwid), int(0.15 * bhei)
    for i in range(n):
        px, py = pos[i]; sk = skin_mask(frames[i], figs[i]).astype(np.uint8); sk[max(0, py - gy - int(0.6 * bhei)):py + bhei + gy, max(0, px - gx):px + bwid + gx] = 0   # the face itself and the forehead above it
        k, lbl, st, _ = cv2.connectedComponentsWithStats(sk, connectivity=8); limb = np.isin(lbl, [j for j in range(1, k) if st[j, cv2.CC_STAT_AREA] >= 80])
        if not limb.any(): continue
        ys, xs = np.nonzero(limb); dx = np.maximum(np.maximum(px - xs, xs - (px + bwid)), 0); dy = np.maximum(np.maximum(py - ys, ys - (py + bhei)), 0)
        d = float(np.sqrt(dx * dx + dy * dy).min()); mind = d if mind is None else min(mind, d)
    return {'min_face_match': round(min(score), 3), 'covered_run_frames': worst_run, 'first_covered_frame': first_bad, 'min_hand_face_px': None if mind is None else round(mind, 1), 'box': list(box[:4]), 'box_from': box[4] if len(box) > 4 else 'given'}


# ---------- telemetry measures ----------
def motion(frames, figs):
    """max_joint_delta_px: the fastest any part of the figure moves between two frames (99.5th percentile of dense optical flow on the figure; a joint tracker
    is not needed for a ceiling). midline_crossover: frames in which the two feet, apart in the first frame, read as one blob in the lowest 8% of the figure."""
    mx = 0.0; prev = None
    for a, f in zip(frames, figs):
        g = cv2.cvtColor(cv2.resize(a, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        if prev is not None:
            fl = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 3, 21, 3, 5, 1.1, 0); mag = np.sqrt((fl ** 2).sum(-1)) * 2.0
            m = cv2.resize(f.astype(np.uint8), (g.shape[1], g.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
            if m.any(): mx = max(mx, float(np.percentile(mag[m], 99.5)))
        prev = g
    def feet(f):
        rows = np.nonzero(f.any(1))[0]
        if not len(rows): return 0
        top, bot = int(rows.min()), int(rows.max()); band = f[bot - max(6, int(0.08 * (bot - top))):bot + 1].any(0).astype(np.uint8)
        return int(cv2.connectedComponents(band[None, :], connectivity=4)[0] - 1)
    f0 = feet(figs[0]); cross = sum(1 for f in figs if f0 >= 2 and feet(f) < 2)
    return round(mx, 1), cross


# ---------- the checks ----------
def run_checks(frames, rgbas, start, end, stage, prop_zones=(), face_box=None, code='', mouth_box_=None):
    n = len(frames); h, w = frames[0].shape[:2]; R = {}; fails = []
    M = [r[..., 3] > 127 for r in rgbas]; FLD = []
    for a in frames:                     # one flood of each raw frame: the silhouette, the gaps, and the interior grey the halo count sets aside
        try: FLD.append(LM.flood(a))
        except ValueError: FLD.append(None)
    figs = [(~f[0]) if f is not None else np.ones((h, w), bool) for f in FLD]
    # a
    e0, e1 = endpoint(frames[0], start), endpoint(frames[-1], end); ok = max(e0['rmse'], e1['rmse']) <= LIMITS['endpoint_rmse'] and max(e0['foot_drift_px'], e1['foot_drift_px']) <= LIMITS['foot_drift_px']
    R['a_endpoint_lock'] = {'pass': ok, 'start': e0, 'end': e1}
    if not ok: fails.append(('endpoint_lock', 'bridge'))
    # b
    area = [float(m.sum()) for m in M]; lin = [area[0] + (area[-1] - area[0]) * (i / max(1, n - 1)) for i in range(n)]; ratio = [a / max(1.0, l) for a, l in zip(area, lin)]
    jumps = [abs(area[i] - area[i - 1]) / max(1.0, area[i - 1]) for i in range(1, n)]; jl = MASS_JUMP_FAST.get(code, LIMITS['mass_jump']); ok = min(ratio) >= LIMITS['mass_lo'] and max(ratio) <= LIMITS['mass_hi'] and (max(jumps) if jumps else 0) < jl
    R['b_mass'] = {'pass': ok, 'ratio_min': round(min(ratio), 3), 'ratio_max': round(max(ratio), 3), 'max_jump_pct': round(100 * (max(jumps) if jumps else 0), 2), 'jump_limit_pct': round(100 * jl, 1), 'worst_jump_frame': (int(np.argmax(jumps)) + 2) if jumps else None}
    if not ok: fails.append(('mass', 'bridge'))
    # c
    web_max = 0.0; web_n = 0; eros = []
    # floating islands per frame: (mask, area, box, floats in the raw frame too)
    FL = []
    for i, m in enumerate(M):
        k, lbl, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8); row = []
        if k > 2:
            main = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); fl = cv2.connectedComponents(figs[i].astype(np.uint8), connectivity=8)[1]; ys2, xs2 = np.nonzero(lbl == main)
            for j in range(1, k):
                ar = int(st[j, cv2.CC_STAT_AREA])
                if j == main or ar > LIMITS['island_hi']: continue
                x, y, ww, hh = [int(v) for v in st[j, :4]]; cx, cy = x + ww / 2, y + hh / 2
                if any(z[0] <= cx <= z[2] and z[1] <= cy <= z[3] for z in prop_zones): continue
                if not cv2.erode(cv2.copyMakeBorder((lbl[y:y + hh, x:x + ww] == j).astype(np.uint8), 2, 2, 2, 2, cv2.BORDER_CONSTANT), np.ones((3, 3), np.uint8)).any(): continue   # a hair wisp 1 or 2 px thick is not an island
                yy, xx = np.argwhere(lbl == j)[0]; floats = bool(fl[yy, xx] != fl[ys2[0], xs2[0]])
                if floats:   # a faint fragment (a pale stray hair the cut-out should have dropped) is the matte's fault, not a thing floating in the video
                    lab = LM.to_lab(frames[i][y:y + hh, x:x + ww]); bl = np.median(LM.border_px(LM.to_lab(frames[i][:8])), axis=0); pm = lbl[y:y + hh, x:x + ww] == j
                    if float(np.median(np.sqrt(((lab - bl) ** 2).sum(-1))[pm])) < LM.FAINT_DE: floats = False
                row.append((lbl == j, ar, [x, y, x + ww, y + hh], floats))
        FL.append(row)
    islands = []; flick = 0
    for i, row in enumerate(FL):
        if not row: continue
        near = np.zeros(M[0].shape, np.uint8)
        for q in (i - 1, i + 1):
            if 0 <= q < n:
                for mm, _, _, _ in FL[q]: near |= mm.astype(np.uint8)
        near = cv2.dilate(near, np.ones((7, 7), np.uint8)) > 0
        for mm, ar, box, raw in row:
            lasts = bool((near & mm).any())
            if not lasts and ar < LIMITS['flicker_px']: flick += 1; continue          # a one-frame island under 64 px: flicker (matte)
            if ar >= LIMITS['island_lo']: islands.append({'frame': i + 1, 'area': ar, 'box': box, 'floats_in_raw': raw, 'lasts': lasts})
    for i, (a, m, r) in enumerate(zip(frames, M, rgbas)):
        try:
            if FLD[i] is None: raise ValueError
            outside, like, de, bb, bl, _, dl, ch = FLD[i]; bstd = float(LM.border_px(dl[..., None]).std()); lb, comps = LM.enclosed(like, outside); al = r[..., 3].astype(np.float32) / 255.0
            for c, ar in comps:
                mm = lb == c
                if ar >= 40 and LM.flat_like_backdrop(dl, de, mm, bstd, 'strict'): web_n += 1; web_max = max(web_max, float(al[mm].mean()))
            # silhouette erosion: figure pixels more than 2 px inside the flood outline, clearly not backdrop, that the matte cut
            sure = (~outside) & ~like & (cv2.distanceTransform((~outside).astype(np.uint8), cv2.DIST_L2, 3) > 2.0)
            if sure.any(): eros.append(100.0 * float((sure & ~m).sum()) / float(sure.sum()))
        except ValueError: pass
    R['c_debris_webbing'] = {'pass': not islands and web_max < LIMITS['webbing_alpha'], 'islands': islands[:12], 'island_count': len(islands), 'enclosed_gaps': web_n, 'webbing_alpha_max': round(web_max, 3)}
    if any(x['floats_in_raw'] for x in islands): fails.append(('debris', 'bridge'))     # a piece that floats in the video itself
    if any(not x['floats_in_raw'] for x in islands): fails.append(('matte_island', 'matte'))   # a piece only the cut-out detached
    if web_max >= LIMITS['webbing_alpha']: fails.append(('webbing', 'matte'))
    # d
    own = own_greys([start, end])       # gatefind1: the locked pictures' own border greys; and per frame the interior grey Stage 0 locks
    hsw = [halo_swatches(r, None if f is None else (f[1] & ~f[0]), own, None if f is None else f[4]) for r, f in zip(rgbas, FLD)]; halo = [x['both'] for x in hsw]
    R['d_halo'] = {'pass': max(halo) <= LIMITS['halo_pct'], 'max_pct': round(max(halo), 3), 'mean_pct': round(float(np.mean(halo)), 3), 'worst_frame': int(np.argmax(halo)) + 1,
                   'own_grey_max_pct': round(max(x['own_grey'] for x in hsw), 3), 'before_own_grey_max_pct': round(max(x['before_own_grey'] for x in hsw), 3),   # set aside as the picture's own grey; the count before that
                   'dark_swatch_max_pct': round(max(x['dark'] for x in hsw), 3), 'light_swatch_max_pct': round(max(x['light'] for x in hsw), 3), 'both_swatches_max_pct': round(max(x['both'] for x in hsw), 3), 'either_swatch_max_pct': round(max(x['either'] for x in hsw), 3)}   # max_pct IS the both-swatches reading; dark, light and either are information
    if max(halo) > LIMITS['halo_pct']: fails.append(('halo', 'matte'))
    # e
    fb = face_box or auto_face_box(start, silhouette(start))
    if fb is None: R['e_face_corridor'] = {'pass': False, 'why': 'no face found in the start picture; give --face-box'}; fails.append(('face_box', 'bridge'))
    else:
        fc = face_corridor(frames, figs, fb); mc = mouth_corridor(frames, start, end, mouth_box_); fc['mouth'] = mc
        fc['pass'] = fc['covered_run_frames'] < LIMITS['face_frames'] and not (mc['placed'] and mc['covered_run_frames'] >= LIMITS['face_frames']); R['e_face_corridor'] = fc
        if not fc['pass']: fails.append(('face_wipe', 'bridge'))
    # the matte-only measures that send a clip up the ladder
    er = max(eros) if eros else 0.0; chat = 0.0
    for i in range(1, n):
        xm = M[i] ^ M[i - 1]; xs = figs[i] ^ figs[i - 1]; un = float((M[i] | M[i - 1]).sum())
        chat = max(chat, 100.0 * float((xm & ~cv2.dilate(xs.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)).sum()) / max(1.0, un))   # a change of the matte the figure's own outline did not make
    R['matte'] = {'stage': stage, 'erosion_pct': round(er, 3), 'chatter_pct': round(chat, 3), 'flicker_islands': flick,
                  'pass': er <= LIMITS['erosion_pct'] and chat <= LIMITS['chatter_pct'] and flick == 0}
    if er > LIMITS['erosion_pct']: fails.append(('silhouette_erosion', 'matte'))
    if chat > LIMITS['chatter_pct'] or flick: fails.append(('chatter', 'matte'))
    mj, cross = motion(frames, figs)
    R['measures'] = {'max_joint_delta_px': mj, 'midline_crossover': cross, 'min_hand_face_px': R['e_face_corridor'].get('min_hand_face_px'), 'endpoint_rmse': max(e0['rmse'], e1['rmse'])}
    return R, fails


def verdict_of(fails, stage, want_neural=False):
    """(verdict, fault_layer, failure_code). The matting ladder: a matte-only failure of Stage 0 goes to Stage 1 (the hosted BiRefNet), never straight to
    Bria; a matte-only failure of Stage 1 goes to Stage 2 (Bria v3); Stage 2 has nothing above it. A fault of the video is a FAIL at any stage and is never
    sent up. want_neural: neural edge refinement was asked for by name, so a Stage 0 cut-out that passes still goes to Stage 1."""
    stage = STAGE_OF.get(stage, stage)
    if not fails: return ('ESCALATE_BIREFNET_V2', '', 'neural_requested') if (want_neural and stage == STAGE0) else ('PASS', '', '')
    layers = {l for _, l in fails}; codes = '+'.join(c for c, _ in fails)
    if 'bridge' in layers: return 'FAIL', 'bridge', codes
    if stage == STAGE0: return 'ESCALATE_BIREFNET_V2', 'matte', codes
    if stage == STAGE1: return 'ESCALATE_BRIA_V3', 'matte', codes
    return 'FAIL', 'matte', codes


def sha_file(p):
    """sha256 of a clip file, or of the names and bytes of a folder of frames: what fal_dispatch.py keys a matte step on."""
    h = hashlib.sha256()
    for f in ([p] if os.path.isfile(p) else sorted(glob.glob(os.path.join(p, '*')))):
        if not os.path.isfile(p): h.update(os.path.basename(f).encode())
        with open(f, 'rb') as fh:
            for blk in iter(lambda: fh.read(1 << 20), b''): h.update(blk)
    return h.hexdigest()


def next_step(verdict, dur, clip='<clip>', batch='<batch>', code='<code>', report='<report.json>'):
    """The quote of the paid step a verdict asks for, and the one command that clears it. Nothing is sent from here."""
    if verdict == 'ESCALATE_BIREFNET_V2':
        return {'stage': 1, 'endpoint': BIREFNET_V2[0], 'usd': BIREFNET_V2[1], 'basis': 'one clip at about $%.3f (fal bills this endpoint by compute second, $0.000575 each)' % BIREFNET_V2[1], 'sent': False,
                'clear_with': 'python3 -I tools/studio/fal_dispatch.py escalate --stage 1 --clip %s --session <id> --batch %s --clip-code %s --move <move> --gate-report %s' % (clip, batch, code, report)}
    if verdict == 'ESCALATE_BRIA_V3':
        return {'stage': 2, 'endpoint': BRIA_V3[0], 'usd': round(dur * BRIA_V3[1], 4), 'basis': '%.3f s delivered x $%.2f a second' % (dur, BRIA_V3[1]), 'sent': False,
                'clear_with': 'python3 -I tools/studio/fal_dispatch.py escalate --stage 2 --clip %s --session <id> --batch %s --clip-code %s --move <move> --gate-report %s' % (clip, batch, code, report)}
    return None


def judge(frames, fps, rgbas, stage, mrep, start, end, code, clip='', tier=2, batch='', cost=0.0, face_box=None, prop_zones=(), want_neural=False, mouth_box=None):
    """One cut-out of one clip, judged: the report (no file is written)."""
    h, w = frames[0].shape[:2]; ks, ke = fit_key(start, w, h), fit_key(end, w, h)
    R, fails = run_checks(frames, rgbas, ks, ke, stage, prop_zones, face_box, code, mouth_box); v, layer, fcode = verdict_of(fails, stage, want_neural); dur = round(len(frames) / fps, 3)
    row = {'batch_id': batch, 'clip_code': code, 'tier': tier, 'duration_s': dur, 'cost_usd': round(float(cost), 4), 'max_joint_delta_px': R['measures']['max_joint_delta_px'], 'midline_crossover': R['measures']['midline_crossover'],
           'min_hand_face_px': R['measures']['min_hand_face_px'], 'endpoint_rmse': R['measures']['endpoint_rmse'], 'matte_stage_used': stage, 'verdict': v, 'fault_layer': layer, 'failure_code': fcode, 'resolution': '%dx%d' % (w, h)}
    rep = {'clip': os.path.basename(clip), 'clip_sha256': sha_file(clip) if (clip and os.path.exists(clip)) else None, 'frames': len(frames), 'fps': fps, 'checks': R, 'verdict': v, 'fault_layer': layer, 'failure_code': fcode, 'telemetry': row,
           'limits': LIMITS, 'matte_refine': mrep.get('refine'), 'matted_unique': mrep.get('unique')}
    nx = next_step(v, dur, clip or '<clip>', batch or '<batch>', code)
    if nx: rep['stage%d_quote' % nx['stage']] = nx
    return rep


def finish(rep, out=None, telemetry_dir=None, quiet=False):
    """Writes the report and the ONE telemetry row of the clip, and prints the result."""
    R, row, v = rep['checks'], rep['telemetry'], rep['verdict']
    if out:
        json.dump(rep, open(out, 'w'), indent=1)
        for k in ('stage1_quote', 'stage2_quote'):
            if k in rep: rep[k]['clear_with'] = rep[k]['clear_with'].replace('<report.json>', out)
        json.dump(rep, open(out, 'w'), indent=1)
    if telemetry_dir and row['batch_id']:
        os.makedirs(telemetry_dir, exist_ok=True)
        with open(os.path.join(telemetry_dir, row['batch_id'] + '.jsonl'), 'a') as f: f.write(json.dumps(row, sort_keys=True) + '\n')
    if not quiet:
        for st in rep.get('ladder', []): print('ladder %-19s %s%s  $%.4f' % (st['stage'], st['verdict'], (' (' + st['failure_code'] + ')') if st['failure_code'] else '', st['cost_usd']))
        for k in ('a_endpoint_lock', 'b_mass', 'c_debris_webbing', 'd_halo', 'e_face_corridor', 'matte'):
            c = dict(R[k]); p = c.pop('pass'); print(('ok   ' if p else 'FAIL ') + k + ' ' + json.dumps(c))
        mc = R['e_face_corridor'].get('mouth')
        if mc and not mc['placed']: print('note: the nose-and-mouth box was NOT placed (' + mc['why'] + '). Only the whole face box was checked.')
        print('gate: %s%s %s' % (v, (' (' + rep['fault_layer'] + ': ' + rep['failure_code'] + ')') if rep['failure_code'] else '', json.dumps(row)))
        for k, name in (('stage1_quote', 'Stage 1'), ('stage2_quote', 'Stage 2')):
            if k in rep: print('%s quote (NOT sent): %s $%.4f, %s\n  clear it with: %s' % (name, rep[k]['endpoint'], rep[k]['usd'], rep[k]['basis'], rep[k]['clear_with']))
        if rep.get('ladder_note'): print('note: ' + rep['ladder_note'])
    return rep


def check(clip, start, end, code, matte=None, tier=2, batch='', cost=0.0, face_box=None, prop_zones=(), out=None, telemetry_dir=None, quiet=False, want_neural=False, mouth_box=None):
    """One cut-out, judged. matte None: the Stage 0 cut-out is made here."""
    frames, fps, lossy = LM.read_frames(clip); fps = fps or 24.0
    rgbas, stage, mrep = read_matte(matte, frames)
    return finish(judge(frames, fps, rgbas, stage, mrep, start, end, code, clip, tier, batch, cost, face_box, prop_zones, want_neural, mouth_box), out, telemetry_dir, quiet)


def ladder(clip, start, end, code, send=None, want_neural=False, workdir=None, tier=2, batch='', cost=0.0, face_box=None, prop_zones=(), out=None, telemetry_dir=None, quiet=False, mouth_box=None):
    """The three-stage matting ladder on one clip, in order, no stage skipped. Returns the report of the cut-out the clip ends on, with `ladder` (one row
    per stage tried), `matte_cost_usd`, `matte_dir` or `matte_file`, and one telemetry row whose cost is the bridge plus the matte steps.

    `send(job)` is the ONLY way a paid stage happens. job = {'stage': 1 | 2, 'endpoint', 'quote_usd', 'clip', 'why', 'input', 'gate_report': the file with
    this gate's report of the stage below, which `fal_dispatch.py escalate --gate-report` asks for}; it returns
    {'path': <stage 1: the mask video or folder; stage 2: the matte .webm>, 'cost_usd': <what it cost>} or None when the step was not made (no go, a
    refusal of the dispatcher, no result yet). In a session `send` is `fal_dispatch.py escalate`, the one fal request and `complete`; in the tests it is a
    mock; with send None the ladder stops at the first paid step and reports it. Stage 2 is asked of `send` only after the Stage 1 cut-out failed here."""
    frames, fps, lossy = LM.read_frames(clip); fps = fps or 24.0; work = workdir or tempfile.mkdtemp(prefix='ladder_'); steps = []; spent = 0.0
    kw = dict(start=start, end=end, code=code, clip=clip, tier=tier, batch=batch, face_box=face_box, prop_zones=prop_zones, mouth_box=mouth_box)
    def step(rep, c): steps.append({'stage': rep['telemetry']['matte_stage_used'], 'verdict': rep['verdict'], 'fault_layer': rep['fault_layer'], 'failure_code': rep['failure_code'], 'cost_usd': round(float(c), 4)})
    def done(rep, **extra):
        rep['ladder'] = steps; rep['matte_cost_usd'] = round(spent, 4); rep['telemetry']['cost_usd'] = round(float(cost) + spent, 4); rep.update(extra); return finish(rep, out, telemetry_dir, quiet)
    def ask(stage, below):
        if send is None: return None
        os.makedirs(work, exist_ok=True); gr = os.path.join(work, 'gate-stage%d.json' % (stage - 1)); json.dump(below, open(gr, 'w'), indent=1); dur = below['telemetry']['duration_s']
        return send({'stage': stage, 'endpoint': FD.MATTE[stage], 'quote_usd': BIREFNET_V2[1] if stage == 1 else round(dur * BRIA_V3[1], 4), 'clip': clip, 'why': below['failure_code'], 'input': dict(FD.STAGE_INPUT[stage]), 'gate_report': gr})
    # Stage 0: free, always
    d0 = os.path.join(work, 'stage0'); m0, rg, use, _, _ = LM.matte_frames(frames, lossy, d0, fps, refine='none', quiet=True, name=os.path.basename(clip))
    r0 = judge(frames, fps, [rg[j] for j in use], STAGE0, m0, cost=cost, want_neural=want_neural, **kw); step(r0, 0.0)
    if r0['verdict'] != 'ESCALATE_BIREFNET_V2': return done(r0, matte_dir=d0)                      # PASS at $0.00, or a fault of the video
    # Stage 1: the hosted BiRefNet mask, then Stage 0's protections and the gate again
    got = ask(1, r0)
    if not got: return done(r0, matte_dir=d0)                                                      # not sent: the report carries the Stage 1 quote
    spent += float(got.get('cost_usd', BIREFNET_V2[1])); d1 = os.path.join(work, 'stage1')
    m1, rg, use, _, _ = LM.matte_frames(frames, lossy, d1, fps, refine='frames:' + got['path'], quiet=True, name=os.path.basename(clip))
    r1 = judge(frames, fps, [rg[j] for j in use], STAGE1, m1, cost=cost, **kw); step(r1, got.get('cost_usd', BIREFNET_V2[1]))
    if r1['verdict'] == 'PASS': return done(r1, matte_dir=d1)
    if r0['failure_code'] == 'neural_requested' and r1['fault_layer'] == 'matte':
        # Stage 0 had passed and the mask was only asked for: Bria v3 is for a clip BOTH stages failed, so the passing Stage 0 cut-out stands.
        r0['verdict'], r0['fault_layer'], r0['failure_code'] = 'PASS', '', ''; r0['telemetry'].update(verdict='PASS', fault_layer='', failure_code=''); r0.pop('stage1_quote', None)
        return done(r0, matte_dir=d0, ladder_note='the requested Stage 1 cut-out failed the gate (%s); the Stage 0 cut-out, which passed, is kept. Bria v3 is only for a clip both stages failed.' % r1['failure_code'])
    if r1['verdict'] != 'ESCALATE_BRIA_V3': return done(r1, matte_dir=d1)
    # Stage 2: Bria v3, only now
    got2 = ask(2, r1)
    if not got2: return done(r1, matte_dir=d1)                                                     # not sent: the report carries the Stage 2 quote
    c2 = float(got2.get('cost_usd', round(r1['telemetry']['duration_s'] * BRIA_V3[1], 4))); spent += c2
    rgbas, stage, m2 = read_matte(got2['path'], frames); r2 = judge(frames, fps, rgbas, STAGE2, m2, cost=cost, **kw); step(r2, c2)
    return done(r2, matte_file=got2['path'])


# ---------- f) headless Battle 3 smoke ----------
def find_chrome():
    for k in ('CHROME', 'CHROMIUM'):
        if os.environ.get(k) and os.path.exists(os.environ[k]): return os.environ[k]
    c = sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')) + ['/usr/bin/google-chrome', '/usr/bin/chromium']
    for p in c:
        if os.path.exists(p): return p
    return None


SMOKE_JS = """([clips])=>clips.map(c=>{ const C=BCLIPS[c.id]; if(!C) return {id:c.id,defined:false};
  const o={id:c.id,defined:true,ready:bclipReady(c.id),n:C.n,dur_s:C.dur/1000,kind:C.kind};
  if(c.lipsync){ try{ const L=b3cLip(C,c.lipsync,typeof b3gLipLine==='function'?b3gLipLine(c.lipsync):null); o.lip={n:L.n,dur_s:L.dur/1000,opens:L.seq.filter(i=>i===1).length,swaps:L.seq.filter((v,k)=>k>0&&v!==L.seq[k-1]).length,ends_closed:L.seq[L.seq.length-1]===0,frames_differ:C.frames[0]!==C.frames[1],line_found:typeof b3gLipLine==='function'&&!!b3gLipLine(c.lipsync)}; }catch(e){ o.lip={error:String(e)}; } }
  return o; })"""


def smoke(manifest, root=ROOT, quiet=False):
    """f) Loads index.html headless, waits for the clips, and reads what the engine would play. Returns the report dict."""
    from playwright.sync_api import sync_playwright
    clips = manifest['clips']; chrome = find_chrome()
    if not chrome: return {'pass': False, 'why': 'no Chromium found (set CHROME, or PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers)'}
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    class Srv(socketserver.ThreadingTCPServer):
        allow_reuse_address = True; daemon_threads = True
        def handle_error(self, *a): pass
    srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=root)); port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
    errs, missing = [], []
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=chrome, args=['--headless=new', '--no-proxy-server', '--no-sandbox']); pg = br.new_page(viewport={'width': 951, 'height': 648})
        pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
        pg.on('response', lambda r: missing.append(r.url.split('/', 3)[-1][:120]) if r.status == 404 else None)
        pg.goto('http://127.0.0.1:%d/index.html' % port); pg.wait_for_function("()=>typeof BCLIPS!=='undefined'&&typeof b3cLip==='function'&&typeof b3cWant==='function'", timeout=180000)
        pg.evaluate("([ids])=>{ paintedPin(ids.filter(i=>BCLIPS[i]).map(i=>'clip_'+i)); }", [[c['id'] for c in clips]])   # load the clips' pictures the way a fight does
        t0 = time.time()
        while time.time() - t0 < 30:
            if pg.evaluate("([ids])=>ids.every(i=>!BCLIPS[i]||bclipReady(i))", [[c['id'] for c in clips]]): break
            pg.wait_for_timeout(250)
        got = pg.evaluate(SMOKE_JS, [clips]); br.close()
    srv.shutdown(); rows = []; ok = not errs and not missing
    for c, g in zip(clips, got):
        r = dict(g); r['expect_s'] = c.get('expect_s')
        if not g.get('defined'): r['pass'] = False; r['why'] = 'clip is not defined in the game'
        else:
            play = g['lip']['dur_s'] if g.get('lip') and 'dur_s' in g['lip'] else g['dur_s']; r['played_s'] = round(play, 3)
            r['pass'] = (c.get('expect_s') is None or abs(play - c['expect_s']) <= LIMITS['smoke_s']) and (not c.get('lipsync') or (g.get('lip') and not g['lip'].get('error') and g['lip']['opens'] > 0 and g['lip']['ends_closed'] and g['lip']['frames_differ']))
        ok = ok and r['pass']; rows.append(r)
    rep = {'pass': ok, 'console_errors': errs[:10], 'missing_files': missing[:10], 'clips': rows}
    if not quiet:
        print(('ok   ' if not errs else 'FAIL ') + 'console errors: %d %s' % (len(errs), errs[:3])); print(('ok   ' if not missing else 'FAIL ') + 'missing files (404): %d %s' % (len(missing), missing[:3]))
        for r in rows: print(('ok   ' if r['pass'] else 'FAIL ') + json.dumps(r))
        print('smoke: ' + ('PASS' if ok else 'FAIL'))
    return rep


def boxes(v): return [tuple(int(x) for x in b.split(',')) for b in (v or [])]


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check'); c.add_argument('clip'); c.add_argument('--start', required=True); c.add_argument('--end', required=True); c.add_argument('--code', required=True); c.add_argument('--matte', default=None)
    c.add_argument('--tier', type=int, default=2); c.add_argument('--batch', default=''); c.add_argument('--cost', type=float, default=0.0); c.add_argument('--face-box', default=None)
    c.add_argument('--prop-zone', action='append'); c.add_argument('--out', default=None); c.add_argument('--telemetry-dir', default=None); c.add_argument('--request-neural', action='store_true'); c.add_argument('--mouth-box', default=None)
    l = sub.add_parser('ladder'); l.add_argument('clip'); l.add_argument('--start', required=True); l.add_argument('--end', required=True); l.add_argument('--code', required=True); l.add_argument('--mask', default=None); l.add_argument('--bria', default=None)
    l.add_argument('--request-neural', action='store_true'); l.add_argument('--workdir', default=None); l.add_argument('--tier', type=int, default=2); l.add_argument('--batch', default=''); l.add_argument('--cost', type=float, default=0.0)
    l.add_argument('--stage1-cost', type=float, default=None); l.add_argument('--stage2-cost', type=float, default=None); l.add_argument('--face-box', default=None); l.add_argument('--prop-zone', action='append'); l.add_argument('--out', default=None); l.add_argument('--telemetry-dir', default=None); l.add_argument('--mouth-box', default=None)
    s = sub.add_parser('smoke'); s.add_argument('manifest')
    A = ap.parse_args(); EXIT = {'PASS': 0, 'ESCALATE_BIREFNET_V2': 3, 'ESCALATE_BRIA_V3': 4}
    if A.cmd == 'check':
        rep = check(A.clip, A.start, A.end, A.code, A.matte, A.tier, A.batch, A.cost, boxes([A.face_box])[0] if A.face_box else None, boxes(A.prop_zone), A.out, A.telemetry_dir, want_neural=A.request_neural, mouth_box=boxes([A.mouth_box])[0] if A.mouth_box else None)
        sys.exit(EXIT.get(rep['verdict'], 1))
    elif A.cmd == 'ladder':
        if A.bria and not A.mask: sys.exit('--bria without --mask: Stage 2 (Bria v3) comes only after the Stage 1 (hosted BiRefNet) cut-out of this clip also failed the gate')
        def on_hand(job):   # the results the session already has, each made through fal_dispatch.py escalate; a missing one stops the ladder there
            p, c = (A.mask, A.stage1_cost) if job['stage'] == 1 else (A.bria, A.stage2_cost)
            return {'path': p, 'cost_usd': job['quote_usd'] if c is None else c} if p else None
        rep = ladder(A.clip, A.start, A.end, A.code, on_hand, A.request_neural, A.workdir, A.tier, A.batch, A.cost, boxes([A.face_box])[0] if A.face_box else None, boxes(A.prop_zone), A.out, A.telemetry_dir, mouth_box=boxes([A.mouth_box])[0] if A.mouth_box else None)
        sys.exit(EXIT.get(rep['verdict'], 1))
    else:
        sys.exit(0 if smoke(json.load(open(A.manifest)))['pass'] else 1)
