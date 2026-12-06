#!/usr/bin/env python3
"""Board page test for studioapi1, the step buttons of a studio card (python3 tools/board_studio_test.py [outdir]).
A TEST board (the live one plus seven studio cards) and a TEST job list are served by the stub GitHub; board.html is loaded at 390x844.
Checks: one button per step that has jobs, price first ("About $0.08: Make the pictures (2 pictures)"), a step that is made from a job not made yet is disabled and
names it, two taps (the first only arms and shows the most it can cost, the second saves `studio.want` with the commit `board: studio <id> <step>` and a plain history line),
the Asked state, a finished step (nothing left, job lines with seconds, size and charge), a held job (fal took it and it failed), a pending job (no new charge), a card in
Waiting (the button names what it waits on), the board file the page wrote passes board_check.py, no sideways scroll at 390. Screenshots in outdir. Prints FAILS: []."""
import base64, json, os, subprocess, sys, tempfile, time, urllib.request, datetime
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(HERE, 'art-library'))
import studiocheck as sc
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/board'; os.makedirs(out, exist_ok=True)
fails = []
T = datetime.date.today().isoformat()
b = json.load(open(os.path.join(ROOT, 'data', 'board.json'), encoding='utf-8'))

def job(n, step, name, **kw):
    d = {'n': n, 'step': step, 'name': name, 'rev': 1}
    if step == 'pictures': d.update(sources=[{'repo': 'art/raw/stage/idle.png'}] + ([{'job': 1}] if n == 2 else []), prompt='Edit it.')
    if step == 'clips': d.update(first={'job': 1}, last={'job': 2}, duration=2.0, seed=1, prompt='Move.')
    if step == 'matte': d.update(source={'job': 3}, secs=2.0)
    d.update(kw); e, m = sc.estimate(d); d['est'], d['max'] = round(e, 2), round(m, 2); return d
JOBS = [job(1, 'pictures', 'pic-a'), job(2, 'pictures', 'pic-b'), job(3, 'clips', 'clip-ab'), job(4, 'matte', 'clip-ab-matte')]
IDS = ['t-st%d' % k for k in range(1, 9)]   # polishloop4: each card its own batch, because a card now counts a job made on an earlier card of the SAME batch as made (t-st8 shares t-st2's)
REQ = {'version': 1, 'batches': {'tb_' + i: {'title': 'Test batch: one move', 'cap': 1.0, 'jobs': JOBS} for i in IDS if i != 't-st8'}}
if sc.check_doc(REQ): raise SystemExit('the test batch is wrong: %s' % sc.check_doc(REQ))
def rec(n, state, **kw):
    d = {'n': n, 'name': JOBS[n - 1]['name'], 'step': JOBS[n - 1]['step'], 'rev': 1, 'state': state}; d.update(kw); return d
DONE = lambda n, **kw: rec(n, 'done', charged=True, charge=.04, **kw)
def tc(i, title, jobs=None, **kw):
    s = {'batch': 'tb_' + (kw.pop('batch_of', None) or i), 'steps': ['pictures', 'clips', 'matte'], 'cap': .75}
    if jobs: s['jobs'] = {str(j['n']): j for j in jobs}
    d = {'id': i, 'lane': 'tom', 'col': 'up', 'theme': 'Battle Animations', 'title': title, 'next': 'Tap the first step.', 'blocks': [], 'fyi': True, 'changed': T, 'created': T, 'ask': 'setup',
         'chat': {'url': '', 'opening': 'x'}, 'history': [], 'studio': s}
    d.update(kw); return d
pics_done = [DONE(1, w=720, h=1280), DONE(2, w=720, h=1280)]
b['cards'] += [tc('t-st1', 'Studio fresh card'),
               tc('t-st2', 'Studio pictures made card', jobs=pics_done),
               tc('t-st3', 'Studio clips made card', jobs=pics_done + [rec(3, 'done', charged=True, charge=.19, secs=2.333, w=768, h=1344, fps=24, frames=56)]),
               tc('t-st4', 'Studio held card', jobs=pics_done + [rec(3, 'failed', charged=True, charge=.22, why='fal accepted the request and could not make it')]),
               tc('t-st5', 'Studio waiting card', col='wait', waiting_on='claude', fyi=False),
               tc('t-st6', 'Studio pending card', jobs=[rec(1, 'pending', charged=True), DONE(2)]),
               tc('t-st7', 'Studio asked card'),
               tc('t-st8', 'Studio second card of a batch', batch_of='t-st2')]
nxt = next(c for c in b['cards'] if c['id'] == 't-st3'); nxt['studio']['run'] = {'state': 'done', 'step': 'clips', 'at': '2026-12-04T20:00:00Z', 'made': [3], 'failed': [], 'skipped': [], 'spent': 0.19}
next(c for c in b['cards'] if c['id'] == 't-st7')['studio']['want'] = {'step': 'pictures', 'at': '2026-12-04T20:00:00Z'}
b['cards'].append({'id': 'c-st-claude', 'tag': 'stclaude', 'lane': 'claude', 'col': 'up', 'theme': 'Battle Animations', 'title': 'The Claude card the studio card waits on', 'next': 'Ready.', 'blocks': ['t-st5'], 'changed': T, 'created': T,
                   'chat': {'url': '', 'opening': 'x'}, 'history': [], 'prompt': {'what': 'w', 'before': ['b'], 'model': 'Claude Sonnet 5.5 (row B)', 'effort': 'medium (x)', 'text': 'Prompt.'}})
tmp = tempfile.mkdtemp(); os.makedirs(tmp + '/data')
tb = tmp + '/data/board.json'; json.dump(b, open(tb, 'w'), indent=1); json.dump(REQ, open(tmp + '/data/studio-requests.json', 'w'), indent=1)
srv = subprocess.Popen([sys.executable, os.path.join(HERE, 'serve.py'), '8095'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
stub = subprocess.Popen([sys.executable, os.path.join(HERE, 'art-library', 'stub.py'), '8096'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=dict(os.environ, STUB_BOARD=tb))
time.sleep(2)
def put(path, doc):
    rq = urllib.request.Request('http://127.0.0.1:8096/repos/trivituso81/adventures-of-tom/contents/' + path, method='PUT', headers={'Authorization': 'Bearer test', 'Content-Type': 'application/json'},
                                data=json.dumps({'message': 'seed', 'content': base64.b64encode(json.dumps(doc).encode()).decode()}).encode())
    urllib.request.urlopen(rq).read()
put('data/studio-requests.json', REQ)
def stored():
    f = json.load(urllib.request.urlopen('http://127.0.0.1:8096/files'))['data/board.json']['content']; return json.loads(base64.b64decode(f.replace('\n', '')).decode())
def card(i): return next(x for x in stored()['cards'] if x['id'] == i)
puts = lambda: [l for l in json.load(urllib.request.urlopen('http://127.0.0.1:8096/log')) if l.get('github') == 'PUT' and l.get('msg') != 'seed']
INIT = "localStorage.setItem('aot-gh-token','test');"
URL = 'http://127.0.0.1:8095/board.html?gh=http://127.0.0.1:8096'
BTN = '#sheet button.gen[data-act=studio][data-st=%s]'
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None)
        ctx = br.new_context(viewport={'width': 390, 'height': 844}); pg = ctx.new_page(); errs = []
        pg.add_init_script(INIT); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL); pg.wait_for_selector('.card[data-id="t-st1"]'); pg.wait_for_timeout(800)
        lc = pg.inner_text('.card[data-id="t-st1"]')
        if 'About $0.08: Make the pictures (2 pictures)' not in lc: fails.append('list card has no price-first pictures button: ' + lc[-300:])
        # t-st1: three steps, the later two wait on earlier jobs
        pg.click('.card[data-id="t-st1"] .t'); pg.wait_for_selector('#sheet .pics')
        names = pg.eval_on_selector_all('#sheet button.gen[data-act=studio]', 'e=>e.map(x=>x.textContent)')
        if names != ['About $0.08: Make the pictures (2 pictures)', 'Job 1 (pic-a) is not made yet', 'Job 3 (clip-ab) is not made yet']: fails.append('t-st1 buttons: %s' % names)
        if not (pg.is_disabled(BTN % 'clips') and pg.is_disabled(BTN % 'matte') and not pg.is_disabled(BTN % 'pictures')): fails.append('t-st1: only the pictures button is live')
        pg.screenshot(path=f'{out}/board-studio-fresh.png')
        n0 = len(puts())
        pg.click(BTN % 'pictures'); pg.wait_for_timeout(300)
        arm = pg.inner_text(BTN % 'pictures')
        if arm != 'Tap again to confirm: about $0.08, at most $0.75': fails.append('first tap text: ' + arm)
        if len(puts()) != n0: fails.append('the first tap saved something')
        pg.click(BTN % 'pictures'); pg.wait_for_timeout(900)
        pl = puts()
        if len(pl) != n0 + 1 or pl[-1]['msg'] != 'board: studio t-st1 pictures': fails.append('second tap commit: %s' % [x['msg'] for x in pl[n0:]])
        w = (card('t-st1').get('studio') or {}).get('want') or {}
        if not (w.get('step') == 'pictures' and w.get('n') == 2 and abs(w.get('est', 0) - .08) < .005 and abs(w.get('max', 0) - .08) < .005 and w.get('cap') == .75 and str(w.get('at', '')).endswith('Z')): fails.append('studio.want written: %s' % w)
        h = card('t-st1')['history'][-1]['t']
        if h != 'Tom approved: Make the pictures (2 jobs, about $0.08, cap $0.75).' or '—' in h: fails.append('history line: ' + h)
        if not pg.is_disabled(BTN % 'pictures') or 'Asked' not in pg.inner_text(BTN % 'pictures'): fails.append('the button is not disabled with Asked after the tap')
        if 'Started.' not in pg.inner_text('#sheet .pics'): fails.append('no Started text')
        pg.screenshot(path=f'{out}/board-studio-started.png'); pg.click('#bclose')
        # t-st8 (polishloop4): a new card on t-st2's batch, nothing made on it: its pictures are made on t-st2, so they are not priced again
        pg.click('.card[data-id="t-st8"] .t'); pg.wait_for_selector('#sheet .pics')
        names = pg.eval_on_selector_all('#sheet button.gen[data-act=studio]', 'e=>e.map(x=>x.textContent)')
        if names != ['All pictures of this step are made.', 'About $0.16: Make the clips (1 clip)', 'Job 3 (clip-ab) is not made yet']: fails.append('t-st8 (a second card of a batch) buttons: %s' % names)
        pg.click('#bclose'); pg.wait_for_timeout(200)
        # t-st2: pictures made, clips ready
        pg.click('.card[data-id="t-st2"] .t'); pg.wait_for_selector('#sheet .pics')
        names = pg.eval_on_selector_all('#sheet button.gen[data-act=studio]', 'e=>e.map(x=>x.textContent)')
        if names != ['All pictures of this step are made.', 'About $0.16: Make the clips (1 clip)', 'Job 3 (clip-ab) is not made yet']: fails.append('t-st2 buttons: %s' % names)
        rows = pg.inner_text('#sheet .pics')
        if 'Job 1 pic-a: done, 720x1280, about $0.04' not in rows: fails.append('t-st2 job lines: ' + rows[-300:])
        n0 = len(puts()); pg.click(BTN % 'clips'); pg.wait_for_timeout(300)
        if pg.inner_text(BTN % 'clips') != 'Tap again to confirm: about $0.16, at most $0.75': fails.append('clips arm text: ' + pg.inner_text(BTN % 'clips'))
        pg.click(BTN % 'clips'); pg.wait_for_timeout(900)
        if puts()[-1]['msg'] != 'board: studio t-st2 clips' or len(puts()) != n0 + 1: fails.append('clips commit: %s' % [x['msg'] for x in puts()[n0:]])
        w = card('t-st2')['studio']['want']
        if not (w['step'] == 'clips' and w['n'] == 1 and abs(w['est'] - .16) < .005 and abs(w['max'] - .22) < .005): fails.append('clips want: %s' % w)
        pg.click('#bclose')
        # a tap on a disabled step does nothing
        pg.click('.card[data-id="t-st1"] .t'); pg.wait_for_selector('#sheet .pics'); n0 = len(puts())
        pg.evaluate("studioTap('t-st1','matte')"); pg.evaluate("studioTap('t-st1','matte')"); pg.wait_for_timeout(300)
        if len(puts()) != n0: fails.append('a step that waits on an earlier job saved something')
        pg.click('#bclose')
        # t-st3: clips made, matte ready, the run shown
        pg.click('.card[data-id="t-st3"] .t'); pg.wait_for_selector('#sheet .pics')
        names = pg.eval_on_selector_all('#sheet button.gen[data-act=studio]', 'e=>e.map(x=>x.textContent)')
        if names[:2] != ['All pictures of this step are made.', 'All clips of this step are made.'] or names[2] != 'About $0.28: Cut out the clips (1 cut-out)': fails.append('t-st3 matte button: %s' % names)
        d = pg.inner_text('#sheet .pics')
        if 'Job 3 clip-ab: done, 2.333 s, 768x1344, about $0.19' not in d or 'Last run: done (about $0.19' not in d: fails.append('t-st3 run lines: ' + d[-400:])
        pg.screenshot(path=f'{out}/board-studio-clips-made.png'); pg.click('#bclose')
        # t-st4: a held job
        pg.click('.card[data-id="t-st4"] .t'); pg.wait_for_selector('#sheet .pics')
        names = pg.eval_on_selector_all('#sheet button.gen[data-act=studio]', 'e=>e.map(x=>x.textContent)')
        if '1 clip failed after fal took the job; a Claude session looks at it first.' not in names: fails.append('t-st4 held text: %s' % names)
        if not pg.is_disabled(BTN % 'clips'): fails.append('t-st4: a held clip can be tapped')
        pg.click('#bclose')
        # t-st5: waiting
        pg.evaluate("openSheet('t-st5')"); pg.wait_for_selector('#sheet .pics')
        wb = pg.inner_text(BTN % 'pictures')
        if not wb.startswith('Waiting on') or 'The Claude card the studio card waits on' not in wb or not pg.is_disabled(BTN % 'pictures'): fails.append('waiting card button: ' + wb)
        pg.click('#bclose')
        # t-st6: a pending job costs nothing more
        pg.click('.card[data-id="t-st6"] .t'); pg.wait_for_selector('#sheet .pics')
        pb = pg.inner_text(BTN % 'pictures')
        if pb != 'No new charge: Make the pictures (1 picture)': fails.append('t-st6 pending text: ' + pb)
        n0 = len(puts()); pg.click(BTN % 'pictures'); pg.wait_for_timeout(300)
        if pg.inner_text(BTN % 'pictures') != 'Tap again to confirm: no new charge, at most $0.75': fails.append('pending arm text: ' + pg.inner_text(BTN % 'pictures'))
        pg.click('#bclose')
        # t-st7: asked already
        pg.click('.card[data-id="t-st7"] .t'); pg.wait_for_selector('#sheet .pics')
        if 'Asked' not in pg.inner_text(BTN % 'pictures') or not pg.is_disabled(BTN % 'pictures'): fails.append('t-st7: an asked card is not disabled')
        pg.click('#bclose')
        # the board the page wrote passes the board check
        os.makedirs(tmp + '/after/data', exist_ok=True)
        json.dump(stored(), open(tmp + '/after/data/board.json', 'w')); json.dump(dict(REQ, batches=dict(json.load(open(os.path.join(ROOT, 'data', 'studio-requests.json')))['batches'], **REQ.get('batches', {}))), open(tmp + '/after/data/studio-requests.json', 'w'))   # the real board's studio cards name the real batches; the fixture's batches are added to them
        import shutil; shutil.copy(os.path.join(ROOT, 'data', 'board-archive.json'), tmp + '/after/data/board-archive.json')   # the board check resolves ids of archived cards beside the board file
        r = subprocess.run([sys.executable, os.path.join(HERE, 'board_check.py'), tmp + '/after/data/board.json'], capture_output=True, text=True)
        if r.returncode: fails.append('board_check fails on the board the page wrote: ' + r.stdout[-400:])
        if pg.evaluate('document.documentElement.scrollWidth') > 391: fails.append('page scrolls sideways at 390')
        real = [e for e in errs if 'Failed to load' not in e]
        if real: fails.append('page errors: ' + str(real[:3]))
        br.close()
finally:
    srv.terminate(); stub.terminate()
print('FAILS:', fails)
raise SystemExit(1 if fails else 0)
