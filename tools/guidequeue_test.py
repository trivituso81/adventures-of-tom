#!/usr/bin/env python3
"""guidequeue1 test: python3 tools/guidequeue_test.py [outdir]
Tom (2026-11-29): "Make sure that any action in the battle guide battle animations that I submit ... has a queuing system so I can queue as many things
as I want and then let them all process." Opens battle-guide.html with a stand-in GitHub (no network, nothing spent) and checks:
Q1  an animation with a take in the line still offers a button that adds another take; each tap adds one row with the next take number; the sheet
    shows every take in the line and the list row says how many more there are
Q2  Update the prompt never waits: the button is free again at once, the note box empties, a second note on another animation is sent too, and a
    second note on the same animation names the first one (follows)
Q3  answers that come back on the branch guidegen are shown when their animation is opened, even after the page went to other animations; the
    Activity bar counts the notes in line and the new prompts to look at
Q4  Update and make the video: the request carries then make and a video row with the next free take; an answer that says it made the video keeps
    the new prompt in this browser and says the video is in the line
Q5  portrait and landscape fit, no script errors. Pictures: tools/shots/guidequeue-*.png. Prints FAILS: []."""
import base64, functools, http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'shots'); os.makedirs(out, exist_ok=True)
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)[:400]))
    if not ok: fails.append(name)

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/battle-guide.html?fast=1' % port

FILES = {}      # (branch, path) -> {'sha', 'doc'}
POSTS = []
def fput(branch, path, doc): FILES[(branch, path)] = {'sha': 's%d' % (len(FILES) + 1000 + len(POSTS)), 'doc': doc}
def github(route):
    rq = route.request; url = rq.url.split('?')[0]; q = rq.url.split('?', 1)[1] if '?' in rq.url else ''
    if url.endswith('/dispatches'): POSTS.append(json.loads(rq.post_data or '{}')); return route.fulfill(status=204, body='')
    m = re.search(r'/contents/(.+)$', url)
    if not m: return route.fulfill(status=404, body='{}')
    path = m.group(1)
    if rq.method == 'GET':
        ref = (re.search(r'ref=([^&]+)', q) or [None, 'main'])[1]; f = FILES.get((ref, path))
        if not f: return route.fulfill(status=404, body='{}')
        return route.fulfill(status=200, content_type='application/json', body=json.dumps({'sha': f['sha'], 'content': base64.b64encode(json.dumps(f['doc']).encode()).decode()}))
    body = json.loads(rq.post_data); br = body.get('branch') or 'main'; f = FILES.get((br, path))
    if f and body.get('sha') != f['sha']: return route.fulfill(status=409, body='{}')
    if not f and body.get('sha'): return route.fulfill(status=422, body='{}')
    doc = json.loads(base64.b64decode(body['content']).decode()); fput(br, path, doc); FILES[(br, path)]['msg'] = body['message']
    return route.fulfill(status=200, content_type='application/json', body=json.dumps({'content': {'sha': FILES[(br, path)]['sha']}}))

CB, LP, CT = 'move:cartridge_blow', 'move:lounge_pass_flex', 'move:controller_toss'
def iso(sec_ago=0):
    import datetime; return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=sec_ago)).strftime('%Y-%m-%dT%H:%M:%SZ')
def row(rid, anim, take, state='queued', **kw):
    r = {'id': rid, 'kind': 'video', 'lane': 'vid', 'anim': anim, 'who': 'tom', 'take': take, 'route': 'wan', 'prompt': 'p', 'promptRev': 0, 'start': 'tom', 'note': '', 'cap': 1,
         'at': iso(30), 'state': state, 'since': iso(30), 'run': 0, 'fal': None, 'tries': 0, 'cost': 0, 'why': '', 'do': '', 'result': None, 'use': None, 'left': False, 'dry': False, 'replay': ''}
    r.update(kw); return r
fput('guideq', 'queue.json', {'v': 1, 'items': {'v-move-cartridge-blow-t1': row('v-move-cartridge-blow-t1', CB, 1, 'making')}})
fput('main', 'data/guide-reconcile.json', {'requests': []})

with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None)
    for name, w, h in (('portrait', 466, 657), ('landscape', 869, 669)):
        cx = br.new_context(viewport={'width': w, 'height': h}, has_touch=True); pg = cx.new_page(); errs = []
        pg.route('**/api.github.com/**', github)
        pg.goto(URL); pg.wait_for_selector('#list .row'); pg.evaluate("localStorage.setItem('aot-gh-token','x');localStorage.removeItem('aot-guide-prq');localStorage.removeItem('aot-guide-pra');localStorage.removeItem('aot-guide-work')")
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL + '#anims/tom'); pg.wait_for_selector('#detail [data-qrow="%s"] .qline[data-rid]' % CB, timeout=30000)
        if name == 'portrait':
            # ---- Q1: more takes of one animation while one is being made ----
            btn = pg.locator('#detail [data-qrow="%s"] [data-qa=make]' % CB)
            check('Q1 a take being made leaves a button that adds another take', btn.count() == 1 and 'Add another take to the line' in btn.inner_text(), pg.locator('#detail [data-qrow="%s"]' % CB).inner_text())
            btn.click(); pg.wait_for_function("Object.keys(QS.doc.items).length==2", timeout=15000)
            pg.locator('#detail [data-qrow="%s"] [data-qa=make]' % CB).click(); pg.wait_for_function("Object.keys(QS.doc.items).length==3", timeout=15000)
            items = FILES[('guideq', 'queue.json')]['doc']['items']
            takes = sorted(r['take'] for r in items.values() if r['anim'] == CB)
            check('Q1 two more taps add two rows, takes 2 and 3, all queued behind the first', takes == [1, 2, 3] and sum(1 for r in items.values() if r['state'] == 'queued') == 2, takes)
            for _ in range(30):
                if POSTS.count({'event_type': 'guide-work'}) >= 2: break
                pg.wait_for_timeout(100)
            check('Q1 the worker is poked for each tap', POSTS.count({'event_type': 'guide-work'}) >= 2, POSTS)
            pg.wait_for_function("document.querySelector('#detail [data-qrow=\"%s\"] .qmore')" % CB, timeout=15000)
            check('Q1 the list row says how many more takes are in the line', 'and 2 more takes of this in the line' in pg.locator('#detail [data-qrow="%s"] .qmore' % CB).inner_text())
            pg.click('#detail [data-anim="%s"]' % CB); pg.wait_for_selector('#gq .qline[data-rid]', timeout=30000); pg.wait_for_timeout(500)
            check('Q1 the sheet shows every take in the line', pg.locator('#gq .qline[data-rid]').count() == 3, pg.locator('#gq').inner_text())
            check('Q1 the sheet still offers another take', pg.locator('#gq [data-qa=make]').count() == 1)
            pg.screenshot(path=os.path.join(out, 'guidequeue-%s-takes.png' % name))
            # ---- Q2: Update the prompt never waits ----
            pg.fill('#gnote', 'he blows on the cartridge once, not twice'); pg.click('#gupd')
            pg.wait_for_function("document.getElementById('gwait')", timeout=15000)
            rq = FILES[('main', 'data/guide-reconcile.json')]['doc']['requests']
            check('Q2 the note is one request on main', len(rq) == 1 and rq[0]['id'] == CB and rq[0]['note'].startswith('he blows') and 'follows' not in rq[0], rq)
            pg.wait_for_timeout(1500)
            check('Q2 the button does not keep spinning while the answers are looked for in the background', not pg.locator('#gupd').get_attribute('data-working'))
            check('Q2 the button is free again at once and the box is empty', pg.locator('#gupd').is_enabled() and pg.locator('#gupd').inner_text() == 'Update the prompt' and pg.input_value('#gnote') == '')
            check('Q2 the sheet says the note is in the line and more can be sent', 'In the line' in pg.locator('#gwait').inner_text() and 'send more notes' in pg.locator('#gwait').inner_text(), pg.locator('#gwait').inner_text())
            pg.fill('#gnote', 'and he smiles at the end'); pg.click('#gupd'); pg.wait_for_function("JSON.parse(localStorage.getItem('aot-guide-prq')).length==2", timeout=15000)
            rq = FILES[('main', 'data/guide-reconcile.json')]['doc']['requests']
            check('Q2 a second note on the same animation names the first (follows) and waits behind it', len(rq) == 2 and rq[1].get('follows') == rq[0]['at'] and '2 notes in the line' in pg.locator('#gwait').inner_text(), (rq, pg.locator('#gwait').inner_text()))
            pg.click('#bclose'); pg.click('#detail [data-anim="%s"]' % CT); pg.wait_for_selector('#gnote')
            pg.fill('#gnote', 'the controller spins as it flies'); pg.click('#gupd'); pg.wait_for_function("JSON.parse(localStorage.getItem('aot-guide-prq')).length==3", timeout=15000)
            rq = FILES[('main', 'data/guide-reconcile.json')]['doc']['requests']
            check('Q2 a note on another animation is sent while the first two wait', len(rq) == 3 and rq[2]['id'] == CT and 'follows' not in rq[2], rq)
            pg.click('#bclose'); pg.wait_for_timeout(300)
            check('Q3 the Activity bar counts the notes in line', '3 prompt notes in line' in pg.locator('#actbar').inner_text(), pg.locator('#actbar').inner_text())
            # ---- Q3: the Action answers the line (here: by hand, as the stand-in) ----
            r0, r1, r2 = rq
            fput('guidegen', 'reconcile/move-cartridge-blow.json', {'id': CB, 'at': r1['at'], 'ok': True, 'question': None, 'prompt': 'NEW PROMPT CB', 'kept': 'the picture rules', 'changed': 'one blow, a smile at the end', 'unused': '', 'check': False, 'why': [], 'spent': 0.002})
            fput('guidegen', 'reconcile/move-controller-toss.json', {'id': CT, 'at': r2['at'], 'ok': True, 'question': None, 'prompt': 'NEW PROMPT CT', 'kept': 'the rest', 'changed': 'it spins', 'unused': '', 'check': False, 'why': [], 'spent': 0.002})
            pg.wait_for_function("JSON.parse(localStorage.getItem('aot-guide-prq')).length==0", timeout=20000); pg.wait_for_timeout(400)
            check('Q3 the Activity bar now says two new prompts to look at', '2 new prompts to look at' in pg.locator('#actbar').inner_text(), pg.locator('#actbar').inner_text())
            pg.click('#detail [data-anim="%s"]' % CT); pg.wait_for_selector('#gnew', timeout=15000)
            check('Q3 opening the animation later shows its answer with Keep and Discard', pg.input_value('#gnew') == 'NEW PROMPT CT' and pg.locator('#gkeep').count() == 1)
            pg.click('#gkeep'); pg.wait_for_timeout(200)
            check('Q3 Keep this prompt keeps it and clears the answer', pg.locator('#gprompt').inner_text() == 'NEW PROMPT CT' and 'move:controller_toss' not in json.loads(pg.evaluate("localStorage.getItem('aot-guide-pra')")))
            pg.click('#bclose'); pg.click('#detail [data-anim="%s"]' % CB); pg.wait_for_selector('#gnew', timeout=15000)
            check('Q3 the first note was answered by the later one built on it: one answer, the later note', pg.input_value('#gnew') == 'NEW PROMPT CB', pg.input_value('#gnew'))
            pg.click('#gdisc')
            # ---- Q4: Update and make the video ----
            mk = pg.locator('#gupdmk'); check('Q4 the button Update and make the video shows its price', mk.count() == 1 and '$0.50' in mk.inner_text(), mk.inner_text() if mk.count() else '')
            pg.fill('#gnote', 'he grins'); mk.click(); pg.wait_for_function("JSON.parse(localStorage.getItem('aot-guide-prq')).length==1", timeout=15000)
            r3 = FILES[('main', 'data/guide-reconcile.json')]['doc']['requests'][-1]
            check('Q4 the request says then make, with a video row of the next free take', r3.get('then') == 'make' and r3['row']['anim'] == CB and r3['row']['take'] == 4 and r3['row']['id'] == 'v-move-cartridge-blow-t4' and r3['row']['kind'] == 'video', r3)
            check('Q4 the sheet says the video is made by itself after', 'then the video is made by itself' in pg.locator('#gwait').inner_text(), pg.locator('#gwait').inner_text())
            fput('guidegen', 'reconcile/move-cartridge-blow.json', {'id': CB, 'at': r3['at'], 'ok': True, 'question': None, 'prompt': 'NEWER PROMPT CB', 'kept': 'all but the end', 'changed': 'a grin', 'unused': '', 'check': False, 'why': [], 'spent': 0.002, 'then': 'make', 'made': 'v-move-cartridge-blow-t4'})
            pg.wait_for_selector('#gmade', timeout=20000)
            check('Q4 a made answer keeps the new prompt and says the video is in the line', pg.locator('#gprompt').inner_text() == 'NEWER PROMPT CB' and 'v-move-cartridge-blow-t4' in pg.locator('#gmade').inner_text(), pg.locator('#gres').inner_text())
            pg.screenshot(path=os.path.join(out, 'guidequeue-%s-made.png' % name))
            pg.click('#bclose')
        else:
            pg.click('#detail [data-anim="%s"]' % CB); pg.wait_for_selector('#gq .qline[data-rid]', timeout=30000)
            pg.fill('#gnote', 'landscape note'); pg.click('#gupd'); pg.wait_for_function("document.getElementById('gwait')", timeout=15000)
            pg.locator('#gwait').scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(out, 'guidequeue-%s-wait.png' % name))
        check('Q5 %s: the sheet fits' % name, pg.evaluate("(()=>{const s=document.getElementById('sheet');return s.scrollWidth<=s.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth+1})()"))
        check('Q5 %s: no script errors' % name, not errs, errs)
        cx.close()
    br.close()
print('FAILS:', fails)
sys.exit(1 if fails else 0)
