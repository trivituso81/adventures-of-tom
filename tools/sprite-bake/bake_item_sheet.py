#!/usr/bin/env python3
"""Cut one approved item sheet into one transparent picture per item (itembannerart1, 2026-11-20).

Run by tools/art-library/art_bake.py when Tom approves an item sheet in the Art Library (entries prop-item-01 to prop-item-18, tools/art-library/itemart-prompts.js;
the entry's `bake` field names this script with args <sheet> <item id>...). The Action keys the generator's magenta to transparent first (`key: 'corner'`).
By hand:  python3 tools/sprite-bake/bake_item_sheet.py <sheet> <id> [<id> ...] [--grid=N] [--check]
Reads tools/sprite-bake/src/items/<sheet>.png: a 4 x 4 grid of equal cells (--grid=3 for the 3 x 3 redo sheets), filled left to right then top to bottom, one object per cell
in the order of the ids. An id of `-` skips that cell: nothing is written for it (fix-itembannerart-pics: a cell that missed is made again on a redo sheet, so the first
sheet must not overwrite it whichever of the two Tom approves last).
Writes art/items/<id>.webp (trimmed to the drawn pixels, at most MAXSIDE on the long side) and rewrites the list in data/item-art.js, which the ITEM GAINED banner
(engine/party-banner.js) reads: an item whose id is not in the list keeps its emoji.
How a cell is cut: every drawn blob is merged with close neighbours (so a pair of shoes or a cookie with a crumb stays one object), the blob is given to the cell its centre
is in, and a cell's picture is all the blobs of that cell. A cell with nothing in it stops the bake and names the item, so a sheet that missed is never half installed.
`--check` also writes a contact sheet of the sheet's pictures over a grey ground to tools/shots/items-<sheet>.png.
`--set=vibe` (deckfit2, the Vibe icons of tools/art-library/vibeart-prompts.js): the same cut, from tools/sprite-bake/src/vibes/, into art/ui/vibes/<vibe id>.webp (at most 128 px),
listed in data/vibe-art.js (VIBE_ART, VIBE_ART_V), which the battle list's Vibe crests read (engine/b3-book.js blVibeArt)."""
import os, re, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(HERE, 'src', 'items')
OUT = os.path.join(ROOT, 'art', 'items')
LIST = os.path.join(ROOT, 'data', 'item-art.js')
COLS = ROWS = 4
MAXSIDE = 256
ALPHA_CUT = 24            # at or below this a pixel is background
KEY_NEAR = 50             # colour distance to the sheet's own key colour: a leftover pocket of background inside an object
FRINGE_NEAR = 100         # an edge pixel this close to the key colour is a halo and goes
SHADOW_OFF = 18           # how far from a darker shade of the key colour a pixel may be and still count as the painted drop shadow

def key_colour(a):
    """The background colour the Action keyed: the colour still stored under the transparent pixels."""
    bg = a[:, :, 3] == 0
    if bg.sum() < 1000: return None
    return np.median(a[bg][:, :3].astype(float), axis=0)

def clean(im):
    a = np.array(im.convert('RGBA'))
    col = key_colour(a)
    if col is None: return a
    d = np.sqrt(((a[:, :, :3].astype(float) - col) ** 2).sum(axis=2))
    a[(a[:, :, 3] > 0) & (d < KEY_NEAR), 3] = 0                                # pockets the border key could not reach
    clear = a[:, :, 3] <= ALPHA_CUT
    edge = (a[:, :, 3] > 0) & ndi.binary_dilation(clear, iterations=1) & (d < FRINGE_NEAR)
    a[edge, 3] = 0                                                             # pink halo on the outline
    # fix-itembannerart-pics-2: the generator paints a soft drop shadow under each object in a darker shade of the key colour (about 120,8,55 on 183,13,82),
    # too far from the key to be keyed, so it came out as a crimson smear under the object. A pixel that is the key colour scaled darker (small distance
    # from the line through black and the key) and that joins the background through such pixels is shadow and goes. Inside an object nothing is touched.
    p = a[:, :, :3].astype(float); t = (p @ col) / (col @ col)
    off = np.sqrt(((p - t[..., None] * col) ** 2).sum(axis=2))
    vis = a[:, :, 3] > ALPHA_CUT
    cand = vis & (off < SHADOW_OFF) & (t > 0.15) & (t < 0.95)
    lab, _ = ndi.label(cand | ~vis)
    bgl = np.unique(lab[~vis]); bgl = bgl[bgl > 0]
    a[cand & np.isin(lab, bgl), 3] = 0
    return a

SETS = {'item': (SRC, OUT, LIST, 'ITEM_ART', 'itemart1', 256),
        'vibe': (os.path.join(HERE, 'src', 'vibes'), os.path.join(ROOT, 'art', 'ui', 'vibes'), os.path.join(ROOT, 'data', 'vibe-art.js'), 'VIBE_ART', 'vibeart1', 128)}

def use_set(name):
    global SRC, OUT, LIST, VAR, VER0, MAXSIDE
    SRC, OUT, LIST, VAR, VER0, MAXSIDE = SETS[name]
VAR, VER0 = 'ITEM_ART', 'itemart1'

def cut(sheet, ids, check=False, grid=4):
    ROWS = COLS = grid
    src = os.path.join(SRC, sheet + '.png')
    if not os.path.exists(src): raise SystemExit(f'bake_item_sheet: {src} is missing')
    a = clean(Image.open(src))
    H, W = a.shape[:2]
    ink = a[:, :, 3] > ALPHA_CUT
    grow = max(3, W // 70)
    blobs, n = ndi.label(ndi.binary_dilation(ink, structure=np.ones((3, 3)), iterations=grow))
    cell_h, cell_w = H / ROWS, W / COLS
    raw, rn = ndi.label(ink, structure=np.ones((3, 3)))
    def cell_of(m):
        ys, xs = np.nonzero(m)
        return min(ROWS - 1, int(ys.mean() / cell_h)) * COLS + min(COLS - 1, int(xs.mean() / cell_w))
    cells = {}
    for lab in range(1, n + 1):
        m = (blobs == lab) & ink
        if not m.any(): continue
        # fix-itembannerart-pics-2: two objects in neighbouring cells drawn closer than the merge distance became one blob and left a cell empty.
        # A merged blob whose own drawn pieces sit in different cells is split back into those pieces, each going to its own cell.
        parts = [raw == r for r in np.unique(raw[m]) if r]
        homes = {cell_of(p) for p in parts}
        if len(homes) == 1: cells.setdefault(homes.pop(), []).append(m); continue
        for p in parts: cells.setdefault(cell_of(p), []).append(p)
    for k in sorted(cells):
        if k >= len(ids): print(f'bake_item_sheet: WARNING cell {k + 1} holds {len(cells[k])} drawn thing(s) but the list has only {len(ids)} items: ignored')
    missing = [f'cell {k + 1} ({ids[k]})' for k in range(len(ids)) if k not in cells and ids[k] != '-']
    if missing: raise SystemExit(f'bake_item_sheet: {sheet}: nothing drawn in ' + ', '.join(missing) + '. The sheet missed; nothing was installed.')
    os.makedirs(OUT, exist_ok=True)
    made = []
    for k, item in enumerate(ids):
        if item == '-': continue
        parts = cells[k]
        sizes = [int(p.sum()) for p in parts]
        keep = [p for p, s in zip(parts, sizes) if s >= 0.002 * cell_w * cell_h or s == max(sizes)]   # loose specks are not part of the object
        mask = np.zeros((H, W), bool)
        for p in keep: mask |= p
        ys, xs = np.nonzero(mask)
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        piece = a.copy(); piece[~mask, 3] = 0
        out = Image.fromarray(piece).crop(box)
        out = out.crop(out.getchannel('A').point(lambda v: 255 if v > ALPHA_CUT else 0).getbbox())
        if max(out.size) > MAXSIDE:
            s = MAXSIDE / max(out.size); out = out.resize((max(1, round(out.width * s)), max(1, round(out.height * s))), Image.LANCZOS)
        framed = Image.new('RGBA', (out.width + 8, out.height + 8), (0, 0, 0, 0)); framed.paste(out, (4, 4))
        framed.save(os.path.join(OUT, item + '.webp'), 'WEBP', quality=92, method=6)
        made.append((item, framed))
        print(f'bake_item_sheet: {item}: {framed.width}x{framed.height} -> {os.path.relpath(os.path.join(OUT, item + ".webp"), ROOT)}')
    sync_list()
    if check:
        tile = 150; cols = 4; rows = (len(made) + cols - 1) // cols
        sh = Image.new('RGBA', (cols * tile, rows * (tile + 16)), (128, 128, 128, 255)); dr = ImageDraw.Draw(sh)
        for i, (item, im) in enumerate(made):
            t = im.copy(); t.thumbnail((tile - 12, tile - 12))
            x, y = (i % cols) * tile, (i // cols) * (tile + 16)
            sh.alpha_composite(t, (x + (tile - t.width) // 2, y + (tile - t.height) // 2)); dr.text((x + 4, y + tile), item, fill=(255, 255, 255, 255))
        os.makedirs(os.path.join(ROOT, 'tools', 'shots'), exist_ok=True)
        p = os.path.join(ROOT, 'tools', 'shots', f'items-{sheet}.png'); sh.save(p); print('contact sheet', p)
    return [m[0] for m in made]

def sync_list():
    """data/item-art.js (data/vibe-art.js with --set=vibe) lists every picture in the set's folder. The version constant is moved by bump_tags.py, never here."""
    ids = sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.webp')) if os.path.isdir(OUT) else []
    old = open(LIST, encoding='utf-8').read() if os.path.exists(LIST) else ''
    m = re.search(r"const " + VAR + r"_V='([^']*)'", old)
    ver = m.group(1) if m else VER0
    head = old.split('const ' + VAR + '_V')[0] if m else "'use strict';\n"
    what = 'Items' if VAR == 'ITEM_ART' else 'Vibes'
    open(LIST, 'w', encoding='utf-8').write(head + f"const {VAR}_V='{ver}';\n// {what} that have a baked picture (bake_item_sheet.py rewrites this line; never edit by hand). The game asks for no other file.\nconst {VAR}={ids!r};\n")

if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(args) < 2: print(__doc__); raise SystemExit(2)
    grid = next((int(x.split('=', 1)[1]) for x in sys.argv[1:] if x.startswith('--grid=')), 4)
    use_set(next((x.split('=', 1)[1] for x in sys.argv[1:] if x.startswith('--set=')), 'item'))
    cut(args[0], args[1:], '--check' in sys.argv, grid)
