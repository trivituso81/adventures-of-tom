# Cuts the painted pieces of Tom's 11-29 comp (claude/battleux-mock2/tom-mockup-2026-11-29.jpg) for the storybook mock (card c-b3story-fine,
# plan claude/b3story-plan.md, "Fine tune 2"). For this mock page only (battle-story/ui/). Same method as cut_ui.py: each piece is cut at the
# picture's own resolution (2388 px wide = 2.511 px per screen px at 951), its painted words are painted out, and it is laid out as a nine-slice
# with live text on top. Writes battle-story/ui/*.webp and claude/battleux-mock2/src/ui2.css (read by build.py after ui.css).
# Repo root:  python3 -I claude/battleux-mock2/src/cut_fine.py        needs pillow, numpy, opencv-python-headless
import os, sys
import numpy as np, cv2
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
ROOT = os.path.abspath(os.path.join(H, '..', '..', '..'))
SRC = os.path.join(H, '..', 'tom-mockup-2026-11-29.jpg'); OUT = os.path.join(ROOT, 'battle-story', 'ui'); os.makedirs(OUT, exist_ok=True)
IM = np.asarray(Image.open(SRC).convert('RGB')); K = IM.shape[1] / 951.0
P = lambda v: int(round(v * K))
CSS = []

def reg(x0, y0, x1, y1): return IM[P(y0):P(y1), P(x0):P(x1)].copy()
def poly(shape, pts, blur=0.9):
    m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [np.array([[P(x), P(y)] for x, y in pts], np.int32)], 255); return cv2.GaussianBlur(m, (0, 0), blur)
def paint(a, rects, mode):
    """Paints painted words out (rects in screen px relative to a). 'x': each row runs from the colour left of the rect to the colour right of it;
    'y': each column runs from the colour above to the colour below."""
    a = a.copy()
    for x0, y0, x1, y1 in rects:
        X0, Y0, X1, Y1 = P(x0), P(y0), P(x1), P(y1)
        if mode == 'x':
            L = a[Y0:Y1, X0 - 4:X0].astype(np.float32).mean(1); R = a[Y0:Y1, X1:X1 + 4].astype(np.float32).mean(1)
            t = np.linspace(0, 1, X1 - X0)[None, :, None]; a[Y0:Y1, X0:X1] = (L[:, None, :] * (1 - t) + R[:, None, :] * t).astype(np.uint8)
        else:
            T = a[Y0 - 4:Y0, X0:X1].astype(np.float32).mean(0); B = a[Y1:Y1 + 4, X0:X1].astype(np.float32).mean(0)
            t = np.linspace(0, 1, Y1 - Y0)[:, None, None]; a[Y0:Y1, X0:X1] = (T[None, :, :] * (1 - t) + B[None, :, :] * t).astype(np.uint8)
    return a
def put(name, A): Image.fromarray(A, 'RGBA').save(os.path.join(OUT, name + '.webp'), quality=92, method=6); return A.shape
def rgba(a, al=None): return np.dstack([a, np.full(a.shape[:2], 255, np.uint8) if al is None else al])
def nine(name, A, cols, rows):
    """A 3 x 3 nine-slice atlas from column and row spans (px in A). Returns (top, right, bottom, left) in atlas px."""
    put(name, np.concatenate([np.concatenate([A[r0:r1, c0:c1] for (c0, c1) in cols], 1) for (r0, r1) in rows], 0))
    return (rows[0][1] - rows[0][0], cols[2][1] - cols[2][0], rows[2][1] - rows[2][0], cols[0][1] - cols[0][0])
def rule(sel, name, sl, sides='trbl'):
    w = [round(s / K, 1) for s in sl]; bw = ' '.join(('%spx' % v) if c in sides else '0' for v, c in zip(w, 'trbl'))
    sv = ' '.join(str(s) if c in sides else '0' for s, c in zip(sl, 'trbl'))
    CSS.append('%s{border-style:solid;border-color:transparent;border-width:%s;border-image:url(battle-story/ui/%s.webp) %s fill / %s stretch}' % (sel, bw, name, sv, bw))
X = lambda v, o: P(v - o)

# ---------------------------------------------------------------- 1. the wooden list frame: spine on the left, frame bar on top, right and bottom
# Rows of the atlas: the top (comp y 179..197), a clean middle strip between rows (y 373..379), the bottom (y 518..531).
# Columns: the spine and the frame's inner edge (x 372..421), clean cream (x 470..520), the right frame (x 640..657).
a = reg(372, 179, 657, 531); A = rgba(a, poly(a.shape, [(1.5, 3), (280, 3), (281.5, 5), (281.5, 350), (1.5, 350)], 0.6))
o = (372, 179)
sl = nine('wood', A, [(0, X(421, 372)), (X(470, 372), X(520, 372)), (X(640, 372), X(657, 372))],
          [(0, X(197, 179)), (X(378, 179), X(380.5, 179)), (X(518, 179), X(531, 179))]); rule('.f-wood', 'wood', sl)

# ---------------------------------------------------------------- 2. the rail between two sections (spine part with two bolts, thin rail, right cap with a bolt)
a = reg(370, 233, 657, 249); al = np.zeros(a.shape[:2], np.uint8)
al[:, :X(418, 370)] = poly(a.shape, [(2, 2), (46, 2), (47.5, 4), (47.5, 13.5), (2, 13.5)])[:, :X(418, 370)]
al[P(5.5):P(11.5), X(418, 370):] = 255; al[:, X(638, 370):] = np.maximum(al[:, X(638, 370):], poly(a.shape, [(268, 2.5), (286, 2.5), (286, 14), (268, 14)])[:, X(638, 370):])
A = rgba(a, cv2.GaussianBlur(al, (0, 0), 0.7)); h = A.shape[0]
left = A[:, :X(418, 370)]; mid = A[:, X(500, 370):X(540, 370)]; right = A[:, X(638, 370):]
put('rail', np.concatenate([left, mid, right], 1))
CSS.append('.f-rail{border-style:solid;border-color:transparent;border-width:0 %spx 0 %spx;border-image:url(battle-story/ui/rail.webp) 0 %d 0 %d fill / 0 %spx 0 %spx stretch}'
           % (round(right.shape[1] / K, 1), round(left.shape[1] / K, 1), right.shape[1], left.shape[1], round(right.shape[1] / K, 1), round(left.shape[1] / K, 1)))

# ---------------------------------------------------------------- 3. the green BASIC badge on the spine (word painted out, live text on top)
a = reg(368, 195, 422, 235)
al = poly(a.shape, [(2, 8), (5, 5), (24, 5), (27, 2), (30, 5), (49, 5), (52, 8), (51, 19), (52, 30), (49, 33), (30, 33), (27, 39), (24, 33), (5, 33), (2, 30), (3, 19)], 0.7)
a = paint(a, [(9, 9, 46, 28)], 'x'); put('badge', rgba(a, al))

# ---------------------------------------------------------------- 4. the two Vibe banners on the spine (number medallion kept, picture and words painted out; the picture is cut on its own)
def banner(name, x0, y0, x1, y1, art, words, cut):
    a = reg(x0, y0, x1, y1); w, h = x1 - x0, y1 - y0
    em = reg(*art); ring = np.concatenate([em[:3].reshape(-1, 3), em[-3:].reshape(-1, 3), em[:, :3].reshape(-1, 3), em[:, -3:].reshape(-1, 3)])
    d = np.abs(em.astype(int) - np.median(ring, 0)).sum(2)
    eal = np.clip((d - 60) * 3, 0, 255).astype(np.uint8); eal = cv2.GaussianBlur(cv2.morphologyEx(eal, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), (0, 0), 0.8)
    put(name + '-art', rgba(em, eal))
    a = paint(a, [(6, art[1] - y0 - 2, w - 6, words - y0)], 'y')
    al = np.maximum(poly(a.shape, [(2, 13), (w / 2 - 12, 13), (w / 2 - 12, 1), (w / 2 + 12, 1), (w / 2 + 12, 13), (w - 2, 13), (w - 1.5, h - 14), (w / 2, h - 1), (1.5, h - 14)], 0.6), 0)
    A = rgba(a, al); top = P(cut[0] - y0); bot = P(cut[1] - y0)
    sl = nine(name, A, [(0, P(10)), (P(10), P(w - 10)), (P(w - 10), P(w))], [(0, top), (top + P(12), top + P(18)), (bot, P(h))])
    rule('.f-' + name, name, sl)
banner('vban1', 367, 245, 420, 370, (374, 279, 412, 316), 346, (278, 346))
banner('vban2', 367, 389, 420, 516, (381, 417, 413, 461), 493, (414, 493))

# ---------------------------------------------------------------- 5. the gold band of the highlighted move: square left end, gold body, the folded tail that shows past the note
a = reg(419, 288, 884, 336); w = 884 - 419
a = paint(a, [(6, 2, 228, 44)], 'x')                                # icon, name, coins and the Weak! line out: every row runs from the gold left of them to the gold right
al = np.zeros(a.shape[:2], np.uint8); al[P(2.5):P(41), :P(240)] = 255
tail = a[:, P(441):]; r, g, b = [tail[..., i].astype(int) for i in range(3)]
tal = (((r - b) > 70) & (r > 150)).astype(np.uint8) * 255; tal = cv2.morphologyEx(tal, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
al[:, P(441):] = tal; al = cv2.GaussianBlur(al, (0, 0), 0.7)
A = rgba(a, al); left = A[:, :P(10)]; mid = A[:, P(120):P(150)]; right = A[:, P(441):]
put('band', np.concatenate([left, mid, right], 1))
CSS.append('.f-band{border-style:solid;border-color:transparent;border-width:0 %spx 0 %spx;border-image:url(battle-story/ui/band.webp) 0 %d 0 %d fill / 0 %spx 0 %spx stretch}'
           % (round(right.shape[1] / K, 1), round(left.shape[1] / K, 1), right.shape[1], left.shape[1], round(right.shape[1] / K, 1), round(left.shape[1] / K, 1)))

# ---------------------------------------------------------------- 6. the paper note with rolled ends (the move's line), and the dark plaque on it (the flavor's word)
a = reg(672, 270, 865, 342); w, h = 865 - 672, 342 - 270
a = paint(a, [(55, 8, 138, 25)], 'x')                                 # the plaque out (it is a piece of its own)
a = paint(a, [(24, 26, 170, 62)], 'x')                                # the two lines of words out
al = poly(a.shape, [(1, 8), (21, 8), (21, 8.5), (172, 8.5), (172, 8), (192, 8), (192, 70), (172, 70), (172, 64.5), (21, 64.5), (21, 70), (1, 70)], 0.7)
A = rgba(a, al)
sl = nine('note', A, [(0, P(22)), (P(80), P(110)), (P(w - 21), P(w))], [(0, P(20)), (P(40), P(46)), (P(h - 14), P(h))]); rule('.f-note', 'note', sl)
a = reg(727, 271, 810, 294)
al = poly(a.shape, [(1.5, 11.5), (8.5, 2), (74.5, 2), (81.5, 11.5), (74.5, 21), (8.5, 21)], 0.6)
a = paint(a, [(9, 4.5, 74, 18.5)], 'x'); A = rgba(a, al); L = A[:, :P(13)]
put('nplaque', np.concatenate([L, A[:, P(40):P(44)], L[:, ::-1]], 1))
CSS.append('.f-nplaque{border-style:solid;border-color:transparent;border-width:0 %spx;border-image:url(battle-story/ui/nplaque.webp) 0 %d fill / 0 %spx stretch}' % (round(P(13) / K, 1), P(13), round(P(13) / K, 1)))

# ---------------------------------------------------------------- 7. the cream Combo ribbon (the gold medallion beside it is drawn in the page)
a = reg(103, 616, 312, 662); w = 312 - 103
a = paint(a, [(36, 8, 116, 36)], 'x')
al = poly(a.shape, [(2, 22), (14, 15), (16, 4), (190, 4), (192, 15), (207, 22), (197, 30), (205, 41), (180, 41), (178, 36), (30, 36), (28, 41), (4, 41), (12, 30)], 0.7)
A = rgba(a, al); L = A[:, :P(36)]
put('cribbon', np.concatenate([L, A[:, P(60):P(80)], L[:, ::-1]], 1))
CSS.append('.f-cribbon{border-style:solid;border-color:transparent;border-width:0 %spx;border-image:url(battle-story/ui/cribbon.webp) 0 %d fill / 0 %spx stretch}' % (round(P(36) / K, 1), P(36), round(P(36) / K, 1)))

open(os.path.join(H, 'ui2.css'), 'w').write('/* written by cut_fine.py: the painted pieces cut from Tom\'s 11-29 comp, as nine-slices */\n' + '\n'.join(CSS) + '\n')
print(len(CSS), 'rules')
