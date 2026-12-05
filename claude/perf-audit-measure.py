#!/usr/bin/env python3
"""perfaudit1: re-measure the workflow numbers in claude/perf-audit.md the same way they were taken. Read only, needs gh.

  python3 -I claude/perf-audit-measure.py runs  <workflow file or id> [n=100]
      counts by result, and median, p90 and max seconds of the successful runs (run_started_at to updated_at)
  python3 -I claude/perf-audit-measure.py steps <workflow file or id> [n=8] [conclusion=success]
      median and max seconds of every step (over 2 s) of the last n runs with that result, plus the wait for a runner

Example: python3 -I claude/perf-audit-measure.py runs art-bake.yml
         python3 -I claude/perf-audit-measure.py steps board-sync.yml 10"""
import json, statistics, subprocess, sys
from datetime import datetime

REPO = 'trivituso81/adventures-of-tom'


def gh(path):
    p = subprocess.run(['gh', 'api', path], capture_output=True, text=True)
    if p.returncode:
        raise SystemExit('gh api %s failed: %s' % (path, (p.stderr or p.stdout).strip()[:200]))
    return json.loads(p.stdout)


def ts(s):
    return datetime.fromisoformat(s.replace('Z', '+00:00'))


def runs_of(wf, n):
    out, page = [], 1
    while len(out) < n:
        got = gh('repos/%s/actions/workflows/%s/runs?per_page=100&page=%d' % (REPO, wf, page)).get('workflow_runs', [])
        if not got:
            break
        out += got
        page += 1
    return out[:n]


def pct(a, p):
    a = sorted(a)
    return a[min(len(a) - 1, int(len(a) * p))] if a else 0


def cmd_runs(wf, n):
    runs = runs_of(wf, n)
    done = [r for r in runs if r['status'] == 'completed']
    by = {}
    for r in done:
        by[r['conclusion']] = by.get(r['conclusion'], 0) + 1
    ok = [(ts(r['updated_at']) - ts(r['run_started_at'])).total_seconds() for r in done if r['conclusion'] == 'success']
    ev = {}
    for r in runs:
        ev[r['event']] = ev.get(r['event'], 0) + 1
    span = (ts(runs[0]['created_at']) - ts(runs[-1]['created_at'])).total_seconds() / 3600 if len(runs) > 1 else 0
    print('%s: %d runs over %.1f h, results %s, events %s' % (wf, len(runs), span, by, ev))
    if ok:
        print('  successful: median %.0f s, p90 %.0f s, max %.0f s' % (statistics.median(ok), pct(ok, .9), max(ok)))


def cmd_steps(wf, n, concl):
    sel = [r for r in runs_of(wf, 100) if r['conclusion'] == concl][:n]
    agg = {}
    for r in sel:
        for j in gh('repos/%s/actions/runs/%d/jobs?per_page=100' % (REPO, r['id'])).get('jobs', []):
            if j.get('started_at') and j.get('created_at'):
                agg.setdefault((j['name'], 0, '(wait for a runner)'), []).append((ts(j['started_at']) - ts(j['created_at'])).total_seconds())
            for s in j.get('steps', []):
                if s.get('started_at') and s.get('completed_at'):
                    agg.setdefault((j['name'], s['number'], s['name']), []).append((ts(s['completed_at']) - ts(s['started_at'])).total_seconds())
    print('%s [%s] last %d runs' % (wf, concl, len(sel)))
    for k in sorted(agg):
        v = agg[k]
        if max(v) < 2:
            continue
        print('  %-18s #%-2d %-58s median %5.0f s  max %5.0f s  n=%d' % (k[0][:18], k[1], k[2][:58], statistics.median(v), max(v), len(v)))


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'runs':
        cmd_runs(a[1], int(a[2]) if len(a) > 2 else 100)
    elif len(a) >= 2 and a[0] == 'steps':
        cmd_steps(a[1], int(a[2]) if len(a) > 2 else 8, a[3] if len(a) > 3 else 'success')
    else:
        print(__doc__)
        raise SystemExit(2)
