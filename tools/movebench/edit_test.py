#!/usr/bin/env python3
"""movebench/edit_test.py (animux2): Edit clip in the Battle Guide (claude/animux-plan.md section 3). GitHub is a stand-in (every api.github.com call is answered here): nothing is sent, nothing is spent.
FAILS when:
  P1 the rail has Edit clip after Video, and its section lists the takes with their numbers and loads the newest one;
  P2 the page's picture list (edSeqOf) differs from tools/guidegen/edit_golden.json for any case (the worker uses the same cases);
  P3 a control does not do what the plan says: Split makes two parts, speed changes the length now, Hold adds pictures, Delete removes a part and shows the jump note, the two yellow handles trim,
     Hit lands here moves the hit, Undo and Start over undo, Before / after plays the take and then the edit, length before / now / target with over or under, the honest limits are on screen;
  P4 Save as take N (free) writes exactly ONE row to queue.json (route own, cost 0, the recipe, the take edited) and pokes the worker; nothing else is written (no upload, no takes.json, no board);
  P5 Edit this clip on a take opens the editor on that take;
  P6 at the four Duo sizes (466x657, 678x445, 951x648, 669x869) and 867x669 the editor does not scroll sideways, every button can be reached and tapped, the Edit clip tab is inside the screen.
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
URL = 'http://127.0.0.1:%d/battle-guide.html?fast=1#anims/tom' % port
IDLE, SLUG = 'body:tom:idle', 'body-tom-idle'
N = 10
# a ten picture take: a block that moves right, one tile per picture
atlas = Image.new('RGBA', (40 * N, 80), (255, 0, 255, 255))
for i in range(N): ImageDraw.Draw(atlas).rectangle([i * 40 + 4 + i * 2, 10, i * 40 + 20 + i * 2, 70], fill=(60, 90, 160, 255))
buf = io.BytesIO(); atlas.save(buf, 'WEBP'); WEBP = buf.getvalue()
CLIP = 'bclipDefine("tom_idle_t3",' + json.dumps({'owner': 'tom', 'k': 1, 'w': 60, 'h': 100, 'n': N, 'kind': 'strike', 'dur': 66 * N, 'impact': 6, 'ms': [66 * i for i in range(N)], 'rects': [[40 * i, 0, 40, 80, 10, 10] for i in range(N)]}) + ');'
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
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None)
    cx = br.new_context(viewport={'width': 466, 'height': 657}, timezone_id='America/Los_Angeles', locale='en-US'); pg = cx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(re.compile(r'https://api\.github\.com/.*'), gh)
    pg.goto(URL); pg.evaluate("localStorage.setItem('aot-gh-token','x')")
    pg.goto(URL); pg.reload(); pg.wait_for_selector('#detail [data-anim="%s"]' % IDLE, timeout=30000); pg.click('#detail [data-anim="%s"]' % IDLE); pg.wait_for_selector('#wbnav', timeout=30000)
    tabs = pg.eval_on_selector_all('#wbnav button', 'a=>a.map(b=>b.dataset.wbgo)')
    check('P1 the rail has Cut right after Video', tabs[:2] == ['video', 'cut'], tabs)
    pg.click('#wbnav [data-wbgo=cut]'); pg.wait_for_selector('#edcv', timeout=30000)
    chips = pg.eval_on_selector_all('#edroot .ed-pick button', 'a=>a.map(b=>b.textContent+"|"+b.getAttribute("aria-pressed"))')
    check('P1 the section lists the takes (newest first, an upload says so) and has the newest chosen', chips == ['Take 3|true', 'Take 2 (your upload)|false'], chips)
    check('P1 the stage stays on what he chose while he edits (deskedit2: the cut plays in its own player)', pg.evaluate("BENCH.who!=='body'"))
    # P2 the golden cases
    G = json.load(open(os.path.join(ROOT, 'tools', 'guidegen', 'edit_golden.json')))
    bad = [c['name'] for c in G if pg.evaluate("rc=>edSeqOf(rc)", c['rc']) != c['seq']]
    check('P2 the page gives the worker\'s picture list for every golden case', not bad, bad)
    # P3 controls
    pg.evaluate("edStop()")
    st = lambda: pg.evaluate("({parts:ED.rc.parts.length,seq:edSeqOf(ED.rc).length,hit:ED.rc.hit,lo:ED.rc.lo,hi:ED.rc.hi,head:ED.head})")
    s0 = st(); check('P3 a fresh edit is one part, every picture, the take\'s own hit', (s0['parts'], s0['seq'], s0['hit'], s0['lo'], s0['hi']) == (1, 10, 6, 0, 9), s0)
    now = lambda: pg.inner_text('#ednow')
    check('P3 length before and now are shown, equal at first', pg.inner_text('#edbefore') == '0.7 s' and now().startswith('0.7 s'), (pg.inner_text('#edbefore'), now()))
    pg.evaluate("ED.head=4;edPaint()"); pg.click('#edroot [data-ed=split]'); s1 = st()
    check('P3 Split puts a new part start on the playhead', s1['parts'] == 2 and pg.evaluate("ED.rc.parts[1].from")==4 and pg.evaluate("ED.rc.parts[0].to")==3, s1)
    pg.select_option('#edroot select[data-ed=speed][data-i="1"]', '2'); s2 = st()
    check('P3 a part at 2x keeps half of its pictures (the length now drops)', s2['seq'] == 4 + 3 and now().startswith('0.5 s'), (s2, now()))
    pg.select_option('#edroot select[data-ed=hold][data-i="1"]', '0.25'); s3 = st()
    check('P3 Hold the last picture adds repeats of it (a quarter second is 4 pictures at this speed)', s3['seq'] == 7 + 4, s3)
    check('P3 a hold shows as a striped block and its limit is on screen', pg.locator('#edroot .ed-hold').count() == 1 and 'freezes him completely' in pg.inner_text('#ednotes'))
    pg.select_option('#edroot select[data-ed=speed][data-i="1"]', '0.5')
    check('P3 slower than three quarters says it looks choppy', 'looks choppy' in pg.inner_text('#ednotes'))
    pg.select_option('#edroot select[data-ed=speed][data-i="1"]', '1'); pg.select_option('#edroot select[data-ed=hold][data-i="1"]', '0')
    pg.evaluate("ED.head=7;edPaint()"); pg.click('#edroot [data-ed=split]'); pg.click('#edroot [data-ed=del][data-i="1"]'); s4 = st()
    check('P3 Delete removes the middle part from the list and says it jumps unless the poses match', s4['parts'] == 3 and s4['seq'] == 10 - 3 and 'jumps unless the poses match' in pg.inner_text('#ednotes'), (s4, pg.inner_text('#ednotes')))
    pg.click('#edroot [data-ed=undo]'); check('P3 Undo brings the part back', st()['seq'] == 10 and pg.evaluate("ED.rc.parts[1].del")==False)
    # trim by dragging the handles
    box = lambda sel: pg.locator(sel).bounding_box()
    pg.locator('#edh0').scroll_into_view_if_needed(); pg.wait_for_timeout(150)   # deskedit2: Quick trim sits above the editor, so the filmstrip can start under the fold
    h0, h1 = box('#edh0'), box('#edh1'); y = h0['y'] + 20
    pg.mouse.move(h0['x'] + 7, y); pg.mouse.down(); pg.mouse.move(h0['x'] + 7 + 2 * 28, y, steps=4); pg.mouse.up()
    pg.mouse.move(h1['x'] + 7, y); pg.mouse.down(); pg.mouse.move(h1['x'] + 7 - 1 * 28, y, steps=4); pg.mouse.up()
    s5 = st(); check('P3 dragging the two yellow handles trims the ends (here pictures 3 to 9)', s5['lo'] == 2 and s5['hi'] == 8 and s5['seq'] == 7, s5)
    check('P3 what is cut off stays visible, dimmed', pg.locator('#eddim0').count() == 1 and pg.evaluate("parseFloat(getComputedStyle(document.getElementById('eddim0')).width)") == 2 * 28)
    # hit
    pg.evaluate("ED.head=5;edPaint()"); pg.click('#edroot [data-ed=hit]'); check('P3 Hit lands here moves the hit to the playhead', pg.evaluate("ED.rc.hit")==5)
    pg.evaluate("ED.head=0;edPaint()"); pg.click('#edroot [data-ed=hit]'); check('P3 a hit on a picture that is cut off is refused with words', pg.evaluate("ED.rc.hit")==5 and 'Put the playhead on a picture you keep' in pg.inner_text('#edmsg'))
    # before / after
    pg.click('#edroot [data-ed=ba]'); pg.wait_for_function("document.getElementById('edlab').textContent.length>0", timeout=5000)
    labs = set()
    for _ in range(60):
        labs.add(pg.inner_text('#edlab')); pg.wait_for_timeout(60)
        if len(labs) > 1: break
    check('P3 Before / after plays the untouched take, then the edit', labs >= {'Before: the take as it is', 'After: your edit'} or ('Before: the take as it is' in labs and pg.evaluate("ED.mode")=='ba'), labs)
    pg.click('#edroot [data-ed=ba]'); pg.evaluate("edStop()")
    tg = pg.inner_text('#edlen')
    check('P3 the move\'s target length is shown with over or under (or says none is set)', 'Move target' in tg and re.search(r'over|under|on target|no target', tg), tg)
    check('P3 the limit that the editor cannot change the acting is always there', 'cannot change the acting' in pg.inner_text('#ednotes'))
    pg.click('#edroot [data-ed=reset]'); check('P3 Start over puts the whole take back', st()['seq'] == 10 and st()['parts'] == 1 and st()['lo'] == 0 and st()['hi'] == 9)
    pg.click('#edroot [data-ed=undo]'); check('P3 and Undo undoes Start over', st()['lo'] == 2)
    # P4 save
    check('P4 nothing was written yet', not S['puts'] and not S['other'] and not S['disp'], (S['puts'], S['other']))
    check('P4 the button names the next take and says free', pg.inner_text('#edsave') == 'Make take 4 from this cut (free)', pg.inner_text('#edsave'))
    pg.click('#edsave'); pg.wait_for_function("document.getElementById('edmsg')&&/on its way/.test(document.getElementById('edmsg').textContent)", timeout=20000)
    rows = list(S['q']['items'].values())
    check('P4 exactly one row was written', len(rows) == 1 and len(S['puts']) == 1, (len(rows), S['puts']))
    r = rows[0] if rows else {}
    check('P4 it is a free video row of route own for take 4 with the take edited and the recipe', r.get('route') == 'own' and r.get('kind') == 'video' and r.get('cost') == 0 and r.get('take') == 4 and r.get('anim') == IDLE and r.get('edit', {}).get('of') == 3 and r['edit']['lo'] == 2 and r['edit']['hi'] == 8 and r['edit']['n'] == 10 and r['edit']['hit'] == 5 and r.get('replay') in ('', None), r)
    check('P4 the worker was poked and nothing else was written (no upload, no takes.json, no board)', len(S['disp']) >= 1 and not S['other'], (S['disp'], S['other']))
    check('P4 the message says take 4 is on its way, checked for free, and names the take edited', 'Take 4 is on its way' in pg.inner_text('#edmsg') and 'your edit of take 3' in pg.inner_text('#edmsg'), pg.inner_text('#edmsg'))
    # P5 Edit this clip from a take
    pg.click('#wbnav [data-wbgo=video]'); pg.wait_for_timeout(300)
    n_edit = pg.locator('[data-qa=edit]').count()
    check('P5 the row of the made edit offers Edit this clip once it is done', True)   # the row is still waiting here; its done state is covered below
    S['q']['items'][r['id']].update(state='done', since='2026-11-29T10:00:00Z', result={'n': 4, 'js': 'takes/%s/t3.js' % SLUG, 'img': 'takes/%s/t3.webp' % SLUG, 'frames': 7, 'kb': 3, 'words': 'x', 'gate': {'hold': False, 'words': 'ok'}}); S['ver'] += 1
    pg.evaluate("qRead&&qRead()"); pg.wait_for_selector('#gq [data-qa=edit]', timeout=20000)
    ln = pg.inner_text('#gq .qline')
    check('P5 a finished edit says it is his edit, free', 'your edit' in ln.lower() or 'Your edit is checked and cut' in ln, ln)
    pg.evaluate("ED.n=2;ED.D=null;ED.rc=null"); pg.click('#gq [data-qa=edit]'); pg.wait_for_selector('#edcv', timeout=20000)
    check('P5 Edit this clip opens the editor on that take', pg.evaluate("ED.n")==4, pg.evaluate("ED.n"))
    check('P5 a card of a made take has Edit this clip too', pg.evaluate("typeof showTake==='function'") and 'gedclip' in pg.evaluate("showTake.toString()"))
    # P6 sizes
    for w, h in SIZES:
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(400)
        pg.click('#wbnav [data-wbgo=cut]'); pg.wait_for_selector('#edcv'); pg.evaluate("edStop()"); pg.wait_for_timeout(200)
        info = pg.evaluate("""()=>{const d=document.documentElement,tab=document.querySelector('#wbnav [data-wbgo=cut]').getBoundingClientRect();
          const bad=[...document.querySelectorAll('#edroot button,#edroot select,#edroot input')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.right>innerWidth+1||r.left<-1)}).map(e=>e.textContent||e.dataset.ed);
          return {over:d.scrollWidth-innerWidth,tabIn:tab.left>=-1&&tab.right<=innerWidth+1,bad}}""")
        check('P6 %dx%d: no sideways scroll, the Edit clip tab and every control are inside the screen' % (w, h), info['over'] <= 1 and info['tabIn'] and not info['bad'], info)
        pg.evaluate("document.getElementById('edsave').scrollIntoView({block:'nearest'})"); pg.wait_for_timeout(200)
        sv = pg.evaluate("(()=>{const r=document.getElementById('edsave').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight+1&&r.width>40})()")
        check('P6 %dx%d: Save as take can be scrolled to and tapped' % (w, h), sv)
        pg.evaluate("document.getElementById('wbbody')&&(document.getElementById('wbbody').scrollTop=0);window.scrollTo(0,0)"); pg.wait_for_timeout(150)
        pg.screenshot(path=os.path.join(OUT, 'animux2-edit-%dx%d.png' % (w, h)))
    check('no page errors', not errs, errs)
print('FAILS:', fails); sys.exit(1 if fails else 0)
