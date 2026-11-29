#!/usr/bin/env python3
"""keepfast1 test: python3 -I tools/guidegen/keep_test.py
Saving a take sends only the new files (Tom 2026-11-28). A branch on this machine stands in for guidegen; nothing leaves it.
K1 the short way keeps what the branch had, adds the new files and merges takes.json by take number, as one commit.
K2 it does not download the old files (the old video is not among the objects it fetched).
K3 a branch that moved in between is not overwritten: the save tries again and both takes are there.
K4 when the short way cannot be used the whole-branch way still saves (KEEP_SLOW)."""
import argparse, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import keep
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)[:400]))
    if not ok: fails.append(name)
def sh(*a, cwd=None): return subprocess.run(a, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
T = tempfile.mkdtemp(prefix='keeptest-'); origin = os.path.join(T, 'origin.git'); url = 'file://' + origin
sh('git', 'init', '-q', '--bare', origin); sh('git', 'config', 'uploadpack.allowFilter', 'true', cwd=origin); sh('git', 'config', 'uploadpack.allowAnySHA1InWant', 'true', cwd=origin)
def folder(name, files, takes):
    d = os.path.join(T, name); os.makedirs(d)
    for rel, data in files.items():
        p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(data)
    json.dump({'anims': {'body:tom:idle': {'takes': takes}}}, open(os.path.join(d, 'takes.json'), 'w')); return d
def tree(): return dict(l.split('\t')[::-1] for l in sh('git', 'ls-tree', '-r', 'guidegen', cwd=origin).strip().split('\n') if l)
def takes(): return [t['n'] for t in json.loads(sh('git', 'show', 'guidegen:takes.json', cwd=origin))['anims']['body:tom:idle']['takes']]
big = os.urandom(3 * 1024 * 1024)
os.environ['KEEP_SLOW'] = '1'
rc = keep.main([folder('d1', {'takes/a/t1.mp4': big}, [{'n': 1, 'cost': 0.5}]), '--url', url]); os.environ.pop('KEEP_SLOW')
t1 = tree(); check('K4 the whole-branch way saves', rc == 0 and 'takes/a/t1.mp4' in t1 and takes() == [1], (rc, t1))
old_blob = t1['takes/a/t1.mp4'].split()[2]
# K2 first, by hand, so the fetched objects can be looked at
sha = sh('git', 'rev-parse', 'guidegen', cwd=origin).strip(); tmp = tempfile.mkdtemp(prefix='keepk2-')
a = argparse.Namespace(dir=folder('d2', {'takes/a/t2.mp4': b'new video'}, [{'n': 2, 'cost': 0.5}]), branch='guidegen', msg='m')
ok = keep.keep_fast(a, url, sha, tmp); got = sh('git', 'cat-file', '--batch-all-objects', '--batch-check', cwd=os.path.join(tmp, 'f'))
t2 = tree(); n = sh('git', 'rev-list', '--count', 'guidegen', cwd=origin).strip()
check('K1 old files kept, new file added, takes merged, one commit', ok and t2.get('takes/a/t1.mp4', '').split()[2:3] == [old_blob] and 'takes/a/t2.mp4' in t2 and takes() == [1, 2] and n == '1', (ok, list(t2), takes(), n))
check('K2 the old video was not downloaded', old_blob not in got and len(got) > 40, got[:200])
# K3 the branch moves after the save read its head: keep.main reads the head again and both takes stay
real = keep.keep_fast; state = {'n': 0}
def racing(a_, url_, sha_, tmp_):
    state['n'] += 1
    if state['n'] == 1:
        keep.keep_fast = real; os.environ['KEEP_SLOW'] = '1'; keep.main([folder('d3', {'takes/a/t3.mp4': b'three'}, [{'n': 3, 'cost': 0.5}]), '--url', url]); os.environ.pop('KEEP_SLOW'); keep.keep_fast = racing
    return real(a_, url_, sha_, tmp_)
keep.keep_fast = racing; keep.time.sleep = lambda s: None
rc = keep.main([folder('d4', {'takes/a/t4.mp4': b'four'}, [{'n': 4, 'cost': 0.5}]), '--url', url]); keep.keep_fast = real
t4 = tree(); check('K3 a branch that moved in between keeps both saves', rc == 0 and state['n'] >= 2 and takes() == [1, 2, 3, 4] and all('takes/a/t%d.mp4' % i in t4 for i in (1, 2, 3, 4)), (rc, state, takes(), list(t4)))
print('FAILS:', fails); sys.exit(1 if fails else 0)
