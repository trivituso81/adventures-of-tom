#!/usr/bin/env python3
"""tools/clip-bake/pdw_props.py (pdwfix2, card c-polishloop7): re-cut the two proofing drawer props with the OUTSIDE background only.
The flat key of bake_stage.py (--bg flatkey) also keyed the brushed mid-grey of the cabinet's side wall and counter top, so the grass showed through the metal.
Here the background is the grey (#808080, within 10 on every channel) that is connected to the picture's edge; everything inside the dark outline stays alpha 255.
The edge is eroded one pixel (no grey halo). The cut-out PNG goes to art/raw/stage/ and is baked with --bg alpha. Usage (repo root): python3 -I tools/clip-bake/pdw_props.py"""
import os, sys, subprocess
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker')
def cut(src):
    a = np.array(Image.open(src).convert('RGB')).astype(int)
    near = (np.abs(a - 128).max(2) <= 10)
    lab, n = ndi.label(near)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    solid = ~bg
    solid = ndi.binary_erosion(solid, iterations=1)
    solid = ndi.binary_fill_holes(solid)   # nothing inside the outline can be see-through
    out = np.dstack([a.astype(np.uint8), (solid * 255).astype(np.uint8)])
    return out, solid
if __name__ == '__main__':
    for pic, sid in (('drawer-shut', 'proof_drawer'), ('drawer-open', 'proof_drawer_open')):
        out, solid = cut(f'{KF}/pdw-prop-{pic}.png')
        ys, xs = np.where(solid); inside = solid[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        tmp = f'/tmp/pdw-prop-{pic}-cut.png'; Image.fromarray(out).save(tmp)
        print(pic, 'solid share of its box %.3f' % inside.mean(), 'alpha<255 inside the filled outline:', int(((out[..., 3] < 255) & ndi.binary_fill_holes(solid)).sum()))
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), tmp, f'tom/{sid}', '--kind', 'prop', '--bg', 'alpha', '--px', '256', '--tag', 'pdwfix2'], check=True, cwd=ROOT)
