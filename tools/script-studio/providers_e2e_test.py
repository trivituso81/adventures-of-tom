"""Script Studio: Claude and ChatGPT next to Gemini, in the real page, with all three vendors mocked.
Covers the two optional key boxes, the grouped model selectors, Test Connection per provider (including a missing key and a
vendor error), a Stage 1 run planned by a Claude model, and that the keys stay out of exports.
Run from the repo root: python3 -I tools/script-studio/providers_e2e_test.py (needs playwright + chromium)."""
import http.server, threading, functools, os, json
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a, **k): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/script-studio/' % srv.server_address[1]
KEY = 'aot_script_studio_state_v2'
fails = []
def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)

CORS = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'}

class Vendors:
    """Answers Anthropic and OpenAI like the real APIs and keeps every request."""
    def __init__(self): self.anthropic = []; self.openai = []; self.gemini = []; self.openai_fail = None
    def beats(self): return {'beats': [{'header': 'Tom reaches the loft', 'bullets': ['Tom arrives at the loft and sees the purple haze.'], 'joins': []}]}
    def anthropic_route(self, route):
        r = route.request
        if r.method == 'OPTIONS': return route.fulfill(status=204, headers=CORS)
        body = json.loads(r.post_data); self.anthropic.append({'headers': r.headers, 'body': body})
        prompt = body['messages'][0]['content']
        out = self.beats() if prompt.startswith('[STAGE 1: STORY BREAK]') else {'ok': True, 'message': 'connected'}
        route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps({'content': [{'type': 'text', 'text': json.dumps(out)}], 'stop_reason': 'end_turn'}))
    def openai_route(self, route):
        r = route.request
        if r.method == 'OPTIONS': return route.fulfill(status=204, headers=CORS)
        body = json.loads(r.post_data); self.openai.append({'headers': r.headers, 'body': body})
        if self.openai_fail: return route.fulfill(status=401, headers=CORS, content_type='application/json', body=json.dumps({'error': {'message': self.openai_fail}}))
        route.fulfill(status=200, headers=CORS, content_type='application/json', body=json.dumps({'choices': [{'message': {'content': json.dumps({'ok': True, 'message': 'connected'})}, 'finish_reason': 'stop'}]}))
    def gemini_route(self, route):
        self.gemini.append(route.request.url)
        route.fulfill(status=200, content_type='application/json', body=json.dumps({'candidates': [{'content': {'parts': [{'text': json.dumps({'ok': True})}]}}]}))

def open_page(p, vend, settings, extra=None):
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 1440, 'height': 900}, accept_downloads=True); pg = ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    seed = {'settings': {'polishOn': False, **settings}, 'activeChapterId': 'ch2'}
    pg.add_init_script("if(!sessionStorage.getItem('__s')){localStorage.setItem('%s', %s);sessionStorage.setItem('__s','1')}" % (KEY, json.dumps(json.dumps(seed))))
    pg.route('https://api.anthropic.com/**', vend.anthropic_route)
    pg.route('https://api.openai.com/**', vend.openai_route)
    pg.route('**/generativelanguage.googleapis.com/**', vend.gemini_route)
    pg.goto(URL); pg.wait_for_timeout(1200)
    return b, pg, errs

def saved(pg): return json.loads(pg.evaluate("localStorage.getItem('%s')" % KEY))

with sync_playwright() as p:
    # ------------------------------------------------------------------ settings overlay
    v = Vendors()
    b, pg, errs = open_page(p, v, {'apiKey': 'g-key', 'anthropicKey': 'sk-ant-test', 'openaiKey': 'sk-test', 'genModelPreset': 'claude-opus-5-5', 'auditModelPreset': 'gpt-4o'})
    T = pg.get_by_test_id
    T('nav-settings').click(); pg.wait_for_timeout(300)
    check(pg.locator('input[placeholder="AIzaSy..."]').count() == 1 and pg.get_by_text('Gemini API Key (Google AI Studio)').count() == 1, 'the Gemini API Key field is unchanged')
    check(T('anthropic-key').count() == 1 and T('openai-key').count() == 1 and pg.get_by_text('Anthropic API Key (Claude)').count() == 1 and pg.get_by_text('OpenAI API Key (ChatGPT)').count() == 1, 'two optional key boxes: Anthropic API Key (Claude) and OpenAI API Key (ChatGPT)')
    check(T('anthropic-key').input_value() == 'sk-ant-test' and T('openai-key').get_attribute('type') == 'password', 'the saved keys fill in and are masked until Show is pressed')
    check(T('dials').count() == 1 and pg.get_by_text('Global Comedy Dials').count() == 1 and pg.get_by_text('Banned Words', exact=False).count() >= 1, 'Global Comedy Dials and Banned Words are still there')
    sels = [s for s in range(pg.locator('select').count()) if 'gemini-4-neon' in pg.locator('select').nth(s).locator('option').evaluate_all('o => o.map(x => x.value)')]
    check(len(sels) == 2, 'the Writer and the Planner and Audit selectors are found')
    for i, s in enumerate(sels):
        sel = pg.locator('select').nth(s)
        groups = sel.locator('optgroup').evaluate_all('g => g.map(x => [x.label, [...x.querySelectorAll("option")].map(o => o.value)])')
        names = [g[0] for g in groups]; vals = {g[0]: g[1] for g in groups}
        check(names == ['Gemini', 'Anthropic (Claude)', 'OpenAI (ChatGPT)'], 'selector %d groups: %s' % (i + 1, names))
        check(vals['Gemini'][:3] == ['gemini-4-neon', 'gemini-4-carbon', 'gemini-4-hydrogen'] and {'claude-sonnet-5-5', 'claude-opus-5-5', 'claude-fable-5-2', 'claude-haiku-5-5'} <= set(vals['Anthropic (Claude)']) and {'gpt-4o', 'gpt-4.1', 'o3-mini'} <= set(vals['OpenAI (ChatGPT)']), 'selector %d offers the Gemini presets, the Claude models and the GPT models' % (i + 1))
        check(sel.locator('option').last.get_attribute('value') == 'custom', 'selector %d keeps Custom Model ID last' % (i + 1))
    check([pg.locator('select').nth(s).input_value() for s in sels] == ['claude-opus-5-5', 'gpt-4o'], 'the two selectors are independent: Writer on Claude, Planner on GPT')

    # ------------------------------------------------------------------ Test Connection, per provider
    T('test-connection').click()
    pg.wait_for_selector('[data-testid=test-conn-results]'); pg.wait_for_timeout(200)
    a, o = T('test-conn-anthropic').inner_text(), T('test-conn-openai').inner_text()
    check('claude-opus-5-5' in a and 'connected' in a and 'Writer' in a and 'gpt-4o' in o and 'connected' in o and 'Planner and Audit' in o and T('test-conn-gemini').count() == 0, 'one status line per provider in use, Gemini not tested when no model uses it: %s | %s' % (a, o))
    ah = v.anthropic[0]['headers']
    check(ah.get('x-api-key') == 'sk-ant-test' and ah.get('anthropic-version') == '2023-06-01' and ah.get('anthropic-dangerous-direct-browser-access') == 'true', 'the Claude call carries x-api-key, anthropic-version and the direct-browser-access header')
    check(v.openai[0]['headers'].get('authorization') == 'Bearer sk-test' and v.openai[0]['body']['model'] == 'gpt-4o' and not v.gemini, 'the GPT call is a Bearer chat/completions call and nothing went to Google')

    v.openai_fail = 'Incorrect API key provided'
    T('test-connection').click(); pg.wait_for_timeout(700)
    a, o = T('test-conn-anthropic').inner_text(), T('test-conn-openai').inner_text()
    check('connected' in a and 'Failed' in o and 'OpenAI API Error (gpt-4o): Incorrect API key provided' in o, 'a failing provider is reported on its own line while the other still connects: %s' % o)

    n_open = len(v.openai)
    T('openai-key').fill(''); T('test-connection').click(); pg.wait_for_timeout(500)
    o = T('test-conn-openai').inner_text()
    check('Missing OpenAI API Key' in o and len(v.openai) == n_open, 'no OpenAI key: a named error and no request')
    check(saved(pg)['settings']['anthropicKey'] == 'sk-ant-test' and saved(pg)['settings']['openaiKey'] == '' and saved(pg)['settings']['apiKey'] == 'g-key', 'the keys are saved in this browser (localStorage)')

    # a Gemini model brings the Gemini line back
    pg.locator('select').nth(sels[0]).select_option('gemini-4-neon'); T('openai-key').fill('sk-test'); v.openai_fail = None
    T('test-connection').click(); pg.wait_for_timeout(700)
    check(T('test-conn-gemini').count() == 1 and 'connected' in T('test-conn-gemini').inner_text() and T('test-conn-anthropic').count() == 0 and len(v.gemini) == 1, 'switching the Writer back to Gemini tests Gemini and drops the Claude line')
    check(not errs, 'no page errors %s' % errs)
    b.close()

    # ------------------------------------------------------------------ the key hint follows the selected models
    v = Vendors()
    b, pg, errs = open_page(p, v, {'apiKey': 'g-key', 'genModelPreset': 'gemini-4-neon', 'auditModelPreset': 'claude-sonnet-5-5'})
    T = pg.get_by_test_id
    check(T('key-hint').count() == 1 and 'Anthropic (Claude)' in T('key-hint').inner_text() and 'Gemini' not in T('key-hint').inner_text(), 'the key hint names only the missing provider (Claude): %s' % (T('key-hint').inner_text() if T('key-hint').count() else 'none'))
    T('arc-goal').fill('Tom flies home and finds purple smog.')
    T('prior-toggle').click(); T('prior-location').fill('The Square'); T('prior-party').fill('Tom')
    T('generate-beats').click(); pg.wait_for_timeout(600)
    err = T('error-banner').inner_text() if T('error-banner').count() else ''
    check('Missing Anthropic API Key' in err and not v.anthropic and not v.gemini, 'Stage 1 on a Claude planner with no key stops by name and sends nothing: %s' % err[:80])
    b.close()

    # ------------------------------------------------------------------ a stage run on a Claude planner
    v = Vendors()
    b, pg, errs = open_page(p, v, {'apiKey': '', 'anthropicKey': 'sk-ant-test', 'genModelPreset': 'claude-opus-5-5', 'auditModelPreset': 'claude-sonnet-5-5'})
    T = pg.get_by_test_id
    check(T('key-hint').count() == 0, 'no hint when every selected model has its key (no Gemini key needed)')
    T('arc-goal').fill('Tom flies home and finds purple smog.')
    T('prior-toggle').click(); T('prior-location').fill('The Square'); T('prior-party').fill('Tom')
    T('generate-beats').click(); pg.wait_for_selector('[data-testid=beat-card]', timeout=15000)
    req = v.anthropic[0]['body']
    check(len(v.anthropic) == 1 and req['model'] == 'claude-sonnet-5-5' and req['messages'][0]['content'].startswith('[STAGE 1: STORY BREAK]') and 'tool_choice' not in req and 'tools' not in req and 'temperature' not in req and req['output_config']['format']['type'] == 'json_schema' and req['output_config']['format']['schema']['properties']['beats']['type'] == 'array', 'Stage 1 goes to Claude on the Planner model with the beat schema as structured output, no forced tool, no temperature')
    check(T('beat-card').count() == 1 and 'Tom reaches the loft' in ' '.join(T('beat-card').first.locator('input, textarea').evaluate_all('e => e.map(x => x.value)')) and not v.gemini and not v.openai, 'the Claude answer becomes a beat card; nothing went to Google or OpenAI')

    # keys never leave in an export
    T('nav-io').click(); pg.wait_for_timeout(300)
    T('export-json').click(); pg.wait_for_timeout(150)
    pre = T('export-preview').inner_text()
    check('"anthropicKey": ""' in pre and '"openaiKey": ""' in pre and '"apiKey": ""' in pre and 'sk-ant-test' not in pre, 'project JSON preview leaves all three keys out')
    with pg.expect_download() as dl: T('export-project').click()
    out = json.load(open(dl.value.path()))
    check(out['settings']['anthropicKey'] == '' and out['settings']['openaiKey'] == '' and out['settings']['apiKey'] == '', 'Export Project JSON leaves all three keys out')
    pg.evaluate("localStorage.removeItem('%s')" % KEY); pg.reload(); pg.wait_for_timeout(900)
    pg.evaluate("(k) => { const s = JSON.parse(localStorage.getItem(k) || '{}'); s.settings = { ...(s.settings || {}), anthropicKey: 'sk-ant-kept' }; localStorage.setItem(k, JSON.stringify(s)); }", KEY)
    pg.reload(); pg.wait_for_timeout(900)
    T('nav-io').click(); T('project-import-input').set_input_files(dl.value.path()); pg.wait_for_timeout(700)
    check(saved(pg)['settings']['anthropicKey'] == 'sk-ant-kept', 'importing a project keeps the Anthropic key already in this browser')
    check(not errs, 'no page errors %s' % errs)
    b.close()

print('\nFAILED %d' % len(fails) if fails else '\nALL PASS')
raise SystemExit(1 if fails else 0)
