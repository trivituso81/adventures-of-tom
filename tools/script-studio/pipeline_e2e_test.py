"""Script Studio: the 5-stage pipeline in the real page, with the Gemini API mocked.
Covers the shell (top bar, stepper, status pills), stage gating, the hard stop when a mandatory source is missing,
every stage's screen, the Stage 4 micro-context payload, the three Stage 5 substages, and the non-destructive Out of Sync rule.
Run from the repo root: python3 -I tools/script-studio/pipeline_e2e_test.py (needs playwright + chromium)."""
import http.server, threading, functools, os, sys, json, re
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a, **k): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/script-studio/' % srv.server_address[1]
STATE_KEY = 'aot_script_studio_state_v2'
SHOTS = os.environ.get('SHOTS', '/tmp')
fails = []
def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)

MAPS = ['lofts', 'jpark', 'tomhouse', 'blvd', 'griffith']
NOTE = 'SECRET-STAGING-NOTE'

class Mock:
    """Answers each stage by the tag its prompt starts with, and keeps every request."""
    def __init__(self): self.reqs = []; self.audits = 0; self.punches = 0
    def of(self, tag): return [r for r in self.reqs if r['prompt'].startswith(tag) or (tag.startswith('[STAGE 4') and tag in r['prompt'] and not r['prompt'].startswith('[STAGE 5B'))]
    def entry(self, n, speaker, mood, text):
        return {'lineNumber': n, 'speaker': speaker, 'beat': 'the one beat', 'prevRead': 'prev', 'knowledgeState': 'knows', 'sceneGoalStep': 'step', 'relationshipFraming': 'frame', 'concreteDetails': 'detail', 'genericLine': 'GENERIC-%d' % n, 'referenceQuote': 'QUOTE-%d' % n, 'text': text, 'mood': mood}
    def handler(self, route):
        body = json.loads(route.request.post_data); prompt = body['contents'][0]['parts'][0]['text']
        model = route.request.url.split('/models/')[1].split(':')[0]
        self.reqs.append({'prompt': prompt, 'model': model, 'gc': body['generationConfig']})
        def ok(t): route.fulfill(status=200, content_type='application/json', body=json.dumps({'candidates': [{'content': {'parts': [{'text': t}]}}]}))
        if prompt.startswith('[STAGE 1: STORY BREAK]'):
            beats = [{'header': 'Tom reaches the loft', 'bullets': ['Tom arrives at the loft and TNB shows him the purple haze over the street.'], 'joins': ['tnb']}]
            beats += [{'header': 'Story moment %d' % i, 'bullets': ['Story moment number %d happens and something changes.' % i], 'joins': []} for i in range(2, 16)]
            beats += [{'header': 'Drink service', 'bullets': ['On the airplane a flight attendant offers Tom a drink.'], 'joins': []}]
            ok(json.dumps({'beats': beats}))
        elif prompt.startswith('[STAGE 2: STEP OUTLINE]'):
            n = int(re.search(r'Return exactly (\d+) rows', prompt).group(1))
            ok(json.dumps({'rows': [self.row(i) for i in range(n)]}))
        elif prompt.startswith('[STAGE 2: REGENERATE ROW]'):
            n = int(re.search(r'use beatNumber (\d+)', prompt).group(1))
            r = self.row(n - 1); r['title'] = 'Regenerated %d' % n; r['singleBeat'] = 'A regenerated beat.'
            ok(json.dumps(r))
        elif prompt.startswith('[STAGE 3: FUNCTIONAL PASS]'):
            nums = [int(x) for x in re.findall(r'--- SCENE (\d+) ---', prompt)]
            ok(json.dumps({'summaries': [{'sceneNumber': n, 'summary': 'Tom and TNB settle what scene %d is for.' % n} for n in nums]}))
        elif '[STAGE 4: SCRIPT DRAFT]' in prompt and not prompt.startswith('[STAGE 5B'):
            sid = re.search(r'SCENE: (\S+)', prompt).group(1)
            rows = [('Tom', 'ask', 'Is the sky supposed to be purple in %s?' % sid), ('Narrator', 'none', 'Tom squints at the hill.'), ('TNB', 'none', "Huh. It's been like that since Tuesday, babe."), ('tom', 'none', "I'm going to pretend that's a normal sentence.")]
            ok(json.dumps({'lines': [self.entry(i + 1, sp, mood, t) for i, (sp, mood, t) in enumerate(rows)]}))
        elif '[STAGE 4: REWRITE UNLOCKED LINES]' in prompt or prompt.startswith('[STAGE 5B: FIX FLAGGED ISSUES]'):
            cur = prompt.split('=== CURRENT LINES ===')[1].split('=== END CURRENT LINES ===')[0]
            opens = re.findall(r'^L(\d+) \[OPEN\] ([^:(]+)', cur, re.M)
            locked = re.findall(r'^L(\d+) \[LOCKED', cur, re.M)
            if prompt.startswith('[STAGE 5B: FIX FLAGGED ISSUES]'):
                patches = [{'lineNumber': int(n), 'speaker': sp.strip(), 'mood': 'none', 'text': 'Rewritten line %s, fresh and short.' % n} for n, sp in opens]
                patches += [{'lineNumber': int(n), 'speaker': 'Tom', 'mood': 'none', 'text': 'THE MODEL TRIED TO CHANGE A LOCKED LINE'} for n in locked]
                ok(json.dumps({'patches': patches}))
            else:
                es = [self.entry(int(n), sp.strip(), 'none', 'Rewritten line %s, fresh and short.' % n) for n, sp in opens]
                es += [self.entry(int(n), 'Tom', 'none', 'THE MODEL TRIED TO CHANGE A LOCKED LINE') for n in locked]
                ok(json.dumps({'lines': es}))
        elif prompt.startswith('You are the Showrunner'):
            # the Critic: hands every line back unchanged (the clean-room contract is asserted on what it was sent)
            dr = prompt.split('=== THE DRAFT ===')[1].split('=== END THE DRAFT ===')[0]
            rows = re.findall(r'^L(\d+) \[(?:OPEN|LOCKED)\] ([^:(]+?)(?: \((\w+)\))?: (.*)$', dr, re.M)
            ok(json.dumps({'lines': [{'lineNumber': int(n), 'speaker': sp.strip(), 'mood': mood or 'none', 'text': t} for n, sp, mood, t in rows], 'showrunnerNotes': [], 'budgetWarning': ''}))
        elif prompt.startswith('[STAGE 5B: LOGIC AND CONTINUITY AUDIT]'):
            self.audits += 1
            issues = [{'lineNumber': 2, 'mode': 'Physical', 'problem': 'TNB talks as if he lives at Tom\'s house. They do not live together.', 'fix': 'Have TNB say it from his own loft.'}] if self.audits == 1 else []
            ok(json.dumps({'issues': issues}))
        elif prompt.startswith('[STAGE 5C: COMEDY AND WARMTH PUNCH-UP]'):
            self.punches += 1
            cur = prompt.split('=== DRAFTED LINES ===')[1].split('=== END DRAFTED LINES ===')[0]
            nums = re.findall(r'^L(\d+) ', cur, re.M)
            ok(json.dumps({'lines': [{'lineNumber': int(n), 'mood': 'none', 'text': 'Punched-up line %s with a little more snap.' % n} for n in nums]}))
        else:
            route.fulfill(status=500, body='unexpected prompt')
    def row(self, i):
        return {'beatNumber': i + 1, 'title': 'Scene %d' % (i + 1), 'mapId': MAPS[(i // 3) % len(MAPS)],
                'who': [{'name': 'Tom', 'why': 'He is the player.'}, {'name': 'TNB', 'why': 'He lives here and texted Tom.'}],
                'singleBeat': 'MODEL-WRITTEN BEAT %d' % (i + 1), 'join': 'Olivia' if i == 2 else 'None',
                'budget': 'turning' if i in (4, 9) else ('major' if i == 7 else 'standard'),
                'wayfinding': 'Stay in current area', 'newFacts': ['Fact %d is now known.' % (i + 1)], 'leaves': []}

def open_page(p, mock, seed, block=None):
    b = p.chromium.launch(); pg = b.new_context(viewport={'width': 1440, 'height': 900}).new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script("if(!sessionStorage.getItem('__s')){localStorage.setItem('%s', %s);sessionStorage.setItem('__s','1')}" % (STATE_KEY, json.dumps(json.dumps(seed))))
    pg.route('**/generativelanguage.googleapis.com/**', mock.handler)
    if block: pg.route('**/reference-vault/%s' % block, lambda r: r.fulfill(status=404, body='gone'))
    pg.goto(URL); pg.wait_for_timeout(1200)
    return b, pg, errs

def pills(pg): return [pg.get_by_test_id('step-' + s).get_attribute('data-status') for s in ('break', 'outline', 'functional', 'draft', 'polish')]
def saved(pg): return json.loads(pg.evaluate("localStorage.getItem('%s')" % STATE_KEY))
def toast(pg): return pg.get_by_test_id('toast').inner_text() if pg.get_by_test_id('toast').count() else ''
def error(pg): return pg.get_by_test_id('error-banner').inner_text() if pg.get_by_test_id('error-banner').count() else ''
def idle(pg): pg.wait_for_function("!document.querySelector('[data-testid=loading-banner]')", timeout=20000); pg.wait_for_timeout(150)

SEED = {'settings': {'apiKey': 'test-key'}, 'activeChapterId': 'ch2'}

with sync_playwright() as p:
    # ------------------------------------------------------------------ hard stop: a mandatory source is missing
    for doc, name in (('world-state-facts.md', 'Hard World-State Facts'), ('comedy-bible.md', 'comedy-bible.md'), ('canon-and-characters.md', 'canon-and-characters.md')):
        m = Mock(); b, pg, errs = open_page(p, m, SEED, block=doc)
        pg.get_by_test_id('arc-goal').fill('Tom flies home and finds purple smog.')
        pg.get_by_test_id('prior-toggle').click(); pg.get_by_test_id('prior-location').fill('The Square'); pg.get_by_test_id('prior-party').fill('Tom')
        pg.get_by_test_id('generate-beats').click(); pg.wait_for_timeout(500)
        e = error(pg)
        check('Stopped' in e and name in e and 'missing or empty' in e and len(m.reqs) == 0, 'missing %s: Generate Beats stops with a named error and sends nothing (%s)' % (doc, e[:110]))
        check(pg.get_by_test_id('beat-card').count() == 0, 'missing %s: nothing was guessed' % doc)
        b.close()

    m = Mock(); b, pg, errs = open_page(p, m, SEED)
    T = pg.get_by_test_id

    # ------------------------------------------------------------------ shell
    bar = T('top-bar')
    check(T('chapter-select').count() == 1 and T('chapter-select').input_value() == 'ch2', 'top bar: chapter selector dropdown on the left')
    box = lambda t: T(t).bounding_box()
    check(box('chapter-select')['x'] < 500 and all(box('nav-' + n)['x'] > 700 for n in ('vault', 'read', 'io', 'settings')), 'top bar: Reference Library, Read Mode, Import / Export and API Settings sit on the right')
    check(bar.bounding_box()['height'] <= 48, 'top bar is slim (%d px)' % bar.bounding_box()['height'])
    labels = [t.strip() for t in T('stepper').locator('button > span:first-child').all_inner_texts()]
    check(labels == ['1. Story Break', '2. Step Outline', '3. Functional Pass', '4. Script Draft', '5. Polish & QA'], 'stepper: five tabs in order %s' % labels)
    check(T('stepper').bounding_box()['y'] >= bar.bounding_box()['y'] + bar.bounding_box()['height'] - 1, 'stepper sits directly below the top bar')
    check(pills(pg) == ['progress', 'locked', 'locked', 'locked', 'locked'], 'fresh chapter pills: In Progress, then Locked x4 %s' % pills(pg))
    check(T('stage-break').count() == 1 and T('stage-outline').count() == 0, 'the workspace shows one stage only')
    check(T('stage-break').locator('select').count() == 0 and 'Map' not in T('stage-break').inner_text(), 'Stage 1 has no location or formatting controls')

    # ------------------------------------------------------------------ gating
    T('step-outline').click(); pg.wait_for_timeout(200)
    check(T('stage-outline').count() == 1 and T('stage-break').count() == 0, 'clicking a tab switches the whole workspace')
    check(T('generate-outline').is_disabled() and 'Stage 1 (Story Break) is not approved' in T('gate-banner').inner_text(), 'Stage 2 cannot generate before Stage 1 is approved')
    T('step-draft').click(); pg.wait_for_timeout(200)
    check('not approved' in T('gate-banner').inner_text(), 'Stage 4 shows why it is closed')
    T('step-break').click(); pg.wait_for_timeout(200)

    # ------------------------------------------------------------------ Stage 1
    T('generate-beats').click(); pg.wait_for_timeout(400)
    check('Chapter Arc Goal is empty' in error(pg) and len(m.reqs) == 0, 'Stage 1 stops when the Chapter Arc Goal is empty')
    T('pull-thread').click(); pg.wait_for_timeout(150)
    check('Lemon on a branch' in T('arc-goal').input_value(), 'Pull from Story Thread fills the arc goal with this chapter\'s lines of story-thread.md (code, no model call)')
    T('arc-goal').fill('Tom flies home to Los Angeles and finds purple smog on his street.')
    T('generate-beats').click(); pg.wait_for_timeout(400)
    check("Tom's ending location is empty" in error(pg) and len(m.reqs) == 0, 'Stage 1 stops when the Prior Chapter Ending State is empty: ' + error(pg)[:90])
    check(T('prior-location').count() == 0, 'the Prior Chapter Ending State strip starts collapsed')
    T('prior-toggle').click()
    T('prior-location').fill('Long Island, The Square'); T('prior-hook').fill('TNB texted Tom to come to the loft'); T('prior-party').fill('Tom')
    T('prior-known').fill('A dragonfly is frozen in an orange cube by the pond.')
    T('generate-beats').click(); idle(pg)
    s1 = m.of('[STAGE 1: STORY BREAK]')[0]['prompt']
    check(T('beat-card').count() == 15 and 'Removed 1 in-transit beat' in toast(pg), 'Generate Beats: 15 cards, the airplane beat stripped (%s)' % toast(pg))
    check('TNB texted Tom to come to the loft' in s1 and 'Long Island, The Square' in s1 and 'purple smog on his street' in s1 and 'Tom and TNB do NOT live together' in s1, 'Stage 1 sends the prior ending state, the arc goal and the world-state facts')
    check('14 to 18' in s1 and 'IN-TRANSIT BAN' in s1 and 'NO CLUMPED JOINS' in s1 and 'HANDOFF CONTINUITY' in s1 and 'ZERO dialogue' in s1, 'Stage 1 rules are in the prompt')
    check('INDEX-CARD FORMAT' in s1 and 'a header of 3 to 6 words' in s1 and '1 or 2 terse bullets of at most 20 words' in s1 and 'NEVER a paragraph' in s1, 'Stage 1 asks for index cards: a 3 to 6 word header and 1 to 2 terse bullets')
    heads = [h.input_value() for h in T('beat-header').all()]
    check(len(heads) == 15 and heads[0] == 'Tom reaches the loft' and all(heads) and T('beat-bullet').count() == 15, 'every card shows a bold header and its bullet (no paragraphs)')
    check('font-bold' in T('beat-header').first.get_attribute('class'), 'the header is bold')
    c0 = T('beat-card').nth(0); c1 = T('beat-card').nth(1)
    check(c0.get_by_test_id('beat-join-chip').all_inner_texts() == ['TNB'] and c1.get_by_test_id('beat-join-none').count() == 1, 'Party Join: the card shows who joins (TNB on card 1), None by default')
    check('### 2.1 Tom' not in s1 and 'PLAYABLE MAPS' not in s1 and len(s1) < 8000, 'Stage 1 sends no vault dump (%d chars)' % len(s1))
    # Text selection (Tom 12-08): the card itself is not draggable, so a click, double click or triple click in a text box works like a normal editor.
    check(T('beat-card').nth(0).get_attribute('draggable') in (None, 'false'), 'a card is not draggable as a whole (it would block text selection)')
    bx = T('beat-bullet').nth(0); orig = bx.input_value(); bx.fill('alpha beta gamma\ndelta epsilon'); bx.click()
    sel = lambda: pg.evaluate("() => { const e = document.activeElement; return e.value.slice(e.selectionStart, e.selectionEnd); }")
    bx.dblclick(position={'x': 12, 'y': 10}); check(sel().strip() == 'alpha', 'double click selects a word in a text box: %r' % sel())
    pos = pg.evaluate("() => document.activeElement.selectionStart")
    bx.click(position={'x': 60, 'y': 10}); check(pg.evaluate("() => document.activeElement.selectionStart") == pg.evaluate("() => document.activeElement.selectionEnd") and pg.evaluate("() => document.activeElement.selectionStart") != pos, 'a click moves the cursor')
    bx.click(click_count=3, position={'x': 12, 'y': 10}); check(sel().startswith('alpha beta gamma'), 'triple click selects the line or paragraph: %r' % sel())
    hd = T('beat-header').nth(0); hv = hd.input_value(); hd.dblclick(); check(len(sel().strip()) > 0 and sel().strip() in hv, 'double click selects a word in the header box: %r' % sel())
    bx.fill(orig)
    T('beat-grip').nth(2).drag_to(T('beat-card').nth(0), target_position={'x': 300, 'y': 20}); pg.wait_for_timeout(250)
    dragged = T('beat-bullet').nth(0).input_value()
    check('number 3' in dragged, 'cards reorder by drag and drop: %s' % dragged[:40])
    T('beat-down').nth(0).click(); T('beat-down').nth(1).click(); pg.wait_for_timeout(150)
    check('loft' in T('beat-bullet').nth(0).input_value() and 'number 3' in T('beat-bullet').nth(2).input_value(), 'and by the arrows')
    T('beat-bullet').nth(1).fill('Tom and TNB walk the block and find the smog is thickest by the lemon tree.')
    T('add-beat').click(); T('beat-header').nth(15).fill('A last card'); T('beat-bullet').nth(15).fill('A last beat added by hand.')
    check(T('beat-card').count() == 16, '+ Add Beat adds a card')
    T('beat-up').nth(15).click(); pg.wait_for_timeout(150)
    check(T('beat-bullet').nth(14).input_value() == 'A last beat added by hand.', 'cards reorder')
    T('beat-delete').nth(14).click(); pg.wait_for_timeout(150)
    check(T('beat-card').count() == 15, 'cards delete')

    # names in the prose never raise a join warning; Party Join is a field
    c2 = T('beat-card').nth(2)
    c2.get_by_test_id('beat-bullet').fill('Olivia, TNB, Grace and Rose all join Tom on the porch and recruit Bobby to carry the cooler.'); pg.wait_for_timeout(150)
    check(c2.get_by_test_id('beat-warning').count() == 0 and c2.get_by_test_id('beat-error').count() == 0 and c2.get_by_test_id('exception-note').count() == 0, 'a card that only mentions several characters shows no warning')
    c2.get_by_test_id('beat-bullet').fill('Story moment number 3 happens and something changes.')
    c11 = T('beat-card').nth(11)
    c11.get_by_test_id('beat-join-add').select_option('Olivia'); pg.wait_for_timeout(100)
    check(c11.get_by_test_id('beat-join-chip').all_inner_texts() == ['Olivia'] and c11.get_by_test_id('exception-note').count() == 0, 'selecting 1 character in Party Join shows no warning')
    c11.get_by_test_id('beat-join-add').select_option('Bobby'); pg.wait_for_timeout(100)
    note = c11.get_by_test_id('exception-note')
    check(note.count() == 1 and 'Multiple party joins on one card' in note.inner_text() and 'amber' in note.get_attribute('class'), 'selecting 2 triggers the yellow warning "Multiple party joins on one card"')
    T('approve-break').click(); pg.wait_for_timeout(200)
    check('Beat 12: Multiple party joins on one card' in error(pg) and pills(pg)[0] == 'progress', 'until it is allowed, the warning blocks approval: ' + error(pg)[:100])
    c11.get_by_test_id('allow-exception').click(); pg.wait_for_timeout(150)
    check(c11.get_by_test_id('exception-note').count() == 0 and 'Exception Approved' in c11.get_by_test_id('exception-pill').inner_text(), 'Allow Exception: one click, the warning becomes an Exception Approved pill')
    c11.get_by_test_id('undo-exception').click(); pg.wait_for_timeout(150)
    check(c11.get_by_test_id('exception-note').count() == 1 and c11.get_by_test_id('exception-pill').count() == 0, 'Undo brings the warning back')
    c11.get_by_test_id('allow-exception').click(); pg.wait_for_timeout(150)

    # Split: one dense card becomes two in one click
    c14 = T('beat-card').nth(14)
    c14.get_by_test_id('beat-header').fill('Leash handoff'); c14.get_by_test_id('beat-bullet').fill('Tom knocks on the door and Olivia hands him the leash before he can say hello.')
    c14.get_by_test_id('beat-split').click(); pg.wait_for_timeout(200)
    check(T('beat-card').count() == 16 and T('beat-bullet').nth(14).input_value() == 'Tom knocks on the door' and T('beat-bullet').nth(15).input_value() == 'Olivia hands him the leash before he can say hello.', 'Split: one click turns a dense card into two (%r / %r)' % (T('beat-bullet').nth(14).input_value(), T('beat-bullet').nth(15).input_value()))
    check(T('beat-header').nth(14).input_value() == 'Leash handoff' and T('beat-header').nth(15).input_value() != '', 'both halves have a header')
    box_s = T('beat-split').nth(14).bounding_box(); box_d = T('beat-delete').nth(14).bounding_box(); box_u = T('beat-up').nth(14).bounding_box()
    check(box_u['x'] < box_s['x'] < box_d['x'] and abs(box_s['y'] - box_d['y']) < 12, 'the Split button sits with the move and delete icons')
    T('beat-delete').nth(15).click(); pg.wait_for_timeout(150)
    T('beat-bullet').nth(14).fill('Story moment number 15 happens and something changes.')
    pg.screenshot(path=SHOTS + '/studio-1-break.png')
    T('approve-break').click(); pg.wait_for_timeout(250)
    check(pills(pg)[:2] == ['approved', 'progress'] and T('beat-bullet').first.is_disabled() and T('generate-beats').is_disabled(), 'Approve & Lock Story Break: pill Approved, cards locked, Stage 2 opens: ' + error(pg)[:80])

    # ------------------------------------------------------------------ Stage 2
    T('step-outline').click(); pg.wait_for_timeout(200)
    T('generate-outline').click(); idle(pg)
    s2 = m.of('[STAGE 2: STEP OUTLINE]')[0]['prompt']
    check(T('ledger-row').count() == 15 and T('ledger-missing').count() == 0, 'Generate Outline: 15 rows for 15 beats (1 to 1)')
    check(pg.locator('[data-testid=stage-outline] table').count() == 0 and T('scene-cards').count() == 1, 'Stage 2 is a vertical stack of Scene Cards, not a table')
    r0 = T('ledger-row').nth(0); r1 = T('ledger-row').nth(1); r2 = T('ledger-row').nth(2)
    hb = r0.get_by_test_id('card-header').bounding_box(); bb = r0.get_by_test_id('row-beat').bounding_box(); cb = r0.bounding_box()
    check(hb['y'] < bb['y'] and bb['width'] > cb['width'] * 0.9, 'a card has a header bar on top and a full-width body under it')
    check('ch2_s1' in r0.get_by_test_id('card-header').inner_text() and 'font-bold' in r0.get_by_test_id('row-title').get_attribute('class') and r0.get_by_test_id('row-title').inner_text() == 'Scene 1', 'header left: Scene ID and the bold Scene Title')
    check('lofts' in r0.get_by_test_id('row-map').inner_text() and "TNB's Loft" in r0.get_by_test_id('row-map').inner_text() and r0.get_by_test_id('row-cast').inner_text().strip() == 'Tom, TNB' and r0.get_by_test_id('row-budget').inner_text().strip() == '2 to 4 lines', 'header right: pills for Map Room, Cast names and Line Budget')
    tb = r0.get_by_test_id('row-title').bounding_box(); mb = r0.get_by_test_id('row-map').bounding_box()
    check(tb['x'] < mb['x'], 'title on the left, metadata pills on the right')
    check(r0.get_by_test_id('row-join').inner_text().strip() == 'TNB' and r1.get_by_test_id('row-join').count() == 0, 'the Party Join pill shows only when someone joins')
    check(r2.get_by_test_id('row-join').count() == 0 and T('ledger-row').nth(11).get_by_test_id('row-join').inner_text().strip() == 'Olivia, Bobby', 'the Join comes from the beat card (the model wrote Olivia on row 3; it is ignored)')
    check(T('ledger-row').nth(11).get_by_test_id('row-exception').count() == 1, 'the card with the approved multi-join shows Exception Approved')
    body = r1.get_by_test_id('row-beat')
    check('thickest by the lemon tree' in body.inner_text() and 'MODEL-WRITTEN' not in T('scene-cards').inner_text() and body.locator('li').count() == 1, 'the body is the beat card\'s own terse bullets')
    check(body.locator('ul').evaluate('e => getComputedStyle(e).maxWidth') != 'none' and body.locator('ul').bounding_box()['width'] > 420, 'the bullets get a comfortable reading measure')
    check(r0.get_by_test_id('row-wayfinding').count() == 0 and 'jpark' in r2.get_by_test_id('row-wayfinding').inner_text() and r2.get_by_test_id('row-wayfinding').bounding_box()['y'] > r2.get_by_test_id('row-beat').bounding_box()['y'], 'the Wayfinding footer shows only when the player moves maps')
    t5 = T('ledger-row').nth(4).get_by_test_id('row-budget')
    check(t5.get_attribute('data-turning') == 'true' and 'Turning Point' in t5.inner_text() and 'amber' in t5.get_attribute('class') and 'amber' not in r0.get_by_test_id('row-budget').get_attribute('class'), 'an active Turning Point gets a distinct badge')
    check('`' not in s2 and 'lofts | TNB\'s Loft | Los Angeles | used by this chapter' in s2 and 'thickest by the lemon tree' in s2 and 'Tom and TNB do NOT live together' in s2, 'Stage 2 sends the locked beats, the playable map list and the world-state facts')
    check('### 2.1 Tom' not in s2 and 'The Brief' not in s2, 'Stage 2 sends no comedy bible or canon')
    way = T('row-wayfinding').all_inner_texts()
    check(len(way) == 4 and 'jpark' in way[0] and 'tomhouse' in way[1], 'wayfinding is chained in code to the next row\'s map: %s' % way[:2])
    bud = [x.strip() for x in T('row-budget').all_inner_texts()]
    check('7 to 8' in bud[4] and bud[9] == '5 to 6 lines' and bud[7] == '5 to 6 lines' and bud[0] == '2 to 4 lines', 'budgets: one 7 to 8 turning point, the second one the model asked for lowered to 5 to 6')
    T('ledger-row').nth(3).click(); pg.wait_for_timeout(300)
    check(T('state-drawer').count() == 1, 'clicking a row opens the State Drawer')
    check("lofts (TNB's Loft)" in T('state-in-location').inner_text() and 'jpark (Jefferson Park)' in T('state-out-location').inner_text(), 'drawer: location carried in from row 3, carried out from row 4')
    check(T('state-in-party').inner_text() == 'Tom, TNB', 'drawer: the row 1 join is in the party carried in')
    kin = T('state-in-known').inner_text(); kout = T('state-out-known').inner_text()
    check('dragonfly' in kin and 'Fact 3 is now known.' in kin and 'Fact 4' not in kin and 'Fact 4 is now known.' in kout, 'drawer: known facts chain row to row')
    pg.screenshot(path=SHOTS + '/studio-2-drawer.png')
    T('regenerate-row').click(); idle(pg)
    check(len(m.of('[STAGE 2: REGENERATE ROW]')) == 1 and 'Regenerated 4' in T('ledger-row').nth(3).inner_text(), 'Regenerate Row rewrites that row only')
    check(T('edit-join').inner_text().strip() == 'None' and T('edit-join').evaluate('e => e.tagName') == 'DIV', 'the drawer shows Party Join read-only (it is set on the beat card)')
    for tid in ('edit-who', 'edit-facts', 'edit-leaves', 'edit-beat', 'edit-map', 'state-in', 'state-out'):
        check(T(tid).count() == 1, 'the drawer still has ' + tid)
    # Map Room picker: grouped by category and subcategory, searchable, one pick sets the row's map
    before = T('edit-map').get_attribute('data-value')
    T('edit-map').click(); pg.wait_for_timeout(150)
    check(T('map-picker-panel').count() == 1 and T('map-cat').count() >= 3, 'Map Room opens a panel with categories')
    check(T('map-option').count() < 40, 'Map Room opens mostly folded, not as one long list (%d rooms shown)' % T('map-option').count())
    T('map-cat').first.locator('button').first.click(); pg.wait_for_timeout(100)
    T('map-search').fill('tower'); pg.wait_for_timeout(150)
    ids = [e.get_attribute('data-id') for e in T('map-option').all()]
    check('towerlobby' in ids and 'tower' in ids and 'town' not in ids and 'bakery' not in ids, 'Map Room search finds rooms across categories and unfolds them')
    pg.screenshot(path=SHOTS + '/studio-2-mappicker.png')
    T('map-search').fill('Kettle'); pg.wait_for_timeout(150)
    T('map-option').first.click(); pg.wait_for_timeout(200)
    check(T('map-picker-panel').count() == 0 and T('edit-map').get_attribute('data-value') == 'tea', 'picking a room closes the panel and sets the map')
    check('Long Island' in T('edit-map').inner_text() and 'Shops and cafes' in T('edit-map').inner_text(), 'the picker shows the chosen room\'s category and subcategory')
    T('edit-map').click(); pg.wait_for_timeout(150)
    check(T('map-option').filter(has_text='Kettle Cottage').count() == 1, 'reopening shows the chosen room\'s subcategory unfolded')
    T('map-search').fill('zzzz'); pg.wait_for_timeout(100)
    check('No room matches' in T('map-picker-panel').inner_text(), 'a search with no match says so')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    check(T('map-picker-panel').count() == 0, 'Escape closes the picker')
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(250)
    T('edit-map').scroll_into_view_if_needed(); T('edit-map').click(); pg.wait_for_timeout(200)
    pb = T('map-picker-panel').bounding_box()
    check(pb is not None and pb['x'] >= 0 and pb['x'] + pb['width'] <= 391, 'phone width: the picker panel fits the screen %s' % pb)
    check(pg.evaluate('document.documentElement.scrollWidth') <= 391, 'phone width: no sideways scroll with the picker open')
    pg.screenshot(path=SHOTS + '/studio-2-mappicker-phone.png')
    pg.keyboard.press('Escape'); pg.set_viewport_size({'width': 1440, 'height': 900}); pg.wait_for_timeout(250)
    if before != 'tea':
        T('edit-map').click(); pg.wait_for_timeout(100)
        T('map-none').click() if not before else T('map-search').fill(before)
        if before: T('map-option').first.click()
        pg.wait_for_timeout(150)
    T('turning-point').check(); pg.wait_for_timeout(150)
    T('state-drawer').locator('button[aria-label=Close]').click(); pg.wait_for_timeout(200)
    bud = [x.strip() for x in T('row-budget').all_inner_texts()]
    check('Turning Point' in bud[3] and 'Turning Point' in bud[4] and T('ledger-row').nth(4).get_by_test_id('row-needs-exception').count() == 1, 'a second Chapter Turning Point is allowed to be set; the extra one is marked Needs a decision')
    T('approve-outline').click(); pg.wait_for_timeout(200)
    check('More than one Chapter Turning Point' in error(pg) and pills(pg)[1] == 'progress', 'it blocks Stage 2 approval until it is allowed')
    T('ledger-row').nth(4).click(); pg.wait_for_timeout(250)
    check('More than one Chapter Turning Point' in T('state-drawer').get_by_test_id('exception-note').inner_text(), 'the drawer shows the overridable warning')
    T('state-drawer').get_by_test_id('allow-exception').click(); pg.wait_for_timeout(150)
    check(T('state-drawer').get_by_test_id('exception-pill').count() == 1 and T('state-drawer').get_by_test_id('exception-note').count() == 0, 'Allow Exception stores it on the scene, with an Exception Approved pill and Undo')
    T('state-drawer').locator('button[aria-label=Close]').click(); pg.wait_for_timeout(150)
    T('ledger-row').nth(11).click(); pg.wait_for_timeout(250)
    check(T('edit-join').inner_text().strip() == 'Olivia, Bobby' and 'Olivia' in T('state-out-party').inner_text() and 'Bobby' in T('state-out-party').inner_text() and T('state-drawer').get_by_test_id('exception-pill').count() == 1, 'the multi-join card: both join the party carried out, exception shown in the drawer')
    T('state-drawer').locator('button[aria-label=Close]').click(); pg.wait_for_timeout(150)
    pg.screenshot(path=SHOTS + '/studio-2-outline.png', full_page=False)
    T('approve-outline').click(); pg.wait_for_timeout(250)
    check(pills(pg)[:3] == ['approved', 'approved', 'progress'], 'Approve & Lock Step Outline: %s' % error(pg)[:120])

    # ------------------------------------------------------------------ Stage 3
    T('step-functional').click(); pg.wait_for_timeout(200)
    T('generate-summaries').click(); idle(pg)
    s3 = m.of('[STAGE 3: FUNCTIONAL PASS]')[0]['prompt']
    check(T('summary-item').count() == 15 and 'settle what scene 7 is for' in T('summary-text').nth(6).inner_text(), 'Generate Summaries: one sentence per scene')
    check('LOCKED SCENE LEDGER' in s3 and 'Exactly ONE plain-English sentence' in s3 and 'HARD WORLD-STATE FACTS' not in s3 and '### 2.1 Tom' not in s3, 'Stage 3 sends only the locked ledger')
    check("LOFTS (TNB'S LOFT)" in T('summary-item').first.inner_text().upper(), 'each item is headed by its Map Room')
    T('summary-text').nth(1).click(); T('summary-input').fill('Tom learns the smog is thickest by the lemon tree.'); T('summary-save').click(); pg.wait_for_timeout(150)
    check('lemon tree' in T('summary-text').nth(1).inner_text(), 'click-to-edit a summary inline')
    T('summary-item').nth(2).hover(); T('regenerate-summary').nth(2).click(); idle(pg)
    check(len(m.of('[STAGE 3: FUNCTIONAL PASS]')) == 2 and m.of('[STAGE 3: FUNCTIONAL PASS]')[1]['prompt'].count('--- SCENE ') == 1, 'per-scene regenerate sends that one scene')
    pg.screenshot(path=SHOTS + '/studio-3-functional.png')
    T('approve-functional').click(); pg.wait_for_timeout(250)
    check(pills(pg) == ['approved', 'approved', 'approved', 'progress', 'locked'], 'Approve & Lock Functional Pass opens Stage 4: %s' % pills(pg))

    # ------------------------------------------------------------------ Stage 4
    T('step-draft').click(); pg.wait_for_timeout(200)
    check(T('rail-scene').count() == 15 and all(x == 'empty' for x in [r.get_attribute('data-status') for r in T('rail-scene').all()]), 'left rail lists every scene, all Empty')
    T('anim-note').locator('summary').click(); T('anim-note-input').fill(NOTE + ' pan left')
    T('draft-next-3').click(); idle(pg)
    d = m.of('[STAGE 4: SCRIPT DRAFT]')
    st = [r.get_attribute('data-status') for r in T('rail-scene').all()]
    check(len(d) == 3 and st[:4] == ['drafted', 'drafted', 'drafted', 'empty'], 'Draft Next 3 drafts three scenes in order')
    toks = [len(x['prompt']) // 4 + 1 for x in d]
    END_SYS = 'Return strict JSON only, matching the schema, with one entry per line you are asked to write.'
    ctx_toks = [len(x['prompt'].split(END_SYS, 1)[-1]) // 4 + 1 for x in d]
    check(all(t < 5000 for t in ctx_toks) and all(t < 5500 for t in toks), 'every Writer call carries under 5,000 tokens of micro-context %s, under 5,500 with the fixed Writer rules %s' % (ctx_toks, toks))
    check('first scene of the chapter' in d[0]['prompt'] and "TNB: Huh. It's been like that since Tuesday, babe." in d[1]['prompt'] and "Tom: I'm going to pretend that's a normal sentence." in d[1]['prompt'] and 'purple in ch2_s1' not in d[1]['prompt'], 'each scene gets the final 2 spoken lines of the scene before it, and only those')
    hosted = lambda n: open(os.path.join(ROOT, 'script-studio/reference-vault', n), encoding='utf-8').read()
    probes = {n: [l[:70] for l in hosted(n).split('\n') if len(l) > 90][5:40] for n in ('story-thread.md', 'bestiary-v11.md', 'battle-spec-v11.md')}
    check(not any(pr in x['prompt'] for x in d for prs in probes.values() for pr in prs), 'no Writer call carries story-thread, bestiary or battle spec text')
    check(all('### 2.1 Tom' in x['prompt'] and '### 2.7 TNB' in x['prompt'] and '### 2.6 Boppy' not in x['prompt'] and '### 2.2 Grace' not in x['prompt'] for x in d), 'only the speakers in the scene get a profile')
    check(all('Tom and TNB do NOT live together' in x['prompt'] and 'Humor density' in x['prompt'] for x in d), 'world-state facts and comedy dials ride along')
    check(not any(NOTE in x['prompt'] for x in m.reqs), 'the Custom Animation Note is never sent to the model')
    check(all(x['model'] == 'gemini-4-neon' for x in d) and m.of('[STAGE 2: STEP OUTLINE]')[0]['model'] == 'gemini-4-carbon', 'Writer model drafts, the planner model outlines')
    T('rail-scene').first.click(); pg.wait_for_timeout(200)
    check(T('line-card').count() == 3 and 'ACTION' not in T('dialogue-stack').inner_text().upper().replace('REACTION', ''), 'the action line the model wrote was dropped: spoken lines only')
    check(T('budget-counter').inner_text().strip() == '3 of 4 lines', 'Line Budget counter reads "3 of 4 lines"')
    check("LOFTS (TNB'S LOFT)" in T('ctx-map').inner_text().upper() and 'scene 1 is for' in T('ctx-summary').inner_text(), 'context header: Map Room and the locked summary')
    check(T('scene-room').locator('[data-testid=line-card]').count() == 3 and T('stage-draft').get_by_text('Punch').count() == 0 and T('stage-draft').get_by_text('Audit').count() == 0, 'no audit or punch-up tools on the drafting screen')
    T('inspect-payload').click(); pg.wait_for_timeout(300)
    ptxt = T('payload-text').inner_text(); ptok = int(T('payload-tokens').inner_text().replace(',', ''))
    wtok = int(re.search(r'Writer request ([\d,]+) tokens', T('payload-cache').inner_text()).group(1).replace(',', ''))
    check(ptok < 5000 and '[STAGE 4: SCRIPT DRAFT]' in ptxt and ptxt.startswith('You are the dialogue writer') and abs(wtok - toks[0]) < 60, 'Inspect Payload shows the exact Writer request, the micro-context token count (%d) and the whole request count (%d vs %d sent)' % (ptok, wtok, toks[0]))
    check(len(T('payload-sections').locator('li').all()) == 7, 'payload drawer lists each part with its size')
    pg.screenshot(path=SHOTS + '/studio-4-payload.png')
    T('payload-drawer').locator('button[aria-label=Close]').click(); pg.wait_for_timeout(200)
    # Rewrite Direction: chips, the limit of 3, opposites, the note, Clear, and what is sent
    dpills = T('dir-pill')
    on = lambda: [x.get_attribute('data-pill') for x in dpills.all() if x.get_attribute('aria-pressed') == 'true']
    chip = lambda k: T('rewrite-direction').locator('[data-pill=%s]' % k)
    check(dpills.count() == 9 and T('dir-note').get_attribute('placeholder') == 'e.g., Only Tom is stressed here; cut the pottery joke.' and T('dir-clear').is_disabled(), 'Rewrite Direction bar: 9 chips, the note box with its placeholder, Clear closed while nothing is set')
    for k in ('funnier', 'drier', 'warmer'): chip(k).click()
    chip('snappier').click(); pg.wait_for_timeout(100)
    check(on() == ['funnier', 'drier', 'warmer'] and T('dir-hint').count() == 1 and T('dir-count').inner_text().startswith('3 of 3'), 'a fourth chip is refused with a hint: %s' % on())
    chip('drier').click(); chip('happy').click(); chip('sad').click(); pg.wait_for_timeout(100)
    check(on() == ['funnier', 'warmer', 'sad'], 'Sad / Tender turns off Happy / Playful: %s' % on())
    T('dir-note').fill('Only Tom is stressed here; cut the pottery joke.')
    T('rewrite-direction').scroll_into_view_if_needed(); pg.screenshot(path=SHOTS + '/studio-4-direction.png')
    T('rail-scene').nth(1).click(); pg.wait_for_timeout(150)
    check(on() == [], 'the next scene has its own, empty direction')
    T('rail-scene').first.click(); pg.wait_for_timeout(150)
    check(on() == ['funnier', 'warmer', 'sad'] and T('dir-note').input_value().startswith('Only Tom is stressed'), 'the scene keeps its chips and note when you come back')
    T('inspect-payload').click(); pg.wait_for_timeout(300)
    dtx = T('payload-direction').inner_text()
    check('Funnier, Warmer, Sad / Tender' in dtx and 'Only Tom is stressed here; cut the pottery joke.' in dtx and 'NEVER apply scene-level tone or sentiment chips uniformly' in dtx, 'Inspect Payload shows the chips, the note and the Character-Filter Rule')
    check(T('payload-text').inner_text().find('DIRECTOR REWRITE DIRECTION') < T('payload-text').inner_text().find('SCENE LEDGER ROW') and len(T('payload-sections').locator('li').all()) == 8, 'the direction is the first thing sent (8 parts now)')
    T('payload-drawer').locator('button[aria-label=Close]').click(); pg.wait_for_timeout(200)
    # Delivery Lens: Auto by default, a preset, a custom type, reset, and what is sent
    check(T('line-lens').count() == 3 and all(T('line-lens').nth(i).input_value() == 'auto' for i in range(3)) and 'Auto (Character Default)' in T('line-lens').first.inner_text(), 'every dialogue line has a Delivery Lens, Auto (Character Default) by default')
    check(T('line-lens').first.locator('option').count() == 15, 'Auto, thirteen archetypes and Custom...: %d options' % T('line-lens').first.locator('option').count())
    T('line-lens').nth(0).select_option('rose'); T('line-lens').nth(1).select_option('custom'); pg.wait_for_timeout(100)
    T('line-lens-custom').fill('tired NY deli regular'); pg.wait_for_timeout(100)
    check(T('line-lens-custom').count() == 1 and T('line-lens-reset').count() == 2, 'Custom... opens a text box, and a non-Auto lens shows a reset')
    T('rail-scene').nth(1).click(); pg.wait_for_timeout(150); T('rail-scene').first.click(); pg.wait_for_timeout(150)
    check(T('line-lens').nth(0).input_value() == 'rose' and T('line-lens-custom').input_value() == 'tired NY deli regular', 'the lenses are still there when you come back to the scene')
    T('inspect-payload').click(); pg.wait_for_timeout(300)
    rt = T('payload-routing').inner_text()
    check('Sentiment-to-Comp routing' in rt and 'Larry David cadence' in rt and 'Cadence-Not-Impersonation Rule' in rt and 'zero exclamation marks' in rt, 'Inspect Payload shows the sentiment-to-comp rule and the Cadence-Not-Impersonation Rule')
    check(T('payload-lens').count() == 2 and 'David Rose' in T('payload-lens').nth(0).inner_text() and 'Custom: tired NY deli regular' in T('payload-lens').nth(1).inner_text(), 'Inspect Payload lists the per-line Delivery Lens overrides')
    check('CADENCE-NOT-IMPERSONATION RULE' in T('payload-text').inner_text() and 'DELIVERY ROUTING' in T('payload-text').inner_text(), 'the routing rules are in the text that is sent')
    pg.screenshot(path=SHOTS + '/studio-4-lens.png')
    T('payload-drawer').locator('button[aria-label=Close]').click(); pg.wait_for_timeout(200)
    T('line-text').nth(2).fill('x' * 120); pg.wait_for_timeout(100)
    check('120 / 115' in T('char-count').nth(2).inner_text() and 'rose' in T('char-count').nth(2).get_attribute('class'), 'live character count badge turns red past 115')
    T('line-text').nth(2).fill("I'm keeping this one exactly as it is.")
    T('line-lock').nth(2).click(); pg.wait_for_timeout(100)
    check(T('draft-scene').is_disabled(), 'Draft Scene is closed while a line is locked')
    T('rewrite-unlocked').click(); idle(pg)
    texts = [T('line-text').nth(i).input_value() for i in range(3)]
    check(texts == ['Rewritten line 1, fresh and short.', 'Rewritten line 2, fresh and short.', "I'm keeping this one exactly as it is."], 'Rewrite Unlocked Lines rewrites open lines and never touches a locked one: %s' % texts)
    check('L3 [LOCKED]' in m.of('[STAGE 4: REWRITE UNLOCKED LINES]')[0]['prompt'], 'the rewrite call marks locked lines')
    rwp = m.of('[STAGE 4: REWRITE UNLOCKED LINES]')[0]['prompt']
    check('PER-LINE DELIVERY LENS OVERRIDES' in rwp and '- L1 (' in rwp and 'David Rose archetype' in rwp and 'this delivery type: "tired NY deli regular"' in rwp and '- L3 (' not in rwp, 'the rewrite call carries a lens instruction for each open non-Auto line only')
    check('DIRECTOR REWRITE DIRECTION' in rwp and 'Warmer: Bring out genuine affection' in rwp and 'Character-Filter' not in rwp and 'individual personality, voice rules' in rwp, 'the rewrite call carries the chips, the note and the character-filter instruction')
    T('line-lens-reset').first.click(); pg.wait_for_timeout(100)
    check(T('line-lens').nth(0).input_value() == 'auto', 'the reset button puts a line back on Auto')
    T('dir-clear').click(); pg.wait_for_timeout(100)
    check(on() == [] and T('dir-note').input_value() == '' and T('dir-clear').is_disabled(), 'Clear resets the chips and the note')
    T('add-line').click(); pg.wait_for_timeout(100)
    T('line-text').nth(3).fill('Fine. Lemon tree it is.'); T('line-speaker').nth(3).fill('TNB')
    check(T('line-card').count() == 4 and T('line-emotion').nth(3).input_value() == 'none', 'a line can be added and edited by hand (speaker, emotion, text)')
    # a hand-written action line is a creative guardrail, not a hard lock
    T('add-action-line').click(); pg.wait_for_timeout(100)
    T('line-text').nth(4).fill('Tom squints at the hill.'); pg.wait_for_timeout(100)
    a5 = T('line-card').nth(4)
    check(a5.get_by_test_id('exception-note').count() == 1 and 'banned' in a5.get_by_test_id('exception-note').inner_text() and T('budget-counter').inner_text().strip() == '4 of 4 lines', 'a manual action line shows an overridable warning (it does not count as a spoken line)')
    pg.screenshot(path=SHOTS + '/studio-4-draft.png')
    T('lock-scene').click(); pg.wait_for_timeout(200)
    check(T('rail-scene').first.get_attribute('data-status') == 'locked' and T('line-text').first.is_disabled() and pills(pg)[4] == 'progress', 'Lock Scene: dot Locked, cards read-only, Stage 5 opens')
    T('rail-scene').nth(1).click(); pg.wait_for_timeout(120); T('lock-scene').click(); pg.wait_for_timeout(120)
    # scene 3 runs over its line budget, with the exception allowed in Stage 4
    T('rail-scene').nth(2).click(); pg.wait_for_timeout(120)
    T('add-line').click(); T('line-text').nth(3).fill("It's on the lemons too."); T('add-line').click(); T('line-text').nth(4).fill("Then we're following the lemons."); pg.wait_for_timeout(150)
    over = T('scene-room').locator('> [data-testid=exception-note]')
    check(T('budget-counter').inner_text().strip() == '5 of 4 lines' and over.count() == 1 and '5 spoken lines on a 2 to 4 line budget' in over.inner_text(), 'over the line budget: an overridable warning on the scene')
    over.get_by_test_id('allow-exception').click(); pg.wait_for_timeout(150)
    check(T('scene-exceptions').get_by_test_id('exception-pill').count() == 1 and T('scene-room').locator('> [data-testid=exception-note]').count() == 0, 'Allow Exception stores it on the scene (pill with Undo)')
    T('rewrite-unlocked').click(); idle(pg)
    rw = m.of('[STAGE 4: REWRITE UNLOCKED LINES]')[-1]['prompt']
    check('APPROVED EXCEPTION to run over it (it has 5)' in rw and 'runs 5 spoken lines, over its 2 to 4 line budget' in rw and 'Never undo, cut or "fix" one.' in rw and T('line-card').count() == 5, 'the Writer is told the approved exception and keeps all 5 lines')
    T('lock-scene').click(); pg.wait_for_timeout(120)

    # ------------------------------------------------------------------ Stage 5A
    T('step-polish').click(); pg.wait_for_timeout(200)
    check([t.strip()[:2] for t in T('polish-subnav').locator('button').all_inner_texts()] == ['5A', '5B', '5C'], 'Stage 5 has a 3-tab sub-navigation')
    errs0 = T('mech-error').all()
    check(len(errs0) == 1 and errs0[0].get_attribute('data-code') == 'ACTION_BAN' and errs0[0].get_attribute('data-overridable') == 'true' and 'ch2_s1' in T('mech-scene').inner_text(), '5A lists the unapproved action line as an overridable item; the approved line-budget exception of scene 3 is not listed')
    errs0[0].get_by_test_id('allow-exception').click(); pg.wait_for_timeout(200)
    check(T('all-clear').count() == 1 and T('mech-badge').inner_text().strip() == '0', 'Allow Exception in 5A: the item stops blocking, All Clear')
    appr = T('approved-exception').all_inner_texts()
    check(len(appr) == 4 and any('ch2_s1 L5' in x for x in appr) and any('ch2_s3' in x for x in appr) and any('Beat 12' in x for x in appr), '5A lists the approved exceptions (card, scenes, line), each with Undo: %s' % [x.replace('\n', ' ')[:40] for x in appr])
    [x for x in T('approved-exception').all() if 'ch2_s1 L5' in x.inner_text()][0].get_by_test_id('undo-exception').click(); pg.wait_for_timeout(200)
    check(T('all-clear').count() == 0 and T('mech-error').count() == 1, 'Undo makes it an open item again')
    T('mech-error').first.get_by_test_id('allow-exception').click(); pg.wait_for_timeout(200)
    check(T('all-clear').count() == 1, '5A shows All Clear when there are zero unapproved errors')
    before = len(m.reqs)
    T('step-draft').click(); T('rail-scene').nth(1).click(); T('lock-scene').click(); pg.wait_for_timeout(100)
    T('line-text').nth(0).fill('This line has an em dash — right here and it also runs on far too long for the dialogue box, well past the limit we allow.')
    T('line-speaker').nth(2).fill('TNB'); T('line-text').nth(2).fill('That is HUGE!')
    T('lock-scene').click(); pg.wait_for_timeout(100)
    T('step-polish').click(); pg.wait_for_timeout(200)
    codes = [e.get_attribute('data-code') for e in T('mech-error').all()]
    check(T('mech-scene').count() == 1 and 'ch2_s2' in T('mech-scene').inner_text(), '5A lists only the scene with hard errors')
    check(set(['LONG', 'EM_DASH', 'TNB_BANG', 'TNB_CAPS', 'SAME_SPEAKER']) <= set(codes), '5A flags over 115, em dash, TNB "!" and ALL-CAPS, same speaker twice: %s' % codes)
    check(all(e.get_attribute('data-overridable') == 'false' for e in T('mech-error').all()) and T('mech-list').get_by_test_id('allow-exception').count() == 0, 'engine and canon locks are hard red errors with no Allow Exception button')
    check(len(m.reqs) == before, '5A makes no model call')
    pg.screenshot(path=SHOTS + '/studio-5a.png')
    T('mech-text').nth(0).fill("Is that smog, or is the sky wearing eyeshadow?"); pg.wait_for_timeout(100)
    T('mech-speaker').last.fill('Tom'); T('mech-text').last.fill("I'd call that medium huge."); pg.wait_for_timeout(200)
    check(T('all-clear').count() == 1 and T('mech-badge').inner_text().strip() == '0', 'fixing the lines inline brings the list to zero: All Clear')

    # ------------------------------------------------------------------ Stage 5B
    T('sub-b').click(); pg.wait_for_timeout(200)
    badges = [x.strip().upper() for x in T('rail-badge').all_inner_texts()]
    check(badges[:4] == ['NOT AUDITED', 'NOT AUDITED', 'NOT AUDITED', 'NOT LOCKED'], '5B rail: a badge per scene %s' % badges[:4])
    T('polish-rail-scene').first.click(); T('run-audit').click(); idle(pg)
    a = m.of('[STAGE 5B: LOGIC AND CONTINUITY AUDIT]')[0]
    check('SCENE LEDGER ROW' in a['prompt'] and 'DRAFTED LINES' in a['prompt'] and 'Tom and TNB do NOT live together' in a['prompt'] and '### 2.1 Tom' not in a['prompt'] and 'FUNCTIONAL SUMMARY' not in a['prompt'] and 'Rewritten' in a['prompt'], '5B is stateless: ledger row, drafted lines and world-state facts only')
    check(a['model'] == 'gemini-4-carbon' and a['gc'].get('temperature') == 0.2, '5B runs on the audit model at 0.2')
    check('=== APPROVED EXCEPTIONS' in a['prompt'] and 'L5 is an action line written by hand and approved' in a['prompt'] and 'NEVER report an approved exception as a problem' in a['prompt'], 'the Logic Checker is told the approved exceptions and not to flag them')
    check(T('audit-badge').inner_text().strip().upper() == 'FAIL' and T('audit-issue').count() == 1 and 'do not live together' in T('audit-issue').inner_text() and 'PHYSICAL' in T('audit-issue').inner_text().upper(), '5B split view: Fail badge and the flagged issue beside the dialogue')
    pg.screenshot(path=SHOTS + '/studio-5b.png')
    T('fix-flagged').click(); idle(pg)
    f = m.of('[STAGE 5B: FIX FLAGGED ISSUES]')[0]['prompt']
    lines1 = [l['text'] for l in saved(pg)['chapters'][1]['scenes'][0]['lines']]
    check('do not live together' in f and 'L3 [LOCKED]' in f and lines1[2] == "I'm keeping this one exactly as it is." and lines1[1] == 'Rewritten line 2, fresh and short.', 'Fix Flagged Issues rewrites only unlocked lines')
    check('L5 [LOCKED: APPROVED EXCEPTION]' in f and lines1[4] == 'Tom squints at the hill.' and len(lines1) == 5, 'the fix never reverts or rewrites the approved action line')
    check(T('audit-badge').inner_text().strip().upper() == 'AUDIT AGAIN', 'after the fix the audit is marked to run again')
    T('run-audit').click(); idle(pg)
    check(T('audit-badge').inner_text().strip().upper() == 'PASS', 'the second audit passes')
    T('audit-all').click(); idle(pg)
    badges = [x.strip().upper() for x in T('rail-badge').all_inner_texts()]
    check(badges[:3] == ['PASS', 'PASS', 'PASS'], 'Audit All audits every locked scene')

    # ------------------------------------------------------------------ Stage 5C
    T('sub-c').click(); pg.wait_for_timeout(200)
    T('polish-rail-scene').nth(2).click(); pg.wait_for_timeout(150)
    orig = [l['text'] for l in saved(pg)['chapters'][1]['scenes'][2]['lines']]
    T('punch-scene').click(); idle(pg)
    c = m.of('[STAGE 5C: COMEDY AND WARMTH PUNCH-UP]')[0]['prompt']
    check('DRAFTED LINES' in c and '### 2.1 Tom' in c and '### 2.7 TNB' in c and '### 2.6 Boppy' not in c and 'SCENE LEDGER ROW' not in c and 'do NOT live together' not in c, '5C is stateless: drafted lines and the present speakers\' voice profiles only')
    check(T('punch-current').count() == 5 and T('punch-new').count() == 5 and 'Punched-up line 1' in T('punch-new').first.inner_text(), '5C shows Current Draft and Punched-Up Version side by side')
    check([l['text'] for l in saved(pg)['chapters'][1]['scenes'][2]['lines']] == orig, 'a punch-up never overwrites silently')
    pg.screenshot(path=SHOTS + '/studio-5c.png')
    T('keep-original').click(); pg.wait_for_timeout(150)
    check([l['text'] for l in saved(pg)['chapters'][1]['scenes'][2]['lines']] == orig and T('punch-new').count() == 0, 'Keep Original leaves the draft as it was')
    T('punch-scene').click(); idle(pg); T('accept-punch').click(); pg.wait_for_timeout(200)
    now = saved(pg)['chapters'][1]['scenes'][2]
    check([l['text'] for l in now['lines']] == ['Punched-up line %d with a little more snap.' % i for i in (1, 2, 3, 4, 5)] and [l['speaker'] for l in now['lines']] == ['Tom', 'TNB', 'Tom', 'TNB', 'Tom'] and hasattr(now.get('exceptions'), 'get') and now['exceptions'].get('LINE_BUDGET') and len(now['history']) >= 1, 'Accept Punch-Up replaces the words, keeps speakers and count, and keeps the old lines in history')

    # ------------------------------------------------------------------ non-destructive unlock and Out of Sync
    lines_before = [[l['text'] for l in s['lines']] for s in saved(pg)['chapters'][1]['scenes']]
    T('step-break').click(); T('unlock-break').click(); pg.wait_for_timeout(150)
    check(pills(pg)[0] == 'progress' and pills(pg)[3] != 'outofsync', 'Unlock to Edit reopens Stage 1 without flagging anything')
    T('beat-bullet').nth(1).fill('Tom and TNB find a frozen lemon on a branch instead.'); pg.wait_for_timeout(200)
    check(pills(pg)[1:4] == ['outofsync', 'outofsync', 'outofsync'], 'editing beat 2 turns Stages 2, 3 and 4 amber: %s' % pills(pg))
    T('approve-break').click(); pg.wait_for_timeout(150)
    T('step-outline').click(); pg.wait_for_timeout(200)
    sync = [r.get_attribute('data-sync') for r in T('ledger-row').all()]
    check(sync[1] == 'stale' and sync.count('stale') == 1 and T('row-outofsync').count() == 1, 'only the affected row is Out of Sync in Stage 2')
    T('step-functional').click(); pg.wait_for_timeout(150)
    check(T('summary-outofsync').count() == 1 and T('generate-summaries').is_disabled(), 'Stage 3: one summary flagged; generation is closed until Stage 2 is fixed')
    T('step-draft').click(); pg.wait_for_timeout(150)
    st = [r.get_attribute('data-status') for r in T('rail-scene').all()]
    check(st[:4] == ['locked', 'stale', 'locked', 'empty'], 'Stage 4: only scene 2 is Out of Sync %s' % st[:4])
    check([[l['text'] for l in s['lines']] for s in saved(pg)['chapters'][1]['scenes']] == lines_before, 'no drafted dialogue was deleted')
    T('rail-scene').nth(1).click(); pg.wait_for_timeout(150)
    check(T('draft-outofsync').count() == 1 and T('line-card').count() == 3, 'the scene keeps its lines and says why it is Out of Sync')
    pg.screenshot(path=SHOTS + '/studio-outofsync.png')
    # bring it back: only the affected row, summary and scene are written again
    n_out, n_row, n_fun = len(m.of('[STAGE 2: STEP OUTLINE]')), len(m.of('[STAGE 2: REGENERATE ROW]')), len(m.of('[STAGE 3: FUNCTIONAL PASS]'))
    T('step-outline').click(); T('unlock-outline').click(); pg.wait_for_timeout(100)
    T('generate-outline').click(); idle(pg)
    check(len(m.of('[STAGE 2: STEP OUTLINE]')) == n_out and len(m.of('[STAGE 2: REGENERATE ROW]')) == n_row + 1 and 'frozen lemon on a branch' in m.of('[STAGE 2: REGENERATE ROW]')[-1]['prompt'], 'Generate Outline rewrites only the Out of Sync row')
    check('Regenerated 2' in T('ledger-row').nth(1).inner_text() and T('row-outofsync').count() == 0, 'row 2 is back in step with its beat')
    T('approve-outline').click(); pg.wait_for_timeout(150)
    T('step-functional').click(); T('unlock-functional').click(); pg.wait_for_timeout(100)
    T('generate-summaries').click(); idle(pg)
    last = m.of('[STAGE 3: FUNCTIONAL PASS]')[-1]['prompt']
    check(len(m.of('[STAGE 3: FUNCTIONAL PASS]')) == n_fun + 1 and last.count('--- SCENE ') == 1 and '--- SCENE 2 ---' in last, 'Generate Summaries rewrites only the Out of Sync summary')
    T('approve-functional').click(); pg.wait_for_timeout(150)
    T('step-draft').click(); T('rail-scene').nth(1).click(); pg.wait_for_timeout(150)
    check(T('rail-scene').nth(1).get_attribute('data-status') == 'stale' and T('mark-draft-synced').count() == 1, 'the old lines of scene 2 wait for a decision: redraft, or keep them')
    T('mark-draft-synced').click(); pg.wait_for_timeout(150)
    check(pills(pg)[:4] == ['approved', 'approved', 'approved', 'progress'] and T('rail-scene').nth(1).get_attribute('data-status') == 'locked' and pills(pg)[4] == 'outofsync', 'keeping the lines clears the flag in Stage 4; Stage 5 asks for a new audit of that scene: %s' % pills(pg))
    T('step-outline').click(); T('unlock-outline').click(); T('ledger-row').nth(5).click(); pg.wait_for_timeout(200)
    T('edit-beat').fill('A beat rewritten by hand in the drawer.'); pg.wait_for_timeout(150)
    T('state-drawer').locator('button[aria-label=Close]').click(); T('approve-outline').click(); pg.wait_for_timeout(200)
    T('step-functional').click(); pg.wait_for_timeout(150)
    check(T('summary-outofsync').count() == 1 and pills(pg)[2] == 'outofsync', 'a hand edit of row 6 flags only summary 6')
    T('unlock-functional').click(); T('mark-summary-synced').click(); T('approve-functional').click(); pg.wait_for_timeout(200)
    check(pills(pg)[:3] == ['approved', 'approved', 'approved'], 'marking the summary up to date clears it')

    # deleting a beat whose scene has lines keeps the scene
    T('step-break').click(); T('unlock-break').click(); T('beat-delete').nth(2).click(); pg.wait_for_timeout(150)
    sv = saved(pg)['chapters'][1]
    check(T('beat-card').count() == 14 and len(sv['scenes']) == 15 and len(sv['scenes'][2]['lines']) == 5, 'deleting beat 3 keeps its drafted scene and lines')
    T('approve-break').click(); T('step-outline').click(); pg.wait_for_timeout(150)
    check(T('ledger-row').nth(2).get_attribute('data-sync') == 'orphan' and pills(pg)[1] == 'outofsync', 'the row shows Out of Sync until the user decides')
    T('unlock-outline').click(); T('ledger-row').nth(2).click(); pg.wait_for_timeout(200)
    T('restore-beat').click(); pg.wait_for_timeout(150)
    T('state-drawer').locator('button[aria-label=Close]').click(); T('approve-outline').click(); pg.wait_for_timeout(200)
    check(len(saved(pg)['chapters'][1]['pipeline']['beats']) == 15 and pills(pg)[:3] == ['approved', 'approved', 'approved'], 'Restore its beat card puts everything back in step: %s' % pills(pg))

    # ------------------------------------------------------------------ Edit | Read toggle and Copy on every stage
    pg.evaluate("() => { window.__copied = []; navigator.clipboard.writeText = (t) => { window.__copied.push(t); return Promise.resolve(); }; }")
    def copied(): return pg.evaluate('() => window.__copied[window.__copied.length - 1] || ""')
    def no_forms(): return pg.evaluate("() => document.querySelectorAll('[data-testid=read-doc] input, [data-testid=read-doc] select, [data-testid=read-doc] textarea, [data-testid=read-doc] button').length") == 0
    for st, mark in (('break', 'Chapter Arc Goal'), ('outline', 'State Carried Out'), ('functional', 'Tom and TNB settle what scene')):
        T('step-' + st).click(); pg.wait_for_timeout(150)
        check(T('mode-edit').count() == 1 and T('stage-' + st).count() == 1, 'Stage %s opens in Edit with the toggle at the top' % st)
        T('mode-read').click(); pg.wait_for_timeout(150)
        check(T('read-doc').count() == 1 and T('stage-' + st).count() == 0 and no_forms() and mark.lower() in T('read-doc').inner_text().lower(), 'Stage %s Read: a plain document with no inputs, dropdowns or buttons' % st)
        check(pg.evaluate("() => getComputedStyle(document.querySelector('[data-testid=read-doc]')).userSelect") != 'none', 'Stage %s Read text can be selected' % st)
        T('copy-text').click(); pg.wait_for_timeout(150)
        check(mark in copied() and T('copy-text').inner_text().strip() == 'Copied!', 'Stage %s Copy Text copies the document and says Copied!' % st)
        T('mode-edit').click(); pg.wait_for_timeout(100)
    T('step-draft').click(); T('mode-read').click(); pg.wait_for_timeout(150)
    check(T('scope-scene').count() == 1 and T('copy-scene').inner_text().strip() == 'Copy Scene' and T('copy-context').count() == 1 and T('line-card').count() == 0 and no_forms(), 'Stage 4 Read: scope toggle, Copy Scene and Copy Scene + Context, no line cards')
    T('copy-scene').click(); pg.wait_for_timeout(150)
    check(re.search(r'^TOM( \(\w+\))?: ', copied(), re.M) is not None and 'Plan (Stages 2 and 3)' not in copied(), 'Copy Scene copies clean screenplay lines')
    T('copy-context').click(); pg.wait_for_timeout(150)
    check('Plan (Stages 2 and 3):' in copied() and 'Rewrite Direction:' in copied() and 'Dialogue:' in copied(), 'Copy Scene + Context copies plan, direction, lenses and dialogue')
    pg.screenshot(path=SHOTS + '/studio-4-read.png')
    T('scope-chapter').click(); pg.wait_for_timeout(150)
    pg.wait_for_timeout(2100)
    check(T('copy-scene').inner_text().strip() == 'Copy Chapter' and T('read-doc-line').count() > 6, 'Full Chapter scope shows every scene and the button says Copy Chapter')
    T('copy-scene').click(); pg.wait_for_timeout(150)
    check(copied().count('ch2_s') >= 15, 'Copy Chapter copies every scene')
    T('mode-edit').click(); pg.wait_for_timeout(100)
    if pills(pg)[4] != 'locked':
        T('step-polish').click(); T('mode-read').click(); pg.wait_for_timeout(150)
        check(T('sub-a').count() == 1 and T('read-doc').count() == 1 , 'Stage 5 Read shows 5A, 5B and 5C')
        for sub in ('a', 'b', 'c'):
            T('sub-' + sub).click(); pg.wait_for_timeout(100); T('copy-text').click(); pg.wait_for_timeout(100)
            check(('5' + sub.upper()) in copied(), 'Stage 5%s Copy Text copies that QA report' % sub.upper())
        T('mode-edit').click(); pg.wait_for_timeout(100)
    T('nav-read').click(); pg.wait_for_timeout(200)
    check(T('copy-chapter-script').count() == 1, 'Read Mode has Copy Full Chapter Script')
    T('copy-chapter-script').click(); pg.wait_for_timeout(150)
    check(copied().startswith('# ') and copied().count('ch2_s') >= 15, 'Copy Full Chapter Script copies the whole chapter script')
    T('nav-read').click(); pg.wait_for_timeout(150)

    # ------------------------------------------------------------------ it is all saved
    pg.reload(); pg.wait_for_timeout(1200)
    check(pills(pg)[:3] == ['approved', 'approved', 'approved'] and T('beat-card').count() == 15, 'a reload keeps the stages, the beats and the approvals')
    T('nav-read').click(); pg.wait_for_timeout(200)
    check(T('read-view').count() == 1 and T('stage-break').count() == 0, 'Read Mode opens as a full view')
    T('nav-read').click(); pg.wait_for_timeout(150)
    check(T('stage-break').count() == 1, 'the same link returns to the stage')
    check(not errs, 'no page errors %s' % errs)
    if os.environ.get('DUMP'): open(os.environ['DUMP'], 'w').write(json.dumps(pg.evaluate('() => localStorage.getItem("aot_script_studio_state_v2")')))
    b.close()

    # Firefox is where the bug was (a draggable card swallows mouse selection in its text boxes): run the same check there when it is installed.
    try:
        fb = p.firefox.launch()
    except Exception:
        fb = None; print('SKIP Firefox text selection (Firefox is not installed for Playwright)')
    if fb:
        fp = fb.new_context(viewport={'width': 1440, 'height': 900}).new_page(); fp.goto(URL); fp.wait_for_timeout(1500)
        fp.get_by_test_id('add-beat').click(); fp.wait_for_timeout(300)
        fbx = fp.get_by_test_id('beat-bullet').first; fbx.fill('alpha beta gamma\ndelta epsilon'); fbx.click(position={'x': 60, 'y': 10})
        fsel = lambda: fp.evaluate("() => { const e = document.activeElement; return [e.selectionStart, e.selectionEnd, e.value.slice(e.selectionStart, e.selectionEnd)]; }")
        c = fsel(); check(c[0] == c[1] and c[0] < 30, 'Firefox: a click places the cursor where clicked: %r' % (c,))
        fbx.dblclick(position={'x': 12, 'y': 10}); check(fsel()[2].strip() == 'alpha', 'Firefox: double click selects a word: %r' % (fsel(),))
        fbx.click(click_count=3, position={'x': 12, 'y': 10}); check(fsel()[2].startswith('alpha beta gamma'), 'Firefox: triple click selects the line: %r' % (fsel(),))
        fb.close()
srv.shutdown()
print('FAILED %d' % len(fails) if fails else 'ALL PASS'); sys.exit(1 if fails else 0)
