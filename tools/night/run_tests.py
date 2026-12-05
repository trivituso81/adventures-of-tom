#!/usr/bin/env python3
"""nighttests: run one group of tools/night/tests.json, one row after another (never two browser tests at once on one machine).
Time rules are in tools/night/limits.py (perfnightfix1): a row's limit is 1.5 x its minutes (at least 3), a failing row declared under 10 minutes is run once
more before it counts (never after a timeout), and the group stops starting rows when its budget (180 minutes) is spent; the rows it did not start are written to
skipped-<group>.json. The group writes result-<group>.json: [{id, ok, seconds, tail, known_fail, flaky}] plus new pictures copied to <out>/shots-<group>/.
Usage: python3 tools/night/run_tests.py <group> [--out DIR] [--only id,id] [--manifest path] [--root path] [--budget MINUTES] [--min-row SECONDS]"""
import json, os, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import limits
def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
group = sys.argv[1]
out = os.path.abspath(arg('--out', '/tmp/night-out')); os.makedirs(out, exist_ok=True)
manifest = arg('--manifest', os.path.join(HERE, 'tests.json'))
root = os.path.abspath(arg('--root', os.path.dirname(os.path.dirname(HERE))))
budget = float(arg('--budget', limits.BUDGET_MIN)) * 60; min_row = float(arg('--min-row', 60)); started = time.time()
only = arg('--only'); only = set(only.split(',')) if only else None
rows = [r for r in json.load(open(manifest))['tests'] if (group == 'all' or r['group'] == group) and (not only or r['id'] in only)]
env0 = dict(os.environ)
if not env0.get('CHROMIUM'):
    import glob
    c = sorted(glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome'))
    if c: env0['CHROMIUM'] = c[0]; env0.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
for k in ('XAI_API_KEY', 'ELEVENLABS_API_KEY', 'FAL_KEY'): env0.pop(k, None)   # never a paid key in a night test
shots = os.path.join(root, 'tools', 'shots')
def pics():
    return {f: os.path.getmtime(os.path.join(shots, f)) for f in os.listdir(shots) if os.path.isfile(os.path.join(shots, f))} if os.path.isdir(shots) else {}
def once(r, remaining):
    od = os.path.join('/tmp/night', r['id']); os.makedirs(od, exist_ok=True)
    cmd = r['cmd'] + (' ' + od if r.get('outdir') else '')
    env = dict(env0); env.update(r.get('env', {}))
    lim = min(limits.limit_seconds(r), remaining); t = time.time(); timed_out = False
    try:
        p = subprocess.run(cmd, shell=True, cwd=root, env=env, capture_output=True, text=True, timeout=lim, errors='replace')
        text = (p.stdout or '') + (p.stderr or ''); ok = p.returncode == 0
        if ok and 'FAILS: [' in text and 'FAILS: []' not in text: ok = False   # these tests print FAILS: [..] and may still exit 0
    except subprocess.TimeoutExpired as e:
        text = ((e.stdout or b'').decode('utf-8', 'replace') if isinstance(e.stdout, bytes) else (e.stdout or '')) + '\nTIMEOUT after %d s' % lim; ok = False; timed_out = True
    return ok, round(time.time() - t, 1), '\n'.join(text.splitlines()[-60:]), timed_out
res = []; skipped = []
before = pics()
for r in rows:
    remaining = budget - (time.time() - started)
    if remaining < min_row:
        skipped.append(r['id']); print('SKIP %s (group budget spent)' % r['id'], flush=True); continue
    ok, sec, tail, to = once(r, remaining); flaky = False
    if not ok and limits.may_retry(r, to) and budget - (time.time() - started) >= min_row:
        ok2, sec2, tail2, _ = once(r, budget - (time.time() - started)); sec += sec2
        if ok2: ok, flaky, tail = True, True, tail + '\n--- passed on the second try ---'
        else: tail = tail2
    res.append({'id': r['id'], 'ok': ok, 'seconds': sec, 'tail': tail, 'known_fail': r.get('known_fail'), 'flaky': flaky})
    print('%-4s %6.0fs %s' % ('ok' if ok else 'FAIL', sec, r['id']), flush=True)
    json.dump(res, open(os.path.join(out, 'result-%s.json' % group), 'w'), indent=1)
after = pics(); os.makedirs(os.path.join(out, 'shots-' + group), exist_ok=True)
for f, m in after.items():
    if before.get(f) != m: shutil.copy(os.path.join(shots, f), os.path.join(out, 'shots-' + group, f))
json.dump(skipped, open(os.path.join(out, 'skipped-%s.json' % group), 'w'))
print('GROUP %s: %d rows, %d failed, %d skipped (budget), %.0f minutes' % (group, len(res), sum(1 for x in res if not x['ok']), len(skipped), (time.time() - started) / 60))
