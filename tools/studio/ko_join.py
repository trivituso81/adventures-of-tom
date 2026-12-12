#!/usr/bin/env python3
"""tools/studio/ko_join.py (tier0fix1, card c-tier0fix1, Tom 2026-12-12 00:55): find the held pictures inside a knock-out clip. $0.00, no network.

Tom: "chain ko1 (idle -> koa) directly into ko2 (koa -> kob) with ZERO hold/freeze gap between kneeling and collapsing to the floor so knockout reads as
one smooth continuous collapse." A kit's knock-out clip is two bridges baked one after the other. The video model eases into the kneel and holds it to
the end of the first bridge, so the baked clip stands still for about half a second in the middle. This tool measures that and names the pictures the
game skips (B3C_KO_JOIN in data/b3-clips.js, read by b3cKoJoin in engine/b3-clips.js). Nothing is rebaked and no picture is changed.

The measure: the change between a picture and the one before it, as a percent of the figure (the mean absolute colour difference over every pixel that
is figure in either). A picture under LIMIT (3.0; a still pair of H.264 pictures reads 1.0 to 2.0, the slowest moving pair of the nine kits 3.1) repeats
the one before it. Every such picture is dropped, except in the rest at the end of the clip (the last picture is held by the game anyway).

Usage (repo root):
  python3 -I tools/studio/ko_join.py <clip id> [<clip id> ...]     print each clip's row and its measure
  python3 -I tools/studio/ko_join.py --check                       the rows in data/b3-clips.js are what the measure gives (exit 1 if not)
  python3 -I tools/studio/ko_join.py --sheet <png> <clip id> ...   also write the pictures either side of each cut, to look at
Test: python3 -I tools/tier0_test.py (it runs --check and plays the join in a real fight)"""
import json, os, re, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIMIT = 3.0          # percent of the figure; under it a picture repeats the one before it
ALPHA = 40


def load(cid):
    s = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    D = json.loads(re.search(r'bclipDefine\("[^"]+",(\{.*\})\);', s, re.S).group(1))
    sheet = np.asarray(Image.open(os.path.join(ROOT, D['src'].split('?')[0])).convert('RGBA')).astype(np.int16)
    W, H = D['w'] * D['k'], D['h'] * D['k']; fr = []
    for sx, sy, w, h, ox, oy in D['rects']:
        f = np.zeros((H, W, 4), np.int16); f[oy:oy + h, ox:ox + w] = sheet[sy:sy + h, sx:sx + w]; fr.append(f)
    return D, fr


def motion(fr):
    m = [0.0]
    for i in range(1, len(fr)):
        a, b = fr[i - 1], fr[i]; ma, mb = a[..., 3:] > ALPHA, b[..., 3:] > ALPHA
        m.append(float(np.abs(a[..., :3] * ma - b[..., :3] * mb).sum() / (3 * 255 * max(1, int((ma | mb).sum()))) * 100))
    return m


def held(m):
    """The pictures to drop, as [first, last] ranges: every picture under LIMIT before the rest at the end of the clip."""
    n = len(m); r = n
    while r > 1 and m[r - 1] < LIMIT: r -= 1               # r: the first picture of the rest at the end
    drop = [i for i in range(1, r) if m[i] < LIMIT]; out = []
    for i in drop:
        if out and out[-1][1] == i - 1: out[-1][1] = i
        else: out.append([i, i])
    return out


def row(cid):
    D, fr = load(cid); m = motion(fr); return {'n': D['n'], 'drop': held(m)}, m, D, fr


def table():
    s = open(os.path.join(ROOT, 'data', 'b3-clips.js'), encoding='utf-8').read()
    b = re.search(r'const B3C_KO_JOIN=\{(.*?)\};', s, re.S)
    return {k: {'n': int(n), 'drop': json.loads(d)} for k, n, d in re.findall(r"(\w+):\{n:(\d+),drop:(\[[^\}]*\])\}", b.group(1))} if b else None


def played(n, drop):
    gone = set(i for a, b in drop for i in range(a, b + 1)); return [i for i in range(n) if i not in gone]


if __name__ == '__main__':
    A = sys.argv[1:]
    if A[:1] == ['--check']:
        T = table(); bad = []
        if not T: sys.exit('no B3C_KO_JOIN in data/b3-clips.js')
        for cid, R in sorted(T.items()):
            got, m, D, fr = row(cid); seq = played(D['n'], R['drop']); r = D['n']
            while r > 1 and m[r - 1] < LIMIT: r -= 1
            # the change between each picture the game shows and the one it showed before, measured on the pictures themselves
            mm = motion([fr[i] for i in seq]); still = [seq[k] for k in range(1, len(seq)) if seq[k] < r and mm[k] < LIMIT]
            ok = got == R and not still
            print(('ok   ' if ok else 'FAIL ') + '%s: drops %s, plays %d of %d pictures, least change before the rest %.1f%% (limit %.1f)' % (
                cid, R['drop'], len(seq), D['n'], min([mm[k] for k in range(1, len(seq)) if seq[k] < r] or [0]), LIMIT) + ('' if ok else ' | measured %s, still %s' % (got, still)))
            if not ok: bad.append(cid)
        print('FAILS: %s' % bad); sys.exit(1 if bad else 0)
    sheet = None
    if A[:1] == ['--sheet']: sheet = A[1]; A = A[2:]
    rows = []
    for cid in A:
        R, m, D, fr = row(cid); print("  %s:{n:%d,drop:%s}," % (cid, R['n'], json.dumps(R['drop']).replace(' ', '')))
        print('     change per picture: ' + ' '.join('%d:%.1f' % (i, x) for i, x in enumerate(m)))
        if sheet:
            seq = played(D['n'], R['drop']); pick = []
            for a, b in R['drop'][:1]:
                k = seq.index(a - 1); pick = seq[max(0, k - 2):k + 4]
            tiles = []
            for i in pick:
                f = fr[i].astype(np.uint8); bg = np.full(f.shape[:2] + (3,), 128, np.uint8); al = f[..., 3:].astype(np.float32) / 255
                tiles.append((bg * (1 - al) + f[..., :3] * al).astype(np.uint8))
            rows.append(np.concatenate(tiles, 1))
    if sheet and rows:
        w = max(r.shape[1] for r in rows); rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0)), constant_values=128) for r in rows]
        Image.fromarray(np.concatenate(rows, 0)).save(sheet); print('sheet: ' + sheet)
