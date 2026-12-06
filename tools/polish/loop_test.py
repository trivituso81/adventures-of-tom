#!/usr/bin/env python3
"""tools/polish/loop_test.py (polishloop1): the polish loop's bookkeeping, with no browser. Checks Tom's eye (the list is whole and polish-loop.md shows it), the beat sheet check
(the worked example passes; eight broken copies are each refused for the right reason), and the facts and score tools on a made-up round in a temp folder (PASS, FIX, the stop-loss,
the last round, a card that is not whole). Writes nothing in the repo. Run (repo root): python3 -I tools/polish/loop_test.py"""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import eye, beatsheet, loop
fails = []
def check(n, ok, d=''):
    print(('ok   ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(d)[:400]), flush=True)
    if not ok: fails.append(n)
E = eye.load(); errs = eye.check(E)
check('E1 Tom\'s eye is whole (%d lines, %d rules, every rule has its source)' % (len(E['lines']), len(E['rules'])), errs == [], errs)
doc = open(eye.DOC, encoding='utf-8').read()
check('E2 polish-loop.md shows the list as it is', eye.table(E).strip() in doc, 'run python3 tools/polish/eye.py table --write')
check('E3 a blank card has every line but the Capstone one, and all of them for a Capstone', len(eye.card(E, 's2')['lines']) == len(E['lines']) - 1 and len(eye.card(E, 'cap')['lines']) == len(E['lines']))
bad = copy.deepcopy(E); bad['rules'][0]['source']['words'] = ''; bad['rules'].append(dict(bad['rules'][1]))
check('E4 a rule with no source words and a repeated id are both refused', len(eye.check(bad)) >= 2, eye.check(bad))
# the beat sheet
B = json.load(open(os.path.join(beatsheet.BEATS, 'overhead_bin_bag_bash.json'), encoding='utf-8')); e, w = beatsheet.check(B)
check('B1 the worked example (Overweight Bag Bash) passes', e == [], e)
page = beatsheet.words(B)
check('B2 its page for Tom has the line, every beat, the bag with its size in words, and no em dash', B['line']['text'] in page and all(b['name'] in page for b in B['beats']) and 'taller than he is (1.16 of Tom)' in page and chr(0x2014) not in page, page[:200])
def broken(f):
    b = copy.deepcopy(B); f(b); return beatsheet.check(b)[0]
cases = {
    'a gap between two beats': (lambda b: b['beats'][1].update(at=.7), 'end to end'),
    'a move shorter than its slot': (lambda b: (b['beats'][-1].update(to=4.6), b.update(seconds=4.6)), 'is 5.0 s'),
    'no room after the payoff': (lambda b: b['beat'].update(room=.1), 'room'),
    'a line that starts late with no reason': (lambda b: b['line'].update(at=1.2, seconds=2.0), 'late_why'),
    'a hold inside the spoken line': (lambda b: b['polish'].append({'at': 1.4, 'do': 'beat', 'why': 'a pause on the hit'}), 'inside the spoken line'),
    'a key prop under half his height': (lambda b: b['things'][0].update(h=.3), 'at least half'),
    'a touched thing drawn behind him': (lambda b: b['things'][0].update(layer='back'), 'in front of him'),
    'a beat with a person and no face': (lambda b: b['beats'][0].pop('face'), 'face is named'),
    'a Capstone with no takeover': (lambda b: (b.update(slot='cap', seconds=10.0), b['beats'][-1].update(to=10.0)), 'takeover'),
    'a new picture that is not priced': (lambda b: b['things'][0].update(made='picture'), 'listed under paid'),
    'approved with no words from Tom': (lambda b: b['approved'].pop('words'), 'Tom\'s words'),
}
for name, (f, need) in cases.items():
    er = broken(f); check('B3 refused: %s' % name, any(need in x for x in er), er)
# a level-up beat (levelupbeats1): 3 to 4 s, silent, body only, idle to idle, near and far hands
for who in ('tom', 'grace', 'rose', 'deedee', 'boppy', 'tnb', 'amy', 'justin', 'olivia'):
    U = json.load(open(os.path.join(beatsheet.BEATS, 'levelup-%s.json' % who), encoding='utf-8')); e, w = beatsheet.check(U)
    check('B4 the level-up beat of %s passes' % who, e == [], e)
U = json.load(open(os.path.join(beatsheet.BEATS, 'levelup-tom.json'), encoding='utf-8'))
check('B5 its page for Tom names every beat, says silent, and has no em dash', all(b['name'] in beatsheet.words(U) for b in U['beats']) and 'silent' in beatsheet.words(U) and chr(0x2014) not in beatsheet.words(U))
def ubroken(f):
    b = copy.deepcopy(U); f(b); return beatsheet.check(b)[0]
ucases = {
    'a level-up beat of 5 s': (lambda b: (b.update(seconds=5.0), b['beats'][-1].update(to=5.0)), '3 to 4 s'),
    'a spoken line': (lambda b: b.update(line={'text': 'Level up.', 'whose': 'draft'}), 'silent'),
    'a prop the game draws': (lambda b: b.update(things=[{'name': 'a cup'}]), 'body only'),
    'no idle at the end': (lambda b: b['beats'][-1].update(sees='His far hand drops back to his side and he stands there happily.'), 'ends on the standing idle'),
    'hands by left and right': (lambda b: b['beats'][0].update(sees=b['beats'][0]['sees'].replace('far hand', 'right hand')), 'no left or right'),
}
for name, (f, need) in ucases.items():
    er = ubroken(f); check('B6 refused: %s' % name, any(need in x for x in er), er)
# facts and score on a made-up round
tmp = tempfile.mkdtemp(prefix='polish-loop-test-'); D = os.path.join(tmp, 'r1'); os.makedirs(D); loop.LOGS = os.path.join(tmp, 'logs')
def thing(**k):
    t = {'thing': 'tom/bagbash', 'placeholder': False, 'from': .15, 'to': 2.1, 'height_share_of_mover': 1.16, 'width_share_of_mover': .63, 'biggest_height_share': 1.28, 'height_on_screen_px': 96, 'seconds_cut_by_screen_edge': .3, 'worst_cut': 1, 'seconds_behind_a_panel': 0, 'worst_cover': 0, 'panel': None}; t.update(k); return t
def cap(tag, **k):
    c = {'tag': tag, 'played': True, 'real_time': True, 'errors': [], 'on_screen_seconds': 5.02, 'frames_a_second': 55, 'mover_height_on_screen_px': 83, 'things': [thing()], 'strips': ['x/%s-strip-1.jpg' % tag], 'beats': [], 'sharp': []}; c.update(k); return c
rep = {'move': 'overhead_bin_bag_bash', 'round': 1, 'animatic': False, 'spec': None, 'captures': [cap('951x648-big'), cap('951x648-trio', things=[thing(seconds_behind_a_panel=1.6, worst_cover=1.0, panel='b3-plate')]), cap('951x648-trio2', on_screen_seconds=5.6, things=[thing(height_share_of_mover=.4, placeholder=True)])]}
json.dump(rep, open(os.path.join(D, 'report.json'), 'w')); open(os.path.join(D, '951x648-big-strip-1.jpg'), 'w').write('x')
class A: pass
a = A(); a.move = 'overhead_bin_bag_bash'; a.round = 1; a.dir = D; a.card = None; a.changed = None
F = {}
for o in loop.facts(a): F.setdefault(o['rule'], []).append(o)
check('F1 a thing behind a panel for 1.6 s is flagged (E28) with the panel and the size', any(o['ok'] is False and 'b3-plate' in o['what'] and '951x648-trio' in o['what'] for o in F.get('E28', [])), F.get('E28'))
check('F2 a move 0.6 s over its slot is flagged (E24)', any(o['ok'] is False for o in F.get('E24', [])), F.get('E24'))
check('F3 a placeholder in a finished move and a size far from the sheet are flagged (E11, E04)', any(o['ok'] is False and 'placeholder' in o['what'] for o in F.get('E11', [])) and any(o['ok'] is False and '0.40' in o['what'] for o in F.get('E04', [])), (F.get('E11'), F.get('E04')))
check('F4 the real move file has no shape or pixel word drawn in code (E12 ok)', any(o['ok'] is True for o in F.get('E12', [])), F.get('E12'))
P = loop.packet(a)
check('F5 the packet holds the brief, the sheet, the facts, the rules and a blank card', all(os.path.exists(os.path.join(P, f)) for f in ('brief.md', 'sheet.md', 'facts.md', 'rules.md', 'card.json')) and 'has not seen' not in open(os.path.join(P, 'brief.md')).read() and 'Before reading anything else' in open(os.path.join(P, 'brief.md')).read())
blank = json.load(open(os.path.join(P, 'card.json')))
def card(scores, default=8):
    c = copy.deepcopy(blank); c['saw'] = 'A man shoves a huge suitcase into a monster and it falls on it.'
    for l in c['lines']: l.update(score=scores.get(l['id'], default), frame='951x648-big-strip-1.jpg', second=1.3, why='The bag stands in front of his hands at the frame of contact.', fix='Move the bag 10 px closer to him.')
    p = os.path.join(tmp, 'card.json'); json.dump(c, open(p, 'w')); return p
def run(rnd, scores, changed=None):
    a.round = rnd; a.card = card(scores); a.changed = changed; a.dir = D
    try: return loop.score(a)
    except SystemExit as ex: return 'EXIT %s' % ex.code
check('S1 every line at 7 or more is a PASS', run(1, {}) == 'PASS')
check('S2 one line at 5 is a FIX', run(1, {'L7': 5}) == 'FIX')
check('S3 round 2 needs --changed (the one change made)', run(2, {'L7': 6}) == 'EXIT 2')
check('S4 round 2 with the line better but still under the bar is a FIX', run(2, {'L7': 6}, 'the bag is 0.2 taller') == 'FIX')
check('S5 round 3 with the same line no better is a STOP (the stop-loss)', run(3, {'L7': 6}, 'the bag is 0.1 taller again') == 'STOP')
loop.LOGS = os.path.join(tmp, 'logs2'); run(1, {'L3': 3}); run(2, {'L3': 4}, 'a'); run(3, {'L3': 5}, 'b')
check('S6 round 4 under the bar is a STOP even when the line gained each round', run(4, {'L3': 6}, 'c') == 'STOP')
log = open(os.path.join(tmp, 'logs2', 'overhead_bin_bag_bash.md')).read()
check('S7 the log has a row per round, what was changed, and each line under the bar with its frame and fix', log.count('| ') > 10 and '## Round 4' in log and 'Move the bag 10 px closer' in log and '| c |' in log, log[:300])
c = copy.deepcopy(blank); c['saw'] = 'x'; p = os.path.join(tmp, 'bad.json'); json.dump(c, open(p, 'w')); a.round = 1; a.card = p
try: loop.score(a); r = 'ran'
except SystemExit as ex: r = 'EXIT %s' % ex.code
check('S8 a card with no scores is refused', r == 'EXIT 2', r)
# the animatic's gate (polishloop2): only the staging lines, logged apart from the rounds
loop.LOGS = os.path.join(tmp, 'logs3'); a.animatic = True; a.round = 1; a.dir = D; a.changed = None
P2 = loop.packet(a); blank2 = json.load(open(os.path.join(P2, 'card.json')))
check('S9 an animatic card holds only L1, L2, L3, L7, L8, L9 and L10, and its brief says it is an animatic', [l['id'] for l in blank2['lines']] == list(loop.ANIMATIC_LINES) and 'ANIMATIC' in open(os.path.join(P2, 'brief.md')).read(), [l['id'] for l in blank2['lines']])
blank_keep = blank; blank = blank2
r1 = run(1, {'L7': 5}); a.animatic = True; r2 = run(2, {}, 'the bag is 0.2 taller')
lg = json.load(open(os.path.join(tmp, 'logs3', 'overhead_bin_bag_bash.json')))
check('S10 the animatic is FIX then PASS, logged under animatic with no critique round, and the log shows it', r1 == 'FIX' and r2 == 'PASS' and len(lg.get('animatic', [])) == 2 and lg['rounds'] == [] and '## Animatic 2' in open(os.path.join(tmp, 'logs3', 'overhead_bin_bag_bash.md')).read(), (r1, r2, lg.get('rounds')))
a.animatic = False; blank = blank_keep
loop.LOGS = os.path.join(tmp, 'logs4'); a.animatic = True; run(1, {'L7': 5}); run(2, {'L7': 6}, 'x'); a.animatic = False; blank = blank_keep
check('S12 a staging line still at 6 in round 1 after the animatic\'s 6 is a STOP', run(1, {'L7': 6}) == 'STOP')
print('FAILS:', fails); sys.exit(1 if fails else 0)
