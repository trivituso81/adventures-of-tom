#!/usr/bin/env python3
"""tools/idle_loop.py: build every family idle as ONE breath and ONE blink rhythm (idlerate1, 2026-12-05)

  python3 -I tools/idle_loop.py plan  [people...]     bake a plain scratch copy of each upload, find its calm breathing and its blinks, write idle_plan.json in the scratch folder
  python3 -I tools/idle_loop.py build [people...]     write the loops (tools/idle_loop/<id>.json) and bake them into a scratch folder, then print the table
  python3 -I tools/idle_loop.py install [people...]   copy the scratch bakes into art/clips/ and data/clips/ with the cache tag in TAG

Targets (Tom 12-04 22:40, "best practice in modern video games"; checked against a quick search, none changed):
  breathing  one full cycle every 4.0 s (15 a minute), the same for everyone.
  blinks     a gap of 3 to 5 s between blinks, each gap different (never a fixed beat), now and then a double blink; one blink lasts 0.15 to 0.25 s
             (closing a little faster than opening); the same for everyone; no two people blink at the same moment.

How a loop is made (the pictures are the person's own upload frames, nothing is generated or paid for; no picture is edited):
  1. Breathing. The longest stretch of the upload in which the eyes stay open and the chest goes from one end of a breath to the other (CALM). The
     loop shows it forward and then backward (the way the game plays every idle loop that is not forward-only), 2.0 s each way, so one cycle is exactly
     4.0 s. Five cycles make a 20 s loop, played forward only (D.wrap).
  2. Blinks. The upload's own blink (its pictures from just before the lids move to just after they are open) is put in over the calm breathing at a
     chosen moment, played at its own speed: pictures of the closing a little faster than those of the opening, the whole of it 0.2 s long by the
     tool's own measure. The breathing under it carries on, so a blink never changes the breath. The moment is picked where the calm picture and the
     blink's first and last pictures look most alike (smallest difference over the whole figure), so nothing jumps.
  3. Rhythm. One blink in every cycle (so the average gap is 4.0 s), each a little earlier or later than the 4 s beat (gaps of 3.2 to 4.8 s, all different,
     the wrap included); in each person's loop one blink is a double (the second 0.2 s after the first closes). Which moments: a search over all nine
     together so that no two people's blinks ever overlap, for any two party slots (the game plays an idle at t + slot x 0.7 s).
The sequences are written with `bake_clip.py --seq`.
"""
import json, os, pickle, random, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import idle_rate as R

BAKER = os.path.join(ROOT, 'tools', 'clip-bake', 'bake_clip.py')
SCRATCH = os.environ.get('IDLE_SCRATCH', os.path.join(tempfile.gettempdir(), 'idle_loop'))
FPS = 24.0
CYCLE_MS = 4000          # one full breath
CYCLES = 5               # a loop is five breaths, 20 s
LOOP_MS = CYCLE_MS * CYCLES
BLINK_MS = 210           # target length of one blink by the tool's measure (time under the halfway line)
CLOSE_FAST, OPEN_SLOW = 0.85, 1.15      # a picture of the closing stays up 85% of the average, of the opening 115%
GAP_MIN, GAP_MAX = 3200, 4800           # between two blink starts (the target is 3000 to 5000)
DOUBLE_AFTER = 200       # a double blink: the second starts this long after the first one is open again
CHEST_W = 3.0            # seam cost: a chest hop of 1% of the figure counts as this many normal picture steps
FIRST_MIN, FIRST_MAX = 1200, 3600   # guard idles: the first blink comes 1.2 to 3.6 s after the rise ends (the loop always starts there)
SLOT_MS = 700            # the game plays an idle at t + slot * SLOT_MS (engine/b3-clips.js)
RAW = os.path.join(ROOT, 'art', 'raw', 'clips')
# IDLE_MODE=guard (guardidlerate1): the nine GUARD idles (the held stance after the guard rise) instead of the standing idles. Their source is the animator's guard idle video, every
# second frame, the figure size and feet from the standing picture of each person's guard clip (--stand), the loop must start on its first picture (the pose the rise ends on)
# and nobody's loop can start at another point, so the offset between people is in the schedules only.
GUARD = os.environ.get('IDLE_MODE') == 'guard'
SUF = '-guardidle' if GUARD else '-idle'
# gracefit1 (2026-12-06): the figure rows are the STANDING figure's height in the person's own battle idle (Grace 90, Rose 83, Boppy 66.8 in CUT below). Every guard was first baked at 99, which
# is only right for Tom, TNB, Amy and Deedee: Grace's guard was drawn 8.8 percent bigger than her idle, so she is 90 here. Rose, Boppy (and Justin, Olivia) still say 99: card c-gracefit2.
GCUT = {'tom': (68, 2, 99, 0), 'tnb': (69, 2, 100, 0), 'rose': (68, 2, 99, 0), 'amy': (70, 2, 99, 0), 'olivia': (72, 2, 99, 0),
        'grace': (68, 2, 90, 0), 'deedee': (68, 2, 99, 0), 'boppy': (68, 2, 99, 0), 'justin': (68, 2, 99, 0)}


def source(p):
    return os.path.join(ROOT, 'art', 'raw', 'studio', 'guard', '%s-guard-idle.mp4' % p) if GUARD else os.path.join(RAW, 'own-%s-idle-t1.mp4' % p)


def extra(p):
    if not GUARD: return []
    if p != 'tnb': return ['--stand', os.path.join(RAW, 'studio-%s-guard-rise-lower-t1.mp4:0' % p)]
    # TNB's guard rise clip is 732 wide and his guard idle 720: the standing outline is taken from the middle 720 columns of the rise clip's first picture (offset 6 gives the existing tnb-guardidle byte for byte)
    out = os.path.join(SCRATCH, 'tnb-guard-stand.mp4'); os.makedirs(SCRATCH, exist_ok=True)
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(RAW, 'studio-tnb-guard-rise-lower-t1.mp4'), '-vf', 'crop=720:1280:6:0', '-frames:v', '3', out], check=True)
    return ['--stand', out + ':0']


# how each upload was cut before (tools/guidegen/recipe.py bake_args and the clip headers): last video frame, step, figure rows, unshadow
CUT = {'tom': (72, 1, 99, 0), 'tnb': (72, 1, 100, 0), 'rose': (72, 1, 83, 0), 'amy': (72, 1, 99.5, 0), 'olivia': (69, 2, 210, 0),
       'grace': (135, 2, 90, 0), 'deedee': (72, 1, 99.3, 0), 'boppy': (72, 2, 66.8, 1), 'justin': (72, 2, 186, 1)}
if GUARD: CUT = GCUT
PEOPLE = list(CUT)
# graceidle1 (2026-12-05): Grace's loop is hand-built from her upload's own pictures in order (tools/idle_loop/grace.json); her upload is a head sway, so the breath-and-blink search below makes it jerky. Never run plan, build or install for grace.
# Amy's upload is not a still idle: her eyes go from a smiling squint to wide open and back while she settles (dark share 69, then 100, then 67). Her
# only real calm breathing is the squint at the start (pictures 0 to 13), so her blink is the part of the upload that starts and ends in that squint.
# TNB has two real blinks (pictures 9 to 20 and 42 to 50) but the second one dips less in the eye box, so one dark-share line cannot count both: the loop uses the first only,
# and breathes on pictures 23 to 40 (eyes open, chest coming back down).
OVERRIDE = {'amy': dict(stretches=[(36, 52)], calm_run=(0, 13)), 'tnb': dict(stretches=[(8, 22)], calm_run=(23, 40))}

if GUARD: OVERRIDE = {}     # the standing hand settings above are for the standing uploads; a guard upload gets its own only where the contact sheet shows the search is wrong


def baker_run(root, vid, cid, owner, args):
    os.makedirs(os.path.join(root, 'tools', 'clip-bake'), exist_ok=True); shutil.copy(BAKER, os.path.join(root, 'tools', 'clip-bake', 'bake_clip.py'))
    r = subprocess.run([sys.executable, '-I', os.path.join(root, 'tools', 'clip-bake', 'bake_clip.py'), vid, cid, owner, *args], capture_output=True, text=True, cwd=root)
    if r.returncode: sys.exit('the baker failed for %s: %s' % (cid, (r.stderr or r.stdout)[-600:]))
    return r.stdout


def plain(p):
    """A scratch bake of the whole upload, every kept picture once, in order (no speed change): the pictures the loop is made of."""
    last, step, fig, uns = CUT[p]; root = os.path.join(SCRATCH, 'plain', p)
    shutil.rmtree(root, ignore_errors=True)
    baker_run(root, source(p), p + SUF, p,
              ['--first', '0', '--last', str(last), '--step', str(step), '--kind', 'loop', '--fig-rows', str(fig), '--fps', '24', '--k', '4'] + extra(p) + (['--unshadow'] if uns else []))
    return os.path.join(root, 'data', 'clips', p + SUF + '.js')


def runs(mask, join=3):
    """(first, last) of every stretch of True, stretches closer than `join` pictures made one."""
    out = []; i = 0
    while i < len(mask):
        if mask[i]:
            k = i
            while k + 1 < len(mask) and mask[k + 1]: k += 1
            if out and i - out[-1][1] <= join: out[-1] = (out[-1][0], k)
            else: out.append((i, k))
            i = k + 1
        else: i += 1
    return out


def analyse(p, fresh=False):
    cache = os.path.join(SCRATCH, 'analysis-%s.pkl' % p)
    if not fresh and os.path.exists(cache): return pickle.load(open(cache, 'rb'))
    a = _analyse(p); os.makedirs(SCRATCH, exist_ok=True); pickle.dump(a, open(cache, 'wb')); return a


def _analyse(p):
    js = plain(p); j, fr = R.frames(js); eyes = R.eyes_file()
    chest, dk, _ = R.per_picture(j, fr, eyes[p]); lv = R.levels(dk); n = len(fr); step = CUT[p][1]
    closing = [r for r in runs(dk < lv[0])] if lv else []
    # a blink stretch: from the last picture before the lids start to move to the first picture with the eyes open again
    stretches = []
    for a, b in closing:
        loc = float(np.median(dk[max(0, a - 8):max(1, a - 3)])) if a > 3 else float(np.percentile(dk, 85))
        top = max(loc, float(np.median(dk[min(n - 1, b + 3):min(n, b + 9)])) if b < n - 4 else loc)
        mn = float(np.min(dk[a:b + 1])); rec = mn + 0.9 * (top - mn)       # the lids count as open again at 90% of the way back
        p0 = a
        while p0 > max(0, a - 6) and dk[p0 - 1] < rec and dk[p0 - 1] < dk[p0] + 3: p0 -= 1
        q0 = b
        while q0 < min(n - 1, b + 6) and dk[q0 + 1] < rec: q0 += 1       # at most six pictures (a quarter second) of opening: an eye that settles lower after a blink would run on
        stretches.append((max(0, p0 - 1), min(n - 1, q0 + 1)))
    blink_pics = np.zeros(n, bool)
    if p in OVERRIDE: stretches = OVERRIDE[p]['stretches']
    for a, b in stretches: blink_pics[max(0, a - 1):b + 2] = True
    if p in OVERRIDE: blink_pics[:] = True; blink_pics[OVERRIDE[p]['calm_run'][0]:OVERRIDE[p]['calm_run'][1] + 1] = False
    # CALM: a stretch of blink-free pictures that the loop plays forward and back. Its two ends are where the breath turns round, so they
    # should be near the ends of a breath; it should move enough to be seen; and the blink's first and last pictures should look like some picture of it.
    j2, fr2 = j, fr; D = diffs(fr2); nb = float(np.median([D[i, i + 1] for i in range(n - 1)])); best = None
    for ra, rb in runs(~blink_pics, join=0):
        for sa in range(ra, rb - 3):
            if GUARD and sa != 0: continue          # a guard idle always starts on its first picture (the pose the rise ends on), so the breathing starts there
            for eb in range(sa + 4, rb + 1):
                amp = abs(chest[eb] - chest[sa])
                if amp < 0.15: continue
                slope = (abs(chest[min(n - 1, sa + 1)] - chest[max(0, sa - 1)]) + abs(chest[min(n - 1, eb + 1)] - chest[max(0, eb - 1)])) / (2 * amp)
                t = range(sa, eb + 1)
                joins = [min(8.0, (min(D[a0][i] for i in t) + min(D[b0][i] for i in t)) / (2 * nb)) for a0, b0 in stretches] or [0]
                score = min(amp, 1.2) - 0.10 * float(np.mean(joins)) - 0.3 * slope
                if best is None or score > best[0]: best = (score, amp, sa, eb, (ra, rb), float(np.mean(joins)))
    return dict(who=p, js=js, step=step, n=n, chest=chest.tolist(), dk=dk.tolist(), levels=list(lv) if lv else None, stretches=stretches, D=D, nb=nb,
                calm=dict(amp=best[1], s=best[2], e=best[3], run=best[4], join=best[5]) if best else None)



def diffs(fr):
    """D[i][j]: mean absolute difference of two pictures (grey, half size) over the figure of either: how much a cut from one to the other would show."""
    g = [R.gray(f)[::2, ::2] for f in fr]; m = [np.asarray(f)[::2, ::2, 3] > 100 for f in fr]; n = len(fr); D = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            u = m[i] | m[j]; D[i, j] = D[j, i] = float(np.abs(g[i] - g[j])[u].mean())
    return D


def cmd_plan(names):
    out = {}
    for p in names:
        a = analyse(p); c = a['calm']
        out[p] = {k: v for k, v in a.items() if k not in ('chest', 'dk', 'D')}
        print('%-7s %d pictures (every %d video frame, a normal step between neighbours is %.1f)  blinks at pictures %s' % (p, a['n'], a['step'], a['nb'], a['stretches']))
        print('        calm breathing: pictures %s to %s (chest swing %.2f%% of the figure), blink joins on average %.1fx a normal step (2 or less: seamless)' % (c and c['s'], c and c['e'], c['amp'] if c else 0, c['join'] if c else 0))
    os.makedirs(SCRATCH, exist_ok=True); json.dump(out, open(os.path.join(SCRATCH, 'idle_plan.json'), 'w'), indent=1, default=str)


SHIFTS = [0]       # idlerate1: the game no longer shifts an idle by its party slot (engine/b3-clips.js), so the offset between people is baked into each loop


def stretch_times(a, p0):
    """How long each picture of blink stretch p0 stays up (ms): the closing a little faster than the opening, the whole scaled so the time under the halfway line is BLINK_MS."""
    A = a['dk']; x0, x1 = a['stretches'][p0]; seg = np.array(A[x0:x1 + 1]); m = int(np.argmin(seg))
    w = np.array([CLOSE_FAST if i <= m else OPEN_SLOW for i in range(len(seg))]); t = np.cumsum(w) - w / 2
    half = seg.min() + 0.5 * (max(seg[0], seg[-1]) - seg.min())
    i = m
    while i > 0 and seg[i - 1] < half: i -= 1
    j = m
    while j < len(seg) - 1 and seg[j + 1] < half: j += 1
    tl = t[i - 1] + (half - seg[i - 1]) / (seg[i] - seg[i - 1]) * (t[i] - t[i - 1]) if i > 0 else t[0]
    tr = t[j] + (half - seg[j]) / (seg[j + 1] - seg[j]) * (t[j + 1] - t[j]) if j < len(seg) - 1 else t[-1]
    return w * (BLINK_MS / max(tr - tl, 1e-6))


def calm_pic(c, t):
    x = t % CYCLE_MS; half = CYCLE_MS / 2
    pos = c['s'] + (c['e'] - c['s']) * x / half if x < half else c['e'] - (c['e'] - c['s']) * (x - half) / half
    return int(round(pos))


def candidates(p, a, rng, count=500, tol=(1.4, .8)):
    """Valid blink schedules for one person: a start time for each of five cycles (gaps 3.2 to 4.8 s, all different, the wrap included), one double blink."""
    c, D, nb, st = a['calm'], a['D'], a['nb'], a['stretches']; tm = [stretch_times(a, k) for k in range(len(st))]; B = [float(sum(x)) for x in tm]
    grid = list(range(0, CYCLE_MS, 50))
    def cost(k, ph):
        i0 = calm_pic(c, ph - 1); i1 = calm_pic(c, ph + B[k]); ch = a['chest']
        return (D[st[k][0]][i0] + D[st[k][1]][i1]) / (2 * nb) + CHEST_W * (abs(ch[st[k][0]] - ch[i0]) + abs(ch[st[k][1]] - ch[i1])) / 2
    best = [min(cost(k, ph) for ph in grid) for k in range(len(st))]
    ok = [{ph for ph in grid if cost(k, ph) <= best[k] * tol[0] + tol[1]} for k in range(len(st))]
    out = []; tries = 0
    while len(out) < count and tries < count * 400:
        tries += 1; sk = [rng.randrange(len(st)) for _ in range(CYCLES)]; ph = [rng.choice(sorted(x for x in ok[sk[0]] if not GUARD or FIRST_MIN <= x <= FIRST_MAX))] if any(not GUARD or FIRST_MIN <= x <= FIRST_MAX for x in ok[sk[0]]) else [rng.choice(sorted(ok[sk[0]]))]
        for q in range(1, CYCLES):
            opts = [x for x in ok[sk[q]] if abs(x - ph[-1]) <= 750]
            if not opts: break
            ph.append(rng.choice(sorted(opts)))
        if len(ph) < CYCLES: continue
        d = rng.randrange(CYCLES); sd = sk[d]; t2 = ph[d] + B[sk[d]] + DOUBLE_AFTER; sd2 = (sd + 1) % len(st) if len(st) > 1 else sd
        if cost(sd2, t2 % CYCLE_MS) > best[sd2] * tol[0] + tol[1]: continue
        ev = []                                               # (start ms, stretch) for every blink of the loop, in order
        for q in range(CYCLES):
            ev.append((q * CYCLE_MS + ph[q], sk[q]))
            if q == d: ev.append((q * CYCLE_MS + t2, sd2))
        gaps = [(ev[(i + 1) % len(ev)][0] + (LOOP_MS if i + 1 == len(ev) else 0)) - ev[i][0] for i in range(len(ev))]
        inner = [i for i, e in enumerate(ev) if e[0] == d * CYCLE_MS + ph[d]][0]
        norm = [g for i, g in enumerate(gaps) if i != inner]
        if min(norm) < GAP_MIN or max(norm) > GAP_MAX: continue
        sg = sorted(norm)
        if any(sg[i + 1] - sg[i] < 80 for i in range(len(sg) - 1)): continue
        cs = float(np.mean([cost(e[1], e[0] % CYCLE_MS) for e in ev]))
        out.append(dict(ev=ev, d=d, gaps=gaps, cost=cs))
    return out, tm


def onsets(cand): return [e[0] for e in cand['ev']]


def circ(x): x = x % LOOP_MS; return min(x, LOOP_MS - x)


def sep_all(oa, ob):
    """Distance between a blink start of A and one of B for every slot shift of the game: an array, smallest value last axis."""
    x = np.array(oa)[:, None, None] - np.array(ob)[None, :, None] - np.array(SHIFTS)[None, None, :]; x = np.mod(x, LOOP_MS)
    return np.minimum(x, LOOP_MS - x)


def joint(cands, rng, iters=500000, want=365):
    """Pick one schedule and one starting point in the 20 s loop for each person, so that no two blink starts (anyone's, the doubles' second blinks included)
    come closer than `want` ms. Penalty = sum of squares of the shortfall; lowest wins, seam cost breaks ties."""
    names = list(cands); R0 = (lambda: 0) if GUARD else (lambda: rng.randrange(0, LOOP_MS, 50))     # guard idles all start at their first picture: no rotation
    st = {n: (rng.randrange(len(cands[n])), R0()) for n in names}
    base = {n: [np.array(onsets(c)) for c in cands[n]] for n in names}
    on = lambda n, s_: np.mod(base[n][s_[0]] + s_[1], LOOP_MS)
    pen = lambda x, y: float(np.sum(np.maximum(0, want - sep_all(x, y)) ** 2))
    def partial(n, s_): return sum(pen(on(n, s_), on(m, st[m])) for m in names if m != n)
    total = sum(partial(n, st[n]) for n in names) / 2; bestv = total; best = dict(st)
    for it in range(iters):
        n = rng.choice(names); new = (rng.randrange(len(cands[n])), R0()) if (GUARD or rng.random() < .5) else (st[n][0], (st[n][1] + rng.choice((-200, -100, -50, 50, 100, 200))) % LOOP_MS)
        d = partial(n, new) - partial(n, st[n]) + 0.05 * (cands[n][new[0]]["cost"] - cands[n][st[n][0]]["cost"])
        T = 30000 * (1 - it / iters) ** 3 + 30
        if d <= 0 or rng.random() < np.exp(-d / T): total += d; st[n] = new
        if total < bestv: bestv = total; best = dict(st)
    st = best; mn = min(float(sep_all(on(a, st[a]), on(b, st[b])).min()) for i, a in enumerate(names) for b in names[i + 1:])
    return st, (mn, bestv)


def sequence(p, a, cand, tm, rot=0):
    """The loop as a list of (video frame, ms): calm breathing forward and back, each blink put in at its own pace."""
    c = a['calm']; step = a['step']; pic = np.full(LOOP_MS, -1, int)
    for t in range(LOOP_MS): pic[t] = calm_pic(c, t)
    for t0, k in cand['ev']:
        tt = float(t0)
        for off, ms in zip(range(a['stretches'][k][0], a['stretches'][k][1] + 1), tm[k]):
            for x in range(int(round(tt)), int(round(tt + ms))): pic[x % LOOP_MS] = off
            tt += ms
    pic = np.roll(pic, int(rot)); frames, ms = [], []; i = 0
    while i < LOOP_MS:
        j = i
        while j + 1 < LOOP_MS and pic[j + 1] == pic[i]: j += 1
        frames.append(int(pic[i] * step)); ms.append(j - i + 1); i = j + 1
    return {'frames': frames, 'ms': ms}


SCHED = os.path.join(HERE, 'idle_schedule_guard.json' if GUARD else 'idle_schedule.json')


def cmd_schedule(names):
    rng = random.Random(1205); cands = {}; tms = {}; an = {}
    for p in names:
        an[p] = analyse(p)
        for tol in (((float(os.environ['IDLE_TOL'].split(',')[0]), float(os.environ['IDLE_TOL'].split(',')[1])),) if os.environ.get('IDLE_TOL') else ()) + ((1.4, .8), (1.8, 1.5), (2.5, 3.0)):
            cands[p], tms[p] = candidates(p, an[p], random.Random(sum(map(ord, p)) + 12), count=int(os.environ.get('IDLE_CANDS', 500)), tol=tol)
            if len(cands[p]) >= 50: break
        print('%-7s %d valid schedules, seam cost %.1f to %.1f (normal steps)' % (p, len(cands[p]), min(c['cost'] for c in cands[p]), max(c['cost'] for c in cands[p])))
    st, sc = joint(cands, rng, want=int(os.environ.get('IDLE_WANT', 365)), iters=int(os.environ.get('IDLE_ITERS', 500000)))
    allon = sorted((x, p) for p in names for x in np.mod(np.array(onsets(cands[p][st[p][0]])) + st[p][1], LOOP_MS))
    gaps = [(allon[(i + 1) % len(allon)][0] - allon[i][0]) % LOOP_MS for i in range(len(allon))]
    print('%d blink starts from %d people in one 20 s loop; closest two (anyone): %d ms apart, mean %d ms' % (len(allon), len(names), min(gaps), np.mean(gaps)))
    out = {p: dict(ev=[(int((t + st[p][1]) % LOOP_MS), k) for t, k in cands[p][st[p][0]]['ev']], rot=int(st[p][1]), d=cands[p][st[p][0]]['d'], gaps=cands[p][st[p][0]]['gaps'], cost=cands[p][st[p][0]]['cost'],
                _unrotated=[(int(t), k) for t, k in cands[p][st[p][0]]['ev']]) for p in names}
    json.dump(dict(min_sep_ms=int(min(gaps)), people=out), open(SCHED, 'w'), indent=1)


def cmd_build(names):
    sch = json.load(open(SCHED))['people']
    for p in names:
        a = analyse(p); tm = [stretch_times(a, k) for k in range(len(a['stretches']))]; sq = sequence(p, a, dict(ev=[tuple(e) for e in sch[p]['_unrotated']]), tm, sch[p]['rot'])
        d = os.path.join(HERE, 'idle_loop_guard' if GUARD else 'idle_loop'); os.makedirs(d, exist_ok=True); fj = os.path.join(d, p + '.json'); json.dump(sq, open(fj, 'w'))
        last, step, fig, uns = CUT[p]; root = os.path.join(SCRATCH, 'build', p); shutil.rmtree(root, ignore_errors=True)
        print(baker_run(root, source(p), p + SUF, p,
                        ['--seq', fj, '--first', '0', '--last', str(last), '--kind', 'loop', '--fig-rows', str(fig), '--fps', '24', '--k', '4'] + extra(p) + (['--unshadow'] if uns else [])).strip())


def cmd_install(names):
    for p in names:
        root = os.path.join(SCRATCH, 'build', p)
        for rel in ('art/clips/%s%s.webp' % (p, SUF), 'data/clips/%s%s.js' % (p, SUF)):
            if not os.path.exists(os.path.join(root, rel)): sys.exit('not baked yet: ' + rel)
            shutil.copy(os.path.join(root, rel), os.path.join(ROOT, rel)); print('installed', rel)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    names = sys.argv[2:] or PEOPLE
    if cmd == 'plan': cmd_plan(names)
    elif cmd == 'schedule': cmd_schedule(names)
    elif cmd == 'build': cmd_build(names)
    elif cmd == 'install': cmd_install(names)
    else: sys.exit(__doc__)
