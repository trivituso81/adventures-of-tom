#!/usr/bin/env python3
"""radialmenu1: cut Tom's 12-05 ability-menu graphics (art/raw/ui-radial/) into the pieces the radial menu uses (art/ui/radial/).

Text and icons painted into the sample pills and the sample card are removed (inpainted from the paper around them) so the game can
write any move's own name, cost and words on top. Nothing is redrawn: every edge, rim, well, cap and box is Tom's picture.
radialmenu4: the pills, arcs, stars and badge of this first set were replaced by Tom's v3 cutouts (tools/radial/bake_v3.py, art/ui/radial3/);
this file now cuts only the flavor icons, the halo and the ability card.
Run: python3 tools/radial/cut_assets.py   (it prints each file it writes)
"""
import os, sys
import numpy as np, cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'art/raw/ui-radial')
OUT = os.path.join(ROOT, 'art/ui/radial')

def load(name):
    return np.array(Image.open(os.path.join(SRC, name)).convert('RGBA'))

def save(arr, name, h=None, w=None):
    im = Image.fromarray(arr)
    if h: im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    if w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    p = os.path.join(OUT, name)
    im.save(p, 'WEBP', quality=92, method=6)
    print('wrote', os.path.relpath(p, ROOT), im.size)

def inpaint(a, mask, r=7):
    """Fill the masked pixels of an RGBA array from their surroundings (RGB and alpha separately)."""
    m = (mask > 0).astype(np.uint8) * 255
    rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m, r, cv2.INPAINT_TELEA)
    al = cv2.inpaint(np.ascontiguousarray(a[..., 3]), m, r, cv2.INPAINT_TELEA)
    return np.dstack([rgb, al])

def strokes(a, box, k=61, thr=26, grow=5):
    """Mask of thin painted strokes (letters) inside box: pixels far from a wide median of the paper."""
    x0, y0, x1, y1 = box
    sub = np.ascontiguousarray(a[y0:y1, x0:x1, :3])
    med = cv2.medianBlur(sub, k | 1)
    d = np.abs(sub.astype(int) - med.astype(int)).sum(2)
    m = np.zeros(a.shape[:2], np.uint8)
    m[y0:y1, x0:x1] = (d > thr).astype(np.uint8)
    return cv2.dilate(m, np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8))

def reds(a, box, grow=6):
    """Mask of the maroon Weak! line and its heart (thick strokes the median misses)."""
    x0, y0, x1, y1 = box
    sub = a[y0:y1, x0:x1, :3].astype(int)
    ink = (sub[..., 0] - sub[..., 1] > 60) | (sub.sum(2) < 450)
    m = np.zeros(a.shape[:2], np.uint8); m[y0:y1, x0:x1] = ink.astype(np.uint8)
    return cv2.dilate(m, np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8))

def colored(a, box, grow=8):
    """Mask of saturated, non-paper pixels (icons: blue drop, purple speaker) inside box."""
    x0, y0, x1, y1 = box
    sub = a[y0:y1, x0:x1, :3].astype(int)
    r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    ink = (b > r - 25) | (r + g + b < 330)          # paper is warm (r > b by 40+); icons are cool or dark
    m = np.zeros(a.shape[:2], np.uint8)
    m[y0:y1, x0:x1] = ink.astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    return cv2.dilate(m, np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8))

def keep_alpha(a, ref):
    a = a.copy(); a[..., 3] = ref[..., 3]; return a

# ---------------- flavor icons ----------------
ICONS = {'drench': (51, 120, 341, 499), 'racket': (371, 138, 757, 484), 'support': (763, 147, 1130, 474), 'razzle': (1141, 118, 1490, 474),
         'sizzle': (153, 528, 498, 928), 'clobber': (535, 536, 966, 927), 'heal': (1013, 552, 1386, 914)}

def icons():
    a = load('flavor-icons.png')
    for k, (x0, y0, x1, y1) in ICONS.items():
        s = a[y0 - 8:y1 + 8, x0 - 8:x1 + 8].copy()
        # the collection's background is near-white with a faint alpha; keep only the painted icon
        s[..., 3] = np.where(s[..., 3] < 40, 0, s[..., 3])
        h, w = s.shape[:2]; side = max(h, w)
        sq = np.zeros((side, side, 4), np.uint8); sq[(side - h) // 2:(side - h) // 2 + h, (side - w) // 2:(side - w) // 2 + w] = s
        save(sq, 'fl-' + k + '.webp', h=128)

# ---------------- ornaments ----------------
def ornaments():
    a = load('ornaments.png')
    save(a[200:510, 60:820], 'halo.webp', w=480)

# ---------------- the ability card ----------------
def card():
    a = load('ability-card.png')
    box = lambda b: a[b[1]:b[3], b[0]:b[2]]
    WELLC = (72, 115, 333, 365); BADGE = (852, 117, 1040, 368); GOLD = (73, 732, 1032, 978); OV = (73, 1007, 1032, 1293); DIV = (95, 392, 955, 430)
    BOLT = (100, 748, 182, 836)
    save(box(BOLT).copy(), 'card-bolt.webp', h=72)
    save(box(DIV).copy(), 'card-divider.webp', h=24)
    w = a.copy(); wm = np.zeros(a.shape[:2], np.uint8); wm[135:348, 86:320] = 1; w = keep_alpha(inpaint(w, wm, 15), w); save(box_of(w, WELLC), 'card-well.webp', h=150)
    g = a.copy(); gm = strokes(g, (95, 745, 1015, 965), k=81, thr=30, grow=5); g = keep_alpha(inpaint(g, gm), g); save(box_of(g, GOLD), 'card-gold.webp', w=480)
    o = a.copy(); om = strokes(o, (95, 1030, 1012, 1272), k=81, thr=26, grow=5); o = keep_alpha(inpaint(o, om), o); save(box_of(o, OV), 'card-over.webp', w=480)
    # the frame: everything inside the card's inner edge is taken out and filled from the paper around it
    f = a.copy(); m = np.zeros(a.shape[:2], np.uint8); m[100:1305, 70:1048] = 1
    f = keep_alpha(inpaint(f, m, 3), f)
    # inpainting a large area smears; even it out to the paper's own colour with its grain
    inner = f[100:1305, 70:1048, :3].astype(float)
    paper = np.median(a[60:95, 300:800, :3].reshape(-1, 3), 0)
    f[100:1305, 70:1048, :3] = np.clip(inner * 0 + paper, 0, 255).astype(np.uint8)
    save(f[40:1390, 25:1080], 'card-frame.webp', w=480)

def box_of(a, b):
    return a[b[1]:b[3], b[0]:b[2]]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    icons(); ornaments(); card()
