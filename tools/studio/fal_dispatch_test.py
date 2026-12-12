#!/usr/bin/env python3
"""pipev2, pipev2fix1 and tier1turbo1 test of tools/studio/fal_dispatch.py and compile_ledger.py: the matting ladder's `escalate` and Tom's tier routing included. No network, no fal, $0.00:
a folder and two throwaway git clones stand in for main, and the QA gate's reports are written by the test.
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
def job(code, start, end, ep=TURBO, move='move_one', s=0.92, prompt='p', state=None):
    j = {'clip_code': code, 'move': move, 'start': start, 'end': end, 'duration_s': s, 'resolution': '768P', 'seed': 1, 'prompt': prompt}
    if ep: j['endpoint'] = ep
    if state: j['state'] = state
    return j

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
check('bake-off: the quote is exactly $0.3312 and carries no matte allowance (no Stage 1, no Stage 2)', Sm['bridges_usd'] == 0.3312 and Sm['stage1_allowance_usd'] == 0 and Sm['stage2_allowance_usd'] == 0 and Sm['ceiling_usd'] == 0.3312, Sm)
check('bake-off: the balance needed free is the quote x 1.10 ($0.3643)', Sm['lease_needed_usd'] == 0.3643, Sm)

# ---- reserve, sent, complete, reuse
B1 = batch('b1', [job('c1', A, B_), job('c2', A, C)])
rows, Sm, ref = FD.plan(S, B1)
check('custom batch: 2 Tier 1 bridges $0.0736 + Stage 1 on both clips $0.004 + Stage 2 on 1 clip (15% rounded up) at its worst length $0.081 = ceiling $0.1586', Sm['bridges_usd'] == 0.0736 and Sm['stage1_allowance_clips'] == 2 and Sm['stage1_allowance_usd'] == 0.004 and Sm['stage2_allowance_clips'] == 1 and Sm['stage2_allowance_usd'] == 0.081 and Sm['ceiling_usd'] == 0.1586, Sm)
_, code, out = quiet(FD.cmd_reserve, S, B1, 'sess-A', 0.17)
check('balance gate: $0.17 does not cover ceiling x 1.10 ($0.1745): refused, nothing locked', code == 2 and 'balance gate' in out and not S.ls('art/ledger/jobs'), out)
_, code, out = quiet(FD.cmd_reserve, S, B1, 'sess-A', 5.00)
k1, k2 = B1['jobs'][0]['job_key'], B1['jobs'][1]['job_key']
J = FD.jload(S, 'art/ledger/jobs/%s.json' % k1)
check('reserve: both locks IN_FLIGHT and the lease on file', code is None and J['state'] == 'IN_FLIGHT' and J['session_id'] == 'sess-A' and FD.jload(S, 'art/ledger/leases/sess-A.json')['reserved_usd'] == 0.1745, out)
rows, _, ref = FD.plan(S, B1, 'sess-B')
check('another session inside 15 minutes: BLOCKED, batch refused', all(r['action'] == 'BLOCKED' for r in rows) and len(ref) == 2, ref)
_, code, out = quiet(FD.cmd_reserve, S, B1, 'sess-B', 5.00)
check('another session cannot reserve the same pairs', code == 2)
_, code, out = quiet(FD.cmd_reserve, S, batch('b2', [job('x1', B_, C)]), 'sess-B', 0.30)
check('leases: $0.30 less the other session\'s $0.1745 lease is too little for a new $0.1318 need', code == 2 and 'other sessions' in out, out)
quiet(FD.cmd_sent, S, k1, 'sess-A', 'req-111')
rows, _, _ = FD.plan(S, B1, 'sess-C', at=FD.now() + datetime.timedelta(minutes=40))
check('a lock with a fal request id is RECOVERED, never sent again, even after 15 minutes', rows[0]['action'] == 'RECOVER' and rows[0]['request_id'] == 'req-111', rows[0])
check('a lock older than 15 minutes that never reached fal may be sent by the next session', rows[1]['action'] == 'SEND', rows[1])
out1 = pic('c1.mp4', b'video-1')
_, code, out = quiet(FD.cmd_complete, S, k1, 'sess-A', 0.0368, out1, 'req-111', 'https://v/1')
J = FD.jload(S, 'art/ledger/jobs/%s.json' % k1); shards = S.ls('art/ledger/spend')
check('complete books the spend in the shard only: nothing tells the session to write claude/studio/fal-spend.json (Tom 2026-12-11)', 'spend.py' not in out and 'booked' in out, out)
check('complete: COMPLETED with the file hash, one run, one shard named <time>_<session>_<move>.jsonl', J['state'] == 'COMPLETED' and J['runs'] == 1 and J['result']['out_sha256'] == FD.sha_file(out1) and len(shards) == 1 and shards[0].endswith('_sess-A_move_one.jsonl'), shards)
_, code, _ = quiet(FD.cmd_complete, S, k2, 'sess-B', 0.0368, out1)
check('a session cannot complete a job another session holds', code not in (None, 0))
quiet(FD.cmd_complete, S, k2, 'sess-A', 0.0368, pic('c2.mp4', b'video-2'))
check('the second clip of the session and move appends to the SAME shard', len(S.ls('art/ledger/spend')) == 1 and len(S.read(S.ls('art/ledger/spend')[0]).decode().strip().split('\n')) == 2)
check('spent_on reads the shards: $0.0736 on the move', FD.spent_on(S, 'move_one') == 0.0736)
rows, Sm, ref = FD.plan(S, batch('b3', [job('c1again', A, B_, prompt='other words')]), 'sess-Z')
check('the same pair again, even with other words: REUSE at $0.00, with the note that a new try needs a changed picture', rows[0]['action'] == 'REUSE' and Sm['ceiling_usd'] == 0 and 'changed picture' in rows[0].get('note', ''), rows[0])
rows, Sm, ref = FD.plan(S, batch('b4', [job('c1max', A, B_, H3)], kind='bakeoff'), 'sess-Z')
check('the same pair on ANOTHER endpoint is a new job (the bake-off, which is not routed)', rows[0]['action'] == 'SEND' and not ref, ref)
quiet(FD.cmd_release, S, 'sess-A')
check('release clears the lease', S.read('art/ledger/leases/sess-A.json') is None)

# ---- a failed run counts as the pair's run: no blind re-roll
S2 = FD.DirStore(os.path.join(T, 'main2')); Bf = batch('bf', [job('f1', A, D)]); kf = Bf['jobs'][0]['job_key']
quiet(FD.cmd_reserve, S2, Bf, 's1', 9); quiet(FD.cmd_sent, S2, kf, 's1', 'req-9'); quiet(FD.cmd_complete, S2, kf, 's1', 0.0368, None, failed_why='arms cross the face')
rows, _, ref = FD.plan(S2, Bf, 's2')
check('MAX_SAME_PAIR_RUNS = 1: a pair whose one run failed is BLOCKED, the refusal says change a picture', FD.MAX_SAME_PAIR_RUNS == 1 and rows[0]['action'] == 'BLOCKED' and 'change a picture' in ref[0], ref)
rows, _, ref = FD.plan(S2, batch('bd', [job('d1', A, B_), job('d2', A, B_)]), 's2')
check('two jobs with one pair in one batch are refused', any('same picture pair' in x for x in ref), ref)

# ---- caps and the quantum
rows, Sm, ref = FD.plan(S2, batch('bq', [job('long', B_, C, s=1.84)]), 's2')
check('a bridge that is not asked at 0.92 s is refused (quantum) and is over the $0.16 clip cap', any('quantum' in x for x in ref) and any('clip cap' in x for x in ref), ref)
rows, Sm, ref = FD.plan(S2, batch('bm', [job('m%d' % i, pic('m%d.png' % i, b'm%d' % i), D, move='big_move') for i in range(6)]), 's2')
check('six Tier 1 bridges on one custom move ($0.2208 + $0.012 + $0.081 matte share = $0.3138) are under the $0.45 move cap', not ref and Sm['ceiling_usd'] == 0.3138, (ref, Sm))
rows, Sm, ref = FD.plan(S2, batch('bm2', [job('n%d' % i, pic('n%d.png' % i, b'n%d' % i), D, move='huge_move') for i in range(12)]), 's2')
check('twelve bridges on one custom move ($0.4416 + matte share) are over the $0.45 move cap', any('move cap' in x for x in ref), ref)
STD14 = ['idle', 'guard', 'guardidle', 'hit', 'ko1', 'ko2', 'victory', 'levelup', 'runstart', 'runab', 'runba', 'give', 'cast', 'tired']     # one Vibe after Tom's watch (12-12 00:55): 8 on Turbo, 6 on H3 Max
# what the dispatcher quotes for them (Stage 1 allowance, Stage 2 clips, Stage 2 allowance, ceiling, balance needed), pinned so a change of routing or price shows here
S2V = 3; VIBE1 = (0.028, 3, 0.243, 1.007, 1.1077); KIT3 = (0.084, 7, 0.567, 2.859, 3.1449); TOMV = 0.8872
def vibe(v, ep=None): return [job('tnb_%s_std_%s' % (v, st), pic('%s_%s_a.png' % (v, st), ('%s-%s-a' % (v, st)).encode()), pic('%s_%s_b.png' % (v, st), ('%s-%s-b' % (v, st)).encode()), ep, move='std_tnb') for st in STD14]
rows, Sm, ref = FD.plan(S2, batch('bs', vibe('ceramicist'), kind='standard'), 's2')
check('a standard kit has no move cap: one Vibe is 14 bridges, $0.7360, Stage 2 allowance %d clips' % Sm['stage2_allowance_clips'], not ref and len(rows) == 14 and Sm['bridges_usd'] == 0.7360 and Sm['stage2_allowance_clips'] == S2V, (ref, Sm))

# ---- Tom's tier routing (tier1turbo1, 2026-12-11 22:46; route3lock1, 2026-12-12 00:55 after his watch: "Lock the final post-watch 3-tier routing everywhere")
check('routing: Tier 0 is guard_out, runstop and dodge, each with its reason; Tier 1 is Turbo at $0.04 a second, Tier 2 is H3 Max at $0.08',
      FD.TIER0_STATES == ('guard_out', 'runstop', 'dodge') and set(FD.TIER0_WHY) == set(FD.TIER0_STATES) and FD.TIER_ENDPOINT == {1: TURBO, 2: H3} and FD.price(TURBO, '768P') == 0.04 and FD.price(H3, '768P') == 0.08)
check('routing: Tier 1 is the standard guard, guardidle, hit, victory, levelup, give, cast, tired; Tier 2 is ko1, ko2, runstart, runab, runba and idle',
      sorted(k for k, v in FD.STD_TIER.items() if v == 1) == ['cast', 'give', 'guard', 'guardidle', 'hit', 'levelup', 'tired', 'victory'] and sorted(k for k, v in FD.STD_TIER.items() if v == 2) == ['idle', 'ko1', 'ko2', 'runab', 'runba', 'runstart']
      and not set(FD.TIER0_STATES) & set(FD.STD_TIER))
S7 = FD.DirStore(os.path.join(T, 'main7')); V1 = batch('tnb1', vibe('ceramicist'), kind='standard'); rows, Sm, ref = FD.plan(S7, V1)
ep = {r['clip_code'].split('_')[-1]: (r['tier'], r['endpoint'], r['quote_usd']) for r in rows}
check('routing: a Vibe written with no endpoint is routed by the dispatcher: 8 on Turbo at $0.0368, 6 on H3 Max at $0.0736', not ref and all(ep[s] == (1, TURBO, 0.0368) for s in ('guard', 'guardidle', 'hit', 'victory', 'levelup', 'give', 'cast', 'tired'))
      and all(ep[s] == (2, H3, 0.0736) for s in ('idle', 'ko1', 'ko2', 'runstart', 'runab', 'runba')), (ref, ep))
check('routing: one Vibe is 14 bridges $0.7360 + Stage 1 $%.4f + Stage 2 on %d clips $%.4f = ceiling $%.4f, balance needed $%.4f' % (Sm['stage1_allowance_usd'], Sm['stage2_allowance_clips'], Sm['stage2_allowance_usd'], Sm['ceiling_usd'], Sm['lease_needed_usd']),
      Sm['bridges_usd'] == 0.7360 and (Sm['stage1_allowance_usd'], Sm['stage2_allowance_clips'], Sm['stage2_allowance_usd'], Sm['ceiling_usd'], Sm['lease_needed_usd']) == VIBE1, Sm)
rows, Sm, ref = FD.plan(S7, batch('tnb3', vibe('ceramicist') + vibe('longboarder') + vibe('pizza'), kind='standard'))
check('routing: a 3-Vibe kit is 42 bridges $2.2080 + Stage 1 $%.4f + Stage 2 on %d clips $%.4f = ceiling $%.4f, balance needed $%.4f' % (Sm['stage1_allowance_usd'], Sm['stage2_allowance_clips'], Sm['stage2_allowance_usd'], Sm['ceiling_usd'], Sm['lease_needed_usd']),
      not ref and len(rows) == 42 and Sm['bridges_usd'] == 2.2080 and (Sm['stage1_allowance_usd'], Sm['stage2_allowance_clips'], Sm['stage2_allowance_usd'], Sm['ceiling_usd'], Sm['lease_needed_usd']) == KIT3, Sm)
tomv = [j for j in [job('tom_ff_std_%s' % st, pic('tf_%s_a.png' % st, ('tf-%s-a' % st).encode()), pic('tf_%s_b.png' % st, ('tf-%s-b' % st).encode()), None, move='std_tom') for st in STD14] if not j['clip_code'].endswith('_levelup')]
rows, Sm, ref = FD.plan(S7, batch('tomv', tomv, kind='standard'))
check('routing: a Vibe of Tom has no level up: 13 bridges $0.6992, ceiling $%.4f' % Sm['ceiling_usd'], not ref and len(rows) == 13 and Sm['bridges_usd'] == 0.6992 and Sm['ceiling_usd'] == TOMV, Sm)
_, code, _ = quiet(batch, 'tomlv', [job('tom_ff_std_levelup', A, B_, None, move='std_tom')], kind='standard')
check('routing: a batch that asks to BUY a level up for Tom is refused (Tom: "lvl (levelup, skipped for Tom)"); the same state for TNB is routed to Turbo', 'skipped for Tom' in str(code) and FD.plan(S7, batch('tnblv', [job('tnb_pizza_std_levelup', A, B_, None, move='std_tnb')], kind='standard'))[0][0]['endpoint'] == TURBO, code)
rows, Sm, ref = FD.plan(S7, batch('wr1', [job('tnb_pizza_std_guard', A, B_, H3, move='std_tnb')], kind='standard'))
check('routing: the standard guard asked on H3 Max is REFUSED (it is Tier 1)', any('guard is Tier 1' in x for x in ref), ref)
rows, Sm, ref = FD.plan(S7, batch('wr2', [job('tnb_pizza_std_ko1', A, B_, TURBO, move='std_tnb')], kind='standard'))
check('routing: the standard ko1 asked on Turbo is REFUSED (it is Tier 2)', any('ko1 is Tier 2' in x for x in ref), ref)
t0 = []
for st in ('guard_out', 'runstop', 'dodge', 'ddg'):
    _, code, _ = quiet(batch, 't0_' + st, [job('tnb_pizza_std_' + st, A, B_, None, move='std_tnb')], kind='standard'); t0.append('Tier 0' in str(code) and '$0.00' in str(code) and 'No video is bought for it' in str(code))
check('routing: a batch that asks to BUY a Tier 0 state (guard_out, runstop, dodge or ddg) is refused: no video is bought for it', all(t0), t0)
_, code, _ = quiet(batch, 't0_runstop_h3', [job('tnb_pizza_std_runstop', A, B_, H3, move='std_tnb')], kind='standard')
check('routing: naming H3 Max for the runstop does not clear it: it is the runstart clip played backward', 'runstart clip played backward' in str(code) and 'No video is bought for it' in str(code), code)
rows, Sm, ref = FD.plan(S7, batch('back', [job('tnb_pizza_std_%s' % st, pic('bk_%s_a.png' % st, ('bk-%s-a' % st).encode()), pic('bk_%s_b.png' % st, ('bk-%s-b' % st).encode()), None, move='std_tnb') for st in ('hit', 'lvl', 'ko2')], kind='standard'))
back = {r['clip_code'].split('_')[-1]: (r['tier'], r['endpoint']) for r in rows}
check('routing: the three states Tom took back out of Tier 0 are bought as video: hit and lvl on Turbo, ko2 on H3 Max', not ref and back == {'hit': (1, TURBO), 'lvl': (1, TURBO), 'ko2': (2, H3)}, (ref, back))
_, code, _ = quiet(batch, 'unk', [job('tnb_pizza_std_backflip', A, B_, None, move='std_tnb')], kind='standard')
check('routing: a standard job that is no standard state is refused', 'not a standard state' in str(code), code)
check('routing: Tom\'s short codes are read (vic, giv, cst, trd are victory, give, cast, tired) and "state" wins over the clip code',
      [FD.std_state({'clip_code': 'x_' + c}) for c in ('vic', 'giv', 'cst', 'trd')] == ['victory', 'give', 'cast', 'tired'] and FD.std_state({'clip_code': 'anything', 'state': 'Guard'}) == 'guard' and FD.std_state({'clip_code': 'tnb-pizza-guard_out'}) == 'guard_out')
CU = batch('cu1', [job('sw1', A, B_, None, move='swirl'), job('sw2', A, C, None, move='swirl')]); rows, Sm, ref = FD.plan(S7, CU)
check('routing: a custom move\'s bridge with no endpoint goes to Turbo first (Tier 1)', not ref and all(r['tier'] == 1 and r['endpoint'] == TURBO and r['quote_usd'] == 0.0368 for r in rows), (ref, rows))
FB = batch('cu1fb', [job('sw1-max', A, B_, H3, move='swirl')]); kfb = FB['jobs'][0]['job_key']; kt1 = CU['jobs'][0]['job_key']
rows, Sm, ref = FD.plan(S7, FB)
check('routing: H3 Max as the FIRST pass of a custom bridge is REFUSED (no Tier 1 job for this pair)', any('Tier 1 first' in x and 'no Tier 1 job for this pair' in x for x in ref), ref)
_, code, out = quiet(FD.cmd_reserve, S7, FB, 'cu-A', 9.0)
check('routing: and it cannot be reserved either: nothing is locked', code == 2 and S7.read('art/ledger/jobs/%s.json' % kfb) is None, out)
quiet(FD.cmd_reserve, S7, CU, 'cu-A', 9.0); quiet(FD.cmd_sent, S7, kt1, 'cu-A', 'req-sw1'); rows, Sm, ref = FD.plan(S7, FB, 'cu-A')
check('routing: nor while the Tier 1 clip is still being made', any('its Tier 1 job as IN_FLIGHT' in x for x in ref), ref)
quiet(FD.cmd_complete, S7, kt1, 'cu-A', 0.0368, pic('sw1.mp4', b'sw1-turbo'), 'req-sw1'); rows, Sm, ref = FD.plan(S7, FB, 'cu-A')
check('routing: nor when the Tier 1 clip is made and not judged', any('Tier 1 first' in x for x in ref), ref)
quiet(FD.cmd_verdict, S7, kt1, 'PASS'); rows, Sm, ref = FD.plan(S7, FB, 'cu-A')
check('routing: nor when the Tier 1 clip PASSED QA', any('with verdict "PASS"' in x for x in ref), ref)
quiet(FD.cmd_verdict, S7, kt1, 'ESCALATE_BIREFNET_V2 (halo)'); rows, Sm, ref = FD.plan(S7, FB, 'cu-A')
check('routing: nor when only its cut-out failed (that goes up the matting ladder, not to Tier 2)', any('goes up the matting ladder, not to Tier 2' in x for x in ref), ref)
quiet(FD.cmd_verdict, S7, kt1, 'FAIL (face_wipe)'); rows, Sm, ref = FD.plan(S7, FB, 'cu-A')
check('routing: once the Tier 1 clip of this very pair FAILED QA, ONE H3 Max fallback is cleared: SEND, Tier 2, $0.0736', not ref and rows[0]['action'] == 'SEND' and rows[0]['tier'] == 2 and rows[0]['quote_usd'] == 0.0736 and 'fallback, once' in rows[0].get('note', ''), (ref, rows))
check('routing: the fallback is its own quote for Tom ($0.0736 + $0.002 + $0.081 = $0.1566), and the move cap counts the Tier 1 run already paid', Sm['ceiling_usd'] == 0.1566 and FD.spent_on(S7, 'swirl') == 0.0368, Sm)
rows, Sm, ref = FD.plan(S7, batch('cu1fb2', [job('sw2-max', A, C, H3, move='swirl')]), 'cu-A')
check('routing: the fallback is per picture pair: the other bridge of the move, whose Tier 1 clip did not fail, is still REFUSED', any('Tier 1 first' in x for x in ref), ref)
quiet(FD.cmd_reserve, S7, FB, 'cu-A', 9.0); quiet(FD.cmd_sent, S7, kfb, 'cu-A', 'req-sw1max'); quiet(FD.cmd_complete, S7, kfb, 'cu-A', 0.0736, None, failed_why='the jar still fades in')
rows, Sm, ref = FD.plan(S7, batch('cu1fb3', [job('sw1-max-again', A, B_, H3, move='swirl')]), 'cu-B')
check('routing: the fallback is single-shot: after its one run the pair is BLOCKED on H3 Max too (a new try needs a changed picture)', rows[0]['action'] == 'BLOCKED' and any('change a picture' in x for x in ref), ref)
S8 = FD.DirStore(os.path.join(T, 'main8')); Cf = batch('cf1', [job('f1', B_, D, None, move='flip')]); kc = Cf['jobs'][0]['job_key']
quiet(FD.cmd_reserve, S8, Cf, 'cf-A', 9.0); quiet(FD.cmd_sent, S8, kc, 'cf-A', 'req-f1'); quiet(FD.cmd_complete, S8, kc, 'cf-A', 0.0368, None, failed_why='the clip came back with the arms through the face')
rows, Sm, ref = FD.plan(S8, batch('cf1fb', [job('f1-max', B_, D, H3, move='flip')]), 'cf-A')
check('routing: a Tier 1 run recorded with `fail` (made, paid, rejected) opens the one fallback as well', not ref and rows[0]['action'] == 'SEND', ref)
_, code, _ = quiet(batch, 'odd', [job('o1', A, D, 'minimax/other/image-to-video', move='swirl')])
check('routing: a custom bridge on any other endpoint is REFUSED', 'not minimax/other/image-to-video' in str(code), code)
check('routing: the standard fallback does not exist: a standard Tier 1 state is never cleared for H3 Max (the refusal above), and a bake-off is not routed', BO['jobs'][0].get('tier', 2) == 2 and 'route_refusal' not in BO['jobs'][0])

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
check('6 unsigned custom moves (one Vibe): paid quotes blocked, ONE reel link that carries the six moves (?reel=batch_gg1&moves=...), no per-Vibe links', b is not None and 'battle-lab.html?reel=batch_gg1&moves=gg_move_0,gg_move_1,gg_move_2,gg_move_3,gg_move_4,gg_move_5' in b and 'go=reel&i=' not in b and b.count('http') == 1, b)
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
check('one unsigned 3-Vibe standard kit: blocked, ONE reel link that carries its three Vibes (?reel=std_tnb&vibes=...), no per-Vibe links', b is not None and 'battle-lab.html?reel=std_tnb&vibes=tnb_ceramic,tnb_longboard,tnb_pizza' in b and 'go=reel&i=' not in b and b.count('http') == 1, b)

# ---- telemetry and the compiler
rowsf = os.path.join(T, 'tel.jsonl'); row = {'batch_id': 'b1', 'clip_code': 'c1', 'tier': 2, 'duration_s': 0.917, 'cost_usd': 0.0736, 'max_joint_delta_px': 40.1, 'midline_crossover': 0, 'min_hand_face_px': 36.0, 'endpoint_rmse': 7.1,
                                              'matte_stage_used': 'stage0_local', 'verdict': 'PASS', 'fault_layer': '', 'failure_code': '', 'resolution': '768x1344'}
open(rowsf, 'w').write(json.dumps(row) + '\n' + json.dumps(dict(row, clip_code='c2', verdict='FAIL', fault_layer='bridge', failure_code='face_wipe')) + '\n')
quiet(FD.cmd_telemetry, S, 'b1', rowsf)
check('telemetry: art/ledger/telemetry/b1.jsonl holds the 14 fields per clip', sorted(json.loads(S.read('art/ledger/telemetry/b1.jsonl').decode().split('\n')[0]).keys()) == sorted(FD.TELEMETRY_FIELDS))
open(rowsf, 'w').write(json.dumps({'batch_id': 'b1', 'clip_code': 'c3'}) + '\n'); _, code, _ = quiet(FD.cmd_telemetry, S, 'b1', rowsf)
check('a telemetry row with a missing field is refused', code not in (None, 0))
o = CL.compile_ledger(os.path.join(T, 'main1'), legacy=os.path.join(T, 'none.json'))
check('compile: $0.0736 over 2 rows, 2 jobs COMPLETED, consistent', o['shards_total_usd'] == 0.0736 and o['spend_rows'] == 2 and o['jobs']['by_state'] == {'COMPLETED': 2} and not o['problems'], o['problems'])
check('compile: telemetry 2 clips, first-pass rate 0.5, bridge fault 1', o['telemetry']['clips'] == 2 and o['telemetry']['first_pass_rate'] == 0.5 and o['telemetry']['by_fault_layer'] == {'bridge': 1})
leg = os.path.join(T, 'legacy.json'); json.dump({'rows': [{'move': 'move_one', 'usd': 1.95, 'what': 'older'}]}, open(leg, 'w'))
o = CL.compile_ledger(os.path.join(T, 'main1'), legacy=leg)
check('compile: older fal-spend.json rows are added, and a move over $2.00 is an ALERT', o['moves']['move_one']['total_usd'] == 2.0236 and o['moves']['move_one']['alert'])
json.dump({'rows': [{'move': 'move_one', 'usd': 1.95, 'what': 'older'}, {'move': 'move_one', 'usd': 0.07, 'what': 'c1 job %s' % k1[:12]}]}, open(leg, 'w'))
o = CL.compile_ledger(os.path.join(T, 'main1'), legacy=leg)
check('compile: an older fal-spend.json row that carries a shard\'s job key counts once, at the shard figure', o['moves']['move_one']['total_usd'] == 2.0236 and o['legacy_rows_also_in_shards'] == 1, o['moves']['move_one'])
p = S.ls('art/ledger/spend')[0]; S.commit({p: S.read(p) + b'{"at": "2026-12-12T00:00:00Z", "session_id": "x", "move": "ghost", "endpoint": "e", "job_key": "nope", "usd": 1}\n'}, 't')
o = CL.compile_ledger(os.path.join(T, 'main1'), legacy=os.path.join(T, 'none.json'))
check('compile: a spend row for a job that is not in the ledger is a PROBLEM', any('not in the ledger' in x for x in o['problems']), o['problems'])

# ---- the matting ladder (pipev2fix1): Stage 1 the hosted BiRefNet, Stage 2 Bria v3 only after Stage 1 also failed the gate
S4 = FD.DirStore(os.path.join(T, 'main4')); P1, P2, P3 = pic('l1.png', b'l1'), pic('l2.png', b'l2'), pic('l3.png', b'l3')
BL = batch('lad', [job('la', P1, P2, None, move='std_tom', state='idle'), job('lb', P1, P3, None, move='std_tom', state='ko1')], kind='standard'); rows, Sm, ref = FD.plan(S4, BL)
check('ladder: the ceiling of 2 bridges carries Stage 1 for both clips ($0.004) and Stage 2 for one ($0.081): $0.2322; a clip at its worst is $0.1566, under the $0.16 cap',
      not ref and Sm['ceiling_usd'] == 0.2322 and Sm['stage1_allowance_clips'] == 2 and Sm['stage2_allowance_clips'] == 1 and FD.money(0.0736 + FD.STAGE1_CLIP_USD + FD.stage2_worst(0.92)) == 0.1566, (ref, Sm))
check('ladder: Stage 1 is fal-ai/birefnet/v2/video at $0.002 a clip, Stage 2 bria/video/background-removal/v3 at $0.05 a second; no Bria RMBG weights anywhere',
      FD.STAGE1 == 'fal-ai/birefnet/v2/video' and FD.STAGE1_CLIP_USD == 0.002 and FD.quote(FD.STAGE1, '', 1.6) == 0.002 and FD.STAGE2 == 'bria/video/background-removal/v3' and FD.price(FD.STAGE2) == 0.05 and FD.MATTE == {1: FD.STAGE1, 2: FD.STAGE2}
      and 'rmbg' not in json.dumps(FD.STAGE_INPUT).lower() and FD.STAGE_INPUT[1]['output_mask'] is True and FD.STAGE_INPUT[2]['background_color'] == 'Transparent')
quiet(FD.cmd_reserve, S4, BL, 'lad-A', 5.0); LS = lambda: FD.jload(S4, 'art/ledger/leases/lad-A.json')
check('ladder: the lease carries the matte allowance of the quote', LS()['matte_allowance'] == {'stage1': {'clips': 2, 'clip_usd': 0.002}, 'stage2': {'clips': 1, 'clip_usd': 0.081}} and LS()['matte_used'] == {'stage1': [], 'stage2': []}, LS())
CA, CB = pic('la.mp4', b'raw-clip-a'), pic('lb.mp4', b'raw-clip-b')
for j, c in zip(BL['jobs'], (CA, CB)): quiet(FD.cmd_sent, S4, j['job_key'], 'lad-A', 'req-' + j['clip_code']); quiet(FD.cmd_complete, S4, j['job_key'], 'lad-A', 0.0736, c)
def gate(clip, stage, verdict, layer='matte', code='halo', dur=0.917, name=None):
    p = os.path.join(T, name or ('gate_%s_%s.json' % (os.path.basename(clip), stage))); json.dump({'clip_sha256': FD.sha_file(clip), 'verdict': verdict, 'fault_layer': layer, 'failure_code': code,
        'telemetry': {'matte_stage_used': stage, 'duration_s': dur, 'verdict': verdict}}, open(p, 'w')); return p
esc = lambda stage, clip, code, **kw: quiet(FD.cmd_escalate, S4, stage, clip, kw.pop('session', 'lad-A'), kw.pop('batch', 'lad'), code, 'std_tom', **kw)
g0 = gate(CA, 'stage0_local', 'ESCALATE_BIREFNET_V2'); kA1, kA2 = FD.job_key(FD.sha_file(CA), '', FD.STAGE1), FD.job_key(FD.sha_file(CA), '', FD.STAGE2)
_, code, out = esc(2, CA, 'la', gate_report=g0)
check('ladder: Bria v3 straight from a Stage 0 failure is REFUSED (no stage is skipped), nothing locked', code not in (None, 0) and 'No stage is skipped' in str(code) + out and S4.read('art/ledger/jobs/%s.json' % kA2) is None, (code, out))
_, code, out = esc(2, CA, 'la', gate_report=gate(CA, 'stage1_birefnet_v2', 'ESCALATE_BRIA_V3', name='forged.json'))
check('ladder: Bria v3 with a Stage 1 report but NO Stage 1 job in the ledger is REFUSED', code == 2 and 'no Stage 1 job for this clip' in out and S4.read('art/ledger/jobs/%s.json' % kA2) is None, out)
_, code, out = esc(2, CA, 'la')
check('ladder: Bria v3 without the gate\'s report is REFUSED', code not in (None, 0) and 'always needs --gate-report' in str(code))
_, code, out = esc(1, CA, 'la')
check('ladder: Stage 1 with neither a gate report nor an explicit request is REFUSED', code not in (None, 0) and '--requested' in str(code))
_, code, out = esc(1, CA, 'la', gate_report=gate(CA, 'stage0_local', 'PASS', '', '', name='pass.json'))
check('ladder: a clip whose Stage 0 cut-out PASSED is not sent to Stage 1 (it is done at $0.00)', code not in (None, 0) and S4.read('art/ledger/jobs/%s.json' % kA1) is None, code)
_, code, out = esc(1, CA, 'la', gate_report=gate(CA, 'stage0_local', 'FAIL', 'bridge', 'mass+halo', name='bridge.json'))
check('ladder: a fault of the video itself (bridge) is never sent up the ladder', code not in (None, 0) and 'never sent up the ladder' in str(code), code)
_, code, out = esc(1, CA, 'la', gate_report=gate(CB, 'stage0_local', 'ESCALATE_BIREFNET_V2', name='other.json'))
check('ladder: a gate report of another clip is REFUSED', code not in (None, 0) and 'another clip' in str(code))
(act, key, q), code, out = esc(1, CA, 'la', gate_report=g0); J = FD.jload(S4, 'art/ledger/jobs/%s.json' % kA1)
check('ladder: a Stage 0 halo failure is cleared for the hosted BiRefNet FIRST: SEND, $0.002, the same job lock as a bridge, the fal input on file',
      code is None and act == 'SEND' and key == kA1 and q == 0.002 and J['state'] == 'IN_FLIGHT' and J['matte_stage'] == 1 and J['pair']['endpoint_id'] == FD.STAGE1 and J['pair']['start_sha256'] == FD.sha_file(CA)
      and J['request']['input'] == FD.STAGE_INPUT[1] and J['gate']['why'] == 'halo' and 'fal-ai/birefnet/v2/video' in out and 'bria' not in out.lower(), (code, out))
check('ladder: the step is counted against the allowance in the lease, and the lease is not shrunk', LS()['matte_used']['stage1'] == [kA1] and LS()['reserved_usd'] == 0.2554 and LS()['ceiling_usd'] == 0.2322, LS())
_, code, out = esc(1, CA, 'la', gate_report=g0, session='lad-B')
check('ladder: another session cannot take the same matte step (locked, and it holds no lease for the batch)', code == 2 and 'locked this matte step' in out and 'no active lease' in out, out)
_, code, out = esc(2, CA, 'la', gate_report=gate(CA, 'stage1_birefnet_v2', 'ESCALATE_BRIA_V3'))
check('ladder: Bria v3 while Stage 1 is still IN_FLIGHT is REFUSED', code == 2 and 'its Stage 1 job as IN_FLIGHT' in out, out)
quiet(FD.cmd_sent, S4, kA1, 'lad-A', 'req-bn-a'); _, code, out = quiet(FD.cmd_complete, S4, kA1, 'lad-A', 0.0021, pic('la-mask.mp4', b'mask-a'), 'req-bn-a')
rowsA = [json.loads(l) for l in S4.read(S4.ls('art/ledger/spend')[0]).decode().strip().split('\n')]
check('ladder: Stage 1 is booked in the SAME spend shard as the bridges of that session and move, with its endpoint and stage', len(S4.ls('art/ledger/spend')) == 1 and len(rowsA) == 3 and rowsA[-1]['endpoint'] == FD.STAGE1 and rowsA[-1]['matte_stage'] == 1
      and rowsA[-1]['usd'] == 0.0021 and FD.spent_on(S4, 'std_tom') == 0.1493 and 'WARNING' not in out, (rowsA[-1], out))
(act, key, q), code, out = esc(1, CA, 'la', gate_report=g0)
check('ladder: the same clip and stage again is REUSED at $0.00, never sent twice', code is None and act == 'REUSE' and q == 0.0, out)
g1 = gate(CA, 'stage1_birefnet_v2', 'ESCALATE_BRIA_V3')
_, code, out = esc(2, CA, 'la', gate_report=gate(CA, 'stage1_birefnet_v2', 'PASS', '', '', name='s1pass.json'))
check('ladder: a clip whose Stage 1 cut-out PASSED the gate is never sent to Bria v3', code not in (None, 0) and S4.read('art/ledger/jobs/%s.json' % kA2) is None, code)
_, code, out = esc(2, CA, 'la', gate_report=gate(CA, 'stage1_birefnet_v2', 'ESCALATE_BRIA_V3', dur=3.0, name='long.json'))
check('ladder: a clip longer than the quote allowed for Bria v3 ($0.15 against $0.081) is REFUSED', code == 2 and 'over the $0.0810 a clip the quote allowed' in out, out)
(act, key, q), code, out = esc(2, CA, 'la', gate_report=g1); J2 = FD.jload(S4, 'art/ledger/jobs/%s.json' % kA2)
check('ladder: Bria v3 fires ONLY now, after Stage 1 completed AND the gate failed its cut-out: SEND, 0.917 s x $0.05 = $0.0459',
      code is None and act == 'SEND' and key == kA2 and q == 0.0459 and J2['matte_stage'] == 2 and J2['pair']['endpoint_id'] == FD.STAGE2 and J2['request']['input'] == FD.STAGE_INPUT[2] and LS()['matte_used']['stage2'] == [kA2], (code, out))
check('ladder: the Stage 1 job carries the gate\'s verdict that opened Stage 2', FD.jload(S4, 'art/ledger/jobs/%s.json' % kA1)['verdict'] == 'ESCALATE_BRIA_V3 (halo)')
quiet(FD.cmd_sent, S4, kA2, 'lad-A', 'req-br-a'); quiet(FD.cmd_complete, S4, kA2, 'lad-A', 0.0459, pic('la-matte.webm', b'matte-a'), 'req-br-a')
kB1, kB2 = FD.job_key(FD.sha_file(CB), '', FD.STAGE1), FD.job_key(FD.sha_file(CB), '', FD.STAGE2)
(act, key, q), code, out = esc(1, CB, 'lb', requested='Tom 12-12: neural hair edges on this one')
check('ladder: Stage 1 by explicit request (neural edge refinement asked for by name) is cleared without a gate failure', code is None and act == 'SEND' and key == kB1 and FD.jload(S4, 'art/ledger/jobs/%s.json' % kB1)['gate']['why'].startswith('neural_requested: Tom'), out)
quiet(FD.cmd_sent, S4, kB1, 'lad-A', 'req-bn-b'); _, code, out = quiet(FD.cmd_complete, S4, kB1, 'lad-A', 0.0075, pic('lb-mask.mp4', b'mask-b'), 'req-bn-b')
check('ladder: a Stage 1 run that cost over 3 times the $0.002 figure is booked at its real cost and prints a WARNING for Tom', 'WARNING' in out and '$0.0075' in out, out)
_, code, out = esc(2, CB, 'lb', gate_report=gate(CB, 'stage1_birefnet_v2', 'ESCALATE_BRIA_V3'))
check('ladder: the Stage 2 allowance of the quote (1 clip) is used up: a second Bria v3 is REFUSED as a new quote for Tom', code == 2 and 'allowance of this quote is used up (1 of 1 clips)' in out and S4.read('art/ledger/jobs/%s.json' % kB2) is None, out)
rows, Sm, ref = FD.plan(S4, batch('labria', [{'clip_code': 'lb-bria', 'move': 'std_tom', 'endpoint': FD.STAGE2, 'start': CB, 'duration_s': 0.917}], kind='standard'), 'lad-A')
check('ladder: a Bria v3 job written into a batch is refused too until the Stage 1 job of that clip carries the gate\'s ESCALATE_BRIA_V3', any('ALSO failed the QA gate' in x for x in ref), ref)
quiet(FD.cmd_verdict, S4, kB1, 'ESCALATE_BRIA_V3 (webbing)')
rows, Sm, ref = FD.plan(S4, batch('labria2', [{'clip_code': 'lb-bria', 'move': 'std_tom', 'endpoint': FD.STAGE2, 'start': CB, 'duration_s': 0.917}], kind='standard'), 'lad-A')
check('ladder: with that verdict on file the Bria v3 job can be quoted for Tom ($0.0459, no allowance on a matte job)', not ref and rows[0]['action'] == 'SEND' and Sm['ceiling_usd'] == 0.0459 and Sm['stage1_allowance_clips'] == 0, (ref, Sm))
_, code, out = quiet(FD.cmd_reserve, S4, BL, 'lad-A', 5.0)
check('ladder: reserving the finished batch again changes nothing: the lease keeps its allowance and what was used', LS()['matte_used'] == {'stage1': sorted([kA1, kB1]), 'stage2': [kA2]} and LS()['reserved_usd'] == 0.2554, LS())
o = CL.compile_ledger(os.path.join(T, 'main4'), legacy=os.path.join(T, 'none.json'))
check('ladder: the compiled ledger is consistent: 5 jobs COMPLETED, $0.2027 in 5 shard rows on the move', o['jobs']['by_state'] == {'COMPLETED': 5} and o['shards_total_usd'] == 0.2027 and o['spend_rows'] == 5 and not o['problems'], (o['jobs'], o['shards_total_usd'], o['problems']))
trow = dict(row, batch_id='lad', clip_code='la', matte_stage_used='stage2_bria_v3'); open(rowsf, 'w').write(json.dumps(trow) + '\n' + json.dumps(dict(trow, clip_code='lb', matte_stage_used='stage1_birefnet_v2')) + '\n'); quiet(FD.cmd_telemetry, S4, 'lad', rowsf)
o = CL.compile_ledger(os.path.join(T, 'main4'), legacy=os.path.join(T, 'none.json'))
check('ladder: telemetry counts the stage each clip ended on (1 on Stage 1, 1 on Stage 2) and 1 of 2 on Bria v3 is inside the allowance', o['telemetry']['stage1_clips'] == 1 and o['telemetry']['stage2_clips'] == 1 and not o['problems'], (o['telemetry'], o['problems']))
S5 = FD.DirStore(os.path.join(T, 'main5')); os.makedirs(os.path.join(T, 'main5', 'art/ledger/jobs'))
JX = dict(J2, job_key=FD.job_key('feed', '', FD.STAGE2), state='COMPLETED', pair=dict(J2['pair'], start_sha256='feed')); open(os.path.join(T, 'main5', 'art/ledger/jobs', JX['job_key'] + '.json'), 'w').write(json.dumps(JX))
o = CL.compile_ledger(os.path.join(T, 'main5'), legacy=os.path.join(T, 'none.json'))
check('ladder: a Bria v3 job in the ledger with no completed Stage 1 job of its clip is a PROBLEM (the ladder was skipped)', any('the ladder was skipped' in x for x in o['problems']), o['problems'])
quiet(FD.cmd_release, S4, 'lad-A'); _, code, out = esc(1, pic('lc.mp4', b'raw-clip-c'), 'lc', requested='x')
check('ladder: after the lease is released a matte step is REFUSED (it is paid only inside a reserved, approved quote)', code == 2 and 'no active lease' in out, out)
S6 = FD.DirStore(os.path.join(T, 'main6')); quiet(FD.cmd_reserve, S6, BO, 'bo-A', 5.0)
_, code, out = quiet(FD.cmd_escalate, S6, 1, CA, 'bo-A', 'bakeoff1', 'p1-max', 'bakeoff', g0)
check('ladder: the bake-off quote has no matte allowance, so a matte step in it is REFUSED and reported, never sent ($0.3312 stays the ceiling)', code == 2 and 'used up (0 of 0 clips)' in out and FD.jload(S6, 'art/ledger/leases/bo-A.json')['ceiling_usd'] == 0.3312, out)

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
quiet(FD.cmd_sent, G1, BG['jobs'][0]['job_key'], 'git-A', 'req-g1'); quiet(FD.cmd_complete, G1, BG['jobs'][0]['job_key'], 'git-A', 0.0368, out1)
G2.refresh()
check('git: both sessions\' files are on main (2 locks of A, 1 of B, 2 leases, A\'s shard)', len(G2.ls('art/ledger/jobs')) == 3 and len(G2.ls('art/ledger/leases')) == 2 and len(G2.ls('art/ledger/spend')) == 1, (G2.ls('art/ledger/jobs'), o3))
log = sh('git', 'log', '--format=%s', 'origin/main', cwd=G2.root).stdout.split('\n')
check('git: every ledger commit says what it did', sum(1 for l in log if l.startswith('ledger: ')) == 4, log)

print('FAILS:', fails)
sys.exit(1 if fails else 0)
