#!/usr/bin/env python3
"""animux2 (plan claude/animux-plan.md section 3): Edit clip. An edit is a small recipe, never a changed video.

A take is a list of pictures (D.n of its clip file, every `step` video frames of the made video). The recipe says which of those pictures play, in which order, how
often. Both the page (preview, `editSeq` in battle-guide.html) and the worker (the new video) turn the recipe into the same list of picture numbers, so what he
watched while editing is what the new take holds. tools/guidegen/edit_golden.json holds cases both sides must give word for word.

Recipe (what the page writes on a row as `edit`):
  of      the take number that was edited (the original take is never changed)
  n       how many pictures that take has
  lo, hi  the first and last picture kept (the trim; what is outside stays in the file, dimmed on the page)
  parts   [{from, to, speed, hold, name, del}] in order, covering 0..n-1 without a gap; speed is one of SPEEDS, hold is a number of pictures
          (ticks) that repeat the part's last picture, del removes the part
  hit     the picture the hit lands on (or null: the cutter finds it)
  tick    how long one picture plays on the page, in milliseconds (only used for the words)

edit_seq(recipe) -> (seq, hit_at): seq is the list of picture numbers in play order; hit_at the place in seq where the hit picture first comes up, or None.
render(...) writes the video: for every picture of seq the `step` video frames that picture stands for, in order, encoded like a made video.
Needs ffmpeg for render only."""
import json, math, os, re, shutil, subprocess, sys, tempfile

SPEEDS = (0.5, 0.75, 1, 1.5, 2, 3)
MAX_SEQ = 600
MAX_HOLD = 60


class BadRecipe(ValueError):
    pass


def _rnd(x):   # the page rounds with Math.round (halves go up); Python's round() goes to even
    return int(math.floor(x + 0.5))


def check(rc, n=None):
    """Raises BadRecipe with words for Tom, or returns the recipe with its numbers made plain."""
    try:
        r = {'of': int(rc['of']), 'n': int(rc['n']), 'lo': int(rc['lo']), 'hi': int(rc['hi']), 'hit': (None if rc.get('hit') is None else int(rc['hit'])), 'tick': float(rc.get('tick') or 0),
             'parts': [{'from': int(p['from']), 'to': int(p['to']), 'speed': float(p.get('speed', 1)), 'hold': int(p.get('hold', 0)), 'name': str(p.get('name') or '')[:40], 'del': bool(p.get('del'))} for p in rc['parts']]}
    except (KeyError, TypeError, ValueError):
        raise BadRecipe('The edit is not in a shape the cutter reads.')
    if n is not None and r['n'] != n: raise BadRecipe('The take has %d pictures now and the edit was made on %d. Open the take and edit it again.' % (n, r['n']))
    if r['n'] < 4 or not r['parts']: raise BadRecipe('There is nothing to edit here.')
    nxt = 0
    for p in r['parts']:
        if p['from'] != nxt or p['to'] < p['from'] or p['to'] >= r['n']: raise BadRecipe('The parts of the edit do not cover the clip one after the other.')
        if p['speed'] not in SPEEDS: raise BadRecipe('A part has a speed the cutter does not know.')
        if not 0 <= p['hold'] <= MAX_HOLD: raise BadRecipe('A hold is longer than the cutter allows.')
        nxt = p['to'] + 1
    if nxt != r['n']: raise BadRecipe('The parts of the edit do not cover the clip one after the other.')
    if not 0 <= r['lo'] <= r['hi'] < r['n']: raise BadRecipe('The start and end of the edit are not inside the clip.')
    seq, _ = edit_seq(r, _checked=True)
    if len(seq) < 4: raise BadRecipe('The edit keeps fewer than four pictures. Keep more of the move.')
    if len(seq) > MAX_SEQ: raise BadRecipe('The edit is longer than the cutter allows.')
    if r['hit'] is not None and r['hit'] not in seq: raise BadRecipe('The hit is on a picture that is not in the edit.')
    return r


def edit_seq(rc, _checked=False):
    r = rc if _checked else check(rc)
    seq = []
    for p in r['parts']:
        if p['del']: continue
        a, b = max(p['from'], r['lo']), min(p['to'], r['hi'])
        if a > b: continue
        cnt = b - a + 1
        m = max(1, _rnd(cnt / p['speed']))
        for j in range(m): seq.append(a + min(cnt - 1, int(math.floor(j * p['speed']))))
        seq.extend([seq[-1]] * p['hold'])
    hit_at = seq.index(r['hit']) if r['hit'] is not None and r['hit'] in seq else None
    return seq, hit_at


def words(rc):
    """A line for the take card: what was changed, in plain words."""
    r = check(rc); out = []
    cut = r['n'] - (r['hi'] - r['lo'] + 1)
    if cut: out.append('%d pictures trimmed from the ends' % cut)
    for i, p in enumerate(r['parts']):
        nm = p['name'] or 'part %d' % (i + 1)
        if p['del']: out.append('%s removed' % nm)
        else:
            if p['speed'] != 1: out.append('%s at %gx' % (nm, p['speed']))
            if p['hold']: out.append('%s held %d pictures' % (nm, p['hold']))
    return 'your edit of take %d' % r['of'] + (': ' + ', '.join(out) if out else ' (nothing changed)')


def render(src, kept, step, seq, out, fps=30.0, crf=18):
    """Writes the new video at `out`: for each picture number in seq the `step` frames of the source video that picture stands for (frames kept[i] to kept[i] + step - 1).
    Returns the number of frames written. Raises BadRecipe when the source is too short for the pictures asked for."""
    tmp = tempfile.mkdtemp(prefix='editclip-')
    try:
        fr = os.path.join(tmp, 'f'); os.makedirs(fr)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vsync', '0', os.path.join(fr, '%05d.png')], check=True)
        have = len(os.listdir(fr))
        order = []
        for i in seq:
            if not 0 <= i < len(kept): raise BadRecipe('The edit names a picture the take does not have.')
            for k in range(step):
                f = min(kept[i] + k, have - 1)
                order.append(f)
        lst = os.path.join(tmp, 'list.txt')
        with open(lst, 'w') as fh:
            for f in order: fh.write("file '%s'\nduration %.6f\n" % (os.path.join(fr, '%05d.png' % (f + 1)), 1.0 / fps))
            fh.write("file '%s'\n" % os.path.join(fr, '%05d.png' % (order[-1] + 1)))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-vf', 'fps=%g,format=yuv420p' % fps, '-frames:v', str(len(order)), '-c:v', 'libx264', '-crf', str(crf), '-preset', 'veryfast', '-an', '-movflags', '+faststart', out], check=True)
        return len(order)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    rc = json.load(open(sys.argv[1]))
    s, h = edit_seq(rc)
    print(json.dumps({'seq': s, 'hit_at': h, 'words': words(rc)}))
