#!/usr/bin/env python3
"""nighttests test: python3 tools/night/night_test.py  -> prints FAILS: [] when all pass. Uses a made-up manifest (a passing, a failing, a flaky and a known-failing row),
a made-up yesterday and a local git remote; nothing real is run or pushed."""
import json, os, subprocess, sys, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools', 'art-library'))
import report
FAILS = []
def check(name, cond, extra=''):
    print(('ok   ' if cond else 'FAIL ') + name + (' ' + str(extra) if not cond else ''))
    if not cond: FAILS.append(name)
tmp = tempfile.mkdtemp()
# made-up repo with scripts the runner will call
fake = os.path.join(tmp, 'fake'); os.makedirs(os.path.join(fake, 'tools', 'night')); os.makedirs(os.path.join(fake, 'tools', 'sub'))
def w(p, s): open(os.path.join(fake, p), 'w').write(s)
w('tools/a_test.py', 'print("FAILS: []")\n')
w('tools/b_test.py', 'import sys\nprint("boom line")\nsys.exit(1)\n')
w('tools/c_test.py', 'import os\nm=os.path.join(os.path.dirname(os.path.abspath(__file__)),"flag")\nif not os.path.exists(m):\n    open(m,"w").write("1"); raise SystemExit(1)\nprint("FAILS: []")\n')
w('tools/sub/d_test.py', 'print("FAILS: [x]")\n')
w('tools/e_test.py', 'import time\ntime.sleep(400)\n')
man = {'about': 'x', 'skip': [{'script': 'tools/zz_test.py', 'why': 'harness'}], 'tests': [
    {'id': 'a', 'cmd': 'python3 tools/a_test.py', 'group': 'g1', 'minutes': 1}, {'id': 'b', 'cmd': 'python3 tools/b_test.py', 'group': 'g1', 'minutes': 1},
    {'id': 'c', 'cmd': 'python3 tools/c_test.py', 'group': 'g1', 'minutes': 1}, {'id': 'sub__d', 'cmd': 'python3 tools/sub/d_test.py', 'group': 'g1', 'minutes': 1, 'known_fail': 'old'}]}
w('tools/night/tests.json', json.dumps(man)); w('tools/zz_test.py', '')
mp = os.path.join(fake, 'tools/night/tests.json')
# manifest check
p = subprocess.run([sys.executable, os.path.join(HERE, 'manifest_check.py'), mp, fake], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
check('manifest_check passes on a complete list', p.returncode != 0 and 'e_test.py' in p.stdout, p.stdout)   # e_test.py is not listed: must be caught
os.remove(os.path.join(fake, 'tools/e_test.py'))
p = subprocess.run([sys.executable, os.path.join(HERE, 'manifest_check.py'), mp, fake], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
check('manifest_check ok once the stray test is gone', p.returncode == 0, p.stdout)
real = subprocess.run([sys.executable, os.path.join(HERE, 'manifest_check.py')], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
check('the real manifest lists every test of the repo', real.returncode == 0, real.stdout)
# runner
out = os.path.join(tmp, 'out')
p = subprocess.run([sys.executable, os.path.join(HERE, 'run_tests.py'), 'g1', '--out', out, '--manifest', mp, '--root', fake], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
res = {r['id']: r for r in json.load(open(os.path.join(out, 'result-g1.json')))}
check('passing row passes', res['a']['ok'] and not res['a']['flaky'])
check('failing row fails with its output', not res['b']['ok'] and 'boom line' in res['b']['tail'])
check('flaky row passes on the second try and is marked', res['c']['ok'] and res['c']['flaky'], res['c'])
check('FAILS: [x] counts as a failure even with exit 0', not res['sub__d']['ok'])
check('known-failing row keeps its reason', res['sub__d']['known_fail'] == 'old')
# diff
yesterday = [{'id': 'a', 'ok': True}, {'id': 'b', 'ok': True}, {'id': 'c', 'ok': True}, {'id': 'sub__d', 'ok': False, 'known_fail': 'old'}, {'id': 'gone', 'ok': False}]
today = list(res.values()) + [{'id': 'gone', 'ok': True, 'tail': '', 'seconds': 1}]
d = report.diff(today, yesterday)
check('b newly fails', d['new_fail'] == ['b'], d)
check('c is flaky, never a card', d['flaky'] == ['c'] and 'c' not in d['new_fail'])
check('a row failing last night too is not new', report.diff([{'id': 'b', 'ok': False}], [{'id': 'b', 'ok': False}])['new_fail'] == [] and report.diff([{'id': 'b', 'ok': False}], [{'id': 'b', 'ok': False}])['still_fail'] == ['b'])
check('a row that passes again is listed as fixed', d['fixed'] == ['gone'], d)
check('a known_fail row that passes is listed', report.diff([{'id': 'k', 'ok': True, 'known_fail': 'x'}], [])['known_passes'] == ['k'])
check('the first night is a baseline with no cards', report.diff(today, None)['new_fail'] == [] and report.diff(today, None)['baseline'])
# card passes board_check
board = json.load(open(os.path.join(ROOT, 'data', 'board.json')))
report.MANIFEST.update({t['id']: t for t in man['tests']})
added, notes = report.apply_to_board(board, today, d, [], 'https://example/run/1', '2026-11-22', fake)
check('one fix card added for b', added == ['c-nt-b'], added)
card = next(c for c in board['cards'] if c['id'] == 'c-nt-b')
check('card is a Sonnet 5.5 medium fix card', card['fix'] and card['prompt']['model'].startswith('Claude Sonnet 5.5') and card['prompt']['effort'].startswith('medium') and card['fix_of'] == 'night:b')
check('card prompt holds command and output', 'python3 tools/b_test.py' in card['prompt']['text'] and 'boom line' in card['prompt']['text'])
ck = os.path.join(tmp, 'check'); os.makedirs(ck); tp = os.path.join(ck, 'board.json'); json.dump(board, open(tp, 'w'))
shutil.copy(os.path.join(ROOT, 'data', 'board-archive.json'), os.path.join(ck, 'board-archive.json'))   # board_check reads archived cards from the folder of the file it checks (perfboardcheck1: so did the night report, and did not have one)
bc = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'board_check.py'), tp], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
check('the card passes board_check.py', bc.returncode == 0, bc.stdout[-500:])
added2, _ = report.apply_to_board(board, today, d, [], '', '2026-11-22', fake)
check('a second report adds no duplicate while the card is open', added2 == [])
# perfboardcheck1: the cause of "board_check refused the night cards: ... blocks unknown id c-startfix ... the prompt has a "<" blank" (12 of 12 scheduled nights, 2026-11-21 to 2026-12-04)
# (1) a test's output tail holds `File "<string>", line 1, in <module>`: the card's prompt then held a "<" and board_check refused the card
tb_tail = 'Traceback (most recent call last):\n  File "<string>", line 1, in <module>\nAssertionError: the door \u2014 shut <now>'
board_t = json.load(open(os.path.join(ROOT, 'data', 'board.json')))
row_t = dict(today[1], tail=tb_tail, id='tb')
report.MANIFEST['tb'] = {'id': 'tb', 'cmd': 'python3 tools/tb_test.py'}
added_t, _ = report.apply_to_board(board_t, [row_t], {'new_fail': ['tb'], 'fixed': []}, [], '', '2026-11-22', fake)
card_t = next(c for c in board_t['cards'] if c['id'] == 'c-nt-tb')
check('a test tail with <module> and an em dash makes a card prompt with neither', '<' not in json.dumps(card_t['prompt']) and '\u2014' not in json.dumps(card_t, ensure_ascii=False) and 'in (module)' in card_t['prompt']['text'], card_t['prompt']['text'][-300:])
try: report.check_night_cards(board_t, added_t, ROOT); ok_t = True
except RuntimeError as e: ok_t = False; why_t = str(e)[-300:]
check('the card built from that tail passes the night check', ok_t, '' if ok_t else why_t)
# (2) a card that points at an archived card (c-startfix) is found, because the archive goes with the checked file
arch_ids = [x['id'] for x in json.load(open(os.path.join(ROOT, 'data', 'board-archive.json')))['cards']]
board_a = json.load(open(os.path.join(ROOT, 'data', 'board.json')))
pointer = next(c for c in board_a['cards'] if c['lane'] == 'tom' and c['col'] != 'done'); pointer['blocks'] = list(pointer.get('blocks', [])) + [arch_ids[0]]
row_a = dict(today[1], tail='boom', id='ta'); report.MANIFEST['ta'] = {'id': 'ta', 'cmd': 'python3 tools/ta_test.py'}
added_a, _ = report.apply_to_board(board_a, [row_a], {'new_fail': ['ta'], 'fixed': []}, [], '', '2026-11-22', fake)
try: report.check_night_cards(board_a, added_a, ROOT); ok_a = True
except RuntimeError as e: ok_a = False; why_a = str(e)[-300:]
check('a card that blocks an archived card does not make the night check fail', ok_a, '' if ok_a else why_a)
# (3) only the cards the report created are checked: a malformed unrelated card is a WARN, a malformed created card still stops the report
board_m = json.load(open(os.path.join(ROOT, 'data', 'board.json')))
victim = next(c for c in board_m['cards'] if c['lane'] == 'claude' and c['col'] == 'up' and c.get('prompt')); victim.pop('next')
row_m = dict(today[1], tail='boom', id='tm'); report.MANIFEST['tm'] = {'id': 'tm', 'cmd': 'python3 tools/tm_test.py'}
added_m, _ = report.apply_to_board(board_m, [row_m], {'new_fail': ['tm'], 'fixed': []}, [], '', '2026-11-22', fake)
try: report.check_night_cards(board_m, added_m, ROOT); ok_m = True
except RuntimeError as e: ok_m = False; why_m = str(e)[-300:]
check('a malformed unrelated card on the board does not stop the night cards', ok_m and added_m == ['c-nt-tm'], '' if ok_m else why_m)
next(c for c in board_m['cards'] if c['id'] == 'c-nt-tm').pop('next')
try: report.check_night_cards(board_m, added_m, ROOT); ok_m2 = False
except RuntimeError as e: ok_m2 = 'c-nt-tm: missing next' in str(e)
check('a malformed card the report created still stops it', ok_m2)
# full report against a local remote
bare = os.path.join(tmp, 'remote.git'); subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', bare]); wk = os.path.join(tmp, 'wk')
subprocess.run(['git', 'clone', '-q', bare, wk], stderr=subprocess.DEVNULL)
subprocess.run(['git', '-C', wk, 'checkout', '-q', '-b', 'main'])
os.makedirs(os.path.join(wk, 'data')); os.makedirs(os.path.join(wk, 'tools', 'night'))
board0 = json.load(open(os.path.join(ROOT, 'data', 'board.json')))
victim0 = next(c for c in board0['cards'] if c['lane'] == 'claude' and c['col'] == 'up' and c.get('prompt')); victim0.pop('next')   # perfboardcheck1: a card a session or a phone left malformed, on the board the report writes to
json.dump(board0, open(os.path.join(wk, 'data', 'board.json'), 'w'))
shutil.copy(os.path.join(ROOT, 'tools', 'board_check.py'), os.path.join(wk, 'tools', 'board_check.py')); shutil.copy(os.path.join(ROOT, 'tools', 'board_archive.py'), os.path.join(wk, 'tools', 'board_archive.py'))
shutil.copy(mp, os.path.join(wk, 'tools', 'night', 'tests.json'))
subprocess.run(['git', '-C', wk, 'add', '-A']); subprocess.run(['git', '-C', wk, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-m', 'seed'])
subprocess.run(['git', '-C', wk, 'push', '-q', 'origin', 'main'], stderr=subprocess.DEVNULL)
if os.path.exists(os.path.join(ROOT, 'data', 'board-archive.json')): shutil.copy(os.path.join(ROOT, 'data', 'board-archive.json'), os.path.join(wk, 'data', 'board-archive.json'))
res_dir = os.path.join(tmp, 'results'); os.makedirs(res_dir)
def run_report(rows, date):
    json.dump(rows, open(os.path.join(res_dir, 'result-g1.json'), 'w'))
    return subprocess.run([sys.executable, os.path.join(HERE, 'report.py'), '--results', res_dir, '--repo', wk, '--out', os.path.join(tmp, 'br-' + date), '--date', date], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
base = [{'id': 'a', 'ok': True, 'tail': '', 'seconds': 5}, {'id': 'b', 'ok': True, 'tail': '', 'seconds': 5}]
p1 = run_report(base, '2026-11-21'); check('first night runs', p1.returncode == 0 and 'baseline' in p1.stdout, p1.stdout[-600:])
head1 = subprocess.run(['git', '-C', wk, 'rev-parse', 'HEAD'], stdout=subprocess.PIPE, text=True).stdout.strip()
bad = [{'id': 'a', 'ok': True, 'tail': '', 'seconds': 5}, {'id': 'b', 'ok': False, 'tail': 'boom line', 'seconds': 5, 'known_fail': None}]
p2 = run_report(bad, '2026-11-22'); check('second night adds the card', p2.returncode == 0 and "added ['c-nt-b']" in p2.stdout, p2.stdout[-800:])
subprocess.run(['git', '-C', wk, 'fetch', '-q', 'origin', 'main']); shown = subprocess.run(['git', '-C', wk, 'show', 'origin/main:data/board.json'], stdout=subprocess.PIPE, text=True).stdout
check('the card is on the remote main', '"c-nt-b"' in shown)
shown_b = json.loads(shown); check('the malformed unrelated card is still on the board, unchanged, and shown as a WARN in the report log', next(c for c in shown_b['cards'] if c['id'] == victim0['id']) == victim0 and ('WARN %s: missing next' % victim0['id']) in p2.stdout, p2.stdout[-500:])
subprocess.run(['git', '-C', wk, 'fetch', '-q', 'origin', 'night']); lt = subprocess.run(['git', '-C', wk, 'show', 'FETCH_HEAD:tests/latest.json'], stdout=subprocess.PIPE, text=True).stdout
check('latest.json is on branch night', json.loads(lt)['date'] == '2026-11-22' if lt else False)
p3 = run_report(bad, '2026-11-23'); check('a third night with the same failure adds nothing', 'added' not in p3.stdout and p3.returncode == 0, p3.stdout[-500:])
# perfnightfix1: g1 was cancelled at the 240 minute cap in 13 of 13 nights (b3_test: limit 2 x 70 = 140 minutes a try, one retry, up to 280 minutes)
import limits
check('N1 a row limit is 1.5 x its minutes (b3_test 105 minutes, not 140)', limits.limit_seconds({'minutes': 70}) == 105 * 60 and limits.limit_seconds({'minutes': 1}) == 180)
check('N2 only a row declared under 10 minutes is retried, and never after a timeout', limits.may_retry({'minutes': 9}, False) and not limits.may_retry({'minutes': 10}, False) and not limits.may_retry({'minutes': 70}, False) and not limits.may_retry({'minutes': 5}, True))
worst_b3 = limits.limit_seconds({'minutes': 70}) / 60 * (2 if limits.may_retry({'minutes': 70}, False) else 1)
check('N3 the slowest row of the real manifest (b3_test) can take at most the budget, with its retry', worst_b3 <= limits.BUDGET_MIN and worst_b3 <= limits.CAP_MIN * (1 - limits.MARGIN), worst_b3)
real_rows = json.load(open(os.path.join(ROOT, 'tools', 'night', 'tests.json')))['tests']
bg = {}
for r in real_rows: bg[r['group']] = bg.get(r['group'], 0) + r['minutes']
check('N4 every real group declares at most the budget (cap less 20 percent)', max(bg.values()) <= limits.BUDGET_MIN <= limits.CAP_MIN * (1 - limits.MARGIN), bg)
check('N5 b3_test is a group of its own', [r['group'] for r in real_rows if r['id'] == 'b3_test'] == ['g7'] and sum(1 for r in real_rows if r['group'] == 'g7') == 1)
check('N6 the workflow runs every group of the manifest and installs opencv-python-headless', open(os.path.join(ROOT, '.github', 'workflows', 'night-tests.yml')).read().count('opencv-python-headless') == 1 and real.returncode == 0)
# a hanging row (declared 70) is stopped at 1.5 x, not retried; a group whose budget is spent skips the rest and says so
tmp2 = tempfile.mkdtemp(); fk = os.path.join(tmp2, 'fake'); os.makedirs(os.path.join(fk, 'tools'))
open(os.path.join(fk, 'tools', 'slow_test.py'), 'w').write('import time\ntime.sleep(2.5)\nprint("FAILS: []")\n')
open(os.path.join(fk, 'tools', 'next_test.py'), 'w').write('print("FAILS: []")\n')
mf = os.path.join(fk, 'm.json')
json.dump({'tests': [{'id': 'slow', 'cmd': 'python3 tools/slow_test.py', 'group': 'g1', 'minutes': 1}, {'id': 'next', 'cmd': 'python3 tools/next_test.py', 'group': 'g1', 'minutes': 1}]}, open(mf, 'w'))
o2 = os.path.join(tmp2, 'out')
pp = subprocess.run([sys.executable, os.path.join(HERE, 'run_tests.py'), 'g1', '--out', o2, '--manifest', mf, '--root', fk, '--budget', '0.05', '--min-row', '2'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
r2 = {r['id']: r for r in json.load(open(os.path.join(o2, 'result-g1.json')))}
check('N7 a group stops starting rows when its budget is spent and lists the rest', list(r2) == ['slow'] and json.load(open(os.path.join(o2, 'skipped-g1.json'))) == ['next'] and 'SKIP next' in pp.stdout, pp.stdout)
check('N8 no row runs past the group budget: the 2.5 s row is cut at the 3 s budget (it still ran, a 1 minute row has a 3 minute limit)', r2['slow']['seconds'] < 4, r2['slow'])
json.dump({'tests': [{'id': 'hang', 'cmd': 'python3 tools/slow_test.py', 'group': 'g1', 'minutes': 1}]}, open(mf, 'w'))
pp = subprocess.run([sys.executable, os.path.join(HERE, 'run_tests.py'), 'g1', '--out', o2, '--manifest', mf, '--root', fk, '--budget', '0.03', '--min-row', '1'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
r3 = json.load(open(os.path.join(o2, 'result-g1.json')))[0]
check('N9 a row cut by the budget is a failure with TIMEOUT in its tail and is not retried (about 1.8 s, not 3.6)', not r3['ok'] and 'TIMEOUT after' in r3['tail'] and r3['seconds'] < 3, r3['seconds'])
# manifest_check refuses a group over the budget and a group that is not in the matrix
over = {'about': 'x', 'skip': [], 'tests': [{'id': 'big', 'cmd': 'python3 tools/slow_test.py', 'group': 'g1', 'minutes': 181}]}
json.dump(over, open(mf, 'w'))
pp = subprocess.run([sys.executable, os.path.join(HERE, 'manifest_check.py'), mf, fk], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
check('N10 manifest_check refuses a group that declares more than the budget', pp.returncode != 0 and 'over the budget' in pp.stdout, pp.stdout)
os.makedirs(os.path.join(fk, '.github', 'workflows')); open(os.path.join(fk, '.github', 'workflows', 'night-tests.yml'), 'w').write('timeout-minutes: 240\n        matrix:\n          group: [g1, g2]\n')
json.dump({'about': 'x', 'skip': [{'script': 'tools/next_test.py', 'why': 'x'}], 'tests': [{'id': 'slow', 'cmd': 'python3 tools/slow_test.py', 'group': 'g3', 'minutes': 1}]}, open(mf, 'w'))
pp = subprocess.run([sys.executable, os.path.join(HERE, 'manifest_check.py'), mf, fk], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
check('N11 manifest_check refuses a group that is not in the workflow matrix', pp.returncode != 0 and 'g3 is not in the matrix' in pp.stdout, pp.stdout)
shutil.rmtree(tmp2)
shutil.rmtree(tmp)
print('FAILS:', FAILS); sys.exit(1 if FAILS else 0)
