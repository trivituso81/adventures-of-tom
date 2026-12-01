#!/usr/bin/env python3
"""partsflow3: the free checks on a part's video (plan claude/parts-flow-plan.md section 6).

Run by the worker on every take of a part (made or uploaded), after the take is cut. Nothing here calls a service or spends money, and nothing blocks Use this one:
each check is a plain line on the take's card (ok true, ok false with what is wrong, ok None "not measured, look at it").

  size         the person is the size of the picture they started from, at the start and at the end (a model that drifts smaller or larger shows here)
  background   the background stays magenta (how far it drifts; the cut follows each picture's own corner colour, so only a colour that leaves magenta matters)
  first, last  the take's first and last pictures against the pictures the part named: where the person stands (left, right, top, feet), in pixels of the video
  join         this part's last picture against the next part's first picture: `stand` (the same picture, in the same place), `hidden` (the next part is somewhere else,
               so the run in or out is drawn between them) or `jump` (a different picture, or the same one in another place, with the distance)
  length       how long the video is, and how long the part plays at its speed
  memory       the pictures of the move's clips that sit in phone memory at once, in megabytes, against `limits.move_memory_mb` of data/guide-defaults.json

The pictures the video model was sent are rebuilt here with the same framing function the worker uses (wangen.fit_frames), so "the first picture" means what the
model was given, not the raw file.

Library: run(...), frame_png, figure_box, framed_pair, move_memory_mb
Tests: python3 -I tools/guidegen/partcheck_test.py"""
import io, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'art-library'))

TOL = 0.012            # the most a figure may sit off its picture, as a share of the frame's height (15 px of 1280)
SIZE_TOL = 0.04        # the most the figure's height may differ from its picture's (the pocket clip of 12-01 shrank 4 percent and was noticed)
BG_OK = 90             # corner colour distance from FF00FF (sum of the three channel differences) the take may drift before the line says it left magenta
MEM_LIMIT_MB = 40.0    # phone memory of one move's clips, megabytes; measured 2026-12-01 on the 34 moves that have clips: median 10.8, most 23.5 (Just One Lick, 3 clips)
MAGENTA = (255, 0, 255)


def probe(video):
    """{w, h, fps, dur} of a video, or None."""
    try:
        p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,avg_frame_rate,duration:format=duration', '-of', 'json', video],
                           capture_output=True, text=True, timeout=60)
        j = json.loads(p.stdout or '{}'); st = (j.get('streams') or [None])[0]
        if not st or not st.get('width'): return None
        def rate(r):
            try: a, b = str(r).split('/'); return float(a) / float(b) if float(b) else 0.0
            except Exception: return 0.0
        try: dur = float(st.get('duration') or (j.get('format') or {}).get('duration') or 0)
        except ValueError: dur = 0.0
        return {'w': int(st['width']), 'h': int(st['height']), 'fps': rate(st.get('avg_frame_rate')) or rate(st.get('r_frame_rate')) or 30.0, 'dur': dur}
    except Exception: return None


def frame_png(video, t):
    """One picture of the video at t seconds as PNG bytes (None when there is none)."""
    try: r = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', '%.3f' % max(0.0, t), '-i', video, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True, timeout=60)
    except Exception: return None
    return r.stdout or None


def last_frame(video, m):
    for back in (0.04, 0.08, 0.15):
        png = frame_png(video, max(0.0, m['dur'] - back))
        if png: return png
    return None


def figure_box(png):
    """(bbox [x0, y0, x1, y1], (W, H), corner colour) of the person on the background, or (None, size, colour)."""
    import numpy as np
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert('RGB'); a = np.asarray(im).astype(int); H, W = a.shape[:2]
    cs = np.concatenate([a[:12, :12].reshape(-1, 3), a[:12, -12:].reshape(-1, 3), a[-12:, :12].reshape(-1, 3), a[-12:, -12:].reshape(-1, 3)])
    bg = np.median(cs, 0)
    fig = (((a - bg.astype(int)) ** 2).sum(2)) > 90 * 90
    ys, xs = np.where(fig)
    if not len(ys): return None, (W, H), tuple(int(v) for v in bg)
    return [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], (W, H), tuple(int(v) for v in bg)


def frame_size(aspect, res):
    """The frame the video model is given for a setting: (W, H, wide). 'adaptive' is framed as 9:16."""
    short = {'480p': 480, '720p': 720, '1080p': 1080}[res]
    r = {'9:16': (9, 16), '16:9': (16, 9), '4:3': (4, 3), '1:1': (1, 1), '3:4': (3, 4), 'adaptive': (9, 16)}[aspect]
    if r[0] <= r[1]: W, H = short, round(short * r[1] / r[0] / 2) * 2
    else: W, H = round(short * r[0] / r[1] / 2) * 2, short
    return W, H, W >= H


def aspect_res_of(w, h):
    """The nearest allowed aspect ratio and resolution name of a video of w x h pixels (an upload is not always what the model makes)."""
    import math
    best = min(('9:16', '16:9', '4:3', '1:1', '3:4'), key=lambda a: abs(math.log((w / h) / (int(a.split(':')[0]) / int(a.split(':')[1])))))
    short = min(w, h)
    return best, min(('480p', '720p', '1080p'), key=lambda r: abs(short - int(r[:-1])))


def framed_pair(first_png, last_png, aspect, res):
    """The two pictures exactly as the video model is sent them: [first, last] PNG bytes."""
    import wangen
    W, H, wide = frame_size(aspect, res)
    (a, b), _ = wangen.fit_frames([first_png, last_png], (W, H), wide)
    return a, b


def _drift(png):
    box, size, bg = figure_box(png)
    return sum(abs(bg[i] - MAGENTA[i]) for i in range(3)), bg


def _where(box, size):
    """Left, right, top and feet of a figure as shares of its frame."""
    W, H = size
    return [box[0] / W, box[2] / W, box[1] / H, box[3] / H]


def _compare(vbox, vsize, fbox, fsize):
    """Pixel offsets (in the video's own pixels) of a video picture's figure from the same figure in the picture sent: {left, right, top, feet, tall_ratio}."""
    v = _where(vbox, vsize); f = _where(fbox, fsize); W, H = vsize
    d = {'left': round((v[0] - f[0]) * W), 'right': round((v[1] - f[1]) * W), 'top': round((v[2] - f[2]) * H), 'feet': round((v[3] - f[3]) * H)}
    d['tall_ratio'] = (v[3] - v[2]) / max(1e-6, (f[3] - f[2]))
    return d


def _words_off(d, H):
    """The biggest miss in plain words, or None when the figure is where the picture put it."""
    tol = max(6, round(TOL * H)); worst = None
    for k, name in (('left', ('left', 'right')), ('right', ('left', 'right')), ('top', ('higher', 'lower')), ('feet', ('higher', 'lower'))):
        px = d[k]
        if abs(px) > tol and (worst is None or abs(px) > abs(worst[1])): worst = (k, px, name[0] if px < 0 else name[1])
    return worst and '%d px %s' % (abs(worst[1]), worst[2])


def _rows(video_png, sent_png):
    vb, vs, _ = figure_box(video_png); fb, fs, _ = figure_box(sent_png)
    if not vb: return None, 'no person was found on the video picture'
    if not fb: return None, 'no person was found on the picture that was sent'
    return _compare(vb, vs, fb, fs), None


def same_place(a_png, b_png):
    """(px offsets, why) of the person in picture b from the person in picture a, both set to the same frame; None when one has no person."""
    ab, asz, _ = figure_box(a_png); bb, bsz, _ = figure_box(b_png)
    if not ab or not bb: return None
    return _compare(bb, bsz, ab, asz)


def move_memory_mb(root, anim, part_id, this_mb, doc=None):
    """The decoded size, in megabytes, of the atlas pictures of every clip the move loads at once: this part's new clip (this_mb) plus the clips of the move's OTHER parts that
    are baked (art/clips/<id>.webp, width x height x 4 bytes). A clip two parts share counts once."""
    from PIL import Image
    try:
        slug = json.load(open(os.path.join(root, 'data', 'moves', 'index.json'), encoding='utf-8'))['anims'].get(anim, {}).get('slug')
        d = json.load(open(os.path.join(root, 'data', 'moves', (slug or re.sub(r'[:_]', '-', anim)) + '.json'), encoding='utf-8'))
    except (OSError, ValueError, KeyError): return float(this_mb)
    sec = d.get('draft') or d.get('live') or {}
    mine = None; seen = set(); total = float(this_mb)
    for p in ((sec.get('assembly') or {}).get('parts') or []):
        if p.get('id') == part_id: mine = p.get('clip'); continue
        c = p.get('clip')
        if not c or c == mine or c in seen: continue
        seen.add(c); f = os.path.join(root, 'art', 'clips', c.replace('_', '-') + '.webp')
        if os.path.exists(f):
            try: W, H = Image.open(f).size; total += W * H * 4 / 1048576
            except Exception: pass
    return total


def atlas_mb(webp):
    from PIL import Image
    W, H = Image.open(webp).size
    return W * H * 4 / 1048576


def run(video, first_png, last_png, aspect='9:16', res='720p', next_first_png=None, same_next=False, hidden=False, speed=1.0, memory=None, limit_mb=MEM_LIMIT_MB, last_part=False):
    """The checks of one take. first_png and last_png are the part's pictures (the files, not yet framed); next_first_png the next part's first picture (None for the last
    part); same_next True when the plan gives the next part the same picture this one ends on; hidden True when the plan puts a run, a flash or a cut-in between the two parts;
    memory the megabytes of the move's clips at once (None: not measured). Returns {checks: [{id, ok, say}], join: {to_next, px, checked} | None}."""
    checks = []; join = None
    m = probe(video)
    if not m: return {'checks': [{'id': 'length', 'ok': False, 'say': 'The video could not be read, so none of the checks ran.'}], 'join': None}
    H = m['h']
    try: sent_first, sent_last = framed_pair(first_png, last_png, aspect, res)
    except SystemExit as x: return {'checks': [{'id': 'first', 'ok': None, 'say': 'The pictures could not be framed the way the video model was sent them (%s), so the position checks did not run.' % str(x)[:120]}], 'join': None}
    vf = frame_png(video, 0.0); vl = last_frame(video, m)
    # first and last picture
    got = {}
    for key, vp, sp, what in (('first', vf, sent_first, 'start'), ('last', vl, sent_last, 'end')):
        if not vp: checks.append({'id': key, 'ok': None, 'say': 'The %s picture of the video could not be read.' % what}); continue
        d, why = _rows(vp, sp)
        if why: checks.append({'id': key, 'ok': False, 'say': 'The %s of the video: %s.' % (what, why)}); continue
        got[key] = d; off = _words_off(d, H)
        if off: checks.append({'id': key, 'ok': False, 'say': 'The video %s %s of where the %s picture it was given puts the person.' % ('starts' if key == 'first' else 'ends', off, 'first' if key == 'first' else 'last')})
        else: checks.append({'id': key, 'ok': True, 'say': 'The video %s on the %s picture (within %d px).' % ('starts' if key == 'first' else 'ends', 'first' if key == 'first' else 'last', max(6, round(TOL * H)))})
    # size
    if got:
        r = [got[k]['tall_ratio'] for k in ('first', 'last') if k in got]
        worst = max(r, key=lambda x: abs(x - 1)); pct = round((worst - 1) * 100)
        if abs(worst - 1) <= SIZE_TOL: checks.append({'id': 'size', 'ok': True, 'say': 'The person is the size of the picture at the start and the end (within %d percent). The cut sets the size to the game\'s.' % round(SIZE_TOL * 100)})
        else: checks.append({'id': 'size', 'ok': False, 'say': 'The person is %d percent %s than in the picture. The cut sets the start to the game\'s size, but the end is drawn at its own.' % (abs(pct), 'larger' if pct > 0 else 'smaller')})
    else: checks.append({'id': 'size', 'ok': None, 'say': 'The size was not measured.'})
    # background
    worst_off, worst_bg, worst_t = 0, MAGENTA, 0.0
    for t in (0.0, m['dur'] / 2, max(0.0, m['dur'] - 0.1)):
        png = frame_png(video, t)
        if not png: continue
        off, bg = _drift(png)
        if off >= worst_off: worst_off, worst_bg, worst_t = off, bg, t
    if worst_off <= BG_OK: checks.append({'id': 'background', 'ok': True, 'say': 'The background stays magenta (at most %d off FF00FF in three pictures; the cut follows each picture\'s own corner colour).' % worst_off})
    else: checks.append({'id': 'background', 'ok': False, 'say': 'The background drifts to %02X%02X%02X at %.1f s, far from magenta. The cut may leave a halo or cut into the person.' % (worst_bg + (worst_t,))})
    # length
    sp = float(speed or 1.0)
    checks.append({'id': 'length', 'ok': True, 'say': 'The video is %.1f s long; the part plays %.1f s%s.' % (m['dur'], m['dur'] / sp, '' if sp == 1 else ' at %gx' % sp)})
    # join to the next part
    if last_part or next_first_png is None:
        join = None
        checks.append({'id': 'join', 'ok': None, 'say': 'This is the last part: the move ends here, so there is no join to check.' if last_part else 'The next part has no first picture yet, so the join was not checked.'})
    elif hidden:
        join = {'to_next': 'hidden', 'px': 0, 'checked': True}
        checks.append({'id': 'join', 'ok': True, 'say': 'The next part happens somewhere else, so the game draws a run between the two: the join is hidden.'})
    elif not vl:
        join = None; checks.append({'id': 'join', 'ok': None, 'say': 'The last picture of the video could not be read, so the join was not checked.'})
    else:
        try: _, sent_next = framed_pair(first_png, next_first_png, aspect, res)
        except SystemExit: sent_next = None
        d = None
        if sent_next:
            vb, vs, _ = figure_box(vl); nb, ns, _ = figure_box(sent_next)
            if vb and nb: d = _compare(nb, ns, vb, vs)
        if d is None:
            join = None; checks.append({'id': 'join', 'ok': None, 'say': 'The join could not be measured (no person found).'})
        else:
            px = max(abs(d['left']), abs(d['right']), abs(d['top']), abs(d['feet'])); tol = max(6, round(TOL * H))
            if same_next and px <= tol:
                join = {'to_next': 'stand', 'px': px, 'checked': True}
                checks.append({'id': 'join', 'ok': True, 'say': 'This part ends where the next one starts: the same picture, within %d px.' % tol})
            else:
                join = {'to_next': 'jump', 'px': px, 'checked': True}
                why = 'the next part starts on a different picture' if not same_next else 'the person ends %d px from where the next part starts' % px
                checks.append({'id': 'join', 'ok': False, 'say': 'A jump of %d px between this part and the next (%s). Join them at the standing picture or hide the join behind a dash, a flash or a cut-in.' % (px, why)})
    # memory
    if memory is None: checks.append({'id': 'memory', 'ok': None, 'say': 'Phone memory was not measured.'})
    elif memory <= limit_mb: checks.append({'id': 'memory', 'ok': True, 'say': 'The move\'s clips take %.1f MB of phone memory at once (the limit is %g MB).' % (memory, limit_mb)})
    else: checks.append({'id': 'memory', 'ok': False, 'say': 'The move\'s clips take %.1f MB of phone memory at once, over the %g MB limit. Make this part shorter or its picture smaller.' % (memory, limit_mb)})
    return {'checks': checks, 'join': join}


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('video'); ap.add_argument('first'); ap.add_argument('last')
    ap.add_argument('--next'); ap.add_argument('--same', action='store_true'); ap.add_argument('--hidden', action='store_true'); ap.add_argument('--aspect', default='9:16'); ap.add_argument('--res', default='720p')
    a = ap.parse_args()
    out = run(a.video, open(a.first, 'rb').read(), open(a.last, 'rb').read(), a.aspect, a.res, open(a.next, 'rb').read() if a.next else None, a.same, a.hidden)
    for c in out['checks']: print({True: 'ok  ', False: 'FAIL', None: '--  '}[c['ok']], c['id'], c['say'])
    print('join', out['join'])
