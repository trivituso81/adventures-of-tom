#!/usr/bin/env python3
"""Test for tools/ship.py (shipfast2). No network: every remote is a local bare repo reached by file:// URL.
Run from anywhere:  python3 tools/ship_test.py
Cases: S1 clean push, S2 main moved with CHANGES, stamp, history and tag conflicts (both entries kept, mine on top, one stamp, tag check passes),
S3 main moves again between the rebase and the push (second try wins), S4 a conflict in an unknown file exits 2 with the tree left clean,
S5 a real change in index.html (not only tags) is not taken from upstream, S6 refusals (dirty tree, no heading, unfinished pick),
S7 a stamp commit the session already made is dropped, S8 attribution lines reach the stamp commit, S9 markers never reach a commit,
S11 a board card change of the session is merged card by card onto a board that moved (shipmerge1)."""
import os, shutil, subprocess, sys, tempfile

SHIP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ship.py')
ENV = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t', GIT_TERMINAL_PROMPT='0')
FAILS = []; N = [0]

BUMP = '''import sys, re
tag = sys.argv[1]
m = open('engine/main.js').read(); open('engine/main.js', 'w').write(re.sub(r"(textContent=')build [^']+'", r"\\1build " + tag + "'", m))
h = open('index.html').read(); open('index.html', 'w').write(re.sub(r'\\?v=[^"\\'&\\s>]+', '?v=' + tag, h))
b = open('data/build-history.js').read()
if "'%s'" % tag not in b: open('data/build-history.js', 'a').write("H.push('%s');\\n" % tag)
'''
CHECK = '''import sys, re
tag = sys.argv[1]
ok = re.search(r'^## %s ' % re.escape(tag), open('docs/CHANGES.md').read(), re.M) and ('?v=' + tag) in open('index.html').read() and ("build " + tag + "'") in open('engine/main.js').read()
print('tag check ok' if ok else 'tag check FAILED'); sys.exit(0 if ok else 1)
'''


def sh(cwd, *a, check=True):
    r = subprocess.run(['git'] + list(a), cwd=cwd, capture_output=True, text=True, env=ENV)
    if check and r.returncode: raise SystemExit('git %s failed in %s: %s' % (' '.join(a), cwd, r.stderr or r.stdout))
    return r.stdout.strip()


def ok(name, cond, why=''):
    N[0] += 1
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ': ' + str(why)[:400]))
    if not cond: FAILS.append(name)


def write(repo, files):
    for f, t in files.items():
        p = os.path.join(repo, f); os.makedirs(os.path.dirname(p) or repo, exist_ok=True); open(p, 'w').write(t)


def commit(repo, files, msg):
    write(repo, files); sh(repo, 'add', '-A'); sh(repo, 'commit', '-q', '-m', msg); return sh(repo, 'rev-parse', 'HEAD')


def world(tmp, name):
    """A bare origin with one seed commit, and a first working clone `a`."""
    bare = os.path.join(tmp, name + '.git'); sh(tmp, 'init', '-q', '--bare', '-b', 'main', bare)
    url = 'file://' + bare
    seed = os.path.join(tmp, name + '-seed'); sh(tmp, 'clone', '-q', url, seed)
    commit(seed, {
        'docs/CHANGES.md': '## seed (2026-01-01): seed\n\nseed text\n',
        'data/build-history.js': "H.push('seed');\n",
        'engine/main.js': "d.textContent='build seed';\nother();\n",
        'index.html': '<script src="a.js?v=seed"></script>\n<script src="b.js?v=seed"></script>\n',
        'other.txt': 'line1\nline2\nline3\n', 'feature.txt': 'f0\n',
        'stub/bump.py': BUMP, 'stub/check.py': CHECK}, 'seed')
    sh(seed, 'push', '-q', 'origin', 'HEAD:main')
    return bare, url


def clone(tmp, url, name):
    d = os.path.join(tmp, name); sh(tmp, 'clone', '-q', url, d); return d


def other_build(repo, tag, extra=None):
    """What another session's finished build looks like on main."""
    ch = open(os.path.join(repo, 'docs/CHANGES.md')).read()
    files = {'docs/CHANGES.md': '## %s (2026-01-02): %s\n\nbody\n\n' % (tag, tag) + ch}
    files.update(extra or {})
    write(repo, files)
    subprocess.run([sys.executable, 'stub/bump.py', tag], cwd=repo, check=True)
    sh(repo, 'add', '-A'); sh(repo, 'commit', '-q', '-m', tag + ': work and stamp'); sh(repo, 'push', '-q', 'origin', 'HEAD:main')


def session(repo, tag, files, msg='work\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_TEST'):
    ch = open(os.path.join(repo, 'docs/CHANGES.md')).read()
    f = {'docs/CHANGES.md': '## %s (2026-01-02): %s\n\nbody\n\n' % (tag, tag) + ch}; f.update(files)
    return commit(repo, f, msg)


def ship(repo, tag, env=None, *extra):
    e = dict(ENV); e.update(env or {})
    r = subprocess.run([sys.executable, SHIP, tag, '--root', repo, '--no-run', '--bump', 'python3 stub/bump.py {tag}', '--check', 'python3 stub/check.py {tag}'] + list(extra),
                       cwd=repo, capture_output=True, text=True, env=e)
    return r.returncode, r.stdout + r.stderr


def remote_file(bare, path): return sh(bare, 'show', 'main:' + path)
def remote_log(bare): return sh(bare, 'log', '--format=%s', 'main').split('\n')


def main():
    tmp = tempfile.mkdtemp(prefix='ship-test-')
    try:
        # S1 clean push
        bare, url = world(tmp, 's1'); a = clone(tmp, url, 's1a')
        session(a, 'mine', {'feature.txt': 'f1\n'})
        rc, o = ship(a, 'mine')
        ok('S1 clean push exits 0', rc == 0, o)
        ok('S1 remote has the work and ONE stamp commit on top', remote_log(bare)[:2] == ['mine: stamp', 'work'] and remote_log(bare).count('mine: stamp') == 1, remote_log(bare))
        ok('S1 remote stamp and heading are mine', "build mine'" in remote_file(bare, 'engine/main.js') and remote_file(bare, 'docs/CHANGES.md').startswith('## mine '))
        ok('S1 local branch is at the pushed commit and clean', sh(a, 'rev-parse', 'HEAD') == sh(bare, 'rev-parse', 'main') and not sh(a, 'status', '--porcelain'))
        t = sh(bare, 'log', '-1', '--format=%B', 'main')
        ok('S8 attribution lines reach the stamp commit', 'Co-Authored-By: Claude Sonnet 5.5' in t and 'Claude-Session: https://claude.ai/code/session_TEST' in t, t)

        # S2 main moved: CHANGES, stamp, history and tags all conflict
        bare, url = world(tmp, 's2'); a = clone(tmp, url, 's2a'); b = clone(tmp, url, 's2b')
        session(a, 'mine', {'feature.txt': 'f1\n'})
        other_build(b, 'other', {'other.txt': 'line1\nline2\nline3\nline4\n'})
        rc, o = ship(a, 'mine')
        ch = remote_file(bare, 'docs/CHANGES.md')
        ok('S2 ship exits 0 after a conflict', rc == 0, o)
        ok('S2 both CHANGES entries kept, mine on top', ch.index('## mine ') < ch.index('## other ') < ch.index('## seed '), ch)
        ok('S2 one stamp, mine', "build mine'" in remote_file(bare, 'engine/main.js') and remote_file(bare, 'engine/main.js').count('build ') == 1 and '?v=other' not in remote_file(bare, 'index.html'))
        h = remote_file(bare, 'data/build-history.js')
        ok('S2 build history has seed, other and mine once each', h.count("'seed'") == 1 and h.count("'other'") == 1 and h.count("'mine'") == 1, h)
        ok('S2 upstream work is kept', remote_file(bare, 'other.txt').endswith('line4') and remote_file(bare, 'feature.txt') == 'f1', remote_file(bare, 'other.txt'))
        ok('S2 tag check passed in the shipped tree', subprocess.run([sys.executable, 'stub/check.py', 'mine'], cwd=a).returncode == 0)
        ok('S2 exactly one stamp commit of mine', remote_log(bare).count('mine: stamp') == 1, remote_log(bare))
        ok('S9 no conflict marker in any commit of the remote', not sh(bare, 'grep', '-n', '-E', '^(<<<<<<<|>>>>>>>)', 'main', check=False) and all(
            not sh(bare, 'grep', '-n', '-E', '^(<<<<<<<|>>>>>>>)', c, check=False) for c in sh(bare, 'rev-list', 'main').split('\n')))
        ok('S2 it says it resolved the conflict and which shared files upstream changed', 'resolved:' in o and 'consider retesting: docs/CHANGES.md' in o, o)

        # S3 main moves again between the rebase and the push
        bare, url = world(tmp, 's3'); a = clone(tmp, url, 's3a'); c3 = clone(tmp, url, 's3c')
        session(a, 'mine', {'feature.txt': 'f1\n'})
        hook = 'cd "%s" && echo moved > moved.txt && git add -A && git commit -q -m "main moved" && git push -q origin HEAD:main' % c3
        rc, o = ship(a, 'mine', {'SHIP_TEST_BEFORE_PUSH': hook, 'GIT_AUTHOR_NAME': 't', 'GIT_COMMITTER_NAME': 't'})
        lg = remote_log(bare)
        ok('S3 second try wins', rc == 0 and 'try 2' in o and 'push refused on try 1' in o, o)
        ok('S3 the moved commit is kept and ONE stamp is on top', lg[0] == 'mine: stamp' and 'main moved' in lg and lg.count('mine: stamp') == 1, lg)

        # S4 unknown file conflict
        bare, url = world(tmp, 's4'); a = clone(tmp, url, 's4a'); b = clone(tmp, url, 's4b')
        mine = session(a, 'mine', {'other.txt': 'mine1\nline2\nline3\n'})
        other_build(b, 'other', {'other.txt': 'theirs1\nline2\nline3\n'})
        before = sh(bare, 'rev-parse', 'main')
        rc, o = ship(a, 'mine')
        ok('S4 unknown conflict exits 2 and names the file', rc == 2 and 'other.txt' in o, o)
        ok('S4 tree left clean at the original commit', sh(a, 'rev-parse', 'HEAD') == mine and not sh(a, 'status', '--porcelain') and sh(a, 'symbolic-ref', '--short', 'HEAD') == 'main', sh(a, 'status', '-sb'))
        ok('S4 nothing pushed, no pick in progress', sh(bare, 'rev-parse', 'main') == before and not os.path.exists(os.path.join(a, '.git', 'CHERRY_PICK_HEAD')))

        # S5 a real change in index.html is not taken from upstream
        bare, url = world(tmp, 's5'); a = clone(tmp, url, 's5a'); b = clone(tmp, url, 's5b')
        session(a, 'mine', {'index.html': '<script src="a.js?v=seed"></script>\n<script src="NEW.js?v=seed"></script>\n'})
        other_build(b, 'other')
        rc, o = ship(a, 'mine')
        ok('S5 a real index.html change that conflicts exits 2', rc == 2 and 'index.html' in o, o)
        ok('S5 tree clean', not sh(a, 'status', '--porcelain'))

        # S6 refusals
        bare, url = world(tmp, 's6'); a = clone(tmp, url, 's6a')
        session(a, 'mine', {'feature.txt': 'f1\n'})
        write(a, {'feature.txt': 'dirty\n'}); rc, o = ship(a, 'mine')
        ok('S6 dirty tree refused', rc == 1 and 'not clean' in o, o); sh(a, 'checkout', '--', 'feature.txt')
        rc, o = ship(a, 'nohead'); ok('S6 missing heading refused', rc == 1 and '## nohead' in o, o)
        open(os.path.join(a, '.git', 'CHERRY_PICK_HEAD'), 'w').write(sh(a, 'rev-parse', 'HEAD') + '\n')
        rc, o = ship(a, 'mine'); ok('S6 unfinished pick refused', rc == 1 and 'unfinished' in o, o)
        os.remove(os.path.join(a, '.git', 'CHERRY_PICK_HEAD'))
        ok('S6 nothing was pushed by the refusals', remote_log(bare)[0] == 'seed', remote_log(bare))

        # S7 a stamp commit the session already made is dropped
        bare, url = world(tmp, 's7'); a = clone(tmp, url, 's7a'); b = clone(tmp, url, 's7b')
        session(a, 'mine', {'feature.txt': 'f1\n'})
        subprocess.run([sys.executable, 'stub/bump.py', 'mine'], cwd=a, check=True); sh(a, 'add', '-A'); sh(a, 'commit', '-q', '-m', 'old hand stamp')
        other_build(b, 'other')
        rc, o = ship(a, 'mine')
        h = remote_file(bare, 'data/build-history.js')
        ok('S7 ship exits 0 and drops the old stamp commit', rc == 0 and 'old hand stamp' not in remote_log(bare) and 'dropping 1 stamp commit' in o, o + str(remote_log(bare)))
        ok('S7 history has mine once', h.count("'mine'") == 1 and h.count("'other'") == 1, h)

        # dry run leaves everything where it was
        bare, url = world(tmp, 's10'); a = clone(tmp, url, 's10a'); m = session(a, 'mine', {'feature.txt': 'f1\n'}); before = sh(bare, 'rev-parse', 'main')
        rc, o = ship(a, 'mine', None, '--dry-run')
        ok('S10 dry run pushes nothing and restores the tree', rc == 0 and sh(bare, 'rev-parse', 'main') == before and sh(a, 'rev-parse', 'HEAD') == m and not sh(a, 'status', '--porcelain'), o)

        # S11 (shipmerge1) the session's board card change is merged onto a board that moved, not dropped
        import json
        bare, url = world(tmp, 's11'); a0 = clone(tmp, url, 's11seed')
        brd = lambda cards: json.dumps({'version': 1, 'cards': cards}, indent=1) + '\n'
        c1 = {'id': 'c1', 'col': 'up', 'next': 'old', 'history': [{'d': '1', 't': 'made'}]}
        commit(a0, {'data/board.json': brd([c1, {'id': 'c2', 'col': 'up'}])}, 'board'); sh(a0, 'push', '-q', 'origin', 'HEAD:main')
        a = clone(tmp, url, 's11a'); b = clone(tmp, url, 's11b')
        mine1 = dict(c1, next='shipped', after='t1', history=c1['history'] + [{'d': '2', 't': 'mine'}])
        session(a, 'mine', {'feature.txt': 'f1\n', 'data/board.json': brd([mine1, {'id': 'c2', 'col': 'up'}, {'id': 't1', 'ask': 'play'}])})
        up1 = dict(c1, col='prog', history=c1['history'] + [{'d': '2', 't': 'job'}])
        other_build(b, 'other', {'data/board.json': brd([up1, {'id': 'c2', 'col': 'done'}, {'id': 'x9'}])})
        rc, o = ship(a, 'mine')
        try: got = {c['id']: c for c in json.loads(remote_file(bare, 'data/board.json'))['cards']}
        except ValueError: got = {}
        g1 = got.get('c1', {})
        ok('S11 ship exits 0 and says the board was merged', rc == 0 and 'merged this build' in o and 'taken from upstream' not in o, o)
        ok('S11 the session card keeps its after and next, and upstream\'s column', g1.get('after') == 't1' and g1.get('next') == 'shipped' and g1.get('col') == 'prog', g1)
        ok('S11 both history lines are kept, upstream\'s first', [h['t'] for h in g1.get('history', [])] == ['made', 'job', 'mine'], g1)
        ok('S11 new cards of both sides are there and an untouched card is upstream\'s', 't1' in got and 'x9' in got and got.get('c2', {}).get('col') == 'done', sorted(got))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('\nship_test: %d checks, %d failed' % (N[0], len(FAILS)))
    if FAILS: print('FAILS:', FAILS); sys.exit(1)


if __name__ == '__main__':
    main()
