#!/usr/bin/env python3
"""make_bust.py (capbanner1, 2026-12-02): the bust of a family member for the Capstone banner (engine/b3-stage.js b3gCapBanner).

  python3 -I tools/clip-bake/make_bust.py [id ...]      (no ids: every id in CUT)

Cuts the approved Hero picture (art-factory/refs/<id>.png, flat magenta) from the top of the hair down to the waist (CUT is that share of the
figure's height), turns it to face the banner's words, writes /tmp/bust/<id>-bust.png and bakes it with bake_stage.py as the stage picture
<id>/bust (art/stage/<id>-bust.webp, data/stage/<id>-bust.js; the source is copied to art/raw/stage/). Free: no picture is generated.
A new family member: add their id and waist share to CUT, run this, add the data/stage/<id>-bust.js script tag to index.html, and look at
/tmp/bust/sheet.png. Rose's Capstones use their own cut-ins (rose/proud), so she has no bust here."""
import os, subprocess, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CUT = {'tom': .56, 'grace': .55, 'amy': .54, 'boppy': .57, 'deedee': .54, 'justin': .55, 'olivia': .53, 'tnb': .55, 'nara': .62}
TAG = 'capbanner1'


def bust(n):
    im = Image.open(os.path.join(ROOT, 'art-factory/refs/%s.png' % n)).convert('RGB'); a = np.asarray(im).astype(int)
    bg = np.median(np.concatenate([a[:20, :20].reshape(-1, 3), a[:20, -20:].reshape(-1, 3)]), 0)
    m = np.sqrt(((a - bg) ** 2).sum(2)) > 90
    ys, _ = np.where(m); top, bot = ys.min(), ys.max(); y1 = int(top + CUT[n] * (bot - top))
    bx = np.where(m[top:y1].any(0))[0]; pad = 14
    c = im.crop((max(0, bx.min() - pad), max(0, top - pad), min(im.width, bx.max() + pad), y1)).transpose(Image.FLIP_LEFT_RIGHT)
    os.makedirs('/tmp/bust', exist_ok=True); p = '/tmp/bust/%s-bust.png' % n; c.save(p); return p, c


def main():
    ids = sys.argv[1:] or list(CUT)
    row = []
    for n in ids:
        p, c = bust(n); row.append(c)
        subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools/clip-bake/bake_stage.py'), p, n + '/bust', '--kind', 'prop', '--bg', 'magenta', '--px', '384', '--tag', TAG], check=True)
    H = 300; row = [r.resize((int(r.width * H / r.height), H)) for r in row]
    g = Image.new('RGB', (sum(r.width + 10 for r in row), H), (40, 40, 40)); x = 0
    for r in row: g.paste(r, (x, 0)); x += r.width + 10
    g.save('/tmp/bust/sheet.png'); print('contact sheet /tmp/bust/sheet.png')


if __name__ == '__main__':
    main()
