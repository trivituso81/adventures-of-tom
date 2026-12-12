#!/usr/bin/env python3
"""tools/studio/fal_dispatch.py (pipev2, card c-pipev2, Tom 2026-12-11): the one door every paid fal request of the Animation Studio goes through.
It sends nothing itself and holds no key: a session (the fal connector) or an Action (tools/art-library/falq.py) sends a job only after `reserve` cleared it,
and reports back with `sent` and `complete`. What it guarantees, each by a file on main under art/ledger/ that every session and Action sees:

  1. ONE RUN PER PICTURE PAIR  MAX_SAME_PAIR_RUNS = 1 for (sha256 of the start picture, sha256 of the end picture, endpoint id). The job key is the
     sha256 of those three. A pair that already ran is REUSED at $0.00, whatever its prompt: a new try needs a changed picture (a new pair). No blind re-roll.
  2. HARD CAPS                 $0.16 a clip (its bridge plus its own Stage 1 and Stage 2 matte allowance), $0.45 a custom move (what the ledger already
                               holds for the move plus this batch). A batch over a cap is refused whole.
  3. IDEMPOTENT                before any send, art/ledger/jobs/<job_key>.json is read from origin/main: COMPLETED is reused at $0.00; IN_FLIGHT and younger
                               than 15 minutes stops the batch (another session is making it); otherwise an IN_FLIGHT lock is pushed first. A lock that
                               carries a fal request id is never sent again: it is RECOVERED from that id.
  4. BALANCE LEASES            art/ledger/leases/<session_id>.json holds what a session has reserved. A batch goes ahead only when
                               live fal balance - the other sessions' active leases >= batch quote x 1.10. The lease is cleared after the batch's commit.
  5. SHARDED LOGS              the dispatcher writes spend ONLY to art/ledger/spend/<YYYYMMDD_HHMMSS>_<session_id>_<move_or_char>.jsonl (append-only, one
                               file per session and move, so two sessions never edit one file) and clip telemetry to art/ledger/telemetry/<batch_id>.jsonl.
                               Nothing of a dispatcher request goes into claude/studio/fal-spend.json (Tom 2026-12-11, CLAUDE.md "Animation pipeline
                               2.0"); tools/studio/compile_ledger.py adds the shards to that file's picture rows and gives the $2-a-move alert.
  6. WIP CAP                   no new paid quote while 6 custom moves (one Vibe) or one full 3-Vibe standard kit are WIRED_UNSIGNED (in the game, not
                               yet signed off by Tom). The refusal prints the one reel Tom watches to clear it.
  7. THE MATTING LADDER        (pipev2fix1, card c-pipev2fix1) the two paid matte steps go through `escalate`, with the same job lock, lease and spend
                               shard as a bridge. Stage 0 is tools/studio/local_matte_v2.py, $0.00, and never comes here.
                                 Stage 1  fal-ai/birefnet/v2/video (MIT BiRefNet), about $0.002 a clip: needs the QA gate's report of the Stage 0 cut-out of
                                          this very clip with the verdict ESCALATE_BIREFNET_V2, or --requested "<who asked for neural edges and why>".
                                 Stage 2  bria/video/background-removal/v3, $0.05 a second: needs the gate's report of the Stage 1 cut-out with the verdict
                                          ESCALATE_BRIA_V3 AND a COMPLETED Stage 1 job of this clip in the ledger. Refused otherwise, always.
                               A ceiling quote carries Stage 1 for every bridge and Stage 2 for at most 15% of them (none for a bake-off); `escalate`
                               spends only from that allowance of the session's own lease, so a matte step never needs a second go and never passes the ceiling.

  8. TIER ROUTING              (tier1turbo1, Tom 2026-12-11 22:46 after the bake-off passed his eye; route3lock1, card c-route3lock1, Tom 2026-12-12 00:55 after his watch
                               of the Tier 0 reel: "Lock the final post-watch 3-tier routing everywhere")
                               Tier 0  $0.00, never a paid request; a batch that asks to buy one is refused:
                                       guard_out (the guard clip played backward), runstop (the runstart clip played backward),
                                       dodge (the person's dodge keyframe picture, cut in and out whole and moved sideways by the game, no cross-fade).
                               Tier 1  minimax/h3-max-turbo/image-to-video, $0.04 a second: the standard guard, guardidle, hit, victory, levelup, give, cast and
                                       tired, and the FIRST pass of every custom move's bridge. A levelup for Tom is refused ("skipped for Tom": his own stays).
                               Tier 2  minimax/h3-max/image-to-video, $0.08 a second: the standard ko1, ko2, runstart, runab, runba and idle;
                                       and ONE fallback for a custom bridge, cleared only when the ledger holds the Tier 1 job of that
                                       very picture pair with its one run made and a FAIL from QA (`verdict <job_key> "FAIL (<why>)"`, or `fail`).
                               A standard or custom job may leave `endpoint` out: the dispatcher fills it. One that names the wrong endpoint is refused.
                               A bake-off is not routed (it compares the two endpoints on purpose).

Every write is one commit made on top of the newest origin/main and pushed without touching the working tree; a refused push (main moved) is checked again
from the new main, so two sessions cannot both take one lock.

Batch file (written by the session, see claude/studio/standard-animations-brief.md v2.0):
  {"batch_id": "bake1", "kind": "custom" | "standard" | "bakeoff", "char": "tom", "matte_allowance": true,
   "jobs": [{"clip_code": "ss1", "move": "sweet_swirl", "start": "art/raw/.../a.png", "end": "art/raw/.../b.png",
             "duration_s": 0.92, "resolution": "768P", "seed": 1, "prompt": "..."}]}
  A standard job says which state it is with "state" (idle, guard, guardidle, ko1, victory, runstart, runab, runba, give, cast, tired), or ends its
  clip_code with it (tnb_ceramicist_std_guard). "tier" and "endpoint" are filled from the routing; a bake-off job names its own endpoint.

Usage (repo root):
  python3 -I tools/studio/fal_dispatch.py plan <batch.json>                                    the quote and every refusal reason; writes nothing
  python3 -I tools/studio/fal_dispatch.py reserve <batch.json> --session <id> --balance <usd>  after Tom's go: locks and lease pushed, prints what to send
  python3 -I tools/studio/fal_dispatch.py sent <job_key> --session <id> --request-id <fal id>
  python3 -I tools/studio/fal_dispatch.py complete <job_key> --session <id> --cost <usd> --out <file> [--request-id <id>] [--url <url>]
  python3 -I tools/studio/fal_dispatch.py fail <job_key> --session <id> --why "<text>" [--charged <usd>]
  python3 -I tools/studio/fal_dispatch.py escalate --stage 1|2 --clip <raw clip.mp4> --session <id> --batch <batch_id> --clip-code <code> --move <move>
        --gate-report <report.json of preexec_gate_v2.py> | --requested "<text>" (Stage 1 only)       then send, `sent` and `complete` it as any job
  python3 -I tools/studio/fal_dispatch.py verdict <job_key> <verdict>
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
STAGE1 = 'fal-ai/birefnet/v2/video'      # Stage 1 of the matting ladder: the hosted MIT BiRefNet. Never Bria RMBG 3.0 weights (non-commercial).
STAGE1_CLIP_USD = 0.002         # Tom's figure for one clip (2026-12-11). fal bills this endpoint $0.000575 per COMPUTE second and gives no request estimate
                                # (estimate_cost: "not supported", read 2026-12-11), so each run's real figure is what `complete --cost` books.
STAGE1_WARN_X = 3.0             # a Stage 1 run that cost more than this many times the figure prints a warning for Tom
STAGE2 = 'bria/video/background-removal/v3'
STAGE2_SHARE = 0.15             # at most this share of a batch's clips may need Stage 2 inside one ceiling quote
MATTE = {1: STAGE1, 2: STAGE2}
# What the QA gate must have said about this clip, at the stage below, before a matte step is cleared (preexec_gate_v2.py: matte_stage_used, verdict).
GATE_NEEDS = {1: ('stage0_local', 'ESCALATE_BIREFNET_V2'), 2: ('stage1_birefnet_v2', 'ESCALATE_BRIA_V3')}
# The exact input of each matte request (fal schemas read 2026-12-11); video_url is the uploaded raw clip. Stage 1 returns mask_video, which
# local_matte_v2.py takes with --refine frames:<file>. Stage 2 returns the finished cut-out as a VP9 clip with alpha.
STAGE_INPUT = {1: {'model': 'Portrait', 'operating_resolution': '1024x1024', 'output_mask': True, 'refine_foreground': False, 'video_output_type': 'X264 (.mp4)',
                   'video_quality': 'high', 'video_write_mode': 'balanced', 'sync_mode': False},
               2: {'background_color': 'Transparent', 'output_container_and_codec': 'webm_vp9', 'preserve_audio': False, 'auto_zoom': False}}
LEDGER = 'art/ledger'
# Tom's three-tier routing (2026-12-11 22:46, card t-pipev2-turbo-verdict: the 3-pair bake-off passed the gate and his eye).
TIER1 = 'minimax/h3-max-turbo/image-to-video'    # $0.04 a second
TIER2 = 'minimax/h3-max/image-to-video'          # $0.08 a second
TIER_ENDPOINT = {1: TIER1, 2: TIER2}
TIER0_STATES = ('guard_out', 'runstop', 'dodge')                    # $0.00: never a paid request (Tom 2026-12-12 00:55, after his watch)
TIER0_WHY = {'guard_out': 'the guard clip played backward by the game', 'runstop': 'the runstart clip played backward by the game',
             'dodge': 'the person\'s dodge keyframe picture moved by the game'}
STD_TIER = {'guard': 1, 'guardidle': 1, 'hit': 1, 'victory': 1, 'levelup': 1, 'give': 1, 'cast': 1, 'tired': 1,   # Tom: "guard, guardidle, hit, vic, lvl (levelup, skipped for Tom), giv, cst, trd"
            'ko1': 2, 'ko2': 2, 'runstart': 2, 'runab': 2, 'runba': 2, 'idle': 2}                                # Tom: "ko1, ko2, runstart, runab, runba, idle"
NO_LEVELUP = ('tom',)                                                # Tom: "lvl (levelup, skipped for Tom)": his own level-up video stays, none is bought for a Vibe of his
STATE_ALIAS = {'ddg': 'dodge', 'lvl': 'levelup', 'vic': 'victory', 'giv': 'give', 'cst': 'cast', 'trd': 'tired'}   # the keyframe codes Tom uses for them
# fal list prices per second. Checked 2026-12-11 with the connector's estimate_cost and get_pricing; a new endpoint gets its row before its first paid use.
PRICES = {('minimax/h3-max/image-to-video', '768P'): 0.08,
          ('minimax/h3-max-turbo/image-to-video', '768P'): 0.04,
          (STAGE2, ''): 0.05}
PER_CLIP = {STAGE1: STAGE1_CLIP_USD}     # endpoints fal bills by compute time: quoted at a figure per clip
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


def quote(endpoint, resolution, duration_s):
    """What one request is quoted at: the per-clip figure of an endpoint billed by compute time, else list price x seconds asked."""
    if endpoint in PER_CLIP: return money(PER_CLIP[endpoint])
    return money(price(endpoint, resolution) * float(duration_s))


def stage2_worst(duration_s):
    """Bria v3 on a bridge at its worst delivered length (fal may deliver up to OVERRUN_S more than asked)."""
    return money((float(duration_s) + OVERRUN_S) * price(STAGE2))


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


def reel_link(kind, ident, names=()):
    """The ONE review link (reellink1): battle-lab.html reads it and plays the whole reel. A kit carries its Vibes, a batch its moves, so the link needs nothing else."""
    return '%sbattle-lab.html?reel=%s_%s%s' % (SITE, 'std' if kind == 'std_kit' else 'batch', safe(ident), ('&%s=%s' % ('vibes' if kind == 'std_kit' else 'moves', ','.join(safe(n) for n in names))) if names else '')


def wip_block(store):
    """None, or the reason no paid quote may be made now."""
    moves, kits = wip(store)
    if len(kits) >= WIP_KITS:
        k = kits[0]; vibes = k.get('vibes') or []
        return ('WIP cap: the standard kit of %s is in the game and not signed off. Tom watches ONE reel, then it is signed: %s' %
                (k.get('char', k['id']), reel_link('std_kit', k.get('char', k['id']), vibes)))
    if len(moves) >= WIP_MOVES:
        b = moves[0].get('batch_id', '')
        return ('WIP cap: %d custom moves are in the game and not signed off (%s). Tom watches ONE reel, then they are signed: %s' %
                (len(moves), ', '.join(m['id'] for m in moves), reel_link('custom_move', b, [m['id'] for m in moves])))
    return None


# ---------- planning ----------
def std_state(j):
    """The standard state a job is for: its `state`, else the last word of its clip_code (tnb_ceramicist_std_guard -> guard)."""
    s = str(j.get('state') or '').strip().lower() or re.split(r'[^a-z0-9]+', str(j.get('clip_code', '')).lower().replace('guard_out', 'guardout'))[-1]
    s = 'guard_out' if s == 'guardout' else s
    return STATE_ALIAS.get(s, s)


def route(B, j):
    """Fills a job's tier and, when it is left out, its endpoint from Tom's routing. A job that names another endpoint keeps it and carries `route_refusal`,
    which `plan` prints. A matte job (Stage 1 or Stage 2) and a bake-off job are not routed."""
    kind = B.get('kind'); ep = j.get('endpoint')
    if kind == 'bakeoff' or ep in (STAGE1, STAGE2): return
    if kind == 'standard':
        st = std_state(j); j['state'] = st
        if st in TIER0_STATES: raise SystemExit('REFUSED job %s: %s is Tier 0 (%s, $0.00). No video is bought for it (Tom\'s routing, 2026-12-12)' % (j.get('clip_code', '?'), st, TIER0_WHY[st]))
        if st == 'levelup' and str(j.get('clip_code', '')).lower().split('_')[0] in NO_LEVELUP: raise SystemExit('REFUSED job %s: the level up is skipped for Tom (his own level-up video stays). No video is bought for it (Tom\'s routing, 2026-12-12)' % j.get('clip_code', '?'))
        if st not in STD_TIER: raise SystemExit('REFUSED job %s: "%s" is not a standard state. Give "state": one of %s' % (j.get('clip_code', '?'), st, ', '.join(sorted(STD_TIER))))
        t = STD_TIER[st]; j['tier'] = t
        if not ep: j['endpoint'] = TIER_ENDPOINT[t]
        elif ep != TIER_ENDPOINT[t]: j['route_refusal'] = '%s: %s is Tier %d and goes to %s, not %s (Tom\'s routing, 2026-12-12)' % (j.get('clip_code', '?'), st, t, TIER_ENDPOINT[t], ep)
    elif kind == 'custom':
        if not ep: j['endpoint'] = ep = TIER1
        if ep == TIER1: j['tier'] = 1
        elif ep == TIER2: j['tier'] = 2; j['fallback'] = True     # cleared in `plan` only when the Tier 1 clip of this very pair failed QA
        else: raise SystemExit('REFUSED job %s: a custom move\'s bridge is made on %s (Tier 1, first pass) or once on %s (Tier 2, the fallback), not %s' % (j.get('clip_code', '?'), TIER1, TIER2, ep))


def load_batch(path):
    B = json.load(open(path)); base = ROOT
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,60}', B.get('batch_id', '')): raise SystemExit('batch_id must be 1 to 60 letters, digits, dot, dash or underscore')
    if B.get('kind') not in ('custom', 'standard', 'bakeoff'): raise SystemExit('kind is custom, standard or bakeoff')
    for j in B['jobs']:
        route(B, j)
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
        j['quote_usd'] = quote(j['endpoint'], j['resolution'], j['duration_s'])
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
        if j.get('route_refusal'): refusals.append(j['route_refusal'])
        if j.get('fallback'):         # Tier 2 for a custom bridge: one shot, and only after the Tier 1 clip of this very picture pair failed QA
            J1 = jload(store, '%s/jobs/%s.json' % (LEDGER, job_key(j['start_sha256'], j['end_sha256'], TIER1)))
            failed = bool(J1) and int(J1.get('runs', 0)) >= 1 and (J1.get('state') == 'FAILED' or (J1.get('state') == 'COMPLETED' and str(J1.get('verdict', '')).strip().upper().startswith('FAIL')))
            if failed: r['note'] = 'Tier 2 fallback, once: the Tier 1 clip of this pair failed QA (%s)' % (J1.get('verdict') or J1.get('failure', {}).get('why', ''))
            else: refusals.append('%s: a custom bridge goes to Tier 1 first (%s). Tier 2 (%s) is ONE fallback, only after the Tier 1 clip of this very picture pair failed QA; the ledger has %s' % (j['clip_code'], TIER1, TIER2,
                                  'no Tier 1 job for this pair' if not J1 else 'its Tier 1 job as %s with verdict "%s"%s' % (J1.get('state'), J1.get('verdict', ''),
                                  ' (a cut-out that fails goes up the matting ladder, not to Tier 2)' if str(J1.get('verdict', '')).startswith('ESCALATE') else '')))
        if j['endpoint'] == STAGE2:   # the ladder holds for a Bria job written into a batch too: Stage 1 must have run on this clip and failed the gate
            J1 = jload(store, '%s/jobs/%s.json' % (LEDGER, job_key(j['start_sha256'], '', STAGE1)))
            if not (J1 and J1.get('state') == 'COMPLETED' and str(J1.get('verdict', '')).startswith('ESCALATE_BRIA_V3')):
                refusals.append('%s: Stage 2 (Bria v3) only after Stage 1 (hosted %s) ran on this clip and ALSO failed the QA gate; the ledger has %s' % (j['clip_code'], STAGE1,
                                'no Stage 1 job for it' if not J1 else 'its Stage 1 job as %s with verdict "%s"' % (J1.get('state'), J1.get('verdict', ''))))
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
    # The matte allowance inside the one ceiling (none for a bake-off, or with "matte_allowance": false; "stage2_allowance" is the older name of the key):
    #   Stage 1, the hosted BiRefNet, on every clip that is not itself a matte job, at the per-clip figure;
    #   Stage 2, Bria v3, on at most 15% of those clips (whole clips, rounded up, the dearest first), each at its worst delivered length.
    clips = [r for r in send if r['endpoint'] not in (STAGE1, STAGE2)]; allow = bool(clips) and bool(B.get('matte_allowance', B.get('stage2_allowance', B['kind'] != 'bakeoff')))
    worst = sorted((stage2_worst(r['duration_s']) for r in clips), reverse=True)
    s1_n = len(clips) if allow else 0; stage1 = money(s1_n * STAGE1_CLIP_USD)
    allow_n = math.ceil(STAGE2_SHARE * len(worst)) if allow else 0
    stage2 = money(sum(worst[:allow_n])); ceiling = money(bridges + stage1 + stage2)
    for r in send:   # caps
        own = money(r['quote_usd'] + ((STAGE1_CLIP_USD + stage2_worst(r['duration_s'])) if (allow and r['endpoint'] not in (STAGE1, STAGE2)) else 0.0))
        if own > CAP_CLIP_USD + 1e-9: refusals.append('%s: $%.4f for one clip (bridge plus its Stage 1 and Stage 2 matte allowance) is over the $%.2f clip cap' % (r['clip_code'], own, CAP_CLIP_USD))
    if B['kind'] == 'custom':
        per = {}
        for r in send: per[r['move']] = per.get(r['move'], 0.0) + r['quote_usd']
        for mv, q in sorted(per.items()):
            n = sum(1 for r in clips if r['move'] == mv); share = money((stage1 + stage2) * n / max(1, len(clips))); had = spent_on(store, mv); tot = money(had + q + share)
            if tot > CAP_MOVE_USD + 1e-9: refusals.append('move %s: $%.4f already in the ledger + $%.4f bridges + $%.4f matte share = $%.4f, over the $%.2f move cap' % (mv, had, q, share, tot, CAP_MOVE_USD))
    S = {'batch_id': B['batch_id'], 'kind': B['kind'], 'jobs': len(rows), 'send': len(send), 'reuse': sum(1 for r in rows if r['action'] == 'REUSE'), 'recover': sum(1 for r in rows if r['action'] == 'RECOVER'),
         'bridges_usd': bridges, 'stage1_allowance_clips': s1_n, 'stage1_allowance_usd': stage1, 'stage2_allowance_clips': allow_n, 'stage2_allowance_usd': stage2, 'stage2_clip_usd': (worst[0] if allow_n else 0.0),
         'ceiling_usd': ceiling, 'lease_needed_usd': money(ceiling * LEASE_FACTOR)}
    return rows, S, refusals


def show(rows, S, refusals):
    print('| clip | move | tier | endpoint | s | action | $ |'); print('|---|---|---|---|---|---|---|')
    for r in rows: print('| %s | %s | %s | %s | %s | %s | %.4f |%s' % (r['clip_code'], r['move'], r['tier'], r['endpoint'], r['duration_s'], r['action'], r['quote_usd'], (' ' + r['note']) if r.get('note') else ''))
    print('quote %s: %d to send, %d reused at $0.00, %d to recover. Bridges $%.4f + Stage 1 matte allowance (hosted BiRefNet, %d clips at most) $%.4f + Stage 2 matte allowance (Bria v3, %d clips at most) $%.4f = ceiling $%.4f. Balance needed free: $%.4f (x%.2f).' %
          (S['batch_id'], S['send'], S['reuse'], S['recover'], S['bridges_usd'], S['stage1_allowance_clips'], S['stage1_allowance_usd'], S['stage2_allowance_clips'], S['stage2_allowance_usd'], S['ceiling_usd'], S['lease_needed_usd'], LEASE_FACTOR))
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
        old = jload(store, '%s/leases/%s.json' % (LEDGER, safe(session))) or {}; same = old.get('batch_id') == B['batch_id']   # a second reserve of the same batch never shrinks its lease or forgets a matte step
        oa = old.get('matte_allowance', {}) if same else {}; ma = {'stage1': {'clips': max(S['stage1_allowance_clips'], int(oa.get('stage1', {}).get('clips', 0))), 'clip_usd': STAGE1_CLIP_USD},
                                                                    'stage2': {'clips': max(S['stage2_allowance_clips'], int(oa.get('stage2', {}).get('clips', 0))), 'clip_usd': max(S['stage2_clip_usd'], float(oa.get('stage2', {}).get('clip_usd', 0)))}}
        changes['%s/leases/%s.json' % (LEDGER, safe(session))] = jdump({'session_id': session, 'batch_id': B['batch_id'], 'reserved_usd': max(S['lease_needed_usd'], float(old.get('reserved_usd', 0)) if same else 0.0),
            'ceiling_usd': max(S['ceiling_usd'], float(old.get('ceiling_usd', 0)) if same else 0.0), 'balance_read_usd': money(balance), 'other_leases_usd': others, 'created_at': t,
            'matte_allowance': ma, 'matte_used': (old.get('matte_used') if same else None) or {'stage1': [], 'stage2': []}})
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
                                                             'usd': money(cost), 'request_id': J.get('request_id'),
                                                             'basis': ('matte stage %d, one clip' % J['matte_stage']) if J.get('matte_stage') else '%s s asked at %s' % (J['request'].get('duration_s'), J['request'].get('resolution') or 'list price')}
        if J.get('matte_stage'): row['matte_stage'] = J['matte_stage']
        changes[p] = (store.read(p) or b'') + (json.dumps(row, sort_keys=True) + '\n').encode()
    store.commit(changes, 'ledger: %s %s $%.4f' % ('complete' if failed_why is None else 'failed', J.get('clip_code'), float(cost or 0)))
    tot = spent_on(store, J['move']); print('%s: %s, $%.4f booked; move %s now $%.4f in the shards%s' % (J.get('clip_code'), J['state'], float(cost or 0), J['move'], tot, '  ALERT: over $2.00, tell Tom (CLAUDE.md, Pictures on fal)' if tot > 2.0 else ''))
    if J['pair']['endpoint_id'] == STAGE1 and float(cost or 0) > STAGE1_WARN_X * STAGE1_CLIP_USD:
        print('WARNING: this Stage 1 run cost $%.4f, over %.0f times the $%.3f a clip the quotes use. Tell Tom; STAGE1_CLIP_USD changes only on this evidence.' % (float(cost), STAGE1_WARN_X, STAGE1_CLIP_USD))
    return J


def cmd_escalate(store, stage, clip, session, batch_id, clip_code, move, gate_report=None, requested='', tier=2):
    """Clears ONE paid matte step of the ladder for one clip, from the allowance of this session's lease. Returns (action, job key, quote)."""
    if stage not in MATTE: raise SystemExit('stage is 1 (hosted BiRefNet) or 2 (Bria v3); Stage 0 is tools/studio/local_matte_v2.py and costs nothing')
    if not os.path.isfile(clip): raise SystemExit('clip not found: ' + clip)
    ep = MATTE[stage]; csha = sha_file(clip); key = job_key(csha, '', ep); k1 = job_key(csha, '', STAGE1); dur = None; why = ''
    if gate_report:
        G = json.load(open(gate_report)); tel = G.get('telemetry', {}); need_stage, need_verdict = GATE_NEEDS[stage]
        if G.get('clip_sha256') != csha: raise SystemExit('REFUSED the gate report is of another clip (its sha256 is not this file\'s)')
        if tel.get('matte_stage_used') != need_stage or G.get('verdict') != need_verdict:
            raise SystemExit('REFUSED Stage %d needs the QA gate to have said %s about the %s cut-out of this clip; this report says %s about %s. %s' % (stage, need_verdict, need_stage, G.get('verdict'), tel.get('matte_stage_used'),
                             'A fault of the video itself (fault layer bridge) is never sent up the ladder.' if G.get('fault_layer') == 'bridge' else 'No stage is skipped.'))
        dur = float(tel.get('duration_s') or 0); why = G.get('failure_code', '')
    elif stage == 1 and requested: why = 'neural_requested: ' + requested
    else: raise SystemExit('REFUSED ' + ('Stage 1 needs --gate-report (the Stage 0 cut-out failed the gate\'s matte checks) or --requested "<who asked for neural edges and why>"' if stage == 1 else
                                         'Stage 2 (Bria v3) always needs --gate-report: the QA gate\'s report of the Stage 1 cut-out of this clip, verdict ESCALATE_BRIA_V3'))
    q = STAGE1_CLIP_USD if stage == 1 else money(dur * price(STAGE2)); sk = 'stage%d' % stage
    def build(st, at=None):
        at = at or now(); ref = []; action = 'SEND'; J = jload(st, '%s/jobs/%s.json' % (LEDGER, key)); L = jload(st, '%s/leases/%s.json' % (LEDGER, safe(session)))
        if J and J.get('state') == 'COMPLETED': return 'REUSE', J, L, ref
        if J and J.get('state') == 'IN_FLIGHT' and J.get('request_id'): return 'RECOVER', J, L, ref
        if J and J.get('state') == 'IN_FLIGHT' and (at - parse(J['locked_at'])).total_seconds() < LOCK_MINUTES * 60 and J.get('session_id') != session:
            ref.append('session %s locked this matte step %d s ago (a lock holds %d minutes)' % (J.get('session_id'), (at - parse(J['locked_at'])).total_seconds(), LOCK_MINUTES))
        elif J and int(J.get('runs', 0)) >= MAX_SAME_PAIR_RUNS: ref.append('this clip already had its %d run on %s (it %s). No blind re-roll of a matte either' % (MAX_SAME_PAIR_RUNS, ep, J.get('state', '?').lower()))
        if stage == 2:
            J1 = jload(st, '%s/jobs/%s.json' % (LEDGER, k1))
            if not (J1 and J1.get('state') == 'COMPLETED'):
                ref.append('Stage 2 (Bria v3) only after Stage 1 (hosted %s) ran on this clip and ALSO failed the QA gate: the ledger has %s' % (STAGE1, 'no Stage 1 job for this clip' if not J1 else 'its Stage 1 job as ' + str(J1.get('state'))))
        if not L or L.get('batch_id') != batch_id or (at - parse(L['created_at'])).total_seconds() > LEASE_HOURS * 3600:
            ref.append('session %s holds no active lease for batch %s (%s). A matte step is paid from the allowance inside a reserved quote Tom approved: reserve that batch, or put the matte in a batch of its own and quote it' %
                       (session, batch_id, 'none' if not L else 'its lease is for ' + str(L.get('batch_id'))))
        else:
            used = (L.get('matte_used') or {}).get(sk, []); al = (L.get('matte_allowance') or {}).get(sk, {})
            if key not in used and len(used) >= int(al.get('clips', 0)): ref.append('the Stage %d allowance of this quote is used up (%d of %d clips). One more is a new quote for Tom' % (stage, len(used), int(al.get('clips', 0))))
            if stage == 2 and q > float(al.get('clip_usd', 0)) + 1e-9: ref.append('this clip is %.3f s: $%.4f on Bria v3 is over the $%.4f a clip the quote allowed' % (dur, q, float(al.get('clip_usd', 0))))
        return action, J, L, ref
    store.refresh(); action, J, L, ref = build(store)
    if ref:
        for x in ref: print('REFUSED ' + x)
        raise SystemExit(2)
    if action == 'REUSE': print('REUSE stage %d: this clip already has it at $0.00: %s' % (stage, J.get('result', {}).get('out_path'))); return action, key, 0.0
    if action == 'RECOVER': print('RECOVER stage %d: fal already has this request (%s): read it, do not send' % (stage, J['request_id'])); return action, key, 0.0
    t = iso(); used = dict(L.get('matte_used') or {}); used[sk] = sorted(set(used.get(sk, []) + [key])); L2 = dict(L); L2['matte_used'] = used
    lock = {'job_key': key, 'state': 'IN_FLIGHT', 'session_id': session, 'locked_at': t, 'runs': 0, 'batch_id': batch_id, 'move': move, 'clip_code': clip_code, 'tier': tier, 'matte_stage': stage,
            'pair': {'start_sha256': csha, 'end_sha256': '', 'endpoint_id': ep, 'start': os.path.relpath(os.path.abspath(clip), ROOT) if os.path.abspath(clip).startswith(ROOT + os.sep) else os.path.basename(clip), 'end': None},
            'request': {'duration_s': dur, 'resolution': '', 'seed': None, 'prompt_sha256': hashlib.sha256(b'').hexdigest(), 'input': STAGE_INPUT[stage]}, 'gate': {'why': why, 'report': os.path.basename(gate_report) if gate_report else None}, 'quote_usd': q}
    changes = {'%s/jobs/%s.json' % (LEDGER, key): jdump(lock), '%s/leases/%s.json' % (LEDGER, safe(session)): jdump(L2)}
    if stage == 2:
        J1 = jload(store, '%s/jobs/%s.json' % (LEDGER, k1)); J1['verdict'] = 'ESCALATE_BRIA_V3 (%s)' % why; changes['%s/jobs/%s.json' % (LEDGER, k1)] = jdump(J1)
    def recheck(st):
        a2, _, _, r2 = build(st)
        if r2 or a2 != 'SEND':
            for x in r2: print('REFUSED ' + x)
            raise SystemExit(2)
    c = store.commit(changes, 'ledger: escalate %s to matte stage %d (%s, session %s)' % (clip_code, stage, ep, session), recheck)
    print('ESCALATED %s to matte stage %d in commit %s, quote $%.4f from the allowance of batch %s. Send ONE request, then `sent` and `complete` it:' % (clip_code, stage, c, q, batch_id))
    print('  job_key  %s' % key); print('  endpoint %s' % ep); print('  input    %s' % json.dumps(dict(STAGE_INPUT[stage], video_url='<the uploaded %s>' % os.path.basename(clip)), sort_keys=True))
    print('  then     ' + ('local_matte_v2.py matte <clip> <outdir> --refine frames:<mask_video>, and the gate again on that folder' if stage == 1 else 'the gate again with --matte <the returned .webm>'))
    return action, key, q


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
    p = sub.add_parser('escalate'); p.add_argument('--stage', type=int, required=True, choices=[1, 2]); p.add_argument('--clip', required=True); p.add_argument('--session', required=True); p.add_argument('--batch', required=True)
    p.add_argument('--clip-code', required=True); p.add_argument('--move', required=True); p.add_argument('--gate-report'); p.add_argument('--requested', default=''); p.add_argument('--tier', type=int, default=2)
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
    elif A.cmd == 'escalate': cmd_escalate(store, A.stage, A.clip, A.session, A.batch, A.clip_code, A.move, A.gate_report, A.requested, A.tier)
    elif A.cmd == 'telemetry': cmd_telemetry(store, A.batch_id, A.rows)
    elif A.cmd == 'release': cmd_release(store, A.session)
    elif A.cmd == 'wip': cmd_wip(store, A)
