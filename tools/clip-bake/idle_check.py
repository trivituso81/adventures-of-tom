#!/usr/bin/env python3
"""idle_check.py: is a baked battle idle a breath like the approved one? (idlebreath1, 2026-11-28)

  python3 -I tools/clip-bake/idle_check.py data/clips/tom-idle.js [more.js ...]

Plays the clip the way the game does (engine/clips.js bclipLoopFrame) for 8 seconds and measures, in percent of
the figure height: how far the upper chest rises, how far the head rises, and how long the chest stays above half
its rise in one breath. The limits come from the approved Tom idle (wan-tom-idle-v1, rev 1: chest 0.56, head 0.00,
0.40 s, one breath every 4.00 s). The three faults Tom named are the three failures:
  frozen  chest rise under 0.40                 ("he doesn't move at all", idlerecut1 measured 0.28)
  sigh    chest rise over 0.85                  ("almost sighing", the uncut takes measure 1.06 to 1.14)
  slow    above half rise for more than 0.90 s  (a rise too slow to see, idlerecut1 measured 1.88 s)
The head rise is printed, not judged: the approved idle's head stays put and every new take lifts it with the chest.
Exit 1 when any clip fails. Run it before Tom is shown an idle."""
import json, os, sys
import numpy as np
from PIL import Image
LIMITS = {'chest_min': 0.40, 'chest_max': 0.85, 'half_max_s': 0.90}

def shift(ref, cur, rng=8):
    H = ref.shape[0]; e = np.array([((ref[rng:H - rng] - cur[rng + s:H - rng + s]) ** 2).mean() for s in range(-rng, rng + 1)]); i = int(e.argmin())
    d = (e[i - 1] - e[i + 1]) / (2 * (e[i - 1] - 2 * e[i] + e[i + 1]) + 1e-9) if 0 < i < len(e) - 1 else 0
    return -((i - rng) + d)

def measure(js, root):
    s = open(js, encoding='utf-8').read(); j = json.loads(s[s.index('{', s.index('bclipDefine')):s.rindex('}') + 1])
    im = Image.open(os.path.join(root, j['src'].split('?')[0])).convert('RGBA'); W, H = j['w'] * j['k'] + 8, j['h'] * j['k'] + 8; g = []
    for x, y, w, h, ox, oy in j['rects']:
        c = Image.new('RGBA', (W, H), (128, 128, 128, 255)); t = im.crop((x, y, x + w, y + h)); c.paste(t, (ox, oy), t); g.append(np.asarray(c.convert('L'), np.float32))
    fig = j['h'] * j['k']; y0, y1 = int(.28 * H), int(.46 * H)
    chest = [shift(g[0][y0 - 8:y1 + 8], a[y0 - 8:y1 + 8]) / fig * 100 for a in g]
    head = [shift(g[0][:int(.2 * H) + 16], a[:int(.2 * H) + 16]) / fig * 100 for a in g]
    wrap, d = bool(j.get('wrap')), j['dur']
    def at(ms):
        t = ms % d if wrap else ms % (2 * d)
        if not wrap and t >= d: t = 2 * d - t - 1
        return max(k for k, m in enumerate(j['ms']) if m <= t)
    c = np.array([chest[at(ms)] for ms in range(0, 8000, 33)]); up = np.where(c > .5 * max(c.max(), 1e-6))[0]
    runs = np.split(up, np.where(np.diff(up) > 1)[0] + 1) if len(up) else []
    return {'id': os.path.basename(js), 'pictures': len(g), 'chest': round(float(max(chest)), 2), 'head': round(float(max(np.abs(head))), 2),
            'half_s': round(len(runs[0]) * .033, 2) if runs else 0.0, 'cycle_s': round((d if wrap else 2 * d) / 1000, 2)}

def faults(m):
    f = []
    if m['chest'] < LIMITS['chest_min']: f.append('frozen: the chest rises %.2f percent, under %.2f' % (m['chest'], LIMITS['chest_min']))
    if m['chest'] > LIMITS['chest_max']: f.append('sigh: the chest rises %.2f percent, over %.2f' % (m['chest'], LIMITS['chest_max']))
    if m['half_s'] > LIMITS['half_max_s']: f.append('slow: the chest stays above half its rise %.2f s, over %.2f' % (m['half_s'], LIMITS['half_max_s']))
    return f

if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); bad = 0
    for js in sys.argv[1:]:
        m = measure(js, root); f = faults(m); bad += bool(f)
        print('%s: %d pictures, chest %.2f, head %.2f, above half %.2f s, one breath every %.2f s: %s' % (m['id'], m['pictures'], m['chest'], m['head'], m['half_s'], m['cycle_s'], 'ok' if not f else 'FAIL, ' + '; '.join(f)))
    sys.exit(1 if bad else 0)
