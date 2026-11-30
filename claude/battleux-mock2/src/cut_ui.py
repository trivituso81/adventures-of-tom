# Cuts the painted frames of the storybook mock out of Tom's own mockup picture (card c-b3story-exact, plan claude/b3story-plan.md, "Exact to the mockup").
# For this mock page only (battle-story/ui/). Each piece is cut at the picture's own resolution (2388 px wide = 2.511 px per screen px at 951),
# its painted words are painted out, and it is laid out as a nine-slice (corners fixed, edges and middle stretch) for CSS border-image.
# Writes battle-story/ui/*.webp and claude/battleux-mock2/src/ui.css (the border-image rules, read by build.py).
# Repo root:  python3 -I claude/battleux-mock2/src/cut_ui.py        needs pillow, numpy, opencv-python-headless
import os
import numpy as np, cv2
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..'))
SRC = os.path.join(H, '..', 'tom-mockup-2026-11-27.jpg'); OUT = os.path.join(ROOT, 'battle-story', 'ui'); os.makedirs(OUT, exist_ok=True)
IM = np.asarray(Image.open(SRC).convert('RGB')); K = IM.shape[1] / 951.0
P = lambda v: int(round(v * K))
CSS = []

def reg(x0, y0, x1, y1): return IM[P(y0):P(y1), P(x0):P(x1)].copy()

def grab(a, inset=(4, 3), fg=(), bg=(), it=6):
    """Alpha of the painted piece inside a (RGB array): GrabCut seeded with a probable box (the array less `inset`, in screen px) and sure rects (screen px, relative to the array)."""
    h, w = a.shape[:2]; m = np.full((h, w), cv2.GC_BGD, np.uint8)
    m[P(inset[1]):h - P(inset[1]), P(inset[0]):w - P(inset[0])] = cv2.GC_PR_FGD
    for r in fg: m[P(r[1]):P(r[3]), P(r[0]):P(r[2])] = cv2.GC_FGD
    for r in bg: m[P(r[1]):P(r[3]), P(r[0]):P(r[2])] = cv2.GC_BGD
    cv2.grabCut(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), m, None, np.zeros((1, 65)), np.zeros((1, 65)), it, cv2.GC_INIT_WITH_MASK)
    al = np.where((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(al, 8)       # keep the biggest blob only, then soften the edge
    if n > 2: big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); al = np.where(lab == big, 255, 0).astype(np.uint8)
    al = cv2.erode(al, np.ones((3, 3), np.uint8)); return cv2.GaussianBlur(al, (0, 0), 0.9)

def warm(a, close=3):
    """Alpha by colour: parchment, gold, brown and red are warm (red over green and blue); sky and leaves are not. Biggest blob kept, holes filled."""
    r, g, b = [a[..., i].astype(int) for i in range(3)]
    al = (((r - g) > 6) & ((r - b) > 25)).astype(np.uint8) * 255
    al = cv2.morphologyEx(al, cv2.MORPH_CLOSE, np.ones((close, close), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(al, 8)
    if n > 2: big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); al = np.where(lab == big, 255, 0).astype(np.uint8)
    h, w = al.shape; ff = al.copy(); mask = np.zeros((h + 2, w + 2), np.uint8)
    for sx, sy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if ff[sy, sx] == 0: cv2.floodFill(ff, mask, (sx, sy), 128)
    al = np.where(ff == 128, 0, 255).astype(np.uint8)
    return cv2.GaussianBlur(al, (0, 0), 0.8)

def poly(shape, pts, blur=0.9):
    m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [np.array([[P(x), P(y)] for x, y in pts], np.int32)], 255); return cv2.GaussianBlur(m, (0, 0), blur)

def paint_out(a, rects, mode='inpaint', r=6):
    """Paints the words out. rects in screen px relative to the array; the pixels just outside each rect must be clean.
    'x': every row runs from the colour left of the rect to the colour right of it; 'xl': every row takes the colour left of it;
    'y': every column runs from the colour above to the colour below; 'inpaint': OpenCV inpainting (thin marks on paper)."""
    a = a.copy()
    if mode == 'inpaint':
        m = np.zeros(a.shape[:2], np.uint8)
        for x0, y0, x1, y1 in rects: m[P(y0):P(y1), P(x0):P(x1)] = 255
        return cv2.cvtColor(cv2.inpaint(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), m, r, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)
    for x0, y0, x1, y1 in rects:
        X0, Y0, X1, Y1 = max(4, P(x0)), max(4, P(y0)), min(a.shape[1] - 4, P(x1)), min(a.shape[0] - 4, P(y1))
        if mode in ('x', 'xl'):
            L = a[Y0:Y1, X0 - 4:X0].astype(np.float32).mean(1); R = L if mode == 'xl' else a[Y0:Y1, X1:X1 + 4].astype(np.float32).mean(1)
            t = np.linspace(0, 1, X1 - X0)[None, :, None]; a[Y0:Y1, X0:X1] = (L[:, None, :] * (1 - t) + R[:, None, :] * t).astype(np.uint8)
        else:
            T = a[Y0 - 4:Y0, X0:X1].astype(np.float32).mean(0); B = a[Y1:Y1 + 4, X0:X1].astype(np.float32).mean(0)
            t = np.linspace(0, 1, Y1 - Y0)[:, None, None]; a[Y0:Y1, X0:X1] = (T[None, :, :] * (1 - t) + B[None, :, :] * t).astype(np.uint8)
    return a

def save(name, a, al=None, q=92):
    im = Image.fromarray(a, 'RGB') if al is None else Image.fromarray(np.dstack([a, al]), 'RGBA')
    im.save(os.path.join(OUT, name + '.webp'), quality=q, method=6); return im.size

def put(name, A): Image.fromarray(A, 'RGBA').save(os.path.join(OUT, name + '.webp'), quality=92, method=6)

def atlas(name, A, cols, rows):
    """Builds a 3 x 3 nine-slice atlas from picked column and row spans (px in A): cols = [(x0,x1) left, mid, right], rows likewise.
    Returns the slice sizes (top, right, bottom, left) in atlas px."""
    put(name, np.concatenate([np.concatenate([A[r0:r1, c0:c1] for (c0, c1) in cols], 1) for (r0, r1) in rows], 0))
    return (rows[0][1] - rows[0][0], cols[2][1] - cols[2][0], rows[2][1] - rows[2][0], cols[0][1] - cols[0][0])

def rule(sel, name, sl, scale=1.0, repeat='stretch'):
    """CSS: border widths are the slice sizes back in screen px (times scale)."""
    w = [round(s / K * scale, 1) for s in sl]
    CSS.append('%s{border-style:solid;border-color:transparent;border-width:%spx %spx %spx %spx;border-image:url(battle-story/ui/%s.webp) %d %d %d %d fill / %spx %spx %spx %spx %s}'
               % (sel, w[0], w[1], w[2], w[3], name, sl[0], sl[1], sl[2], sl[3], w[0], w[1], w[2], w[3], repeat))

def rgba(a, al): return np.dstack([a, al])

# ---------------------------------------------------------------- 1. the turn bar's scroll (rolled ends, paper band)
a = reg(6, 8, 532, 86); al = grab(a, inset=(3, 3), fg=[(28, 16, 498, 56)])
a = paint_out(a, [(326, 30, 438, 46)])                      # the dashed arrow
X = lambda v: P(v - 6)
A = rgba(a, al); mid = A[:, X(338):X(436)]; mid = np.concatenate([mid, mid[:, ::-1]], 1)   # clean paper, mirrored so it tiles without a seam
left = A[:, :X(32)]; right = A[:, X(504):]
put('scroll', np.concatenate([left, mid, right], 1))
CSS.append('.f-scroll{border-style:solid;border-color:transparent;border-width:0 %spx 0 %spx;border-image:url(battle-story/ui/scroll.webp) 0 %d 0 %d fill / 0 %spx 0 %spx round}'
           % (round(right.shape[1] / K, 1), round(left.shape[1] / K, 1), right.shape[1], left.shape[1], round(right.shape[1] / K, 1), round(left.shape[1] / K, 1)))

# ---------------------------------------------------------------- 2. the red Round ribbon
a = reg(277, 12, 336, 86); al = grab(a, inset=(3, 2), fg=[(10, 8, 48, 50)], bg=[(0, 0, 4, 74), (55, 0, 59, 74)])
a = paint_out(a, [(11, 13, 49, 50)], 'y'); save('ribbon', a, al)

# ---------------------------------------------------------------- 3. a hanging tool tag (from Exit) and its string
a = reg(890, 17, 931, 46); al = warm(a)
a = paint_out(a, [(8, 5, 33, 24)], 'x'); A = rgba(a, al); h, w = A.shape[:2]; c = P(7)
sl = atlas('tag', A, [(0, c), (P(8), P(13)), (w - c, w)], [(0, c), (h // 2 - 3, h // 2 + 3), (h - c, h)]); rule('.f-tag', 'tag', sl, 1.15)
a = reg(902, 0, 920, 18.5); al = warm(a); save('string', a, al)

# ---------------------------------------------------------------- 5. the moves panel (maroon frame, cream inside). Its top edge is under the tabs in the picture, so the top is the bottom mirrored.
a = reg(449, 460, 686, 523); h, w = a.shape[:2]
al = poly(a.shape, [(6.5, -5), (233.5, -5), (233.5, 53), (230, 56.5), (10, 56.5), (6.5, 53)], 0.8)   # the frame is x 455.5..682.5, bottom 516.5
cream = np.median(a[P(44):P(46), P(60):P(160)].reshape(-1, 3), 0).astype(np.uint8); a[:P(46.5), P(17):P(225)] = cream
A = rgba(a, al); c = P(15); A = np.concatenate([A[::-1][:c], A], 0); h = A.shape[0]
sl = atlas('panel', A, [(0, c), (w // 2 - 6, w // 2 + 6), (w - c, w)], [(0, c), (c + P(10), c + P(18)), (h - c, h)]); rule('.f-panel', 'panel', sl, 1.0)
CSS.append(':root{--cream:rgb(%d,%d,%d)}' % tuple(int(v) for v in cream))

# ---------------------------------------------------------------- 7. the monster's plate (ornate gold frame)
a = reg(112, 522, 334, 630); al = grab(a, inset=(4, 3), fg=[(12, 14, 210, 94)])
solid = np.zeros(a.shape[:2], np.uint8); solid[P(9.5):P(100.5), P(7):P(215.5)] = 255; near = cv2.dilate(solid, np.ones((P(12), P(12)), np.uint8))
al = np.maximum(cv2.GaussianBlur(solid, (0, 0), 0.8), np.minimum(al, near))
pc = np.median(a[P(63):P(74), P(140):P(190)].reshape(-1, 3), 0).astype(np.uint8); a[P(18):P(91), P(24):P(199)] = pc      # clean parchment right of the pips
a[P(16):P(93), P(22):P(201)] = cv2.GaussianBlur(a, (0, 0), 3)[P(16):P(93), P(22):P(201)]; A = rgba(a, al); h, w = A.shape[:2]; c = P(22)
sl = atlas('plate', A, [(0, c), (c, w - c), (w - c, w)], [(0, c), (h // 2 - 5, h // 2 + 5), (h - c, h)]); rule('.f-plate', 'plate', sl, 1.0)

# ---------------------------------------------------------------- 8. the gold fill of the Combo bar (its frame, plaque and marks are from the 11-29 comp: cut_fine.py and the page)
save('fill', reg(482, 581, 560, 599))

# The damage ring on a plate is drawn in the page (SVG). The pieces of the 11-29 comp are cut by cut_fine.py.

open(os.path.join(H, 'ui.css'), 'w').write('/* written by cut_ui.py: the painted frames cut from Tom\'s mockup, as nine-slices */\n' + '\n'.join(CSS) + '\n')
print(len(CSS), 'rules;', sorted(os.listdir(OUT)))
