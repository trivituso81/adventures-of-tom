#!/usr/bin/env python3
"""Draws the Script Studio icon (tools/script-studio/public/icon-scriptstudio-180.png and -32.png): a script page with a speech bubble, in the admin icons' flat style.
python3 tools/make_scriptstudio_icon.py   (needs Pillow)"""
import os
from PIL import Image, ImageDraw
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'tools', 'script-studio', 'public')
BG = Image.open(os.path.join(ROOT, 'icon-admin-180.png')).convert('RGB').getpixel((4, 4))
PAGE, INK, BUBBLE, BUBBLE_INK = (244, 236, 255), (150, 128, 200), (255, 211, 77), (60, 48, 20)
S = 4; N = 180 * S
im = Image.new('RGB', (N, N), BG); d = ImageDraw.Draw(im)
d.rounded_rectangle((40 * S, 22 * S, 132 * S, 150 * S), radius=10 * S, fill=PAGE)
d.polygon([(132 * S, 22 * S), (132 * S, 46 * S), (108 * S, 22 * S)], fill=(205, 190, 235))   # folded corner
for y, r in ((60, 110), (78, 118), (96, 100), (114, 112)):
    d.rounded_rectangle((54 * S, y * S - 3 * S, r * S, y * S + 3 * S), radius=3 * S, fill=INK)
d.rounded_rectangle((84 * S, 96 * S, 160 * S, 144 * S), radius=14 * S, fill=BUBBLE)   # speech bubble, bottom right
d.polygon([(100 * S, 140 * S), (98 * S, 160 * S), (118 * S, 142 * S)], fill=BUBBLE)
for x in (104, 122, 140): d.ellipse(((x - 5) * S, 116 * S, (x + 5) * S, 126 * S), fill=BUBBLE_INK)
os.makedirs(OUT, exist_ok=True)
for n in (180, 32): im.resize((n, n), Image.LANCZOS).save(os.path.join(OUT, 'icon-scriptstudio-%d.png' % n), optimize=True)
print('wrote icon-scriptstudio-180.png and -32.png')
