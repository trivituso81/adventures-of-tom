#!/usr/bin/env python3
"""guideclear1 test: python3 tools/guideclear_test.py [outdir]
The Battle Guide's make-a-video flow says what is happening (Tom 2026-11-28). GitHub is a stand-in (every api.github.com call is answered here), so nothing is asked for and nothing is spent.
C1 a take being made: the wait words (checking is about 4 minutes, measured), and a second line with the take number, when it was asked for, the price charged once, and no Make button to tap again.
C2 a ready take: the line says which take and when it was made; the take card says the same over the picture; the New take box is labelled with the take number.
C3 the New take box says Loading while the files come, and shows the picture when they arrive.
C4 a take whose file does not load says it is made and saved and nothing more was spent, with Load it again (free); the tap loads it and sends no request that costs money.
C5 the Today chip adds up what was asked for today, here and in all; a row from yesterday is not counted.
C6 the time words: today, yesterday, an older date, minutes and hours ago.
Saves pictures in outdir (default tools/shots). Prints FAILS: []."""
import base64, datetime, functools, http.server, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'shots'); os.makedirs(out, exist_ok=True)
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)[:600]))
    if not ok: fails.append(name)

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/battle-guide.html?fast=1#anims/tom' % port

IDLE = 'body:tom:idle'
def iso(sec_ago): return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=sec_ago)).strftime('%Y-%m-%dT%H:%M:%SZ')
def b64(b): return base64.b64encode(b).decode()
TAKE_JS = open(os.path.join(ROOT, 'data/clips/tom-idle.js'), 'rb').read()      # a real cut clip stands in for the take's two files
TAKE_IMG = open(os.path.join(ROOT, 'art/clips/tom-idle.webp'), 'rb').read()
S = {'q': {'v': 1, 'items': {}}, 'ver': 0, 'img_fail': 0, 'img_wait': 0, 'writes': [], 'gets': []}
def row(rid, **kw):
    r = {'id': rid, 'kind': 'video', 'lane': 'vid', 'route': 'wan', 'anim': IDLE, 'who': 'tom', 'take': 1, 'prompt': 'p', 'promptRev': 1, 'start': 'tom', 'note': '', 'cap': 1, 'at': iso(60), 'state': 'queued',
         'since': iso(60), 'tries': 0, 'cost': 0, 'why': '', 'do': '', 'result': None, 'use': None, 'left': False, 'dry': False, 'replay': '', 'startPic': '', 'pad': 0.8}
    r.update(kw); return r
def setq(*rows): S['q'] = {'v': 1, 'items': {r['id']: r for r in rows}}; S['ver'] += 1
RES = {'n': 6, 'js': 'takes/body-tom-idle/t6.js', 'img': 'takes/body-tom-idle/t6.webp', 'frames': 40, 'kb': 850, 'words': 'a loop', 'gate': {'hold': False, 'words': 'The checks passed.'}}
TAKES = {'anims': {IDLE: {'takes': [], 'spent': 0, 'stop': False}}}

def gh(route):
    rq = route.request; u = rq.url; m = re.search(r'/repos/[^/]+/[^/]+/(.*?)(\?|$)', u); path = m.group(1) if m else ''
    def js(o, status=200, headers=None): route.fulfill(status=status, content_type='application/json', body=json.dumps(o), headers=dict({'Access-Control-Allow-Origin': '*', 'Access-Control-Expose-Headers': 'ETag'}, **(headers or {})))
    if rq.method == 'OPTIONS': return route.fulfill(status=204, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*'})
    if rq.method != 'GET': S['writes'].append((rq.method, path)); return js({}, 200)
    S['gets'].append(path)
    if path == 'contents/queue.json': return js({'sha': 'q%d' % S['ver'], 'content': b64(json.dumps(S['q']).encode())}, headers={'ETag': '"q%d"' % S['ver']})
    if path == 'contents/takes.json': return js({'sha': 't', 'content': b64(json.dumps(TAKES).encode())})
    if path == 'contents/takes/body-tom-idle/t6.js': return js({'sha': 'j', 'content': b64(TAKE_JS)})
    if path == 'contents/takes/body-tom-idle/t6.webp':
        if S['img_fail'] > 0: S['img_fail'] -= 1; return js({'message': 'boom'}, 500)
        if S['img_wait']: __import__('time').sleep(S['img_wait'])
        return js({'sha': 'w', 'content': b64(TAKE_IMG)})
    return js({'message': 'Not Found'}, 404)

with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None)
    cx = br.new_context(viewport={'width': 466, 'height': 657}, timezone_id='America/Los_Angeles', locale='en-US'); pg = cx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(re.compile(r'https://api\.github\.com/.*'), gh)
    pg.goto(URL); pg.evaluate("localStorage.setItem('aot-gh-token','x')")

    # ---- C6 the time words (the page's own functions) ----
    W = pg.evaluate("""()=>{const at=m=>new Date(Date.now()-m*60000).toISOString();const n=new Date();const noon=new Date(n.getFullYear(),n.getMonth(),n.getDate(),12,0,0);
      return {now:agoWords(at(0)),m1:agoWords(at(1)),m5:agoWords(at(5)),h1:agoWords(at(61)),h3:agoWords(at(185)),d2:agoWords(at(60*49)),
        today:whenWords(noon.toISOString()),yest:whenWords(new Date(noon-86400000).toISOString()),old:whenWords(new Date(noon-5*86400000).toISOString()),none:whenWords('')};}""")
    check('C6 minutes and hours ago', (W['now'], W['m1'], W['m5'], W['h1'], W['h3'], W['d2']) == ('just now', '1 minute ago', '5 minutes ago', '1 hour ago', '3 hours ago', '2 days ago'), W)
    check('C6 today, yesterday and an older date, with the clock time', W['today'] == 'today 12:00 PM' and W['yest'] == 'yesterday 12:00 PM' and re.match(r'^[A-Z][a-z]{2} \d{1,2} 12:00 PM$', W['old'] or '') and W['none'] == '', W)

    def open_idle():
        pg.goto(URL); pg.reload(); pg.wait_for_selector('#detail [data-anim="%s"]' % IDLE); pg.click('#detail [data-anim="%s"]' % IDLE); pg.wait_for_selector('#gq')
    LINE = "(rid)=>{const e=document.querySelector('#gq .qline[data-rid=\"'+rid+'\"]');if(!e)return null;return {t:e.querySelector('.qtext').firstChild.textContent,w:(e.querySelector('.qwhen')||{}).textContent||'',b:[...e.querySelectorAll('button')].map(x=>x.textContent)}}"

    # ---- C1 a take being made ----
    setq(row('v6', take=6, state='making', at=iso(200), since=iso(100), cost=0, fal={'est': 0.5, 'request_id': 'r'}))
    open_idle(); pg.wait_for_selector('#gq .qline[data-rid=v6]'); L = pg.evaluate(LINE, 'v6')
    check('C1 making: "Making the video. About 2 minutes."', L and L['t'] == 'Making the video. About 2 minutes. ', L)
    check('C1 the second line: take number, when it was asked for, the price charged once, 6 to 8 minutes (measured on five real requests), nothing more to tap',
          L and re.match(r'^Take 6\. Asked today \d{1,2}:\d\d [AP]M\. \$0\.50, charged once\. Usually ready 6 to 8 minutes after the tap\. Nothing more to tap\.$', L['w']), L)
    check('C5 a video the service has accepted already counts in Today', pg.locator('#gtd').inner_text() == 'Today: $0.50 here (1 take), $0.50 in all', pg.locator('#gtd').inner_text())
    check('C1 no button makes another video while this one is being made', L and L['b'] == [] and pg.locator('#gq [data-qa=make]').count() == 0, L)
    pg.set_viewport_size({'width': 466, 'height': 1700}); pg.locator('#gq').scroll_into_view_if_needed(); pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(out, 'guideclear-making.png')); pg.set_viewport_size({'width': 466, 'height': 657})
    S['q']['items']['v6'].update(state='checking', since=iso(20), cost=0.5); S['ver'] += 1
    pg.wait_for_function("(document.querySelector('#gq .qline[data-rid=v6] .qtext')||{textContent:''}).textContent.indexOf('Checking')>0", timeout=20000); L = pg.evaluate(LINE, 'v6')
    check('C1 checking: "Made. Checking it. About 4 minutes." (measured: 2.9 and 4.8 minutes) with the same second line', L['t'] == 'Made. Checking it. About 4 minutes. ' and L['w'].startswith('Take 6. Asked today ') and '$0.50, charged once.' in L['w'], L)

    # ---- C2 and C3: the take is ready; its files arrive after a moment ----
    S['img_wait'] = 2.5
    S['q']['items']['v6'].update(state='done', since=iso(240), result=RES); S['ver'] += 1
    pg.wait_for_selector('#gtakecard', timeout=20000)
    check('C3 while the files come the New take box says "Loading take 6..."', pg.locator('#gtload').count() == 1 and pg.locator('#gtload').inner_text() == 'Loading take 6...', pg.locator('#gnewbox').inner_html()[:200])
    pg.locator('#gnewbox').scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(out, 'guideclear-loading.png'))
    pg.wait_for_function("document.getElementById('cvn')&&document.getElementById('cvn').width>10", timeout=30000)
    check('C3 the picture shows and the loading words are gone', pg.locator('#gtload').count() == 0)
    L = pg.evaluate(LINE, 'v6')
    check('C2 the line: "Ready. Watch it here." with its three buttons', L['t'] == 'Ready. Watch it here.' and L['b'] == ['Use this one', 'Make another ($0.50)', 'Keep the old one', 'Edit this clip'], L)
    check('C2 the second line says which take and when it was made', re.match(r'^Take 6, made today \d{1,2}:\d\d [AP]M \(4 minutes ago\)\. \$0\.50\.$', L['w']), L)
    tw = pg.locator('#gtwhen').inner_text()
    check('C2 the take card says the same over the picture', re.match(r'^Take 6, made today \d{1,2}:\d\d [AP]M \(4 minutes ago\)\.$', tw), tw)
    check('C2 the box is labelled "New take 6"', pg.locator('#gnewlab').inner_text() == 'New take 6')
    pg.set_viewport_size({'width': 466, 'height': 1700}); pg.locator('#gq').scroll_into_view_if_needed(); pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(out, 'guideclear-ready.png')); pg.set_viewport_size({'width': 466, 'height': 657})
    pg.evaluate("(()=>{const o=Date.now.bind(Date);Date.now=()=>o()+185000;})()")   # three minutes pass
    pg.wait_for_function("document.getElementById('gtwhen').textContent.indexOf('7 minutes ago')>0&&document.querySelector('#gq .qwhen').textContent.indexOf('7 minutes ago')>0", timeout=20000)
    check('C2 the minutes keep counting on the take card without the picture being loaded again', pg.locator('#gtload').count() == 0 and pg.evaluate("document.getElementById('cvn').width") > 10)

    # ---- C7 Use this one answers where it was tapped (useseen1) ----
    pg.locator('#gq [data-qa="use"]').scroll_into_view_if_needed(); pg.evaluate("window.scrollBy(0,-200)"); pg.wait_for_timeout(200)
    pg.click('#gq [data-qa="use"]'); pg.wait_for_timeout(700)
    U = pg.evaluate("(()=>{const y=document.getElementById('guseyes');if(!y)return {there:false};const r=y.getBoundingClientRect(),b=document.querySelector('#gq [data-qa=use]').getBoundingClientRect();return {there:true,top:Math.round(r.top),bottom:Math.round(r.bottom),vh:innerHeight,btn:Math.round(b.bottom),text:document.getElementById('guseconf').innerText.slice(0,40)}})()")
    check('C7 a tap on Use this one shows "This changes the game" with Yes, use it on the screen', U.get('there') and 0 <= U['top'] and U['bottom'] <= U['vh'] and U['text'].startswith('This changes the game'), U)
    pg.screenshot(path=os.path.join(out, 'guideclear-use.png'))
    pg.click('#gusecan')

    # ---- C5 the Today chip ----
    S['img_wait'] = 0; pg.reload(); pg.wait_for_selector('#detail [data-anim="%s"]' % IDLE); pg.click('#detail [data-anim="%s"]' % IDLE); pg.wait_for_selector('#gq')
    lj = row('lj5', anim='move:lounge_pass_flex', take=5, state='done', at=iso(900), since=iso(600), cost=0.75, result=dict(RES, n=5))
    old = row('old', take=5, state='done', left=True, at=iso(86400 * 2), since=iso(86400 * 2), cost=0.5, result=dict(RES, n=5))
    pic = row('p1', kind='picture', lane='pic', anim='', take=0, state='done', at=iso(1200), since=iso(1100), cost=0.15, result={'path': 'startpics/tom-hero.png', 'main': True})
    S['q']['items'].update({'lj5': lj, 'old': old, 'p1': pic}); S['ver'] += 1
    hour = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-8))).hour * 60 + datetime.datetime.now().minute
    if hour >= 25: pg.wait_for_function("(document.getElementById('gtd')||{textContent:''}).textContent.indexOf('in all')>0&&document.getElementById('gtd').textContent.indexOf('1.40')>0", timeout=20000)
    td = pg.locator('#gtd').inner_text()
    if hour >= 25: check('C5 "Today: $0.50 here (1 take), $1.40 in all": the row from two days ago is not counted', td == 'Today: $0.50 here (1 take), $1.40 in all', td)
    else: print('skip C5 exact sum: it is within 20 minutes after midnight in Los Angeles, so the 20 minute old rows are yesterday')

    # ---- C4 a take that does not load ----
    S['img_fail'] = 1; S['writes'].clear()
    open_idle(); pg.wait_for_selector('#gtfail', timeout=30000); ft = pg.locator('#gtfail p').inner_text()
    check('C4 a take that did not load says it is made and saved and that nothing more was spent', ft == 'Take 6 is made and saved, but it did not load here. Nothing more was spent.', ft)
    check('C4 with the button "Load it again (free)"', pg.locator('#gtreload').inner_text() == 'Load it again (free)')
    pg.locator('#gtakecard').scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(out, 'guideclear-notloaded.png'))
    pg.click('#gtreload'); pg.wait_for_function("document.getElementById('cvn')&&document.getElementById('cvn').width>10", timeout=30000)
    check('C4 the tap loads the same take and saves nothing (no request that could cost money)', pg.locator('#gtfail').count() == 0 and S['writes'] == [], S['writes'])

    # ---- T1 to T4 guidetakes1: the count line and the Takes list ----
    S['img_wait'] = 0
    def tk(n, ago, cost, words, **kw):
        t = {'n': n, 'at': iso(ago), 'made': iso(ago - 100), 'cost': cost, 'status': 'new', 'js': 'takes/body-tom-idle/t6.js', 'img': 'takes/body-tom-idle/t6.webp', 'frames': 40, 'kb': 850, 'words': 'a loop', 'gate': {'hold': False, 'words': words}}
        t.update(kw); return t
    TAKES['anims'][IDLE] = {'takes': [tk(1, 86400 * 3, 0.5, 'The checks passed. Nothing else to say about it.'), tk(2, 86400 * 3 - 900, 0.5, 'The clip hardly moves.', status='still', why='The clip hardly moves in the middle.'),
        tk(3, 86400 * 2, 0.5, 'Feet slid.'), tk(4, 3000, 0.5, 'The checks passed.'), tk(5, 900, 0.5, 'The checks passed.'), tk(6, 600, 0.54, 'The checks passed. Edges clean.')], 'spent': 3.04, 'stop': False}
    setq(row('v6', take=6, state='done', at=iso(700), since=iso(600), cost=0.54, result=RES, use={'state': 'live', 'at': iso(100), 'since': iso(100), 'build': 'x', 'why': ''}))
    open_idle(); pg.wait_for_selector('#gtl .tkrow', timeout=20000)
    cnt = pg.locator('#gtcnt').inner_text()
    check('T1 the count line under the status line: takes so far, the total, how many today, which is in the game', re.match(r'^6 takes so far, \$3\.04\. \d today\. Take 6 is in the game\.$', cnt), cnt)
    check('T1 the count line sits right under the status line (before the take card)', pg.evaluate("document.getElementById('gq').nextElementSibling.id==='gtcnt'"))
    rows = pg.evaluate("[...document.querySelectorAll('#gtl .tkrow')].map(b=>b.innerText.replace(/\\s+/g,' '))")
    check('T2 the list has one row per take, newest first', [r.split(' ')[1] for r in rows] == ['6', '5', '4', '3', '2', '1'], rows)
    check('T2 a row says the number, when, the cost and the check in short words, and marks In the game', 'In the game' in rows[0] and '$0.54' in rows[0] and 'The checks passed.' in rows[0] and 'made' in rows[0] and 'ago' in rows[0], rows[0])
    check('T2 a take that hardly moves says so; the short words are one sentence', 'Hardly moves' in rows[4] and rows[5].endswith('The checks passed.'), rows[4:])
    pg.set_viewport_size({'width': 466, 'height': 1900}); pg.locator('#gq').scroll_into_view_if_needed(); pg.wait_for_timeout(400); pg.screenshot(path=os.path.join(out, 'guidetakes-list.png')); pg.set_viewport_size({'width': 466, 'height': 657})
    pg.wait_for_function("document.getElementById('cvn')&&document.getElementById('cvn').width>10", timeout=30000); S['writes'].clear()
    pg.click('#gtl [data-tk="4"]'); pg.wait_for_selector('#gnewlab:has-text("New take 4")', timeout=20000)
    check('T3 a tap on an older take shows that take in the New take box', pg.locator('#gnewlab').inner_text() == 'New take 4' and pg.locator('#gtl [data-tk="4"]').get_attribute('aria-pressed') == 'true', pg.locator('#gnewlab').inner_text())
    pg.wait_for_function("document.getElementById('cvn')&&document.getElementById('cvn').width>10", timeout=30000)
    check('T3 it loads the picture, saves nothing, and Showing is marked on that row', S['writes'] == [] and 'Showing' in pg.locator('#gtl [data-tk="4"]').inner_text(), S['writes'])
    check('T4 an older take shows no decision button on the card and says the buttons act on the newest', pg.locator('#gtakecard #guse').count() == 0 and 'older take' in pg.locator('#gtold').inner_text() and 'take 6' in pg.locator('#gtold').inner_text(), pg.locator('#gtakecard').inner_text()[:200])
    pg.locator('#gtake').scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(out, 'guidetakes-older.png'))
    pg.click('#gtl [data-tk="6"]'); pg.wait_for_selector('#gnewlab:has-text("New take 6")', timeout=20000)
    check('T3 a tap on the newest take goes back to it and the older-take note is gone', pg.locator('#gtold').count() == 0 and pg.locator('#gtl [data-tk="6"]').get_attribute('aria-pressed') == 'true')
    TAKES['anims'][IDLE] = {'takes': [], 'spent': 0, 'stop': False}; setq()

    # ---- the same sheet in landscape: nothing wider than the page ----
    pg.set_viewport_size({'width': 678, 'height': 445}); pg.wait_for_timeout(400)
    check('landscape: the page is not wider than the screen', pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1"))
    pg.locator('#gq').scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(out, 'guideclear-landscape.png'))
    open_idle(); TAKES['anims'][IDLE] = {'takes': [tk(1, 600, 0.5, 'The checks passed.'), tk(2, 300, 0.5, 'Feet slid.')], 'spent': 1.0, 'stop': False}; pg.reload(); pg.wait_for_selector('#detail [data-anim="%s"]' % IDLE); pg.click('#detail [data-anim="%s"]' % IDLE); pg.wait_for_selector('#gtl .tkrow', timeout=20000)
    check('T5 landscape: the Takes list fits the screen', pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1"))
    pg.locator('#gtl').scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(out, 'guidetakes-landscape.png'))
    check('no script error on the page', not errs, errs[:3])
    br.close()
srv.shutdown()
print('FAILS:', fails)
sys.exit(1 if fails else 0)
