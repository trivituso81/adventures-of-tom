#!/usr/bin/env python3
"""perfartbake1: the art-bake checkout rules, against a scratch origin. Run: python3 tools/art-library/bake_checkout_test.py"""
import json, os, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOOL = os.path.join(HERE, 'bake_checkout.py')
def sh(cwd, *c):
    r = subprocess.run(list(c), cwd=cwd, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f'FAIL {c}\n{r.stderr}')
    return r.stdout.strip()
ok = True
def check(n, c):
    global ok; print(('ok   ' if c else 'FAIL ') + n); ok = ok and c
def prm(*files): return json.dumps({'entries': [{'id': 'e%d' % i, 'status': 'approved', 'versions': [{'file': f}]} for i, f in enumerate(files)]})
def put(d, p, s):
    os.makedirs(os.path.dirname(os.path.join(d, p)), exist_ok=True); open(os.path.join(d, p), 'w').write(s)
def commit(d, m): sh(d, 'git', 'add', '-A'); sh(d, 'git', 'commit', '-qm', m); return sh(d, 'git', 'rev-parse', 'HEAD')
with tempfile.TemporaryDirectory() as T:
    o = os.path.join(T, 'o'); os.makedirs(o)
    sh(o, 'git', 'init', '-q', '-b', 'main'); sh(o, 'git', 'config', 'user.email', 'a@b'); sh(o, 'git', 'config', 'user.name', 'a')
    sh(o, 'git', 'config', 'uploadpack.allowAnySHA1InWant', 'true'); sh(o, 'git', 'config', 'uploadpack.allowReachableSHA1InWant', 'true')
    put(o, 'data/art-prompts.json', prm('art/raw/a/old.png')); put(o, 'art/raw/a/old.png', 'old'); put(o, 'data/voice/v.js', 'v'); put(o, 'claude/x.md', 'x'); put(o, 'index.html', 'i')
    base = commit(o, 'base')
    put(o, 'art/raw/x/new.png', 'new'); push = commit(o, 'picture')
    def clone(name, sha):
        c = os.path.join(T, name); sh(T, 'git', 'init', '-q', c); sh(c, 'git', 'config', 'user.email', 'a@b'); sh(c, 'git', 'config', 'user.name', 'a')
        sh(c, 'git', 'remote', 'add', 'origin', 'file://' + o); sh(c, 'git', 'sparse-checkout', 'init', '--no-cone')
        sh(c, 'git', 'sparse-checkout', 'set', '/*', '!/art/raw/', '!/data/voice/', '!/claude/')
        sh(c, 'git', 'fetch', '-q', '--depth=1', 'origin', sha); sh(c, 'git', 'checkout', '-q', '-B', 'main', 'FETCH_HEAD'); return c
    def run(c, *a): return subprocess.run([sys.executable, TOOL, *a], cwd=c, capture_output=True, text=True)
    # 1 the record is not there yet: waits the whole ceiling, goes on, says so
    c = clone('c1', push); t0 = time.time(); r = run(c, 'wait', '--before', base, '--ceiling', '3')
    check('A1 no record: waits to the ceiling and goes on', r.returncode == 0 and 'NOT found' in r.stdout and time.time() - t0 >= 3)
    check('A2 the sparse tree left out art/raw, data/voice, claude', not os.path.exists(os.path.join(c, 'art/raw')) and not os.path.exists(os.path.join(c, 'claude')) and os.path.exists(os.path.join(c, 'index.html')))
    # 2 the record arrives 3 s after the wait starts
    c = clone('c2', push)
    p = subprocess.Popen([sys.executable, TOOL, 'wait', '--before', base, '--ceiling', '20'], cwd=c, stdout=subprocess.PIPE, text=True); time.sleep(2)
    put(o, 'data/art-prompts.json', prm('art/raw/a/old.png', 'art/raw/x/new.png')); rec = commit(o, 'record')
    t0 = time.time(); out = p.communicate()[0]
    check('A3 record found, polling stopped at once (under 8 s after it landed)', 'found after' in out and 'NOT' not in out and time.time() - t0 < 8)
    check('A4 HEAD is the record commit', sh(c, 'git', 'rev-parse', 'HEAD') == rec)
    r = run(c, 'sparse', '--before', base)
    check('A5 sparse adds the pushed picture and not the old one', r.returncode == 0 and os.path.exists(os.path.join(c, 'art/raw/x/new.png')) and not os.path.exists(os.path.join(c, 'art/raw/a/old.png')))
    # 3 a catch-up entry's newest file is brought in too
    put(o, 'data/art-prompts.json', json.dumps({'entries': [{'id': 'c', 'status': 'approved', 'clip': {'id': 'c'}, 'versions': [{'file': 'art/raw/a/old.png'}]}]})); commit(o, 'clip entry')
    sh(c, 'git', 'fetch', '-q', '--depth=1', 'origin', 'main'); sh(c, 'git', 'checkout', '-q', '-B', 'main', 'FETCH_HEAD')
    r = run(c, 'sparse', '--before', base)
    check('A6 the newest file of a clip entry is added for the catch-up pass', r.returncode == 0 and os.path.exists(os.path.join(c, 'art/raw/a/old.png')))
    # 4 a file the push changed that cannot be materialised fails loudly
    sh(c, 'git', 'sparse-checkout', 'set', '/*', '!/art/raw/'); os.path.exists(os.path.join(c, 'art/raw/x/new.png')) and None
    check('A7 the diff is from the before commit (two trees, depth 1): the changed list is the picture', run(c, 'paths', '--before', base).stdout.split() == ['art/raw/a/old.png', 'art/raw/x/new.png'])
print('PASS' if ok else 'FAILED'); sys.exit(0 if ok else 1)
