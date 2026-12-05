#!/usr/bin/env python3
"""nighttests: fails when a *_test.py (or test.py) under tools/ is neither a row of tools/night/tests.json nor in its skip list, or a row names a missing script.
Called by tools/smoke.py so a new test cannot be forgotten. Usage: python3 tools/night/manifest_check.py [tests.json] [root]"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import limits
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'tests.json')
root = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.dirname(HERE))
d = json.load(open(path, encoding='utf-8'))
known = set(); bad = []
ids = set()
for r in d['tests']:
    if r['id'] in ids: bad.append('duplicate id ' + r['id'])
    ids.add(r['id'])
    for m in re.findall(r'tools/[\w./-]+\.(?:py|js)', r['cmd']):
        known.add(m)
        if not os.path.exists(os.path.join(root, m)): bad.append('%s: missing script %s' % (r['id'], m))
for s in d.get('skip', []):
    known.add(s['script'])
    if not s.get('why'): bad.append('skip %s has no reason' % s['script'])
for dp, _, fs in os.walk(os.path.join(root, 'tools')):
    for f in fs:
        if f.endswith('_test.py') or f == 'test.py':
            p = os.path.relpath(os.path.join(dp, f), root)
            if p not in known: bad.append('%s is not in tools/night/tests.json (add a row, or add it to skip with a reason)' % p)
# perfnightfix1: every group must finish under its 240 minute cap with a 20 percent margin: the declared minutes of a group add up to at most the budget (180),
# one row's limit is under the budget, and every group of the manifest is in the workflow's matrix (a group nobody runs is a night that never tests those rows)
by = {}
for r in d['tests']:
    by[r['group']] = by.get(r['group'], 0) + r['minutes']
    if limits.limit_seconds(r) / 60 > limits.BUDGET_MIN: bad.append('%s: limit %d minutes is over the group budget of %d' % (r['id'], limits.limit_seconds(r) / 60, limits.BUDGET_MIN))
for g, m in sorted(by.items()):
    if m > limits.BUDGET_MIN: bad.append('group %s declares %d minutes, over the budget of %d (cap %d minutes less %d percent)' % (g, m, limits.BUDGET_MIN, limits.CAP_MIN, limits.MARGIN * 100))
wf = os.path.join(root, '.github', 'workflows', 'night-tests.yml')
if os.path.exists(wf):
    mm = re.search(r'matrix:\s*\n\s*group:\s*\[([^\]]*)\]', open(wf, encoding='utf-8').read())
    inx = set(x.strip() for x in mm.group(1).split(',')) if mm else set()
    for g in sorted(by):
        if g not in inx: bad.append('group %s is not in the matrix of .github/workflows/night-tests.yml' % g)
    mt = re.search(r'timeout-minutes:\s*(\d+)', open(wf, encoding='utf-8').read())
    if mt and int(mt.group(1)) != limits.CAP_MIN: bad.append('the group job cap is %s minutes in the workflow, limits.py says %d' % (mt.group(1), limits.CAP_MIN))
if bad:
    print('night manifest FAIL:'); [print(' ', b) for b in bad]; raise SystemExit(1)
print('night manifest ok: %d rows, %d skipped' % (len(d['tests']), len(d.get('skip', []))))
