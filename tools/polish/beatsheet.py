#!/usr/bin/env python3
"""tools/polish/beatsheet.py (polishloop1): the beat sheet of one family move, checked before any paid step. Process: claude/studio/polish-loop.md section 3.
A beat sheet is claude/studio/beats/<move id>.json. It is the ONE thing Tom approves for a move, in words: the joke or the epic beat timed to the second, the spoken line,
what the audience sees at each beat, and every thing the game draws with its size as a share of the mover's height. Seconds are SCREEN seconds (what a stopwatch shows).

  python3 tools/polish/beatsheet.py check <file or move id>     prints FAILS: [] when the sheet is whole (exit 1 otherwise); warnings never fail
  python3 tools/polish/beatsheet.py words <file or move id>     the page Tom reads and answers (plain words, no em dash); this text goes on his card

The fields (all required unless marked):
  move, name, who, slot (basic s1 s2 s3 s4 cap), seconds (the slot's length: 4, 5, 5, 7, 7, 10)
  idea        one sentence a stranger could say after watching once with the sound off
  beat        {kind: joke | epic, what, setup_at, payoff_at, room}   room: seconds after the payoff in which nothing new starts (0.3 or more)
  line        {text, whose: tom | draft, at, seconds, pose, mouth, late_why (only when it starts more than 0.3 s after the first action)}
  beats       [{n, at, to, name, sees, face (when a person is in view), body: clip | hold | game | none, sound (optional)}]   end to end, the last `to` is `seconds`
  things      [{name, made: have | picture | paint | words, h, layer: front | back, from, to, where, enters, leaves, key (optional true), flight (optional true), touch (optional {hand, at})}]
  polish      [{at, do: punch | impact | beat | slow | shake | takeover | paint | flash | dim | music, why}]   the kit steps of engine/b3-stage.js, each with its reason
  paid        [{what, est}]   everything that would cost money, with a dollar estimate (may be empty)
  status      draft | approved, and when approved: approved {by, when, words}
  later       [{name, when, status, seconds, beats, line (optional, same fields as the move's), things (optional), polish (optional)}]   REQUIRED when the move leaves something that acts later in the fight
              (a counter: `answer:<move>` in data/guide-anims.json; a lasting piece with a `then`, such as a redirect, in data/moves/move-<id>.json).
              One entry per later moment, timed from its trigger (0) to the end (2 s at most, it plays inside a monster's turn; 3.5 s with a spoken line), with the same beat, thing and
              polish rules as the move (Tom 2026-12-05 14:22: "ive noticed in the past that you forget to consider counter animations").
  slot victory (victoryswap1, card c-victoryswap; Tom 12-05 23:05: "redo all the victory animations to be generic proud stances for each character"): a person's victory video,
              played once on a won fight and held. seconds 1.5 to 3, silent (line null or left out), body only (things [], polish may be []), one move from the standing idle pose
              (the first beat says idle) into a proud stance that is held (the last beat says holds), hands named near hand and far hand (CLAUDE.md Clip pictures).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); BEATS = os.path.join(ROOT, 'claude', 'studio', 'beats')
LENGTH = {'basic': 4.0, 's1': 5.0, 's2': 5.0, 's3': 7.0, 's4': 7.0, 'cap': 10.0}   # claude/animation-studio.md section 4 (battle spec v12.1 section 2.8); a Capstone's 1.5 s banner comes before its 10 s
# animpace1 (Tom's override of 2026-12-11 21:45; claude/animation-studio.md section 4): the motion minimums inside the length. PACING[slot] = (least share of the move that is character animation,
# least seconds of it, least effect layers at the payoff). A static talking hold is TALK_HOLD seconds at most. tools/movebench/pacing_test.py measures the same on the wired move.
PACING = {'basic': (.60, 0, 2), 's1': (.65, 0, 3), 's2': (.65, 0, 3), 's3': (.65, 0, 4), 's4': (.65, 0, 4), 'cap': (.65, 6.5, 6)}
TALK_HOLD = 0.30
def check_pacing(B, L, E, W):
    """The sheet's own numbers against the minimums: seconds of beats whose body is a clip or game-moved, a held beat under the line, the polish at the payoff. A sheet Tom approved before the rule
    (status approved, no `pacing`), and the sheet of a move that is already wired (it is in tools/movebench/pacing_baseline.json, where the pacing test holds the wired move itself), get warnings;
    the sheet of a move not built yet gets errors."""
    try: wired = ('move:' + str(B.get('move'))) in json.load(open(os.path.join(ROOT, 'tools', 'movebench', 'pacing_baseline.json'), encoding='utf-8'))['moves']
    except (OSError, ValueError, KeyError): wired = False
    slot = B['slot']; share, secs, layers = PACING[slot]; out = W if ((B.get('status') == 'approved' or wired) and not B.get('pacing')) else E
    bs = [b for b in B['beats'] if num(b.get('at')) and num(b.get('to'))]
    act = sum(b['to'] - b['at'] for b in bs if b.get('body') in ('clip', 'game'))
    if act + 1e-6 < share * L: out.append('pacing: %.2f s of %.1f s is character animation (%d%%); a %s needs %d%% (rule E82): turn a held beat into a bridge, or shorten it' % (act, L, round(100 * act / L), SLOT[slot], share * 100))
    if secs and act + 1e-6 < secs: out.append('pacing: %.2f s of character animation; a Capstone needs %.1f s (rule E82)' % (act, secs))
    Ln = B.get('line') or {}
    if num(Ln.get('at')) and num(Ln.get('seconds')):
        a, z = Ln['at'], Ln['at'] + Ln['seconds']
        for b in bs:
            ov = min(z, b['to']) - max(a, b['at'])
            if b.get('body') == 'hold' and ov > TALK_HOLD + .011: out.append('pacing: beat %s is a held picture for %.2f s of the spoken line; a static talking hold is %.2f s at most, the line is said over a bridge or a moving part (rule E83)' % (b.get('n'), ov, TALK_HOLD))
    J = B.get('beat') or {}
    if num(J.get('payoff_at')):
        n = sum(1 for p in B.get('polish') or [] if num(p.get('at')) and abs(p['at'] - J['payoff_at']) <= .15 + .011) + sum(1 for T in B.get('things') or [] if T.get('made') == 'paint' and num(T.get('from')) and abs(T['from'] - J['payoff_at']) <= .15 + .011)
        if n < layers: out.append('pacing: %d effect layer%s at the payoff (%.2f s); a %s needs %d, all painted (rule E85): add painted layers or an fx preset there' % (n, '' if n == 1 else 's', J['payoff_at'], SLOT[slot], layers))
SLOT = {'victory': 'Victory', 'basic': 'Basic', 's1': 'Skill 1', 's2': 'Skill 2', 's3': 'Skill 3', 's4': 'Skill 4', 'cap': 'Capstone'}
LATER_MAX = 2.0   # seconds; a counter or redirect plays inside the monster's turn, so it stays short (my call, polishloop2r)
LATER_MAX_LINE = 3.5   # with a spoken line (Tom 12-05 14:36 gave Baggage Blockade's counter one; 8 syllables at 0.3 s plus the hit; my call, polishloop2s)
KIT = ('punch', 'impact', 'beat', 'slow', 'shake', 'takeover', 'paint', 'flash', 'dim', 'music', 'fx')   # animpace1: fx is a painted effects preset (engine/b3-fxkit.js: T1-tap, T2-strike, T3-slam, T4-burst, T5-limit)
DASH = chr(0x2014)
def path_of(x): return x if os.path.exists(x) else os.path.join(BEATS, x.replace('move:', '') + '.json')
def num(x): return isinstance(x, (int, float)) and not isinstance(x, bool)
def leaves_later(move):
    """What the move leaves behind that acts later in the fight, from the game's own files: ['counter'], ['redirect'] or []."""
    out = []
    try:
        A = json.load(open(os.path.join(ROOT, 'data', 'guide-anims.json'), encoding='utf-8')); A = A.get('anims', A)
        if 'answer:' + move in A: out.append('counter')
    except (OSError, ValueError): pass
    try:
        M = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-' + move.replace('_', '-') + '.json'), encoding='utf-8'))
        for x in (((M.get('live') or {}).get('stage') or {}).get('lasting') or []):
            if x.get('then') and x['then'].get('beat') != 'react' and 'redirect' not in out: out.append('redirect')
    except (OSError, ValueError): pass
    return out
def check_beats(bs, L, where, E):
    t = 0.0
    for i, b in enumerate(bs):
        w = '%s[%d]' % (where, i)
        for k in ('n', 'name', 'sees', 'body'):
            if b.get(k) in (None, '', []): E.append('%s: %s is missing' % (w, k))
        if not (num(b.get('at')) and num(b.get('to')) and b['to'] > b['at']): E.append(w + ': at and to are seconds, to after at'); continue
        if abs(b['at'] - t) > .011: E.append('%s: starts at %.2f but the beat before ends at %.2f (beats run end to end, no gap, no overlap)' % (w, b['at'], t))
        t = b['to']
        if b.get('body') not in ('clip', 'hold', 'game', 'none'): E.append(w + '.body: clip (a video of the person), hold (a held picture), game (the game moves the person or only things) or none')
        if b.get('body') in ('clip', 'hold') and not b.get('face'): E.append(w + ': a person is in view, so the face is named (brows, eyes, mouth, where he looks)')
        if len(str(b.get('sees', ''))) < 25: E.append(w + '.sees: what the audience sees, in a full sentence')
    if bs and abs(t - L) > .011: E.append('%s: the beats end at %.2f s, it is %.2f s' % (where, t, L))
def check_things(TT, L, B, where, E):
    for i, T in enumerate(TT):
        w = '%s[%d] %s' % (where, i, T.get('name', ''))
        for k in ('name', 'made', 'layer', 'where', 'enters', 'leaves'):
            if T.get(k) in (None, '', []): E.append('%s: %s is missing' % (w, k))
        if T.get('made') not in ('have', 'picture', 'paint', 'words'): E.append(w + '.made: have (the picture exists), picture (a new Art Library picture, listed under paid), paint (a painted battle effect), words (storybook lettering)')
        if T.get('layer') not in ('front', 'back'): E.append(w + '.layer: front (over the people) or back (behind them)')
        if not (num(T.get('h')) and .05 <= T['h'] <= 6): E.append(w + '.h: its height as a share of the mover\'s standing height (0.05 to 6)')
        elif T.get('key') and T['h'] < .5: E.append('%s: a thing the move is about is at least half the mover\'s height (h %.2f; rule E04)' % (w, T['h']))
        if not (num(T.get('from')) and num(T.get('to')) and 0 <= T['from'] < T['to'] <= L + .011): E.append(w + ': from and to are seconds inside the move')
        elif not T.get('flight') and T.get('made') != 'paint' and T['to'] - T['from'] < 1.0: E.append('%s: on screen %.2f s; a prop or set piece stays at least 1 s (rule E08), or mark it flight' % (w, T['to'] - T['from']))
        if T.get('touch') and not (isinstance(T['touch'], dict) and T['touch'].get('hand') and num(T['touch'].get('at'))): E.append(w + '.touch: {hand, at} (which hand meets it, and the second of contact)')
        if T.get('touch') and T.get('layer') != 'front': E.append(w + ': a thing the mover touches is drawn in front of him (rule E01)')
        if T.get('made') == 'picture' and not any(T['name'].lower() in str(p.get('what', '')).lower() for p in B.get('paid') or []): E.append(w + ': a new picture is listed under paid with its estimate')
def check_polish(PP, L, where, E):
    for i, p in enumerate(PP):
        w = '%s[%d]' % (where, i)
        if p.get('do') not in KIT: E.append('%s.do: one of %s' % (w, ', '.join(KIT)))
        if not (num(p.get('at')) and 0 <= p['at'] <= L): E.append(w + '.at: a second inside it')
        if len(str(p.get('why', ''))) < 12: E.append(w + '.why: the reason in a few words (polish with no reason is noise)')
def check_later(B, E):
    need = leaves_later(B['move']); LL = B.get('later') or []
    if need and not LL: E.append('later: the move leaves a %s in the fight (the game\'s files say so), so the sheet times it too (Tom 12-05 14:22)' % ' and a '.join(need))
    for j, X in enumerate(LL):
        w = 'later[%d] %s' % (j, X.get('name', ''))
        for k in ('name', 'when', 'status', 'seconds', 'beats'):
            if X.get(k) in (None, '', []): E.append('%s: %s is missing' % (w, k))
        top = LATER_MAX_LINE if X.get('line') else LATER_MAX
        if not (num(X.get('seconds')) and 0 < X['seconds'] <= top + 1e-6): E.append('%s.seconds: from the trigger to the end, %.1f s at most (it plays inside a monster\'s turn%s)' % (w, top, ', with its line' if X.get('line') else '')); continue
        Lx = X.get('line')
        if Lx:
            for k in ('text', 'whose', 'pose', 'mouth'):
                if Lx.get(k) in (None, '', []): E.append('%s.line: %s is missing' % (w, k))
            if Lx.get('whose') not in ('tom', 'draft'): E.append(w + '.line.whose: tom or draft')
            if not (num(Lx.get('at')) and num(Lx.get('seconds')) and Lx['at'] >= 0 and Lx['at'] + Lx['seconds'] <= X['seconds'] + .011): E.append(w + '.line: at and seconds, the whole line inside it')
            else:
                for q in X.get('polish') or []:
                    if q.get('do') in ('beat', 'slow') and num(q.get('at')) and Lx['at'] - .011 <= q['at'] <= Lx['at'] + Lx['seconds'] + .011: E.append('%s.polish: a %s at %.2f s is inside the spoken line' % (w, q['do'], q['at']))
        if len(str(X.get('when', ''))) < 25: E.append(w + '.when: what sets it off, in a full sentence')
        check_beats(X.get('beats') or [], X['seconds'], w + '.beats', E)
        check_things(X.get('things') or [], X['seconds'], B, w + '.things', E)
        check_polish(X.get('polish') or [], X['seconds'], w + '.polish', E)
def check(B):
    E, W = [], []
    def need(o, keys, where):
        for k in keys:
            if o.get(k) in (None, '', []): E.append('%s: %s is missing' % (where, k))
    if B.get('slot') == 'victory': return check_victory(B)
    need(B, ('move', 'name', 'who', 'slot', 'seconds', 'idea', 'beat', 'line', 'beats', 'things', 'polish', 'status'), 'sheet')
    if E: return E, W
    if DASH in json.dumps(B, ensure_ascii=False): E.append('an em dash in the sheet (Tom reads this text)')
    slot = B['slot']; L = LENGTH.get(slot)
    if L is None: E.append('slot: basic, s1, s2, s3, s4 or cap'); return E, W
    if not (num(B['seconds']) and abs(B['seconds'] - L) < 1e-6): E.append('seconds: a %s is %.1f s on screen, the sheet says %s (a target, not only a limit)' % (SLOT[slot], L, B['seconds']))
    if len(str(B['idea']).split()) > 32 or str(B['idea']).count('.') > 1: E.append('idea: one sentence a stranger could say (32 words at most)')
    # the beats, end to end
    bs = B['beats']; check_beats(bs, L, 'beats', E)
    # the joke or the epic beat
    J = B['beat']; need(J, ('kind', 'what'), 'beat')
    if J.get('kind') not in ('joke', 'epic'): E.append('beat.kind: joke or epic')
    if slot == 'cap' and J.get('kind') != 'epic': W.append('a Capstone usually names an epic beat (it may also be funny)')
    if not (num(J.get('setup_at')) and num(J.get('payoff_at')) and 0 <= J['setup_at'] < J['payoff_at'] <= L): E.append('beat: setup_at comes before payoff_at, both inside the move')
    elif not (num(J.get('room')) and J['room'] >= .3): E.append('beat.room: 0.3 s or more after the payoff in which nothing new starts, so it can be read')
    else:
        late = [b for b in bs if num(b.get('at')) and J['payoff_at'] + .011 < b['at'] < J['payoff_at'] + J['room'] - .011]
        if late: E.append('beat.room: beat %s starts %.2f s after the payoff, inside its %.2f s of room' % (late[0].get('n'), late[0]['at'] - J['payoff_at'], J['room']))
        if not any(num(b.get('at')) and abs(b['at'] - J['payoff_at']) < .011 for b in bs): E.append('beat.payoff_at (%.2f): the payoff is the start of a beat' % J['payoff_at'])
    # the line
    Ln = B['line']; need(Ln, ('text', 'whose', 'pose', 'mouth'), 'line')
    if Ln.get('whose') not in ('tom', 'draft'): E.append('line.whose: tom (his own wording) or draft (a session wrote it; Tom words or approves it on this sheet)')
    if not (num(Ln.get('at')) and num(Ln.get('seconds')) and Ln['at'] >= 0 and Ln['at'] + Ln['seconds'] <= L + .011): E.append('line: at and seconds, the whole line inside the move')
    else:
        first = next((b['at'] for b in bs if b.get('body') in ('clip', 'game') and num(b.get('at'))), 0.0)
        if Ln['at'] > first + .3 + 1e-6 and not Ln.get('late_why'): E.append('line: it starts %.2f s after the first action (%.2f); say why in late_why, or start it with the action (rule E14)' % (Ln['at'] - first, first))
        for p in B['polish']:
            if p.get('do') in ('beat', 'slow') and num(p.get('at')) and Ln['at'] - .011 <= p['at'] <= Ln['at'] + Ln['seconds'] + .011: E.append('polish: a %s at %.2f s is inside the spoken line (%.2f to %.2f); sound does not hold or slow, so the mouth would drift' % (p['do'], p['at'], Ln['at'], Ln['at'] + Ln['seconds']))
    if Ln.get('whose') == 'draft' and B['status'] == 'approved' and not (B.get('approved') or {}).get('line_ok'): E.append('line: a draft line on an approved sheet needs approved.line_ok true (Tom said yes to the words)')
    # the things the game draws, and the polish
    check_things(B['things'], L, B, 'things', E)
    check_polish(B['polish'], L, 'polish', E)
    check_pacing(B, L, E, W)   # animpace1: Tom's motion minimums (60% or 65% character animation, a talking hold of 0.30 s at most, the payoff's layers)
    dos = [p.get('do') for p in B['polish']]
    if slot == 'cap':
        if 'takeover' not in dos: E.append('polish: a Capstone has a takeover (the fight\'s panels gone, the field alone on the dark screen; rule E25)')
        if 'music' not in dos: W.append('a Capstone usually has music or a sting')
    elif not any(d in dos for d in ('punch', 'impact', 'beat', 'shake')): W.append('no punch, impact, beat or shake: a hit usually has one at the contact (rule E31)')
    for i, p in enumerate(B.get('paid') or []):
        if not (p.get('what') and num(p.get('est')) and p['est'] >= 0): E.append('paid[%d]: what and est (dollars)' % i)
    check_later(B, E)
    if B['status'] not in ('draft', 'approved'): E.append('status: draft or approved')
    if B['status'] == 'approved' and not all((B.get('approved') or {}).get(k) for k in ('by', 'when', 'words')): E.append('approved: by, when and Tom\'s words')
    return E, W
VICTORY = (1.5, 3.0)   # seconds of video; it plays once and holds its last picture while the victory jingle plays (claude/levelup-plan.md)
def check_victory(B):
    """A victory video: one move from the idle into a held proud stance, 1.5 to 3 s, silent, body only, hands named near and far."""
    E, W = [], []
    for k in ('move', 'name', 'who', 'seconds', 'idea', 'beat', 'beats', 'status'):
        if B.get(k) in (None, '', []): E.append('sheet: %s is missing' % k)
    if E: return E, W
    if DASH in json.dumps(B, ensure_ascii=False): E.append('an em dash in the sheet (Tom reads this text)')
    L = B['seconds']
    if not (num(L) and VICTORY[0] - 1e-6 <= L <= VICTORY[1] + 1e-6): E.append('seconds: a victory video is 1.5 to 3 s, the sheet says %s' % L); return E, W
    if B.get('line'): E.append('line: a victory video is silent (line null); the victory jingle is the sound')
    if B.get('things'): E.append('things: a victory video is body only, no prop and nothing the game draws for it')
    if len(str(B['idea']).split()) > 32 or str(B['idea']).count('.') > 1: E.append('idea: one sentence a stranger could say (32 words at most)')
    bs = B['beats']; check_beats(bs, L, 'beats', E)
    if bs:
        if 'idle' not in str(bs[0].get('sees', '')).lower(): E.append('beats[0].sees: it starts on the standing idle pose, say so')
        if 'hold' not in str(bs[-1].get('sees', '')).lower(): E.append('beats[-1].sees: it ends on the proud stance, held, say so')
        if any(b.get('body') not in ('clip', 'hold') for b in bs): E.append('beats: a victory video is the body only (clip or hold), the game moves nothing')
        txt = ' '.join(str(b.get('sees', '')) for b in bs).lower()
        if 'near hand' not in txt or 'far hand' not in txt: E.append('beats: name both hands by position, near hand and far hand, and say what each does (CLAUDE.md Clip pictures)')
        for side in ('left', 'right'):
            if (' %s ' % side) in ' %s ' % txt.replace(',', ' ').replace('.', ' '): E.append('beats: no left or right (the family faces left), use near and far')
    J = B['beat']
    if J.get('kind') not in ('joke', 'epic'): E.append('beat.kind: joke or epic')
    if not J.get('what'): E.append('beat: what is missing')
    if not (num(J.get('setup_at')) and num(J.get('payoff_at')) and 0 <= J['setup_at'] < J['payoff_at'] <= L): E.append('beat: setup_at comes before payoff_at, both inside the move')
    elif not (num(J.get('room')) and J['room'] >= .3): E.append('beat.room: 0.3 s or more after the payoff')
    elif not any(num(b.get('at')) and abs(b['at'] - J['payoff_at']) < .011 for b in bs): E.append('beat.payoff_at (%.2f): the payoff is the start of a beat' % J['payoff_at'])
    check_polish(B.get('polish') or [], L, 'polish', E)
    for i, p in enumerate(B.get('paid') or []):
        if not (p.get('what') and num(p.get('est')) and p['est'] >= 0): E.append('paid[%d]: what and est (dollars)' % i)
    if B['status'] not in ('draft', 'approved'): E.append('status: draft or approved')
    if B['status'] == 'approved' and not all((B.get('approved') or {}).get(k) for k in ('by', 'when', 'words')): E.append('approved: by, when and Tom\'s words')
    return E, W
def tall(h):
    for lim, w in ((.2, 'ankle high'), (.35, 'knee high'), (.55, 'waist high'), (.75, 'chest high'), (.95, 'shoulder high'), (1.1, 'as tall as he is'), (1.6, 'taller than he is'), (9, 'towering over him')):
        if h <= lim: return w
def sec(x): return ('%.2f' % x).rstrip('0').rstrip('.')
def words(B):
    if B['slot'] == 'victory': return words_victory(B)
    L = LENGTH[B['slot']]; J = B['beat']; Ln = B['line']; who = B['who'].capitalize(); o = []
    o.append('%s (%s, %s, %s seconds%s)' % (B['name'], who, SLOT[B['slot']], ('%g' % L), ', after the 1.5 second banner' if B['slot'] == 'cap' else ''))
    o.append(''); o.append('What you see: ' + B['idea'])
    o.append('The %s: %s Setup at %s s, payoff at %s s, then %s s of room.' % ('joke' if J['kind'] == 'joke' else 'big beat', J['what'].rstrip('.') + '.', sec(J['setup_at']), sec(J['payoff_at']), sec(J['room'])))
    o.append('The line: "%s" (%s), said from %s s for about %s s, %s. Mouth: %s.' % (Ln['text'], 'your wording' if Ln['whose'] == 'tom' else 'MY DRAFT, yours to word', sec(Ln['at']), sec(Ln['seconds']), Ln['pose'], Ln['mouth']))
    o.append(''); o.append('| Seconds | Beat | What you see | Face |'); o.append('|---|---|---|---|')
    for b in B['beats']: o.append('| %s to %s | %s | %s | %s |' % (sec(b['at']), sec(b['to']), b['name'], b['sees'], b.get('face', '')))
    if B['things']:
        o.append(''); o.append('| The game draws | Size | Where | Comes and goes |'); o.append('|---|---|---|---|')
        for T in B['things']: o.append('| %s%s | %s (%.2f of %s) | %s, %s the people | %s to %s s: %s; %s |' % (T['name'], '' if T['made'] == 'have' else ' (new: %s)' % T['made'], tall(T['h']), T['h'], who, T['where'], 'in front of' if T['layer'] == 'front' else 'behind', sec(T['from']), sec(T['to']), T['enters'], T['leaves']))
    if B['polish']:
        o.append(''); o.append('Polish: ' + '; '.join('%s at %s s (%s)' % (p['do'], sec(p['at']), p['why']) for p in B['polish']) + '.')
    for X in B.get('later') or []:
        o.append(''); o.append('Later in the fight: %s (%s s). When: %s' % (X['name'], sec(X['seconds']), X['when'].rstrip('.') + '.'))
        Lx = X.get('line')
        if Lx: o.append('The line: "%s" (%s), said from %s s for about %s s, %s. Mouth: %s.' % (Lx['text'], 'your wording' if Lx['whose'] == 'tom' else 'MY DRAFT, yours to word', sec(Lx['at']), sec(Lx['seconds']), Lx['pose'], Lx['mouth']))
        o.append(''); o.append('| Seconds | Beat | What you see | Face |'); o.append('|---|---|---|---|')
        for b in X['beats']: o.append('| %s to %s | %s | %s | %s |' % (sec(b['at']), sec(b['to']), b['name'], b['sees'], b.get('face', '')))
        if X.get('things'): o.append(''); o.append('It draws: ' + '; '.join(('the words "%s" in storybook lettering' % T['name'].rstrip('.') if T['made'] == 'words' else '%s, %s (%.2f of %s)' % (T['name'], tall(T['h']), T['h'], who)) + ', %s to %s s: %s; %s' % (sec(T['from']), sec(T['to']), T['enters'], T['leaves']) for T in X['things']) + '.')
        if X.get('polish'): o.append(''); o.append('Polish: ' + '; '.join('%s at %s s (%s)' % (p['do'], sec(p['at']), p['why']) for p in X['polish']) + '.')
    paid = B.get('paid') or []
    o.append(''); o.append('Paid: ' + ('; '.join('%s about $%.2f' % (p['what'], p['est']) for p in paid) + '. Total about $%.2f. Nothing is made before you say go.' % sum(p['est'] for p in paid) if paid else 'nothing.'))
    return '\n'.join(o)
def words_victory(B):
    J = B['beat']; o = ['%s (%s, victory, %s seconds, silent, held at the end)' % (B['name'], B['who'].upper() if B['who'] == 'tnb' else B['who'].capitalize(), sec(B['seconds'])), '', 'What you see: ' + B['idea']]
    o.append(''); o.append('| Seconds | Beat | What you see | Face |'); o.append('|---|---|---|---|')
    for b in B['beats']: o.append('| %s to %s | %s | %s | %s |' % (sec(b['at']), sec(b['to']), b['name'], b['sees'], b.get('face', '')))
    paid = B.get('paid') or []
    o.append(''); o.append('Paid: ' + ('; '.join('%s about $%.2f' % (p['what'], p['est']) for p in paid) + '. Total about $%.2f. Nothing is made before you say go.' % sum(p['est'] for p in paid) if paid else 'nothing.'))
    return '\n'.join(o)
def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('check', 'words'): sys.exit(__doc__)
    B = json.load(open(path_of(sys.argv[2]), encoding='utf-8')); E, W = check(B)
    if sys.argv[1] == 'check':
        for w in W: print('note:', w)
        print('FAILS:', E); sys.exit(1 if E else 0)
    if E: sys.exit('the sheet is not whole yet:\n  ' + '\n  '.join(E))
    print(words(B))
if __name__ == '__main__': main()
