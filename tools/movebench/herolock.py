#!/usr/bin/env python3
"""tools/movebench/herolock.py (partsflow1, 2026-12-01): the Direct-Hero lock for a start picture. Tom's WO-01E rule (CLAUDE.md, "Clip pictures"): a start picture keeps the approved
picture's pixels, and a picture model may edit ONLY the hand band (arms, hands, belt, what they hold); the head and face are never redrawn from text.

These three functions were written for the art factory (the pipeline purged in partsflow1) and are copied here unchanged, because tools/movebench/ownstart.py is the one thing that still needs them
after the factory was purged (card c-partsflow1; Tom, 2026-12-01: "I'm fine with you replacing the pipeline"):

  register_edit(hero_comp, edited, box)               the edit model returns the figure a little larger or shifted: find the scale and shift that put its head on the Hero's head
  lock_hero_pixels(hero_comp, edited, box, out_path)  the Hero everywhere except the hand band; inside it the edited picture, its near-grey background snapped to exact #808080
  gate1_measured(path, hero_comp, box)                exact #808080 border, figure clear of the edge, at least 70 percent of the height, head within 0.5 of the Hero

Standard library, numpy, Pillow and OpenCV only. Nothing here calls a model or spends money."""

HAND_BAND = (0.34, 1.00)      # the part of the figure's height the edit may own (below the chin: body, arms, hands, props); the edit model moves the arms a little, so a seam inside the
                              # body shows. The seam is at the neck and feathered over FEATHER of the height.
FEATHER = 0.03
HEAD_BAND = 0.32              # the top share of the figure's height that must stay pixel-identical to the Hero


def figure_box(rgba_img):
    return rgba_img.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()


def register_edit(hero_comp, edited, box):
    """The edit model returns the figure a little larger or shifted. Find the scale and shift that put the edit's head on the Hero's head (template match of the
    Hero head over scales), and return the edit warped onto the Hero composite's grid, grey filled in."""
    import cv2
    import numpy as np
    from PIL import Image
    h = cv2.cvtColor(np.asarray(Image.open(hero_comp).convert("RGB")), cv2.COLOR_RGB2GRAY)
    e0 = np.asarray(Image.open(edited).convert("RGB"))
    H, W = h.shape
    e0 = cv2.resize(e0, (W, H), interpolation=cv2.INTER_AREA)
    e = cv2.cvtColor(e0, cv2.COLOR_RGB2GRAY)
    x0, y0, x1, y1 = box
    ya, yb = y0, y0 + int((y1 - y0) * 0.30)
    tpl = h[ya:yb, x0 + int((x1 - x0) * 0.2):x1 - int((x1 - x0) * 0.2)]
    best = (-1, 1.0, 0, 0)
    for sc in np.arange(0.90, 1.2001, 0.01):
        big = cv2.resize(e, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        if big.shape[0] < tpl.shape[0] or big.shape[1] < tpl.shape[1]:
            continue
        r = cv2.matchTemplate(big, tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        if mx > best[0]:
            best = (mx, sc, loc[0], loc[1])
    score, sc, lx, ly = best
    # edit point (lx,ly)/sc maps to hero point (template origin)
    ox, oy = x0 + int((x1 - x0) * 0.2), ya
    M = np.float32([[1 / sc, 0, ox - lx / sc], [0, 1 / sc, oy - ly / sc]])
    out = cv2.warpAffine(e0, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=(128, 128, 128))
    return out, {"match": round(float(score), 3), "scale": round(float(sc), 3), "dx": round(float(ox - lx / sc), 1), "dy": round(float(oy - ly / sc), 1)}


def lock_hero_pixels(hero_comp, edited, box, out_path, tol=14):
    """Final start frame: the Hero composite everywhere except the hand band; inside the band the edited picture, with its near-grey background snapped to exact #808080."""
    import numpy as np
    from PIL import Image
    base = np.asarray(Image.open(hero_comp).convert("RGB")).copy()
    reg, info = register_edit(hero_comp, edited, box)
    ed = reg.astype(int)
    x0, y0, x1, y1 = box
    fh = y1 - y0
    by0, by1 = y0 + int(fh * HAND_BAND[0]), y0 + int(fh * HAND_BAND[1])
    band = ed[by0:by1].copy()
    near = (np.abs(band - 128).max(axis=2) <= tol) & ((band.max(axis=2) - band.min(axis=2)) <= tol)
    band[near] = 128
    mag = (band[..., 0] > band[..., 1] + 25) & (band[..., 2] > band[..., 1] + 25)      # magenta fringe left from the grey-edit: pull red and blue down to green
    band[mag, 0] = band[mag, 1]
    band[mag, 2] = band[mag, 1]
    # feather the top of the band into the Hero pixels (only where the Hero has the figure), so the neck seam is soft
    nf = max(1, int(fh * FEATHER))
    w = np.clip(np.arange(by1 - by0) / nf, 0, 1)[:, None, None]
    hero_band = base[by0:by1].astype(float)
    base[by0:by1] = (w * band + (1 - w) * hero_band).astype(np.uint8)
    Image.fromarray(base).save(out_path)
    return out_path


def gate1_measured(path, hero_comp=None, box=None):
    """Exact #808080 border (every pixel of a 6 px frame), figure not touching the edge, figure fills at least 70 percent of the height."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    h, w = a.shape[:2]
    b = 6
    border = np.concatenate([a[:b].reshape(-1, 3), a[-b:].reshape(-1, 3), a[:, :b].reshape(-1, 3), a[:, -b:].reshape(-1, 3)])
    exact = float(np.mean(np.all(border == 128, axis=1)))
    fg = np.any(a != 128, axis=2)
    ys, xs = np.where(fg)
    fig_h = (ys.max() - ys.min() + 1) / h if fg.any() else 0.0
    head_diff = None
    if hero_comp is not None and box is not None:
        h0 = np.asarray(Image.open(hero_comp).convert("RGB")).astype(int)
        x0, y0, x1, y1 = box
        yb = y0 + int((y1 - y0) * HEAD_BAND)
        head_diff = float(np.abs(a[y0:yb] - h0[y0:yb]).mean())
    ok = (head_diff is None or head_diff <= 0.5) and exact >= 0.9999 and fg.any() and ys.min() > b and ys.max() < h - b and xs.min() > b and xs.max() < w - b and fig_h >= 0.70
    return {"border_exact_808080_fraction": round(exact, 6), "figure_height_fraction": round(fig_h, 3), "head_mean_abs_diff_vs_hero": head_diff, "passed": bool(ok)}
