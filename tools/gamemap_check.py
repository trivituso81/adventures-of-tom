#!/usr/bin/env python3
"""Checks data/gamemap.json (the ADMIN > GAME MAP data, plan claude/gamemap-plan.md, card c-gamemap1).
Run: python3 tools/gamemap_check.py [path]      prints 'gamemap ok (N threads)' or the problems and exits 1.
Also imported by tools/board_check.py (thread ids, the `thread` field of a board card) and tools/gamemap_test.py.

Rules: pillars, parts and threads have unique ids; a part names a pillar and a steps ladder that exists; a thread names a part; status is backlog, active, paused or done;
a stage is 0 to 4 and only on a thread of a pillar with a percent (Tools has none); a thread with a stage is done exactly when its stage is 4; a part has at least one thread;
at most `limit` threads are Active; no em dashes in any text."""
import json, os, re, sys
STATUSES = ('backlog', 'active', 'paused', 'done')
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, '..', 'data', 'gamemap.json')

def is_int(x): return isinstance(x, int) and not isinstance(x, bool)

def check_doc(d):
    bad = []
    if not isinstance(d, dict): return ['gamemap: the file is not an object']
    steps = d.get('steps')
    if not (isinstance(steps, dict) and steps and all(isinstance(v, list) and len(v) == 5 and all(isinstance(s, str) and s for s in v) for v in steps.values())):
        bad.append('gamemap: steps is a table of ladders, each with five names')
        steps = {}
    lim = d.get('limit')
    if not (is_int(lim) and lim >= 1): bad.append('gamemap: limit is a whole number of 1 or more')
    if not (is_int(d.get('quiet_hours')) and d['quiet_hours'] >= 1): bad.append('gamemap: quiet_hours is a whole number of 1 or more')
    pillars = {}
    for p in d.get('pillars') or []:
        if not (isinstance(p, dict) and p.get('id') and p.get('name') and isinstance(p.get('pct'), bool)): bad.append('gamemap: a pillar needs id, name and pct (true or false): %r' % (p,)); continue
        if p['id'] in pillars: bad.append('gamemap: duplicate pillar id %s' % p['id'])
        pillars[p['id']] = p
    if not pillars: bad.append('gamemap: no pillars')
    parts = {}
    for p in d.get('parts') or []:
        if not (isinstance(p, dict) and p.get('id') and p.get('name') and p.get('pillar')): bad.append('gamemap: a part needs id, name and pillar: %r' % (p,)); continue
        if p['id'] in parts: bad.append('gamemap: duplicate part id %s' % p['id'])
        parts[p['id']] = p
        if p['pillar'] not in pillars: bad.append('gamemap: part %s names pillar %r, which does not exist' % (p['id'], p['pillar']))
        if pillars.get(p['pillar'], {}).get('pct') and p.get('steps') not in steps: bad.append('gamemap: part %s needs steps naming a ladder in `steps` (%s)' % (p['id'], ', '.join(steps)))
    seen = set(); per_part = {}; active = 0
    for t in d.get('threads') or []:
        n = t.get('id') if isinstance(t, dict) else None
        if not (n and t.get('name') and t.get('part')): bad.append('gamemap: a thread needs id, name and part: %r' % (t,)); continue
        if n in seen: bad.append('gamemap: duplicate thread id %s' % n)
        seen.add(n)
        if t['part'] not in parts: bad.append('gamemap: thread %s names part %r, which does not exist' % (n, t['part'])); continue
        per_part[t['part']] = per_part.get(t['part'], 0) + 1
        pil = pillars.get(parts[t['part']]['pillar']) or {}
        if t.get('status') not in STATUSES: bad.append('gamemap: thread %s status %r is not one of %s' % (n, t.get('status'), ', '.join(STATUSES)))
        if t.get('status') == 'active': active += 1
        if 'stage' in t:
            if not (is_int(t['stage']) and 0 <= t['stage'] <= 4): bad.append('gamemap: thread %s stage is 0 to 4' % n)
            elif not pil.get('pct'): bad.append('gamemap: thread %s is in a pillar with no percent, so it has no stage' % n)
            elif (t.get('status') == 'done') != (t['stage'] == 4): bad.append('gamemap: thread %s is done exactly when its stage is 4 (status %s, stage %s)' % (n, t.get('status'), t['stage']))
        if t.get('by') not in (None, 'claude', 'tom'): bad.append('gamemap: thread %s `by` is claude or tom' % n)
    for pid in parts:
        if not per_part.get(pid): bad.append('gamemap: part %s has no thread' % pid)
    if is_int(lim) and active > lim: bad.append('gamemap: %d threads are Active and the limit is %d' % (active, lim))
    if '\u2014' in json.dumps(d, ensure_ascii=False): bad.append('gamemap: em dash in text')
    return bad

def thread_ids(path=None):
    """The set of thread ids, or None when the file is missing or unreadable."""
    try: return {t['id'] for t in json.load(open(path or DEFAULT, encoding='utf-8')).get('threads', [])}
    except Exception: return None

if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    try: doc = json.load(open(path, encoding='utf-8'))
    except Exception as e: print('gamemap FAIL: cannot read %s: %s' % (path, e)); raise SystemExit(1)
    bad = check_doc(doc)
    if bad: print('gamemap FAIL:'); [print('  ' + b) for b in bad]; raise SystemExit(1)
    print('gamemap ok (%d threads)' % len(doc['threads']))
