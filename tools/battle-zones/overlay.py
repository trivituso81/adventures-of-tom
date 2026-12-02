#!/usr/bin/env python3
"""Draw the battle stage zones (data/battle-stage-zones.json) over a battle background, for checking a picture by eye (bghd1).

Usage: python3 tools/battle-zones/overlay.py <picture> [out.png]
       python3 tools/battle-zones/overlay.py --blank [out.png]      the zones alone, on grey (claude/battle-background-spec.md)
Lines: the ground line (gold), the box every foot lands in (green), the strips the narrowest Duo cuts off (red tint),
the top band of buttons and the bottom band of cards (blue tint), and the monster and family sides (thin white lines).
A picture passes by eye when the gold line sits on the place where the ground meets the backdrop, and everything inside the
green box is open ground.
"""
import json, os, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
Z = json.load(open(os.path.join(ROOT, 'data', 'battle-stage-zones.json')))


def overlay(im):
    W, H = Z['picture']['w'], Z['picture']['h']
    im = im.convert('RGB').resize((W, H), Image.LANCZOS)
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    zn = Z['zones']; X = lambda f: round(f * W); Y = lambda f: round(f * H)
    for a, b in ((0, zn['duo_safe']['x'][0]), (zn['duo_safe']['x'][1], 1)): d.rectangle((X(a), 0, X(b), H), fill=(220, 40, 40, 60))
    d.rectangle((0, 0, W, Y(zn['top_quiet']['y'][1])), fill=(40, 90, 220, 70))
    d.rectangle((0, Y(zn['bottom_ui']['y'][0]), W, H), fill=(40, 90, 220, 70))
    f = zn['feet']; d.rectangle((X(f['x'][0]), Y(f['y'][0]), X(f['x'][1]), Y(f['y'][1])), outline=(60, 220, 90, 255), width=6)
    for k in ('foe_side', 'family_side'):
        for v in zn[k]['x']: d.line((X(v), Y(zn['bodies']['y'][0]), X(v), Y(zn['bodies']['y'][1])), fill=(255, 255, 255, 160), width=3)
    d.line((0, Y(Z['ground_line']), W, Y(Z['ground_line'])), fill=(255, 200, 40, 255), width=8)
    return Image.alpha_composite(im.convert('RGBA'), o).convert('RGB')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: raise SystemExit(__doc__)
    src = Image.new('RGB', (Z['picture']['w'], Z['picture']['h']), (120, 120, 120)) if a[0] == '--blank' else Image.open(a[0])
    out = a[1] if len(a) > 1 else '/tmp/zones.png'
    overlay(src).save(out); print('overlay:', out)
