#!/usr/bin/env python3
"""tools/polish/loop.py (polishloop1): the critique loop's bookkeeping. Process: claude/studio/polish-loop.md section 5.
One round of a move is: record it (tools/polish/record.py), read the facts, hand a packet to a critic who has not seen the plan, score, then fix by the smallest free change and go again.

  python3 tools/polish/loop.py facts  <move> [--round N] [--dir DIR]     what the tools can measure, as flags by rule (writes facts.json and facts.md into the round's folder)
  python3 tools/polish/loop.py packet <move> [--round N] [--dir DIR]     the critic's packet (folder `packet` in the round's folder): brief.md, sheet.md, facts.md, card.json, and the list of pictures to read
  python3 tools/polish/loop.py score  <move> [--round N] [--dir DIR] --card FILE [--changed "the one thing changed since the round before"]
                                                                          checks the critic's card, gives the verdict (PASS, FIX or STOP) and writes the round into claude/studio/polish/<move>.json and .md
  python3 tools/polish/loop.py status <move>                              the log so far
  --animatic (packet and score, polishloop2): the animatic's gate (polish-loop.md section 4): the card holds only the lines stand-ins can show (L1, L2, L3, L7, L8, L9, L10),
             the folder defaults to tools/shots/polish/<move>/animatic-<N>, and the round is logged apart (`animatic` in the log) from the critique loop's rounds

The bar and the number of rounds are in tools/polish/toms-eye.json (bar 7, 4 rounds). PASS: every line is at the bar or over. STOP: the last round is used up, or the same line is under the
bar two rounds running with no gain (the stop-loss: say what is going wrong, do not try a third time). A measurement flags; it never fails a move by itself."""
import argparse, datetime, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import eye, beatsheet
LOGS = os.path.join(ROOT, 'claude', 'studio', 'polish'); CODE_DRAWN = ('rings', 'poof', 'ribbon', 'heart')
ANIMATIC_LINES = ('L1', 'L2', 'L3', 'L7', 'L8', 'L9', 'L10')   # polish-loop.md section 4: faces, the mouth, paint and joins are not scored on an animatic
def round_dir(a): return a.dir or os.path.join(ROOT, 'tools', 'shots', 'polish', a.move, ('animatic-%d' if getattr(a, 'animatic', False) else 'r%d') % a.round)
def move_file(move): return os.path.join(ROOT, 'data', 'moves', 'move-' + move.replace('_', '-') + '.json')
def slot_of(move):
    for f in sorted(os.listdir(os.path.join(ROOT, 'data'))):
        if f.startswith('b3-kit-') and f.endswith('.js'):
            m = re.search(r"B3_SKILLS\.%s=\{[^\n]*?slot:'([a-z0-9]+)'" % re.escape(move), open(os.path.join(ROOT, 'data', f), encoding='utf-8').read())
            if m: return m.group(1)
    return None
def sheet_of(move):
    p = os.path.join(beatsheet.BEATS, move + '.json'); return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
def steps_of(spec):
    L = spec.get('live') or spec; A = L.get('assembly') or {}
    return ((A.get('stage') or {}).get('steps') if A.get('parts') else None) or (L.get('stage') or {}).get('steps') or []
def facts(a):
    D = round_dir(a); rep = json.load(open(os.path.join(D, 'report.json'), encoding='utf-8')); B = sheet_of(a.move); slot = (B or {}).get('slot') or slot_of(a.move); out = []
    def flag(rule, ok, what): out.append({'rule': rule, 'ok': ok, 'what': what})
    caps = [c for c in rep['captures'] if c.get('played')]
    flag('record', len(caps) == len(rep['captures']) and all(c.get('real_time') and not c['errors'] for c in caps), '%d of %d captures played in real time with no page error' % (sum(1 for c in caps if c.get('real_time') and not c['errors']), len(rep['captures'])))
    # the move file
    spec = json.load(open(rep['spec'] if rep.get('spec') else move_file(a.move), encoding='utf-8')) if (rep.get('spec') or os.path.exists(move_file(a.move))) else None
    if spec:
        st = steps_of(spec); code = ['%s at %s' % (s['do'], s.get('at')) for s in st if s.get('do') in CODE_DRAWN] + ['pixel words "%s" at %s' % (s.get('text') or 'glyphs', s.get('at')) for s in st if s.get('do') == 'words' and s.get('style') not in ('story', 'pill')]   # polishloop3a: a pill is the fight's own status pill (HTML), not pixel words
        flag('E12', not code, 'no shape or pixel word drawn in code' if not code else 'drawn in code: ' + '; '.join(code))
        kit = [s['do'] for s in st if s.get('do') in ('punch', 'impact', 'beat', 'slow', 'takeover', 'paint') or (s.get('do') == 'shake')]
        flag('E31', None, 'polish steps in the move file: ' + (', '.join(kit) if kit else 'none'))
        if B and B.get('line'):
            Ln = B['line']; bad = ['%s at %s' % (s['do'], s['at']) for s in st if s.get('do') in ('beat', 'slow') and isinstance(s.get('at'), (int, float)) and Ln['at'] - .011 <= s['at'] <= Ln['at'] + Ln['seconds'] + .011]
            flag('E15', not bad, 'no hold or slow motion while the line is spoken' if not bad else 'inside the spoken line: ' + '; '.join(bad))
    # animpace1 (Tom's override of 2026-12-11 21:45, rules E82 to E85): the move file's own pacing, measured with no browser (tools/movebench/pacing_test.py)
    if spec:
        try:
            sys.path.insert(0, os.path.join(ROOT, 'tools', 'movebench')); import pacing_test
            rows, _ = pacing_test.measure_all(rep['spec'] if rep.get('spec') else move_file(a.move))
            for r in rows:
                t = pacing_test.TARGET.get(r['tier'])
                if not t: continue
                flag('E82', r['active_pct'] >= t[0] * 100 and r['active_s'] >= t[1], 'character animation %.2f s of %.2f s (%.1f%%); this slot needs %d%%%s' % (r['active_s'], r['total'], r['active_pct'], t[0] * 100, ' and %.1f s' % t[1] if t[1] else ''))
                flag('E83', r['talk_ms'] <= 300, 'longest static talking hold %d ms (300 at most; the line is said over a bridge or a moving part)' % r['talk_ms'])
                flag('E84', r['dead_ms'] <= 250, 'longest dead air %d ms (250 at most outside hit-stop)' % r['dead_ms'])
                flag('E85', r['layers'] >= t[2], '%d effect layers live at the payoff (%s); this slot needs %d' % (r['layers'], ', '.join(r['live']) or 'none', t[2]))
        except Exception as e: flag('E82', None, 'pacing not measured: %s' % str(e)[:160])
    # the length
    if slot in beatsheet.LENGTH:
        L = beatsheet.LENGTH[slot]; secs = [c['on_screen_seconds'] for c in caps if not c.get('later')]
        if secs: flag('E24', all(abs(s - L) <= .12 for s in secs), 'on screen %s s; a %s is %.1f s' % (', '.join('%.2f' % s for s in secs), beatsheet.SLOT[slot], L))
    # the things
    want_move = {T['asset']: T for T in (B or {}).get('things', []) if T.get('asset')}
    want_later = {T['asset']: T for T in (((B or {}).get('later') or [{}])[0].get('things') or []) if T.get('asset')}   # polishloop2: a later capture is held to the later moment's things
    objs = {}   # a placeholder is drawn under its object's name, a picture under its asset key: both lead to the sheet's thing
    if spec:
        L_ = spec.get('live') or spec
        for O in ((L_.get('assembly') or {}).get('stage') or {}).get('objects') or {}, (L_.get('stage') or {}).get('objects') or {}:
            for k, v in O.items(): objs[str(v.get('name') or k)[:18]] = k
    for c in caps:
        for t in c['things']: t['thing'] = objs.get(t['thing'], t['thing']) if t.get('placeholder') else t['thing']
        got = {t['thing']: t for t in c['things']}; tag = c['tag']; want = want_later if c.get('later') else want_move
        if c.get('later'): flag('E33', True, '%s: the later moment (%s) was set off by a %s beat and filmed at %s frames a second' % (tag, c.get('name'), c.get('trigger'), c.get('frames_a_second')))
        for k, T in want.items():
            t = got.get(k)
            if not t: flag('E11', False, '%s: %s (%s) was never drawn' % (tag, T['name'], k)); continue
            if abs(t['height_share_of_mover'] - T['h']) > max(.08, T['h'] * .15): flag('E04', False, '%s: %s shows at %.2f of the mover, the sheet says %.2f' % (tag, T['name'], t['height_share_of_mover'], T['h']))
        for t in c['things']:
            T = want.get(t['thing']) or {}; name = T.get('name') or t['thing']
            if t['placeholder'] and not rep.get('animatic'): flag('E11', False, '%s: %s is a pink placeholder, not a picture' % (tag, name))
            if T.get('key') and t['height_share_of_mover'] < .5: flag('E04', False, '%s: %s is %.2f of the mover (%.0f px on this screen); a thing the move is about is at least half' % (tag, name, t['height_share_of_mover'], t['height_on_screen_px']))
            if t['seconds_behind_a_panel'] > .3: flag('E28', False, '%s: %s is behind a panel (%s) for %.2f s, at worst %d percent of it' % (tag, name, t['panel'], t['seconds_behind_a_panel'], round(t['worst_cover'] * 100)))
            if t['seconds_cut_by_screen_edge'] > .6: flag('E11', None, '%s: %s is cut by the screen edge for %.2f s (an entry or exit from off screen counts; look at the strip)' % (tag, name, t['seconds_cut_by_screen_edge']))
            if not c.get('later') and not T.get('flight') and not t['thing'].startswith('paint:') and t['to'] - t['from'] < 1.0: flag('E08', None, '%s: %s is on screen %.2f s' % (tag, name, t['to'] - t['from']))
    if not any(o['rule'] == 'E28' for o in out) and caps: flag('E28', True, 'nothing the game drew was behind a panel for more than 0.3 s')
    json.dump({'move': a.move, 'round': a.round, 'slot': slot, 'facts': out}, open(os.path.join(D, 'facts.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    md = ['# Measured facts: %s, round %d' % (a.move, a.round), '', 'A measurement flags. It never fails a line by itself: look at the frame it points to.', '', '| Rule | | What was measured |', '|---|---|---|']
    md += ['| %s | %s | %s |' % (o['rule'], {True: 'ok', False: 'FLAG', None: 'note'}[o['ok']], o['what'].replace('|', '/')) for o in out]
    for c in caps:
        md += ['', '%s: on screen %.2f s, %s frames a second, mover %.0f px tall on this screen. Things drawn:' % (c['tag'], c['on_screen_seconds'], c['frames_a_second'], c['mover_height_on_screen_px']), '', '| Thing | From | To | Height (share of mover) | Px tall | Cut by edge (s) | Behind a panel (s) |', '|---|---|---|---|---|---|---|']
        md += ['| %s%s | %.2f | %.2f | %.2f | %.0f | %.2f | %.2f%s |' % (t['thing'], ' (placeholder)' if t['placeholder'] else '', t['from'], t['to'], t['height_share_of_mover'], t['height_on_screen_px'], t['seconds_cut_by_screen_edge'], t['seconds_behind_a_panel'], ' ' + t['panel'] if t['panel'] else '') for t in c['things']] or ['| nothing | | | | | | |']
    open(os.path.join(D, 'facts.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    for o in out: print({True: 'ok  ', False: 'FLAG', None: 'note'}[o['ok']], o['rule'], o['what'])
    return out
BRIEF = """# Critic's brief: {name} ({who}, {slotname}), round {round}

You are judging one battle move of a family game, The Adventures of Tom, recorded playing in real time in real fights at 951 x 648 (a folding phone opened and held sideways: the only screen size that counts for now). You did not build it and you have not seen how it was planned. Judge only what is on the frames. Be strict: a kind score costs the owner hours.

The look it must have: hand-painted, realistic caricatures (big head, slim body), warm light. The monsters stand on the left, the family on the right, facing left. {who} is the one acting.

Do these in order.

1. Before reading anything else, open the strip pages of the first capture ({first}) and look at every frame. Write, in `saw`, ONE sentence saying what happened, as a stranger with the sound off would. Then name each distinct pose of {who} in three words.
2. Now read `sheet.md` (what the move is meant to be, beat by beat, in screen seconds) and `facts.md` (what the tools measured; a FLAG points you at something to look at, it is not a verdict).
3. Look at the other strips and at the sharp stills (they are the sharpest pictures; the strips are filmed at one pixel a point, so do not score softness from a strip).
4. Fill `card.json`: for every line a `score` from 0 to 10 (whole numbers), the `frame` that shows it (a file name from the list below), the `second` on that frame's caption, `why` in one or two literal sentences (what is in the picture: where a thing is, how big, what the face does), and for any score under {bar} a `fix`: the smallest change that would raise it.

How to score: 10 is a finished, polished animation you would ship. {bar} is good enough to show the owner. 5 is clearly unfinished. 2 is broken or embarrassing. A line you cannot judge from the frames scores 0 with `why` saying what is missing. Never raise a score because effort or money was spent, because a thing is small on the screen, or because the next beat hides it. Do not repeat the sheet's words as a finding: describe the frame.

The lines and the rules behind each are in `card.json` (the rules' full text is in `rules.md`).

Pictures (in the folder above this one):
{files}
"""
ANIMATIC_NOTE = """
This round is an ANIMATIC: the staging is judged before anything more is made. A pink dashed box marked NOT FINAL stands for a picture not made yet; judge its size, place, layer and path as if it were the picture. The card holds only the lines an animatic can show (what reads, the joke, timing, sizes, placement, in front and behind, staying in view). Faces, the mouth, the painted look and the joins between clips are not scored here.

The mover's body is a stand-in too: wherever a clip of him is not made yet he plays his standing video for that clip's planned seconds (polish-loop.md section 4), so his arms do not move. A pink box whose label starts with `clip:`, `A:`, `B:` or `C:` stands for the prop that planned clip or picture holds there (the label names the pose); judge where the prop is, how big and in which layer as the clip will show it, and read the pose from the label and the sheet. Do not score his standing body as the pose: score whether the staging around it (the prop's place, the thing it sends, when and where things land) would read once the clip is made. A box drawn behind a family member stands in the layer the real clip will be drawn in.
"""
def packet(a):
    D = round_dir(a); rep = json.load(open(os.path.join(D, 'report.json'), encoding='utf-8')); B = sheet_of(a.move); E = eye.load(); slot = (B or {}).get('slot') or slot_of(a.move)
    if not os.path.exists(os.path.join(D, 'facts.md')): facts(a)
    P = os.path.join(D, 'packet'); os.makedirs(P, exist_ok=True); caps = [c for c in rep['captures'] if c.get('played')]
    if not caps: sys.exit('no capture played: record the move first')
    lat = [c for c in caps if c.get('later')]
    first = caps[0]['tag'].split('-')[0]; full = [c for c in caps if c['tag'].startswith(first)]; files = []   # every fight of the first size (951 x 648, the one size the loop judges) gets its whole strips
    for c in caps:
        if c in full: files += ['- %s: the whole move as frames, %s' % (os.path.basename(f), c['tag']) for f in c['strips']]
        files += ['- %s: sharp still at %.2f s, %s' % (os.path.basename(s['file']), s['at'], c['tag']) for s in c.get('sharp', [])]
        if c not in full: files += ['- %s: beat at %.2f s, %s' % (os.path.basename(b['file']), b['at'], c['tag']) for b in c['beats']]
    name = (B or {}).get('name') or a.move; who = ((B or {}).get('who') or caps[0].get('mover') or 'the mover').capitalize()
    if lat: files.append('\nPictures whose names end in -later show the moment this move leaves behind for later in the fight (the "Later in the fight" part of sheet.md): a monster hits while the move\'s effect holds, and second 0 is the hit landing. Judge it on the same card, with the move: a line is only as high as the weaker of the two.')
    open(os.path.join(P, 'brief.md'), 'w', encoding='utf-8').write(BRIEF.format(name=name, who=who, slotname=beatsheet.SLOT.get(slot, 'move'), round=a.round, first=full[0]['tag'], bar=E['bar'], files='\n'.join(files)))
    open(os.path.join(P, 'sheet.md'), 'w', encoding='utf-8').write((beatsheet.words(B) if B else 'No beat sheet exists for this move. Judge it as a %s: %s seconds on screen.' % (beatsheet.SLOT.get(slot, 'move'), beatsheet.LENGTH.get(slot, '?'))) + '\n')
    open(os.path.join(P, 'facts.md'), 'w', encoding='utf-8').write(open(os.path.join(D, 'facts.md'), encoding='utf-8').read())
    open(os.path.join(P, 'rules.md'), 'w', encoding='utf-8').write('# The rules behind the lines\n\n' + '\n'.join('- %s (%s): %s' % (r['id'], r['line'], r['rule']) for r in E['rules']) + '\n')
    C = eye.card(E, slot)
    if getattr(a, 'animatic', False):
        C['lines'] = [l for l in C['lines'] if l['id'] in ANIMATIC_LINES]
        open(os.path.join(P, 'brief.md'), 'a', encoding='utf-8').write(ANIMATIC_NOTE)
    json.dump(C, open(os.path.join(P, 'card.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('packet:', P); print('pictures for the critic: %d' % len(files)); return P
def log_path(move, ext): return os.path.join(LOGS, move + ext)
def load_log(move):
    p = log_path(move, '.json'); return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'move': move, 'rounds': []}
def render(log, E):
    names = {l['id']: l['name'] for l in E['lines']}; o = ['# Polish log: %s' % log['move'], '', 'Written by tools/polish/loop.py score. One row per round of the critique loop (claude/studio/polish-loop.md section 5). Bar: every line %d or more.' % E['bar'], '']
    for key, title in (('animatic', 'Animatic'), ('rounds', 'Round')):
        rs = log.get(key) or []
        if not rs: continue
        ids = [l['id'] for l in E['lines'] if any(l['id'] in r['scores'] for r in rs)]
        if key == 'animatic': o += ['The animatic (section 4): the staging lines only, before the staging was made real.', '']
        elif log.get('animatic'): o += ['The critique loop (section 5): every line, on the move as it plays in the game.', '']
        o += ['| %s | When | Changed before it | ' % title + ' | '.join(ids) + ' | Lowest | Verdict |', '|---|---|---|' + '---|' * len(ids) + '---|---|']
        for r in rs: o.append('| %d | %s | %s | %s | %s | %s |' % (r['round'], r['when'], (r.get('changed') or 'first recording').replace('|', '/'), ' | '.join(str(r['scores'].get(i, '')) for i in ids), r['lowest'], r['verdict']))
        o.append('')
    for r in [dict(x, _t='Animatic') for x in log.get('animatic') or []] + [dict(x, _t='Round') for x in log['rounds']]:
        o += ['', '## %s %d (%s): %s' % (r['_t'], r['round'], r['when'], r['verdict']), '', 'The critic saw: %s' % r.get('saw', ''), '']
        low = [l for l in r['lines'] if l['score'] < E['bar']]
        if low: o += ['| Line | Score | Frame | Why | Fix |', '|---|---|---|---|---|'] + ['| %s %s | %d | %s at %s s | %s | %s |' % (l['id'], names.get(l['id'], ''), l['score'], l['frame'], l.get('second'), l['why'].replace('|', '/'), (l.get('fix') or '').replace('|', '/')) for l in low]
        else: o.append('Every line is at the bar or over.')
        if r.get('why_stop'): o += ['', 'Stopped: ' + r['why_stop']]
    return '\n'.join(o) + '\n'
def score(a):
    D = round_dir(a); E = eye.load(); C = json.load(open(a.card, encoding='utf-8')); slot = (sheet_of(a.move) or {}).get('slot') or slot_of(a.move); want = [l['id'] for l in E['lines'] if not l.get('only') or l['only'] == slot]; errs = []
    ani = bool(getattr(a, 'animatic', False)); key = 'animatic' if ani else 'rounds'
    if ani: want = [i for i in want if i in ANIMATIC_LINES]
    got = {l.get('id'): l for l in C.get('lines', [])}
    if len(str(C.get('saw', ''))) < 20: errs.append('saw: the one sentence of what the critic saw before reading the sheet')
    for i in want:
        l = got.get(i)
        if not l: errs.append(i + ': missing from the card'); continue
        if not (isinstance(l.get('score'), int) and not isinstance(l['score'], bool) and 0 <= l['score'] <= 10): errs.append(i + ': score is a whole number from 0 to 10')
        if not (l.get('frame') and os.path.exists(os.path.join(D, os.path.basename(str(l['frame']))))): errs.append('%s: frame %r is not a picture of this round' % (i, l.get('frame')))
        if len(str(l.get('why', ''))) < 15: errs.append(i + ': why, in a literal sentence')
        if isinstance(l.get('score'), int) and l['score'] < E['bar'] and len(str(l.get('fix', ''))) < 10: errs.append(i + ': a score under the bar names its fix')
    if a.round > 1 and not a.changed: errs.append('--changed: from round 2 on, say the ONE thing changed since the round before (the smallest change)')
    if errs: print('the card is not whole:'); [print('  ' + e) for e in errs]; sys.exit(2)
    log = load_log(a.move); log[key] = [r for r in log.get(key, []) if r['round'] < a.round]; prev = log[key][-1] if log[key] else None
    if not ani and prev is None and log.get('animatic'): prev = log['animatic'][-1]   # polishloop2: the critique loop's first round follows the animatic's last, so a staging line that gained nothing since it stops too
    scores = {i: got[i]['score'] for i in want}; lowest = min(scores.values()); under = [i for i in want if scores[i] < E['bar']]; verdict = 'PASS' if not under else 'FIX'; why = None
    if under and prev:
        stuck = [i for i in under if i in prev['scores'] and prev['scores'][i] < E['bar'] and scores[i] <= prev['scores'][i]]
        if stuck: verdict = 'STOP'; why = 'stop-loss: %s under the bar two rounds running with no gain (%s). Do not try a third time the same way: say what is going wrong and what has to change (a different method, a paid picture or clip through a priced Tom card, or Tom\'s word).' % (', '.join(stuck), ', '.join('%s %d then %d' % (i, prev['scores'][i], scores[i]) for i in stuck))
    if under and verdict == 'FIX' and a.round >= E['rounds'] and not ani: verdict = 'STOP'; why = 'round %d of %d is used up and %s is still under the bar. Stop and say why.' % (a.round, E['rounds'], ', '.join(under))
    R = {'round': a.round, 'when': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'changed': a.changed, 'saw': C['saw'], 'scores': scores, 'lowest': lowest, 'verdict': verdict, 'why_stop': why,
         'lines': [{'id': i, 'score': got[i]['score'], 'frame': os.path.basename(str(got[i]['frame'])), 'second': got[i].get('second'), 'why': got[i]['why'], 'fix': got[i].get('fix', '')} for i in want]}
    log[key].append(R); os.makedirs(LOGS, exist_ok=True)
    open(log_path(a.move, '.json'), 'w', encoding='utf-8').write(json.dumps(log, indent=1, ensure_ascii=False) + '\n'); open(log_path(a.move, '.md'), 'w', encoding='utf-8').write(render(log, E))
    # the one picture the repo keeps: the beats page of this round's first capture, when the move passes or stops (earlier ones are removed)
    try:
        import glob, shutil
        src = sorted(glob.glob(os.path.join(D, '*-beats-sheet.jpg')))
        if src and verdict in ('PASS', 'STOP') and not ani:
            for old_ in glob.glob(log_path(a.move, '-r*.jpg')): os.remove(old_)
            shutil.copyfile(src[0], log_path(a.move, '-r%d.jpg' % a.round)); print('kept:', os.path.relpath(log_path(a.move, '-r%d.jpg' % a.round), ROOT))
    except Exception as ex: print('the beats page was not kept:', ex)
    print('%sround %d: %s (lowest %d, bar %d)' % ('animatic ' if ani else '', a.round, verdict, lowest, E['bar']))
    for i in under: print('  %s %d: %s  FIX: %s' % (i, scores[i], got[i]['why'], got[i].get('fix', '')))
    if why: print('  ' + why)
    if verdict == 'PASS': print('  every staging line is at the bar: the staging may be made real.' if ani else '  every line is at the bar: the move may go on Tom\'s reel.')
    print('log:', os.path.relpath(log_path(a.move, '.md'), ROOT)); return verdict
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['facts', 'packet', 'score', 'status']); ap.add_argument('move'); ap.add_argument('--round', type=int, default=1); ap.add_argument('--dir'); ap.add_argument('--card'); ap.add_argument('--changed'); ap.add_argument('--animatic', action='store_true')
    a = ap.parse_args(); a.move = a.move.replace('move:', '')
    if a.cmd == 'facts': facts(a)
    elif a.cmd == 'packet': packet(a)
    elif a.cmd == 'score':
        if not a.card: sys.exit('score needs --card FILE (the critic\'s filled card.json)')
        score(a)
    else:
        log = load_log(a.move); print(render(log, eye.load()) if log['rounds'] or log.get('animatic') else 'no round logged for ' + a.move)
if __name__ == '__main__': main()
