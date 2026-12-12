"""tools/clip-bake/kc_facefix.py: Konami hop, free face fix (polishloop6f, critic round 2 lines L4 and L5):
  1. eyes: the open eyes and brows of the hop's first used frame (video frame 4, kc-A) pasted on the frames where the clip closes them, following the face;
  2. talk: a mouth-open copy of the eyes-fixed frames, the jaw dropped below the smile line (tools/clip-bake/mouth_open.py's lens) so a dark open mouth reads at 951 x 648.
Usage: python3 -I tools/clip-bake/kc_facefix.py <keyed hop dir, from studio_matte.py frames of studio-tom-kc-hop-matte.webm> <eyes out dir> <talk out dir> <sheet.png>"""
import sys, os, math
import numpy as np, cv2
from PIL import Image, ImageDraw
hop, eo, to, sheet = sys.argv[1:5]
os.makedirs(eo, exist_ok=True); os.makedirs(to, exist_ok=True)
MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))
gray = lambda a: cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
A = load(f'{hop}/k0005.png')
TOP, HX = 347, 390                                     # A's head top row and middle column (measured)
T = gray(A)[TOP + 40:TOP + 140, HX - 120:HX + 60]; tx0, ty0 = HX - 120, TOP + 40   # forehead, brows, eyes: the face's place
def find(img):
    g = gray(img); y0, x0 = max(0, ty0 - 90), max(0, tx0 - 60)
    w = g[y0:ty0 + 90 + T.shape[0], x0:tx0 + 60 + T.shape[1]]
    r = cv2.matchTemplate(w, T, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
    return x0 + ml[0] - tx0, y0 + ml[1] - ty0, mv
CLOSED = set(range(8, 16)) | set(range(25, 31))        # video frames whose eyes are shut or half shut (head sheet of the 39 frames)
# eye patch: both eyes and brows of A, a soft ellipse
EX, EY, EW, EH = 352, 490, 78, 40
yy, xx = np.mgrid[-EH:EH, -EW:EW]
emask = np.clip((1 - ((xx / (EW * .92)) ** 2 + (yy / (EH * .86)) ** 2)) / .3, 0, 1)[..., None]
epatch = A[EY - EH:EY + EH, EX - EW:EX + EW].astype(float)
# mouth (jaw drop) in A: the smile line's middle and half width
MX, MY, MHW, OP, FADE = 350, 549, 40, 15, 30
inner_top, inner_bot, teeth = np.array((70, 30, 28)), np.array((128, 52, 50)), np.array((236, 226, 214))
def jaw(a, cx, cy):
    px = a; o = a.copy(); H = a.shape[0]
    for x in range(int(cx - MHW - 2), int(cx + MHW + 3)):
        u = (x - cx) / MHW
        if abs(u) >= 1: continue
        d = OP * math.sqrt(1 - u * u) ** 1.4
        if d < .6: continue
        for y in range(min(H - 1, int(cy + FADE + d + 1)), cy, -1):
            k = max(0.0, 1 - (y - cy) / (FADE + d))
            if k <= 0: continue
            sy = y - d * k; y0 = int(math.floor(sy)); t = sy - y0
            if y0 <= cy:
                depth = (y - cy) / max(1, d); c = inner_top + (inner_bot - inner_top) * min(1, depth)
                if y - cy <= 1.6 and abs(u) < .7: c = c + (teeth - c) * .75
                o[y, x] = c.round().astype(np.uint8)
            else:
                o[y, x] = (px[y0, x] * (1 - t) + px[min(H - 1, y0 + 1), x] * t).round().astype(np.uint8)
    return o
log = []; picks = []
for f in sorted(x for x in os.listdir(hop) if x.startswith('k')):
    i = int(f[1:5]) - 1; a = load(f'{hop}/{f}'); dx, dy, v = find(a)
    e = a.copy()
    if i in CLOSED:
        y, x = EY + dy, EX + dx
        reg = a[y - EH:y + EH, x - EW:x + EW].astype(float); fig = ~np.all(a[y - EH:y + EH, x - EW:x + EW] == MAG, axis=2)[..., None]
        m = emask * fig; e[y - EH:y + EH, x - EW:x + EW] = (reg * (1 - m) + epatch * m).round().clip(0, 255).astype(np.uint8)
    Image.fromarray(e).save(f'{eo}/{f}')
    t = jaw(e, MX + dx, MY + dy); t[np.all(e == MAG, axis=2)] = MAG; Image.fromarray(t).save(f'{to}/{f}')
    log.append((i, dx, dy, round(v, 3), i in CLOSED))
for r in log: print(*r)
tiles = []
for i in [4, 9, 11, 13, 20, 26, 28, 31]:
    f = f'k{i + 1:04d}.png'; dx, dy = [r for r in log if r[0] == i][0][1:3]
    for d in (hop, eo, to):
        tiles.append(Image.open(f'{d}/{f}').convert('RGB').crop((HX - 140 + dx, TOP + dy, HX + 140 + dx, TOP + 280 + dy)))
s = Image.new('RGB', (280 * 8, 280 * 3))
for k in range(8):
    for j in range(3): s.paste(tiles[3 * k + j], (k * 280, j * 280))
s.save(sheet)
