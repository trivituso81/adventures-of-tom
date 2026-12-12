#!/usr/bin/env python3
"""movebench/pacing_test.py (animpace1, card c-animpace1): the pacing gate of every assembled battle move. No browser.

Tom's overrides of 2026-12-11 21:45 (claude/canon-addendum.md, "Battle pacing"; the table is claude/animation-studio.md section 4):
  active character animation at least 60% of a Basic, 65% of Skills 1 to 4, 65% of a Capstone and at least 6.5 s of it;
  dead air at most 0.25 s outside hit-stop; a static talking hold at most 0.30 s;
  effect layers live at the payoff (within 0.15 s of the first hit): Basic 2, Skill 1 and 2 3, Skill 3 4, Skill 4 4, Capstone 6.

HOW IT MEASURES. tools/movebench/pacing_plan.js rebuilds each move's part timeline with the engine's own b3cCut, b3cRev, b3cSpeed, b3cLip, b3cTalk and the
b3gPlan accumulation (run-in, pictures, pad, run back) and lists every picture the mover shows, with its second. Here each baked atlas frame (data/clips/<id>.js
rects, art/clips/*.webp) is put back on its frame, set on grey at 2x game size, and each picture is compared with the one shown before it (feet and middle lined up,
as the game draws them): BODY MOTION is more than 4% of the figure's pixels changing (a mouth swap measures 1 to 3%). A picture that arrives by body motion counts as
moving for as long as it shows, at most 1/8 s (the slowest a part may play is 8 pictures a second). A part is HELD when under 30% of it is body motion; any other
part is character animation from its first picture to its last, and a held part counts only its moving pictures. Also character motion: the run in and the run back, a step-out
while it slides, a part that glides (dx0 != dx), the ramps of a `sway` of kind pitch, a `hop` on the mover. CAMERA MOTION: a punch going in and coming out, a cam
zoom or tug, a shake, a takeover closing in. DEAD AIR is the longest stretch with neither, outside freeze, beat and pause windows (hit-stop); the engine's own
life on a held part (engine/b3-fxkit.js b3fLifePlan: lean, settle, squash, a slow camera drift) ends dead air but is NOT counted as active character animation.
TALK FREEZE is the longest stretch with no character motion inside a lip-sync hold or while the move's line is being said.
PAYOFF LAYERS are the different effect layers live within 0.15 s of the first hit: each painted effect, the camera, a shake, light, hit-stop, an aura,
a trail, a shockwave, an emitter, a squash of the monster, a popped picture.

IT IS A RATCHET. tools/movebench/pacing_baseline.json holds each move's numbers. The test FAILS when
  1. a move is worse than its baseline (less active, more dead air, a longer talk freeze, fewer payoff layers);
  2. a move whose file `rev` is not the baseline's (or that has no baseline) misses the targets, unless it waits for paid bridges;
  3. a move marked `assembly.pacing: "target"` misses the targets.
A move that waits for paid bridges (card Fix 4, on hold) is `waits: "fix4"` in the baseline, or `assembly.pacing: "fix4"` in a new move's own file: it is never
failed for missing the targets, only for getting worse. (`waits: "animpace1"` is the same hold while card c-animpace1's own free fixes land; its last part
re-measures and leaves only fix4.) The counts are printed on every run.

Usage (repo root):
  python3 -I tools/movebench/pacing_test.py                 the test (prints FAILS: [] when all pass)
  python3 -I tools/movebench/pacing_test.py --report        one row per move
  python3 -I tools/movebench/pacing_test.py --json out.json everything measured
  python3 -I tools/movebench/pacing_test.py --write-baseline --why "<what changed>"   store today's numbers (a move may only get better unless --allow-worse <id,...>);
        a move still short keeps its `waits`; --mark-waits <label> marks every move that is short with that label, --mark-auto reads the label from what the move is short of (fix4: active character animation, new bridges; talkover: only the talk rule) (--clear-waits drops the mark from moves that now meet the targets, which is the default)
  python3 -I tools/movebench/pacing_test.py --spec <file>   measure one draft move file against the targets
"""
import json, os, re, subprocess, sys, statistics, datetime
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
BASE = os.path.join(HERE, 'pacing_baseline.json')
MOTION = 0.04      # share of the figure's pixels that must change for body motion
PIX = 26           # a pixel has changed when a colour channel moved by more than this (of 255) on grey
HOLDCAP = 0.125    # s a picture that arrived by motion counts as moving
HELD = 0.30        # a part with less than this share of body motion is a held part
SCALE = 2          # pictures are compared at 2x game size
GREY = (128, 128, 128)
TARGET = {  # tier: (active share, active seconds, payoff layers)
    1: (0.60, 0, 2), 2: (0.65, 0, 3), 3: (0.65, 0, 4), 4: (0.65, 0, 4), 5: (0.65, 6.5, 6)}
DEAD_MAX, TALK_MAX, PAYOFF_WIN = 0.25, 0.30, 0.15
TOL = {'active_pct': 0.5, 'active_s': 0.05, 'dead_ms': 20, 'talk_ms': 20}
TIERNAME = {1: 'T1 Basic', 2: 'T2 Skill 1-2', 3: 'T3 Skill 3', 4: 'T4 Skill 4', 5: 'T5 Capstone'}


def plan(spec=None):
    cmd = ['node', os.path.join(HERE, 'pacing_plan.js')] + (['--spec', spec] if spec else [])
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if p.returncode: raise SystemExit('pacing_plan.js failed: ' + p.stderr[-600:])
    return json.loads(p.stdout)


class Pictures:
    """The baked pictures, put back on their frames on grey at SCALE x game size, with the figure's mask."""
    def __init__(self, clips):
        self.clips = clips; self.atlas = {}; self.cache = {}

    def get(self, clip, i):
        key = (clip, i)
        if key in self.cache: return self.cache[key]
        C = self.clips[clip]
        if clip not in self.atlas: self.atlas[clip] = Image.open(os.path.join(ROOT, C['src'])).convert('RGBA')
        k = C['k']; sx, sy, sw, sh, ox, oy = C['rects'][i][:6]
        full = Image.new('RGBA', (C['w'] * k, C['h'] * k), (0, 0, 0, 0))
        full.paste(self.atlas[clip].crop((sx, sy, sx + sw, sy + sh)), (ox, oy))
        small = full.resize((C['w'] * SCALE, C['h'] * SCALE), Image.BOX)
        a = np.asarray(small, dtype=np.int16); al = a[:, :, 3:4] / 255.0
        rgb = (a[:, :, :3] * al + np.array(GREY) * (1 - al)).astype(np.int16)
        out = (rgb, a[:, :, 3] >= 128)
        self.cache[key] = out; return out

    def diff(self, A, B):
        """Share of the figure's pixels that change from picture A to picture B, lined up at the feet and the middle."""
        if A == B: return 0.0
        (ra, ma), (rb, mb) = self.get(*A), self.get(*B)
        if ra.shape != rb.shape:
            H = max(ra.shape[0], rb.shape[0]); W = max(ra.shape[1], rb.shape[1])
            def fit(r, m):
                R = np.empty((H, W, 3), dtype=np.int16); R[:] = GREY; M = np.zeros((H, W), dtype=bool)
                y0 = H - r.shape[0]; x0 = (W - r.shape[1]) // 2
                R[y0:y0 + r.shape[0], x0:x0 + r.shape[1]] = r; M[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = m; return R, M
            (ra, ma), (rb, mb) = fit(ra, ma), fit(rb, mb)
        fig = int((ma | mb).sum())
        if not fig: return 0.0
        return float((np.abs(ra - rb).max(axis=2) > PIX).sum()) / fig


def union(iv):
    iv = sorted((a, b) for a, b in iv if b > a + 1e-9); out = []
    for a, b in iv:
        if out and a <= out[-1][1] + 1e-9: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out

def clip_iv(iv, lo, hi): return [(max(a, lo), min(b, hi)) for a, b in iv if min(b, hi) > max(a, lo)]
def length(iv): return sum(b - a for a, b in union(iv))
def gaps(iv, lo, hi):
    """The stretches of [lo, hi] the intervals leave open."""
    out = []; t = lo
    for a, b in union(clip_iv(iv, lo, hi)):
        if a > t + 1e-9: out.append((t, a))
        t = max(t, b)
    if hi > t + 1e-9: out.append((t, hi))
    return out
def longest(iv): return max([b - a for a, b in iv] + [0.0])


def layers_of(m):
    """Every effect layer of the move as (key, from, to)."""
    L = []
    for s in m['steps']:
        T = s['T']; d = s.get('do')
        if d == 'paint': L.append(('paint:' + str(s.get('fx')), T, T + min(4, max(.1, s.get('dur') or .5))))
        elif d == 'punch': L.append(('cam', T, T + (s.get('in') or .08) + (.12 if s.get('hold') is None else s['hold']) + (s.get('out') or .3)))
        elif d == 'cam': L.append(('cam', T, T + ((s.get('dur') or .22) if s.get('tug') else (s.get('in') or .3))))
        elif d == 'shake': L.append(('shake', T, T + (s.get('dur') or .3)))
        elif d == 'flash': L.append(('light', T, T + (s.get('dur') or .3)))
        elif d == 'impact': L.append(('light', T, T + max(1, min(4, round(s.get('frames') or 2))) / 24.0))
        elif d in ('dim', 'wash', 'spot'): L.append(('light', T, T + max(.01, s.get('in') or s.get('out') or .3)))
        elif d == 'freeze': L.append(('hitstop', T, T + (s.get('ms') or 70) / 1000.0))
        elif d == 'beat': L.append(('hitstop', T, T + min(1.2, max(.04, s.get('sec') or .3))))
        elif d == 'glow': L.append(('aura', T, T + (s.get('dur') or 1)))
        elif d == 'foe': L.append(('squash', T, T + (s.get('dur') or .5)))
        elif d == 'pop': L.append(('pop:' + str(s.get('asset')), T, T + (s.get('hold') or .8)))
        elif d in ('sprinkles', 'rain'): L.append(('emitter', T, T + (s.get('dur') or 1.4)))
        elif d in ('hug', 'whoopee', 'scoop', 'detonate', 'conehat', 'launch'): L.append(('show:' + d, T, T + (s.get('dur') or .6)))
    for x in (m.get('fx') or {}).get('layers') or []: L.append((x['k'], x['a'], x['b']))   # fx presets, and the old rings, poof, ribbon and heart steps as what the kit draws for them now (engine/b3-fxkit.js b3fLayersOf)
    if m.get('spark') and m.get('hasHit') and not (m.get('fx') or {}).get('auto'):
        for h in (m.get('hits') or [m['payoff']]): L.append(('burst', h, h + .35))   # the engine's default hit burst (before animpace1b: eight squares)
    return L


def measure(m, P):
    end = m['end']; char = []; cam = []; excl = []; talk = []; held = []
    prev = None
    for q in m['plays']:
        a0 = q['at']; c0 = a0 + q['T0']; c1 = c0 + q['dur'] + q['pad']; pics = q['pics']
        if q['T0'] > 0: char.append((a0, c0)); prev = None
        if q['back'] > 0: char.append((c1, c1 + q['back']))
        if q['glide']: char.append((c0, c0 + q['dur']))
        moving = 0.0
        for k, p in enumerate(pics):
            t0 = p['t']; t1 = pics[k + 1]['t'] if k + 1 < len(pics) else c1; cur = (p['clip'], p['i'])
            if prev is not None and P.diff(prev, cur) > MOTION:
                char.append((t0, min(t1, t0 + HOLDCAP))); moving += min(t1, t0 + HOLDCAP) - t0
            prev = cur
        if q['back'] > 0: prev = None
        span = c1 - c0
        if q['lipsync']:   # animpace1d: a lip-sync hold is talking only while its line is being said; after the line it is a plain hold (the dead air rule, not the talk rule)
            L = q.get('line'); talk.append((max(c0, L[0]), min(c1, L[1])) if L else (c0, c1))
        if span > 0 and moving / span < HELD: held.append((c0, c1))
        elif span > 0: char.append((c0, c0 + q['dur']))   # a moving part (30% or more of it is body motion) is character animation from its first picture to its last
    for s in m['steps']:
        T = s['T']; d = s.get('do')
        if d == 'stepout': char.append((T, T + max(.01, s.get('in') or .3)))
        elif d == 'sway' and s.get('kind') == 'pitch':
            dur = s.get('dur') or 1; char.append((T, T + min(dur, s.get('in') or .4))); char.append((T + dur - min(dur, s.get('out') or .5), T + dur))
        elif d == 'hop' and s.get('on') in (None, 'self'): char.append((T, T + (s.get('dur') or .3)))
        elif d == 'punch':
            i = min(.5, max(.03, s.get('in') or .08)); h = min(1.5, max(0, .12 if s.get('hold') is None else s['hold'])); o = min(1.5, max(.05, s.get('out') or .3))
            cam.append((T, T + i)); cam.append((T + i + h, T + i + h + o))
        elif d == 'cam':
            if s.get('tug'): cam.append((T, T + (s.get('dur') or .22)))
            if s.get('zoom'): cam.append((T, T + max(.01, s.get('in') or .3)))
        elif d == 'shake': cam.append((T, T + (s.get('dur') or .3)))
        elif d == 'takeover': cam.append((T, T + ((s.get('out') or .3) if s.get('end') else min(1, max(.05, s.get('in') or .25)))))
        elif d == 'freeze': excl.append((T, T + (s.get('ms') or 70) / 1000.0))
        elif d == 'beat': excl.append((T, T + min(1.2, max(.04, s.get('sec') or .3))))
        elif d == 'pause': excl.append((T, T + (s.get('dur') or 1)))
    fx = m.get('fx') or {}
    for a, b in fx.get('cam') or []: cam.append((a, b))
    for a, b in fx.get('hitstop') or []: excl.append((a, b))
    life = [(a, b) for a, b in fx.get('life') or []]
    # the line's own window: a lip-sync hold says when its line began (skip) and a talking part too (talk.at)
    for q in m['plays']:
        if q.get('line'): talk.append((q['line'][0], q['line'][1]))
    char = union(clip_iv(char, 0, end))
    active = length(char)
    dead = longest(gaps(char + cam + excl + life, 0, end))
    tk = 0.0
    for a, b in union(clip_iv(talk, 0, end)): tk = max(tk, longest(gaps(char, a, b)))
    lo, hi = m['payoff'] - PAYOFF_WIN, m['payoff'] + PAYOFF_WIN
    live = sorted({k for k, a, b in layers_of(m) if b > lo and a < hi})
    return {'id': m['id'], 'file': m['file'], 'rev': m['rev'], 'slot': m['slot'], 'tier': m['tier'], 'total': round(end, 2), 'active_s': round(active, 2),
            'active_pct': round(100 * active / end, 1) if end else 0.0, 'dead_ms': int(round(dead * 1000)), 'talk_ms': int(round(tk * 1000)),
            'layers': len(live), 'live': live, 'held_s': round(length(clip_iv(held, 0, end)), 2), 'pacing': m.get('pacing')}


def misses(r):
    """What the move is short of against Tom's targets (empty: it meets them)."""
    t = TARGET.get(r['tier']);
    if not t: return ['no slot (not a kit move)']
    out = []
    if r['active_pct'] + 1e-9 < t[0] * 100: out.append('active %.1f%% under %d%%' % (r['active_pct'], t[0] * 100))
    if t[1] and r['active_s'] + 1e-9 < t[1]: out.append('active %.2f s under %.1f s' % (r['active_s'], t[1]))
    if r['dead_ms'] > DEAD_MAX * 1000: out.append('dead air %d ms over %d' % (r['dead_ms'], DEAD_MAX * 1000))
    if r['talk_ms'] > TALK_MAX * 1000: out.append('talk freeze %d ms over %d' % (r['talk_ms'], TALK_MAX * 1000))
    if r['layers'] < t[2]: out.append('payoff layers %d under %d' % (r['layers'], t[2]))
    return out


def worse(r, b):
    out = []
    if r['active_pct'] < b['active_pct'] - TOL['active_pct']: out.append('active %.1f%% was %.1f%%' % (r['active_pct'], b['active_pct']))
    if r['active_s'] < b['active_s'] - TOL['active_s'] and r['active_pct'] < b['active_pct'] - TOL['active_pct']: out.append('active %.2f s was %.2f s' % (r['active_s'], b['active_s']))
    if r['dead_ms'] > b['dead_ms'] + TOL['dead_ms']: out.append('dead air %d ms was %d' % (r['dead_ms'], b['dead_ms']))
    if r['talk_ms'] > b['talk_ms'] + TOL['talk_ms']: out.append('talk freeze %d ms was %d' % (r['talk_ms'], b['talk_ms']))
    if r['layers'] < b['layers']: out.append('payoff layers %d was %d' % (r['layers'], b['layers']))
    return out


def verdict(rows, base):
    """The gate: (fails, the waits label of every move that is short and held). See the three rules at the top."""
    fails = []; waits = []
    for r in rows:
        b = base['moves'].get(r['id']); short = misses(r); own = r.get('pacing')
        if b and worse(r, b): fails.append('%s got worse than its baseline: %s' % (r['id'], '; '.join(worse(r, b))))
        if own == 'target' and short: fails.append('%s is marked pacing target and misses: %s' % (r['id'], '; '.join(short)))
        elif short and (own == 'fix4' or (b and b.get('waits'))): waits.append('fix4' if own == 'fix4' else b['waits'])
        elif short and (not b or b.get('rev') != r['rev']) and own != 'target':
            fails.append('%s (rev %s, baseline %s) misses Tom\'s pacing minimums: %s. Retime it for free (docs/MOVE_FILES.md "Pacing"), or, if it needs a paid bridge, mark assembly.pacing "fix4".' % (r['id'], r['rev'], b.get('rev') if b else 'none', '; '.join(short)))
    for mid in base['moves']:
        if not any(r['id'] == mid for r in rows): fails.append('%s is in the baseline and no longer an assembled, baked move (remove it with --write-baseline and say why)' % mid)
    return fails, waits


def selftest():
    """The gate's own rules on made-up rows (so a change here that lets a move through is caught on every run)."""
    ok = dict(id='move:a', rev=3, tier=2, total=5.0, active_s=3.4, active_pct=68.0, dead_ms=200, talk_ms=250, layers=3, pacing=None)
    short = dict(ok, active_s=2.0, active_pct=40.0, dead_ms=900)
    B = lambda **k: {'moves': {'move:a': dict(dict(rev=3, tier=2, total=5.0, active_s=3.4, active_pct=68.0, dead_ms=200, talk_ms=250, layers=3), **k)}}
    bad = []
    def t(name, got, want):
        if bool(got) != want: bad.append('pacing selftest: ' + name)
    t('a move at its baseline passes', verdict([ok], B())[0], False)
    t('a move that meets the minimums and has no baseline passes', verdict([ok], {'moves': {}})[0], False)
    t('less active than the baseline fails', verdict([dict(ok, active_pct=60.0, active_s=3.0)], B())[0], True)
    t('more dead air than the baseline fails', verdict([dict(ok, dead_ms=240)], B(dead_ms=100))[0], True)
    t('a longer talk freeze than the baseline fails', verdict([dict(ok, talk_ms=290)], B(talk_ms=100))[0], True)
    t('fewer payoff layers than the baseline fails', verdict([dict(ok, layers=3)], B(layers=5))[0], True)
    t('a short move with no baseline fails', verdict([short], {'moves': {}})[0], True)
    t('a short move whose rev changed fails', verdict([dict(short, rev=4)], {'moves': {'move:a': dict(short, rev=3)}})[0], True)
    t('a short move at its baseline rev passes (nobody touched it)', verdict([short], {'moves': {'move:a': dict(short)}})[0], False)
    t('a short move that waits for paid bridges passes, whatever its rev', verdict([dict(short, rev=9)], {'moves': {'move:a': dict(short, waits='fix4')}})[0], False)
    t('a waiting move that gets worse still fails', verdict([dict(short, rev=9, dead_ms=1500)], {'moves': {'move:a': dict(short, waits='fix4')}})[0], True)
    t('a new move marked fix4 in its own file passes', verdict([dict(short, pacing='fix4')], {'moves': {}})[0], False)
    t('a move marked target that is short fails even when it waits', verdict([dict(short, pacing='target')], {'moves': {'move:a': dict(short, waits='fix4')}})[0], True)
    t('a baseline move that is gone fails', verdict([], B())[0], True)
    t('a Capstone under 6.5 s of animation is short', misses(dict(ok, tier=5, total=10.0, active_s=6.0, active_pct=66.0, layers=6)), True)
    t('a Capstone at 6.5 s, 65%, 6 layers meets them', misses(dict(ok, tier=5, total=10.0, active_s=6.5, active_pct=65.0, layers=6)), False)
    t('a Basic at 60% with 2 layers meets them', misses(dict(ok, tier=1, total=4.0, active_s=2.4, active_pct=60.0, layers=2)), False)
    t('dead air of 260 ms is short', misses(dict(ok, dead_ms=260)), True)
    t('a talk freeze of 310 ms is short', misses(dict(ok, talk_ms=310)), True)
    return bad



def measure_all(spec=None):
    D = plan(spec); P = Pictures(D['clips'])
    return [measure(m, P) for m in D['moves']], D


# ---------- data/b3-still.js (animpace1c): which pictures of a clip move the body ----------
STILL = os.path.join(ROOT, 'data', 'b3-still.js')
STILL_HEAD = ("// data/b3-still.js: which pictures of a battle clip move the body. WRITTEN BY `python3 -I tools/movebench/pacing_test.py --write-still`; never edit it by hand.\n"
              "// One character a picture of the clip: 1 where the picture differs from the one before it by more than 4% of the figure's pixels (a mouth swap measures 1 to 3%), else 0.\n"
              "// engine/b3-fxkit.js reads it to find the held stretches of a move (animpace1c: the automatic life of held parts). A clip that is not here counts as moving.\n")


def still_table(D):
    """For every clip an assembled move shows: one character a picture, 1 where it differs from the picture before by more than MOTION (the same measure as measure())."""
    P = Pictures(D['clips']); out = {}
    for cid in sorted(D['clips']):
        n = len(D['clips'][cid]['rects']); bits = ['0']
        for i in range(1, n): bits.append('1' if P.diff((cid, i - 1), (cid, i)) > MOTION else '0')
        out[cid] = ''.join(bits); P.cache.clear(); P.atlas.pop(cid, None)
    return out


def still_text(T): return STILL_HEAD + 'const B3_STILL={\n' + ',\n'.join('%s:"%s"' % (json.dumps(k), T[k]) for k in sorted(T)) + '\n};\n'


def still_read():
    if not os.path.exists(STILL): return None
    return dict(re.findall(r'^"([^"]+)":"([01]*)"', open(STILL, encoding='utf-8').read(), re.M))


def still_check(D):
    """(fails, notes): an entry that no longer matches its clip (the clip was baked again) fails; a clip with no entry is a note (the game adds no life on it until the table is written again)."""
    cur = still_read()
    if cur is None: return ['data/b3-still.js is missing: run python3 -I tools/movebench/pacing_test.py --write-still'], []
    T = still_table(D); stale = sorted(k for k in T if k in cur and cur[k] != T[k]); new = sorted(k for k in T if k not in cur)
    fails = ['data/b3-still.js no longer matches %d clip(s) that were baked again (%s): run python3 -I tools/movebench/pacing_test.py --write-still and ship the file with a new tag' % (len(stale), ', '.join(stale[:6]))] if stale else []
    notes = ['data/b3-still.js has no entry for %d clip(s) (%s): the game adds no life to their held stretches until you run python3 -I tools/movebench/pacing_test.py --write-still' % (len(new), ', '.join(new[:6]))] if new else []
    return fails, notes


def summary(rows):
    med = lambda k: statistics.median([r[k] for r in rows]) if rows else 0
    caps = [r for r in rows if r['tier'] == 5]
    return {'moves': len(rows), 'seconds': round(sum(r['total'] for r in rows), 1), 'held_seconds': round(sum(r['held_s'] for r in rows), 1),
            'median_active_pct': med('active_pct'), 'median_dead_ms': med('dead_ms'), 'median_talk_ms': med('talk_ms'),
            'talk_freeze_moves': sum(1 for r in rows if r['talk_ms'] > TALK_MAX * 1000), 'capstones_under_6_5': '%d of %d' % (sum(1 for r in caps if r['active_s'] < 6.5), len(caps)),
            'under_layer_minimum': sum(1 for r in rows if TARGET.get(r['tier']) and r['layers'] < TARGET[r['tier']][2]), 'meet_targets': sum(1 for r in rows if not misses(r))}


def report(rows):
    print('%-44s %-4s %6s %7s %6s %7s %7s %6s  %s' % ('move', 'tier', 'total', 'active', '%', 'dead ms', 'talk ms', 'layers', 'short of'))
    for r in sorted(rows, key=lambda r: (r['tier'] or 9, r['id'])):
        t = TARGET.get(r['tier'])
        print('%-44s %-4s %6.2f %7.2f %6.1f %7d %7d %3d/%-2s  %s' % (r['id'][5:], 'T%s' % r['tier'], r['total'], r['active_s'], r['active_pct'], r['dead_ms'], r['talk_ms'], r['layers'], t[2] if t else '-', '; '.join(misses(r))))
    print(json.dumps(summary(rows)))


def main():
    a = sys.argv[1:]
    spec = a[a.index('--spec') + 1] if '--spec' in a else None
    if '--write-still' in a:
        T = still_table(plan(None)); old = still_read() or {}
        T = dict(old, **T)   # a clip no assembled move shows today keeps its entry
        open(STILL, 'w', encoding='utf-8').write(still_text(T))
        print('data/b3-still.js written: %d clips, %d pictures, %d clips with no body motion at all; changed: %d' % (len(T), sum(len(v) for v in T.values()), sum(1 for v in T.values() if '1' not in v), sum(1 for k in T if old.get(k) != T[k])))
        return
    rows, D = measure_all(spec)
    if '--json' in a:
        json.dump({'rows': rows, 'summary': summary(rows)}, open(a[a.index('--json') + 1], 'w'), indent=1)
    if '--report' in a or spec:
        report(rows)
        if spec: return
    base = json.load(open(BASE, encoding='utf-8')) if os.path.exists(BASE) else {'moves': {}}
    if '--write-baseline' in a:
        why = a[a.index('--why') + 1] if '--why' in a else ''
        allow = set(a[a.index('--allow-worse') + 1].split(',')) if '--allow-worse' in a else set()
        bad = ['%s: %s' % (r['id'], '; '.join(worse(r, base['moves'][r['id']]))) for r in rows if r['id'] in base['moves'] and worse(r, base['moves'][r['id']]) and r['id'] not in allow and r['id'][5:] not in allow]
        if bad:
            print('NOT WRITTEN: a baseline never gets worse (name the move with --allow-worse and say why in --why):'); [print('  ' + x) for x in bad]; sys.exit(1)
        moves = {}
        for r in rows:
            e = {k: r[k] for k in ('rev', 'tier', 'total', 'active_s', 'active_pct', 'dead_ms', 'talk_ms', 'layers')}
            old = base['moves'].get(r['id'], {})
            if misses(r) and (old.get('waits') or '--mark-waits' in a or '--mark-auto' in a):
                # --mark-auto (animpace1e): what the move waits for is read from what it is short of. Short of active character animation: new bridges (fix4, paid, on hold).
                # Short only of the talk rule (and nothing a free effect cannot give): the free talk-over-action batch.
                auto = 'fix4' if any(x.startswith('active') for x in misses(r)) else 'talkover' if any(x.startswith('talk freeze') for x in misses(r)) else (old.get('waits') or 'fix4')
                e['waits'] = a[a.index('--mark-waits') + 1] if '--mark-waits' in a else auto if '--mark-auto' in a else old['waits']; e['short'] = misses(r)
            moves[r['id']] = e
        hist = (base.get('history') or []) + [{'at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'), 'why': why, 'summary': summary(rows)}]
        out = {'about': 'tools/movebench/pacing_test.py: each assembled move\'s pacing numbers. Written only by --write-baseline. waits fix4: the move needs paid bridges (card Fix 4, on hold) and is not failed for missing the targets. waits talkover: it is short only of the talk rule and waits for the free talk-over-action batches.',
               'targets': {'active_pct': {'T1': 60, 'T2': 65, 'T3': 65, 'T4': 65, 'T5': 65}, 'capstone_active_s': 6.5, 'dead_ms': 250, 'talk_ms': 300, 'payoff_layers': {'T1': 2, 'T2': 3, 'T3': 4, 'T4': 4, 'T5': 6}},
               'history': hist[-12:], 'moves': moves}
        json.dump(out, open(BASE, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(BASE, 'a').write('\n')
        print('baseline written: %d moves, %d meet the targets, waiting: %s' % (len(moves), sum(1 for r in rows if not misses(r)), json.dumps({w: sum(1 for e in moves.values() if e.get('waits') == w) for w in sorted({e['waits'] for e in moves.values() if e.get('waits')})})))
        return
    fails, waits = verdict(rows, base)
    fails += selftest()
    sf, snotes = still_check(D); fails += sf
    for n in snotes: print('note: ' + n)
    S = summary(rows)
    wtxt = ', '.join('%d %s' % (waits.count(w), {'fix4': 'wait for paid bridges (Fix 4, on hold)', 'animpace1': 'wait for the free fixes of card c-animpace1', 'talkover': 'wait for the free talk-over-action batches (card c-talkover1 onward)'}.get(w, 'wait: ' + w)) for w in sorted(set(waits))) or 'none waiting'
    print('pacing: %d moves, %.0f s; median active %.1f%%, median dead air %d ms, median talk freeze %d ms; %d meet the targets; %s%s' % (
        S['moves'], S['seconds'], S['median_active_pct'], S['median_dead_ms'], S['median_talk_ms'], S['meet_targets'], wtxt, '' if D.get('fxkit') else ' (engine/b3-fxkit.js not built yet)'))
    if D['skipped']: print('not measured (parts not baked): ' + ', '.join(os.path.basename(s['file']) for s in D['skipped']))
    print('FAILS:', json.dumps(fails, ensure_ascii=False) if fails else '[]')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
