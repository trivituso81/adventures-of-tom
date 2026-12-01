#!/usr/bin/env python3
"""tools/ship.py <tag>: ship a finished build to main in ONE push (shipfast2, 2026-11-30; plan claude/next-addendum-shipfast.md).

Run from the repo root after the work is committed and docs/CHANGES.md has the heading `## <tag> (<date>): ...`.
It never runs game tests: the session runs those before calling it.

What it does, in order:
  1. Refuses (exit 1) when the tree is dirty, a rebase or cherry-pick is unfinished, or the heading `## <tag> ` is missing.
  2. Finds the session's own commits (merge-base with origin/main, found before the fetch, or --base <sha>). A commit of the session that only
     stamps a build (build history, the stamp line of engine/main.js, ?v= tags of index.html) is dropped: the stamp is made again below.
  3. Up to --tries times: fetch the newest main, put the session's commits on top of it (cherry-pick, same result as `rebase --onto`).
     A conflict is resolved only in the known files:
       docs/CHANGES.md   keep both, the session's entry on top (line-start markers never stay)
       data/build-history.js, data/voice-index.json   take upstream
       data/board.json   merged card by card: upstream's board plus the fields and history lines this session changed and its new cards
                         (shipmerge1); taken from upstream only when that merge is not possible
       engine/main.js, index.html   take upstream when the two sides differ only in the build stamp or the ?v= tags
     Any other conflicted file: the pick is aborted, the tree goes back to where it was, the file names are printed, exit 2.
  4. bump_tags.py <tag> --base origin/main, board_check.py --push <tag>, ONE stamp commit, ONE push. A refused push (main moved)
     drops the stamp commit and goes back to step 3.
  5. Prints the pushed commit and the publish run's id.
If the rebase brought in upstream changes to a file the session also changed, the file names are printed so the session can decide to retest.
If data/board.json could not be merged and was taken from upstream, it says so: re-apply your card change and ship again.
Exit codes: 0 pushed, 1 refused or push failed, 2 conflict in an unknown file."""
import argparse, json, os, re, shutil, subprocess, sys, time

ROOT = None
CHANGES = 'docs/CHANGES.md'
BOARD = 'data/board.json'
TAKE_UP = ('data/build-history.js', 'data/voice-index.json', BOARD)
NORM = ('engine/main.js', 'index.html')
STAMP3 = ('data/build-history.js', 'engine/main.js', 'index.html')
TRAILER = re.compile(r'^(Co-Authored-By|Claude-Session):', re.I)


class Unknown(Exception):
    pass


def say(*a):
    print('ship:', *a, flush=True)


def git(*args, check=True, input=None, env=None):
    e = dict(os.environ); e.update(env or {})
    r = subprocess.run(['git'] + list(args), cwd=ROOT, capture_output=True, text=True, input=input, env=e)
    if check and r.returncode:
        raise SystemExit('ship: git %s failed: %s' % (' '.join(args), (r.stderr or r.stdout).strip()[-300:]))
    return r


def out(*args):
    return git(*args).stdout.strip()


def in_progress():
    g = out('rev-parse', '--git-dir'); g = g if os.path.isabs(g) else os.path.join(ROOT, g)
    return [n for n in ('rebase-merge', 'rebase-apply', 'CHERRY_PICK_HEAD', 'MERGE_HEAD', 'REVERT_HEAD') if os.path.exists(os.path.join(g, n))]


def norm(path, text):
    if path == 'index.html': return re.sub(r'\?v=[^"\'&\s>]+', '?v=X', text)
    if path == 'engine/main.js': return re.sub(r"(textContent=')build [^']+'", r"\1build X'", text)
    return text


HUNK = re.compile(r'^<<<<<<< [^\n]*\n(.*?)(?:^\|\|\|\|\|\|\| [^\n]*\n.*?)?^=======\n(.*?)^>>>>>>> [^\n]*\n', re.M | re.S)


def resolve_hunks(path, text, pick):
    """Replace every conflict hunk. In a cherry-pick `ours` (first block) is upstream and `theirs` (second) is the session's commit."""
    def sub(m):
        r = pick(path, m.group(2), m.group(1))
        if r is None: raise Unknown(path)
        return r
    new = HUNK.sub(sub, text)
    if re.search(r'^(<<<<<<<|>>>>>>>)', new, re.M): raise Unknown(path)
    return new


def pick_for(path):
    def both(path, mine, up): return mine + up                       # CHANGES.md: the session's entry on top
    def tags_only(path, mine, up): return up if norm(path, mine) == norm(path, up) else None
    return both if path == CHANGES else tags_only


def merge_board(path):
    """shipmerge1: the board changes with nearly every push, so a session's card change conflicts nearly every time. Instead of taking upstream
    (which dropped the shipping card's `after` and stopped the push), merge card by card: start from upstream, then for each card the session
    changed since the base, lay the session's changed fields on upstream's card (history: the session's new lines are added at the end), and add
    the session's new cards. Returns False (caller takes upstream and says so) when a side does not load or the session changed anything else."""
    try:
        base, up, mine = [json.loads(git('show', ':%d:%s' % (n, BOARD)).stdout) for n in (1, 2, 3)]
        raw_up = git('show', ':2:' + BOARD).stdout
        if any(base.get(k) != mine.get(k) for k in set(base) | set(mine) if k != 'cards'): return False
        bc = {c['id']: c for c in base['cards']}; uc = {c['id']: c for c in up['cards']}
        for c in mine['cards']:
            b = bc.get(c['id'])
            if b == c: continue
            u = uc.get(c['id'])
            if b is None:
                if u is None: up['cards'].append(c)
                continue
            if u is None: return False                      # the session changed a card upstream removed or archived
            for k in set(c) | set(b):
                if c.get(k) == b.get(k): continue
                if k == 'history':
                    u['history'] = list(u.get('history') or []) + [h for h in c.get('history') or [] if h not in (b.get('history') or []) and h not in (u.get('history') or [])]
                elif k in c: u[k] = c[k]
                else: u.pop(k, None)
        m = re.match(r'\{\n( +)"', raw_up)
        text = json.dumps(up, indent=len(m.group(1)) if m else None, ensure_ascii='\\u' in raw_up) + ('\n' if raw_up.endswith('\n') else '')
        open(path, 'w', encoding='utf-8').write(text)
        say('data/board.json: merged this build\'s card changes onto the newest board')
        return True
    except (ValueError, KeyError, TypeError, SystemExit):
        return False


def resolve_conflicts(notes):
    files = [f for f in out('diff', '--name-only', '--diff-filter=U').split('\n') if f]
    for f in files:
        p = os.path.join(ROOT, f)
        if f == BOARD and merge_board(p):
            pass
        elif f in TAKE_UP:
            if git('checkout', '--ours', '--', f, check=False).returncode: raise Unknown(f)
            if f == BOARD: notes.add(f)
        elif f == CHANGES or f in NORM:
            if not os.path.exists(p): raise Unknown(f)
            text = open(p, encoding='utf-8').read()
            open(p, 'w', encoding='utf-8').write(resolve_hunks(f, text, pick_for(f)))
        else:
            raise Unknown(f)
        git('add', '--', f)
    return files


def is_stamp_commit(sha):
    files = [f for f in out('diff-tree', '--no-commit-id', '--name-only', '-r', sha).split('\n') if f]
    if not files or not set(files) <= set(STAMP3): return False
    for f in files:
        if f in NORM:
            a = git('show', sha + '~1:' + f, check=False).stdout; b = git('show', sha + ':' + f, check=False).stdout
            if norm(f, a) != norm(f, b): return False
    return True


def put_on_top(commits, upstream, notes):
    """Detached at `upstream`, then the commits one by one. Raises Unknown(file) after aborting nothing: the caller restores."""
    git('checkout', '-q', '--detach', upstream)
    for sha in commits:
        r = git('cherry-pick', '--allow-empty', '--keep-redundant-commits', sha, check=False, env={'GIT_EDITOR': 'true'})
        if r.returncode == 0: continue
        say('conflict in %s, resolving the known files' % sha[:7])
        say('resolved: ' + ', '.join(resolve_conflicts(notes)))
        c = git('cherry-pick', '--continue', check=False, env={'GIT_EDITOR': 'true'})
        if c.returncode:
            if git('diff', '--cached', '--quiet', check=False).returncode == 0: git('cherry-pick', '--skip', check=False)
            else: raise SystemExit('ship: could not continue after resolving: ' + (c.stderr or c.stdout).strip()[-300:])
    marks = git('grep', '-n', '-E', '^(<<<<<<<|>>>>>>>)', 'HEAD', '--', CHANGES, 'index.html', 'engine/main.js', 'data/build-history.js', check=False).stdout
    if marks: raise Unknown('line-start conflict markers in ' + marks.split('\n')[0])


def restore(orig_ref, orig_sha):
    git('cherry-pick', '--abort', check=False)
    git('reset', '-q', '--hard', check=False)
    if orig_ref: git('checkout', '-q', '-f', orig_ref, check=False)
    else: git('checkout', '-q', '-f', '--detach', orig_sha, check=False)
    git('reset', '-q', '--hard', orig_sha, check=False)


def trailers_of(sha):
    return [l for l in out('log', '-1', '--format=%B', sha).split('\n') if TRAILER.match(l)]


def publish_run(sha, a):
    if a.no_run or not shutil.which('gh') or 'github.com' not in git('remote', 'get-url', a.remote, check=False).stdout: return None
    m = re.search(r'github\.com[:/]([^/]+/[^/.\s]+)', git('remote', 'get-url', a.remote).stdout)
    if not m: return None
    for _ in range(6):
        r = subprocess.run(['gh', 'api', 'repos/%s/actions/workflows/publish.yml/runs?per_page=10' % m.group(1), '--jq',
                            '.workflow_runs[]|select(.head_sha=="%s")|.id' % sha], capture_output=True, text=True, timeout=60)
        if r.returncode == 0 and r.stdout.strip(): return r.stdout.split()[0]
        time.sleep(5)
    return None


def main():
    global ROOT
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('tag'); ap.add_argument('--base'); ap.add_argument('--remote', default='origin'); ap.add_argument('--branch', default='main')
    ap.add_argument('--tries', type=int, default=6); ap.add_argument('--depth', type=int, default=50); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--no-run', action='store_true', help='do not look for the publish run')
    ap.add_argument('--root', default=os.getcwd())
    ap.add_argument('--bump', default='python3 tools/art-library/bump_tags.py {tag} --base {up}')
    ap.add_argument('--check', default='python3 tools/board_check.py --push {tag}')
    a = ap.parse_args()
    ROOT = os.path.abspath(a.root); tag = a.tag; up = '%s/%s' % (a.remote, a.branch)

    # 1. refusals
    if out('status', '--porcelain'): print('ship: the tree is not clean, commit or remove these first:\n' + out('status', '--short')); return 1
    if in_progress(): print('ship: a rebase, merge or cherry-pick is unfinished (%s): finish or abort it first' % ', '.join(in_progress())); return 1
    ch = open(os.path.join(ROOT, CHANGES), encoding='utf-8').read()
    if not re.search(r'^## %s ' % re.escape(tag), ch, re.M): print('ship: docs/CHANGES.md has no heading "## %s (" yet: write it, commit, run ship again' % tag); return 1

    # 2. the session's own commits (base found BEFORE the fetch)
    orig_sha = out('rev-parse', 'HEAD'); orig_ref = git('symbolic-ref', '-q', '--short', 'HEAD', check=False).stdout.strip() or None
    base = a.base or out('merge-base', 'HEAD', up)
    allc = [c for c in out('rev-list', '--reverse', '--no-merges', '%s..%s' % (base, orig_sha)).split('\n') if c]
    if out('rev-list', '--merges', '%s..%s' % (base, orig_sha)): print('ship: merge commits in the session range: rebase them away first'); return 1
    mine = [c for c in allc if not is_stamp_commit(c)]
    dropped = [c for c in allc if c not in mine]
    if dropped: say('dropping %d stamp commit(s) of this session, the stamp is made again: %s' % (len(dropped), ' '.join(d[:7] for d in dropped)))
    if not mine: print('ship: no commits of the session found above %s' % up); return 1
    trail = trailers_of(allc[-1] if allc else orig_sha)
    changed_mine = set(out('diff', '--name-only', base, orig_sha).split('\n')) - set(STAMP3)

    pushed = None
    for i in range(1, a.tries + 1):
        notes = set()
        r = git('fetch', '-q', '--depth', str(a.depth), a.remote, a.branch, check=False)
        if r.returncode: say('fetch failed, try %d: %s' % (i, r.stderr.strip()[-160:])); time.sleep(2); continue
        try:
            put_on_top(mine, up, notes)
        except Unknown as e:
            files = out('diff', '--name-only', '--diff-filter=U').split('\n')
            restore(orig_ref, orig_sha)
            print('ship: conflict in a file I do not resolve: %s\nResolve it yourself (rebase --onto %s %s), commit, run ship again. The tree is back where it was (%s).' % (e, up, base[:7], orig_sha[:7]))
            for f in files:
                if f: print('  ' + f)
            return 2
        theirs = set(out('diff', '--name-only', base, up).split('\n')) - set(STAMP3)
        both = sorted(f for f in (changed_mine & theirs) if f)
        for cmd in (a.bump, a.check):
            r = subprocess.run(cmd.format(tag=tag, up=up), shell=True, cwd=ROOT, capture_output=True, text=True)
            if r.returncode:
                restore(orig_ref, orig_sha)
                print('ship: "%s" failed (exit %d), nothing pushed, tree restored:\n%s' % (cmd.format(tag=tag, up=up), r.returncode, (r.stdout + r.stderr).strip()[-600:])); return 1
        if out('status', '--porcelain'):
            git('add', '-A')
            msg = '%s: stamp' % tag + ('\n\n' + '\n'.join(trail) if trail else '')
            git('commit', '-q', '-m', msg); made_stamp = True
        else: made_stamp = False
        if os.environ.get('SHIP_TEST_BEFORE_PUSH') and i == 1: subprocess.run(os.environ['SHIP_TEST_BEFORE_PUSH'], shell=True, cwd=ROOT, check=True)   # test seam: main moves here
        if a.dry_run: say('dry run: would push %s on try %d' % (out('rev-parse', '--short', 'HEAD'), i)); pushed = out('rev-parse', 'HEAD'); break
        p = git('-c', 'push.negotiate=true', 'push', a.remote, 'HEAD:' + a.branch, check=False)
        if p.returncode == 0:
            pushed = out('rev-parse', 'HEAD'); say('pushed %s on try %d' % (pushed[:7], i))
            if both: say('upstream also changed files this build changed, consider retesting: ' + ', '.join(both))
            if 'data/board.json' in notes: say('data/board.json was taken from upstream: re-apply this build\'s card change there and push it (a board commit)')
            break
        say('push refused on try %d (main moved): %s' % (i, (p.stderr or p.stdout).strip().replace('\n', ' ')[-160:]))
        if made_stamp: git('reset', '-q', '--hard', 'HEAD~1')
        time.sleep(1)
    if not pushed:
        restore(orig_ref, orig_sha); print('ship: not pushed after %d tries, the tree is back where it was' % a.tries); return 1
    if a.dry_run: restore(orig_ref, orig_sha)
    elif orig_ref: git('checkout', '-q', '-B', orig_ref, pushed)
    run = publish_run(pushed, a)
    print('ship: done. commit %s%s' % (pushed[:7], ('; publish run %s' % run) if run else '; publish run not found yet (gh run list --workflow publish.yml --limit 3)'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
