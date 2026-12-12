#!/usr/bin/env python3
"""tools/clip-bake/mpm_dabs.py (mpmkf5, card c-mpmkf5, 2026-12-11): the easel with 1 to 4 bold paint dabs on its canvas, so each dab STAYS and they pile up (Tom 12-11 11:09).
Free: the dabs are drawn with PIL on a copy of Tom's blank easel cut-out (mpm-prop-easel-cut.png), no image model, no spend. Bakes grace/mpm_d1 .. grace/mpm_d4 with bake_stage.py.
Run: python3 -I tools/clip-bake/mpm_dabs.py"""
import os, random, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
BR = os.path.join(ROOT, 'art/raw/keyframes/grace-craft-artist/bridges'); OUT = os.path.join(ROOT, 'art/raw/stage')
CANVAS = (222, 420, 491, 747)   # the canvas block of the easel cut-out (from mpm_bake.easel_done)
DABS = [((0.30, 0.28), (255, 20, 130)), ((0.68, 0.40), (0, 200, 190)), ((0.34, 0.66), (255, 190, 0)), ((0.70, 0.78), (150, 60, 235))]   # bright pink, teal, gold, lilac
def blob(img, cx, cy, rad, col, seed):
    rnd = random.Random(seed); S = 4; L = Image.new('RGBA', (img.width * S, img.height * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(9):   # a lumpy opaque splotch: overlapping ellipses plus one streak
        a = rnd.uniform(0, 6.28); r = rnd.uniform(.25, .6) * rad; ex = cx + math.cos(a) * rad * .45; ey = cy + math.sin(a) * rad * .45
        d.ellipse(((ex - r) * S, (ey - r * .8) * S, (ex + r) * S, (ey + r * .8) * S), fill=col + (255,))
    d.ellipse(((cx - rad * .7) * S, (cy - rad * .6) * S, (cx + rad * .7) * S, (cy + rad * .6) * S), fill=col + (255,))
    d.line(((cx - rad * .9) * S, (cy + rad * .5) * S, (cx + rad * 1.1) * S, (cy - rad * .45) * S), fill=col + (255,), width=int(rad * .5 * S))
    hi = tuple(min(255, c + 70) for c in col); d.ellipse(((cx - rad * .35) * S, (cy - rad * .45) * S, (cx - rad * .05) * S, (cy - rad * .25) * S), fill=hi + (255,))   # wet shine
    L = L.resize(img.size, Image.LANCZOS); img.alpha_composite(L)
def main():
    e = Image.open(f'{BR}/mpm-prop-easel-cut.png').convert('RGBA'); x0, y0, x1, y1 = CANVAS; w, h = x1 - x0, y1 - y0
    for n in range(1, 5):
        im = e.copy()
        for k in range(n):
            (fx, fy), col = DABS[k]; blob(im, x0 + fx * w, y0 + fy * h, 60, col, 11 + k)
        # keep the dabs on the canvas only: restore the easel outside the canvas box
        mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).rectangle((x0, y0, x1, y1), fill=255)
        out = e.copy(); out.paste(im, (0, 0), mask)
        p = os.path.join(ROOT, 'art/raw/keyframes/grace-craft-artist', f'mpm-prop-easel-d{n}.png'); out.save(p)
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), p, f'grace/mpm_d{n}', '--kind', 'prop', '--bg', 'alpha', '--px', '512', '--tag', 'mpmkf5'], check=True, cwd=ROOT)
main()
