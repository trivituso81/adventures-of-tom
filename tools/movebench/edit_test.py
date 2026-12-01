#!/usr/bin/env python3
"""movebench/edit_test.py (cutdraft1, card c-cutdraft): a tap on a take in the Video tab plays that take in the whole-move preview before Use this one, and the Cut tab fits the Duo and desktop sizes.
GitHub is a stand-in (every api.github.com call is answered here): nothing is sent, nothing is spent. Tom (2026-11-30): "i should be able to preview something immediately after editing it so i can tweak and preview tweak and preview".
FAILS when:
  T1 a tap on a take does not put that take's pictures into the preview frame (the frame's clip has the take's picture count), or the words over the preview do not say which take is playing and that it is not in the game yet;
  T2 the preview replays with the take (the frame's clip is the take's while it plays) and the spec the frame is sent has no cut while a take plays (a take is a new video: the game's cut does not belong to it);
  T3 the words' button, a tap on the take that is in the game, or editing the cut puts the game's own video back in the frame and removes the words, and nothing was written (no row, no file, no board);
  T4 at the four Duo sizes (466x657, 678x445, 951x648, 669x869) and 867x669 the Cut tab does not scroll sideways, its controls and the take words are inside the screen.
Pictures go to outdir (default tools/shots/movebench). Usage: python3 -I tools/movebench/edit_test.py [outdir]. Prints FAILS: [] when all pass."""
import base64, functools, http.server, io, json, os, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)))); import railshim
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'shots', 'movebench'); os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)[:400]), flush=True)
    if not ok: fails.append(name)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/battle-guide.html#anims/move:kettlebell_swing' % port
IDLE, SLUG = 'move:kettlebell_swing', 'move-kettlebell_swing'
N = 10
# a ten picture take: a block that moves right, one tile per picture
atlas = Image.new('RGBA', (40 * N, 80), (255, 0, 255, 255))
for i in range(N): ImageDraw.Draw(atlas).rectangle([i * 40 + 4 + i * 2, 10, i * 40 + 20 + i * 2, 70], fill=(60, 90, 160, 255))
buf = io.BytesIO(); atlas.save(buf, 'WEBP'); WEBP = buf.getvalue()
CLIP = 'bclipDefine("take_t3",' + json.dumps({'owner': 'tom', 'k': 1, 'w': 60, 'h': 100, 'n': N, 'kind': 'strike', 'dur': 66 * N, 'impact': 6, 'ms': [66 * i for i in range(N)], 'rects': [[40 * i, 0, 40, 80, 10, 10] for i in range(N)], 'feet': [[10, 30] for i in range(N)]}) + ');'
def b64(b): return base64.b64encode(b).decode()
TAKES = {'anims': {IDLE: {'takes': [{'n': 3, 'status': 'new', 'route': 'wan', 'cost': 0.4, 'js': 'takes/%s/t3.js' % SLUG, 'img': 'takes/%s/t3.webp' % SLUG, 'frames': N, 'kb': 3, 'words': '0 to 27 step 3', 'gate': {'hold': False, 'words': 'ok'}, 'video': 'takes/%s/t3.mp4' % SLUG, 'marks': {'first': 0, 'last': 0.9, 'hit': 0.6}, 'at': '2026-11-28T10:00:00Z', 'made': '2026-11-28T10:05:00Z'},
                                         {'n': 2, 'status': 'new', 'route': 'own', 'cost': 0, 'js': 'takes/%s/t3.js' % SLUG, 'img': 'takes/%s/t3.webp' % SLUG, 'frames': N, 'kb': 3, 'words': 'x', 'gate': {'hold': False, 'words': 'ok'}, 'at': '2026-11-27T10:00:00Z'}], 'spent': 0.4, 'stop': False}}}
S = {'q': {'v': 1, 'items': {}}, 'ver': 0, 'puts': [], 'other': [], 'disp': []}
def gh(route):
    rq = route.request; u = rq.url; m = re.search(r'/repos/[^/]+/[^/]+/(.*?)(\?|$)', u); path = m.group(1) if m else ''
    def js(o, status=200, headers=None): route.fulfill(status=status, content_type='application/json', body=json.dumps(o), headers=dict({'Access-Control-Allow-Origin': '*', 'Access-Control-Expose-Headers': 'ETag'}, **(headers or {})))
    if rq.method == 'OPTIONS': return route.fulfill(status=204, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*'})
    if path == 'dispatches': S['disp'].append(json.loads(rq.post_data or '{}')); return route.fulfill(status=204, body='', headers={'Access-Control-Allow-Origin': '*'})
    if path == 'contents/queue.json':
        if rq.method == 'GET': return js({'sha': 'q%d' % S['ver'], 'content': b64(json.dumps(S['q']).encode())}, headers={'ETag': '"q%d"' % S['ver']})
        body = json.loads(rq.post_data)
        if body.get('sha') != 'q%d' % S['ver']: return js({}, 409)
        S['q'] = json.loads(base64.b64decode(body['content']).decode()); S['ver'] += 1; S['puts'].append(body['message']); return js({'content': {'sha': 'q%d' % S['ver']}})
    if rq.method != 'GET': S['other'].append((rq.method, path)); return js({'content': {'sha': 'x'}}, 201)
    if path == 'contents/takes.json': return js({'sha': 't', 'content': b64(json.dumps(TAKES).encode())})
    if path == 'contents/takes/%s/t3.js' % SLUG: return js({'sha': 'j', 'content': b64(CLIP.encode())})
    if path == 'contents/takes/%s/t3.webp' % SLUG: return js({'sha': 'w', 'content': b64(WEBP)})
    return js({'message': 'Not Found'}, 404)


SIZES = [(466, 657), (678, 445), (951, 648), (669, 869), (867, 669)]
FRN = r"""(c)=>BENCH.fr.contentWindow.eval('(function(c){return typeof BCLIPS==="undefined"?null:(BCLIPS[c]||{}).n})')(c)"""
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None)
    cx = br.new_context(viewport={'width': 951, 'height': 648}, timezone_id='America/Los_Angeles', locale='en-US'); pg = cx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)+' | '+str(getattr(e,'stack',''))[:300]))
    pg.route(re.compile(r'https://api\.github\.com/.*'), gh)
    pg.goto(URL); pg.evaluate("localStorage.setItem('aot-gh-token','x')")
    pg.goto(URL); pg.reload(); pg.wait_for_selector('#bnstart', state='visible', timeout=90000)
    pg.click('#bnstart'); pg.wait_for_function('()=>BENCH.tl&&BENCH.tl.run', timeout=120000)

    CL = pg.evaluate("WB.draft&&WB.draft.body&&WB.draft.body.clip") or pg.evaluate("msLive(WB.id).body.clip")
    n0 = pg.evaluate(FRN, CL)
    check('T0 the game plays a body video for this move (%s) in the frame' % CL, bool(CL) and n0 and n0 != N, (CL, n0))
    pg.click('#wbnav [data-wbgo=build]'); pg.click('#wbsubtabs [data-wbgo=takes]'); pg.wait_for_selector('#gtake .tkrow, #detail .tkrow, .tkrow', timeout=60000)
    rows = pg.eval_on_selector_all('.tkrow', 'a=>a.map(b=>b.dataset.tk+"|"+b.disabled)')
    check('T0 the take list shows the two takes of the stand-in', len(rows) >= 2, rows)
    S['puts'].clear(); S['other'].clear(); S['disp'].clear()
    pg.click('.tkrow[data-tk="3"]')
    try: pg.wait_for_function("()=>{const t=document.getElementById('tkpv');return t&&!t.hidden&&t.textContent.length>0}", timeout=60000); ok = True
    except Exception: ok = False
    words = pg.inner_text('#tkpv') if ok else ''
    check('T1 the words over the preview say which take plays and that it is not in the game yet', ok and 'Take 3 is playing' in words and 'not in the game yet' in words, words)
    try: pg.wait_for_function("(c)=>("+FRN+")(c)==%d" % N, arg=CL, timeout=60000); ok = True
    except Exception: ok = False
    check('T1 the frame\'s clip is now the take (%d pictures)' % N, ok, pg.evaluate(FRN, CL))
    pg.wait_for_timeout(1500)
    check('T2 the preview is playing (replayed with the take), not stopped on an error', pg.evaluate("!!(BENCH.tl&&BENCH.tl.run)"), pg.evaluate("JSON.stringify(BENCH.st)"))
    pg.screenshot(path=os.path.join(OUT, 'cutdraft-takepv.png'))
    sent = pg.evaluate("(()=>{const l=takePvLive();return {cut:!!(l.body&&l.body.cut),clip:l.body&&l.body.clip}})()")
    check('T2 the spec sent to the frame while a take plays has no cut and names the clip', sent['cut'] is False and sent['clip'] == CL, sent)
    check('T3 nothing was written while previewing (no row, no file, no board)', not S['puts'] and not S['other'] and not S['disp'], (S['puts'], S['other']))
    pg.click('#tkpv [data-tkpv=off]')
    try: pg.wait_for_function("(c)=>("+FRN+")(c)!=%d" % N, arg=CL, timeout=60000); ok = True
    except Exception: ok = False
    check('T3 the words\' button puts the game\'s own video back in the frame and hides the words', ok and pg.evaluate("document.getElementById('tkpv').hidden"), pg.evaluate(FRN, CL))
    # a take again, then editing the cut turns it off
    pg.click('.tkrow[data-tk="3"]'); pg.wait_for_function("()=>{const t=document.getElementById('tkpv');return t&&!t.hidden}", timeout=60000)
    pg.click('#wbnav [data-wbgo=cut]'); pg.wait_for_selector('#edcv', timeout=60000); pg.evaluate("edStop()")
    pg.select_option('#edroot select[data-ed=speed][data-i="0"]', '2'); pg.wait_for_timeout(600)
    check('T3 editing the cut stops the take preview (the take is not in the game, so the cut would not show)', pg.evaluate("document.getElementById('tkpv').hidden") and not pg.evaluate("takePvOn()"), pg.evaluate("takePvOn()"))
    try: pg.wait_for_function("(c)=>("+FRN+")(c)!=%d" % N, arg=CL, timeout=60000); ok = True
    except Exception: ok = False
    check('T3 and the frame has the game\'s own video again', ok)
    check('T3 still nothing written', not S['puts'] and not S['other'] and not S['disp'], (S['puts'], S['other']))
    # T4 sizes
    for w, h in SIZES:
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(500)
        pg.click('#wbnav [data-wbgo=cut]'); pg.wait_for_selector('#edcv'); pg.evaluate("edStop()"); pg.wait_for_timeout(200)
        info = pg.evaluate("""()=>{const d=document.documentElement,tab=document.querySelector('#wbnav [data-wbgo=cut]').getBoundingClientRect();
          const bad=[...document.querySelectorAll('#edroot button,#edroot select,#edroot input')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.right>innerWidth+1||r.left<-1)}).map(e=>e.textContent||e.dataset.ed);
          return {over:d.scrollWidth-innerWidth,tabIn:tab.left>=-1&&tab.right<=innerWidth+1,bad}}""")
        check('T4 %dx%d: no sideways scroll, the Cut tab and every control are inside the screen' % (w, h), info['over'] <= 1 and info['tabIn'] and not info['bad'], info)
        pg.click('#wbnav [data-wbgo=build]'); pg.click('#wbsubtabs [data-wbgo=takes]'); pg.wait_for_selector('.tkrow'); pg.click('.tkrow[data-tk="3"]')
        try: pg.wait_for_function("()=>{const t=document.getElementById('tkpv');return t&&!t.hidden}", timeout=30000); ok = True
        except Exception: ok = False
        info = pg.evaluate("""()=>{const t=document.getElementById('tkpv').getBoundingClientRect();return {over:document.documentElement.scrollWidth-innerWidth,inside:t.left>=-1&&t.right<=innerWidth+1&&t.width>40}}""") if ok else {}
        check('T4 %dx%d: the take words are shown inside the screen without sideways scroll' % (w, h), ok and info['over'] <= 1 and info['inside'], info)
        pg.click('#tkpv [data-tkpv=off]'); pg.wait_for_timeout(200)
        pg.screenshot(path=os.path.join(OUT, 'cutdraft-%dx%d.png' % (w, h)))
    check('no page errors', not errs, errs)
print('FAILS:', fails); sys.exit(1 if fails else 0)
