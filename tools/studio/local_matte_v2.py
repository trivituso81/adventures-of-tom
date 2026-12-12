#!/usr/bin/env python3
"""tools/studio/local_matte_v2.py (pipev2, card c-pipev2; the three-stage ladder pipev2fix1, card c-pipev2fix1, Tom 2026-12-11): the cut-out of an Animation Studio
clip or still on flat grey #808080. It is Stage 0 of the matting ladder, and it is run again on top of the Stage 1 mask.

THE LADDER (claude/studio/standard-animations-brief.md v2.0; the QA gate tools/studio/preexec_gate_v2.py decides each step, tools/studio/fal_dispatch.py is the
only door for the two paid ones):
  Stage 0  $0.00            this tool with --refine none: steps a, b and d below, plus the free gap rule of step c.
  Stage 1  about $0.002     the hosted fal-ai/birefnet/v2/video (MIT BiRefNet) makes a mask, ONLY when Stage 0 failed the gate's matte checks or neural edge
                            refinement was asked for by name. This tool then runs again with --refine frames:<mask>: the flood outline, the interior-grey
                            protection and the despill are Stage 0's own; the mask decides only the enclosed gaps and the 6 px band. Then the gate again.
  Stage 2  $0.05 a second   bria/video/background-removal/v3, ONLY when Stage 1 also failed the gate. Never Bria RMBG 3.0 weights (non-commercial).

What this tool does:
  a) DEDUP    every frame is keyed by the sha256 of its decoded pixels. A frame seen before (a static hold, a *open mouth-swap still, a prop cut-out that is
              used in three moves) is matted once and stored once as a single PNG; frames.json maps every clip frame to its PNG. A lossy video never repeats
              a frame exactly, so a frame that differs from the last matted one by codec noise only (--hold-tol, mean absolute difference per channel)
              is a hold and reuses that picture too.
  b) FLOOD    the backdrop colour is the median of the frame border. A flood fill runs inward from all four corners through pixels within Delta-E 8
              (CIE76) of it. Only what the flood reaches is background: grey that is not connected to a corner (a grey shirt, a grey prop) is INTERIOR
              GREY and stays locked at alpha 1.0.
  c) GAPS AND THE BAND
              Stage 0 (no mask): an enclosed grey area is cut only when it is the backdrop itself (as flat and as light as the border) AND walled by
              clearly coloured figure; everything else enclosed stays locked. The 6 px band along the outline is solved from colour.
              Stage 1 (a mask): the mask decides an enclosed area, but may cut it only when its lightness is the backdrop's (a shaded or textured grey
              area is never cut, whatever the mask says: the interior-grey protection), and it decides the faint pixels of the 6 px band (soft hair, a
              grey fringe). It never moves the outline the flood found and never touches anything deeper than the band.
  d) DESPILL  every pixel with alpha 0.08 to 0.95 is un-premultiplied against the backdrop (colour = backdrop + (pixel - backdrop) / alpha), so no #808080
              is left in an edge pixel to show as a halo over the dark Battle 3 backgrounds. Below 0.08 is cut, above 0.95 is solid.

RAM (measured 2026-12-11 in the 8 GB, 2 core session container): onnxruntime on CPU passed 6 GB on ONE 1024 x 1024 frame with BiRefNet_lite (214 MB of
weights) and was stopped, so the mask of Stage 1 is made by the hosted endpoint. --refine onnx (a local BiRefNet, the same mask at $0.00) refuses to start
with less than --min-ram-gb of free memory (default 14); --refine auto falls back to none.

Output (in <outdir>): a0001.png ... one RGBA PNG per UNIQUE frame (straight alpha, despilled colour); frames.json (the map, the counts, the settings, and
`stage`: stage0 without a mask, stage1 with one); with --keyed also k0001.png ... one per clip frame in the form `bake_clip.py --key exact` and the
std_*_bake.py scripts take (alpha above 127 keeps the despilled colour, everything else is exact #FF00FF); with --webm FILE a VP9 clip with alpha.

Usage (repo root):
  python3 -I tools/studio/local_matte_v2.py matte <clip.mp4 | frames dir | picture.png> <outdir> [--refine none|frames:<mask video or folder>|onnx|auto] [--keyed] [--webm FILE]
  python3 -I tools/studio/local_matte_v2.py bench <raw.mp4> <bria matte.webm> <outdir>     compares Stage 0 with an existing Bria matte, prints PASS or FAIL
Test: python3 -I tools/studio/local_matte_test.py"""
import argparse, glob, hashlib, json, os, subprocess, sys, tempfile
import numpy as np
import cv2

VERSION = 'local_matte_v2/2'
DE_FLOOD = 8.0          # b) Delta-E to the border median that still counts as backdrop
BAND_PX = 6             # c) the outline and hair band the neural mask may soften
RING_PX = 2.0           # the part of the band solved from colour when no neural mask is given
A_LO, A_HI = 0.08, 0.95  # d) despill range
POCKET_MIN = 12         # px: a smaller enclosed speck is noise, never a gap
FAINT_DE = 20.0         # a floating fragment whose median Delta-E to the backdrop is under this is a faint wisp remnant and is cut
FLICKER_PX = 64         # px: a floating island under this that lives for one frame only is cut (see matte_frames)
ISLAND_PX = 400         # px: the largest matte-made island that is cut (see solve)
SPECK_PX = 20           # px: a detached opaque island under this is matte noise and is cut (the QA gate counts islands of 20 to 400 px)
BLEED_L, BLEED_C = 4.0, 24.0   # b) lightness and chroma limits of a backdrop pixel with colour bled into it (see flood)
HOLD_TOL = 0.35         # a) mean absolute difference (0..255) under which a lossy frame is a hold of the last matted frame
BIREFNET_SHA = {'1ba1c8ff5a7bbfadc8d8d13fb11d7be793f91f23d9d466549e37a854f6668f99': 'onnx-community/BiRefNet-portrait-ONNX onnx/model.onnx (MIT)',
                '5600024376f572a557870a5eb0afb1e5961636bef4e1e22132025467d0f03333': 'onnx-community/BiRefNet_lite-ONNX onnx/model.onnx (MIT)'}


# ---------- reading ----------
def read_frames(src):
    """Returns (list of BGR uint8 frames, fps or None, lossy True/False)."""
    if os.path.isdir(src):
        fs = sorted(glob.glob(os.path.join(src, '*.png')))
        if not fs: sys.exit('no PNG frames in ' + src)
        return [cv2.imread(f, cv2.IMREAD_COLOR) for f in fs], None, False
    ext = os.path.splitext(src)[1].lower()
    if ext in ('.png', '.webp', '.jpg', '.jpeg'):
        a = cv2.imread(src, cv2.IMREAD_COLOR)
        if a is None: sys.exit('cannot read ' + src)
        return [a], None, ext in ('.jpg', '.jpeg')
    d = tempfile.mkdtemp(prefix='lm2_')
    subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-pix_fmt', 'bgr24', os.path.join(d, 'f%05d.png')], check=True)
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip()
    try: n, m = r.split('/'); fps = float(n) / float(m)
    except Exception: fps = None
    fs = sorted(glob.glob(os.path.join(d, 'f*.png'))); out = [cv2.imread(f, cv2.IMREAD_COLOR) for f in fs]
    for f in fs: os.remove(f)
    os.rmdir(d)
    return out, fps, True


def frame_key(a):
    return hashlib.sha256(('%dx%d:' % (a.shape[1], a.shape[0])).encode() + a.tobytes()).hexdigest()


def dedup(frames, hold_tol):
    """a) index of the unique frame each frame uses. Exact content hash first; then, when hold_tol is above 0, a frame within codec noise of the LAST
    unique frame is a hold of it (compared with the kept frame, never frame to frame, so a slow drift cannot hide)."""
    seen, uniq, use, why = {}, [], [], []
    for a in frames:
        k = frame_key(a)
        if k in seen: use.append(seen[k]); why.append('hash'); continue
        if hold_tol > 0 and uniq:
            j = len(uniq) - 1; d = cv2.absdiff(a, frames[uniq[j]])
            if float(d.mean()) <= hold_tol and int(np.percentile(d, 99.9)) <= 12:
                seen[k] = j; use.append(j); why.append('hold'); continue
        seen[k] = len(uniq); use.append(len(uniq)); why.append('new'); uniq.append(len(use) - 1)
    return uniq, use, why


# ---------- b) flood ----------
def to_lab(a):
    return cv2.cvtColor(a.astype(np.float32) / 255.0, cv2.COLOR_BGR2Lab)   # true L 0..100, a and b


def border_px(x, w=6):
    return np.concatenate([x[:w].reshape(-1, x.shape[-1]), x[-w:].reshape(-1, x.shape[-1]), x[:, :w].reshape(-1, x.shape[-1]), x[:, -w:].reshape(-1, x.shape[-1])])


def flood(a, de_max=DE_FLOOD):
    """Returns (outside mask, backdrop-like mask, Delta-E map, backdrop BGR, backdrop Lab, corners used, lightness difference, chroma).
    Backdrop-like is Delta-E 8 or less to the border median. One addition, measured on the H3 Max clips (H.264, colour stored at half resolution, so the
    colour of hair or a shoe bleeds 2 to 4 px into the grey while the lightness stays the backdrop's): a pixel whose LIGHTNESS is within BLEED_L of the
    backdrop and whose chroma is small (BLEED_C or less) and under half of the strongest chroma within 4 px is backdrop with bled colour, not figure."""
    lab = to_lab(a); bl = np.median(border_px(lab), axis=0); bb = np.median(border_px(a), axis=0)
    de = np.sqrt(((lab - bl) ** 2).sum(-1)); dl = lab[..., 0] - bl[0]; ch = np.sqrt((lab[..., 1] - bl[1]) ** 2 + (lab[..., 2] - bl[2]) ** 2)
    near = cv2.dilate(ch, np.ones((9, 9), np.uint8))
    like = (de <= de_max) | ((np.abs(dl) <= BLEED_L) & (ch <= BLEED_C) & (ch <= 0.5 * near))
    n, lbl = cv2.connectedComponents(like.astype(np.uint8), connectivity=4)
    h, w = like.shape; ids = set(); used = 0
    for y, x in ((0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)):
        if like[y, x]: ids.add(int(lbl[y, x])); used += 1
    if not ids: raise ValueError('no corner of the frame is backdrop: the figure covers all four corners or the background is not flat')
    return np.isin(lbl, list(ids)), like, de, bb.astype(np.float32), bl, used, dl, ch


def enclosed(like, outside):
    """Backdrop-like areas the flood did not reach: (label image, [(label, area)])."""
    n, lbl, st, _ = cv2.connectedComponentsWithStats((like & ~outside).astype(np.uint8), connectivity=4)
    return lbl, [(i, int(st[i, cv2.CC_STAT_AREA])) for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= POCKET_MIN]


FLAT = {'strict': (1.0, 1.2, 2.0, 24.0), 'normal': (1.5, 1.5, 2.5, 18.0), 'loose': (2.25, 2.25, 3.75, 12.0)}   # median L, L spread floor, spread as a multiple of the border's, wall Delta-E


def flat_luma(dl, m, bstd, level='normal'):
    """The lightness half of the gap rule: the area's median lightness within the level's distance of the border median and no more lightness texture
    than the border has. A painted grey shirt is shaded, the backdrop is not. Lightness only, because colour bleeds into a narrow gap."""
    med, floor, mult, _ = FLAT[level]; v = dl[m]
    return abs(float(np.median(v))) <= med and float(v.std()) <= max(floor, mult * bstd)


def walled(de, m, level='normal'):
    """The wall half of the gap rule: three quarters of the 3 px around the area are at least the level's Delta-E from the backdrop, so the area is closed in
    by clearly coloured figure and not by more grey (Tom's grey sweatpants, whose flat patches are surrounded by grey of Delta-E 9 to 15)."""
    ys, xs = np.nonzero(m); y0, y1, x0, x1 = max(0, ys.min() - 4), ys.max() + 5, max(0, xs.min() - 4), xs.max() + 5
    sub = m[y0:y1, x0:x1]; ring = (cv2.dilate(sub.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0) & ~sub
    return bool(ring.any()) and float(np.percentile(de[y0:y1, x0:x1][ring], 25)) >= FLAT[level][3]


def flat_like_backdrop(dl, de, m, bstd, level='normal'):
    """The Stage 0 gap rule: an enclosed area is a real gap only when its lightness IS the backdrop's (flat_luma) and it is WALLED by clearly coloured
    figure (walled). Levels: 'normal' is the rule Stage 0 cuts by. 'loose' is the same rule half as tight: a gap that passes only loosely is cut when the
    frame before or after cut the same gap (so a gap on the edge of the rule does not blink). 'strict' is what the QA gate calls a gap for certain."""
    return flat_luma(dl, m, bstd, level) and walled(de, m, level)


# ---------- c) neural mask ----------
def free_ram_gb():
    try:
        for l in open('/proc/meminfo'):
            if l.startswith('MemAvailable'): return int(l.split()[1]) / 1048576.0
    except Exception: pass
    return 0.0


def find_model(path):
    c = [path] if path else []
    c += [os.environ.get('AOT_BIREFNET_ONNX', ''), os.path.expanduser('~/.cache/aot/birefnet-portrait/model.onnx'), os.path.expanduser('~/.cache/aot/birefnet-lite/model.onnx')]
    for p in c:
        if p and os.path.isfile(p): return p
    return None


class OnnxMask:
    """A local BiRefNet ONNX (input 1 x 3 x 1024 x 1024, ImageNet mean and std; output a logit or probability map)."""
    def __init__(self, path, threads=2):
        import onnxruntime as ort
        so = ort.SessionOptions(); so.intra_op_num_threads = threads; so.inter_op_num_threads = 1; so.enable_cpu_mem_arena = False; so.enable_mem_pattern = False
        self.s = ort.InferenceSession(path, so, providers=['CPUExecutionProvider']); self.i = self.s.get_inputs()[0].name
    def __call__(self, a):
        h, w = a.shape[:2]; x = cv2.resize(cv2.cvtColor(a, cv2.COLOR_BGR2RGB), (1024, 1024), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.0
        x = ((x - np.float32([0.485, 0.456, 0.406])) / np.float32([0.229, 0.224, 0.225])).transpose(2, 0, 1)[None].astype(np.float32)
        y = self.s.run(None, {self.i: x})[-1][0, 0]
        if y.min() < 0 or y.max() > 1: y = 1.0 / (1.0 + np.exp(-y))
        return cv2.resize(y.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)


class FrameMask:
    """A mask made elsewhere (hosted fal-ai/birefnet/v2/video, or any matte): a folder of PNGs or a video, one per clip frame. Alpha channel if it has one, else luma."""
    def __init__(self, path, n):
        if os.path.isdir(path): self.fs = sorted(glob.glob(os.path.join(path, '*.png')))
        else:
            d = tempfile.mkdtemp(prefix='lm2n_'); dec = ['-c:v', 'libvpx-vp9'] if path.lower().endswith('.webm') else []
            subprocess.run(['ffmpeg', '-v', 'error'] + dec + ['-i', path, '-pix_fmt', 'rgba', os.path.join(d, 'n%05d.png')], check=True); self.fs = sorted(glob.glob(os.path.join(d, 'n*.png')))
        if len(self.fs) != n: sys.exit('--refine frames: %d mask frames for %d clip frames' % (len(self.fs), n))
    def at(self, i, shape):
        m = cv2.imread(self.fs[i], cv2.IMREAD_UNCHANGED)
        g = m[..., 3] if (m.ndim == 3 and m.shape[2] == 4 and m[..., 3].min() < 250) else (m if m.ndim == 2 else cv2.cvtColor(m[..., :3], cv2.COLOR_BGR2GRAY))
        g = g.astype(np.float32) / 255.0
        return g if g.shape == shape else cv2.resize(g, (shape[1], shape[0]), interpolation=cv2.INTER_LINEAR)


# ---------- the solve ----------
_OFF = [(dy, dx) for dy in range(-3, 4) for dx in range(-3, 4) if (dy or dx) and dy * dy + dx * dx <= 10]


def colour_alpha(a, fig, ys, xs, bb):
    """Alpha of the pixels (ys, xs) from colour alone: the backdrop colour is known, so a mixed pixel lies on the line from the backdrop through the pure
    colour of the figure next to it. The pure colour is taken from the figure pixel within 3 px that reaches farthest along THIS pixel's own direction
    from the backdrop (never a neighbour of another colour: skin next to dark hair keeps alpha 1). Returns (alpha, reach): reach is how far that pure
    colour is from the backdrop, the measure of how sure the answer is."""
    h, w = fig.shape; c = a[ys, xs].astype(np.float32) - bb; mag = np.sqrt((c * c).sum(1)); u = c / np.maximum(mag, 1e-3)[:, None]
    best = mag.copy()
    for dy, dx in _OFF:
        y2 = np.clip(ys + dy, 0, h - 1); x2 = np.clip(xs + dx, 0, w - 1); ok = fig[y2, x2]
        d = ((a[y2, x2].astype(np.float32) - bb) * u).sum(1); best = np.where(ok & (d > best), d, best)
    return np.clip(mag / np.maximum(best, 1e-3), 0.0, 1.0), best


def analyse(a, neural=None):
    """Pass 1 of a frame: the flood and the enclosed areas, each judged (the Stage 0 rule always; with a mask also the mask, under the interior-grey protection).
    Returns a dict; `cut` are the gaps cut for certain, `maybe` the ones that pass only the loose rule (decided by the neighbouring frames, see matte_frames)."""
    outside, like, de, bb, bl, corners, dl, ch = flood(a); bstd = float(border_px(dl[..., None]).std()); lbl, comps = enclosed(like, outside)
    cut = np.zeros_like(outside); maybe = np.zeros_like(outside); kept = 0; ncut = 0; nmask = 0
    for i, area in comps:
        m = lbl == i
        # Stage 0's own rule holds at every stage: flat as the backdrop AND walled by colour. Stage 1 adds: an area Stage 0 could not call (walled by
        # grey) is cut when the mask calls it background, but only when its lightness is the backdrop's. A shaded or textured grey area is never cut,
        # whatever the mask says: the interior-grey protection.
        if flat_like_backdrop(dl, de, m, bstd): cut |= m; ncut += 1
        elif neural is not None and float(neural[m].mean()) < 0.5 and flat_luma(dl, m, bstd, 'loose'): cut |= m; ncut += 1; nmask += 1
        elif flat_like_backdrop(dl, de, m, bstd, 'loose'): maybe |= m
        else: kept += 1
    return {'outside': outside, 'like': like, 'de': de, 'bb': bb, 'dl': dl, 'ch': ch, 'corners': corners, 'cut': cut, 'maybe': maybe, 'kept': kept, 'ncut': ncut, 'nmask': nmask}


def settle(P, i):
    """Pass 2 for frame i of the list of analyses P: a `maybe` gap is cut when at least half of it lies on a gap the frame before or after cut."""
    A = P[i]
    if not A['maybe'].any(): return A['cut'], 0
    near = np.zeros_like(A['cut'])
    for j in (i - 1, i + 1):
        if 0 <= j < len(P): near |= P[j]['cut']
    n, lbl = cv2.connectedComponents(A['maybe'].astype(np.uint8), connectivity=4); cut = A['cut'].copy(); added = 0
    for k in range(1, n):
        m = lbl == k
        if float(near[m].mean()) >= 0.5: cut |= m; added += 1
    return cut, added


def solve(a, neural=None, refine_name='none', debug=None, pre=None, cut=None):
    """One frame. Returns (RGBA uint8 straight alpha, info dict, flood silhouette mask). `debug`, a dict, receives the masks of each step. `pre` and `cut`
    are the frame's analysis and its settled gaps when matte_frames has made them; alone, the frame is analysed here."""
    if pre is None: pre = analyse(a, neural)
    if cut is None: cut = pre['cut']
    outside, like, de, bb, dl, ch = pre['outside'], pre['like'], pre['de'], pre['bb'], pre['dl'], pre['ch']
    info = {'corners': pre['corners'], 'pockets_cut': pre['ncut'], 'pockets_kept': pre['kept'], 'pocket_px_cut': int(cut.sum()), 'pocket_rule': 'flat+mask' if neural is not None else 'flat', 'pockets_cut_by_mask': pre.get('nmask', 0)}
    bg = outside | cut; fig = ~bg; silhouette = ~outside
    d_in = cv2.distanceTransform(fig.astype(np.uint8), cv2.DIST_L2, 5)
    alpha = fig.astype(np.float32); peel = np.zeros_like(fig)
    # The band: every figure pixel within BAND_PX of the backdrop gets a colour alpha. "Sure" means a pure colour at least 30 levels from the backdrop was
    # found, so the colour line is well conditioned.
    ys, xs = np.nonzero(fig & (d_in <= BAND_PX))
    if len(ys):
        ac, reach = colour_alpha(a, fig, ys, xs, bb); sure = reach >= 30.0
        acm = np.ones(fig.shape, np.float32); acm[ys, xs] = np.where(sure, ac, 1.0)
        unsure = np.zeros_like(fig); unsure[ys, xs] = ~sure               # nearly backdrop-coloured and no pure colour within 3 px: colour has no opinion
        see = np.zeros_like(fig); see[ys, xs] = sure & (ac < 0.5); weak = np.zeros_like(fig)
        if neural is not None:
            # Stage 1: where colour has an opinion, colour AND mask must both say see-through. Where colour has none (a band pixel within Delta-E 20 of the
            # backdrop: a neutral grey fringe reads to the colour line as a light grey thing of its own, and the haze of soft hair as nothing), the mask
            # alone decides. Only inside the 6 px band, and only what the backdrop can reach (PEEL below).
            weak[ys, xs] = True; weak &= (de < FAINT_DE) | unsure; weak &= ~see
            see = (see | weak) & (neural < 0.5)
        # PEEL: a see-through pixel is cut only when it is joined to the backdrop through other see-through pixels (a tinted contact shadow under a shoe,
        # the haze round soft hair). A mid-grey pixel of an inner edge that the backdrop cannot reach stays solid.
        n2, l2 = cv2.connectedComponents((bg | see).astype(np.uint8), connectivity=4); peel = see & np.isin(l2, np.unique(l2[bg]))
        alpha[peel] = acm[peel]
        if neural is not None: alpha[peel & weak] = neural[peel & weak]
        ring = fig & (d_in <= RING_PX) & ~peel
        core_near = cv2.dilate((fig & (d_in > RING_PX)).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
        alpha[ring & ~unsure] = acm[ring & ~unsure]                      # the anti-aliased outline itself
        faint = ring & unsure
        if neural is not None: alpha[faint] = np.minimum(alpha[faint], neural[faint])   # Stage 1: the mask's own soft edge on what is left of the faint outline
        else: alpha[faint & ~core_near] = 0.0                            # Stage 0: a faint wisp with no solid figure within 3 px is cut; a faint rim of a solid area stays
        info['peeled_px'] = int(peel.sum()); info['faint_cut_px'] = int((faint & ~core_near).sum()) if neural is None else int((peel & weak).sum())
    # Islands the matte itself made: an opaque piece that is no longer joined to the main figure. Under SPECK_PX it is noise. Up to ISLAND_PX it is cut when it
    # WAS joined to the figure in the flood silhouette (a wisp tip whose stem was peeled); a piece that floats in the raw frame too is left for the QA gate.
    n3, l3, st3, _ = cv2.connectedComponentsWithStats((alpha > 0.5).astype(np.uint8), connectivity=8)
    if n3 > 2:
        main = 1 + int(np.argmax(st3[1:, cv2.CC_STAT_AREA])); ns, ls = cv2.connectedComponents(silhouette.astype(np.uint8), connectivity=8)
        ys, xs = np.nonzero(l3 == main); main_sil = int(ls[ys[0], xs[0]]); drop = []
        for k in range(1, n3):
            ar = int(st3[k, cv2.CC_STAT_AREA])
            if k == main or ar > ISLAND_PX: continue
            if ar < SPECK_PX: drop.append(k); continue
            y, x = np.argwhere(l3 == k)[0]
            if int(ls[y, x]) == main_sil: drop.append(k); continue
            x0, y0, ww, hh = [int(v) for v in st3[k, :4]]; piece = (l3[y0:y0 + hh, x0:x0 + ww] == k).astype(np.uint8)
            if not cv2.erode(cv2.copyMakeBorder(piece, 2, 2, 2, 2, cv2.BORDER_CONSTANT), np.ones((3, 3), np.uint8)).any(): drop.append(k)   # a wisp 1 or 2 px thick that floats by itself
            elif float(np.median(de[l3 == k])) < FAINT_DE: drop.append(k)   # a faint fragment (the rest of a pale stray hair): nearly the backdrop's colour and joined to nothing
        if drop: alpha[np.isin(l3, drop)] = 0.0; info['islands_cut'] = len(drop)
    alpha[alpha < A_LO] = 0.0; alpha[alpha > A_HI] = 1.0
    # d) despill: un-premultiply the mixed pixels against the backdrop
    rgb = a.astype(np.float32); mix = (alpha >= A_LO) & (alpha <= A_HI)
    if mix.any():
        al = alpha[mix][:, None]; un = bb + (rgb[mix] - bb) / al
        rgb[mix] = np.clip(un, 0, 255)
    out = np.dstack([np.clip(rgb, 0, 255).round().astype(np.uint8), (alpha * 255).round().astype(np.uint8)])
    out[alpha == 0, :3] = 0
    if debug is not None: debug.update(outside=outside, cut=cut, peel=peel, like=like, de=de, dl=dl, ch=ch, fig=fig, alpha=alpha.copy())
    info.update(mixed_px=int(mix.sum()), opaque_px=int((alpha > 0.5).sum()), backdrop_bgr=[round(float(v), 1) for v in bb], refine=refine_name)
    return out, info, silhouette


def floating(op):
    """The opaque pieces of a cut-out that are not joined to its biggest piece: [(mask, area)]."""
    n, lbl, st, _ = cv2.connectedComponentsWithStats(op.astype(np.uint8), connectivity=8)
    if n <= 2: return []
    main = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return [(lbl == k, int(st[k, cv2.CC_STAT_AREA])) for k in range(1, n) if k != main]


def keyed(rgba):
    k = np.empty(rgba.shape[:2] + (3,), np.uint8); k[...] = (255, 0, 255); s = rgba[..., 3] > 127; k[s] = rgba[s][:, :3]
    return k


def pick_refine(mode, model, min_ram, n):
    """Returns (callable(frame index, frame) or None, name, note)."""
    if mode.startswith('frames:'):
        fm = FrameMask(mode[7:], n); return (lambda i, a: fm.at(i, a.shape[:2])), 'frames', 'neural mask read from ' + mode[7:]
    if mode == 'none': return None, 'none', 'no neural mask (asked)'
    path = find_model(model); ram = free_ram_gb()
    if not path:
        note = 'no BiRefNet ONNX found (--model, $AOT_BIREFNET_ONNX or ~/.cache/aot/birefnet-portrait/model.onnx)'
        if mode == 'onnx': sys.exit(note)
        return None, 'none', note
    if ram < min_ram:
        note = 'BiRefNet ONNX needs more memory than this machine has free (%.1f GB free, %.0f GB asked for; it passed 6 GB on one frame in the 8 GB container on 2026-12-11)' % (ram, min_ram)
        if mode == 'onnx': sys.exit(note + '. Use --refine frames:<mask> with a hosted fal-ai/birefnet/v2/video mask, or --refine none.')
        return None, 'none', note
    om = OnnxMask(path); return (lambda i, a: om(a)), 'onnx', 'local BiRefNet ONNX ' + path


def matte(src, outdir, refine='auto', model=None, min_ram=14.0, hold_tol=None, want_keyed=False, webm=None, quiet=False):
    frames, fps, lossy = read_frames(src)
    return matte_frames(frames, lossy, outdir, fps, refine, model, min_ram, hold_tol, want_keyed, webm, quiet, os.path.basename(src))


def matte_frames(frames, lossy, outdir, fps=None, refine='auto', model=None, min_ram=14.0, hold_tol=None, want_keyed=False, webm=None, quiet=False, name='frames'):
    """The cut-out on frames already in memory (Stage 0 with refine none, Stage 1 with a mask). Returns (report, RGBA of each unique frame, the unique index each clip frame uses, the frames, the flood silhouettes)."""
    n = len(frames); src = name
    tol = (HOLD_TOL if lossy else 0.0) if hold_tol is None else hold_tol
    uniq, use, why = dedup(frames, tol); fn, rname, note = pick_refine(refine, model, min_ram, n)
    os.makedirs(outdir, exist_ok=True); infos = []; sils = []; rgbas = []
    masks = [fn(fi, frames[fi]) if fn else None for fi in uniq]; P = [analyse(frames[fi], masks[j]) for j, fi in enumerate(uniq)]
    for j, fi in enumerate(uniq):
        a = frames[fi]; cutj, added = settle(P, j)
        rgba, info, sil = solve(a, masks[j], rname, pre=P[j], cut=cutj); cv2.imwrite(os.path.join(outdir, 'a%04d.png' % (j + 1)), rgba)
        info['pockets_cut'] += added; info['frame'] = fi; info['sha256'] = frame_key(a); infos.append(info); sils.append(sil); rgbas.append(rgba)
    # One-frame flicker: a floating island under FLICKER_PX that no neighbouring frame has (within 3 px) is cut. One that lasts is left for the QA gate (debris).
    isl = [floating(r[..., 3] > 127) for r in rgbas]; flick = 0
    for j in range(len(rgbas)):
        if not isl[j]: continue
        near = np.zeros(rgbas[j].shape[:2], np.uint8)
        for q in (j - 1, j + 1):
            if 0 <= q < len(rgbas):
                for m, _ in isl[q]: near |= m.astype(np.uint8)
        near = cv2.dilate(near, np.ones((7, 7), np.uint8)) > 0
        for m, ar in isl[j]:
            if ar < FLICKER_PX and not (near & m).any() and len(rgbas) > 1: rgbas[j][m] = 0; flick += 1
        infos[j]['flicker_cut'] = flick
    if flick:
        for j in range(len(rgbas)): cv2.imwrite(os.path.join(outdir, 'a%04d.png' % (j + 1)), rgbas[j])
    if want_keyed:
        for i, j in enumerate(use): cv2.imwrite(os.path.join(outdir, 'k%04d.png' % (i + 1)), keyed(rgbas[j]))
    if webm:
        d = tempfile.mkdtemp(prefix='lm2w_')
        for i, j in enumerate(use): cv2.imwrite(os.path.join(d, 'w%05d.png' % (i + 1)), rgbas[j])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps or 24), '-i', os.path.join(d, 'w%05d.png'), '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '18', '-an', webm], check=True)
        for f in glob.glob(os.path.join(d, '*.png')): os.remove(f)
        os.rmdir(d)
    rep = {'version': VERSION, 'source': os.path.basename(src), 'frames': n, 'unique': len(uniq), 'reused_by_hash': why.count('hash'), 'reused_as_hold': why.count('hold'),
           'hold_tol': tol, 'fps': fps, 'size': [frames[0].shape[1], frames[0].shape[0]], 'refine': rname, 'refine_note': note, 'stage': 'stage0' if rname == 'none' else 'stage1',
           'map': [j + 1 for j in use], 'pockets_cut': sum(i['pockets_cut'] for i in infos), 'pockets_kept': sum(i['pockets_kept'] for i in infos), 'flicker_islands_cut': flick, 'unique_frames': infos}
    json.dump(rep, open(os.path.join(outdir, 'frames.json'), 'w'), indent=1)
    if not quiet: print('local matte (%s): %d frames, %d matted (%d reused by hash, %d holds), refine %s (%s), enclosed gaps cut %d, kept %d -> %s' % (rep['stage'], n, len(uniq), rep['reused_by_hash'], rep['reused_as_hold'], rname, note, rep['pockets_cut'], rep['pockets_kept'], outdir))
    return rep, rgbas, use, frames, sils


# ---------- bench: Stage 0 against an existing Bria matte ----------
def halo_pct(rgba, bb=(128.0, 128.0, 128.0)):
    """Share of the outer 3 px of the cut-out that still reads as backdrop grey: neutral (chroma under 6) and within 12 L of the backdrop, AND at least 10 Delta-E
    nearer to the backdrop than to the figure colour 4 px further in (so a grey-haired person is not a halo). Measured on the straight colour, the way the baker keeps it."""
    op = rgba[..., 3] > 127
    if not op.any(): return 0.0
    d = cv2.distanceTransform(op.astype(np.uint8), cv2.DIST_L2, 5); ring = op & (d <= 3.0); core = (op & (d > 5.0)).astype(np.uint8)
    lab = to_lab(rgba[..., :3]); bl = to_lab(np.uint8([[bb]]))[0, 0]
    chroma = np.sqrt((lab[..., 1] - bl[1]) ** 2 + (lab[..., 2] - bl[2]) ** 2); grey = (chroma < 6.0) & (np.abs(lab[..., 0] - bl[0]) < 12.0)
    if core.any():   # colour of the nearest core pixel, by index of the distance transform
        _, idx = cv2.distanceTransformWithLabels(1 - core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(core)
        lut = np.zeros((idx.max() + 1, 3), np.float32); lut[idx[ys, xs]] = lab[ys, xs]; inner = lut[idx]
        de_bg = np.sqrt(((lab - bl) ** 2).sum(-1)); de_in = np.sqrt(((lab - inner) ** 2).sum(-1)); grey &= (de_in - de_bg) >= 10.0
    return 100.0 * float((ring & grey).sum()) / float(max(1, ring.sum()))


def bench(raw, bria, outdir):
    rep, rgbas, use, frames, sils = matte(raw, outdir, refine='auto', quiet=True)
    d = tempfile.mkdtemp(prefix='lm2b_'); subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-i', bria, '-pix_fmt', 'rgba', os.path.join(d, 'b%05d.png')], check=True)
    bf = sorted(glob.glob(os.path.join(d, 'b*.png')))
    if len(bf) != len(frames): sys.exit('the Bria matte has %d frames, the raw clip %d' % (len(bf), len(frames)))
    rows = []; prev_l = prev_b = None
    for i, f in enumerate(bf):
        b = cv2.imread(f, cv2.IMREAD_UNCHANGED); l = rgbas[use[i]]; lm = l[..., 3] > 127; bm = b[..., 3] > 127
        inter = float((lm & bm).sum()); union = float((lm | bm).sum()); iou = inter / max(1.0, union)
        dl = cv2.distanceTransform((~lm).astype(np.uint8), cv2.DIST_L2, 3); db = cv2.distanceTransform((~bm).astype(np.uint8), cv2.DIST_L2, 3)
        only_l = lm & ~bm; only_b = bm & ~lm     # how deep each disagreement goes: distance of a local-only pixel to Bria's figure and the reverse
        dev = np.concatenate([db[only_l], dl[only_b]]) if (only_l.any() or only_b.any()) else np.zeros(1)
        row = {'frame': i + 1, 'iou': round(iou, 4), 'area_ratio': round(float(lm.sum()) / max(1.0, float(bm.sum())), 4), 'edge_dev_p95_px': round(float(np.percentile(dev, 95)), 2), 'edge_dev_max_px': round(float(dev.max()), 2),
               'halo_local_pct': round(halo_pct(l), 3), 'halo_bria_pct': round(halo_pct(b), 3)}
        if prev_l is not None:
            row['chatter_local_pct'] = round(100.0 * float((lm ^ prev_l).sum()) / max(1.0, float((lm | prev_l).sum())), 3); row['chatter_bria_pct'] = round(100.0 * float((bm ^ prev_b).sum()) / max(1.0, float((bm | prev_b).sum())), 3)
        rows.append(row); prev_l, prev_b = lm, bm
    for f in bf: os.remove(f)
    os.rmdir(d)
    mean = lambda k: float(np.mean([r[k] for r in rows if k in r])); mn = lambda k: float(np.min([r[k] for r in rows if k in r])); mx = lambda k: float(np.max([r[k] for r in rows if k in r]))
    s = {'frames': len(rows), 'unique_matted': rep['unique'], 'refine': rep['refine'], 'refine_note': rep['refine_note'], 'iou_mean': round(mean('iou'), 4), 'iou_min': round(mn('iou'), 4),
         'area_ratio_mean': round(mean('area_ratio'), 4), 'edge_dev_p95_px_mean': round(mean('edge_dev_p95_px'), 2), 'edge_dev_max_px': round(mx('edge_dev_max_px'), 2),
         'halo_local_pct_max': round(mx('halo_local_pct'), 3), 'halo_bria_pct_max': round(mx('halo_bria_pct'), 3), 'halo_local_pct_mean': round(mean('halo_local_pct'), 3), 'halo_bria_pct_mean': round(mean('halo_bria_pct'), 3),
         'chatter_local_pct_mean': round(mean('chatter_local_pct'), 3), 'chatter_bria_pct_mean': round(mean('chatter_bria_pct'), 3), 'pockets_cut': rep['pockets_cut'], 'pockets_kept': rep['pockets_kept']}
    checks = {'outline agrees with Bria (IoU mean 0.97 or more, no frame under 0.95)': s['iou_mean'] >= 0.97 and s['iou_min'] >= 0.95,
              'no silhouette loss against Bria (area within 3.5%)': abs(s['area_ratio_mean'] - 1.0) <= 0.035,
              'grey halo 1.5% or less in every frame': s['halo_local_pct_max'] <= 1.5,
              'halo no worse than Bria': s['halo_local_pct_mean'] <= s['halo_bria_pct_mean'] + 0.25,
              'edge no more restless than Bria (frame to frame change within 0.5 points)': s['chatter_local_pct_mean'] <= s['chatter_bria_pct_mean'] + 0.5}
    s['checks'] = checks; s['verdict'] = 'PASS' if all(checks.values()) else 'FAIL'
    json.dump({'summary': s, 'frames': rows}, open(os.path.join(outdir, 'bench.json'), 'w'), indent=1)
    for k, v in checks.items(): print(('ok   ' if v else 'FAIL ') + k)
    print(json.dumps({k: v for k, v in s.items() if k != 'checks'}))
    print('local matte bench: ' + s['verdict'])
    return s


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); sub = ap.add_subparsers(dest='cmd', required=True)
    m = sub.add_parser('matte'); m.add_argument('src'); m.add_argument('outdir'); m.add_argument('--refine', default='auto'); m.add_argument('--model', default=None)
    m.add_argument('--min-ram-gb', type=float, default=14.0); m.add_argument('--hold-tol', type=float, default=None); m.add_argument('--keyed', action='store_true'); m.add_argument('--webm', default=None)
    b = sub.add_parser('bench'); b.add_argument('raw'); b.add_argument('bria'); b.add_argument('outdir')
    A = ap.parse_args()
    if A.cmd == 'matte':
        if not (A.refine in ('auto', 'none', 'onnx') or A.refine.startswith('frames:')): sys.exit('--refine is auto, none, onnx or frames:<path>')
        matte(A.src, A.outdir, A.refine, A.model, A.min_ram_gb, A.hold_tol, A.keyed, A.webm)
    else:
        sys.exit(0 if bench(A.raw, A.bria, A.outdir)['verdict'] == 'PASS' else 1)
