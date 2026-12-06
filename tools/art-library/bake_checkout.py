#!/usr/bin/env python3
"""perfartbake1: what the art-bake job needs from git, in one place (the workflow calls it; bake_checkout_test.py proves it).

The job checks out depth 1 with a sparse, non-cone tree (everything but art/raw, data/voice and claude, the way publish.yml does), then:

  wait   --before <sha> [--ceiling 25]
         Poll main once a second until every art/raw file the push added is named in data/art-prompts.json (the approval record,
         which the Library commits about 4 s after the picture), then leave HEAD on that newest main. Gives up at the ceiling and
         goes on, exactly as the old `sleep 25` did, so the worst case is unchanged. Prints how long it waited.
  paths  --before <sha>
         Print the art/raw files the bake may read, one per line: the files changed since <sha>, the newest approved file of every
         clip, stage object and start picture entry (the catch-up passes of art_bake.py look at them) and the video a clip json names.
  sparse --before <sha> [--files a,b]
         `paths`, then add them to the sparse checkout. A listed file that does not exist after that is an error (loud, never baked wrong).

History needed (the least): the push's before commit and HEAD, both depth 1 (a diff of two trees). tools/tag_check.py runs with
TAG_BASE=HEAD and reads only HEAD's tree."""
import json, os, subprocess, sys, time

ROOT = os.getcwd()   # the workflow runs it at the root of the checkout
PRM = 'data/art-prompts.json'

def git(*a, check=False):
    r = subprocess.run(['git', '-C', ROOT] + list(a), capture_output=True, text=True)
    if check and r.returncode: raise SystemExit(f'FAILED: git {" ".join(a)}\n{r.stdout}\n{r.stderr}')
    return r

def need_before(before):
    if not before.strip('0'): return 'HEAD~1'   # first push of a branch, or a run started by hand
    if git('cat-file', '-e', before + '^{commit}').returncode: git('fetch', '--no-tags', '--depth=1', 'origin', before, check=True)
    return before

def changed_raw(before):
    b = need_before(before)
    if b == 'HEAD~1' and git('rev-parse', '--verify', '-q', 'HEAD~1').returncode: git('fetch', '--no-tags', '--deepen=1', 'origin', check=True)
    return [p for p in git('diff', '--name-only', b, 'HEAD').stdout.split('\n') if p.startswith('art/raw/')]

def named(files, text):
    """Every file is the file or path of some version of some entry."""
    try: es = json.loads(text)['entries']
    except Exception: return False
    have = {v.get('file') or v.get('path') for e in es for v in (e.get('versions') or [])}
    return all(f in have for f in files)

def wait(before, ceiling):
    t0 = time.time(); files = changed_raw(before)   # the files of the push itself, from before to the commit this run started on
    ok = not files
    while not ok:
        r = git('fetch', '--no-tags', '--depth=1', 'origin', 'main'); 
        if r.returncode == 0:
            t = git('show', f'FETCH_HEAD:{PRM}')
            if t.returncode == 0 and named(files, t.stdout): ok = True; break
        if time.time() - t0 >= ceiling: break
        time.sleep(1)
    git('fetch', '--no-tags', '--depth=1', 'origin', 'main', check=True)
    git('checkout', '-q', '-B', 'main', 'FETCH_HEAD', check=True)
    print(f'bake_checkout: record {"found" if ok else "NOT found (ceiling)"} after {time.time() - t0:.1f} s; files {files}')

def paths(before):
    out = set(changed_raw(before))
    es = json.load(open(os.path.join(ROOT, PRM), encoding='utf-8'))['entries']
    for e in es:
        vs = e.get('versions') or []
        if e.get('status') != 'approved' or not vs: continue
        if e.get('clip') or e.get('stage') or e.get('startpic'):
            p = vs[-1].get('file') or vs[-1].get('path')
            if p: out.add(p)
    for p in list(out):
        if p.startswith('art/raw/clips/') and p.endswith('.json'):
            git('sparse-checkout', 'add', '/' + p)   # the json is read for its `src` video
            try: d = json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
            except Exception: continue
            if isinstance(d, dict) and str(d.get('src', '')).startswith('art/raw/'): out.add(d['src'])
    return sorted(p for p in out if p.startswith('art/raw/'))

def sparse(before, files=()):
    ps = sorted(set(paths(before)) | {p for p in files if p.startswith('art/raw/')})
    if ps: git('sparse-checkout', 'add', *['/' + p for p in ps], check=True)
    # a path the push changed must exist unless the push deleted it
    gone = [p for p in (list(files) or changed_raw(before)) if not os.path.exists(os.path.join(ROOT, p)) and git('cat-file', '-e', 'HEAD:' + p).returncode == 0]
    if gone: raise SystemExit(f'bake_checkout: files in the tree but missing after the sparse checkout: {gone}')
    print(f'bake_checkout: {len(ps)} art/raw files added to the checkout')

if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else ''
    before = a[a.index('--before') + 1] if '--before' in a else ''
    if cmd == 'wait': wait(before, float(a[a.index('--ceiling') + 1]) if '--ceiling' in a else 25)
    elif cmd == 'paths': print('\n'.join(paths(before)))
    elif cmd == 'sparse': sparse(before, [p for p in (a[a.index('--files') + 1].split(',') if '--files' in a else []) if p])
    else: raise SystemExit(__doc__)
