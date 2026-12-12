#!/usr/bin/env python3
"""tools/studio/fal_dispatch.py (pipev2, card c-pipev2, Tom 2026-12-11): the one door every paid fal request of the Animation Studio goes through.
It sends nothing itself and holds no key: a session (the fal connector) or an Action (tools/art-library/falq.py) sends a job only after `reserve` cleared it,
and reports back with `sent` and `complete`. What it guarantees, each by a file on main under art/ledger/ that every session and Action sees:

  1. ONE RUN PER PICTURE PAIR  MAX_SAME_PAIR_RUNS = 1 for (sha256 of the start picture, sha256 of the end picture, endpoint id). The job key is the
     sha256 of those three. A pair that already ran is REUSED at $0.00, whatever its prompt: a new try needs a changed picture (a new pair). No blind re-roll.
  2. HARD CAPS                 $0.16 a clip (its bridge plus its own Stage 2 allowance), $0.45 a custom move (what the ledger already holds for the move plus
                               this batch). A batch over a cap is refused whole.
  3. IDEMPOTENT                before any send, art/ledger/jobs/<job_key>.json is read from origin/main: COMPLETED is reused at $0.00; IN_FLIGHT and younger
                               than 15 minutes stops the batch (another session is making it); otherwise an IN_FLIGHT lock is pushed first. A lock that
                               carries a fal request id is never sent again: it is RECOVERED from that id.
  4. BALANCE LEASES            art/ledger/leases/<session_id>.json holds what a session has reserved. A batch goes ahead only when
                               live fal balance - the other sessions' active leases >= batch quote x 1.10. The lease is cleared after the batch's commit.
  5. SHARDED LOGS              the dispatcher writes spend ONLY to art/ledger/spend/<YYYYMMDD_HHMMSS>_<session_id>_<move_or_char>.jsonl (append-only, one
                               file per session and move, so two sessions never edit one file) and clip telemetry to art/ledger/telemetry/<batch_id>.jsonl.
                               `complete` prints the spend.py line the standing rule of CLAUDE.md still asks for; tools/studio/compile_ledger.py adds both
                               up, counts a request in both once, and gives the $2-a-move alert.
  6. WIP CAP                   no new paid quote while 6 custom moves (one Vibe) or one full 3-Vibe standard kit are WIRED_UNSIGNED (in the game, not
                               yet signed off by Tom). The refusal prints the one reel Tom watches to clear it.

Every write is one commit made on top of the newest origin/main and pushed without touching the working tree; a refused push (main moved) is checked again
from the new main, so two sessions cannot both take one lock.

Batch file (written by the session, see claude/studio/standard-animations-brief.md v2.0):
  {"batch_id": "bake1", "kind": "custom" | "standard" | "bakeoff", "char": "tom", "stage2_allowance": true,
   "jobs": [{"clip_code": "ss1", "move": "sweet_swirl", "tier": 2, "endpoint": "minimax/h3-max/image-to-video", "start": "art/raw/.../a.png",
             "end": "art/raw/.../b.png", "duration_s": 0.92, "resolution": "768P", "seed": 1, "prompt": "..."}]}

Usage (repo root):
  python3 -I tools/studio/fal_dispatch.py plan <batch.json>                                    the quote and every refusal reason; writes nothing
  python3 -I tools/studio/fal_dispatch.py reserve <batch.json> --session <id> --balance <usd>  after Tom's go: locks and lease pushed, prints what to send
  python3 -I tools/studio/fal_dispatch.py sent <job_key> --session <id> --request-id <fal id>
  python3 -I tools/studio/fal_dispatch.py complete <job_key> --session <id> --cost <usd> --out <file> [--request-id <id>] [--url <url>]
  python3 -I tools/studio/fal_dispatch.py fail <job_key> --session <id> --why "<text>" [--charged <usd>]
  python3 -I tools/studio/fal_dispatch.py telemetry <batch_id> <rows.jsonl>
  python3 -I tools/studio/fal_dispatch.py release --session <id>
  python3 -I tools/studio/fal_dispatch.py wip wire|sign|list [--kind custom_move|std_kit --id <id> --char <c> --vibe <v> --batch <b> --words "<Tom's words>"]
  Add --ledger-root <dir> to any command to use a plain folder instead of origin/main (tests, dry runs).
Test: python3 -I tools/studio/fal_dispatch_test.py"""
import argparse, datetime, hashlib, json, math, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
MAX_SAME_PAIR_RUNS = 1
CAP_CLIP_USD = 0.16
CAP_MOVE_USD = 0.45
LOCK_MINUTES = 15
LEASE_FACTOR = 1.10
LEASE_HOURS = 6                 # a lease nobody cleared stops counting after this (a session that died cannot block the account for ever)
WIP_MOVES, WIP_KITS = 6, 1
QUANTUM_S = 0.92                # the least H3 Max makes; every bridge is asked at exactly this (brief v2.0)
OVERRUN_S = 0.7                 # fal: "the output can run up to about 0.7 s longer than requested"
STAGE2 = 'bria/video/background-removal/v3'
STAGE2_SHARE = 0.15             # at most this share of a batch's clips may need Stage 2 inside one ceiling quote
LEDGER = 'art/ledger'
# fal list prices, per second unless noted. Checked 2026-12-11 with the connector's estimate_cost and get_pricing; a new endpoint gets its row before its first paid use.
PRICES = {('minimax/h3-max/image-to-video', '768P'): 0.08,
          ('minimax/h3-max-turbo/image-to-video', '768P'): 0.04,
          (STAGE2, ''): 0.05,
          ('fal-ai/birefnet/v2/video', ''): 0.000575}   # per compute second, about $0.002 a clip
SITE = 'https://trivituso81.github.io/adventures-of-tom/'


def now(): return datetime.datetime.now(datetime.timezone.utc)
def iso(t=None): return (t or now()).strftime('%Y-%m-%dT%H:%M:%SZ')
def parse(s): return datetime.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def job_key(start_sha, end_sha, endpoint): return hashlib.sha256(('%s|%s|%s' % (start_sha, end_sha, endpoint)).encode()).hexdigest()
def money(x): return round(float(x) + 1e-12, 4)
def safe(s): return re.sub(r'[^A-Za-z0-9_.-]', '-', str(s))


def price(endpoint, resolution=''):
    for k in ((endpoint, resolution), (endpoint, '')):
        if k in PRICES: return PRICES[k]
    raise SystemExit('no price on file for %s %s: add it to PRICES in tools/studio/fal_dispatch.py before its first paid use' % (endpoint, resolution))


# ---------- the store: origin/main through git plumbing, or a plain folder ----------
class DirStore:
    """A plain folder standing in for origin/main (tests and dry runs)."""
    def __init__(self, root): self.root = root; os.makedirs(root, exist_ok=True)
    def refresh(self): pass
    def read(self, path):
        p = os.path.join(self.root, path)
        return open(p, 'rb').read() if os.path.isfile(p) else None
    def ls(self, d):
        p = os.path.join(self.root, d)
        return sorted(os.path.join(d, n) for n in os.listdir(p)) if os.path.isdir(p) else []
    def commit(self, changes, message, recheck=None):
        if recheck: recheck(self)
        for path, data in changes.items():
            p = os.path.join(self.root, path)
            if data is None:
                if os.path.exists(p): os.remove(p)
            else:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, 'wb') as f: f.write(data)
        return 'dir'


class GitStore:
    """origin/main of the repo. Reads `git show origin/main:<path>` after a fetch. A commit is built with plumbing on a temporary index on top of
    origin/main and pushed to main; the working tree and its index are never touched. A push refused because main moved is retried from the new main,
    after `recheck` (which raises when the change is no longer allowed: someone else took the lock)."""
    def __init__(self, root=ROOT, remote='origin', branch='main', depth=50): self.root, self.remote, self.branch, self.depth = root, remote, branch, depth; self.ref = '%s/%s' % (remote, branch)
    def git(self, *a, input=None, env=None, check=True):
        e = dict(os.environ); e.update(env or {})
        r = subprocess.run(['git'] + list(a), cwd=self.root, input=input, capture_output=True, env=e)
        if check and r.returncode: raise SystemExit('git %s failed: %s' % (' '.join(a[:3]), r.stderr.decode(errors='replace').strip()[-300:]))
        return r
    def refresh(self): self.git('fetch', '-q', '--depth', str(self.depth), self.remote, self.branch)
    def read(self, path):
        r = self.git('show', '%s:%s' % (self.ref, path), check=False); return r.stdout if r.returncode == 0 else None
    def ls(self, d):
        r = self.git('ls-tree', '--name-only', self.ref, d.rstrip('/') + '/', check=False); return sorted(x for x in r.stdout.decode().split('\n') if x) if r.returncode == 0 else []
    def commit(self, changes, message, recheck=None, tries=6):
        for t in range(tries):
            self.refresh()
            if recheck: recheck(self)
            idx = tempfile.mktemp(prefix='ledger_idx_'); env = {'GIT_INDEX_FILE': idx}
            try:
                self.git('read-tree', self.ref, env=env)
                for path, data in changes.items():
                    if data is None: self.git('update-index', '--force-remove', path, env=env)
                    else:
                        blob = self.git('hash-object', '-w', '--stdin', input=data).stdout.decode().strip(); self.git('update-index', '--add', '--cacheinfo', '100644,%s,%s' % (blob, path), env=env)
                tree = self.git('write-tree', env=env).stdout.decode().strip(); parent = self.git('rev-parse', self.ref).stdout.decode().strip()
                c = self.git('commit-tree', tree, '-p', parent, '-m', message).stdout.decode().strip()
            finally:
                if os.path.exists(idx): os.remove(idx)
            r = self.git('-c', 'push.negotiate=true', 'push', '-q', self.remote, '%s:refs/heads/%s' % (c, self.branch), check=False)
            if r.returncode == 0: self.refresh(); return c
        raise SystemExit('the ledger push was refused %d times (main keeps moving); nothing was sent, try again' % tries)


def jload(store, path):
    b = store.read(path); return json.loads(b.decode()) if b else None
def jdump(o): return (json.dumps(o, indent=1, sort_keys=True) + '\n').encode()


# ---------- reading the ledger ----------
def active_leases(store, but=None, at=None):
    at = at or now(); out = []
    for p in store.ls(LEDGER + '/leases'):
        L = jload(store, p)
        if not L or L.get('session_id') == but: continue
        if (at - parse(L['created_at'])).total_seconds() > LEASE_HOURS * 3600: continue
        out.append(L)
    return out


def spent_on(store, move):
    """What the shards on main already hold for one move (USD)."""
    t = 0.0
    for p in store.ls(LEDGER + '/spend'):
        if not p.endswith('_%s.jsonl' % safe(move)): continue
        for line in (store.read(p) or b'').decode().splitlines():
            if line.strip():
                r = json.loads(line)
                if r.get('move') == move: t += float(r.get('usd', 0))
    return money(t)


def wip(store):
    rows = [jload(store, p) for p in store.ls(LEDGER + '/wip')]; open_ = [r for r in rows if r and r.get('state') == 'WIRED_UNSIGNED']
    return [r for r in open_ if r['kind'] == 'custom_move'], [r for r in open_ if r['kind'] == 'std_kit']


def reel_link(kind, ident): return '%sbattle-lab.html?reel=%s_%s' % (SITE, 'std' if kind == 'std_kit' else 'batch', safe(ident))


def wip_block(store):
    """None, or the reason no paid quote may be made now."""
    moves, kits = wip(store)
    if len(kits) >= WIP_KITS:
        k = kits[0]; vibes = k.get('vibes') or []
        return ('WIP cap: the standard kit of %s is in the game and not signed off. Tom watches ONE reel, then it is signed: %s%s' %
                (k.get('char', k['id']), reel_link('std_kit', k.get('char', k['id'])), ''.join('\n  today, per Vibe: %sindex.html?go=reel&i=%s' % (SITE, v) for v in vibes)))
    if len(moves) >= WIP_MOVES:
        b = moves[0].get('batch_id', ''); vibes = sorted({m.get('vibe') for m in moves if m.get('vibe')})
        return ('WIP cap: %d custom moves are in the game and not signed off (%s). Tom watches ONE reel, then they are signed: %s%s' %
                (len(moves), ', '.join(m['id'] for m in moves), reel_link('custom_move', b), ''.join('\n  today, per Vibe: %sindex.html?go=reel&i=%s' % (SITE, v) for v in vibes)))
    return None


# ---------- planning ----------
def load_batch(path):
    B = json.load(open(path)); base = ROOT
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,60}', B.get('batch_id', '')): raise SystemExit('batch_id must be 1 to 60 letters, digits, dot, dash or underscore')
    if B.get('kind') not in ('custom', 'standard', 'bakeoff'): raise SystemExit('kind is custom, standard or bakeoff')
    for j in B['jobs']:
        for k in ('clip_code', 'endpoint', 'start', 'duration_s'):
            if k not in j: raise SystemExit('job %s: %s is missing' % (j.get('clip_code', '?'), k))
        j.setdefault('move', B.get('char', B['batch_id'])); j.setdefault('resolution', ''); j.setdefault('tier', 2)
        for k in ('start', 'end'):
            if j.get(k):
                p = j[k] if os.path.isabs(j[k]) else os.path.join(base, j[k])
                if not os.path.isfile(p): raise SystemExit('job %s: %s picture not found: %s' % (j['clip_code'], k, j[k]))
                j[k + '_sha256'] = sha_file(p)
        j.setdefault('end_sha256', '')
        j['job_key'] = job_key(j['start_sha256'], j['end_sha256'], j['endpoint'])
        j['prompt_sha256'] = hashlib.sha256(j.get('prompt', '').encode()).hexdigest()
        j['quote_usd'] = money(price(j['endpoint'], j['resolution']) * float(j['duration_s']))
    return B


def plan(store, B, session='', at=None):
    """Returns (rows, summary, refusals). Reads only. A row's `action` is SEND, REUSE (done, $0.00), RECOVER (a lock with a fal request id: read that
    request, never send), or BLOCKED (another session holds it)."""
    at = at or now(); rows = []; refusals = []; seen = {}
    wb = wip_block(store)
    if wb: refusals.append(wb)    # every paid quote, a bake-off included (Tom: "block new paid fal quotes")
    for j in B['jobs']:
        r = {k: j[k] for k in ('clip_code', 'move', 'tier', 'endpoint', 'job_key', 'duration_s', 'resolution', 'quote_usd')}
        if j['endpoint'] != STAGE2 and j['endpoint'].startswith('minimax/') and abs(float(j['duration_s']) - QUANTUM_S) > 1e-9:
            refusals.append('%s: a bridge is asked at exactly %.2f s (the quantum; slow it in the game, never below 0.55x), not %s s' % (j['clip_code'], QUANTUM_S, j['duration_s']))
        if j['job_key'] in seen:
            refusals.append('%s: the same picture pair and endpoint as %s in this batch (MAX_SAME_PAIR_RUNS = %d)' % (j['clip_code'], seen[j['job_key']], MAX_SAME_PAIR_RUNS)); r['action'] = 'BLOCKED'; rows.append(r); continue
        seen[j['job_key']] = j['clip_code']
        J = jload(store, '%s/jobs/%s.json' % (LEDGER, j['job_key']))
        if J and J.get('state') == 'COMPLETED':
            r['action'] = 'REUSE'; r['quote_usd'] = 0.0; r['out'] = J.get('result', {}).get('out_path'); r['verdict'] = J.get('verdict', '')
            if J.get('request', {}).get('prompt_sha256') != j['prompt_sha256']: r['note'] = 'this pair already ran with other words: its clip is reused; a new try needs a changed picture'
        elif J and J.get('state') == 'IN_FLIGHT' and J.get('request_id'):
            mine = J.get('session_id') == session
            r['action'] = 'RECOVER'; r['quote_usd'] = 0.0; r['request_id'] = J['request_id']; r['note'] = 'fal already has this request (%s): read it, do not send' % ('this session' if mine else 'session ' + str(J.get('session_id')))
        elif J and J.get('state') == 'IN_FLIGHT' and (at - parse(J['locked_at'])).total_seconds() < LOCK_MINUTES * 60 and J.get('session_id') != session:
            r['action'] = 'BLOCKED'; refusals.append('%s: session %s locked this pair %d s ago (a lock holds %d minutes)' % (j['clip_code'], J.get('session_id'), (at - parse(J['locked_at'])).total_seconds(), LOCK_MINUTES))
        elif J and int(J.get('runs', 0)) >= MAX_SAME_PAIR_RUNS:
            r['action'] = 'BLOCKED'; refusals.append('%s: this picture pair already had its %d run on %s (it %s). No blind re-roll: change a picture to make a new pair' % (j['clip_code'], MAX_SAME_PAIR_RUNS, j['endpoint'], J.get('state', '?').lower()))
        else: r['action'] = 'SEND'
        rows.append(r)
    send = [r for r in rows if r['action'] == 'SEND']; bridges = money(sum(r['quote_usd'] for r in send))
    # Stage 2 allowance: Bria v3 on at most 15% of the clips (whole clips, rounded up, the dearest first), each priced at its worst delivered length
    worst = sorted((money((float(r['duration_s']) + OVERRUN_S) * price(STAGE2)) for r in send if r['endpoint'] != STAGE2), reverse=True)
    allow_n = math.ceil(STAGE2_SHARE * len(worst)) if (worst and B.get('stage2_allowance', B['kind'] != 'bakeoff')) else 0
    stage2 = money(sum(worst[:allow_n])); ceiling = money(bridges + stage2)
    for r in send:   # caps
        own = money(r['quote_usd'] + (money((float(r['duration_s']) + OVERRUN_S) * price(STAGE2)) if (allow_n and r['endpoint'] != STAGE2) else 0.0))
        if own > CAP_CLIP_USD + 1e-9: refusals.append('%s: $%.4f for one clip (bridge plus its Stage 2 allowance) is over the $%.2f clip cap' % (r['clip_code'], own, CAP_CLIP_USD))
    if B['kind'] == 'custom':
        per = {}
        for r in send: per[r['move']] = per.get(r['move'], 0.0) + r['quote_usd']
        for mv, q in sorted(per.items()):
            n = sum(1 for r in send if r['move'] == mv); share = money(sum(worst[:allow_n]) * n / max(1, len(send))); had = spent_on(store, mv); tot = money(had + q + share)
            if tot > CAP_MOVE_USD + 1e-9: refusals.append('move %s: $%.4f already in the ledger + $%.4f bridges + $%.4f Stage 2 share = $%.4f, over the $%.2f move cap' % (mv, had, q, share, tot, CAP_MOVE_USD))
    S = {'batch_id': B['batch_id'], 'kind': B['kind'], 'jobs': len(rows), 'send': len(send), 'reuse': sum(1 for r in rows if r['action'] == 'REUSE'), 'recover': sum(1 for r in rows if r['action'] == 'RECOVER'),
         'bridges_usd': bridges, 'stage2_allowance_clips': allow_n, 'stage2_allowance_usd': stage2, 'ceiling_usd': ceiling, 'lease_needed_usd': money(ceiling * LEASE_FACTOR)}
    return rows, S, refusals


def show(rows, S, refusals):
    print('| clip | move | tier | endpoint | s | action | $ |'); print('|---|---|---|---|---|---|---|')
    for r in rows: print('| %s | %s | %s | %s | %s | %s | %.4f |%s' % (r['clip_code'], r['move'], r['tier'], r['endpoint'], r['duration_s'], r['action'], r['quote_usd'], (' ' + r['note']) if r.get('note') else ''))
    print('quote %s: %d to send, %d reused at $0.00, %d to recover. Bridges $%.4f + Stage 2 allowance (%d clips at most) $%.4f = ceiling $%.4f. Balance needed free: $%.4f (x%.2f).' %
          (S['batch_id'], S['send'], S['reuse'], S['recover'], S['bridges_usd'], S['stage2_allowance_clips'], S['stage2_allowance_usd'], S['ceiling_usd'], S['lease_needed_usd'], LEASE_FACTOR))
    for x in refusals: print('REFUSED ' + x)


# ---------- commands ----------
def cmd_reserve(store, B, session, balance):
    def build(st):
        rows, S, refusals = plan(st, B, session)
        others = money(sum(float(L.get('reserved_usd', 0)) for L in active_leases(st, but=session))); free = money(float(balance) - others)
        if S['ceiling_usd'] > 0 and free + 1e-9 < S['lease_needed_usd']:
            refusals.append('balance gate: live balance $%.4f - other sessions\' leases $%.4f = $%.4f free, under the $%.4f this batch needs (ceiling $%.4f x %.2f). Short by $%.4f. Nothing is sent.' %
                            (float(balance), others, free, S['lease_needed_usd'], S['ceiling_usd'], LEASE_FACTOR, S['lease_needed_usd'] - free))
        return rows, S, refusals, others
    store.refresh(); rows, S, refusals, others = build(store)
    if refusals: show(rows, S, refusals); raise SystemExit(2)
    t = iso(); byk = {j['job_key']: j for j in B['jobs']}; changes = {}
    for r in rows:
        if r['action'] != 'SEND': continue
        j = byk[r['job_key']]
        changes['%s/jobs/%s.json' % (LEDGER, r['job_key'])] = jdump({'job_key': r['job_key'], 'state': 'IN_FLIGHT', 'session_id': session, 'locked_at': t, 'runs': 0, 'batch_id': B['batch_id'], 'move': r['move'], 'clip_code': r['clip_code'], 'tier': r['tier'],
            'pair': {'start_sha256': j['start_sha256'], 'end_sha256': j['end_sha256'], 'endpoint_id': j['endpoint'], 'start': j.get('start'), 'end': j.get('end')},
            'request': {'duration_s': j['duration_s'], 'resolution': j['resolution'], 'seed': j.get('seed'), 'prompt_sha256': j['prompt_sha256']}, 'quote_usd': r['quote_usd']})
    if S['ceiling_usd'] > 0:
        changes['%s/leases/%s.json' % (LEDGER, safe(session))] = jdump({'session_id': session, 'batch_id': B['batch_id'], 'reserved_usd': S['lease_needed_usd'], 'ceiling_usd': S['ceiling_usd'], 'balance_read_usd': money(balance), 'other_leases_usd': others, 'created_at': t})
    def recheck(st):
        rr, SS, ref, _ = build(st)
        if ref: show(rr, SS, ref); raise SystemExit(2)
    c = store.commit(changes, 'ledger: reserve %s (%d locks, lease $%.4f, session %s)' % (B['batch_id'], S['send'], S['lease_needed_usd'], session), recheck) if changes else None
    show(rows, S, []); print('RESERVED %s in commit %s. Send only the SEND rows, each once, then `sent` and `complete` each.' % (B['batch_id'], c))
    return rows, S


def _mine(store, key, session):
    J = jload(store, '%s/jobs/%s.json' % (LEDGER, key))
    if not J: raise SystemExit('no job %s in the ledger: reserve first' % key)
    if J.get('session_id') != session: raise SystemExit('job %s is held by session %s, not %s' % (key, J.get('session_id'), session))
    return J


def cmd_sent(store, key, session, request_id):
    store.refresh(); J = _mine(store, key, session); J['request_id'] = request_id; J['sent_at'] = iso(); J['runs'] = max(1, int(J.get('runs', 0)))
    store.commit({'%s/jobs/%s.json' % (LEDGER, key): jdump(J)}, 'ledger: sent %s %s' % (J.get('clip_code'), request_id)); print('sent recorded: %s %s' % (J.get('clip_code'), request_id))


def shard_name(session, move, at=None): return '%s/spend/%s_%s_%s.jsonl' % (LEDGER, (at or now()).strftime('%Y%m%d_%H%M%S'), safe(session), safe(move))


def session_shard(store, session, move):
    """The shard this session already opened for this move, or a new name."""
    suf = '_%s_%s.jsonl' % (safe(session), safe(move))
    for p in store.ls(LEDGER + '/spend'):
        if p.endswith(suf): return p
    return shard_name(session, move)


def cmd_complete(store, key, session, cost, out, request_id=None, url=None, failed_why=None):
    store.refresh(); J = _mine(store, key, session)
    if J.get('state') == 'COMPLETED': print('already completed: %s' % J.get('clip_code')); return J
    t = iso(); J['runs'] = max(1, int(J.get('runs', 0))) if (failed_why is None or cost) else int(J.get('runs', 0))
    if request_id: J['request_id'] = request_id
    if failed_why is None:
        J['state'] = 'COMPLETED'; J['result'] = {'out_path': out, 'out_sha256': sha_file(out) if (out and os.path.isfile(out)) else None, 'video_url': url, 'cost_usd': money(cost), 'completed_at': t}
    else: J['state'] = 'FAILED'; J['failure'] = {'why': failed_why, 'charged_usd': money(cost), 'at': t}
    changes = {'%s/jobs/%s.json' % (LEDGER, key): jdump(J)}
    if cost:
        p = session_shard(store, session, J['move']); row = {'at': t, 'session_id': session, 'batch_id': J.get('batch_id'), 'move': J['move'], 'clip_code': J.get('clip_code'), 'endpoint': J['pair']['endpoint_id'], 'job_key': key,
                                                             'usd': money(cost), 'request_id': J.get('request_id'), 'basis': '%s s asked at %s' % (J['request'].get('duration_s'), J['request'].get('resolution') or 'list price')}
        changes[p] = (store.read(p) or b'') + (json.dumps(row, sort_keys=True) + '\n').encode()
    store.commit(changes, 'ledger: %s %s $%.4f' % ('complete' if failed_why is None else 'failed', J.get('clip_code'), float(cost or 0)))
    tot = spent_on(store, J['move']); print('%s: %s, $%.4f booked; move %s now $%.4f in the shards%s' % (J.get('clip_code'), J['state'], float(cost or 0), J['move'], tot, '  ALERT: over $2.00, tell Tom (CLAUDE.md, Pictures on fal)' if tot > 2.0 else ''))
    if cost: print('standing rule (CLAUDE.md, Pictures on fal), run it now: python3 tools/polish/spend.py add %s %.4f "%s job %s" --endpoint %s --n 1' % (J['move'], float(cost), J.get('clip_code'), key[:12], J['pair']['endpoint_id']))
    return J


def cmd_verdict(store, key, verdict):
    store.refresh(); J = jload(store, '%s/jobs/%s.json' % (LEDGER, key))
    if not J: raise SystemExit('no job ' + key)
    J['verdict'] = verdict; store.commit({'%s/jobs/%s.json' % (LEDGER, key): jdump(J)}, 'ledger: verdict %s %s' % (J.get('clip_code'), verdict)); print('verdict recorded')


TELEMETRY_FIELDS = ['batch_id', 'clip_code', 'tier', 'duration_s', 'cost_usd', 'max_joint_delta_px', 'midline_crossover', 'min_hand_face_px', 'endpoint_rmse', 'matte_stage_used', 'verdict', 'fault_layer', 'failure_code', 'resolution']


def cmd_telemetry(store, batch_id, rows_path):
    rows = [json.loads(l) for l in open(rows_path) if l.strip()]
    for r in rows:
        miss = [f for f in TELEMETRY_FIELDS if f not in r]
        if miss: raise SystemExit('telemetry row for %s lacks %s' % (r.get('clip_code'), ', '.join(miss)))
        if r['batch_id'] != batch_id: raise SystemExit('telemetry row of batch %s in file for %s' % (r['batch_id'], batch_id))
    store.refresh(); p = '%s/telemetry/%s.jsonl' % (LEDGER, safe(batch_id)); old = store.read(p) or b''
    store.commit({p: old + ''.join(json.dumps({f: r[f] for f in TELEMETRY_FIELDS}, sort_keys=True) + '\n' for r in rows).encode()}, 'ledger: telemetry %s (%d clips)' % (batch_id, len(rows))); print('telemetry: %d rows appended to %s' % (len(rows), p))


def cmd_release(store, session):
    store.refresh(); p = '%s/leases/%s.json' % (LEDGER, safe(session))
    if store.read(p) is None: print('no lease for ' + session); return
    store.commit({p: None}, 'ledger: release lease %s' % session); print('lease cleared: ' + session)


def cmd_wip(store, A):
    store.refresh()
    if A.action == 'list':
        moves, kits = wip(store); print('WIRED_UNSIGNED: %d custom moves (cap %d), %d standard kits (cap %d)' % (len(moves), WIP_MOVES, len(kits), WIP_KITS))
        for r in moves + kits: print('  %s %s (%s %s, batch %s)' % (r['kind'], r['id'], r.get('char', ''), r.get('vibe', '') or ','.join(r.get('vibes', [])), r.get('batch_id', '')))
        b = wip_block(store); print(b if b else 'no block: a paid quote may be made'); return
    if not A.id or (A.action == 'wire' and A.kind not in ('custom_move', 'std_kit')): raise SystemExit('wip wire needs --kind custom_move|std_kit and --id; wip sign needs --id and --words')
    p = '%s/wip/%s.json' % (LEDGER, safe(A.id)); r = jload(store, p)
    if A.action == 'wire':
        r = {'id': A.id, 'kind': A.kind, 'state': 'WIRED_UNSIGNED', 'char': A.char or '', 'vibe': A.vibe or '', 'vibes': [v for v in (A.vibes or '').split(',') if v], 'batch_id': A.batch or '', 'wired_at': iso()}
    else:
        if not r: raise SystemExit('nothing wired under ' + A.id)
        if not A.words: raise SystemExit('wip sign needs --words with Tom\'s own words: only Tom signs a move off')
        r['state'] = 'SIGNED'; r['signed_at'] = iso(); r['signed_words'] = A.words
    store.commit({p: jdump(r)}, 'ledger: wip %s %s' % (A.action, A.id)); print('%s: %s' % (A.id, r['state']))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--ledger-root', default=None); sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('plan'); p.add_argument('batch'); p.add_argument('--session', default='')
    p = sub.add_parser('reserve'); p.add_argument('batch'); p.add_argument('--session', required=True); p.add_argument('--balance', type=float, required=True)
    p = sub.add_parser('sent'); p.add_argument('job_key'); p.add_argument('--session', required=True); p.add_argument('--request-id', required=True)
    p = sub.add_parser('complete'); p.add_argument('job_key'); p.add_argument('--session', required=True); p.add_argument('--cost', type=float, required=True); p.add_argument('--out', required=True); p.add_argument('--request-id'); p.add_argument('--url')
    p = sub.add_parser('fail'); p.add_argument('job_key'); p.add_argument('--session', required=True); p.add_argument('--why', required=True); p.add_argument('--charged', type=float, default=0.0)
    p = sub.add_parser('verdict'); p.add_argument('job_key'); p.add_argument('verdict')
    p = sub.add_parser('telemetry'); p.add_argument('batch_id'); p.add_argument('rows')
    p = sub.add_parser('release'); p.add_argument('--session', required=True)
    p = sub.add_parser('wip'); p.add_argument('action', choices=['wire', 'sign', 'list']); p.add_argument('--kind'); p.add_argument('--id'); p.add_argument('--char'); p.add_argument('--vibe'); p.add_argument('--vibes'); p.add_argument('--batch'); p.add_argument('--words')
    A = ap.parse_args(); store = DirStore(A.ledger_root) if A.ledger_root else GitStore()
    if A.cmd == 'plan':
        store.refresh(); rows, S, refusals = plan(store, load_batch(A.batch), A.session); show(rows, S, refusals); sys.exit(2 if refusals else 0)
    elif A.cmd == 'reserve': cmd_reserve(store, load_batch(A.batch), A.session, A.balance)
    elif A.cmd == 'sent': cmd_sent(store, A.job_key, A.session, A.request_id)
    elif A.cmd == 'complete': cmd_complete(store, A.job_key, A.session, A.cost, A.out, A.request_id, A.url)
    elif A.cmd == 'fail': cmd_complete(store, A.job_key, A.session, A.charged, None, failed_why=A.why)
    elif A.cmd == 'verdict': cmd_verdict(store, A.job_key, A.verdict)
    elif A.cmd == 'telemetry': cmd_telemetry(store, A.batch_id, A.rows)
    elif A.cmd == 'release': cmd_release(store, A.session)
    elif A.cmd == 'wip': cmd_wip(store, A)
