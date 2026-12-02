#!/usr/bin/env python3
"""Bake one approved Art Library battle background (entry bghd-<file>) into the game at full HD size (bghd1).

Usage: python3 tools/sprite-bake/bake_battle_bg.py <file>      e.g. 29-grump-hollow
Reads  tools/sprite-bake/src/bghd-<file>.png  (copied there by tools/art-library/art_bake.py from the approved art/raw/battle picture)
Writes bgs/hd/<file>.webp at the generator's real size, 2816 x 1584 (data/battle-stage-zones.json "picture"), never shrunk: the Duo unfolded needs every pixel.
A picture that is not 16:9 is cropped from the middle to 16:9 first, so the ground line stays where it was painted.
A picture with a "lift" in the zone file is first cut from the top by that share of its height (its floor started too low).
A smaller picture (a WAN fallback is 1024 wide) is enlarged to that size so every backdrop has one size; the note says so.
The game reads bgs/hd once card c-bghd-install switches it over (claude/battle-background-spec.md section 7).
The tag check then demands BG_V in engine/battle-draw.js moves; art_bake.py runs bump_tags.py, which does that.
"""
import json, os, re, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
Z = json.load(open(os.path.join(ROOT, 'data', 'battle-stage-zones.json')))
W, H = Z['picture']['w'], Z['picture']['h']


def bake(name, src=None, dst=None):
    if not re.fullmatch(r'[0-9a-z-]+', name): raise SystemExit(f'odd name {name!r}')
    src = src or os.path.join(ROOT, 'tools', 'sprite-bake', 'src', f'bghd-{name}.png')
    dst = dst or os.path.join(ROOT, 'bgs', 'hd', f'{name}.webp')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(src).convert('RGB')
    w, h = im.size
    lift = float((Z.get('lift') or {}).get(name, 0))   # a picture whose floor starts too low: cut the top off, keep 16:9 (zone file "lift")
    if lift:
        ch = round(h * (1 - lift)); cw = min(w, round(ch * W / H)); x0 = (w - cw) // 2
        im = im.crop((x0, h - ch, x0 + cw, h)); w, h = im.size
    if w * H > h * W:   # too wide: crop the sides
        cw = round(h * W / H); im = im.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h))
    elif w * H < h * W:   # too tall: crop top and bottom
        ch = round(w * H / W); im = im.crop((0, (h - ch) // 2, w, (h - ch) // 2 + ch))
    note = f' (lift {lift}: cut from the top, then enlarged from {im.size[0]} wide)' if lift else ('' if im.size[0] >= W else f' (enlarged from {im.size[0]} wide: a smaller picture than the generator\'s 2k)')
    if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=90, method=6)
    print(f'bake_battle_bg: {src} ({w}x{h}) -> {dst} ({W}x{H}){note}')
    return dst


if __name__ == '__main__':
    if len(sys.argv) != 2: raise SystemExit(__doc__)
    bake(sys.argv[1])
