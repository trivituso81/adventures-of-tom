#!/usr/bin/env python3
"""pipev2 test of tools/studio/fal_dispatch.py and compile_ledger.py. No network, no fal, $0.00: a folder and two throwaway git clones stand in for main.
Run (repo root): python3 -I tools/studio/fal_dispatch_test.py     prints FAILS: [] when all pass"""
import contextlib, datetime, io, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fal_dispatch as FD, compile_ledger as CL

fails = []
def check(name, ok, extra=''):
    print(('ok   ' if ok else 'FAIL ') + name + ((' ' + str(extra)[:300]) if (extra != '' and not ok) else ''), flush=True)
    if not ok: fails.append(name)
def quiet(fn, *a, **k):
    """Runs fn; returns (value, exit code or None, printed text)."""
    buf = io.StringIO(); code = None; val = None
    with contextlib.redirect_stdout(buf):
        try: val = fn(*a, **k)
        except SystemExit as e: code = e.code if e.code is not None else 0
    return val, code, buf.getvalue()

T = tempfile.mkdtemp(prefix='fdt_')
def pic(name, data):
    p = os.path.join(T, name); open(p, 'wb').write(data); return p
A, B_, C, D = pic('a.png', b'start-a'), pic('b.png', b'end-b'), pic('c.png', b'end-c'), pic('d.png', b'end-d')
H3, TURBO = 'minimax/h3-max/image-to-video', 'minimax/h3-max-turbo/image-to-video'
def batch(bid, jobs, kind='custom', **kw):
    p = os.path.join(T, bid + '.json'); json.dump(dict({'batch_id': bid, 'kind': kind, 'char': 'tom', 'jobs': jobs}, **kw), open(p, 'w')); return FD.load_batch(p)
def job(code, start, end, ep=H3, move='move_one', s=0.92, prompt='p'): return {'clip_code': code, 'move': move, 'endpoint': ep, 'start': start, 'end': end, 'duration_s': s, 'resolution': '768P', 'seed': 1, 'prompt': prompt}

# ---- prices and keys
check('h3-max 0.92 s at 768P is $0.0736', FD.money(FD.price(H3, '768P') * 0.92) == 0.0736)
check('turbo 0.92 s at 768P is $0.0368', FD.money(FD.price(TURBO, '768P') * 0.92) == 0.0368)
check('the job key is the sha256 of start, end and endpoint', FD.job_key('x', 'y', H3) != FD.job_key('x', 'y', TURBO) and FD.job_key('x', 'y', H3) == FD.job_key('x', 'y', H3) and len(FD.job_key('x', 'y', H3)) == 64)
_, code, _ = quiet(FD.price, 'nobody/unknown', '')
check('an endpoint with no price on file is refused', code not in (None, 0))

# ---- the bake-off quote: 3 pairs x 2 endpoints x 0.92 s, no Stage 2 allowance
S = FD.DirStore(os.path.join(T, 'main1'))
BO = batch('bakeoff1', [job('p%d-%s' % (i, 'max' if ep == H3 else 'turbo'), A, e, ep, 'bakeoff') for i, e in enumerate((B_, C, D), 1) for ep in (H3, TURBO)], kind='bakeoff')
rows, Sm, ref = FD.plan(S, BO)
check('bake-off: six SEND rows, no refusal', [r['action'] for r in rows] == ['SEND'] * 6 and not ref, ref)
check('bake-off: the quote is exactly $0.3312 and carries no Stage 2 allowance', Sm['bridges_usd'] == 0.3312 and Sm['stage2_allowance_usd'] == 0 and Sm['ceiling_usd'] == 0.3312, Sm)
check('bake-off: the balance needed free is the quote x 1.10 ($0.3643)', Sm['lease_needed_usd'] == 0.3643, Sm)

# ---- reserve, sent, complete, reuse
B1 = batch('b1', [job('c1', A, B_), job('c2', A, C)])
rows, Sm, ref = FD.plan(S, B1)
check('custom batch: 2 bridges $0.1472 plus a Stage 2 allowance of 1 clip (15% rounded up) at its worst length $0.081', Sm['bridges_usd'] == 0.1472 and Sm['stage2_allowance_clips'] == 1 and Sm['stage2_allowance_usd'] == 0.081 and Sm['ceiling_usd'] == 0.2282, Sm)
_, code, out = quiet(FD.cmd_reserve, S, B1, 'sess-A', 0.24)
check('balance gate: $0.24 does not cover ceiling x 1.10 ($0.2510): refused, nothing locked', code == 2 and 'balance gate' in out and not S.ls('art/ledger/jobs'), out)
_, code, out = quiet(FD.cmd_reserve, S, B1, 'sess-A', 5.00)
k1, k2 = B1['jobs'][0]['job_key'], B1['jobs'][1]['job_key']
J = FD.jload(S, 'art/ledger/jobs/%s.json' % k1)
check('reserve: both locks IN_FLIGHT and the lease on file', code is None and J['state'] == 'IN_FLIGHT' and J['session_id'] == 'sess-A' and FD.jload(S, 'art/ledger/leases/sess-A.json')['reserved_usd'] == 0.251, out)
rows, _, ref = FD.plan(S, B1, 'sess-B')
check('another session inside 15 minutes: BLOCKED, batch refused', all(r['action'] == 'BLOCKED' for r in rows) and len(ref) == 2, ref)
_, code, out = quiet(FD.cmd_reserve, S, B1, 'sess-B', 5.00)
check('another session cannot reserve the same pairs', code == 2)
_, code, out = quiet(FD.cmd_reserve, S, batch('b2', [job('x1', B_, C)]), 'sess-B', 0.40)
check('leases: $0.40 less the other session\'s $0.2510 lease is too little for a new $0.1701 need', code == 2 and 'other sessions' in out, out)
quiet(FD.cmd_sent, S, k1, 'sess-A', 'req-111')
rows, _, _ = FD.plan(S, B1, 'sess-C', at=FD.now() + datetime.timedelta(minutes=40))
check('a lock with a fal request id is RECOVERED, never sent again, even after 15 minutes', rows[0]['action'] == 'RECOVER' and rows[0]['request_id'] == 'req-111', rows[0])
check('a lock older than 15 minutes that never reached fal may be sent by the next session', rows[1]['action'] == 'SEND', rows[1])
out1 = pic('c1.mp4', b'video-1')
_, code, out = quiet(FD.cmd_complete, S, k1, 'sess-A', 0.0736, out1, 'req-111', 'https://v/1')
J = FD.jload(S, 'art/ledger/jobs/%s.json' % k1); shards = S.ls('art/ledger/spend')
check('complete: COMPLETED with the file hash, one run, one shard named <time>_<session>_<move>.jsonl', J['state'] == 'COMPLETED' and J['runs'] == 1 and J['result']['out_sha256'] == FD.sha_file(out1) and len(shards) == 1 and shards[0].endswith('_sess-A_move_one.jsonl'), shards)
_, code, _ = quiet(FD.cmd_complete, S, k2, 'sess-B', 0.0736, out1)
check('a session cannot complete a job another session holds', code not in (None, 0))
quiet(FD.cmd_complete, S, k2, 'sess-A', 0.0736, pic('c2.mp4', b'video-2'))
check('the second clip of the session and move appends to the SAME shard', len(S.ls('art/ledger/spend')) == 1 and len(S.read(S.ls('art/ledger/spend')[0]).decode().strip().split('\n')) == 2)
check('spent_on reads the shards: $0.1472 on the move', FD.spent_on(S, 'move_one') == 0.1472)
rows, Sm, ref = FD.plan(S, batch('b3', [job('c1again', A, B_, prompt='other words')]), 'sess-Z')
check('the same pair again, even with other words: REUSE at $0.00, with the note that a new try needs a changed picture', rows[0]['action'] == 'REUSE' and Sm['ceiling_usd'] == 0 and 'changed picture' in rows[0].get('note', ''), rows[0])
rows, Sm, ref = FD.plan(S, batch('b4', [job('c1turbo', A, B_, TURBO)]), 'sess-Z')
check('the same pair on ANOTHER endpoint is a new job (the bake-off)', rows[0]['action'] == 'SEND')
quiet(FD.cmd_release, S, 'sess-A')
check('release clears the lease', S.read('art/ledger/leases/sess-A.json') is None)

# ---- a failed run counts as the pair's run: no blind re-roll
S2 = FD.DirStore(os.path.join(T, 'main2')); Bf = batch('bf', [job('f1', A, D)]); kf = Bf['jobs'][0]['job_key']
quiet(FD.cmd_reserve, S2, Bf, 's1', 9); quiet(FD.cmd_sent, S2, kf, 's1', 'req-9'); quiet(FD.cmd_complete, S2, kf, 's1', 0.0736, None, failed_why='arms cross the face')
rows, _, ref = FD.plan(S2, Bf, 's2')
check('MAX_SAME_PAIR_RUNS = 1: a pair whose one run failed is BLOCKED, the refusal says change a picture', FD.MAX_SAME_PAIR_RUNS == 1 and rows[0]['action'] == 'BLOCKED' and 'change a picture' in ref[0], ref)
rows, _, ref = FD.plan(S2, batch('bd', [job('d1', A, B_), job('d2', A, B_)]), 's2')
check('two jobs with one pair in one batch are refused', any('same picture pair' in x for x in ref), ref)

# ---- caps and the quantum
rows, Sm, ref = FD.plan(S2, batch('bq', [job('long', B_, C, s=1.84)]), 's2')
check('a bridge that is not asked at 0.92 s is refused (quantum) and is over the $0.16 clip cap', any('quantum' in x for x in ref) and any('clip cap' in x for x in ref), ref)
rows, Sm, ref = FD.plan(S2, batch('bm', [job('m%d' % i, pic('m%d.png' % i, b'm%d' % i), D, move='big_move') for i in range(6)]), 's2')
check('six bridges on one custom move ($0.4416 + Stage 2 share) are over the $0.45 move cap', any('move cap' in x for x in ref), ref)
rows, Sm, ref = FD.plan(S2, batch('bs', [job('s%d' % i, pic('s%d.png' % i, b's%d' % i), D, move='std_tom') for i in range(7)], kind='standard'), 's2')
check('a standard kit has no move cap: 7 Tier 2 bridges $0.5152, allowance 2 clips', not ref and Sm['bridges_usd'] == 0.5152 and Sm['stage2_allowance_clips'] == 2, (ref, Sm))

# ---- WIP cap
S3 = FD.DirStore(os.path.join(T, 'main3'))
class W: pass
def wipcmd(action, **kw):
    a = W(); a.action = action
    for k in ('kind', 'id', 'char', 'vibe', 'vibes', 'batch', 'words'): setattr(a, k, kw.get(k))
    return quiet(FD.cmd_wip, S3, a)
for i in range(5): wipcmd('wire', kind='custom_move', id='gg_move_%d' % i, char='tom', vibe='tom_gamer', batch='gg1')
check('5 unsigned custom moves: no block', FD.wip_block(S3) is None)
wipcmd('wire', kind='custom_move', id='gg_move_5', char='tom', vibe='tom_gamer', batch='gg1')
b = FD.wip_block(S3)
check('6 unsigned custom moves (one Vibe): paid quotes blocked, one reel link ?reel=batch_gg1', b is not None and 'battle-lab.html?reel=batch_gg1' in b, b)
rows, Sm, ref = FD.plan(S3, batch('bw', [job('w1', A, B_)]), 's')
check('the WIP block refuses a plan', any('WIP cap' in x for x in ref))
rows, Sm, ref = FD.plan(S3, batch('bwo', [job('w1', A, B_, move='bakeoff')], kind='bakeoff'), 's')
check('the WIP cap stops every paid quote, a bake-off included', any('WIP cap' in x for x in ref), ref)
_, code, _ = wipcmd('sign', id='gg_move_0')
check('sign needs Tom\'s words', code not in (None, 0))
wipcmd('sign', id='gg_move_0', words='Tom 12-12: looks good')
check('one move signed: the block is gone', FD.wip_block(S3) is None)
wipcmd('wire', kind='std_kit', id='std_tnb', char='tnb', vibes='tnb_ceramic,tnb_longboard,tnb_pizza', batch='std_tnb')
b = FD.wip_block(S3)
check('one unsigned 3-Vibe standard kit: blocked, reel ?reel=std_tnb and the three per-Vibe links that work today', b is not None and 'battle-lab.html?reel=std_tnb' in b and b.count('index.html?go=reel&i=') == 3, b)

# ---- telemetry and the compiler
rowsf = os.path.join(T, 'tel.jsonl'); row = {'batch_id': 'b1', 'clip_code': 'c1', 'tier': 2, 'duration_s': 0.917, 'cost_usd': 0.0736, 'max_joint_delta_px': 40.1, 'midline_crossover': 0, 'min_hand_face_px': 36.0, 'endpoint_rmse': 7.1,
                                              'matte_stage_used': 'local', 'verdict': 'PASS', 'fault_layer': '', 'failure_code': '', 'resolution': '768x1344'}
open(rowsf, 'w').write(json.dumps(row) + '\n' + json.dumps(dict(row, clip_code='c2', verdict='FAIL', fault_layer='bridge', failure_code='face_wipe')) + '\n')
quiet(FD.cmd_telemetry, S, 'b1', rowsf)
check('telemetry: art/ledger/telemetry/b1.jsonl holds the 14 fields per clip', sorted(json.loads(S.read('art/ledger/telemetry/b1.jsonl').decode().split('\n')[0]).keys()) == sorted(FD.TELEMETRY_FIELDS))
open(rowsf, 'w').write(json.dumps({'batch_id': 'b1', 'clip_code': 'c3'}) + '\n'); _, code, _ = quiet(FD.cmd_telemetry, S, 'b1', rowsf)
check('a telemetry row with a missing field is refused', code not in (None, 0))
o = CL.compile_ledger(os.path.join(T, 'main1'), legacy=os.path.join(T, 'none.json'))
check('compile: $0.1472 over 2 rows, 2 jobs COMPLETED, consistent', o['shards_total_usd'] == 0.1472 and o['spend_rows'] == 2 and o['jobs']['by_state'] == {'COMPLETED': 2} and not o['problems'], o['problems'])
check('compile: telemetry 2 clips, first-pass rate 0.5, bridge fault 1', o['telemetry']['clips'] == 2 and o['telemetry']['first_pass_rate'] == 0.5 and o['telemetry']['by_fault_layer'] == {'bridge': 1})
leg = os.path.join(T, 'legacy.json'); json.dump({'rows': [{'move': 'move_one', 'usd': 1.95, 'what': 'older'}]}, open(leg, 'w'))
o = CL.compile_ledger(os.path.join(T, 'main1'), legacy=leg)
check('compile: older fal-spend.json rows are added, and a move over $2.00 is an ALERT', o['moves']['move_one']['total_usd'] == 2.0972 and o['moves']['move_one']['alert'])
json.dump({'rows': [{'move': 'move_one', 'usd': 1.95, 'what': 'older'}, {'move': 'move_one', 'usd': 0.07, 'what': 'c1 job %s' % k1[:12]}]}, open(leg, 'w'))
o = CL.compile_ledger(os.path.join(T, 'main1'), legacy=leg)
check('compile: a request logged by the standing rule too (its spend.py row carries the job key) counts once, at the shard figure', o['moves']['move_one']['total_usd'] == 2.0972 and o['legacy_rows_also_in_shards'] == 1, o['moves']['move_one'])
p = S.ls('art/ledger/spend')[0]; S.commit({p: S.read(p) + b'{"at": "2026-12-12T00:00:00Z", "session_id": "x", "move": "ghost", "endpoint": "e", "job_key": "nope", "usd": 1}\n'}, 't')
o = CL.compile_ledger(os.path.join(T, 'main1'), legacy=os.path.join(T, 'none.json'))
check('compile: a spend row for a job that is not in the ledger is a PROBLEM', any('not in the ledger' in x for x in o['problems']), o['problems'])

# ---- the real thing: two clones of one git remote race for one lock; the working tree is never touched
def sh(*a, cwd=None): return subprocess.run(a, cwd=cwd, capture_output=True, text=True)
R = os.path.join(T, 'remote.git'); sh('git', 'init', '-q', '--bare', '-b', 'main', R); seed = os.path.join(T, 'seed'); sh('git', 'clone', '-q', 'file://' + R, seed)
open(os.path.join(seed, 'README'), 'w').write('x\n')
for c in (['add', '.'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-m', 'seed'], ['push', '-q', 'origin', 'HEAD:main']): sh('git', *c, cwd=seed)
clones = []
for n in ('one', 'two'):
    d = os.path.join(T, n); sh('git', 'clone', '-q', 'file://' + R, d); sh('git', 'config', 'user.name', 't', cwd=d); sh('git', 'config', 'user.email', 't@t', cwd=d)
    open(os.path.join(d, 'work.txt'), 'w').write('uncommitted work of the session\n'); clones.append(FD.GitStore(d))
G1, G2 = clones; BG = batch('bg', [job('g1', A, B_), job('g2', A, C)])
_, c1, o1 = quiet(FD.cmd_reserve, G1, BG, 'git-A', 5.0)
check('git: session A reserves through a real push', c1 is None and 'RESERVED' in o1, o1)
check('git: A\'s working tree and index are untouched (its uncommitted file is still the only change, nothing staged)', sh('git', 'status', '--porcelain', cwd=G1.root).stdout.strip() == '?? work.txt')
_, c2, o2 = quiet(FD.cmd_reserve, G2, BG, 'git-B', 5.0)
check('git: session B, on a stale clone, is refused after the fetch: A holds the locks', c2 == 2 and 'locked this pair' in o2, o2)
# B takes another batch while A completes: both push, neither loses the other's files
BH = batch('bh', [job('h1', B_, D)]); _, c3, o3 = quiet(FD.cmd_reserve, G2, BH, 'git-B', 5.0)
quiet(FD.cmd_sent, G1, BG['jobs'][0]['job_key'], 'git-A', 'req-g1'); quiet(FD.cmd_complete, G1, BG['jobs'][0]['job_key'], 'git-A', 0.0736, out1)
G2.refresh()
check('git: both sessions\' files are on main (2 locks of A, 1 of B, 2 leases, A\'s shard)', len(G2.ls('art/ledger/jobs')) == 3 and len(G2.ls('art/ledger/leases')) == 2 and len(G2.ls('art/ledger/spend')) == 1, (G2.ls('art/ledger/jobs'), o3))
log = sh('git', 'log', '--format=%s', 'origin/main', cwd=G2.root).stdout.split('\n')
check('git: every ledger commit says what it did', sum(1 for l in log if l.startswith('ledger: ')) == 4, log)

print('FAILS:', fails)
sys.exit(1 if fails else 0)
