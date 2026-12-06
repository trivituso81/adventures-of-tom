#!/usr/bin/env python3
"""enemyhud1: bake Tom's enemy HUD kit (art/raw/ui-enemyhud/, enemy-hud-kit.zip, its @2x files) into art/ui/enemyhud/. White layers are tinted with the
manifest's hex values and opacities and stacked in its order; every file keeps the kit's 8 px (1x) transparent padding, so the game places each one 8 px up and
left of its design position. Pieces: plate-base (shadow, body 94%, highlight 13%, HP track), plate-fill (fill and its highlight, cropped by the game to the HP
share), plate-border, seg-on / seg-off (a Composure segment, filled gold or depleted navy), chip-<tint> (shadow, body, highlight 13%, border) for the effect
kit's block colours and navy, heart (the ready-coloured weakness heart). Run: python3 tools/enemyhud/bake_enemyhud.py"""
import json, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'art', 'raw', 'ui-enemyhud'); OUT = os.path.join(ROOT, 'art', 'ui', 'enemyhud')
M = json.load(open(os.path.join(SRC, 'manifest.json')))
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
save(stack([tint('plate-shadow', '#000000'), tint('plate-body', '#1F2A4A', .94), tint('plate-highlight', '#FFFFFF', .13), tint('plate-hp-track', '#0E1428')]), 'plate-base')
save(stack([tint('plate-hp-fill', '#54B252'), tint('plate-hp-fill-highlight', '#AAE196')]), 'plate-fill')
save(tint('plate-border', '#D9A93F'), 'plate-border')
C = M['plate']['composure']
save(stack([tint('composure-segment-shadow', '#000000'), tint('composure-segment-body', C['filled'][0][1]), tint('composure-segment-highlight', C['filled'][1][1])]), 'seg-on')
save(stack([tint('composure-segment-shadow', '#000000'), tint('composure-segment-body', C['depleted'][0][1]), tint('composure-segment-outline', C['depleted'][1][1])]), 'seg-off')
# chip body colours: the ability effect kit's block colours (Tom: "Razzle gold, Racket purple, Sizzle orange, Drench blue, Clobber red"), navy for statuses and +N
CHIPS = {'razzle': '#C9A23A', 'racket': '#8A4FC4', 'sizzle': '#D9772B', 'drench': '#2F7FC1', 'clobber': '#B8322A', 'navy': M['chip']['body_tints']['status']}
for k, col in CHIPS.items():
    save(stack([tint('chip-shadow', '#000000'), tint('chip-body', col), tint('chip-highlight', '#FFFFFF', .13), tint('chip-border', '#D9A93F')]), 'chip-' + k)
save(ld('icon-weakness-heart-colored'), 'heart')
