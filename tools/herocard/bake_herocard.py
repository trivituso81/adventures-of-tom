#!/usr/bin/env python3
"""herocards1: bake Tom's hero card kit (art/raw/ui-herocard/, hero-card-kit.zip) into the pieces the battle's party cards draw (art/ui/herocard/):
plate-normal / plate-selected (shadow or glow, trim, body gradient, shade, highlight, bevel, HP track and outline, all tinted by the manifest),
ring-normal / ring-selected (the portrait ring and its outline, drawn over the face), hp-fill (clipped by the game to the HP share) and
portrait-mask (the face's circle). Run: python3 tools/herocard/bake_herocard.py"""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
L = os.path.join(ROOT, 'art', 'raw', 'ui-herocard', 'layers'); OUT = os.path.join(ROOT, 'art', 'ui', 'herocard')
os.makedirs(OUT, exist_ok=True)

def ld(n): return Image.open(os.path.join(L, n + '@2x.png')).convert('RGBA')
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def tint(n, col, op=1.0):
    m = ld(n); a = m.getchannel('A').point(lambda v: int(v * op)); im = Image.new('RGBA', m.size, rgb(col) + (0,)); im.putalpha(a); return im
def grad(n, top, bot):
    m = ld(n); a = m.getchannel('A'); bb = a.getbbox(); W, H = m.size
    g = Image.new('RGBA', m.size); t, b = rgb(top), rgb(bot); px = g.load()
    for y in range(H):
        q = min(1, max(0, (y - bb[1]) / max(1, bb[3] - bb[1]))); c = tuple(int(t[i] + (b[i] - t[i]) * q) for i in range(3))
        for x in range(W): px[x, y] = c + (0,)
    g.putalpha(a); return g
def stack(ls):
    c = Image.new('RGBA', ls[0].size, (0, 0, 0, 0))
    for l in ls: c = Image.alpha_composite(c, l)
    return c
def save(im, name): im.save(os.path.join(OUT, name + '.webp'), 'WEBP', quality=92, method=6); print(name, im.size)

for sel in (False, True):
    ls = [tint('glow-selected', '#FFD86A', .85)] if sel else [tint('shadow', '#000000', .35)]
    ls += [tint('trim', '#D6A23A' if sel else '#A8875A'), grad('body', '#FFF7DA', '#F6E0A4') if sel else grad('body', '#F8EED6', '#ECDCB6'),
           tint('shade', '#B8975F', .25), tint('highlight', '#FFF7E2', .9), tint('bevel', '#CDB487', .6), tint('hp-track', '#383A5A'), tint('hp-outline', '#252040')]
    if sel: ls.insert(1, tint('shadow', '#000000', .35))
    save(stack(ls), 'plate-' + ('selected' if sel else 'normal'))
    save(stack([tint('portrait-ring', '#DDAE57' if sel else '#C98A4B'), tint('portrait-ring-outline', '#4E2C14')]), 'ring-' + ('selected' if sel else 'normal'))
save(tint('hp-fill', '#6FAE62'), 'hp-fill')
save(tint('portrait-mask', '#FFFFFF'), 'portrait-mask')
