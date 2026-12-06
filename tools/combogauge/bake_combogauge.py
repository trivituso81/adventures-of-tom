#!/usr/bin/env python3
"""combogauge1: bake Tom's Double Team gauge kit (art/raw/ui-combogauge/, combo-gauge-kit.zip) into art/ui/combogauge/.
Layers are the kit's @2x pictures as lossless WebP (track 1120 x 100, emblems 105 x 105; the game scales them, see manifest.json for every number).
Effects are the kit's effects-only animations (animations/fx): the VP9 alpha WebM files are copied as they are (1280 x 300 @2x, 30 fps), and each
6-column sprite sheet (the @1x one, 640 x 150 a frame, kept small on purpose: the @2x sheet decodes to 92 MB) becomes a WebP with alpha for browsers that
cannot play a transparent WebM (iPhone Safari). Run: python3 tools/combogauge/bake_combogauge.py"""
import json, os, shutil
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'art', 'raw', 'ui-combogauge'); OUT = os.path.join(ROOT, 'art', 'ui', 'combogauge')
M = json.load(open(os.path.join(SRC, 'manifest.json')))
os.makedirs(OUT, exist_ok=True)
for n in ('track-empty', 'track-frame', 'fill-normal', 'fill-aurora', 'emblem-pair-locked', 'emblem-pair-unlocked', 'emblem-star-locked', 'emblem-star-unlocked'):
    im = Image.open(os.path.join(SRC, 'layers', n + '@2x.png')).convert('RGBA')
    im.save(os.path.join(OUT, n + '.webp'), 'WEBP', lossless=True, method=6); print(n, im.size)
for n, a in M['animations'].items():
    shutil.copy(os.path.join(SRC, 'fx', n + '@2x.webm'), os.path.join(OUT, n + '.webm'))
    sh = Image.open(os.path.join(SRC, 'fx', n + '-sheet@1x.png')).convert('RGBA')
    cols = 6; rows = -(-a['frames'] // cols)
    assert sh.size == (cols * 640, rows * 150), (n, sh.size, rows)
    sh.save(os.path.join(OUT, n + '-sheet.webp'), 'WEBP', quality=88, alpha_quality=92, method=6); print(n, sh.size, a['frames'], 'frames')
