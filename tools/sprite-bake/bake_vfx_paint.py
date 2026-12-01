#!/usr/bin/env python3
"""vfxpaint2: bake the approved painted battle-effect pictures (Art Library group Battle effects) into art/vfx/ and data/vfx-paint.js.
Reads art/raw/props/prop-vfx-<name>-v<n>.png (the version the Art Library approved, read from data/art-prompts.json; vfxpaint3: every Battle effects entry), writes art/vfx/<name>.webp and the registry.
  sheet  : 8 frames, 4 columns by 2 rows of square cells, painted as light on flat black. Black becomes transparency by dividing each colour by its brightest
           channel (alpha = that channel), so the glow keeps its soft edge. Each cell is resized to CELL px.
  object : painted on flat magenta; keyed (also the dark magenta the generator leaves under it), despilled at the edge, trimmed to its box, longest side OBJ_MAX.
Run: python3 tools/sprite-bake/bake_vfx_paint.py   (rewrites everything it lists; commit art/vfx/ and data/vfx-paint.js)"""
import json, os, re, sys
import numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CELL, OBJ_MAX, V = 256, 640, 'vfxpaint3'
SHEETS = ['clobber-impact', 'drench-splash', 'sizzle-wave', 'razzle-arc', 'racket-rings', 'detonation-pops', 'composure-break', 'heal-cleanse', 'shield-ward',
          'timeline-chevrons', 'status-badges', 'hazard-mat', 'moon-glow', 'tsunami-water', 'spotlight-beams', 'pepper-flame', 'gym-pyro', 'porsche-light']
NORMAL = {'drench-splash', 'tsunami-water'}   # water is drawn as it is; every other sheet is light and glows (add)
OBJECTS = ['porsche-car', 'pod-doors', 'sky-controller', 'cake-cart', 'dumpling', 'easel', 'spotlight-rig', 'cushion-fort', 'blanket-castle', 'whoopee-cushion', 'dinner-table',
           'full-moon', 'iron-gates', 'pier-leviathan', 'ghost-pepper', 'amphora', 'driverless-suv', 'metro-train', 'dining-chair', 'jumbotron', 'news-chopper', 'gym-bleachers']
def approved():
    """name -> raw file stem of the version the Art Library approved (data/art-prompts.json, the entry's last version). An entry that is not approved stops the bake."""
    d = json.load(open(os.path.join(ROOT, 'data/art-prompts.json'))); E = d if isinstance(d, list) else d.get('entries', d)
    E = E if isinstance(E, dict) else {e.get('id'): e for e in E}; out = {}
    for name in SHEETS + OBJECTS:
        e = E.get('prop-vfx-' + name)
        if not e or e.get('status') != 'approved' or not e.get('versions'): print('NOT APPROVED', name); sys.exit(1)
        out[name] = os.path.splitext(os.path.basename(e['versions'][-1]['file']))[0]
    return out
def bake_sheet(im):
    w, h = im.size; cw, ch = w // 4, h // 2
    out = Image.new('RGBA', (CELL * 4, CELL * 2))
    for i in range(8):
        c = im.crop(((i % 4) * cw, (i // 4) * ch, (i % 4 + 1) * cw, (i // 4 + 1) * ch)).convert('RGB').resize((CELL, CELL), Image.LANCZOS)
        a = np.asarray(c).astype(np.float32); m = a.max(axis=2); m = np.where(m < 6, 0, m)   # a little noise in the black is not light
        al = m / 255.0; rgb = np.where(m[..., None] > 0, a * (255.0 / np.maximum(m, 1))[..., None], 0)
        rgba = np.dstack([np.clip(rgb, 0, 255), m]).astype(np.uint8)
        out.paste(Image.fromarray(rgba, 'RGBA'), ((i % 4) * CELL, (i // 4) * CELL))
    return out
def bake_object(im):
    """Key the flat magenta the generator paints around an object, and its darker magenta shadow, by hue: a pixel whose colour, divided by its brightest
    channel, is close to the measured background's is background. A magenta patch counts only when it touches the picture's edge, or when it is the background hue nearly all over
    (a gap between bars, the floor under a train), so painted magenta inside an object (the easel's portrait) stays.
    The edge colour is un-mixed from the background, then the object is trimmed and sized."""
    from scipy import ndimage
    a = np.asarray(im.convert('RGB')).astype(np.float32); h, w, _ = a.shape
    br = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    br = br[(np.minimum(br[:, 0], br[:, 2]) - br[:, 1]) > 40]; bg = np.median(br, axis=0)
    n = a / np.maximum(a.max(axis=2, keepdims=True), 1); bn = bg / bg.max()
    d = np.sqrt(((n - bn) ** 2).sum(axis=2)); dark = a.max(axis=2) < 40
    mag = np.where(dark, 0, np.clip(1 - (d - 0.10) / 0.14, 0, 1))
    lab, nl = ndimage.label(mag > 0.3); edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist()) - {0}
    keep = np.zeros(nl + 1, bool); dist = np.sqrt(((a - bg) ** 2).sum(axis=2))
    idx = np.arange(1, nl + 1)
    mean_m = ndimage.mean(mag, lab, idx); size = ndimage.sum(np.ones_like(dist), lab, idx)
    for i in idx:
        if i in edge or mean_m[i - 1] > 0.75 or size[i - 1] < 40: keep[i] = True
    region = ndimage.binary_dilation(keep[lab], iterations=2)
    al = np.where(region, 1 - mag, 1.0); al = ndimage.grey_erosion(al, size=(2, 2))
    k = np.clip(al, 0.05, 1)[..., None]; rgb = np.where(al[..., None] < 0.999, (a - (1 - k) * bg) / k, a)
    rgba = np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8)
    o = Image.fromarray(rgba, 'RGBA'); bb = o.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox(); o = o.crop(bb)
    f = OBJ_MAX / max(o.size); return o.resize((round(o.width * f), round(o.height * f)), Image.LANCZOS)
ONLY = sys.argv[1:]   # names to bake (all when none are given)
def main():
    reg = {}
    global OLD; OLD = json.loads(re.search(r'VFXPAINT_DATA=(\{.*\});', open(os.path.join(ROOT, 'data/vfx-paint.js')).read(), re.S).group(1)) if ONLY else {}
    os.makedirs(os.path.join(ROOT, 'art/vfx'), exist_ok=True)
    src = approved()
    for name in SHEETS + OBJECTS:
        if ONLY and name not in ONLY: reg[name] = OLD[name]; continue
        stem, kind = src[name], ('sheet' if name in SHEETS else 'object'); blend = 'normal' if (kind == 'object' or name in NORMAL) else 'add'
        p = os.path.join(ROOT, 'art/raw/props', stem + '.png')
        if not os.path.exists(p): print('MISSING', p); sys.exit(1)
        im = Image.open(p)
        o = bake_sheet(im) if kind == 'sheet' else bake_object(im)
        dst = os.path.join(ROOT, 'art/vfx', name + '.webp'); o.save(dst, 'WEBP', quality=88, method=6)
        reg[name] = {'src': 'art/vfx/%s.webp' % name, 'blend': blend}
        if kind == 'sheet': reg[name].update({'cols': 4, 'rows': 2, 'n': 8})
        else: reg[name].update({'w': o.width, 'h': o.height})
        print('%-16s %-6s %6.0f KB  %s' % (name, kind, os.path.getsize(dst) / 1024, o.size))
    js = "'use strict';\n// data/vfx-paint.js: written by tools/sprite-bake/bake_vfx_paint.py (vfxpaint3). Never edit by hand. The painted battle-effect pictures the engine draws (engine/vfx-paint.js).\nconst VFXPAINT_V='%s';\nconst VFXPAINT_DATA=%s;\n" % (V, json.dumps(reg, indent=1))
    open(os.path.join(ROOT, 'data/vfx-paint.js'), 'w').write(js)
main()
