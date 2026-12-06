#!/usr/bin/env python3
"""tools/idle_rate.py: how fast does each family idle breathe, and how does it blink? (idlerate1, 2026-12-05)

  python3 -I tools/idle_rate.py                       the table for the nine family idles in data/clips/
  python3 -I tools/idle_rate.py tom grace             some of them
  python3 -I tools/idle_rate.py --sheet /tmp/eyes     also write one contact sheet per person (the eye crop of every picture, blinks marked)
  python3 -I tools/idle_rate.py --clip DIR/id.js      measure a clip that is not in data/clips/ (a scratch bake): the id is the file name without -idle

What it measures (the clip is played the way the game plays it, engine/clips.js bclipLoopFrame, for 120 seconds):
  breaths a minute   the chest (upper body band) rises and falls; one breath is one rise and one fall. Found from the picture itself:
                     the vertical shift of the chest band against picture 0, then upward crossings of the middle line (with a dead band).
  seconds between    the gap between blink starts. A blink is a stretch in which the dark part of the eyes (iris and lashes inside the eye
                     box) falls under closed + 0.35 x (open - closed): open is the 85th percentile of the clip, closed its deepest closure
                     (a person is judged against their own closure, because a smile or a head turn changes the open eye by 30 points too).
                     Two blinks less than 1 s apart are one double blink and count once for the gaps (they are listed under "double").
  blink length       time the dark part stays under the halfway line between open and closed (closing and opening both counted).
The eye box of each person is in tools/idle_eyes.json (rows left or right of the figure's middle, rows above the feet line; these do not
change when a clip is cut again). A person is only trusted after the contact sheet (--sheet) was looked at: red frame = counted as blinking,
the number under a picture is its dark share of the open eye in percent. The earlier count of dark pixels over the whole face was too noisy
(a head turn or a gaze shift changed it as much as a blink); this one looks at the two eyes only, after the head is moved back onto picture 0.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PEOPLE = ['tom', 'tnb', 'rose', 'amy', 'olivia', 'grace', 'deedee', 'boppy', 'justin']
PLAY_S = 120
CLOSE_AT = 0.35       # the eye counts as closing when its dark share is under closed + CLOSE_AT * (open - closed): each person is judged against their own deepest closure
MIN_DEPTH = 25        # a person whose eyes never close by at least this many points of the open share has no blink in the clip
DOUBLE_S = 1.0        # two blinks closer than this are one double blink
MERGE_S = 0.16        # an eye open for less than this between two closings is the same blink (a flicker on the line)


def read_clip(js):
    s = open(js, encoding='utf-8').read()
    return json.loads(s[s.index('{', s.index('bclipDefine')):s.rindex('}') + 1])


def frames(js):
    """Every picture of the clip as a full frame (RGBA), put back where the game draws it."""
    j = read_clip(js)
    base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(js))))
    im = Image.open(os.path.join(base, j['src'].split('?')[0])).convert('RGBA')
    W, H = j['w'] * j['k'], j['h'] * j['k']
    out = []
    for x, y, w, h, ox, oy in j['rects']:
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c.paste(im.crop((x, y, x + w, y + h)), (ox, oy)); out.append(c)
    return j, out


def gray(f):
    a = np.asarray(f).astype(float); al = a[..., 3] / 255
    return (a[..., :3] @ [.3, .59, .11]) * al + 120 * (1 - al)


def vshift(ref, cur, rng):
    H = ref.shape[0]
    e = np.array([((ref[rng:H - rng] - cur[rng + s:H - rng + s]) ** 2).mean() for s in range(-rng, rng + 1)]); i = int(e.argmin())
    d = (e[i - 1] - e[i + 1]) / (2 * (e[i - 1] - 2 * e[i] + e[i + 1]) + 1e-9) if 0 < i < len(e) - 1 else 0
    return -((i - rng) + d)


def eyes_file():
    return json.load(open(os.path.join(ROOT, 'tools', 'idle_eyes_guard.json' if os.environ.get('IDLE_MODE') == 'guard' else 'idle_eyes.json')))


def per_picture(j, fr, box):
    """(chest, dark share) for every picture of the clip. A picture that is shown again (a loop of repeated pictures) is measured once."""
    seen = {}; uq = []; ent = []
    for i, f in enumerate(fr):
        key = f.tobytes()
        if key not in seen: seen[key] = len(uq); uq.append(i)
        ent.append(seen[key])
    chest, dk, b = _per_picture([fr[i] for i in uq], j, box)
    return chest[ent], dk[ent], b[ent]


def _per_picture(fr, j, box):
    """(chest rise in percent of figure height, dark share of the open eye in percent) for every picture of the clip."""
    G = [gray(f) for f in fr]; H, W = G[0].shape; k = j['k']
    al0 = np.asarray(fr[0])[..., 3] > 100; rows = np.where(al0.any(1))[0]; top, fig = rows.min(), rows.max() - rows.min()
    rng = max(8, int(.03 * H))       # the chest of a tall figure moves several pixels: a search range that is too small clips it
    y0, y1 = int(.28 * H), int(.46 * H)
    chest = np.array([vshift(G[0][y0 - rng:y1 + rng], g[y0 - rng:y1 + rng], rng) / fig * 100 for g in G])
    # the head is moved back onto picture 0 (whole pixels, up to about 3 sprite rows either way: a head dips and turns more than a pixel while a person breathes), then the eye box is cut out
    hy0, hy1 = top, top + int(fig * .30); cx0, cx1 = int(W * .2), int(W * .8); r2 = max(8, int(.03 * H)); eye = []
    ref = G[0][hy0:hy1, cx0:cx1][8:-8, 8:-8]
    ex0 = int(round(W / 2 + box[0] * k)); ex1 = int(round(W / 2 + box[1] * k)); ey0 = int(round(H - box[3] * k)); ey1 = int(round(H - box[2] * k))
    for g in G:
        gp = np.pad(g, r2, mode='edge'); best = (1e18, 0, 0)
        for dy in range(-r2, r2 + 1):
            for dx in range(-r2, r2 + 1):
                c = gp[r2 + hy0 - dy:r2 + hy1 - dy, r2 + cx0 - dx:r2 + cx1 - dx][8:-8, 8:-8]
                e = float(((c - ref) ** 2).mean())
                if e < best[0]: best = (e, dy, dx)
        eye.append(gp[r2 + ey0 - best[1]:r2 + ey1 - best[1], r2 + ex0 - best[2]:r2 + ex1 - best[2]])
    b = np.array(eye); seen = {}; uq = []                  # a loop that shows the same picture again and again counts each picture once, so the levels do not depend on how long each stays up
    for i in range(len(b)):
        if b[i].tobytes() not in seen: seen[b[i].tobytes()] = i; uq.append(i)
    lo, hi = np.percentile(b[uq], 3), np.percentile(b[uq], 97); thr = lo + .30 * (hi - lo)
    dk = (b < thr).sum((1, 2)).astype(float)
    return chest, dk / np.percentile(dk[uq], 85) * 100, b


def body_motion(fr, dk):
    """One number per picture for how the whole figure sways: the first principal component of the figure's grey picture (quarter size), fitted on the pictures in which
    the eyes are open. A small chest rise that a pixel row cannot show (Justin's upload moves 0.3 of a row) still shows up here."""
    G = [gray(f)[::4, ::4] for f in fr]; m = np.zeros(G[0].shape, bool)
    for f in fr: m |= np.asarray(f)[::4, ::4, 3] > 100
    X = np.array([g[m] for g in G]); seen = {}; uq = []
    for i in range(len(X)):
        if X[i].tobytes() not in seen: seen[X[i].tobytes()] = i; uq.append(i)
    lv = levels(dk); ok = [i for i in uq if lv is None or dk[i] >= lv[1]] or uq
    mu = X[ok].mean(0); u, sv, vt = np.linalg.svd(X[ok] - mu, full_matrices=False)
    return (X - mu) @ vt[0]


def timeline(j, series, step_ms=20):
    """The series as the game plays the loop (forward only when D.wrap, else forward then backward), one sample every step_ms."""
    ms, d, n = j['ms'], j['dur'], len(j['ms']); out = []; wrap = bool(j.get('wrap'))
    for t in range(0, PLAY_S * 1000, step_ms):
        u = t % d if wrap else t % (2 * d)
        if not wrap and u >= d: u = 2 * d - u - 1
        i = max(k for k in range(n) if ms[k] <= u); out.append(series[i])
    return np.array(out)


def breath_rate(c, step_ms=20):
    """Breaths a minute: the strongest slow rhythm (0.08 to 0.7 a second) of the signal (or the rhythm at half its rate when that is strong too), found with a Fourier transform over the whole played timeline."""
    x = c - c.mean(); w = np.hanning(len(x)); n = 1 << 18; f = np.abs(np.fft.rfft(x * w, n)); hz = np.fft.rfftfreq(n, step_ms / 1000)
    sel = (hz >= .08) & (hz <= .7)
    fs, hs = f[sel], hz[sel]
    if fs.max() <= 0: return 0.0
    top = int(np.argmax(fs)); f0 = hs[top]; half = [i for i in range(1, len(fs) - 1) if fs[i] >= fs[i - 1] and fs[i] > fs[i + 1] and fs[i] >= .4 * fs.max() and abs(hs[i] - f0 / 2) <= .08 * f0]
    # a sway that goes out and back twice a breath has its strongest peak at twice the rate: then the peak at half that rate is the breath
    return float((hs[half[0]] if half else f0) * 60)


def breaths(c, step_ms=20, min_amp=0.15):
    lo, hi = c.min(), c.max(); amp = hi - lo
    if amp <= min_amp: return 0.0, 0
    mid, dead = (lo + hi) / 2, .2 * amp; state = c[0] > mid; up = 0
    for v in c:
        if state and v < mid - dead: state = False
        elif not state and v > mid + dead: state = True; up += 1
    return up / (len(c) * step_ms / 60000), up


def _gaps(mask, n):
    """(start, end) of every run of False shorter than n samples that has True on both sides."""
    out = []; i = 0
    while i < len(mask):
        if not mask[i]:
            k = i
            while k < len(mask) and not mask[k]: k += 1
            if i > 0 and k < len(mask) and k - i < n: out.append((i, k))
            i = k
        else: i += 1
    return out


def levels(dk):
    """(line under which an eye counts as closing, halfway line) for a per-picture dark share series, or None when the eyes never close."""
    closed = float(np.min(dk))
    if 100 - closed < MIN_DEPTH: return None
    return closed + CLOSE_AT * (100 - closed), (100 + closed) / 2


def blinks(dk, step_ms=20, lv=None):
    """Blink events from the dark share series: (start s, length s, depth %). Start is where it falls under the closing line; length is the time under the halfway line."""
    lv = lv or levels(dk)
    if lv is None: return []
    t = np.arange(len(dk)) * step_ms / 1000; below = dk < lv[0]; ev = []; i = 0
    for a, b in _gaps(below, round(MERGE_S * 1000 / step_ms)): below[a:b] = True      # an eye that flickers on the line while it opens is still one blink
    while i < len(dk):
        if below[i]:
            k = i
            while k < len(dk) and below[k]: k += 1
            seg = dk[i:k]; hs = np.where(seg < lv[1])[0]
            ev.append((t[i], (hs[-1] - hs[0] + 1) * step_ms / 1000, 100 - seg.min())); i = k
        else: i += 1
    return ev


def summarise(j, chest, dk, body=None):
    c = timeline(j, chest if body is None else body); d = timeline(j, dk); lv0 = levels(dk)
    ch = timeline(j, chest)
    hop = float(np.abs(np.diff(ch)).max()) if len(ch) > 1 else 0.0       # the biggest jump of the chest between two samples (20 ms): a smooth breath moves a few hundredths of a percent
    if lv0 is not None:                                                # the breath is counted with the blinks left out: a blink picture is another moment of the clip, its chest is not the breath
        m = d < lv0[0]; k = int(.25 * 1000 / 20); mm = np.convolve(m.astype(float), np.ones(2 * k + 1), 'same') > 0
        if (~mm).sum() > 20: c = np.interp(np.arange(len(c)), np.where(~mm)[0], c[~mm])
    bpm = breath_rate(c); ev = blinks(d, lv=levels(dk))
    ev = [e for e in ev if e[0] > 0 and e[0] + e[1] < PLAY_S - 1]       # the clip's first and last second are cut by the window, not blinks
    ev1 = []   # a double blink counts once for the gaps
    dbl = 0
    for e in ev:
        if ev1 and e[0] - ev1[-1][0] < DOUBLE_S: dbl += 1
        else: ev1.append(e)
    gaps = np.diff([e[0] for e in ev1]) if len(ev1) > 1 else np.array([])
    return dict(bpm=bpm, hop=hop, loop_s=j['dur'] / 1000 * (1 if j.get('wrap') else 2), nblink=len(ev1), double=dbl,
                gap_mean=float(gaps.mean()) if len(gaps) else float('nan'), gap_min=float(gaps.min()) if len(gaps) else float('nan'),
                gap_max=float(gaps.max()) if len(gaps) else float('nan'), blink_len=float(np.mean([e[1] for e in ev1])) if ev1 else float('nan'),
                blink_len_max=float(max(e[1] for e in ev1)) if ev1 else float('nan'), onsets=[round(e[0], 2) for e in ev1])


def sheet(j, fr, box, dk, out, who):
    """One contact sheet of the eye crop of every picture (3x), a red frame where the picture is counted as blinking, its dark share under it."""
    G = fr; H, W = G[0].size[1], G[0].size[0]; k = j['k']
    ex0 = int(round(W / 2 + box[0] * k)); ex1 = int(round(W / 2 + box[1] * k)); ey0 = int(round(H - box[3] * k)); ey1 = int(round(H - box[2] * k))
    pad = 3 * k; crop = (max(0, ex0 - pad), max(0, ey0 - pad), min(W, ex1 + pad), min(H, ey1 + pad))
    s = 3 if (crop[2] - crop[0]) < 120 else 2; cw, ch = (crop[2] - crop[0]) * s, (crop[3] - crop[1]) * s + 14
    cols = max(1, min(len(G), 1800 // cw)); rows = -(-len(G) // cols)
    sh = Image.new('RGB', (cols * cw, rows * ch), (24, 24, 24)); d = ImageDraw.Draw(sh)
    for i, f in enumerate(G):
        bg = Image.new('RGBA', f.size, (120, 140, 120, 255)); bg.alpha_composite(f)
        c = bg.crop(crop).resize((cw, ch - 14), Image.LANCZOS).convert('RGB'); x, y = (i % cols) * cw, (i // cols) * ch
        lv = levels(dk); sh.paste(c, (x, y)); closed = lv is not None and dk[i] < lv[0]
        d.rectangle([x, y, x + cw - 1, y + ch - 15], outline=(255, 40, 40) if closed else (60, 60, 60), width=2 if closed else 1)
        d.text((x + 2, y + ch - 13), '%d:%d' % (i, round(dk[i])), fill=(255, 220, 0) if closed else (200, 200, 200))
    os.makedirs(out, exist_ok=True); p = os.path.join(out, 'eyes-%s.png' % who); sh.save(p); return p


def fmt(v, nd=1): return '-' if v != v else ('%.*f' % (nd, v))


def main(argv):
    out = ''; clip = ''; names = []
    it = iter(argv)
    for a in it:
        if a == '--sheet': out = next(it)
        elif a == '--clip': clip = next(it)
        else: names.append(a)
    eyes = eyes_file(); rows = []
    jobs = [(os.path.basename(clip)[:-3].replace('-guardidle', '').replace('-idle', ''), clip)] if clip else [(p, os.path.join(ROOT, 'data', 'clips', p + ('-guardidle' if os.environ.get('IDLE_MODE') == 'guard' else '-idle') + '.js')) for p in (names or PEOPLE)]
    for p, js in jobs:
        j, fr = frames(js); chest, dk, _ = per_picture(j, fr, eyes[p]); r = summarise(j, chest, dk, body_motion(fr, dk)); r['who'] = p; rows.append(r)
        if out: print('sheet', sheet(j, fr, eyes[p], dk, out, p), file=sys.stderr)
    hdr = ['person', 'loop s', 'breaths/min', 'breath s', 'blinks/120s', 'gap mean s', 'gap min', 'gap max', 'blink len s', 'longest', 'double', 'chest hop %']
    print(' | '.join('%-11s' % h for h in hdr))
    for r in rows:
        print(' | '.join('%-11s' % v for v in [r['who'], fmt(r['loop_s'], 2), fmt(r['bpm'], 1), fmt(60 / r['bpm'], 2) if r['bpm'] else '-', r['nblink'], fmt(r['gap_mean'], 2), fmt(r['gap_min'], 2), fmt(r['gap_max'], 2), fmt(r['blink_len'], 2), fmt(r['blink_len_max'], 2), r['double'], fmt(r['hop'], 2)]))
    if os.environ.get('IDLE_JSON'): json.dump(rows, open(os.environ['IDLE_JSON'], 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1:])
