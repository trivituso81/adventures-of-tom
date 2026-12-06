#!/usr/bin/env python3
"""radialmenu4: bake Tom's v3 battle UI cutouts (art/raw/ui-radial-v3/, traced from his mockup gen-15, manifest.json) into the pictures the radial menu draws
(art/ui/radial3/). The cutouts are white masks and alpha-only shading; this tints each mask with the manifest's palette and stacks them in the manifest's
layer order. Pieces whose colour changes per move (the icon well of a tile) are kept as masks and tinted by the game (CSS mask-image).
Run: python3 tools/radial/bake_v3.py   (1x sources: the mockup's pixel scale, about 2.9 times the size drawn on the Duo)."""
import json, os
from PIL import Image, ImageChops
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'art', 'raw', 'ui-radial-v3')
OUT = os.path.join(ROOT, 'art', 'ui', 'radial3')
M = json.load(open(os.path.join(SRC, 'manifest.json')))
P = M['palette']

def ld(rel):
    return Image.open(os.path.join(SRC, rel + '@1x.png')).convert('RGBA')

def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def tint(rel, color, alpha=1.0):
    """A white mask filled with one colour (its alpha kept, times alpha)."""
    im = ld(rel); a = im.getchannel('A')
    if alpha != 1.0: a = a.point(lambda v: int(v * alpha))
    out = Image.new('RGBA', im.size, hexrgb(color) + (0,)); out.putalpha(a); return out

def shade(rel, rgb):
    """An alpha-only shading layer (highlight white, shade and shadows black)."""
    im = ld(rel); out = Image.new('RGBA', im.size, rgb + (0,)); out.putalpha(im.getchannel('A')); return out

def stack(layers, size):
    c = Image.new('RGBA', size, (0, 0, 0, 0))
    for l in layers: c = Image.alpha_composite(c, l)
    return c

W, B = (255, 255, 255), (0, 0, 0)

def save(im, name, crop=None):
    if crop: im = im.crop(crop)
    os.makedirs(os.path.dirname(os.path.join(OUT, name)), exist_ok=True)
    im.save(os.path.join(OUT, name + '.webp'), 'WEBP', quality=92, method=6)
    return im.size

def mask(rel, name):
    """A mask the game tints itself: white with the cutout's alpha."""
    return save(shade(rel, W), name)

def main():
    T = 'ability-tile/'; ts = tuple(M['tile']['canvas_1x'])
    st = M['states']
    # tile frames per state, without the icon well (the game tints and stacks the well, then the bevel on top: tile-top)
    def base(state):
        s = st[state]; L = [shade(T + 'tile-drop-shadow', B)]
        # radialfix3 (Tom: "I want to remove the halo around the reserve card flex card"): no glow in the Basic's frame; the glow is its own piece (tile-glow), used on Overpep tiles
        trim = P[s['tile-trim']] if s['tile-trim'] in P else s['tile-trim']
        body = s.get('tile-body', 'cream_body'); body = P[body] if body in P else body
        cost = P[s['tile-cost']] if s['tile-cost'] in P else s['tile-cost']
        L += [tint(T + 'tile-trim', trim), tint(T + 'tile-body', body), tint(T + 'tile-cost', cost)]
        return stack(L, ts)
    out = {}
    out['tile-normal'] = save(base('normal'), 'tile-normal')
    out['tile-basic'] = save(base('basic_attack'), 'tile-basic')
    out['tile-disabled'] = save(base('disabled'), 'tile-disabled')
    out['tile-glow'] = save(stack([tint(T + 'tile-basic-glow', P['basic_trim_gold'])] * 2, ts), 'tile-glow')
    out['tile-top'] = save(stack([shade(T + 'tile-highlight', W), shade(T + 'tile-shade', B)], ts), 'tile-top')
    for k in ('tile-icon-slot', 'tile-icon-split-a', 'tile-icon-split-b'):
        out[k] = mask(T + k, k.replace('tile-icon-', 'well-'))
    out['well-divider'] = save(tint(T + 'tile-icon-split-divider', P['gold']), 'well-divider')
    # the Vibe header: everything but the words, stars and emblem, which the game draws
    H = 'vibe-header/'; hs = tuple(M['header']['canvas_1x'])
    gold = P['gold_strip']
    def darker(h, f):
        r, g, b = hexrgb(h); return '#%02x%02x%02x' % (int(r * f), int(g * f), int(b * f))
    hdr = stack([shade(H + 'header-drop-shadow', B), tint(H + 'rank-strip-trim', darker(gold, .72)), tint(H + 'rank-strip', gold),
                 shade(H + 'strip-highlight', W), shade(H + 'strip-shade', B),
                 tint(H + 'plate-trim', P['peach_trim']), tint(H + 'plate-fill', P['navy']), shade(H + 'plate-highlight', W), shade(H + 'plate-shade', B),
                 tint(H + 'badge-outline', P['navy']), tint(H + 'badge-fill', P['emblem_peach']), shade(H + 'badge-highlight', W), shade(H + 'badge-shade', B)], hs)
    out['header'] = save(hdr, 'header')
    # radialmenu5: the turn nameplate of the first menu (Tom's mockup): the same plate and badge with no Rank strip
    turn = stack([shade(H + 'header-drop-shadow', B),
                  tint(H + 'plate-trim', P['cream_body']), tint(H + 'plate-fill', P['navy']), shade(H + 'plate-highlight', W), shade(H + 'plate-shade', B),
                  tint(H + 'badge-outline', P['navy']), tint(H + 'badge-fill', P['cream_body']), shade(H + 'badge-highlight', W), shade(H + 'badge-shade', B)], hs)
    # the drop shadow under the missing strip is cleared: keep shadow only near the plate and badge
    sil = Image.alpha_composite(ld(H + 'plate-silhouette'), ld(H + 'badge-silhouette')).getchannel('A')
    from PIL import ImageFilter
    near = sil.filter(ImageFilter.MaxFilter(15))
    r, g, b_, a = turn.split(); a = ImageChops.multiply(a, near); turn = Image.merge('RGBA', (r, g, b_, a))
    out['header-turn'] = save(turn, 'header-turn')
    # radialfix2 (Tom: "Remove the square backing card"): the Vibe header's plate with no badge; the sticker emblem is the badge itself
    plate = stack([shade(H + 'header-drop-shadow', B), tint(H + 'plate-trim', P['cream_body']), tint(H + 'plate-fill', P['navy']), shade(H + 'plate-highlight', W), shade(H + 'plate-shade', B)], hs)
    near2 = ld(H + 'plate-silhouette').getchannel('A').filter(ImageFilter.MaxFilter(15))
    r, g, b_, a = plate.split(); plate = Image.merge('RGBA', (r, g, b_, ImageChops.multiply(a, near2)))
    out['plate'] = save(plate, 'plate')
    # radialfix1: the Rank strip on its own (Tom: 5 star slots), so it can run longer than the plate when a Rank title needs the room (drawn as a 3-slice)
    strip = stack([tint(H + 'rank-strip-trim', darker(gold, .72)), tint(H + 'rank-strip', gold), shade(H + 'strip-highlight', W), shade(H + 'strip-shade', B)], hs)
    out['strip'] = save(strip, 'strip', ld(H + 'rank-strip').getbbox())
    out['star-on'] = save(tint('stars/star-solid', P['navy']), 'star-on')
    out['star-off'] = save(tint('stars/star-outline', P['navy'], .7), 'star-off')
    # Back and Overpep chips (one shared canvas in the cutouts; each saved cropped to its own box)
    C = 'controls/'; cs = tuple(M['controls']['canvas_1x'])
    trimc = P['peach_trim']   # radialfix2: one navy-and-peach style for both chips (was a muted peach)
    back = stack([shade(C + 'back-drop-shadow', B), tint(C + 'back-chip-trim', trimc), tint(C + 'back-chip-fill', P['navy']), shade(C + 'back-chip-highlight', W), shade(C + 'back-chip-shade', B)], cs)
    ovp = stack([shade(C + 'overpep-drop-shadow', B), tint(C + 'overpep-chip-trim', trimc), tint(C + 'overpep-chip-fill', P['navy']), shade(C + 'overpep-chip-highlight', W), shade(C + 'overpep-chip-shade', B)], cs)
    bb = ld(C + 'back-drop-shadow').getbbox(); ob = ld(C + 'overpep-drop-shadow').getbbox()
    ovc = ovp.crop(ob); out['overpep'] = save(ovc, 'chip-overpep')
    # radialfix2 (Tom: "Back and Overpep chips should match ... the same height"): the Back chip is the Overpep chip's two ends joined, so it has the same height,
    # slant, trim and bevel; it is as wide as the kit's Back chip
    # (a join of the Overpep chip's two ends steps, because the chip is slanted, so the kit's Back chip is stretched to the Overpep chip's height instead)
    bk = back.crop(bb); bk = bk.resize((bk.width, ovc.height), Image.LANCZOS)
    out['back'] = save(bk, 'chip-back')
    out['_boxes'] = {'back': bb, 'overpep': ob}
    # the beaded brackets (bow away from the tiles; the game flips them for the other side)
    A = 'ability-bracket/'
    for k in ('long', 'short'):
        base_ = ld(A + 'bracket-' + k); sz = base_.size
        im = stack([tint(A + 'bracket-' + k, P['bracket_gold']), shade(A + 'bracket-' + k + '-highlight', W), shade(A + 'bracket-' + k + '-shade', B)], sz)
        bx = base_.getbbox(); out['bracket-' + k] = save(im, 'bracket-' + k, bx); out['_boxes']['bracket-' + k] = bx
    print(json.dumps(out))


# ---------------- radialmenu5: Tom's icons (ui-icons-v2: white glyphs on transparent, tinted here with his suggested cream) ----------------
def icons():
    """art/raw/ui-radial-v3/icons/icon-<name>@2x.png (128 px) tinted #F3E6C8 into art/ui/radial3/ic-<name>.webp."""
    IM = json.load(open(os.path.join(SRC, 'icons', 'manifest.json')))
    out = {}
    for name, d in IM['icons'].items():
        im = Image.open(os.path.join(SRC, 'icons', 'icon-' + name + '@2x.png')).convert('RGBA')
        c = Image.new('RGBA', im.size, hexrgb(d.get('suggested_glyph_tint', '#F3E6C8')) + (0,)); c.putalpha(im.getchannel('A'))
        out[name] = save(c, 'ic-' + name)
    return out


# ---------------- turnhalo1: Tom's gold halo for the member whose turn it is ----------------
def turn_halo():
    """art/raw/ui-radial-v3/turn-halo.png: its soft outer edge has red and yellow fringe pixels; they are recoloured to the glow's gold (alpha kept),
    then the picture is trimmed to its glow and saved 640 px wide as art/ui/radial3/turn-halo.webp. The game draws it on the floor (b3Draw)."""
    import numpy as np
    a = np.asarray(Image.open(os.path.join(SRC, 'turn-halo.png')).convert('RGBA')).astype(float)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    gold = np.array([243., 193., 115.])
    fringe = ((g < r * .62) | (b > g + 10) | (al < 60)) & (al < 230)
    a[fringe, :3] = gold
    a[al < 6, 3] = 0
    im = Image.fromarray(a.astype(np.uint8), 'RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox())
    im = im.resize((640, round(im.height * 640 / im.width)), Image.LANCZOS)
    return save(im, 'turn-halo')


# ---------------- radialmenu6: Tom's sticker Vibe emblems for the Abilities menu headers ----------------
def emblems():
    """art/raw/ui-radial-v3/emblems/ (his zip's 2x files): a body (tint #F3E6C8) and a detail layer (tint #1F2A4A) per emblem, stacked into
    art/ui/radial3/emblem/<vibe id>.webp by vibe-ids.json; an emblem whose Vibe is not in the game yet (null) is not baked. Writes data/vibe-emblems.js."""
    D = os.path.join(SRC, 'emblems'); EM = json.load(open(os.path.join(D, 'manifest.json'))); IDS = json.load(open(os.path.join(D, 'vibe-ids.json')))['map']
    tints = {l['suffix']: hexrgb(l['tint']) for l in EM['layers']}; done = []
    for e in EM['emblems']:
        vid = IDS.get(e['name'])
        if not vid: continue
        # radialfix2 (Tom: "the emblem body is peach and the thick outline is navy ... the navy outline is the outer edge"): the body is tinted the badge's peach,
        # the detail navy, and the body's cream sticker ring outside the navy outline is cut away (the body is kept only inside the outline's outer edge).
        import numpy as np
        from scipy import ndimage
        body = Image.open(os.path.join(D, 'vibe-%02d-%s-body.png' % (e['id'], e['name']))).convert('RGBA')
        det = Image.open(os.path.join(D, 'vibe-%02d-%s-detail.png' % (e['id'], e['name']))).convert('RGBA')
        dm = np.asarray(det.getchannel('A')) > 100
        inside = ndimage.binary_fill_holes(ndimage.binary_closing(dm, iterations=2))
        keep = inside.astype(np.float32)
        ba = (np.asarray(body.getchannel('A')).astype(np.float32) * keep).astype(np.uint8)
        bt = Image.new('RGBA', body.size, hexrgb(P['cream_body']) + (0,)); bt.putalpha(Image.fromarray(ba))   # radialfix3 (Tom): the tile's inside colour, not beige
        dt = Image.new('RGBA', det.size, hexrgb(P['navy']) + (0,)); dt.putalpha(det.getchannel('A'))
        c = Image.alpha_composite(bt, dt)
        save(c, 'emblem/' + vid); done.append(vid)
    done.sort()
    with open(os.path.join(ROOT, 'data', 'vibe-emblems.js'), 'w') as f:
        f.write("'use strict';\n// radialmenu6: the Vibes with one of Tom's sticker emblems (art/ui/radial3/emblem/<id>.webp), shown on the Abilities menu's Vibe headers\n"
                "// (engine/b3-radial.js b3rHead). Written by tools/radial/bake_v3.py; never edit by hand.\nconst VIBE_EMBLEMS=" + json.dumps(done) + ";\n")
    return len(done)


# ---------------- radialmenu7: Tom's ability effect icons (one per flavor, plus Heal, Buffs, Debuffs split out of Support) ----------------
def effects():
    """art/raw/ui-radial-v3/effects/effect-<name>-128.png tinted with the manifest's glyph cream into art/ui/radial3/fx-<name>.webp
    (fx-clobber, fx-sizzle, fx-drench, fx-razzle, fx-racket, fx-buffs, fx-debuffs, fx-heal). The well colours are the manifest's suggested_block_color,
    copied into B3R_FX in engine/b3-radial.js."""
    D = os.path.join(SRC, 'effects'); EM = json.load(open(os.path.join(D, 'manifest.json'))); tint = hexrgb(EM.get('glyph_tint', '#F3E6C8')); out = {}
    for e in EM['icons']:
        im = Image.open(os.path.join(D, e['name'] + '-128.png')).convert('RGBA')
        c = Image.new('RGBA', im.size, tint + (0,)); c.putalpha(im.getchannel('A'))
        out[e['name']] = (save(c, 'fx-' + e['name'].replace('effect-', '')), e['suggested_block_color'])
    return out


# ---------------- radialfix4: the small arc for the right side (between the inner column and the member), from Tom's rings-and-arcs picture ----------------
def side_arc():
    """art/raw/ui-radial-v3/rings-and-arcs.png: the far-right short arc, cut by its own outline (faint background alpha under 40 dropped) into
    art/ui/radial3/bracket-side.webp. Drawn flipped like the long bracket it replaces."""
    im = Image.open(os.path.join(SRC, 'rings-and-arcs.png')).convert('RGBA').crop((1550, 60, 1900, 640))
    a = im.getchannel('A').point(lambda v: 0 if v < 40 else v); im.putalpha(a)
    im = im.crop(a.getbbox()); im = im.resize((round(im.width * 420 / im.height), 420), Image.LANCZOS)
    return save(im, 'bracket-side')

if __name__ == '__main__':
    main(); print(json.dumps(icons())); print(turn_halo()); print('emblems', emblems()); print(json.dumps(effects())); print(side_arc())
