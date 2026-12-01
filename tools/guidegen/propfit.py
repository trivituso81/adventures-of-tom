#!/usr/bin/env python3
"""partsflow2: a picture of a character holding a prop, made ready for the video model (plan claude/parts-flow-plan.md sections 5 and 5a). Nothing here calls a service.

  fill_prompt(pic, template=None)   the picture prompt (tools/art-library/prompts/hero-leftfacing-magenta-prop-v2.txt) with its fields filled from one entry of the plan's
                                    `pictures` (what is held, near or far hand, where, what the other hand does). Raises PromptError when something is missing or breaks a rule
                                    (left or right named, a banned style word).
  fit(gen_png, hero_png)            the free steps after a picture is made or uploaded: the whole picture scaled as ONE piece so the figure stands as tall as the character's
                                    standard start picture, the feet on the same row and the same column, the background set to exact FF00FF. Nothing is redrawn. Returns
                                    (png bytes, report). The report says in numbers what was done, for the card ("scaled by 0.557, moved 4 px up").
Never a new generation to resize (Tom, 2026-12-01). Tests: python3 -I tools/guidegen/propfit_test.py"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
TEMPLATE = os.path.join(ROOT, 'tools', 'art-library', 'prompts', 'hero-leftfacing-magenta-prop-v2.txt')
MAGENTA = (255, 0, 255)
FIG_DIST = 90          # a pixel this far (euclidean) from the picture's background colour is the figure (the distance startpic.py uses)
BG_SNAP = 30           # background pixels connected to the border and this close to the background colour become exact magenta
SAME_ASPECT = 0.03     # the generated picture's width over height may differ from the standard picture's by this share and still be scaled as one canvas
DEFAULT_HEIGHT = 'at chest height, in front of the body'
BANNED = ['16-bit', '32-bit', 'snes', 'pixel art', 'retro', 'sprite', 'final fantasy']
HIS = {'tom': 'his', 'tnb': 'his', 'boppy': 'his', 'justin': 'his', 'nara': 'its'}   # the same table as plan.py PRON; everyone else: she, her


class PromptError(Exception):
    pass


def words_of(who):
    his = HIS.get(who, 'her'); she = {'his': 'He', 'its': 'It'}.get(his, 'She')
    return {'SHE': she, 'HIS': his, 'HIS_CAP': his.capitalize()}


def fill_prompt(pic, template=None):
    """The prompt text for one `pictures` entry of a plan: {id, who, holds, hand, other_hand, height?}."""
    t = template if template is not None else open(TEMPLATE, encoding='utf-8').read()
    holds = (pic.get('holds') or '').strip(); hand = pic.get('hand'); other = (pic.get('other_hand') or '').strip()
    if not holds: raise PromptError('This picture holds nothing: the standard start picture is made in its own place.')
    if hand not in ('near', 'far'): raise PromptError('Name the holding hand: near or far.')
    if not other: raise PromptError('Say what the other hand does.')
    f = words_of(pic.get('who') or '')
    f.update(PROP=holds, NEAR_OR_FAR='%s hand' % hand, HEIGHT=(pic.get('height') or DEFAULT_HEIGHT).strip(), OTHER_HAND=other)
    out = t
    for k, v in f.items(): out = out.replace('{%s}' % k, v)
    if re.search(r'\{[A-Z_]+\}', out): raise PromptError('A field of the prompt was left empty.')
    low = out.lower()
    for b in BANNED:
        if b in low: raise PromptError('The prompt names a style word the generator must not see: %s.' % b)
    body = re.sub(r'near hand|far hand|nearest|closest to the viewer', '', low)
    if re.search(r'\bleft\b|\bright\b', body.replace('left-facing', '')): raise PromptError('Name a hand near or far, never left or right (the family faces left).')
    return out


def _arr(png):
    import numpy as np
    from PIL import Image
    return np.asarray(Image.open(io.BytesIO(png)).convert('RGB')).astype(int)


def _bg(a):
    import numpy as np
    return np.median(np.concatenate([a[:12, :12].reshape(-1, 3), a[:12, -12:].reshape(-1, 3), a[-12:, :12].reshape(-1, 3), a[-12:, -12:].reshape(-1, 3)]), 0)


def _figure(a):
    """(mask of the figure, bounding box [x0, y0, x1, y1], column of the feet, background colour)."""
    import numpy as np
    bg = _bg(a); d = a - bg.astype(int); fig = (d * d).sum(2) > FIG_DIST * FIG_DIST
    ys, xs = np.where(fig)
    if not len(ys): return fig, None, None, bg
    box = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
    lo = box[3] - max(2, int((box[3] - box[1]) * 0.08)); fx = np.where(fig[lo:box[3]].any(0))[0]
    return fig, box, float(fx.mean()), bg


def fit(gen_png, hero_png):
    """(png bytes, report) the generated picture set against the character's standard start picture, both PNG bytes."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage as ndi
    g = _arr(gen_png); h = _arr(hero_png)
    Hh, Wh = h.shape[:2]; Hg, Wg = g.shape[:2]
    _, hb, hfx, _ = _figure(h)
    _, gb, gfx, gbg = _figure(g)
    if hb is None: raise ValueError('the standard start picture has no figure')
    if gb is None: raise ValueError('no figure was found in the picture')
    one_canvas = abs((Wg / Hg) / (Wh / Hh) - 1) <= SAME_ASPECT
    s = (Hh / Hg) if one_canvas else (hb[3] - hb[1]) / (gb[3] - gb[1])
    nw, nh = max(1, round(Wg * s)), max(1, round(Hg * s))
    im = Image.fromarray(g.astype('uint8')).resize((nw, nh), Image.LANCZOS)
    sg = _arr_from(im)
    _, sb, sfx, _ = _figure(sg)
    dy = int(round(hb[3] - sb[3])); dx = int(round(hfx - sfx))
    canvas = np.tile(np.array(MAGENTA, dtype='uint8'), (Hh, Wh, 1))
    # the scaled picture goes on the magenta canvas at (dx, dy); the part of it outside the canvas is cut, the part of the canvas it does not cover stays magenta
    x0, y0 = dx, dy
    sx0, sy0 = max(0, -x0), max(0, -y0); cx0, cy0 = max(0, x0), max(0, y0)
    w = min(nw - sx0, Wh - cx0); hh = min(nh - sy0, Hh - cy0)
    if w > 0 and hh > 0: canvas[cy0:cy0 + hh, cx0:cx0 + w] = sg[sy0:sy0 + hh, sx0:sx0 + w].astype('uint8')
    # the background of the generated picture is a near magenta (#FD10FA, say): the part joined to the border becomes exact FF00FF; the figure's pixels are not touched
    a = canvas.astype(int); d = a - gbg.astype(int); near = (d * d).sum(2) < BG_SNAP * BG_SNAP
    exact = (a == np.array(MAGENTA)).all(2)
    lab, n = ndi.label(near | exact)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bgmask = np.isin(lab, list(edge)) if edge else np.zeros_like(near)
    canvas[bgmask] = MAGENTA
    out = io.BytesIO(); Image.fromarray(canvas).save(out, 'PNG', optimize=True)
    _, ob, ofx, _ = _figure(canvas.astype(int))
    head_h = max(4, int((hb[3] - hb[1]) * 0.22)); top = hb[1]
    hm, _, _, _ = _figure(h); om, _, _, _ = _figure(canvas.astype(int))
    rep = {'from': [Wg, Hg], 'to': [Wh, Hh], 'scale': round(s, 4), 'as_one_canvas': bool(one_canvas), 'dx': dx, 'dy': dy,
           'background': [int(v) for v in gbg], 'bg_was_exact': bool((np.abs(gbg - np.array(MAGENTA)).sum()) < 1),
           'height_diff_pct': round(((ob[3] - ob[1]) / (hb[3] - hb[1]) - 1) * 100, 2) if ob else None,
           'feet_row_diff': int(ob[3] - hb[3]) if ob else None, 'feet_col_diff': round(ofx - hfx, 1) if ofx is not None else None,
           'head_mismatch_px': int((hm[top:top + head_h] != om[top:top + head_h]).sum()) if hm.shape == om.shape else None}
    return out.getvalue(), rep


def _arr_from(im):
    import numpy as np
    return np.asarray(im.convert('RGB')).astype(int)


def say_report(rep):
    """The card's plain lines for a fit."""
    out = ['The picture came back %dx%d and was set on the standard %dx%d picture as one piece (scaled by %.3f, moved %d px across and %d px down).' % (rep['from'][0], rep['from'][1], rep['to'][0], rep['to'][1], rep['scale'], rep['dx'], rep['dy'])]
    if not rep['bg_was_exact']: out.append('The background was close to magenta (%02X%02X%02X) and is now exactly FF00FF.' % tuple(rep['background']))
    if rep.get('height_diff_pct') is not None: out.append('The figure is %+.1f percent the height of the standard picture; the feet are %d px from the same row.' % (rep['height_diff_pct'], abs(rep['feet_row_diff'] or 0)))
    return out


if __name__ == '__main__':
    print(__doc__)
