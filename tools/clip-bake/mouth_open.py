"""Open the mouth of a still by a jaw drop: below the mouth line, columns inside the lips move down by a lens-shaped amount that fades to 0 a few rows lower; the gap is the mouth's inside."""
import sys, math
from PIL import Image
src, out, cx, cy, hw, op = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
fade = int(sys.argv[7]) if len(sys.argv) > 7 else 34
im = Image.open(src).convert('RGB'); W, H = im.size; px = im.load(); o = im.copy(); q = o.load()
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
inner_top, inner_bot, teeth = (70, 30, 28), (128, 52, 50), (236, 226, 214)
for x in range(int(cx - hw - 2), int(cx + hw + 3)):
    u = (x - cx) / hw
    if abs(u) >= 1: continue
    d = op * math.sqrt(1 - u * u) ** 1.4        # opening at this column
    if d < .6: continue
    for y in range(H - 1, cy, -1):               # rows below the line move down by d, fading to 0 by cy+fade
        k = max(0.0, 1 - (y - cy) / (fade + d)) if y <= cy + fade + d else 0
        sy = y - d * k
        if k <= 0: continue
        y0 = int(math.floor(sy)); t = sy - y0
        if y0 <= cy:   # inside the mouth
            depth = (y - cy) / max(1, d)
            c = mix(inner_top, inner_bot, min(1, depth))
            if y - cy <= 1.6 and abs(u) < .7: c = mix(c, teeth, .75)   # a hint of upper teeth under the lip
            q[x, y] = c
        else:
            a, b = px[x, y0], px[x, min(H - 1, y0 + 1)]
            q[x, y] = mix(a, b, t)
o.save(out); print('wrote', out)
