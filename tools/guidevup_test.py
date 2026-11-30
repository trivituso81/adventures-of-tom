#!/usr/bin/env python3
"""guidevup1 test: python3 tools/guidevup_test.py [outdir]
Upload my own video in the Battle Guide (Tom 2026-11-29: "upload my own animation in the battle guide just like how I can upload my own images ... After uploading
I need a way to still put it through the animation configurator"). GitHub is a stand-in (every api.github.com call is answered here): nothing is sent, nothing is spent.
V1 every animation's Body video section has Upload my own video, with the file input for MP4, MOV and WebM.
V2 the instant refusals, free and word for word: not a video, over 40 MB, over 12 seconds. Nothing is sent.
V3 a good video: the confirm plays it, names the take number, has Flip it, Use it and Cancel; it fits in portrait and landscape; Cancel sends nothing.
V4 Use it: the file is saved first to branch guidegen at uploads/vid-<slug>-t<n>-<seconds>.mp4 (bytes unchanged), then ONE video row (route own, replay = that file,
   flip as ticked, cap 0), then the worker is poked.
V5 while the worker checks it: "Checking your video. About 3 minutes." and "Take 1. Your upload. Free."
V6 done: "Your video is checked and cut. Watch it here." with Use this one, Upload a different one, Keep the old one; the take card says "your upload, free".
V7 failed: the worker's words and Upload my own video; a failure that says Try again offers Try again (free), which adds the next take from the same file.
Saves pictures in outdir (default tools/shots). Prints FAILS: []."""
import base64, datetime, functools, http.server, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading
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
IDLE, SLUG = 'body:tom:idle', 'body-tom-idle'

TMP = tempfile.mkdtemp(prefix='guidevup-')
def video(name, secs, w=360, h=640):
    p = os.path.join(TMP, name)
    r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'color=c=0xFF00FF:s=%dx%d:r=12:d=%g' % (w, h, secs), '-vf', 'drawbox=x=iw/3:y=ih/6:w=iw/3:h=ih*2/3:color=0x3c5aa0:t=fill',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', p], capture_output=True, text=True); assert r.returncode == 0, r.stderr
    return p
GOOD, LONG = video('good.mp4', 2), video('long.mp4', 13)
BIG = os.path.join(TMP, 'big.mp4'); shutil.copy(GOOD, BIG); open(BIG, 'ab').write(b'\0' * (40 * 1024 * 1024 + 16))
TXT = os.path.join(TMP, 'notes.txt'); open(TXT, 'w').write('not a video')

def iso(sec_ago=0): return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=sec_ago)).strftime('%Y-%m-%dT%H:%M:%SZ')
def b64(b): return base64.b64encode(b).decode()
S = {'q': {'v': 1, 'items': {}}, 'ver': 0, 'qputs': [], 'ups': [], 'disp': [], 'order': []}
TAKES = {'anims': {IDLE: {'takes': [], 'spent': 0, 'stop': False}}}
def setq(*rows): S['q'] = {'v': 1, 'items': {r['id']: r for r in rows}}; S['ver'] += 1
def wset(rid, **kw): S['q']['items'][rid].update(kw); S['ver'] += 1

def gh(route):
    rq = route.request; u = rq.url; m = re.search(r'/repos/[^/]+/[^/]+/(.*?)(\?|$)', u); path = m.group(1) if m else ''
    def js(o, status=200, headers=None): route.fulfill(status=status, content_type='application/json', body=json.dumps(o), headers=dict({'Access-Control-Allow-Origin': '*', 'Access-Control-Expose-Headers': 'ETag'}, **(headers or {})))
    if rq.method == 'OPTIONS': return route.fulfill(status=204, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*'})
    if path == 'dispatches': S['disp'].append(json.loads(rq.post_data or '{}')); return route.fulfill(status=204, body='', headers={'Access-Control-Allow-Origin': '*'})
    if path == 'contents/queue.json':
        if rq.method == 'GET': return js({'sha': 'q%d' % S['ver'], 'content': b64(json.dumps(S['q']).encode())}, headers={'ETag': '"q%d"' % S['ver']})
        body = json.loads(rq.post_data)
        if body.get('sha') != 'q%d' % S['ver']: return js({}, 409)
        S['q'] = json.loads(base64.b64decode(body['content']).decode()); S['ver'] += 1; S['qputs'].append(body['message']); S['order'].append('row')
        return js({'content': {'sha': 'q%d' % S['ver']}})
    if path.startswith('contents/uploads/') and rq.method == 'PUT':
        body = json.loads(rq.post_data); S['ups'].append({'path': path[len('contents/'):], 'msg': body['message'], 'branch': body.get('branch'), 'bytes': base64.b64decode(body['content'])}); S['order'].append('file')
        return js({'content': {'sha': 'up'}}, 201)
    if path == 'contents/takes.json': return js({'sha': 't', 'content': b64(json.dumps(TAKES).encode())})
    return js({'message': 'Not Found'}, 404)

with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None)
    cx = br.new_context(viewport={'width': 390, 'height': 844}, timezone_id='America/Los_Angeles', locale='en-US'); pg = cx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(re.compile(r'https://api\.github\.com/.*'), gh)
    pg.goto(URL); pg.evaluate("localStorage.setItem('aot-gh-token','x')")
    def open_idle():
        pg.goto(URL); pg.reload(); pg.wait_for_selector('#detail [data-anim="%s"]' % IDLE); pg.click('#detail [data-anim="%s"]' % IDLE); pg.wait_for_selector('#gq')
    def pick(sel, path):
        with pg.expect_file_chooser() as fc: pg.click(sel)
        fc.value.set_files(path)
    VB = '#gq [data-qvup] [data-qa=vupload]'
    def err_is(t): pg.wait_for_function("t=>{const e=document.querySelector('#gq [data-qvup] .qerr');return e&&e.textContent===t}", arg=t, timeout=20000)
    LINE = "(rid)=>{const e=document.querySelector('#gq .qline[data-rid=\"'+rid+'\"]');if(!e)return null;return {t:e.querySelector('.qtext').firstChild.textContent,w:(e.querySelector('.qwhen')||{}).textContent||'',b:[...e.querySelectorAll('button')].map(x=>x.textContent)}}"

    # V1
    setq(); open_idle(); pg.wait_for_selector(VB, timeout=20000)
    check('V1 the Body video section has Upload my own video, with a line saying what it takes', pg.locator(VB).inner_text() == 'Upload my own video' and 'flat magenta' in pg.locator('#gq [data-qvup] .hint').inner_text())
    check('V1 the file input takes MP4, MOV and WebM', pg.get_attribute('#upvidfile', 'accept') == 'video/mp4,video/quicktime,video/webm,.mp4,.mov,.m4v,.webm')
    # V2
    for lab, f, words in (('a text file', TXT, 'That file is not a video. Send an MP4, MOV or WebM.'), ('a video over 40 MB', BIG, 'That video is over 40 MB.'), ('a video of 13 seconds', LONG, 'That video is longer than 12 seconds. Cut it to the move itself.')):
        pick(VB, f); err_is(words)
        check('V2 %s is refused at once, word for word' % lab, pg.locator('#gq [data-qvup] .qerr').inner_text() == words and pg.locator('#gq .qvprev').count() == 0)
    check('V2 a refused file sends nothing', not S['ups'] and not S['qputs'] and not S['disp'], (S['ups'], S['qputs']))
    # V3
    pick(VB, GOOD); pg.wait_for_selector('#gq .qvprev', timeout=20000)
    ct = pg.locator('#gq [data-qvup] .qconf').inner_text()
    check('V3 the confirm names the take and says nothing changes in the game until Use this one', 'Use this video as take 1 of ' in ct and 'Nothing changes in the game until you tap Use this one.' in ct, ct)
    check('V3 Flip it, Use it and Cancel', 'Flip it (mirror)' in ct and pg.eval_on_selector_all('#gq [data-qvup] .qconf button', 'a=>a.map(b=>b.textContent)') == ['Use it', 'Cancel'])
    pg.wait_for_function("(()=>{const v=document.querySelector('#gq .qvprev');return v&&v.readyState>=1&&v.videoHeight===640})()", timeout=20000)
    check('V3 the video plays in the confirm (its own pictures, 640 tall)', True)
    for nm, w, h in (('portrait', 390, 844), ('landscape', 844, 390)):
        pg.set_viewport_size({'width': w, 'height': h}); pg.evaluate("document.querySelector('#gq [data-qvup] .qconf').scrollIntoView({block:'nearest'})"); pg.wait_for_timeout(300)
        check('V3 the confirm fits in ' + nm, pg.evaluate("(()=>{const b=document.querySelector('#gq [data-qvup] .qconf').getBoundingClientRect();return b.width>0&&b.left>=0&&b.right<=innerWidth+1})()"))
        pg.screenshot(path=os.path.join(out, 'guidevup-confirm-%s.png' % nm))
    pg.set_viewport_size({'width': 390, 'height': 844})
    pg.click('#gq [data-qvup] [data-qa=vupno]'); pg.wait_for_function("!document.querySelector('#gq .qvprev')", timeout=20000)
    check('V3 Cancel throws the video away and sends nothing', not S['ups'] and not S['qputs'] and pg.locator(VB).count() == 1)
    # V4
    pick(VB, GOOD); pg.wait_for_selector('#gq [data-qa=vupflip]', timeout=20000); pg.check('#gq [data-qa=vupflip]'); pg.wait_for_timeout(200)
    check('V4 Flip it mirrors the preview', 'scaleX(-1)' in (pg.get_attribute('#gq .qvprev', 'style') or ''))
    pg.click('#gq [data-qvup] [data-qa=vupuse]'); pg.wait_for_function("document.querySelector('#gq .qline[data-rid]')", timeout=20000)
    rows = list(S['q']['items'].values()); up = S['ups'][0] if S['ups'] else {}
    check('V4 the file was saved once to guidegen at uploads/vid-body-tom-idle-t1-<seconds>.mp4, bytes unchanged',
          len(S['ups']) == 1 and re.match(r'^uploads/vid-body-tom-idle-t1-\d+\.mp4$', up.get('path', '')) and up['branch'] == 'guidegen' and up['msg'] == 'guide: upload video body-tom-idle [skip ci]' and up['bytes'] == open(GOOD, 'rb').read(), {k: v for k, v in up.items() if k != 'bytes'})
    r = rows[0] if rows else {}
    check('V4 then ONE video row: id v-body-tom-idle-t1, route own, replay that file, flip true, take 1, cap 0, queued (file first, row second)',
          len(rows) == 1 and r['id'] == 'v-body-tom-idle-t1' and r['kind'] == 'video' and r['lane'] == 'vid' and r['route'] == 'own' and r['replay'] == up.get('path') and r['flip'] is True and r['take'] == 1 and r['cap'] == 0 and r['state'] == 'queued' and r['anim'] == IDLE and r['who'] == 'tom' and S['order'] == ['file', 'row'], (r, S['order']))
    check('V4 and the worker is poked once', S['disp'] == [{'event_type': 'guide-work'}], S['disp'])
    # V5
    wset('v-body-tom-idle-t1', state='checking', since=iso(20)); pg.wait_for_function("document.querySelector('#gq .qline[data-state=checking]')", timeout=20000); L = pg.evaluate(LINE, 'v-body-tom-idle-t1')
    check('V5 checking: "Checking your video. About 3 minutes." and "Take 1. Your upload. Free."', L['t'] == 'Checking your video. About 3 minutes. ' and L['w'] == 'Take 1. Your upload. Free.', L)
    # V6
    wset('v-body-tom-idle-t1', state='done', since=iso(0), result={'n': 1, 'js': 'takes/body-tom-idle/t1.js', 'img': 'takes/body-tom-idle/t1.webp', 'frames': 24, 'kb': 300, 'words': 'a loop', 'gate': {'hold': False, 'words': 'The clip gate found nothing wrong.'}})
    pg.wait_for_function("document.querySelector('#gq .qline[data-state=done]')", timeout=20000); L = pg.evaluate(LINE, 'v-body-tom-idle-t1')
    check('V6 done: the line and its buttons (Edit this clip, animux2, comes last)', L['t'] == 'Your video is checked and cut. Watch it here.' and L['b'] == ['Use this one', 'Upload a different one', 'Keep the old one', 'Edit this clip'] and 'your upload' in L['w'], L)
    pg.wait_for_selector('#gtakecard h3', timeout=20000)
    check('V6 the take card says it is your upload and free', pg.locator('#gtakecard h3').text_content() == 'Take 1 (your upload, free)', pg.locator('#gtakecard h3').inner_text())
    check('V6 while its line has the buttons, the plain Upload my own video button steps aside', pg.locator(VB).count() == 0)
    pg.screenshot(path=os.path.join(out, 'guidevup-done.png'))
    # V7
    setq({**S['q']['items']['v-body-tom-idle-t1'], 'state': 'failed', 'result': None, 'why': 'The background is not one flat magenta.', 'do': 'Make the video on a plain magenta background (FF00FF), or send one with a see-through background, then tap Upload my own video.'})
    pg.wait_for_function("document.querySelector('#gq .qline[data-state=failed]')", timeout=20000); L = pg.evaluate(LINE, 'v-body-tom-idle-t1')
    check('V7 a failed upload says what to fix and has the one button Upload my own video', L['t'].startswith('Failed: The background is not one flat magenta.') and L['b'] == ['Upload my own video'], L)
    wset('v-body-tom-idle-t1', why='The video came back but checking it did not finish.', do='Tap Try again.')
    pg.wait_for_function("[...document.querySelectorAll('#gq .qline[data-state=failed] button')].length===2", timeout=20000); L = pg.evaluate(LINE, 'v-body-tom-idle-t1')
    check('V7 a failure that says Try again offers Try again (free) and Upload my own video', L['b'] == ['Try again (free)', 'Upload my own video'], L)
    n0 = len(S['ups']); pg.click('#gq .qline[data-state=failed] [data-qa=retry]'); pg.wait_for_function("document.querySelector('#gq .qline[data-rid=\"v-body-tom-idle-t2\"]')", timeout=20000)
    r2 = S['q']['items'].get('v-body-tom-idle-t2') or {}
    check('V7 Try again adds take 2 from the same file, route own, with no new upload', r2.get('route') == 'own' and r2.get('replay') == up.get('path') and r2.get('take') == 2 and r2.get('flip') is True and len(S['ups']) == n0, r2)
    check('V7 no error on the page', not errs, errs)
    br.close()
shutil.rmtree(TMP, ignore_errors=True)
print('FAILS:', fails); sys.exit(1 if fails else 0)
