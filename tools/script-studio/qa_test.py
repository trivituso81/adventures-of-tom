"""Script Studio 3-step loop test with a mocked Gemini API.
Step 1 World-State Check (Blueprint), Step 2 Writer in chunks of 3 to 4 conversations, Step 3 fresh-context Checker.
Run from repo root: python3 -I tools/script-studio/qa_test.py (needs playwright + chromium)."""
import http.server, threading, functools, os, sys, json, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
H.log_message = lambda *a, **k: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/script-studio/' % srv.server_address[1]
STATE_KEY = 'aot_script_studio_state_v2'
fails = []
def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)

def L(t, sp, tx, mood='none'): return {'type': t, 'speaker': sp, 'mood': mood, 'text': tx}
def trig(i, drafted=False):
    names = ['One', 'Two', 'Three', 'Four', 'Five']
    return {'id': 'trg%d' % i, 'title': 'Conv %s' % names[i], 'location': 'Rivituso Row porch %d' % i,
            'who_is_present_and_why': 'Boppy waits, TNB came to help', 'already_known_from_prior_scene': 'nothing yet',
            'single_new_beat': 'Beat number %d' % i, 'wayfinding_target': 'Head to the pier %d' % i, 'drafted': drafted}
def scene(sid, title, triggers=None, approved=True, lines=None):
    return {'id': sid, 'sceneId': 'ch1_' + sid, 'title': title, 'mapId': '', 'location': 'Rivituso House', 'requiredSpeakers': ['Boppy', 'TNB', 'Grace'],
            'mandatoryBeats': ['Boppy distrusts the open door'], 'knowledgeGate': 'Nobody knows about the gold coin yet.', 'physicalSegue': '',
            'triggers': {'combatEncounter': '', 'textMessageBeat': '', 'closeupScreen': ''},
            'sliders': {'humorDensity': 7, 'banterSpeed': 8, 'groundedVsGoofy': 6, 'sentimentWarmth': 3, 'minLines': 4, 'maxLines': 8, 'directorNotes': 'Keep it dry.'},
            'lines': lines or [], 'history': [],
            'blueprintCheck': {'approved': approved, 'triggers': triggers, 'at': '2026-12-05T00:00:00Z'} if triggers else None}
def seed_for(scenes, active=None):
    chs = [{'id': 'ch%d' % i, 'number': i, 'label': 'Chapter %d' % i, 'title': 'Chapter %d' % i, 'purpose': '', 'disabledBannedWords': [],
            'scenes': scenes if i == 1 else []} for i in range(1, 22)]
    return {'activeChapterId': 'ch1', 'activeSceneId': active or scenes[0]['id'], 'settings': {'apiKey': 'test-key'}, 'chapters': chs}

# What the mocked Writer returns, call by call. Chunk 1 ends on Grace and chunk 2 opens on Boppy, so there is no same-speaker join.
W1 = "BOPPY: I don't trust a door that's open this early.\nTNB: Huh. It's just a door, Boppy.\nGRACE: Cozy Rosie's on the lamp again, and she's wearing Lamby."
W2 = "BOPPY: My stomach says it's a trap, and it's never wrong.\nTNB: Fair."
BP5 = [{'title': 'Conv %s' % n, 'location': 'Porch', 'who_is_present_and_why': 'Boppy waits', 'already_known_from_prior_scene': 'nothing yet',
        'single_new_beat': 'A beat', 'wayfinding_target': 'Pier'} for n in ('One', 'Two', 'Three', 'Four', 'Five')]
FIXED = [L('dialogue', 'Boppy', "I don't trust a door that's open this early."),
         L('dialogue', 'TNB', "Huh. It's just a door, Boppy."), L('dialogue', 'Grace', "Cozy Rosie's on the lamp again, wearing Lamby."),
         L('dialogue', 'Boppy', "My stomach says it's a trap, and it's never wrong."), L('dialogue', 'TNB', 'Fair.')]
HIGH = {'lineIndex': 3, 'speaker': 'TNB', 'category': 'Physical', 'severity': 'high', 'problem': 'TNB would not be at Tom house; they do not live together.', 'fix': 'Move the beat.'}

class Mock:
    def __init__(self, checker_issues=None, writer=None, blueprint=None):
        self.reqs = []; self.writes = 0
        self.checker_issues = checker_issues if checker_issues is not None else []
        self.writer = writer or [W1, W2, W1, W2]
        self.blueprint = blueprint or BP5
    def kinds(self): return [r['kind'] for r in self.reqs]
    def of(self, k): return [r for r in self.reqs if r['kind'] == k]
    def handler(self, route):
        body = json.loads(route.request.post_data); prompt = body['contents'][0]['parts'][0]['text']; gc = body['generationConfig']
        url = route.request.url
        time.sleep(0.12)
        def ok(t): route.fulfill(status=200, content_type='application/json', body=json.dumps({'candidates': [{'content': {'parts': [{'text': t}]}}]}))
        def rec(k): self.reqs.append({'kind': k, 'gc': gc, 'prompt': prompt, 'url': url})
        if 'Produce a WORLD-STATE CHECK for one scene' in prompt:
            rec('blueprint'); ok(json.dumps({'triggers': self.blueprint}))
        elif 'Write ONLY the' in prompt and 'APPROVED BLUEPRINT' in prompt:
            rec('writer'); out = self.writer[min(self.writes, len(self.writer) - 1)]; self.writes += 1; ok(out)
        elif 'adversarial continuity and logic auditor' in prompt:
            rec('checker'); issues = self.checker_issues(len(self.of('checker'))) if callable(self.checker_issues) else self.checker_issues
            ok(json.dumps({'issues': issues}))
        elif 'Your draft failed its checks' in prompt:
            rec('rewrite'); ok(json.dumps({'lines': FIXED}))
        else:
            route.fulfill(status=500, body='unexpected prompt')

SEEN_JS = '''window.__seen=[];new MutationObserver(()=>{for(const el of document.querySelectorAll("span.font-medium")){const t=el.textContent;if(/Drafting|Checker|Building|Fixing|Auto-fixing/.test(t)&&!window.__seen.includes(t))window.__seen.push(t)}}).observe(document,{childList:true,subtree:true,characterData:true});'''

def open_studio(p, mock, seed, block_doc=None):
    b = p.chromium.launch(); pg = b.new_context(viewport={'width': 1280, 'height': 900}).new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(SEEN_JS)
    pg.add_init_script("if(!sessionStorage.getItem('__seeded')){localStorage.setItem('%s', %s);sessionStorage.setItem('__seeded','1')}" % (STATE_KEY, json.dumps(json.dumps(seed))))
    pg.route('**/generativelanguage.googleapis.com/**', mock.handler)
    if block_doc: pg.route('**/reference-vault/%s' % block_doc, lambda r: r.fulfill(status=404, body='gone'))
    pg.goto(URL); pg.wait_for_timeout(900)
    pg.get_by_text('2. Scene Studio').click(); pg.wait_for_timeout(1200)
    return b, pg, errs

def idle(pg):
    pg.wait_for_timeout(150)
    pg.wait_for_function('!document.querySelector(\'[class*="bg-indigo-950"]\')', timeout=20000)
    pg.wait_for_timeout(350)

def saved(pg, expr):
    return pg.evaluate("(() => { const s = JSON.parse(localStorage.getItem('%s')); const sc = s.chapters[0].scenes; return %s })()" % (STATE_KEY, expr))

# ---------------------------------------------------------------- A. required docs hard-fail
mock = Mock()
with sync_playwright() as p:
    b, pg, errs = open_studio(p, mock, seed_for([scene('a', 'Door', BP5[:0] or None)]), block_doc='world-state-facts.md')
    pg.get_by_test_id('step-blueprint').click(); pg.wait_for_timeout(700)
    banner = pg.locator('body').inner_text()
    check('Required Reference Vault docs are not ready' in banner and 'world-state-facts.md is missing or empty' in banner, 'step 1 hard-fails when world-state-facts.md is missing')
    check(mock.kinds() == [], 'no Gemini call is made when a required doc is missing: %s' % mock.kinds())
    b.close()
mock = Mock()
with sync_playwright() as p:
    b, pg, errs = open_studio(p, mock, seed_for([scene('a', 'Door', [trig(0), trig(1)])]), block_doc='world-state-facts.md')
    pg.get_by_test_id('step-draft').click(); pg.wait_for_timeout(700)
    check('Required Reference Vault docs are not ready' in pg.locator('body').inner_text() and mock.kinds() == [], 'step 2 (Writer) hard-fails on a missing required doc and sends nothing')
    b.close()

# ---------------------------------------------------------------- B. the full loop on one scene
mock = Mock(checker_issues=lambda n: [HIGH] if n == 1 else [])
with sync_playwright() as p:
    b, pg, errs = open_studio(p, mock, seed_for([scene('a', 'Door')]))
    check(pg.get_by_test_id('step-draft').is_disabled(), 'step 2 is disabled until a World-State Check is approved')
    check(pg.get_by_role('button', name='Generate Scene').count() == 0, 'the old one-shot Generate Scene button is gone')
    # Step 1
    pg.get_by_test_id('step-blueprint').click(); idle(pg)
    bp = mock.of('blueprint')[0]
    check(len(mock.kinds()) == 1 and bp['gc'].get('temperature') == 0.2 and bp['gc'].get('responseMimeType') == 'application/json', 'step 1: one JSON call at temp 0.2')
    check('gemini-4-carbon' in bp['url'], 'step 1 runs on the Audit model (carbon)')
    check('Write ZERO dialogue' in bp['prompt'] and 'location' in bp['prompt'] and 'who_is_present_and_why' in bp['prompt'] and 'already_known_from_prior_scene' in bp['prompt'] and 'single_new_beat' in bp['prompt'] and 'wayfinding_target' in bp['prompt'], 'step 1 prompt asks for the five fields and zero dialogue')
    check('Tom lives alone in his own house' in bp['prompt'] and 'Nara is Cousin Olivia' in bp['prompt'], 'step 1 prompt carries the Hard World-State Facts note')
    check('NO IN-TRANSIT FILLER' in bp['prompt'] and 'spoken dialogue only' in bp['prompt'] and '2 to 4 spoken lines' in bp['prompt'], 'step 1 prompt bans transit scenes and action beats and sets the micro-scene length')
    check('Boppy distrusts the open door' in bp['prompt'] and 'DOSSIER: TNB' in bp['prompt'], 'step 1 prompt carries the scene facts and speaker dossiers')
    check(pg.locator('[data-testid=blueprint-check] input[type=text]').count() == 5, 'five conversations are shown as editable cards')
    check(pg.get_by_test_id('step-draft').is_disabled(), 'step 2 stays disabled until the user approves the check')
    check(saved(pg, 'sc[0].lines.length') == 0, 'step 1 wrote no script lines')
    pg.locator('[data-testid=blueprint-check] input[type=text]').first.fill('Conv One Edited')
    pg.get_by_test_id('approve-blueprint').click(); pg.wait_for_timeout(200)
    check(not pg.get_by_test_id('step-draft').is_disabled() and 'Approved' in pg.get_by_test_id('approve-blueprint').inner_text(), 'approving unlocks step 2')
    # Step 2, first chunk of 3
    epbox = pg.get_by_test_id('ep-note'); epbox.fill('Make Boppy blame the pepper')
    pg.get_by_test_id('step-draft').click(); idle(pg)
    w1 = mock.of('writer')[0]
    check(w1['prompt'].startswith('TOP PRIORITY INSTRUCTION FROM THE EXECUTIVE PRODUCER') and 'Make Boppy blame the pepper' in w1['prompt'].split('\n')[0], 'EP note is the first line of the Writer prompt')
    check('Write ONLY the 3 conversations' in w1['prompt'], 'chunk 1 asks for exactly 3 conversations')
    check('between 2 and 4 lines of type "dialogue"' in w1['prompt'] and 'a scene never goes above 6' in w1['prompt'], 'old 4 to 8 sliders are clamped: this chunk gets 2 to 4 and the scene cap is 6')
    check('ZERO narrator lines and ZERO "action" cutscene boxes' in w1['prompt'] and 'NO "ACTION:" lines' in w1['prompt'] and 'ACTION: short concrete' not in w1['prompt'], 'Writer prompt: spoken dialogue only, no ACTION or narrator lines')
    check('NO IN-TRANSIT SCENES' in w1['prompt'] and 'airplane, flight-attendant, airport-transit or cab-ride' in w1['prompt'], 'Writer prompt bans in-transit scenes')
    check('MICRO-SCENE LENGTH' in w1['prompt'] and 'AT MOST ONCE per chapter' in w1['prompt'], 'Writer prompt states the 2 to 4, 6 and 8 caps')
    bpsec = w1['prompt'].split('=== APPROVED BLUEPRINT ===')[1].split('=== END APPROVED BLUEPRINT ===')[0]
    check('Conv One Edited' in bpsec and 'Conv Two' in bpsec and 'Conv Three' in bpsec and 'Conv Four' not in bpsec and 'Conv Five' not in bpsec, 'only the first three approved conversations (with the user edit) are in the chunk')
    check('CONVERSATION 1 of 5' in bpsec and 'CONVERSATION 3 of 5' in bpsec, 'chunk keeps its position in the scene')
    check('Tom lives alone in his own house' in w1['prompt'] and 'REFERENCE DOC: comedy-bible.md' in w1['prompt'] and 'SPEAKER DOSSIERS' in w1['prompt'], 'Writer gets world-state-facts, comedy-bible and dossiers')
    check('gemini-4-neon' in w1['url'] and w1['gc'].get('temperature') == 0.75 and 'responseMimeType' not in w1['gc'], 'Writer: Gen model, temp 0.75, plain text')
    check('Nothing is written yet' in w1['prompt'], 'chunk 1 sees an empty script so far')
    check(epbox.input_value() == '', 'EP note cleared after the run')
    check(saved(pg, 'sc[0].blueprintCheck.triggers.map(t => t.drafted)') == [True, True, True, False, False], 'only the first three conversations are marked drafted')
    check(saved(pg, 'sc[0].lines.length') == 3, 'chunk 1 lines are in the scene')
    # Step 2, second chunk (2 left)
    pg.get_by_test_id('step-draft').click(); idle(pg)
    w2 = mock.of('writer')[1]
    check('Write ONLY the 2 conversations' in w2['prompt'], 'chunk 2 asks for the 2 that are left')
    sofar = w2['prompt'].split('=== SCRIPT SO FAR (this scene) ===')[1]
    check("I don't trust a door that's open this early." in sofar and 'Conv Four' in w2['prompt'] and 'Conv Three' not in w2['prompt'].split('=== APPROVED BLUEPRINT ===')[1].split('=== END APPROVED')[0], 'chunk 2 continues from the script so far with the next conversations')
    check('EXECUTIVE PRODUCER' not in w2['prompt'], 'no EP note on chunk 2 (it was one run only)')
    check(saved(pg, 'sc[0].blueprintCheck.triggers.every(t => t.drafted)') and saved(pg, 'sc[0].lines.length') == 5, 'all five conversations drafted, five lines in the scene')
    pg.get_by_test_id('step-draft').click(); pg.wait_for_timeout(500)
    check('already drafted' in pg.locator('body').inner_text() and len(mock.of('writer')) == 2, 'a third click sends nothing: every conversation is drafted')
    # Linter: no 35 char minimum
    summary = pg.locator('details summary').first.inner_text()
    check('Linter clean (Checker not run)' in summary, 'badge after drafting: linter clean, Checker not run: %s' % summary.replace('\n', ' '))
    check(pg.locator('textarea').evaluate_all('t => t.map(x => x.value)').count('Fair.') == 1 and 'SHORT' not in pg.locator('body').inner_text(), 'a short line ("Fair.") raises no minimum length warning')
    # Step 3
    pg.get_by_test_id('step-checker').click(); idle(pg)
    ck = mock.of('checker')[0]
    check(ck['gc'].get('temperature') == 0.2 and ck['gc'].get('responseMimeType') == 'application/json' and 'gemini-4-carbon' in ck['url'], 'Checker: Audit model, temp 0.2, JSON')
    for needle in ('Physical', 'Repeat', 'NonSequitur', 'Warmth', 'Clump', 'Cutscene', 'Transit', 'Do NOT report line length, em dashes'):
        check(needle in ck['prompt'], 'Checker prompt has: ' + needle)
    for needle in ('Head Writer', 'CHUNK RULES', 'LEAN PACING', 'Make Boppy blame the pepper', 'Write ONLY the', 'SCRIPT SO FAR'):
        check(needle not in ck['prompt'], 'Checker prompt has none of the Writer prompt (fresh context): ' + needle)
    check('L3 [dialogue] TNB' in ck['prompt'] or 'L3' in ck['prompt'].split('=== DRAFT ===')[1], 'Checker sees the numbered draft')
    check('Conv Five' in ck['prompt'] and 'Tom lives alone in his own house' in ck['prompt'], 'Checker sees the approved blueprint and the world-state facts')
    summary = pg.locator('details summary').first.inner_text()
    check('Checker: needs a look' in summary and '1 note' in summary, 'high-severity finding fails the scene: %s' % summary.replace('\n', ' '))
    pg.locator('details summary').first.click(); pg.wait_for_timeout(200)
    check('Physical [high]' in pg.locator('details').first.inner_text(), 'badge lists the Checker finding')
    # Fix Remaining Issues
    pg.get_by_role('button', name='Fix Remaining Issues').click(); idle(pg)
    rw = mock.of('rewrite')[0]
    check('FLAGGED LINES: L3' in rw['prompt'] and 'CHECKER FINDINGS' in rw['prompt'] and 'do not live together' in rw['prompt'] and 'Move the beat.' in rw['prompt'], 'fix pass carries the saved Checker finding')
    check('Tom lives alone in his own house' in rw['prompt'] and 'PRESERVE every UNFLAGGED line' in rw['prompt'], 'fix pass keeps the world-state facts and stays surgical')
    check(rw['gc'].get('temperature') == 0.6 and 'gemini-4-neon' in rw['url'], 'fix pass: Gen model, temp 0.6')
    summary = pg.locator('details summary').first.inner_text()
    check('Linter clean (Checker not run)' in summary, 'after the fix the badge asks for a new Checker run: %s' % summary.replace('\n', ' '))
    pg.get_by_test_id('step-checker').click(); idle(pg)
    check(len(mock.of('checker')) == 2 and 'Checker passed' in pg.locator('details summary').first.inner_text(), 'second Checker run passes')
    ck2 = mock.of('checker')[1]['prompt']
    check('Your draft failed its checks' not in ck2 and 'Move the beat.' not in ck2, 'Checker run 2 is still stateless: no earlier findings or rewrite text')
    seen = pg.evaluate('window.__seen')
    check(any(s.startswith('Building the world-state check') for s in seen) and any(s.startswith('Drafting 3 of 5') for s in seen) and any('Checker' in s for s in seen), 'live status shown: %s' % seen)
    check(not errs, 'no page errors %s' % errs)
    b.close()

# ---------------------------------------------------------------- C. chunk of 4 and the same-speaker lint
mock = Mock(writer=["BOPPY: I don't trust this door.\nBOPPY: And I still don't trust it, honestly."])
with sync_playwright() as p:
    b, pg, errs = open_studio(p, mock, seed_for([scene('a', 'Door', [trig(i) for i in range(5)])]))
    pg.get_by_test_id('chunk-size').select_option('4')
    check('Draft Next 4' in pg.get_by_test_id('step-draft').inner_text(), 'the button follows the chunk size')
    pg.get_by_test_id('step-draft').click(); idle(pg)
    wr = mock.of('writer')[0]['prompt']
    check('Write ONLY the 4 conversations' in wr and 'Conv Four' in wr and saved(pg, 'sc[0].blueprintCheck.triggers.map(t => t.drafted)') == [True, True, True, True, False], 'chunk of 4 drafts four conversations and leaves one')
    summary = pg.locator('details summary').first.inner_text()
    check('Linter: needs a look' in summary, 'two same-speaker lines in a row fail the linter: %s' % summary.replace('\n', ' '))
    pg.locator('details summary').first.click(); pg.wait_for_timeout(200)
    check('SAME_SPEAKER' in pg.locator('details').first.inner_text() and 'Same speaker as the line before (Boppy)' in pg.locator('details').first.inner_text(), 'badge names the same-speaker rule')
    check('Never two "dialogue" lines in a row from the same speaker' in wr, 'Writer prompt states the same-speaker rule')
    check('115 characters or fewer' in wr, 'Writer prompt says 115 characters')
    check(not errs, 'no page errors %s' % errs)
    b.close()

# ---------------------------------------------------------------- D. Generate Chapter
mock = Mock(checker_issues=[])
scenes = [scene('a', 'Approved', [trig(i) for i in range(5)]), scene('b', 'NoCheck'), scene('c', 'Unapproved', [trig(0), trig(1)], approved=False)]
with sync_playwright() as p:
    b, pg, errs = open_studio(p, mock, seed_for(scenes))
    pg.get_by_test_id('generate-chapter').click()
    for _ in range(600):
        if pg.locator('[data-testid=chapter-summary]').count(): break
        pg.wait_for_timeout(50)
    pg.wait_for_timeout(300)
    banner = pg.get_by_test_id('chapter-summary').inner_text()
    print(mock.kinds(), '|', banner.replace('\n', ' '))
    check(mock.kinds() == ['writer', 'writer', 'checker', 'blueprint'], 'order: scene a drafted in two chunks then checked, scene b gets a blueprint, scene c is skipped')
    w2 = mock.of('writer')[1]['prompt']
    check("I don't trust a door that's open this early." in w2.split('=== SCRIPT SO FAR (this scene) ===')[1], 'the second chunk of a chapter run sees the first chunk (state committed between chunks)')
    check('1 of 3' in banner and 'passed the Checker' in banner, 'summary: 1 of 3 passed the Checker')
    check('ch1_b (check built, approve it)' in banner and 'ch1_c (check not approved)' in banner and 'ch1_a' not in banner, 'summary names only the scenes that still need you: %s' % banner.replace('\n', ' '))
    st = saved(pg, 'sc.map(s => [s.lines.length, !!(s.qa && s.qa.passed), s.blueprintCheck ? s.blueprintCheck.triggers.length : 0, s.blueprintCheck ? s.blueprintCheck.approved : null])')
    check(st[0] == [5, True, 5, True] and st[1][0] == 0 and st[1][2] == 5 and st[1][3] is False and st[2][0] == 0 and st[2][3] is False, 'saved: a drafted and passed, b has an unapproved check and no lines, c untouched: %s' % st)
    check(not errs, 'no page errors %s' % errs)
    b.close()
# ---------------------------------------------------------------- E. v2 micro-scene caps, action ban, transit (linter + Checker)
SPK = ['Boppy', 'TNB']
def spoken(n, start=0): return [L('dialogue', SPK[(start + i) % 2], 'Line number %d, short and plain.' % i) for i in range(n)]
def sc_lines(sid, lines, tp=False):
    full = [dict(l, id='%s_l%d' % (sid, i), locked=False, flags=[], customNote='') for i, l in enumerate(lines)]
    sc = scene(sid, sid, [trig(0)], lines=full); sc['turningPoint'] = tp; return sc
def badge_text(pg):
    pg.locator('details summary').first.click(); pg.wait_for_timeout(150)
    return pg.locator('details').first.inner_text()
def run_checker(p, scenes, issues=None, active=None):
    mock = Mock(checker_issues=issues or [])
    b, pg, errs = open_studio(p, mock, seed_for(scenes, active))
    pg.get_by_test_id('step-checker').click(); idle(pg)
    summary = pg.locator('details summary').first.inner_text()
    return b, pg, errs, summary, mock
with sync_playwright() as p:
    b, pg, errs, summ, mock = run_checker(p, [sc_lines('a', spoken(6))])
    check('Checker passed' in summ, 'cap: 6 spoken lines is allowed: %s' % summ.replace('\n', ' '))
    b.close()
    b, pg, errs, summ, mock = run_checker(p, [sc_lines('a', spoken(7))])
    t = badge_text(pg)
    check('Checker: needs a look' in summ and 'LINE_CAP' in t and 'LINE_CAP_HARD' not in t, 'cap: 7 lines without the turning-point flag fails with LINE_CAP: %s' % t.replace('\n', ' ')[:200])
    b.close()
    b, pg, errs, summ, mock = run_checker(p, [sc_lines('a', spoken(8), tp=True)])
    check('Checker passed' in summ, 'cap: 8 lines pass on the chapter turning-point scene: %s' % summ.replace('\n', ' '))
    b.close()
    b, pg, errs, summ, mock = run_checker(p, [sc_lines('a', spoken(9), tp=True)])
    check('LINE_CAP_HARD' in badge_text(pg), 'cap: 9 lines is a hard error even on the turning-point scene')
    b.close()
    b, pg, errs, summ, mock = run_checker(p, [sc_lines('a', spoken(8), tp=True), sc_lines('b', spoken(7), tp=True)], active='b')
    t = badge_text(pg)
    check('LINE_CAP' in t and 'already the single 7 to 8 line turning point' in t, 'cap: a second flagged scene in the chapter does not get 7 to 8 lines: %s' % t.replace('\n', ' ')[:200])
    b.close()
    b, pg, errs, summ, mock = run_checker(p, [sc_lines('a', [L('action', 'Narrator', 'Boppy squints at the sign.')] + spoken(3))])
    t = badge_text(pg)
    check('Checker: needs a look' in summ and 'NARRATOR_BAN' in t, 'ban: a narrator action line fails the linter and the Checker badge: %s' % t.replace('\n', ' ')[:200])
    b.close()
    b, pg, errs, summ, mock = run_checker(p, [sc_lines('a', spoken(2) + [L('action', 'Boppy', 'Boppy walks to the door.')])])
    check('ACTION_BAN' in badge_text(pg), 'ban: a plain action line fails with ACTION_BAN')
    b.close()
    b, pg, errs, summ, mock = run_checker(p, [sc_lines('a', spoken(2) + [L('action', 'Nara', 'Nara barks twice.')])])
    check('Checker passed' in summ, 'ban: Nara\'s sound line is the one allowed action line: %s' % summ.replace('\n', ' '))
    b.close()
    TR = {'lineIndex': 1, 'speaker': 'Boppy', 'category': 'Transit', 'severity': 'low', 'problem': 'Scene is a cab ride filler.', 'fix': 'Start at the map.'}
    CS = {'lineIndex': 2, 'speaker': 'TNB', 'category': 'Cutscene', 'severity': 'low', 'problem': 'Reads like a movie cutscene.', 'fix': 'Cut to a quick exchange.'}
    b, pg, errs, summ, mock = run_checker(p, [sc_lines('a', spoken(3))], issues=[TR, CS])
    t = badge_text(pg)
    check('Checker: needs a look' in summ and 'Transit [high]' in t and 'Cutscene [high]' in t, 'checker: Transit and Cutscene findings are forced to high and fail the scene: %s' % t.replace('\n', ' ')[:240])
    check(not errs, 'no page errors %s' % errs)
    b.close()

# ---------------------------------------------------------------- F. Auto-Fill skips in-transit scenes, turning-point toggle
def ex(sid, title, mapid, loc):
    return {'sceneId': sid, 'title': title, 'mapId': mapid, 'location': loc, 'comicPremise': 'A short comic situation.', 'requiredSpeakers': ['Tom'],
            'mandatoryBeats': ['Tom learns the plan'], 'knowledgeGate': 'nothing', 'physicalSegue': '', 'combatEncounter': '', 'textMessageBeat': '', 'closeupScreen': ''}
EXTRACT = {'chapterTitle': 'The Trip', 'chapterPurpose': 'Get to the square.', 'scenes': [
    ex('ch1_s1', 'Airplane Descent', 'airplane_cabin', 'Plane cabin with the flight attendant'),
    ex('ch1_s2', 'Cab Ride Home', 'cab', 'In the cab'),
    ex('ch1_s3', 'The Square', 'le_square', 'Long Island Square')]}
mock = Mock(); prompts = []
orig = mock.handler
def handler2(route):
    body = json.loads(route.request.post_data); prompt = body['contents'][0]['parts'][0]['text']
    if 'EXACT canonical scene breakdown' in prompt:
        prompts.append(prompt)
        route.fulfill(status=200, content_type='application/json', body=json.dumps({'candidates': [{'content': {'parts': [{'text': json.dumps(EXTRACT)}]}}]}))
    else: orig(route)
mock.handler = handler2
empty = {'activeChapterId': 'ch1', 'activeSceneId': None, 'settings': {'apiKey': 'test-key'},
         'chapters': [{'id': 'ch%d' % i, 'number': i, 'label': 'Chapter %d' % i, 'title': 'Chapter %d' % i, 'purpose': '', 'disabledBannedWords': [], 'scenes': []} for i in range(1, 22)]}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(viewport={'width': 1280, 'height': 900}).new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script("if(!sessionStorage.getItem('__seeded')){localStorage.setItem('%s', %s);sessionStorage.setItem('__seeded','1')}" % (STATE_KEY, json.dumps(json.dumps(empty))))
    pg.route('**/generativelanguage.googleapis.com/**', mock.handler)
    pg.goto(URL); pg.wait_for_timeout(900); pg.get_by_text('2. Scene Studio').click(); pg.wait_for_timeout(900)
    pg.get_by_role('button', name='Auto-Fill from Story Thread').first.click(); pg.wait_for_timeout(1800)
    check(prompts and 'SKIP every in-transit scene' in prompts[0] and 'airplane, flight-attendant, airport-transit and cab-ride' in prompts[0] and 'micro-scene' in prompts[0], 'Auto-Fill prompt tells the model to skip airplane, flight-attendant, airport-transit and cab-ride scenes')
    ids = saved(pg, 'sc.map(s => s.sceneId)')
    check(ids == ['ch1_s3'], 'Auto-Fill drops transit scenes the model still returned (backstop): %s' % ids)
    check('Skipped 2 in-transit scenes' in pg.locator('body').inner_text(), 'Auto-Fill says how many transit scenes it skipped')
    check(not errs, 'no page errors %s' % errs)
    b.close()
    # turning-point toggle: one per chapter, and the 8 line cap follows it
    two = [scene('a', 'A'), scene('b', 'B')]
    b, pg, errs = open_studio(p, Mock(), seed_for(two))
    pg.get_by_role('button', name='Tone & Rules').click(); pg.wait_for_timeout(250)
    tp = pg.get_by_test_id('turning-point')
    check(tp.count() == 1 and not tp.is_checked(), 'turning-point toggle is off by default')
    tp.check(); pg.wait_for_timeout(250)
    check(saved(pg, 'sc[0].turningPoint') is True, 'turning-point flag is saved on the scene')
    b.close()
    # a scene already flagged in the chapter locks the box on the other scene
    flagged = [dict(scene('a', 'A'), turningPoint=True), scene('b', 'B')]
    b, pg, errs = open_studio(p, Mock(), seed_for(flagged, active='b'))
    pg.get_by_role('button', name='Tone & Rules').click(); pg.wait_for_timeout(250)
    check(pg.get_by_test_id('turning-point').is_disabled(), 'turning-point box is locked when another scene in the chapter already has it')
    b.close()
srv.shutdown()
print('FAILED %d' % len(fails) if fails else 'ALL PASS'); sys.exit(1 if fails else 0)
