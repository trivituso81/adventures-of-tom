#!/usr/bin/env python3
"""partsflow4: the free recut of a part's clip (claude/parts-flow-plan.md sections 6 and 8).

  python3 -I tools/guidegen/recut.py <clip id> [--root REPO] [--step 1] [--fig-rows N] [--dry-run]

A part clip is cut from its video at every 2nd picture (15 a second at normal speed). Slowed to .5 the game holds each picture twice as long, which looks choppy. Asking for a
slow part must never cost a new video, so this keeps the SAME video (art/raw/clips/..., named in the clip's "Baked from" line) and cuts it again at every picture (step 1),
same first and last picture, same hit, same speed. The clip's total length does not change; only the number of pictures does (about twice as many, so about twice the phone memory:
the Assemble step says so).

Safety: before it changes anything it cuts the clip again at its OWN step in a scratch copy of the baker and compares the result with the file in the repo (the pictures' places and
the timings). A clip that does not come back the same (it was cut by hand with settings the header does not record, such as --below or --ground) is left alone and the reason is
printed. Nothing here calls a paid service. Library: recut(root, clip_id, step=1, fig_rows=None, dry_run=False) -> dict(done, why, notes, files).
Test: python3 -I tools/guidegen/recut_test.py"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))


def header(js_text):
    """The numbers the baker wrote at the top of data/clips/<id>.js."""
    m = re.search(r'// Source frames (\d+) to (\d+) of the video, every (\d+), (impact at video frame (\d+)|kind (\w+)|kind guard[^,]*), played at ([0-9.]+)x', js_text)
    if not m: return None
    h = {'first': int(m.group(1)), 'last': int(m.group(2)), 'step': int(m.group(3)), 'impact': int(m.group(5)) if m.group(5) else -1,
         'kind': 'strike' if m.group(5) else (m.group(6) or 'strike'), 'speed': float(m.group(7))}
    p = re.search(r'// Pace changes \(video frame:step:speed\): (\S+)', js_text); h['pace'] = p.group(1) if p else ''
    e = re.search(r'// Erased: a (\w+) thing from video frame (\d+) on', js_text); h['erase'] = '%s:%s' % (e.group(1), e.group(2)) if e else ''
    h['wrap'] = '// Loop plays forward only.' in js_text
    b = re.search(r'// Baked from:[^\n]*?(art/raw/\S+?\.mp4)', js_text); h['video'] = b.group(1) if b else ''
    h['stamp'] = (re.search(r'// Baked from: (.*)', js_text) or [None, ''])[1].strip()
    return h


def define(js_text):
    m = re.search(r'bclipDefine\("([^"]+)",(\{.*\})\);?\s*$', js_text.strip(), re.S)
    return json.loads(m.group(2)) if m else None


def fig_rows_of(root, owner):
    try: G = json.load(open(os.path.join(root, 'data', 'guide-anims.json'), encoding='utf-8'))['anims']
    except (OSError, ValueError): return None
    for a in G.values():
        if a.get('owner') == owner and a.get('figRows'): return float(a['figRows'])
    return None


def probe_fps(video):
    sys.path.insert(0, HERE)
    import recipe
    return recipe.probe_fps(video)


def _args(h, D, fig_rows, fps, step):
    a = ['--first', str(h['first']), '--last', str(h['last']), '--step', str(step), '--kind', h['kind'], '--impact', str(h['impact'])]
    if h['wrap']: a.append('--wrap')
    if h['pace']:   # a step of a pace change keeps its share of the new step
        a += ['--pace', ','.join('%s:%d:%s' % (f, max(1, round(int(s) * step / max(1, h['step']))), sp) for f, s, sp in (x.split(':') for x in h['pace'].split(',')))]
    if h['erase']: a += ['--erase', h['erase']]
    a += ['--fig-rows', str(fig_rows), '--speed', str(h['speed']), '--fps', str(fps), '--k', str(D.get('k', 4))]
    return a


def _bake(root, video, clip_id, owner, args, stamp):
    scratch = tempfile.mkdtemp(prefix='recut-')
    try:
        os.makedirs(os.path.join(scratch, 'tools', 'clip-bake'))
        shutil.copy(os.path.join(root, 'tools', 'clip-bake', 'bake_clip.py'), os.path.join(scratch, 'tools', 'clip-bake', 'bake_clip.py'))
        r = subprocess.run([sys.executable, '-I', os.path.join(scratch, 'tools', 'clip-bake', 'bake_clip.py'), video, clip_id, owner, *args, '--stamp', stamp], capture_output=True, text=True, cwd=scratch)
        if r.returncode: raise RuntimeError('the baker failed: ' + (r.stderr or r.stdout)[-300:])
        js = open(os.path.join(scratch, 'data', 'clips', clip_id + '.js'), encoding='utf-8').read()
        wp = open(os.path.join(scratch, 'art', 'clips', clip_id + '.webp'), 'rb').read()
        return js, wp
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def pictures_per_second(D):
    """How many pictures the clip shows a second at the speed it plays now."""
    return round(D['n'] / (D['dur'] / 1000.0), 1) if D.get('dur') else 0


def recut(root, clip_id, step=1, fig_rows=None, dry_run=False):
    jp = os.path.join(root, 'data', 'clips', clip_id.replace('-', '_') + '.js')
    if not os.path.exists(jp): jp = os.path.join(root, 'data', 'clips', clip_id.replace('_', '-') + '.js')
    if not os.path.exists(jp): return {'done': False, 'why': 'no clip file for %s' % clip_id, 'notes': [], 'files': []}
    txt = open(jp, encoding='utf-8').read(); h = header(txt); D = define(txt); cid = os.path.basename(jp)[:-3]
    if not h or not D: return {'done': False, 'why': '%s has no readable header' % cid, 'notes': [], 'files': []}
    if h['step'] <= step: return {'done': False, 'why': '%s is already cut every %d picture(s)' % (cid, h['step']), 'notes': [], 'files': [], 'same': True}
    video = os.path.join(root, h['video']) if h['video'] else ''
    if not video or not os.path.exists(video): return {'done': False, 'why': 'the video %s is not in the repo' % (h['video'] or '(none named)'), 'notes': [], 'files': []}
    fr = fig_rows or fig_rows_of(root, D['owner'])
    if not fr: return {'done': False, 'why': 'no figure height known for %s' % D['owner'], 'notes': [], 'files': []}
    fps = probe_fps(video)
    # the safety check: the clip as it is must come back from its own settings
    js0, _ = _bake(root, video, cid, D['owner'], _args(h, D, fr, fps, h['step']), h['stamp'])
    D0 = define(js0)
    if not D0 or D0['rects'] != D['rects'] or D0['ms'] != D['ms']:
        return {'done': False, 'why': '%s does not come back the same from its own settings (it was cut by hand), so it is left alone' % cid, 'notes': [], 'files': []}
    stamp = h['stamp'] + ' (recut at every %s picture)' % ('' if step == 1 else step)
    js1, wp1 = _bake(root, video, cid, D['owner'], _args(h, D, fr, fps, step), stamp)
    D1 = define(js1)
    notes = ['%s recut every %d picture: %d pictures instead of %d, %.1f a second, %d ms as before' % (cid, step, D1['n'], D['n'], pictures_per_second(D1), D1['dur'])]
    if abs(D1['dur'] - D['dur']) > 2 * len(D1['ms']): return {'done': False, 'why': 'the length changed (%d ms to %d ms)' % (D['dur'], D1['dur']), 'notes': notes, 'files': []}
    files = ['art/clips/%s.webp' % cid, 'data/clips/%s.js' % cid]
    if not dry_run:
        tag = re.search(r'\?v=([^"]+)"', txt); tag = tag.group(1) if tag else 'clip0'
        js1 = js1.replace('?v=clip0', '?v=' + tag)
        open(jp, 'w', encoding='utf-8').write(js1)
        open(os.path.join(root, 'art', 'clips', cid + '.webp'), 'wb').write(wp1)
    return {'done': True, 'why': '', 'notes': notes, 'files': files, 'n0': D['n'], 'n1': D1['n']}


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('clip'); ap.add_argument('--root', default=ROOT); ap.add_argument('--step', type=int, default=1)
    ap.add_argument('--fig-rows', type=float, default=None); ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args(argv); r = recut(a.root, a.clip, a.step, a.fig_rows, a.dry_run)
    print(('recut: ' if r['done'] else 'not recut: ') + (r['why'] or '; '.join(r['notes'])))
    return 0 if r['done'] or r.get('same') else 1


if __name__ == '__main__':
    sys.exit(main())
