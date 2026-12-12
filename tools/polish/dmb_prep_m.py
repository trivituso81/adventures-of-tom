#!/usr/bin/env python3
"""dmb-M (the middle keyframe of Deedee Makes It Better) prep, card c-deedeekf1, 2026-12-11. Free.
  python3 -I tools/polish/dmb_prep_m.py <gemini jpeg> <out png> [--report <json>]
Same transform as dmb_prep.py for dmb-A and dmb-B: 720x1280 box resize, border grey snapped to #808080,
the SAME one factor (0.7542) about the figure's own feet, then a pure integer shift to the nurse anchor's
feet row and feet centre. Nothing is redrawn."""
import sys, json
import numpy as np
from PIL import Image
sys.path.insert(0, 'tools/polish')
import importlib.util
src = open('tools/polish/dmb_prep.py').read()
ns = {}
# reuse the helper functions only (the script body needs argv), so exec up to the first use of Z
exec(src.split("Z = sys.argv")[0].replace("import sys, os, json, shutil", "import sys, os, json, shutil"), ns)
def helpers():
    body = src.split("def load(p):")[1].split("rep = {'file_map'")[0]
    exec("def load(p):" + body, ns)
helpers()
load, snap, feet, shift, rescale = (ns[k] for k in ('load', 'snap', 'feet', 'shift', 'rescale'))
S = 0.7542
raw = snap(load(sys.argv[1])); idle = snap(load(ns['ANCHOR'])); it, ib, ix = feet(idle)
t, b, x = feet(raw)
a = snap(rescale(raw, S, (x, b))); t1, b1, x1 = feet(a)
dy = int(ib - b1); dx = int(round(ix - x1)); a = shift(a, dx, dy); t2, b2, x2 = feet(a)
Image.fromarray(a).save(sys.argv[2])
rep = dict(scale=S, raw_after_resize=dict(top=t, feet=b, h=b - t + 1, fx=x), anchor=dict(top=it, feet=ib, h=ib - it + 1, fx=ix),
           shift_after_scale=dict(dx=dx, dy=dy), after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2))
if '--report' in sys.argv: json.dump(rep, open(sys.argv[sys.argv.index('--report') + 1], 'w'), indent=1)
print(json.dumps(rep, indent=1))
