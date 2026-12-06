#!/usr/bin/env python3
"""turnbar1: bake Tom's turn bar kit (art/raw/ui-turnbar/, turn-bar-kit.zip) into art/ui/turnbar/: the control chip (timer, speed, Win now, Exit),
the Round chip and the chevron of the move-preview trail. The kit's ready-made coloured pieces are used as they are, from the 4x files scaled to 2x.
Run: python3 tools/turnbar/bake_turnbar.py"""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'art', 'raw', 'ui-turnbar'); OUT = os.path.join(ROOT, 'art', 'ui', 'turnbar')
os.makedirs(OUT, exist_ok=True)
for d, name in (('control-chip', 'chip'), ('round-chip', 'round'), ('turn-chevron', 'chevron')):
    im = Image.open(os.path.join(SRC, d, d + '-colored@4x.png')).convert('RGBA')
    im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.webp'), 'WEBP', quality=92, method=6)
    print(name, im.size)
