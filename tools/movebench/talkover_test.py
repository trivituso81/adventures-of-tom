#!/usr/bin/env python3
"""movebench/talkover_test.py (animpace1d, card c-animpace1): talk over action. No browser.
Tom's override O1 (2026-12-11 21:45): the spoken line starts over active action, and a static talking hold is at most 0.30 s. A move in DONE has been retimed to that:
  T1 its line starts while a moving part plays, and that part has an open-mouth copy (parts[].talk);
  T2 while the line is being said, no lip-sync hold (two still pictures) lasts more than 0.30 s;
  T3 on every moving part the picture is the open-mouth copy exactly when the line's mouth timeline is open (rule E15), worked out here by itself;
  T4 every lip-sync hold picks the timeline up where the part before left it (its `skip` is its own start less the line's start);
  T5 every open-mouth copy has its clip's picture count and size and differs from it only in a box around the mouth;
  T6 the measurements written when the copies were made (claude/studio/animpace-pilot.json) hold: on every picture the face match and the lip match are at most 1 game pixel apart
     and the lip match is sure (0.75 or more);
  T7 a moving part still shows at least 8 pictures a second (B3C_MINPPS), and the move's hit and length are what its timing says.
FAIL when any of these breaks. Add a move to DONE in the push that retimes it.
Usage (repo root): python3 -I tools/movebench/talkover_test.py"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools', 'clip-bake'))
import talk_strip
HOLD_MAX = 0.30
# file -> the hit and the length its retime must keep, and the measurements file of its copies
DONE = {'data/moves/move-winged-shell-lock-on.json': {'hit': 1.25, 'total': 7.0, 'measured': 'claude/studio/animpace-pilot.json'}}
fails = []
def check(name, ok, info=''):
    print(('ok   ' if ok else 'FAIL ') + name + ((' | ' + str(info)[:400]) if info and not ok else ''))
    if not ok: fails.append(name)

def mouth_open(ms, sec, toggle):
    """The mouth timeline of a line that has no baked loudness: open on every other `toggle` from the line's start, closed from its end (engine/b3-clips.js b3cLipSeq)."""
    if ms < 0 or ms >= sec * 1000 + toggle * 1000: return False
    n = math.ceil(sec / toggle - 1e-6); k = int(ms // (toggle * 1000))
    return k < n and k % 2 == 0

for f, want in DONE.items():
    name = os.path.basename(f)[5:-5]; spec = json.load(open(os.path.join(ROOT, f), encoding='utf-8')); A = spec['live']['assembly']; parts = {p['id']: p for p in A['parts']}
    p = subprocess.run(['node', os.path.join(HERE, 'pacing_plan.js'), '--spec', f], capture_output=True, text=True, cwd=ROOT)
    if p.returncode: check(name + ': the timeline builds', False, p.stderr[-300:]); continue
    D = json.loads(p.stdout)
    if not D['moves']: check(name + ': the timeline builds', False, D.get('skipped')); continue
    m = D['moves'][0]; plays = m['plays']; lines = [q['line'] for q in plays if q.get('line')]
    check(name + ': it has a spoken line on its parts', bool(lines))
    if not lines: continue
    l0, l1 = lines[0]; env = os.path.join(ROOT, 'data', 'lipsync.js')
    baked = any((parts[q['part']].get('talk') or parts[q['part']].get('lipsync') or {}).get('line', '~') in open(env, encoding='utf-8').read() for q in plays if q.get('line'))
    at = lambda t: next((q for q in plays if q['at'] + q['T0'] <= t + 1e-6 < q['at'] + q['T0'] + q['dur'] + q['pad']), None)
    q0 = at(l0)
    check(name + ' T1 the line starts (%.2f s) while a moving part with an open-mouth copy plays' % l0, bool(q0) and not q0['lipsync'] and bool(parts[q0['part']].get('talk')), q0 and q0['part'])
    long = [(q['part'], round(min(q['at'] + q['dur'], l1) - max(q['at'], l0), 3)) for q in plays if q['lipsync'] and min(q['at'] + q['dur'], l1) - max(q['at'], l0) > HOLD_MAX + 1e-6]
    check(name + ' T2 while the line is said (%.2f to %.2f s) no lip-sync hold lasts more than %.2f s' % (l0, l1, HOLD_MAX), not long, long)
    bad = []; n_open = 0; n_all = 0
    if not baked:
        for q in plays:
            P = parts[q['part']]; T = P.get('talk')
            if q['lipsync'] or not T: continue
            for pic in q['pics']:
                n_all += 1; want_open = mouth_open(round((pic['t'] - T['at']) * 1000), T['sec'], T.get('toggle') or .1); is_open = pic['clip'] == T['clip']; n_open += is_open
                if want_open != is_open: bad.append((q['part'], pic['t'], 'open' if is_open else 'closed'))
        check(name + ' T3 on its moving parts the picture is the open-mouth copy exactly when the line\'s mouth is open (%d of %d pictures open)' % (n_open, n_all), not bad and n_open > 0, bad[:4])
    else: print('note ' + name + ': the line is baked, T3 reads its loudness in the game (not checked here)')
    skips = [(q['part'], parts[q['part']]['lipsync'].get('skip', 0), round(q['at'] - l0, 3)) for q in plays if q['lipsync'] and abs(parts[q['part']]['lipsync'].get('skip', 0) - (q['at'] - l0)) > 0.02]
    check(name + ' T4 every lip-sync hold picks the mouth timeline up where the part before left it (skip = its start less the line\'s start)', not skips, skips)
    pairs = sorted({(P['clip'], P['talk']['clip']) for P in A['parts'] if P.get('talk')}); t5 = []
    for base, talk in pairs:
        try:
            Ca, Cb = talk_strip.clip(base), talk_strip.clip(talk)
            if (Ca['n'], Ca['w'], Ca['h'], Ca['k']) != (Cb['n'], Cb['w'], Cb['h'], Cb['k']) or [r[2:6] for r in Ca['rects']] != [r[2:6] for r in Cb['rects']]: t5.append('%s and %s differ in count, size or outline' % (base, talk)); continue
            for i in range(Ca['n']):
                d = np.abs(np.asarray(talk_strip.frame(Ca, i)).astype(int) - np.asarray(talk_strip.frame(Cb, i)).astype(int)).max(2) > 40; ys, xs = np.where(d)
                if not len(xs): t5.append('%s picture %d is the same as its clip (no open mouth)' % (talk, i)); continue
                w, h = (xs.max() - xs.min() + 1) / Ca['k'], (ys.max() - ys.min() + 1) / Ca['k']
                if w > 24 or h > 16: t5.append('%s picture %d differs in a box of %.1f x %.1f game pixels (more than a mouth)' % (talk, i, w, h))
        except Exception as e: t5.append('%s: %s' % (talk, e))
    check(name + ' T5 each open-mouth copy (%s) has its clip\'s pictures, size and outline and differs only in a box around the mouth' % ', '.join(t for _, t in pairs), bool(pairs) and not t5, t5[:4])
    try:
        R = json.load(open(os.path.join(ROOT, want['measured']), encoding='utf-8')); C0 = talk_strip.clip(pairs[0][0]); fig = max(r[3] for r in C0['rects']) / C0['k']; vpg = R['video_figure_px'] / fig; rows = [(cid, r) for cid, L in R['clips'].items() for r in L]
        worst = max(r['err'] for _, r in rows) / vpg; weak = [(cid, r['frame'], r['lock']) for cid, r in rows if r['lock'] < 0.75]; miss = [t for _, t in pairs if t not in R['clips']]
        check(name + ' T6 on all %d pictures the face match and the lip match are at most 1 game pixel apart (worst %.2f; %.1f video pixels a game pixel) and the lip match is sure' % (len(rows), worst, vpg), worst <= 1.0 and not weak and not miss, [worst, weak[:3], miss])
    except Exception as e: check(name + ' T6 the measurements of its copies are on file', False, e)
    slow = [(q['part'], round(len(q['pics']) / q['dur'], 1)) for q in plays if not q['lipsync'] and parts[q['part']].get('talk') and len(q['pics']) / q['dur'] < 8]
    hit = (m.get('hits') or [m['payoff']])[0]
    check(name + ' T7 its moving parts show at least 8 pictures a second, its hit is at %.2f s and it lasts %.2f s' % (want['hit'], want['total']), not slow and abs(hit - want['hit']) < 1e-6 and abs(m['total'] - want['total']) < 1e-6, [slow, hit, m['total']])
print('FAILS:', json.dumps(fails) if fails else '[]'); sys.exit(1 if fails else 0)
