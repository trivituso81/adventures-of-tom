#!/usr/bin/env python3
"""tools/studio/compile_ledger.py (pipev2, card c-pipev2, Tom 2026-12-11): adds up the sharded fal ledger under art/ledger/ (written by tools/studio/fal_dispatch.py).

It reads, never edits: the shards are append-only and stay the record. It reports
  * spend per move and per day from art/ledger/spend/*.jsonl (every video and matting request, written by the dispatcher only), together with the rows of
    claude/studio/fal-spend.json (tools/polish/spend.py: pictures, and everything from before pipeline 2.0), so one total per move exists; an older row
    that carries the first 12 characters of a shard's job key counts once, at the shard's figure; a move over $2.00 is printed as ALERT (Tom,
    2026-12-08: tell him in the reply);
  * every job under art/ledger/jobs/ by state, with locks older than 15 minutes that never finished (a session died: its request id, if it has one, must be
    read from fal before anything is sent again);
  * leases still held, and the WIP count against the cap;
  * clip telemetry: verdicts by tier and by fault layer, how many clips each stage of the matting ladder cut out (Stage 0 free, Stage 1 hosted
    BiRefNet, Stage 2 Bria v3), Stage 2 use against the 15% allowance, and the first-pass rate.
Checks (exit 1 when one fails): a Stage 2 (Bria v3) matte job of a clip with no completed Stage 1 job, a shard row that is not valid JSON or lacks a field, a spend row whose job is not COMPLETED or FAILED in the ledger, a
COMPLETED job with a cost and no spend row, two jobs with one picture pair and endpoint, a job with more than MAX_SAME_PAIR_RUNS runs.

Usage (repo root):
  python3 -I tools/studio/compile_ledger.py [--ledger-root <dir>] [--json out.json] [--quiet]     reads the working tree's art/ledger by default
Test: python3 -I tools/studio/fal_dispatch_test.py (it compiles what it wrote)"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import fal_dispatch as FD

ALERT_USD = 2.00
SPEND_FIELDS = ['at', 'session_id', 'move', 'endpoint', 'job_key', 'usd']


def read_jsonl(path, bad):
    rows = []
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        if not line.strip(): continue
        try: rows.append(json.loads(line))
        except ValueError: bad.append('%s line %d is not valid JSON' % (os.path.basename(path), n))
    return rows


def compile_ledger(root, legacy=None):
    L = os.path.join(root, FD.LEDGER); bad = []; out = {'spend_rows': 0, 'moves': {}, 'days': {}, 'sessions': {}}
    ls = lambda d: sorted(os.path.join(L, d, n) for n in os.listdir(os.path.join(L, d))) if os.path.isdir(os.path.join(L, d)) else []
    jobs = {}
    for p in ls('jobs'):
        try: J = json.load(open(p)); jobs[J['job_key']] = J
        except (ValueError, KeyError): bad.append('%s is not a job file' % os.path.basename(p))
    spent_keys = set()
    for p in ls('spend'):
        for r in read_jsonl(p, bad):
            miss = [f for f in SPEND_FIELDS if f not in r]
            if miss: bad.append('%s: a row lacks %s' % (os.path.basename(p), ', '.join(miss))); continue
            out['spend_rows'] += 1; usd = float(r['usd']); m = out['moves'].setdefault(r['move'], {'shards_usd': 0.0, 'legacy_usd': 0.0, 'rows': 0}); m['shards_usd'] += usd; m['rows'] += 1
            out['days'][r['at'][:10]] = out['days'].get(r['at'][:10], 0.0) + usd; out['sessions'][r['session_id']] = out['sessions'].get(r['session_id'], 0.0) + usd; spent_keys.add(r['job_key'])
            J = jobs.get(r['job_key'])
            if not J: bad.append('spend row for job %s (%s) that is not in the ledger' % (r['job_key'][:12], r.get('clip_code')))
            elif J.get('state') not in ('COMPLETED', 'FAILED'): bad.append('spend row for job %s (%s) that is still %s' % (r['job_key'][:12], r.get('clip_code'), J.get('state')))
    legacy = legacy or os.path.join(root, 'claude', 'studio', 'fal-spend.json')
    if os.path.isfile(legacy):
        k12 = {k[:12] for k in spent_keys}; out['legacy_rows_also_in_shards'] = 0
        for r in json.load(open(legacy)).get('rows', []):
            if any(k in str(r.get('what', '')) for k in k12): out['legacy_rows_also_in_shards'] += 1; continue   # the same request, logged by the standing rule too: the shard's exact figure counts, once
            m = out['moves'].setdefault(r['move'], {'shards_usd': 0.0, 'legacy_usd': 0.0, 'rows': 0}); m['legacy_usd'] += float(r['usd']); m['rows'] += 1
    for k, m in out['moves'].items():
        m['shards_usd'] = FD.money(m['shards_usd']); m['legacy_usd'] = FD.money(m['legacy_usd']); m['total_usd'] = FD.money(m['shards_usd'] + m['legacy_usd']); m['alert'] = m['total_usd'] > ALERT_USD
    out['total_usd'] = FD.money(sum(m['total_usd'] for m in out['moves'].values())); out['shards_total_usd'] = FD.money(sum(m['shards_usd'] for m in out['moves'].values()))
    out['days'] = {k: FD.money(v) for k, v in sorted(out['days'].items())}; out['sessions'] = {k: FD.money(v) for k, v in sorted(out['sessions'].items())}
    # jobs
    st = {}; pairs = {}; stale = []
    for k, J in jobs.items():
        st[J.get('state', '?')] = st.get(J.get('state', '?'), 0) + 1
        pk = (J['pair']['start_sha256'], J['pair']['end_sha256'], J['pair']['endpoint_id'])
        if pk in pairs: bad.append('two jobs for one picture pair and endpoint: %s and %s' % (pairs[pk][:12], k[:12]))
        pairs[pk] = k
        if FD.job_key(*pk) != k: bad.append('job %s: its key is not the sha256 of its pair and endpoint' % k[:12])
        if int(J.get('runs', 0)) > FD.MAX_SAME_PAIR_RUNS: bad.append('job %s (%s) ran %d times: MAX_SAME_PAIR_RUNS is %d' % (k[:12], J.get('clip_code'), J['runs'], FD.MAX_SAME_PAIR_RUNS))
        if J.get('state') == 'COMPLETED' and float(J.get('result', {}).get('cost_usd') or 0) > 0 and k not in spent_keys: bad.append('job %s (%s) cost $%.4f and has no spend row' % (k[:12], J.get('clip_code'), J['result']['cost_usd']))
        if J['pair']['endpoint_id'] == FD.STAGE2:   # the matting ladder: Bria v3 only on a clip the hosted BiRefNet already cut out
            J1 = jobs.get(FD.job_key(J['pair']['start_sha256'], '', FD.STAGE1))
            if not (J1 and J1.get('state') == 'COMPLETED'): bad.append('job %s (%s) is a Stage 2 (Bria v3) matte of a clip with no completed Stage 1 (%s) job: the ladder was skipped' % (k[:12], J.get('clip_code'), FD.STAGE1))
        if J.get('state') == 'IN_FLIGHT' and (FD.now() - FD.parse(J['locked_at'])).total_seconds() > FD.LOCK_MINUTES * 60:
            stale.append({'job_key': k, 'clip_code': J.get('clip_code'), 'session_id': J.get('session_id'), 'locked_at': J['locked_at'], 'request_id': J.get('request_id')})
    out['jobs'] = {'count': len(jobs), 'by_state': st, 'stale_locks': stale}
    out['leases'] = [json.load(open(p)) for p in ls('leases')]
    w = [json.load(open(p)) for p in ls('wip')]; out['wip'] = {'custom_moves_unsigned': sum(1 for r in w if r.get('state') == 'WIRED_UNSIGNED' and r.get('kind') == 'custom_move'), 'std_kits_unsigned': sum(1 for r in w if r.get('state') == 'WIRED_UNSIGNED' and r.get('kind') == 'std_kit'),
                                                             'caps': [FD.WIP_MOVES, FD.WIP_KITS]}
    # telemetry
    T = {'clips': 0, 'by_verdict': {}, 'by_tier': {}, 'by_fault_layer': {}, 'by_failure_code': {}, 'by_matte_stage': {}, 'stage1_clips': 0, 'stage2_clips': 0, 'batches': {}}
    stage_of = lambda v: 2 if 'bria' in str(v) else (1 if 'birefnet' in str(v) or str(v).startswith('stage1') else 0)   # 'local' and 'bria_v3' are the names of pipev2's first day
    for p in ls('telemetry'):
        for r in read_jsonl(p, bad):
            miss = [f for f in FD.TELEMETRY_FIELDS if f not in r]
            if miss: bad.append('%s: a telemetry row lacks %s' % (os.path.basename(p), ', '.join(miss))); continue
            T['clips'] += 1; T['by_verdict'][r['verdict']] = T['by_verdict'].get(r['verdict'], 0) + 1
            t = T['by_tier'].setdefault(str(r['tier']), {'clips': 0, 'pass': 0, 'usd': 0.0}); t['clips'] += 1; t['pass'] += r['verdict'] == 'PASS'; t['usd'] = FD.money(t['usd'] + float(r['cost_usd'] or 0))
            if r['fault_layer']: T['by_fault_layer'][r['fault_layer']] = T['by_fault_layer'].get(r['fault_layer'], 0) + 1
            for c in (r['failure_code'] or '').split('+'):
                if c: T['by_failure_code'][c] = T['by_failure_code'].get(c, 0) + 1
            st = stage_of(r['matte_stage_used']); T['by_matte_stage'][str(st)] = T['by_matte_stage'].get(str(st), 0) + 1; T['stage1_clips'] += st == 1; T['stage2_clips'] += st == 2
            b = T['batches'].setdefault(r['batch_id'], {'clips': 0, 'pass': 0, 'stage1': 0, 'stage2': 0}); b['clips'] += 1; b['pass'] += r['verdict'] == 'PASS'; b['stage1'] += st == 1; b['stage2'] += st == 2
    T['first_pass_rate'] = round(T['by_verdict'].get('PASS', 0) / T['clips'], 3) if T['clips'] else None
    T['stage2_share'] = round(T['stage2_clips'] / T['clips'], 3) if T['clips'] else None; T['stage1_share'] = round(T['stage1_clips'] / T['clips'], 3) if T['clips'] else None
    for b, v in T['batches'].items():
        if v['clips'] and v['stage2'] > __import__('math').ceil(FD.STAGE2_SHARE * v['clips']): bad.append('batch %s: %d of %d clips used Stage 2, over the %d%% allowance of one ceiling quote' % (b, v['stage2'], v['clips'], round(100 * FD.STAGE2_SHARE)))
    out['telemetry'] = T; out['problems'] = bad
    return out


def show(o):
    print('fal ledger: $%.4f in %d shard rows; with the older fal-spend.json rows $%.4f over %d moves' % (o['shards_total_usd'], o['spend_rows'], o['total_usd'], len(o['moves'])))
    for mv, m in sorted(o['moves'].items(), key=lambda kv: -kv[1]['total_usd']):
        if m['shards_usd'] or m['alert']: print('  %-34s $%8.4f (shards $%.4f, older $%.2f)%s' % (mv, m['total_usd'], m['shards_usd'], m['legacy_usd'], '  ALERT over $%.2f: tell Tom' % ALERT_USD if m['alert'] else ''))
    j = o['jobs']; print('jobs: %d %s; stale locks: %d' % (j['count'], json.dumps(j['by_state'], sort_keys=True), len(j['stale_locks'])))
    for s in j['stale_locks']: print('  STALE %s held by %s since %s%s' % (s['clip_code'], s['session_id'], s['locked_at'], (', fal request ' + s['request_id'] + ': read it, never send again') if s['request_id'] else ', never sent'))
    print('leases held: %d ($%.4f); WIP: %d of %d custom moves, %d of %d standard kits unsigned' % (len(o['leases']), sum(float(l.get('reserved_usd', 0)) for l in o['leases']), o['wip']['custom_moves_unsigned'], FD.WIP_MOVES, o['wip']['std_kits_unsigned'], FD.WIP_KITS))
    t = o['telemetry']
    if t['clips']: print('telemetry: %d clips, first-pass rate %s, matte ladder: Stage 0 free %d, Stage 1 hosted BiRefNet %d, Stage 2 Bria v3 %d (share %s), verdicts %s, fault layers %s, codes %s' % (t['clips'], t['first_pass_rate'], t['clips'] - t['stage1_clips'] - t['stage2_clips'], t['stage1_clips'], t['stage2_clips'], t['stage2_share'], json.dumps(t['by_verdict'], sort_keys=True), json.dumps(t['by_fault_layer'], sort_keys=True), json.dumps(t['by_failure_code'], sort_keys=True)))
    else: print('telemetry: no clips yet')
    for b in o['problems']: print('PROBLEM ' + b)
    print('ledger: ' + ('PROBLEMS FOUND' if o['problems'] else 'consistent'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--ledger-root', default=ROOT); ap.add_argument('--json', default=None); ap.add_argument('--quiet', action='store_true')
    A = ap.parse_args(); o = compile_ledger(A.ledger_root)
    if A.json: json.dump(o, open(A.json, 'w'), indent=1, sort_keys=True)
    if not A.quiet: show(o)
    sys.exit(1 if o['problems'] else 0)
