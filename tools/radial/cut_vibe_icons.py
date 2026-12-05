#!/usr/bin/env python3
"""radialmenu1: install Tom's 12-05 Vibe icon sheets (art/raw/vibe-icons/) as the game's Vibe icons.

Tom (12-05): "here are all the vibe icons, including ilan's and bobby's new ones". Two sheets, each a grid of icons with the Vibe's name painted under it.
The painted names are left out (the game writes names itself); each icon is trimmed and written the way bake_item_sheet.py --set=vibe writes them:
art/ui/vibes/<vibe id>.webp (at most 128 px, 4 px clear frame) and the full-size source to tools/sprite-bake/src/vibes/vibe-<vibe id>.png, then data/vibe-art.js
is rewritten by bake_item_sheet.sync_list. Nara is a black Labradoodle (portraits/nara.png), so her three icons come from the black-dog row of the first sheet;
the tan-dog row of the second sheet is not used. Bobby's and Ilan's six icons have no Vibe ids yet (their kits are cards c-bobby-kit and c-ilan-install): they are
written to art/raw/vibe-icons/<name>.png for those sessions to install.
Run: python3 tools/radial/cut_vibe_icons.py
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, 'art/raw/vibe-icons')
OUT = os.path.join(ROOT, 'art/ui/vibes')
SRC = os.path.join(ROOT, 'tools/sprite-bake/src/vibes')
MAXSIDE = 128

FAMILY = [['tom_flier', 'tom_gamer', 'tom_baker', 'tnb_potter', 'tnb_boarder'],
          ['tnb_scream', 'grace_squishy', 'grace_craft', 'grace_stage', 'rose_sugar'],
          ['rose_cozy', 'rose_prank', 'amy_classroom', 'amy_fitness', 'amy_super'],
          ['justin_basement', 'justin_wire', 'justin_ref', 'deedee_nurse', 'deedee_neat'],
          ['deedee_cook', 'boppy_dep', 'boppy_pepper', 'boppy_angler', 'olivia_news'],
          ['olivia_mom', 'olivia_rope', None, None, None]]          # the tan dogs: not Nara
DOGS = [['nara_pup', 'nara_guard', 'nara_princess'],
        ['raw:bobby-corporate-lawyer', 'raw:bobby-weekend-golfer', 'raw:bobby-family-man'],
        ['raw:ilan-brain-doc', 'raw:ilan-red-eye-pro', 'raw:ilan-future-pilot']]

def icons(sheet, grid):
    a = np.array(Image.open(os.path.join(RAW, sheet)).convert('RGBA'))
    H, W = a.shape[:2]; rows, cols = len(grid), len(grid[0]); ch, cw = H / rows, W / cols
    ink = a[..., 3] > 24
    lab, n = ndi.label(ink, structure=np.ones((3, 3)))
    objs = ndi.find_objects(lab)
    cells = {}
    for k, sl in enumerate(objs, 1):
        if sl is None: continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        area = int((lab[sl] == k).sum())
        if area < 30: continue
        cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
        r, c = min(rows - 1, int(cy / ch)), min(cols - 1, int(cx / cw))
        cells.setdefault((r, c), []).append((k, y0, y1, x0, x1, area))
    out = {}
    for (r, c), parts in cells.items():
        name = grid[r][c]
        if not name: continue
        # the painted name is the low band of small, short pieces under the icon: everything whose top is below 78% of the cell and is under 13% of a cell tall
        top = r * ch
        keep = [p for p in parts if not ((p[1] - top) > .74 * ch and (p[2] - p[1]) < .16 * ch)]
        m = np.isin(lab, [p[0] for p in keep])
        # a letter of the name that touches the icon joins its piece: nothing below the top of the name's band is kept
        drop = [p for p in parts if p not in keep]
        if drop:
            band = min(p[1] for p in drop) - 1
            m[band:, :] = False
        ys, xs = np.nonzero(m)
        piece = a.copy(); piece[~m, 3] = 0
        im = Image.fromarray(piece).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
        out[name] = im
    return out

def write(name, im):
    if name.startswith('raw:'):
        p = os.path.join(RAW, name[4:] + '.png'); im.save(p); print('wrote', os.path.relpath(p, ROOT), im.size); return
    im.save(os.path.join(SRC, 'vibe-' + name + '.png'))
    s = im.copy()
    if max(s.size) > MAXSIDE:
        k = MAXSIDE / max(s.size); s = s.resize((max(1, round(s.width * k)), max(1, round(s.height * k))), Image.LANCZOS)
    f = Image.new('RGBA', (s.width + 8, s.height + 8), (0, 0, 0, 0)); f.paste(s, (4, 4))
    f.save(os.path.join(OUT, name + '.webp'), 'WEBP', quality=92, method=6)
    print('wrote', 'art/ui/vibes/' + name + '.webp', f.size)

if __name__ == '__main__':
    got = icons('sheet-1205-family.png', FAMILY); got.update(icons('sheet-1205-dogs-bobby-ilan.png', DOGS))
    want = [x for g in (FAMILY, DOGS) for row in g for x in row if x]
    miss = [x for x in want if x not in got]
    if miss: raise SystemExit('cut_vibe_icons: no icon found for ' + ', '.join(miss))
    for k in want: write(k, got[k])
    sys.path.insert(0, os.path.join(ROOT, 'tools/sprite-bake'))
    import bake_item_sheet as B
    B.use_set('vibe'); B.sync_list()
