#!/usr/bin/env python3
"""clip-bake/std_keyframes_prep.py (stdanim5/6, 2026-12-11): free prep of one person's 12 standard keyframes.
Input: a folder of the raw Gemini images renamed <code>-raw.jpeg (1530 x 2720, 9:16) plus the standing idle anchor (720 x 1280 on #808080).
For each code it resizes to 720 x 1280, flattens the background to exactly #808080 (grey connected to the border only, so cream slippers and grey leggings are safe),
removes stray specks, then shifts the figure by whole pixels so it stands on the anchor's ground line and centre:
  stand (grd hit ddg vic giv cst trd lvl)  feet row and feet x-centre go to the anchor's
  ground (koa kob)                         the lowest point goes to the anchor's feet row, body centroid x to the anchor's
  run (runa runb)                          no vertical shift (airborne as drawn); both get the same body-centroid x, so the loop does not slide
Nothing is redrawn and nothing is scaled: a frame whose height differs from the anchor by more than 4 percent is flagged, not changed.
Writes <code>.png beside the raws and a JSON report. Usage: python3 -I tools/clip-bake/std_keyframes_prep.py <folder> <anchor.png> <report.json>"""
import sys, os, json, glob
import numpy as np
from PIL import Image
import cv2

BG = 128
TOL = 18
STAND = ['grd', 'hit', 'ddg', 'vic', 'giv', 'cst', 'trd', 'lvl']
GROUND = ['koa', 'kob']
RUN = ['runa', 'runb']
CODES = ['grd', 'hit', 'ddg', 'koa', 'kob', 'vic', 'lvl', 'runa', 'runb', 'giv', 'cst', 'trd']

def flatten(a):
    """The raw grey is not exactly 128 (these Gemini sheets sit near 119 with blotches), so the grey level is measured on the border strip. Grey connected to
    the border (within TOL of that level on every channel) becomes exactly 128; specks under 300 px are removed; the one-pixel rim of figure pixels that
    still carries the old grey is pulled by the same offset so no dark halo is left."""
    strip = np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3), a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)])
    lvl = np.median(strip, 0)
    d = np.abs(a.astype(float) - lvl).max(2)
    near = (d <= TOL).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    keep = np.zeros(n, bool)
    keep[np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))] = True
    keep[0] = False
    bgm = keep[lab]
    fg = (~bgm).astype(np.uint8)
    n2, lab2, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    small = stats[:, cv2.CC_STAT_AREA] < 300
    small[0] = False
    bgm = bgm | small[lab2]
    out = a.astype(float)
    rim = cv2.dilate(bgm.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~bgm
    w = np.clip(1 - d / 45.0, 0, 1)[..., None]
    out[rim] = np.clip(out[rim] + (BG - lvl) * w[rim], 0, 255)
    out[bgm] = BG
    return out.round().astype(np.uint8)

def metrics(a):
    m = (a != BG).any(2)
    ys, xs = np.where(m)
    top, bot, l, r = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
    band = m[bot - 40:bot + 1]
    bx = np.where(band.any(0))[0]
    return {'top': top, 'bottom': bot, 'left': l, 'right': r, 'height': bot - top + 1,
            'feet_x': round((int(bx.min()) + int(bx.max())) / 2, 1), 'centroid_x': round(float(xs.mean()), 1)}

def shift(a, dx, dy):
    h, w = a.shape[:2]
    out = np.full_like(a, BG)
    ys0, ys1 = max(0, dy), min(h, h + dy); xs0, xs1 = max(0, dx), min(w, w + dx)
    out[ys0:ys1, xs0:xs1] = a[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out

def main(folder, anchor_path, report_path):
    anc = flatten(np.array(Image.open(anchor_path).convert('RGB')))
    am = metrics(anc)
    rep = {'anchor': anchor_path, 'anchor_metrics': am, 'frames': {}, 'flags': []}
    prepped = {}
    for c in CODES:
        raw = Image.open(os.path.join(folder, c + '-raw.jpeg')).convert('RGB')
        assert raw.size == (1530, 2720), (c, raw.size)
        a = flatten(np.array(raw.resize((720, 1280), Image.LANCZOS)))
        prepped[c] = (a, metrics(a))
    # run pair: one shared x shift so the loop does not slide
    run_cx = [prepped[c][1]['centroid_x'] for c in RUN]
    run_dx = int(round(am['centroid_x'] - sum(run_cx) / 2))
    for c in CODES:
        a, m = prepped[c]
        if c in STAND:
            dx, dy = int(round(am['feet_x'] - m['feet_x'])), am['bottom'] - m['bottom']; why = 'stand: feet row and feet x-centre to the anchor'
        elif c in GROUND:
            dx, dy = int(round(am['centroid_x'] - m['centroid_x'])), am['bottom'] - m['bottom']; why = 'ground: lowest point to the anchor feet row, body centroid x to the anchor'
        else:
            dx, dy = run_dx, 0; why = 'run: airborne as drawn, no vertical shift; same x shift for runa and runb'
        out = shift(a, dx, dy)
        om = metrics(out)
        Image.fromarray(out).save(os.path.join(folder, c + '.png'))
        ratio = round(om['height'] / am['height'], 3)
        rep['frames'][c] = {'raw_metrics': m, 'shift': {'dx': dx, 'dy': dy}, 'rule': why, 'metrics': om, 'height_vs_anchor': ratio}
        if c in ('grd', 'ddg', 'giv', 'cst') and abs(ratio - 1) > 0.04:
            rep['flags'].append(f'{c}: figure height is {ratio} of the anchor (more than 4 percent)')
    ra, rb = rep['frames']['runa']['metrics'], rep['frames']['runb']['metrics']
    rep['run_loop'] = {'centroid_x_runa': ra['centroid_x'], 'centroid_x_runb': rb['centroid_x'], 'top_runa': ra['top'], 'top_runb': rb['top'],
                       'bottom_runa': ra['bottom'], 'bottom_runb': rb['bottom'], 'height_runa': ra['height'], 'height_runb': rb['height']}
    json.dump(rep, open(report_path, 'w'), indent=1)
    print(f"anchor feet row {am['bottom']} feet x {am['feet_x']} height {am['height']} centroid x {am['centroid_x']}")
    for c in CODES:
        f = rep['frames'][c]
        print(f"{c:5s} shift dx {f['shift']['dx']:+d} dy {f['shift']['dy']:+d}  bottom {f['metrics']['bottom']} feet_x {f['metrics']['feet_x']} height {f['metrics']['height']} ({f['height_vs_anchor']} of anchor)")
    print('run loop', rep['run_loop']); print('flags', rep['flags'] or 'none')

if __name__ == '__main__':
    main(*sys.argv[1:4])
