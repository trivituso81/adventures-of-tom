"""Read Mode and manual line editing, on a project saved by the older Script Studio (so it is also a backward-compatibility test).
Run from repo root: python3 -I tools/script-studio/read_test.py (needs playwright + chromium)."""
import http.server, threading, functools, os, sys, json
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
H.log_message = lambda *a, **k: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/script-studio/' % srv.server_address[1]
fails = []
def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)
def line(i, t, sp, tx, mood='none'): return {'id': 'l%s' % i, 'type': t, 'speaker': sp, 'mood': mood, 'text': tx, 'locked': False, 'flags': [], 'customNote': ''}
def scene(i, sid, title, loc, lines, qa=None):
    return {'id': 's%d' % i, 'sceneId': sid, 'title': title, 'mapId': '', 'location': loc, 'requiredSpeakers': [], 'mandatoryBeats': [], 'knowledgeGate': '', 'physicalSegue': '',
            'triggers': {'combatEncounter': '', 'textMessageBeat': '', 'closeupScreen': ''},
            'sliders': {'humorDensity': 7, 'banterSpeed': 8, 'groundedVsGoofy': 6, 'sentimentWarmth': 3, 'minLines': 4, 'maxLines': 8, 'directorNotes': ''},
            'lines': lines, 'history': [], **({'qa': qa} if qa else {})}
S1 = scene(1, 'ch1_a', 'The Door', 'Rivituso House', [
    line(1, 'action', 'Narrator', 'Boppy squints at the sign.'),
    line(2, 'dialogue', 'Boppy', "I don't trust a door this early.", 'grumpy'),
    line(3, 'dialogue', 'TNB', "It's just a door."),
    line(6, 'action', 'Narrator', 'If the party loses, the screen fades to a gray kitchen.')], {'passed': True, 'score': 9, 'retries': 1, 'notes': [], 'issues': [], 'at': 'x'})
S2 = scene(2, 'ch1_b', 'The Lamp', 'Kitchen', [line(4, 'dialogue', 'Grace', 'Rose is on the lamp.'), line(5, 'dialogue', 'Amy', 'Get down, please.')],
           {'passed': False, 'score': 6, 'retries': 2, 'notes': ['L2 (Amy) Voice [high]: flat'], 'issues': [], 'at': 'x'})
chs = [{'id': 'ch%d' % i, 'number': i, 'label': 'Chapter %d' % i, 'title': 'Chapter %d' % i, 'purpose': '', 'disabledBannedWords': [], 'scenes': [S1, S2] if i == 1 else []} for i in range(1, 22)]
seed = {'activeChapterId': 'ch1', 'activeSceneId': 's1', 'settings': {'apiKey': 'k'}, 'chapters': chs}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(viewport={'width': 1280, 'height': 900}).new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script("if(!sessionStorage.getItem('__s')){localStorage.setItem('aot_script_studio_state_v2', %s);sessionStorage.setItem('__s','1')}" % json.dumps(json.dumps(seed)))
    pg.goto(URL); pg.wait_for_timeout(1000)
    T = pg.get_by_test_id
    check(T('nav-read').count() == 1 and T('legacy-note').count() == 1, 'Read Mode is a link in the top bar; the old save loads with a note')
    T('step-draft').click(); pg.wait_for_timeout(300)
    check(pg.locator('main textarea').count() > 0 and T('line-card').count() == 4, 'Stage 4 shows the old scene\'s 4 lines with editing controls')
    T('nav-read').click(); pg.wait_for_timeout(300)
    check(pg.locator('main textarea').count() == 0 and pg.locator('main select:visible').count() == 0 and pg.locator('main input:visible').count() == 0 and pg.locator('aside').count() == 0, 'read mode hides textareas, dropdowns, inputs and sidebars')
    check(T('read-scene').count() == 1, 'Current Scene shows one scene')
    txt = T('read-view').inner_text()
    check('Narrator' not in txt and 'BOPPY' in txt.upper() and '(grumpy)' in txt and '(none)' not in txt, 'no Narrator label, speaker and mood shown, no (none)')
    check('Rivituso House' in txt and 'ch1_a' in txt, 'scene header shows id and location')
    pill = T('read-qa-pill').inner_text()
    check(pill == 'QA: 3 to fix' and T('read-qa-notes').count() == 0, 'compact QA pill counts the mechanical errors (2 narrator lines, 1 bad mood), notes collapsed: %s' % pill)
    T('read-qa-pill').click(); pg.wait_for_timeout(150)
    notes = T('read-qa-notes').inner_text()
    check(T('read-qa-notes').count() == 1 and 'Narrator lines are banned' in notes and 'Invalid mood' in notes, 'clicking the pill expands the notes')
    check(pg.evaluate("[...document.querySelectorAll('[data-testid=read-line] .italic')].length") == 2, 'action lines are italic prose')
    check(pg.evaluate("document.querySelector('[data-testid=read-line] .uppercase') !== null && getComputedStyle(document.querySelector('[data-testid=read-line] .uppercase')).textTransform === 'uppercase'"), 'speaker name is uppercase bold')
    br = T('read-branch')
    check(br.count() == 1 and '[IF PARTY LOSES]' in br.inner_text(), 'conditional action line is badged [IF PARTY LOSES]: %s' % br.inner_text().replace('\n', ' '))
    check(pg.evaluate("parseFloat(getComputedStyle(document.querySelector('[data-testid=read-branch]')).marginLeft) > 10"), 'conditional block is indented')
    pg.get_by_role('button', name='Full Chapter', exact=True).click(); pg.wait_for_timeout(300)
    check(T('read-scene').count() == 2, 'Full Chapter shows both scenes continuously')
    full = T('read-view').inner_text()
    check('Kitchen' in full and 'Mechanical: clean' in full, 'second scene header has location and a clean pill')
    pg.screenshot(path='/tmp/read-mode.png')
    T('read-line').nth(5).click(); pg.wait_for_timeout(700)
    check(T('read-view').count() == 0 and T('stage-draft').count() == 1 and pg.locator('main textarea').count() > 0, 'clicking a line opens it in Stage 4 for manual editing')
    sc = pg.evaluate("document.getElementById('line-card-1') && document.getElementById('line-card-1').getBoundingClientRect().top")
    ta = pg.locator('#line-card-1 textarea').first.input_value()
    check(ta == 'Get down, please.', 'it opened the clicked line of the clicked scene (%r)' % ta)
    check(sc is not None and 0 <= sc <= 900, 'the line is scrolled into view (top=%s)' % sc)
    pg.locator('#line-card-1 textarea').first.fill('Down. Now. Please.'); pg.wait_for_timeout(200)
    T('nav-read').click(); pg.get_by_role('button', name='Full Chapter', exact=True).click(); pg.wait_for_timeout(200)
    check('Down. Now. Please.' in T('read-view').inner_text(), 'a manual line edit shows in Read Mode')
    check(not errs, 'no page errors %s' % errs)
    b.close()
srv.shutdown()
print('FAILED %d' % len(fails) if fails else 'ALL PASS'); sys.exit(1 if fails else 0)
