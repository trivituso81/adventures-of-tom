#!/usr/bin/env python3
"""enemyhud2: bake Tom's enemy HUD kit v2 (art/raw/ui-enemyhud/, enemy-hud-kit-v2.zip, its @2x files; it replaced v1, whose files are deleted) into
art/ui/enemyhud/. White layers are tinted with the manifest's colours and stacked in its order; each file keeps the kit's 8 px (1x) padding.
Pieces: plate (shadow 35%, body, inner line, trim, HP track), hp-fill (fill and its highlight, clipped by the game), pip-on / pip-off (a Composure pip),
heart (the weakness heart: heart, outline, crack), chip and chip-wide (shadow 35%, body, inner line, trim; the glyph is tinted by the game).
Run: python3 tools/enemyhud/bake_enemyhud.py"""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'art', 'raw', 'ui-enemyhud'); OUT = os.path.join(ROOT, 'art', 'ui', 'enemyhud')
os.makedirs(OUT, exist_ok=True)
def ld(n): return Image.open(os.path.join(SRC, n + '@2x.png')).convert('RGBA')
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def tint(n, col, op=1.0):
    m = ld(n); a = m.getchannel('A').point(lambda v: int(v * op)); im = Image.new('RGBA', m.size, rgb(col) + (0,)); im.putalpha(a); return im
def stack(ls):
    c = Image.new('RGBA', ls[0].size, (0, 0, 0, 0))
    for l in ls: c = Image.alpha_composite(c, l)
    return c
def save(im, name): im.save(os.path.join(OUT, name + '.webp'), 'WEBP', quality=92, method=6); print(name, im.size)
save(stack([tint('plate-shadow', '#000000', .35), tint('plate-body', '#F6EACE'), tint('plate-inner-line', '#ECDCB8'), tint('plate-trim', '#C99E52'), tint('hp-track', '#3A4260')]), 'plate')
save(stack([tint('hp-fill', '#5CB25C'), tint('hp-fill-highlight', '#AADCA0')]), 'hp-fill')
save(stack([tint('pip-body', '#DEAA46'), tint('pip-outline', '#966828'), tint('pip-highlight', '#FAE4A0')]), 'pip-on')
save(stack([tint('pip-body', '#E2D6BC'), tint('pip-outline', '#B09A74')]), 'pip-off')
save(stack([tint('icon-weak-heart', '#C43434'), tint('icon-weak-heart-outline', '#781C1C'), tint('icon-weak-heart-crack', '#F6EACE')]), 'heart')
for w in ('', '-wide'):
    save(stack([tint('chip' + w + '-shadow', '#000000', .35), tint('chip' + w + '-body', '#F6EACE'), tint('chip' + w + '-inner-line', '#ECDCB8'), tint('chip' + w + '-trim', '#C99E52')]), 'chip' + w)
