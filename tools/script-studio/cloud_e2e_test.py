"""Script Studio cloud copy in the real page, with api.github.com mocked.
A new browser pulls the cloud copy; edits are saved a few seconds after they stop; a cloud copy this browser has not seen stops the save
and asks; nothing is overwritten until the person chooses. Run from the repo root: python3 -I tools/script-studio/cloud_e2e_test.py"""
import http.server, threading, functools, os, sys, json, base64
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a, **k): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/script-studio/' % srv.server_address[1]
fails = []
def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)

class GH:
    def __init__(self, file=None): self.file = file; self.puts = []; self.branch = bool(file)
    def handler(self, route):
        url = route.request.url; m = route.request.method
        def j(status, body): route.fulfill(status=status, content_type='application/json', body=json.dumps(body), headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'})
        if m == 'OPTIONS': return j(204, {})
        if '/git/ref/heads/studio' in url: return j(200, {'object': {'sha': 'b1'}}) if self.branch else j(404, {})
        if '/git/ref/heads/main' in url: return j(200, {'object': {'sha': 'm1'}})
        if url.endswith('/git/refs') and m == 'POST': self.branch = True; return j(201, {})
        if '/contents/' in url and m == 'GET':
            return j(200, {'sha': self.file['sha'], 'content': self.file['content']}) if self.file else j(404, {})
        if '/contents/' in url and m == 'PUT':
            b = json.loads(route.request.post_data); self.puts.append(b)
            if (self.file and b.get('sha') != self.file['sha']) or (not self.file and b.get('sha')): return j(409, {'message': 'sha mismatch'})
            n = len(self.puts); self.file = {'sha': 'put%d' % n, 'content': b['content']}
            return j(200, {'content': {'sha': 'put%d' % n}})
        return j(500, {})

def wrap(purpose, device='Mac Chrome'):
    proj = {'schema': 1, 'chapters': [{'id': 'ch1', 'label': 'Chapter 1', 'number': 1, 'title': 'Cloud chapter', 'purpose': purpose, 'scenes': [], 'pipeline': {'beats': [], 'approved': {}, 'prior': {}}}], 'auditReports': {}, 'activeChapterId': 'ch1'}
    return base64.b64encode(json.dumps({'schema': 1, 'savedAt': '2026-12-06T18:00:00.000Z', 'device': device, 'project': proj}).encode()).decode()

def open_page(p, gh, token=True, init=''):
    b = p.chromium.launch(); pg = b.new_context(viewport={'width': 1440, 'height': 900}).new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    if token: pg.add_init_script("if(!sessionStorage.getItem('__s')){localStorage.setItem('aot-gh-token','tok');sessionStorage.setItem('__s','1')}")
    if init: pg.add_init_script(init)
    pg.route('https://api.github.com/**', gh.handler)
    pg.goto(URL); pg.wait_for_timeout(1500)
    return b, pg, errs
T = lambda pg, t: pg.get_by_test_id(t)

with sync_playwright() as p:
    # 1. a new browser pulls the cloud copy
    gh = GH({'sha': 'cloud1', 'content': wrap('FROM THE CLOUD')})
    b, pg, errs = open_page(p, gh)
    check(T(pg, 'cloud-chip').get_attribute('data-status') == 'saved' and 'saved' in T(pg, 'cloud-chip').inner_text().lower(), 'a new browser shows the cloud chip as saved after pulling')
    check('FROM THE CLOUD' in pg.evaluate("() => localStorage.getItem('aot_script_studio_state_v2')") and T(pg, 'cloud-clash').count() == 0 and not gh.puts, 'the cloud script is loaded into the new browser, with nothing written back')
    check(not errs, 'no page errors %s' % errs); b.close()

    # 2. no token: nothing is read or written, the chip says why
    gh = GH({'sha': 'cloud1', 'content': wrap('X')})
    b, pg, errs = open_page(p, gh, token=False)
    check(T(pg, 'cloud-chip').get_attribute('data-status') == 'off' and 'token' in T(pg, 'cloud-chip').inner_text().lower() and not gh.puts, 'with no GitHub token the chip says so and nothing is sent'); b.close()

    # 3. edits are saved a few seconds after they stop (empty cloud: first save makes the file)
    gh = GH(None)
    b, pg, errs = open_page(p, gh)
    check(not gh.puts, 'a new browser with nothing written does not save an empty project')
    pg.get_by_test_id('beat-card').count()
    ta = pg.locator('textarea').first
    ta.fill('My chapter arc goal'); pg.wait_for_timeout(6500)
    check(len(gh.puts) == 1 and gh.puts[0]['branch'] == 'studio' and 'sha' not in gh.puts[0], 'typing saves the project once, a few seconds later, to the studio branch')
    saved_text = base64.b64decode(gh.puts[0]['content']).decode()
    check('My chapter arc goal' in saved_text and 'apiKey' not in saved_text, 'the saved file holds the script and no API keys')
    check(T(pg, 'cloud-chip').get_attribute('data-status') == 'saved', 'the chip shows saved')
    ta.fill('My chapter arc goal, edited'); pg.wait_for_timeout(6500)
    check(len(gh.puts) == 2 and gh.puts[1].get('sha') == 'put1', 'the next save builds on the copy this browser last saved'); b.close()

    # 4. the cloud moved on (saved elsewhere): stop and ask, then respect the choice
    gh = GH(None)
    b, pg, errs = open_page(p, gh)
    pg.locator('textarea').first.fill('Phone work'); pg.wait_for_timeout(6500)
    gh.file = {'sha': 'laptop9', 'content': wrap('LAPTOP WORK', 'Mac Chrome')}
    pg.locator('textarea').first.fill('Phone work, more'); pg.wait_for_timeout(6500)
    puts = len(gh.puts)
    check(T(pg, 'cloud-clash').count() == 1 and T(pg, 'cloud-chip').get_attribute('data-status') == 'conflict' and 'Mac Chrome' in T(pg, 'cloud-clash').inner_text(), 'newer cloud progress stops the save and shows the banner with the device and time')
    check(gh.file['sha'] == 'laptop9', 'nothing was written over the cloud copy')
    pg.locator('textarea').first.fill('Phone work, even more'); pg.wait_for_timeout(6000)
    check(len(gh.puts) == puts, 'saving stays paused while the choice is open')
    T(pg, 'cloud-keep').click(); pg.wait_for_timeout(1500)
    check(len(gh.puts) == puts + 1 and gh.puts[-1].get('sha') == 'laptop9' and T(pg, 'cloud-clash').count() == 0, 'Keep this browser replaces the cloud on top of the copy it saw, and the banner goes'); b.close()

    # 5. the other choice: use the cloud copy
    gh = GH(None)
    b, pg, errs = open_page(p, gh)
    pg.locator('textarea').first.fill('Phone only'); pg.wait_for_timeout(6500)
    gh.file = {'sha': 'laptop9', 'content': wrap('LAPTOP WORK')}
    pg.locator('textarea').first.fill('Phone only 2'); pg.wait_for_timeout(6500)
    with pg.expect_download() as dl: T(pg, 'cloud-use').click()
    check('before-cloud' in dl.value.suggested_filename, 'Use the cloud copy first downloads this browser\'s copy as a backup file')
    pg.wait_for_timeout(500)
    check('LAPTOP WORK' in pg.evaluate("() => localStorage.getItem('aot_script_studio_state_v2')") and T(pg, 'cloud-clash').count() == 0, 'then the cloud copy replaces it'); b.close()

    # 6. no token yet: paste one in API Settings, the cloud copy turns on at once and the token is kept (and can be cleared)
    gh = GH({'sha': 'cloud1', 'content': wrap('FROM THE CLOUD')})
    b, pg, errs = open_page(p, gh, token=False)
    check(T(pg, 'cloud-chip').get_attribute('data-status') == 'off', 'before a token is set the chip says off')
    T(pg, 'cloud-chip').click(); pg.wait_for_timeout(300)
    check(T(pg, 'gh-token').count() == 1 and T(pg, 'gh-token-save').is_disabled(), 'clicking the chip opens API Settings with a GitHub token box and Save disabled while empty')
    T(pg, 'gh-token').fill('ghp_testtoken'); T(pg, 'gh-token-save').click(); pg.wait_for_timeout(1800)
    check(pg.evaluate("() => localStorage.getItem('aot-gh-token')") == 'ghp_testtoken', 'Save keeps the token under the key the Art Library uses')
    check(T(pg, 'cloud-chip').get_attribute('data-status') == 'saved' and 'FROM THE CLOUD' in pg.evaluate("() => localStorage.getItem('aot_script_studio_state_v2')"), 'saving the token starts the sync with no reload: the cloud copy is pulled')
    check('ghp_testtoken' not in pg.evaluate("() => localStorage.getItem('aot_script_studio_state_v2')"), 'the token is not inside the saved project')
    check(T(pg, 'gh-token-clear').count() == 1, 'a Clear button appears once a token is saved')
    T(pg, 'gh-token-clear').click(); pg.wait_for_timeout(500)
    check(pg.evaluate("() => localStorage.getItem('aot-gh-token')") is None and T(pg, 'cloud-chip').get_attribute('data-status') == 'off', 'Clear removes the token and turns the cloud copy off')
    check(not gh.puts and not errs, 'nothing was written to the cloud and the page had no errors %s' % errs); b.close()
srv.shutdown()
print('FAILED %d' % len(fails) if fails else 'ALL PASS'); sys.exit(1 if fails else 0)
