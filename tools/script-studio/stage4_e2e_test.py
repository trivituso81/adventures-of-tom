"""Script Studio Stage 4 pipeline (stage4pipe1) in the real page with Anthropic mocked: Auto-Polish on by default, the two calls
(Writer then clean-room Critic), Run Telemetry, the per-line reasoning chain, style flags, the character-first Delivery Lens
dropdown, and Auto-Polish off. Run from the repo root: python3 -I tools/script-studio/stage4_e2e_test.py (needs playwright + chromium)."""
import http.server, threading, functools, os, json, subprocess, re
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a, **k): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/script-studio/' % srv.server_address[1]
KEY = 'aot_script_studio_state_v2'
SHOTS = os.path.join(ROOT, 'tools', 'shots'); os.makedirs(SHOTS, exist_ok=True)
fails = []
def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)
CORS = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'}

# A project with chapter 2 fully planned (Stages 1 to 3 approved), scene 1 empty, scenes 2 and 3 drafted. Built by the same code
# the page runs, so the seed is a real state.
BUILD = r'''
import fs from 'node:fs'; import path from 'node:path';
const lib = (f) => import(path.join(process.argv[1], 'src/lib', f));
const P = await lib('pipeline.js'); const V = await lib('vault.js'); const S = await lib('storage.js');
const vd = path.join(process.argv[1], '../../script-studio/reference-vault');
const docs = fs.readdirSync(vd).map((n) => ({ id: n, name: n, content: fs.readFileSync(path.join(vd, n), 'utf8'), inject: true }));
const maps = V.extractPlayableMaps(docs);
const line = (s, t) => ({ id: 'l' + Math.random(), type: 'dialogue', speaker: s, mood: 'none', text: t, locked: false, flags: [], customNote: '' });
const row = (i) => ({ title: 'Scene ' + i, mapId: 'lofts', who: [{ name: 'Tom', why: 'He is the player.' }, { name: 'TNB', why: 'He lives here.' }], singleBeat: 'Beat ' + i + ' lands.', join: 'None', budget: 'standard', wayfinding: 'Stay in current area', newFacts: ['Fact ' + i + '.'], leaves: [] });
const st = S.createInitialState();
let ch = { ...st.chapters.find((c) => c.id === 'ch2') };
ch = { ...ch, disabledBannedWords: [], scenes: [], pipeline: P.emptyPipeline() };
ch = P.setPrior(ch, { location: 'The Square', hook: 'TNB texted Tom to come to the loft', party: 'Tom', known: 'A dragonfly is frozen in an orange cube.' });
ch = P.setBeats(ch, ['Story moment 1.', 'Story moment 2.', 'Story moment 3.']);
ch = P.approveStage(ch, 'break');
ch = P.applyOutline(ch, [row(1), row(2), row(3)], maps);
ch = P.approveStage(ch, 'outline');
for (const sc of ch.scenes) ch = P.applySummary(ch, sc.id, 'Tom and TNB settle what ' + sc.sceneId + ' is for.');
ch = P.approveStage(ch, 'functional');
for (const sc of ch.scenes.slice(1)) ch = P.applyDraft(ch, sc.id, [line('Tom', 'Is the sky supposed to be purple?'), line('TNB', "It's been like that since Tuesday.")]);
st.chapters = st.chapters.map((c) => (c.id === 'ch2' ? ch : c));
st.activeChapterId = 'ch2';
st.settings.anthropicKey = 'sk-ant-test';
process.stdout.write(JSON.stringify(st));
'''
state = subprocess.run(['node', '--input-type=module', '-e', BUILD, HERE], capture_output=True, text=True, check=True).stdout

WRITER_LINES = [('Tom', 'Check the map first.'), ('TNB', "It's been purple since Tuesday.")]
WU = {'input_tokens': 1200, 'cache_creation_input_tokens': 3000, 'cache_read_input_tokens': 0, 'output_tokens': 900}
CU = {'input_tokens': 800, 'cache_creation_input_tokens': 500, 'cache_read_input_tokens': 0, 'output_tokens': 300}
class Anthropic:
    def __init__(self): self.reqs = []
    def route(self, route):
        r = route.request
        if r.method == 'OPTIONS': return route.fulfill(status=204, headers=CORS)
        body = json.loads(r.post_data); self.reqs.append(body)
        critic = isinstance(body.get('system'), list) and body['system'][0]['text'].startswith('You are the Showrunner')
        if critic:
            out = {'lines': [{'lineNumber': 1, 'speaker': 'Tom', 'mood': 'none', 'text': 'Check the street first.'}, {'lineNumber': 2, 'speaker': 'TNB', 'mood': 'none', 'text': 'Purple. Since Tuesday. All day. Every day.'}],
                   'showrunnerNotes': ['L1: swapped the game word for the street'], 'budgetWarning': 'Raise the line budget for this scene.',
                   'summaryConflict': 'The summary has TNB dismiss the smog, but State Carried In says he texted Tom about it.'}
            usage = CU
        else:
            out = {'lines': [{'lineNumber': i + 1, 'speaker': s, 'beat': 'the beat', 'prevRead': 'prev', 'knowledgeState': 'knows', 'sceneGoalStep': 'step', 'relationshipFraming': 'frame', 'concreteDetails': 'detail',
                              'genericLine': 'GENERIC-ZEBRA-%d' % (i + 1), 'referenceQuote': 'QUOTE-ZEBRA-%d' % (i + 1), 'text': t, 'mood': 'none'} for i, (s, t) in enumerate(WRITER_LINES)]}
            usage = WU
        route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps({'content': [{'type': 'text', 'text': json.dumps(out)}], 'stop_reason': 'end_turn', 'usage': usage}))

def idle(pg): pg.wait_for_function("!document.querySelector('[data-testid=loading-banner]')", timeout=20000); pg.wait_for_timeout(200)
def saved(pg): return json.loads(pg.evaluate("localStorage.getItem('%s')" % KEY))

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(viewport={'width': 1440, 'height': 1000}, permissions=['clipboard-read', 'clipboard-write'], accept_downloads=True).new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    m = Anthropic()
    pg.add_init_script("if(!sessionStorage.getItem('__s')){localStorage.setItem('%s', %s);sessionStorage.setItem('__s','1')}" % (KEY, json.dumps(state)))
    pg.route('https://api.anthropic.com/**', m.route)
    pg.goto(URL); pg.wait_for_timeout(1500)
    T = pg.get_by_test_id

    # ---- settings: Auto-Polish is on by default, with its own model and the three efforts
    T('nav-settings').click(); pg.wait_for_timeout(300)
    check(T('polish-toggle').is_checked() and T('polish-model').input_value() == 'claude-sonnet-5-5', 'Auto-Polish Pass is ON by default with Claude Sonnet 5.5')
    check([T(x).input_value() for x in ('effort-writer', 'effort-planner', 'effort-polish')] == ['medium', 'low', 'low'], 'efforts: Writer medium, Planner low, Critic low')
    sels = [pg.locator('select').nth(i) for i in range(pg.locator('select').count())]
    claude_sel = [s for s in sels if 'claude-opus-5-5' in s.locator('option').evaluate_all('o => o.map(x => x.value)') and s.get_attribute('data-testid') is None]
    check([s.input_value() for s in claude_sel] == ['claude-opus-5-5', 'claude-sonnet-5-5'], 'Writer defaults to Claude Opus 5.5 and Planner to Claude Sonnet 5.5 (existing selectors kept)')
    T('polish-toggle').uncheck(); pg.wait_for_timeout(200)
    check(saved(pg)['settings']['polishOn'] is False and T('polish-model').count() == 0, 'switching it off is saved and hides the Critic model')
    T('polish-toggle').check(); pg.wait_for_timeout(200)
    T('effort-writer').select_option('high'); pg.wait_for_timeout(100)
    check(saved(pg)['settings']['polishOn'] is True and saved(pg)['settings']['writerEffort'] == 'high', 'switching it on and changing an effort are saved')
    T('effort-writer').select_option('medium'); pg.wait_for_timeout(100)
    pg.get_by_role('button', name='Done', exact=True).click()
    pg.wait_for_timeout(200)

    # ---- Draft Scene runs both calls
    T('step-draft').click(); pg.wait_for_timeout(300)
    T('draft-scene').click(); idle(pg)
    check(len(m.reqs) == 2, 'Draft Scene made exactly two model calls: the Writer, then the Critic (%d)' % len(m.reqs))
    w, c = m.reqs
    check(w['model'] == 'claude-opus-5-5' and w['output_config']['effort'] == 'medium' and c['model'] == 'claude-sonnet-5-5' and c['output_config']['effort'] == 'low', 'Writer on Opus 5.5 at medium effort, Critic on Sonnet 5.5 at low effort')
    check(all(x.get('cache_control', {}).get('type') == 'ephemeral' for x in w['system'][:3]) and len(w['system']) == 3, 'the Writer request caches its static system, relationship and lens blocks')
    cs = json.dumps(c)
    check('GENERIC-ZEBRA' not in cs and 'QUOTE-ZEBRA' not in cs and 'genericLine' not in cs and 'referenceQuote' not in cs, 'the Critic request carries none of the Writer scratchpad (clean room)')
    check(re.search(r'LINTER FLAGS[\s\S]*FOURTH_WALL', c['messages'][0]['content']) is not None, 'the Critic is handed the Step 3 linter flag for the game word "map"')
    texts = [T('line-text').nth(i).input_value() for i in range(T('line-text').count())]
    check(texts == ['Check the street first.', "It's been purple since Tuesday."], 'the polished lines are what Stage 4 shows: %s' % texts)
    check('Auto-Polish' in T('toast').inner_text() and 'changed 1 line' in T('toast').inner_text(), 'the toast says what Auto-Polish did: %s' % T('toast').inner_text())
    check('Raise the line budget' in T('budget-warning').inner_text(), 'the budgetWarning shows under the scene header')
    check(T('summary-conflict').count() == 1 and 'texted Tom' in T('summary-conflict').inner_text() and 'Stage 2' in T('summary-conflict').inner_text(), 'the summaryConflict shows as an amber banner under the scene header')

    # ---- Inspect Payload: chain, flags, notes, telemetry
    T('inspect-payload').click(); pg.wait_for_timeout(400)
    check(T('run-info').count() == 1 and T('tel-cost').inner_text() == '$0.04' and T('tel-flags').inner_text() == '1' and T('tel-flags-after').inner_text() == '0' and T('tel-modified').inner_text() == '1', 'Run Telemetry: cost $0.04, 1 linter flag (0 after polish), Critic changed 1 line')
    rows = T('telemetry-call')
    check(rows.count() == 2 and rows.nth(0).get_by_test_id('tel-input').inner_text() == '4,200' and rows.nth(0).get_by_test_id('tel-output').inner_text() == '900' and rows.nth(1).get_by_test_id('tel-input').inner_text() == '1,300' and rows.nth(1).get_by_test_id('tel-output').inner_text() == '300', 'telemetry shows input, cached and output tokens per call (Writer 4,200 in, 900 out; Critic 1,300 in, 300 out)')
    check(T('run-flag').count() == 1 and 'FOURTH_WALL' in T('run-flag').inner_text() and 'L1' in T('run-flag').inner_text(), 'the linter flag is listed with its line and code')
    check(T('run-notes').locator('li').count() == 2 and 'swapped the game word' in T('run-notes').locator('li').nth(0).inner_text() and 'Post-Critic guard: L2' in T('run-notes').locator('li').nth(1).inner_text(), 'the showrunnerNotes are listed, one bullet per fix, then the guard\'s blocked edit')
    check('Raise the line budget' in T('run-budget-warning').inner_text(), 'the budgetWarning is in the drawer too')
    cl = T('chain-line')
    check(cl.count() == 2, 'one reasoning chain per line')
    check(T('chain-generic').first.is_visible() and T('chain-quote').first.is_visible() and T('chain-raw').first.is_visible(), 'genericLine, referenceQuote and the raw draft are visible without a click')
    dtext = T('run-chain').inner_text()
    check(all(x in dtext for x in ('GENERIC-ZEBRA-1', 'QUOTE-ZEBRA-1', 'GENERIC-ZEBRA-2', 'QUOTE-ZEBRA-2', 'Check the map first.')), 'the rendered chain text carries every line\'s genericLine and referenceQuote (what copying the drawer picks up)')
    check(T('run-blocked').count() == 1 and 'L2 (STACCATO)' in T('run-blocked').inner_text(), 'the Post-Critic guard shows the blocked L2 edit (4 sentences)')
    check('texted Tom' in T('run-summary-conflict').inner_text(), 'the summaryConflict banner is in the drawer too')
    # ---- the three export buttons
    check(T('payload-actions').count() == 1 and T('copy-diagnostic').inner_text() == 'Copy Diagnostic Summary', 'Inspect Payload opens with the three export buttons')
    T('copy-diagnostic').click(); pg.wait_for_timeout(250)
    clip = pg.evaluate('navigator.clipboard.readText()')
    check(T('copy-diagnostic').inner_text() == 'Copied!', 'Copy Diagnostic Summary shows Copied!')
    check('FINAL POLISHED LINES' in clip and 'Check the street first.' in clip and 'genericLine: GENERIC-ZEBRA-1' in clip and 'referenceQuote: QUOTE-ZEBRA-1' in clip and 'SUMMARY CONFLICT' in clip and 'Post-Critic guard' in clip, 'the copied summary has the final lines, the chain, the conflict and the guard note')
    check('STANDING VOICE LOCKS' not in clip and 'relationship-dynamics' not in clip and len(clip) < 6000, 'the copied summary leaves out the system prompt and the reference docs (%d characters)' % len(clip))
    T('copy-full').click(); pg.wait_for_timeout(250)
    full = pg.evaluate('navigator.clipboard.readText()')
    check('CALL #1 WRITER: REQUEST' in full and 'STANDING VOICE LOCKS' in full and 'CALL #2 CRITIC: REQUEST' in full and 'You are the Showrunner' in full and 'CALL #2 CRITIC: RESPONSE' in full, 'Copy Full Payload copies both requests and both responses')
    with pg.expect_download() as dl:
        T('download-json').click()
    d = dl.value
    check(d.suggested_filename.endswith('_s1-payload.json'), 'Download JSON is named <sceneId>-payload.json (%s)' % d.suggested_filename)
    dj = json.loads(open(d.path()).read())
    check(dj['run']['telemetry']['flagCount'] == 1 and dj['run']['payload']['criticRequest'] and dj['run']['payload']['writerResponse']['lines'], 'the JSON carries the telemetry and the whole run payload')
    check('GENERIC-ZEBRA-1' in T('chain-generic').first.inner_text() and 'QUOTE-ZEBRA-1' in T('chain-quote').first.inner_text() and 'Check the map first.' in T('chain-raw').first.inner_text() and 'Check the street first.' in T('chain-final').first.inner_text(), 'the chain reads genericLine, then referenceQuote, then the raw draft, then the polished line')
    check('Tom <-> TNB' in T('payload-relationship').inner_text() and 'Leslie Knope' in T('payload-archetypes').inner_text() and 'The Dude' in T('payload-archetypes').inner_text() and T('payload-missing').count() == 0, 'Step 1 shows the relationship entry and the archetypes it sliced, nothing missing')
    check('cached system blocks' in T('payload-cache').inner_text(), 'the drawer says how much of the request is cached system blocks')
    T('payload-mode-rewrite').click(); pg.wait_for_timeout(300)
    pt = T('payload-text').inner_text()
    check('=== CURRENT LINES ===' in pt and 'REWRITE UNLOCKED LINES' in pt and 'L1 [OPEN] Tom: Check the street first.' in pt, 'the Rewrite view shows the exact request with the current lines and their lock marks')
    pg.screenshot(path=os.path.join(SHOTS, 'studio-stage4-payload.png'))
    T('payload-drawer').locator('button[aria-label=Close]').click(); pg.wait_for_timeout(200)

    # ---- Delivery Lens: the speaker's own comps first
    def groups(i):
        return pg.evaluate("(i) => [...document.querySelectorAll('[data-testid=line-lens]')[i].querySelectorAll('optgroup')].map(g => [g.label, [...g.querySelectorAll('option')].map(o => o.textContent.split(' (')[0])])", i)
    g0, g1 = groups(0), groups(1)
    check([x[0] for x in g0] == ['Best Fit for Tom', 'Other Archetypes'] and g0[0][1] == ['Leslie Knope', 'David Rose'] and 'Leslie Knope' not in g0[1][1] and len(g0[1][1]) == 11, "Tom's Delivery Lens: Best Fit for Tom (Leslie Knope, David Rose), then the other 11 archetypes: %s" % g0[0])
    check([x[0] for x in g1] == ['Best Fit for TNB', 'Other Archetypes'] and g1[0][1] == ['The Dude', 'April Ludgate', 'Ron Swanson'], "TNB's Delivery Lens: Best Fit for TNB (The Dude, April Ludgate, Ron Swanson): %s" % g1[0])
    opts = T('line-lens').first.locator('option').evaluate_all('o => o.map(x => x.value)')
    check(opts[0] == 'auto' and opts[-1] == 'custom' and opts[1:3] == ['leslie', 'rose'], 'Auto first, the speaker\'s comps next, Custom... last: %s' % opts[:4])
    T('line-lens').nth(1).select_option('dude'); pg.wait_for_timeout(150)
    check(saved(pg)['chapters'][1]['scenes'][0]['lines'][1]['lens'] == 'preset:dude', 'choosing a Best Fit comp is saved on the line')

    # ---- 5A: a style flag is advice, never a block
    T('rail-scene').nth(0).click()
    T('step-polish').click(); pg.wait_for_timeout(300)
    check(T('all-clear').count() == 1 and T('mech-badge').inner_text().strip() == '0', 'Stage 5A: the polished scene is All Clear')
    pg.screenshot(path=os.path.join(SHOTS, 'studio-stage4-5a.png'))

    # ---- Auto-Polish OFF: one call, the raw draft stands and 5A lists the style flag
    T('nav-settings').click(); pg.wait_for_timeout(300); T('polish-toggle').uncheck(); pg.wait_for_timeout(200)
    pg.get_by_role('button', name='Done', exact=True).click()
    pg.wait_for_timeout(200)
    T('step-draft').click(); pg.wait_for_timeout(300)
    before = len(m.reqs)
    T('draft-scene').click(); idle(pg)
    check(len(m.reqs) - before == 1, 'with Auto-Polish off Draft Scene makes exactly one call')
    texts = [T('line-text').nth(i).input_value() for i in range(T('line-text').count())]
    check(texts[0] == 'Check the map first.' and T('toast').inner_text().count('Auto-Polish is off') == 1, 'the Writer\'s draft stands untouched: %s' % texts)
    T('inspect-payload').click(); pg.wait_for_timeout(300)
    check('Off.' in T('run-polish').inner_text() and T('telemetry-call').count() == 1 and T('tel-modified').inner_text() == '0', 'the drawer says Auto-Polish was off and shows one call')
    T('payload-drawer').locator('button[aria-label=Close]').click(); pg.wait_for_timeout(200)
    T('step-polish').click(); pg.wait_for_timeout(300)
    check(T('style-flags').count() == 1 and T('style-flag').count() == 1 and T('style-flag').first.get_attribute('data-code') == 'FOURTH_WALL' and T('all-clear').count() == 1, 'Stage 5A lists the style flag as advice and is still All Clear (flags never block)')
    pg.screenshot(path=os.path.join(SHOTS, 'studio-stage4-flags.png'))
    check(errs == [], 'no page errors %s' % errs)
    b.close()
print('\nFAILED %d' % len(fails) if fails else '\nALL PASS')
raise SystemExit(1 if fails else 0)
