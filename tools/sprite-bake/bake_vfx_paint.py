#!/usr/bin/env python3
"""vfxpaint2: bake the approved painted battle-effect pictures (Art Library group Battle effects) into art/vfx/ and data/vfx-paint.js.
Reads art/raw/props/prop-vfx-<name>-v<n>.png (the version the Art Library approved: SRC below), writes art/vfx/<name>.webp and the registry.
  sheet  : 8 frames, 4 columns by 2 rows of square cells, painted as light on flat black. Black becomes transparency by dividing each colour by its brightest
           channel (alpha = that channel), so the glow keeps its soft edge. Each cell is resized to CELL px.
  object : painted on flat magenta; keyed (also the dark magenta the generator leaves under it), despilled at the edge, trimmed to its box, width OBJ_W.
Run: python3 tools/sprite-bake/bake_vfx_paint.py   (rewrites everything it lists; commit art/vfx/ and data/vfx-paint.js)"""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CELL, OBJ_W, V = 256, 720, 'vfxpaint2'
# name: (raw file stem, kind, blend)
SRC = {
  'drench-splash': ('prop-vfx-drench-splash-v1', 'sheet', 'normal'),
  'razzle-arc': ('prop-vfx-razzle-arc-v1', 'sheet', 'add'),
  'racket-rings': ('prop-vfx-racket-rings-v1', 'sheet', 'add'),
  'detonation-pops': ('prop-vfx-detonation-pops-v1', 'sheet', 'add'),
  'composure-break': ('prop-vfx-composure-break-v1', 'sheet', 'add'),
  'heal-cleanse': ('prop-vfx-heal-cleanse-v1', 'sheet', 'add'),
  'moon-glow': ('prop-vfx-moon-glow-v1', 'sheet', 'add'),
  'pepper-flame': ('prop-vfx-pepper-flame-v2', 'sheet', 'add'),
  'gym-pyro': ('prop-vfx-gym-pyro-v1', 'sheet', 'add'),
  'porsche-light': ('prop-vfx-porsche-light-v1', 'sheet', 'add'),
  'porsche-car': ('prop-vfx-porsche-car-v1', 'object', 'normal'),
}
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
    a = np.asarray(im.convert('RGB')).astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    key = np.clip((np.minimum(r, b) - g - 6) / 28.0, 0, 1)
    al = 1 - key
    alim = Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)); al = np.asarray(alim).astype(np.float32) / 255
    edge = (key > 0.03)
    r2 = np.where(edge, np.minimum(r, g), r); b2 = np.where(edge, np.minimum(b, g), b)
    rgba = np.dstack([r2, g, b2, al * 255]).astype(np.uint8)
    o = Image.fromarray(rgba, 'RGBA'); bb = o.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox(); o = o.crop(bb)
    return o.resize((OBJ_W, round(o.height * OBJ_W / o.width)), Image.LANCZOS)
def main():
    reg = {}
    os.makedirs(os.path.join(ROOT, 'art/vfx'), exist_ok=True)
    for name, (stem, kind, blend) in SRC.items():
        p = os.path.join(ROOT, 'art/raw/props', stem + '.png')
        if not os.path.exists(p): print('MISSING', p); sys.exit(1)
        im = Image.open(p)
        o = bake_sheet(im) if kind == 'sheet' else bake_object(im)
        dst = os.path.join(ROOT, 'art/vfx', name + '.webp'); o.save(dst, 'WEBP', quality=88, method=6)
        reg[name] = {'src': 'art/vfx/%s.webp' % name, 'blend': blend}
        if kind == 'sheet': reg[name].update({'cols': 4, 'rows': 2, 'n': 8})
        else: reg[name].update({'w': o.width, 'h': o.height})
        print('%-16s %-6s %6.0f KB  %s' % (name, kind, os.path.getsize(dst) / 1024, o.size))
    js = "'use strict';\n// data/vfx-paint.js: written by tools/sprite-bake/bake_vfx_paint.py (vfxpaint2). Never edit by hand. The painted battle-effect pictures the engine draws (engine/vfx-paint.js).\nconst VFXPAINT_V='%s';\nconst VFXPAINT_DATA=%s;\n" % (V, json.dumps(reg, indent=1))
    open(os.path.join(ROOT, 'data/vfx-paint.js'), 'w').write(js)
main()
