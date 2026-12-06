#!/usr/bin/env python3
"""studioapi1: the checks of data/studio-requests.json and of the `studio` shape on a board card. No dependencies (board_check.py and the board-sync job import it;
tools/art-library/studiogen.py, the runner, imports it too). Rules in the docstring of studiogen.py."""
import os, re, json

STEPS = ('pictures', 'clips', 'matte')
STEP_NAME = {'pictures': 'Make the pictures', 'clips': 'Make the clips', 'matte': 'Cut out the clips'}
EXT = {'pictures': 'png', 'clips': 'mp4', 'matte': 'webm'}
PRICE = {'pictures': .04, 'clips': .08, 'matte': .14}   # dollars per picture, per second of clip, per second of matte. The Bria page on fal lists $0.14 a second (the pilot assumed $0.05).
CLIP_EXTRA = .7   # H3 Max may run up to about 0.7 s longer than asked
NAME = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]*$')
PIC_EXT, VID_EXT = ('.png', '.jpg', '.jpeg', '.webp'), ('.mp4', '.mov', '.webm')
REQ_FILE = 'data/studio-requests.json'
ASPECTS = ('21:9', '16:9', '3:2', '4:3', '5:4', '1:1', '4:5', '3:4', '2:3', '9:16')   # polishloop4: a picture job may name its own aspect (fal's list); 9:16 when it names none


# ---- the request file: shape, estimates, order

def estimate(j):
    """(planned dollars, most it can cost) of one job. A clip may run up to 0.7 s longer than asked, and so then does its matte."""
    s = j['step']
    if s == 'pictures': return PRICE['pictures'], PRICE['pictures']
    secs = float(j['duration'] if s == 'clips' else j['secs'])
    return round(PRICE[s] * secs, 4), round(PRICE[s] * (secs + CLIP_EXTRA), 4)


def source_specs(j):
    """[(role, spec)] of a job's sources."""
    s = j.get('step')
    if s == 'pictures': return [('source %d' % (i + 1), x) for i, x in enumerate(j.get('sources') or [])]
    if s == 'clips': return [('first', j.get('first')), ('last', j.get('last'))]
    if s == 'matte': return [('source', j.get('source'))]
    return []


def deps(j):
    return [x['job'] for _, x in source_specs(j) if isinstance(x, dict) and isinstance(x.get('job'), int)]


def check_batch(bid, b):
    """The problems of one batch, as plain lines (empty list: fine)."""
    bad = []
    if not isinstance(b, dict) or not isinstance(b.get('jobs'), list) or not b['jobs']: return ['batch %s: no jobs' % bid]
    if 'cap' in b and not (isinstance(b['cap'], (int, float)) and b['cap'] > 0): bad.append('batch %s: cap is a number of dollars above 0' % bid)
    by = {}
    for j in b['jobs']:
        n = j.get('n') if isinstance(j, dict) else None
        if not isinstance(n, int) or isinstance(n, bool) or n < 1: bad.append('batch %s: a job number is not a whole number above 0 (%r)' % (bid, n)); continue
        w = 'batch %s job %d' % (bid, n)
        if n in by: bad.append('%s is listed twice' % w); continue
        step = j.get('step')
        if step not in STEPS: bad.append('%s: step is one of %s' % (w, ', '.join(STEPS))); continue
        if not NAME.match(str(j.get('name') or '')): bad.append('%s: name is letters, digits, dot, dash and underscore only' % w)
        if not isinstance(j.get('rev', 1), int) or isinstance(j.get('rev', 1), bool) or j.get('rev', 1) < 1: bad.append('%s: rev is a whole number above 0' % w)
        if 'seed' in j and (not isinstance(j['seed'], int) or isinstance(j['seed'], bool)): bad.append('%s: seed is a whole number' % w)
        if step in ('pictures', 'clips'):
            p = j.get('prompt')
            if not isinstance(p, str) or not p.strip(): bad.append('%s: the prompt is empty' % w)
            elif '\u2014' in p: bad.append('%s: the prompt has an em dash' % w)
        if 'aspect' in j and (step != 'pictures' or j['aspect'] not in ASPECTS): bad.append('%s: aspect is for a picture job only, one of %s' % (w, ', '.join(ASPECTS)))
        if step == 'pictures' and not (isinstance(j.get('sources'), list) and 1 <= len(j['sources']) <= 14): bad.append('%s: sources is a list of 1 to 14 pictures' % w)
        if step == 'clips':
            if not (isinstance(j.get('duration'), (int, float)) and not isinstance(j.get('duration'), bool) and 1 <= j['duration'] <= 15): bad.append('%s: duration is a number of seconds from 1 to 15' % w)
            if j.get('first') is not None and j.get('first') == j.get('last'): bad.append('%s: the first and last frame must be two different pictures' % w)
        if step == 'matte' and not (isinstance(j.get('secs'), (int, float)) and not isinstance(j.get('secs'), bool) and 0 < j['secs'] <= 30): bad.append('%s: secs is the planned length of the clip, 0 to 30 seconds' % w)
        for role, x in source_specs(j):
            if not (isinstance(x, dict) and ((isinstance(x.get('repo'), str)) != (isinstance(x.get('job'), int) and not isinstance(x.get('job'), bool)))): bad.append('%s: %s is {"repo": path} or {"job": number}' % (w, role)); continue
            if 'repo' in x:
                pth = x['repo']
                if pth.startswith('/') or '..' in pth.split('/') or not pth.strip(): bad.append('%s: %s path %r is not a path inside the repo' % (w, role, pth))
                elif not pth.lower().endswith(VID_EXT if step == 'matte' else PIC_EXT): bad.append('%s: %s path %r is not a %s' % (w, role, pth, 'video' if step == 'matte' else 'picture'))
            else:
                m = x['job']
                if m >= n or m not in by: bad.append('%s: %s is job %d, which is not an earlier job of this batch' % (w, role, m))
                elif by[m].get('step') != ('clips' if step == 'matte' else 'pictures'): bad.append('%s: %s is job %d, which is a %s job (a %s step takes a %s)' % (w, role, m, by[m].get('step'), step, 'clip' if step == 'matte' else 'picture'))
        by[n] = j
        try:
            e, mx = estimate(j)
            if abs(float(j.get('est', -1)) - round(e, 2)) > 1e-9 or abs(float(j.get('max', -1)) - round(mx, 2)) > 1e-9:
                bad.append('%s: est and max are %.2f and %.2f from the step\'s price and seconds' % (w, e, mx))
        except Exception: bad.append('%s: cannot work out its price (check duration or secs)' % w)
    return bad


def check_doc(doc):
    bad = []
    if not isinstance(doc, dict) or not isinstance(doc.get('batches'), dict): return ['studio-requests.json has no `batches`']
    for bid, b in doc['batches'].items(): bad += check_batch(bid, b)
    return bad


def check_card(card, doc):
    """The shape of `studio` on a card (board_check.py calls this): batch exists, steps are known and have jobs, cap is a number."""
    s = card.get('studio')
    if not isinstance(s, dict): return ['%s: studio is an object' % card.get('id')]
    n = card.get('id'); bad = []
    if card.get('lane') != 'tom': bad.append('%s: `studio` is only for a Tom card (the one-tap step buttons)' % n); return bad
    b = ((doc or {}).get('batches') or {}).get(s.get('batch'))
    if b is None: return ['%s: studio.batch %r is not a batch in %s' % (n, s.get('batch'), REQ_FILE)]
    st = s.get('steps')
    if not (isinstance(st, list) and st and all(x in STEPS for x in st) and len(set(st)) == len(st)): bad.append('%s: studio.steps is a list of %s (each once)' % (n, ', '.join(STEPS)))
    if 'cap' in s and not (isinstance(s['cap'], (int, float)) and not isinstance(s['cap'], bool) and s['cap'] > 0): bad.append('%s: studio.cap is a number of dollars above 0' % n)
    if isinstance(st, list):
        for x in st:
            if x in STEPS and not any(j.get('step') == x for j in b.get('jobs') or []): bad.append('%s: studio.steps names %s but batch %s has no job for it' % (n, x, s['batch']))
    return bad


