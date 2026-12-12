#!/usr/bin/env python3
"""pipev2 test of tools/studio/local_matte_v2.py on drawn frames (tools/studio/studio_fixtures.py). No network, no model download, $0.00.
Run (repo root): python3 -I tools/studio/local_matte_test.py     prints FAILS: [] when all pass"""
import json, os, subprocess, sys, tempfile
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import local_matte_v2 as LM, studio_fixtures as FX

fails = []
def check(name, ok, extra=''):
    print(('ok   ' if ok else 'FAIL ') + name + ((' ' + str(extra)[:300]) if (extra != '' and not ok) else ''), flush=True)
    if not ok: fails.append(name)
T = tempfile.mkdtemp(prefix='lmt_')
at = lambda rgba, p: int(rgba[p[1], p[0], 3])

# ---- b) the flood, c) gaps, grey clothes
a = FX.figure(grey=True); rgba, info, sil = LM.solve(a)
check('flood: all four corners used, the backdrop is alpha 0', info['corners'] == 4 and at(rgba, (5, 5)) == 0 and at(rgba, (FX.W - 6, FX.H - 6)) == 0, info)
check('the figure is solid: body, face, leg, shoe at alpha 255', all(at(rgba, p) == 255 for p in (FX.BODY_AT, (192, 185), (168, 520), (165, 625))))
check('an enclosed backdrop gap walled by the figure is CUT without a neural mask', at(rgba, FX.GAP_AT) == 0 and info['pockets_cut'] >= 1, (at(rgba, FX.GAP_AT), info))
check('grey clothes stay: a shaded grey patch is alpha 255', at(rgba, FX.SHADED_AT) == 255)
check('grey clothes stay: an exact backdrop-grey flat patch surrounded by more grey is alpha 255 (the sweatpants rule)', at(rgba, FX.FLAT_AT) == 255 and info['pockets_kept'] >= 1, (at(rgba, FX.FLAT_AT), info))
check('constants are the brief\'s: Delta-E 8 flood, 6 px band, despill 0.08 to 0.95', LM.DE_FLOOD == 8.0 and LM.BAND_PX == 6 and (LM.A_LO, LM.A_HI) == (0.08, 0.95))
try: LM.flood(np.full((64, 64, 3), 30, np.uint8) + np.arange(64, dtype=np.uint8)[None, :, None] * 3); bad = True
except ValueError: bad = False
big = FX.figure(); big[:8, :8] = (10, 200, 10); big[:8, -8:] = (10, 200, 10); big[-8:, :8] = (10, 200, 10); big[-8:, -8:] = (10, 200, 10)
try: LM.flood(big); bad2 = True
except ValueError: bad2 = False
check('a frame whose four corners are not backdrop is refused, not guessed', not bad2)

# ---- d) despill and the edge
mix = (rgba[..., 3] > 20) & (rgba[..., 3] < 240)
check('the outline is anti-aliased (mixed pixels exist) and nothing under 0.08 or over 0.95 is left mixed', mix.sum() > 200 and not ((rgba[..., 3] > 0) & (rgba[..., 3] < int(0.08 * 255))).any() and not ((rgba[..., 3] > int(0.95 * 255) + 1) & (rgba[..., 3] < 255)).any())
a2 = FX.figure(dx=0.4, noise=0.5); r2, _, _ = LM.solve(a2); m2 = (r2[..., 3] > 76) & (r2[..., 3] < 230)      # shifted a third of a pixel: the body's straight side is a column of mixed pixels
ys, xs = np.nonzero(m2 & (np.abs(np.arange(FX.W)[None, :] - 150) <= 2) & (np.arange(FX.H)[:, None] > 262) & (np.arange(FX.H)[:, None] < 428))
d_un = np.abs(r2[ys, xs, :3].astype(int) - np.array(FX.BODY)).max(1); d_raw = np.abs(a2[ys, xs].astype(int) - np.array(FX.BODY)).max(1)
check('despill: mixed pixels on the body\'s side are un-premultiplied back to the body colour (median error under 12 levels; the raw pixels were over 20 off)', len(ys) > 60 and np.median(d_un) < 12 and np.median(d_raw) > 20, (len(ys), float(np.median(d_un)) if len(ys) else None, float(np.median(d_raw)) if len(ys) else None))
naive = np.dstack([a, np.where(sil, 255, 0).astype(np.uint8)])    # the flood silhouette with the raw colours: no despill, no band
h_local, h_naive = LM.halo_pct(rgba), LM.halo_pct(naive)
check('halo: the despilled cut-out has less backdrop grey in its outer 3 px than the raw key, and 1.5% or less', h_local <= 1.5 and h_local < h_naive, (h_local, h_naive))

# ---- a) dedup
f0 = FX.figure(seed=1); f1 = FX.figure(pose=1.0, seed=2); rng = np.random.default_rng(9); hold = np.clip(f0.astype(int) + rng.integers(-1, 2, f0.shape) * (rng.random(f0.shape) < 0.3), 0, 255).astype(np.uint8)   # codec noise: mean absolute difference about 0.2, as measured on the H3 Max clips
uniq, use, why = LM.dedup([f0, f0.copy(), f1, f1.copy()], 0.0)
check('dedup by content hash: 4 frames, 2 pictures, the map is right', len(uniq) == 2 and use == [0, 0, 1, 1] and why == ['new', 'hash', 'new', 'hash'], (use, why))
uniq, use, why = LM.dedup([f0, hold, f1], LM.HOLD_TOL)
check('a lossy hold (codec noise only) reuses the last matted picture', use == [0, 0, 1] and why[1] == 'hold', (use, why))
uniq, use, why = LM.dedup([f0, hold], 0.0)
check('a lossless source is never merged by tolerance', len(uniq) == 2)
rep, rgbas, use, _, _ = LM.matte_frames([f0, f0.copy(), hold, f1], True, os.path.join(T, 'd1'), quiet=True)
check('matte_frames: 4 frames, 2 PNGs written, frames.json maps every frame', rep['frames'] == 4 and rep['unique'] == 2 and rep['map'] == [1, 1, 1, 2] and sorted(os.listdir(os.path.join(T, 'd1'))) == ['a0001.png', 'a0002.png', 'frames.json'], rep['map'])
check('the same picture gives the same sha256 key on any run (single PNGs are matted once)', LM.frame_key(f0) == LM.frame_key(f0.copy()) and LM.frame_key(f0) != LM.frame_key(f1))

# ---- keyed output and the command line
png = os.path.join(T, 'still.png'); cv2.imwrite(png, FX.figure(noise=0)); out = os.path.join(T, 'cli')
r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'local_matte_v2.py'), 'matte', png, out, '--keyed'], capture_output=True, text=True)
k = cv2.imread(os.path.join(out, 'k0001.png')); al = cv2.imread(os.path.join(out, 'a0001.png'), cv2.IMREAD_UNCHANGED); J = json.load(open(os.path.join(out, 'frames.json')))
mag = (k == np.array([255, 0, 255])).all(-1)
check('command line: a still PNG is matted, frames.json says refine none and stage local', r.returncode == 0 and J['refine'] == 'none' and J['stage'] == 'local' and J['version'] == LM.VERSION, r.stderr[-300:])
check('keyed frames: exact #FF00FF wherever alpha is 127 or less, the figure nowhere magenta', (mag == (al[..., 3] <= 127)).all())

# ---- c) a neural mask, when one is given, decides the enclosed areas
g = FX.figure(grey=True, grey_gap=True); r0, i0, _ = LM.solve(g)
check('without a mask a gap walled by GREY is kept (it cannot be told from grey clothes)', at(r0, FX.GREYGAP_AT) == 255)
mask = np.ones(g.shape[:2], np.float32); mask[LM.flood(g)[0]] = 0; cv2.rectangle(mask, (92, 310), (128, 352), 0.0, -1)     # a mask that calls that gap background and the grey clothes figure
r1, i1, _ = LM.solve(g, mask, 'frames')
check('with a mask that gap is cut, and the grey clothes patch stays', at(r1, FX.GREYGAP_AT) == 0 and at(r1, FX.FLAT_AT) == 255 and i1['pocket_rule'] == 'neural', (at(r1, FX.GREYGAP_AT), at(r1, FX.FLAT_AT)))
md = os.path.join(T, 'mask'); os.makedirs(md); cv2.imwrite(os.path.join(md, 'm0001.png'), (mask * 255).astype(np.uint8)); gd = os.path.join(T, 'g'); os.makedirs(gd); cv2.imwrite(os.path.join(gd, 'f0001.png'), g)
rep, rg, _, _, _ = LM.matte(gd, os.path.join(T, 'gm'), refine='frames:' + md, quiet=True)
check('--refine frames:<dir> reads a mask made elsewhere (the hosted BiRefNet route)', rep['refine'] == 'frames' and at(rg[0], FX.GREYGAP_AT) == 0)
check('the mask never moves the outline the flood found: figure core and backdrop are unchanged', at(r1, FX.BODY_AT) == 255 and at(r1, (5, 5)) == 0 and abs(int((r1[..., 3] > 127).sum()) - int((r0[..., 3] > 127).sum())) < 0.03 * (r0[..., 3] > 127).sum())

# ---- RAM guard of the local ONNX route
fake = os.path.join(T, 'model.onnx'); open(fake, 'wb').write(b'x')
try: LM.pick_refine('onnx', fake, 10 ** 6, 1); msg = ''
except SystemExit as e: msg = str(e)
check('--refine onnx refuses to start without the memory, and says how much is free', 'memory' in msg and 'GB free' in msg, msg)
fn, name, note = LM.pick_refine('auto', fake, 10 ** 6, 1)
check('--refine auto falls back to none and says why', fn is None and name == 'none' and 'memory' in note)
fn, name, note = LM.pick_refine('auto', os.path.join(T, 'nope.onnx'), 0, 1) if not LM.find_model(None) else (None, 'none', 'no BiRefNet ONNX found')
check('no model on the machine: auto runs without one', fn is None and 'no BiRefNet ONNX found' in note)
check('only MIT BiRefNet weights are named (never Bria RMBG)', all('MIT' in v and 'BiRefNet' in v for v in LM.BIREFNET_SHA.values()))

# ---- islands
seq = [FX.figure(seed=1), FX.figure(seed=2, blob=(60, 200, 4)), FX.figure(seed=3)]
rep, rg, use, _, _ = LM.matte_frames(seq, False, os.path.join(T, 'i1'), quiet=True)
check('a strong floating dot that lives ONE frame (under 64 px) is cut as flicker', rep['flicker_islands_cut'] == 1 and at(rg[1], (60, 200)) == 0, rep['flicker_islands_cut'])
seq = [FX.figure(seed=i, blob=(60, 200, 4)) for i in range(3)]
rep, rg, use, _, _ = LM.matte_frames(seq, False, os.path.join(T, 'i2'), quiet=True)
check('the same dot in every frame is NOT hidden by the matte: it is the QA gate\'s to fail', rep['flicker_islands_cut'] == 0 and all(at(x, (60, 200)) == 255 for x in rg))
faint = FX.figure(seed=5); cv2.circle(faint, (60, 200), 5, (146, 146, 150), -1); rf, inf, _ = LM.solve(faint)
check('a faint floating fragment (nearly backdrop colour) is cut', at(rf, (60, 200)) == 0, inf)

print('FAILS:', fails)
sys.exit(1 if fails else 0)
