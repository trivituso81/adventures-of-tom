#!/usr/bin/env python3
"""Moves every cache tag the tag check demands (Load time standing rule, CLAUDE.md), so a bake never ships stale art to a phone.

Usage: python3 tools/art-library/bump_tags.py <NEWTAG> [--base HEAD]
Runs tools/tag_check.py against --base (default HEAD, i.e. the files the bake just changed), reads each failure line and fixes it:
  - "<file> changed but still loads with ?v=<old>"        -> every literal `<file>?v=<old>` in index.html, voices.html, engine/, data/ becomes `<file>?v=<NEWTAG>`
  - "<file> changed but <NAME> is still '<old>' in <src>" -> the folder constant in <src> (ART_V, BG_V, prop V, flight v) becomes NEWTAG
A script that holds a constant must move its own tag, and main.js moves with the build stamp, so it loops until the check passes (max 6 rounds).
Also sets the title-screen stamp (`d.textContent='build ...'` in engine/main.js) to `build <NEWTAG>` and adds NEWTAG with the time now to the build history (tools/build_history.py, data/build-history.js). Prints what it changed. Exit 0 when tag_check passes."""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = os.path.join(ROOT, 'tools', 'tag_check.py')
SCAN_ROOTS = ['index.html', 'voices.html', 'bake.html', 'builds.html', 'engine', 'data']
CONST_PAT = {  # name -> (regex with one group around the value)
    'ART_V': r"(const ART_V=')([^']+)(')",
    'BG_V': r"(const BG_V=')([^']+)(')",
    'prop V': r"(const V=')([^']+)(')",
    'flight v': r'("v":")([^"]+)(")',
    'gate V': r"(const GATE_V=')([^']+)(')",
    'item art V': r"(const ITEM_ART_V=')([^']+)(')",
    'vibe art V': r"(const VIBE_ART_V=')([^']+)(')",
}

def run_check(base):
    env = dict(os.environ, TAG_BASE=base)
    r = subprocess.run([sys.executable, CHECK], capture_output=True, text=True, cwd=ROOT, env=env)
    return r.returncode, r.stdout

def source_files():
    for r in SCAN_ROOTS:
        p = os.path.join(ROOT, r)
        if os.path.isfile(p):
            yield p
        else:
            for d, dirs, fs in os.walk(p):
                if os.path.relpath(d, ROOT).startswith(os.path.join('data', 'voice')):
                    dirs[:] = []
                    continue
                for f in fs:
                    if f.endswith(('.js', '.html', '.json')) and f != 'voice-clips.js':
                        yield os.path.join(d, f)

def bump_literal(path, old, new):
    pat = re.compile(re.escape(path) + r'\?v=' + re.escape(old) + r'(?![A-Za-z0-9_.-])')
    n = 0
    for f in source_files():
        try: txt = open(f, encoding='utf-8').read()
        except (OSError, UnicodeDecodeError): continue
        t2, k = pat.subn(f'{path}?v={new}', txt)
        if k:
            open(f, 'w', encoding='utf-8').write(t2); n += k
    return n

def bump_const(name, src, new):
    if name == 'portrait V':   # portrait1: not a name to choose, a stamp of the pictures' pixels; the baker computes it
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'sprite-bake', 'bake_portraits.py'), '--stamp'], capture_output=True, text=True, cwd=ROOT)
        return 1 if r.returncode == 0 else 0
    f = os.path.join(ROOT, src)
    txt = open(f, encoding='utf-8').read()
    t2, k = re.subn(CONST_PAT[name], lambda m: m.group(1) + new + m.group(3), txt, count=1)
    if k: open(f, 'w', encoding='utf-8').write(t2)
    return k

def set_stamp(new):
    f = os.path.join(ROOT, 'engine', 'main.js')
    txt = open(f, encoding='utf-8').read()
    t2, k = re.subn(r"(d\.textContent=')build [^']*(')", lambda m: m.group(1) + 'build ' + new + m.group(2), txt, count=1)
    if k: open(f, 'w', encoding='utf-8').write(t2)
    return k

def workflows_ok(env=None):
    """guideflow1 check of the workflow files. guideflow9: a GitHub runner has no PyYAML (the first free run of guide-apply stopped here, 6 pushes in a row), and the
    files it would check were already checked by the session that pushed them (smoke.py), so on GitHub a missing PyYAML skips this check with a note. In a session it still stops.
    Returns (ok, text to print)."""
    env = dict(os.environ if env is None else env)
    wc = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'workflow_check.py')], capture_output=True, text=True, cwd=ROOT, env=env)
    out = wc.stdout.strip()
    if wc.returncode and 'PyYAML is missing' in out and env.get('GITHUB_ACTIONS'):
        return True, 'bump_tags: workflow check skipped on GitHub (no PyYAML); the session that pushed the workflow files ran it'
    return wc.returncode == 0, out if wc.returncode else ''


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a: print(__doc__); return 2
    new = a[0]
    base = 'HEAD'
    if '--base' in sys.argv: base = sys.argv[sys.argv.index('--base') + 1]
    if not re.fullmatch(r'[A-Za-z0-9_.-]+', new): print('bad tag', new); return 2
    # guideflow1: a broken workflow file must never be pushed (the startpics12 mistake)
    ok, said = workflows_ok()
    if said: print(said)
    if not ok: print('bump_tags: STOP, a workflow file is broken (fix it, then run this again)'); return 1
    log = []
    if set_stamp(new): log.append(f'stamp -> build {new}')
    # The build history Tom opens from the build label (welcome screen and menu): stamp this build with the time now.
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'build_history.py'), 'add', new], capture_output=True, text=True, cwd=ROOT)
    log.append((r.stdout + r.stderr).strip())
    for rnd in range(6):
        code, out = run_check(base)
        if code == 0:
            print('\n'.join(log)); print(out.strip())
            # board2: the build being pushed must be on a board card (a push that skips the board stops here). Bakes run by Actions have no card.
            if not os.environ.get('GITHUB_ACTIONS'):
                bc = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'board_check.py'), '--push', new], capture_output=True, text=True, cwd=ROOT)
                print(bc.stdout.strip())
                if bc.returncode: print('bump_tags: STOP, the board check failed (put this build on a card first)'); return 1
            return 0
        progressed = False
        for line in out.splitlines():
            m = re.match(r'\s+(\S+) changed but still loads with \?v=(\S+): bump its tag', line)
            if m:
                k = bump_literal(m.group(1), m.group(2), new)
                if k: log.append(f'{m.group(1)}?v={m.group(2)} -> {new} ({k} place(s))'); progressed = True
                continue
            m = re.match(r"\s+(\S+) changed but (.+?) is still '([^']*)' in (\S+): bump it", line)
            if m:
                k = bump_const(m.group(2), m.group(4), new)
                if k: log.append(f'{m.group(2)} {m.group(3)} -> {"the pictures\' pixel stamp" if m.group(2) == "portrait V" else new} in {m.group(4)}'); progressed = True
        if not progressed:
            print('\n'.join(log)); print(out.strip()); print('bump_tags: nothing more it can fix'); return 1
    print('\n'.join(log)); print('bump_tags: still failing after 6 rounds'); return 1

if __name__ == '__main__':
    sys.exit(main())
