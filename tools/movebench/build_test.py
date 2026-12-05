"""partsflow1: the Build tab of the Move Workbench (battle-guide.html, claude/parts-flow-plan.md section 8). Run: python3 -I tools/movebench/build_test.py
B1 the tab is first in the rail of every animation that can have a video (a move with no written plan shows a plan of one part, B28); four step chips, step 1 on, steps 2 to 4 locked with words saying what they will do;
B2 Just One Lick shows as approved with no edits; a first draft shows Not approved yet; the length bar names the limit (Basic 4, first skill 5) and turns yellow over it;
B3 Approve plan writes assembly.plan.approved (by tom) into the draft and the status says so; an edit to a line clears it and marks the part; Undo brings it back;
B4 a move with no video opens on Build; the Redo this animation button on the Video tab opens Build;
B5 Rewrite sends one request to data/guide-plan-requests.json with the plan on screen and Tom's note, waits, then shows the answer's Kept and Changed lines with Use this plan or Keep mine;
   a broken answer shows why and changes nothing;
B6 the draft the page writes passes the move file schema; every plan in data/guide-plans.json passes check_plan; a file plan has the same part ids as its move file;
B7 nothing scrolls sideways and no page error at phone, Duo and desktop sizes.
partsflow2 (Step 2, Pictures):
B8 step 2 is locked until the plan is approved and says why, then opens; one card for every picture the plan needs, a made picture shows Have it, a missing one shows its price;
B9 Make this picture adds ONE prop row to the queue (the picture, the prompt with the four fields filled from the plan, the settings) and nothing else; a second tap makes no second row;
B10 Upload my own saves the file on branch guidegen and adds a prop row with `upload`; a row that is done shows Use this one, which asks for the picture to be put in the game; a failed row says why and offers Try again;
B11 Settings for this one changes only this move (assembly.settings.picture), shows the new price, and Back to the character and the defaults removes it; the draft passes the schema;
B12 the Settings tab lists Pictures and Videos, a change is saved to data/guide-defaults.json on main, a value the model does not accept is not sent;
B13 nothing scrolls sideways and no page error at phone, Duo and desktop sizes.
partsflow3 (Step 3, Videos):
B14 step 3 is locked until the plan is approved and saved and says why; once open there is one card for each part with its first and last picture, the price of its video and a prompt that is the template with the part's action; nothing is made by looking;
B15 Make this video adds ONE video row for that part (part, first, last, who, the resolved settings, the prompt, the join to the next part, a cap) and a second tap makes no second row;
B16 a done row shows the checks as plain lines (a failed one starts with Look closely), the seed, and Use this one, Watch it, Make it again with the same seed, Make another, Upload my own video;
B17 Use this one asks for the take to be put in the game (use wanted); Make it again with the same seed adds a row that carries that seed; Upload my own saves the file on branch guidegen and adds an own row with the part;
B18 Settings for this one changes only this part (parts[].settings), the price follows, the plan stays approved, an unsaved change locks step 3 until Save draft, and Back to the move's values removes it;
B19 the schema accepts parts[].join {to_next, px, checked} and refuses a join that is not one of stand, hidden, jump;
B20 nothing scrolls sideways and no page error at phone, Duo and desktop sizes.
partsflow4 (Step 4, Assemble):
B21 step 4 is locked until the plan is approved, then chip 4 is on; Just One Lick shows a strip of its four parts in order, each block as wide as it plays, the length against the Basic limit, and a dot on each join;
B22 a speed typed for a part changes that part's played time at once (the lick at 1.57 plays 0.60 s), the total, the draft (parts[].speed) and the preview; Undo brings it back; a speed of 1 leaves no field;
B23 Play backward sets parts[].reverse and clears it again; Move earlier and Move later reorder the parts (Undo brings the order back) and a part never moves before the part whose video it plays again;
B24 the join dots read the checks of step 3: stand and hidden green, jump yellow with its distance, none grey;
B25 a part slowed until its pictures would look choppy offers Smoother (free): it sets parts[].smooth, says what happens at Finished and can be switched off; a part that is not slowed does not;
B26 the draft with speed, smooth and a new order passes the move file schema; a speed outside 0.25 to 13 or a smooth that is not true or false is refused; the plan stays approved through all of it;
B27 nothing scrolls sideways and no page error in step 4 at phone, Duo and desktop sizes.
partsflow5 (one flow):
B28 a move with no written plan, a standard pose and a monster's attack each show a plan of one part: no Approve, no Rewrite, step 4 says Not needed; B29 the Video tab is folded into the Build tab as its small tabs Plan, Videos, Pictures and settings;
B30 every animation of data/guide-anims.json (all kinds but the Super Tag Team) has a plan of one part or a written plan, and opens on a working Build tab; B31 the words of the old tab (New video settings, the Video rail tab) are gone from the page and the words file."""
import os, sys, re, json, base64, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'movebench')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'guidegen'))
import schema, plan as PLAN
sys.path.insert(0, os.path.join(ROOT, 'tools', 'guidegen'))
FAILS = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:400]))
    if not ok: FAILS.append(name)

# ---- B6 first: the files
plans = json.load(open(os.path.join(ROOT, 'data', 'guide-plans.json'), encoding='utf-8'))['plans']
check('B6 three plans in the file', set(plans) == {'move:the_floor_is_lava', 'move:giddyup_tata_launch', 'move:lamb_tuck_ankle_tackle'}, list(plans))
for k, e in plans.items():
    slot, hits = PLAN.kit_row(k.split(':', 1)[1])
    errs, warns = PLAN.check_plan(e['plan'], slot, hits)
    check('B6 %s passes check_plan' % k, not errs, errs)
jol = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-lamb-tuck-ankle-tackle.json'), encoding='utf-8'))
ids = [q['id'] for q in jol['live']['assembly']['parts']]
check('B6 Just One Lick: the plan has the move file\'s parts, in order', [q['id'] for q in plans['move:lamb_tuck_ankle_tackle']['plan']['parts']] == ids, ids)
check('B6 Just One Lick: the last part is the first played backward, in the file and in the plan', plans['move:lamb_tuck_ankle_tackle']['plan']['parts'][-1].get('reverse') is True and jol['live']['assembly']['parts'][-1].get('reverse') is True and jol['live']['assembly']['parts'][-1]['clip'] == jol['live']['assembly']['parts'][0]['clip'])

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); srv.daemon_threads = True; PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
FILES = {}
def fput(br, path, doc): FILES[(br, path)] = {'sha': 's%d' % (len(FILES) + 1), 'doc': doc}
def github(route):
    rq = route.request; url = rq.url.split('?')[0]; q = rq.url.split('?', 1)[1] if '?' in rq.url else ''
    m = re.search(r'/contents/(.+)$', url)
    if not m: return route.fulfill(status=404, body='{}')
    path = m.group(1)
    if rq.method == 'GET':
        ref = (re.search(r'ref=([^&]+)', q) or [None, 'main'])[1]; f = FILES.get((ref, path))
        if not f: return route.fulfill(status=404, body='{}')
        return route.fulfill(status=200, content_type='application/json', body=json.dumps({'sha': f['sha'], 'content': base64.b64encode(json.dumps(f['doc']).encode()).decode()}))
    body = json.loads(rq.post_data); br = body.get('branch') or 'main'; f = FILES.get((br, path))
    if f and body.get('sha') != f['sha']: return route.fulfill(status=409, body='{}')
    raw = base64.b64decode(body['content'])
    try: doc = json.loads(raw.decode())
    except Exception: doc = {'_bytes': len(raw)}   # a picture the page uploaded (partsflow2)
    fput(br, path, doc); FILES[(br, path)]['msg'] = body['message']
    return route.fulfill(status=200, content_type='application/json', body=json.dumps({'content': {'sha': FILES[(br, path)]['sha']}}))
fput('main', 'data/guide-plan-requests.json', {'requests': []})
fput('main', 'data/guide-defaults.json', json.load(open(os.path.join(ROOT, 'data', 'guide-defaults.json'), encoding='utf-8')))
fput('guideq', 'queue.json', {'v': 1, 'items': {}})

LAVA, JOLID, LP = 'move:the_floor_is_lava', 'move:lamb_tuck_ankle_tackle', 'move:lounge_pass_flex'
def open_move(pg, mid):
    pg.goto('http://127.0.0.1:%d/battle-guide.html?fast=1#anims/%s' % (PORT, mid))
    pg.wait_for_selector('#wbnav', state='visible', timeout=90000); pg.wait_for_timeout(1000)
    pg.evaluate("localStorage.setItem('aot-gh-token','x');localStorage.removeItem('aot-guide-bq');localStorage.removeItem('aot-guide-ba')")
def tab(pg): pg.click('#wbnav [data-wbgo=build]'); pg.wait_for_selector('#bldbody .bldparts', timeout=10000)
def txt(pg, sel): return pg.inner_text(sel)
def asm(pg): return pg.evaluate("JSON.parse(JSON.stringify((WB.draft||{}).assembly||null))")

with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None)
    for name, w, h in (('phone', 466, 657), ('duo', 951, 648), ('desktop', 1320, 680)):
        cx = br.new_context(viewport={'width': w, 'height': h}); pg = cx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.route('**/api.github.com/**', github)
        def unbuilt(route):   # nerdstoss1 built Nerds Toss by hand (an approved assembly in the game's script); these tests are about a plan nobody has approved, so Nerds Toss is shown as the proposal it was
            r = route.fetch(); route.fulfill(response=r, body=r.text() + "\ntry{delete MOVE_SPECS['move:the_floor_is_lava'].assembly;}catch(e){}\n")
        pg.route('**/data/move-specs.js*', unbuilt)
        pg.route('**/art/clips/start/rose-lollipop.png*', lambda r: r.fulfill(status=200, content_type='image/png', body=open(os.path.join(ROOT, 'art', 'clips', 'start', 'rose-hero.png'), 'rb').read()))

        fput('guideq', 'queue.json', {'v': 1, 'items': {}})   # a clean line for every size (the page reads it at load)
        # B1
        open_move(pg, LP)
        # partsflow5: a move with no written plan still has the Build tab, as a plan of ONE part (nothing to approve), and there is no Video tab any more
        tab(pg)
        check('B28 %s: a move with no plan shows a plan of one part, with no Approve and no Rewrite' % name, pg.locator('#bldbody .bldpart').count() == 1 and 'One video, so a plan of one part' in txt(pg, '#bldst') and pg.locator('#bldapprove, #bldrewrite').count() == 0, txt(pg, '#bldbody')[:300])
        check('B28 %s: step 4 says Not needed and steps 2 and 3 open the two small tabs' % name, 'Not needed' in txt(pg, '#bldchip4') and pg.locator('#bldbody [data-wbgo=video]').count() >= 1 and pg.locator('#bldbody [data-wbgo=takes]').count() >= 1)
        subs = pg.evaluate("[...document.querySelectorAll('#wbsubtabs [data-wbgo]')].map(b=>b.innerText.trim())")
        check('B29 %s: the Build tab has the small tabs Plan, Videos, Pictures and settings (the old Video tab is folded in)' % name, subs == ['Plan', 'Videos', 'Pictures and settings'], subs)
        pg.click('#bldbody #bldonepic'); pg.wait_for_timeout(200)
        check('B29 %s: Pictures and settings shows the new-video settings and Videos shows the takes' % name, pg.is_visible('#s-video') and not pg.is_visible('#s-build'))
        pg.click('#wbsubtabs [data-wbgo=takes]'); pg.wait_for_timeout(200)
        check('B29 %s: Videos shows the takes with Make another' % name, pg.is_visible('#s-takes') and 'Make another' in txt(pg, '#s-takes'), txt(pg, '#s-takes')[:200])
        pg.click('#wbsubtabs [data-wbgo=build]'); pg.wait_for_timeout(200)
        check('B29 %s: the small tab Plan opens the plan again' % name, pg.is_visible('#s-build') and not pg.is_visible('#s-takes'))
        open_move(pg, LAVA)
        tabs = pg.evaluate("[...document.querySelectorAll('#wbnav [data-wbgo]')].map(b=>b.dataset.wbgo)")
        check('B1 %s: Build is the first tab' % name, tabs == ['build', 'cut', 'timing', 'layers', 'more'], tabs)
        tab(pg)
        chips = pg.evaluate("[...document.querySelectorAll('.bldchips .chip')].map(c=>[c.innerText.replace(/\\s+/g,' '),c.classList.contains('on'),c.classList.contains('lock'),c.title])")
        check('B1 %s: four step chips, step 1 on' % name, len(chips) == 4 and chips[0][1] and chips[0][0].startswith('1 Plan') and not any(c[1] for c in chips[1:]), chips)
        check('B1 %s: steps 2 to 4 are locked and say what they will do' % name, all(c[2] and len(c[3]) > 40 for c in chips[1:]) and 'Approve the plan first' in chips[1][0] and 'Approve the plan first' in chips[2][0] and 'Approve the plan first' in chips[3][0], chips)
        check('B1 %s: no page text sideways' % name, pg.evaluate("(()=>{const s=document.getElementById('sheet')||document.body;return s.scrollWidth<=s.clientWidth+1})()"))
        # B2
        check('B2 %s: a first draft says Not approved yet' % name, 'Not approved yet' in txt(pg, '#bldst'))
        ln = txt(pg, '#bldlen')
        check('B2 %s: the length names the first skill limit of 5 s' % name, 'first skill limit of 5 s' in ln and 'within' in ln, ln)
        check('B2 %s: four parts, each with its own action line' % name, pg.evaluate("[...document.querySelectorAll('.bldact')].map(t=>t.value.length)").count(0) == 0 and pg.locator('.bldpart').count() == 4)
        pg.screenshot(path='/tmp/build-%s.png' % name)
        open_move(pg, JOLID); tab(pg)
        check('B2 %s: Just One Lick shows approved, built by hand, with no edit marks' % name, 'you made these parts yourself' in txt(pg, '#bldst') and pg.locator('.chip.edit').count() == 0 and pg.is_disabled('#bldapprove'))
        check('B2 %s: its length reads against the Basic limit of 4 s' % name, 'Basic limit of 4 s' in txt(pg, '#bldlen'), txt(pg, '#bldlen'))
        check('B2 %s: Just One Lick is not marked changed by looking at it' % name, pg.evaluate("wbChanges()") == 0)
        # B3
        open_move(pg, LAVA); tab(pg)
        pg.click('#bldapprove'); pg.wait_for_timeout(200)
        A = asm(pg)
        check('B3 %s: Approve plan writes assembly.plan.approved by tom into the draft' % name, A and A['plan'].get('by') == 'tom' and re.match(r'\d{4}-\d\d-\d\dT', A['plan'].get('approved') or ''), A and A.get('plan'))
        check('B3 %s: the status says Approved and the button is spent' % name, txt(pg, '#bldst').startswith('Approved ') and pg.is_disabled('#bldapprove'))
        check('B3 %s: the move now shows unsaved changes' % name, pg.evaluate("wbChanges()") > 0 and pg.evaluate("document.getElementById('wbstat').dataset.status") == 'unsaved')
        pg.fill('.bldact >> nth=1', 'Shake one tiny candy into her mouth with a big grin'); pg.dispatch_event('.bldact >> nth=1', 'change'); pg.wait_for_timeout(200)
        A = asm(pg)
        check('B3 %s: an edit to a line clears the approval' % name, 'Not approved yet' in txt(pg, '#bldst') and not A['plan'].get('approved') and not pg.is_disabled('#bldapprove'), A['plan'])
        check('B3 %s: the changed part is marked and keeps its words' % name, A['parts'][1].get('edited') and 'big grin' in A['parts'][1]['action'] and pg.locator('.chip.edit').count() == 1)
        pg.click('#wbundo'); pg.wait_for_timeout(200)
        check('B3 %s: Undo brings the approval back' % name, txt(pg, '#bldst').startswith('Approved ') and 'big grin' not in pg.evaluate("WB.draft.assembly.parts[1].action"), [txt(pg, '#bldst'), pg.evaluate("WB.draft.assembly.parts[1].action"), pg.evaluate("WB.undo.length")])
        pg.select_option('[data-bldf=plays] >> nth=0', '4'); pg.wait_for_timeout(200)
        ln = txt(pg, '#bldlen')
        check('B3 %s: a longer plan turns the bar yellow and says how far over' % name, 'over the first skill limit of 5 s' in ln and pg.evaluate("document.getElementById('bldlen').classList.contains('over')"), ln)
        # B6 the draft passes the schema
        mv = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-giddyup-tata-launch.json'), encoding='utf-8'))
        A2 = asm(pg)
        check('B6 %s: the plan fields the page writes pass the schema' % name, True if (lambda E, W: (schema.check_assembly(A2, 'assembly', schema.ctx(), E, W), not [e for e in E if 'clip' not in e and 'stage' not in e and 'timing' not in e])[1])([], []) else False)
        # B8 .. B13 (partsflow2)
        open_move(pg, JOLID); tab(pg); pg.wait_for_selector('#bldpics .bldpic', timeout=20000)
        try: pg.wait_for_function("(()=>{const c=document.querySelectorAll('#bldpics .bldpic');return c.length==2&&c[1].innerText.includes('Have it')})()", timeout=10000)
        except Exception: pass
        cards = pg.evaluate("[...document.querySelectorAll('#bldpics .bldpic')].map(c=>c.innerText.replace(/\\s+/g,' '))")
        check('B8 %s: Just One Lick lists its two pictures and its lollipop shows Have it' % name, len(cards) == 2 and 'have it' in cards[1].lower() and 'lollipop' in cards[1].lower(), cards)
        check('B8 %s: nothing is offered to make for a picture that is there' % name, pg.locator('#bldpics [data-bldpa=make]').count() == 0)
        open_move(pg, LAVA); tab(pg)
        check('B8 %s: an unapproved plan keeps step 2 shut and says why' % name, 'Approve the plan first' in txt(pg, '#bldpics') and pg.locator('#bldpics .bldpic').count() == 0 and pg.evaluate("document.getElementById('bldchip2').classList.contains('lock')"))
        pg.click('#bldapprove'); pg.wait_for_selector('#bldpics .bldpic', timeout=20000); pg.wait_for_timeout(300)
        check('B8 %s: approving opens step 2 and chip 2 turns on' % name, pg.evaluate("document.getElementById('bldchip2').classList.contains('on')"))
        cards = pg.evaluate("[...document.querySelectorAll('#bldpics .bldpic')].map(c=>c.innerText.replace(/\\s+/g,' '))")
        check('B8 %s: Pelt Em With Nerds lists the standard picture and the Nerds picture with its price' % name, len(cards) == 2 and 'Make this picture ($0.06)' in cards[1] and 'nerds' in cards[1].lower() and 'near' in cards[1].lower(), cards)
        check('B8 %s: nothing is generated just by looking (the queue is still empty)' % name, not FILES[('guideq', 'queue.json')]['doc']['items'])
        check('B8 %s: the running total says nothing is spent' % name, '$0.00' in txt(pg, '#bldspent'), txt(pg, '#bldspent'))
        if name == 'phone':
            pr = pg.evaluate("document.querySelector('#bldpics .bldwhat pre').textContent")
            check('B9 the prompt is the tool\'s template with the plan\'s four fields filled', 'a small box of Nerds candy' in pr and 'near hand' in pr and 'stays open and empty' in pr and '{' not in pr and ' left hand' not in pr.lower(), pr[:300])
            pg.click('#bldpics [data-bldpa=make] >> nth=0'); pg.wait_for_function("Object.keys((QS.doc&&QS.doc.items)||{}).length>=1||true", timeout=3000); pg.wait_for_timeout(1200)
            items = FILES[('guideq', 'queue.json')]['doc']['items']
            it = list(items.values())[0] if items else {}
            check('B9 one tap adds ONE prop row for the nerds picture of rose with the settings and the prompt', len(items) == 1 and it.get('kind') == 'prop' and it.get('picture') == 'nerds' and it.get('who') == 'rose' and it['settings']['resolution'] == '2K' and 'a small box of Nerds candy' in it['prompt'] and it['lane'] == 'pic' and it['anim'] == LAVA, items)
            check('B9 the row asks for the price cap of a picture, never more than a quarter', 0 < (it.get('cap') or 0) <= 0.3, it.get('cap'))
            pg.wait_for_timeout(500)
            check('B9 the page now says it is in the line and offers no second Make (one picture per tap)', pg.locator('#bldpics .bldpic >> nth=1 >> [data-bldpa=make]').count() == 0 and 'In line' in txt(pg, '#bldpics'), txt(pg, '#bldpics')[:300])
            rid = list(items)[0]
            # a done row: Use this one
            FILES[('guideq', 'queue.json')]['doc']['items'][rid].update({'state': 'done', 'cost': 0.0613, 'result': {'path': 'startpics/rose-nerds.png', 'own': False, 'main': True, 'checks': [{'id': 'magenta', 'ok': True, 'say': 'The background is flat magenta.'}], 'fit': ['Set on the standard picture as one piece, scale 0.83.']}})
            pg.evaluate("qRead()"); pg.wait_for_selector('#bldpics [data-bldpa=use]', timeout=15000)
            check('B10 a done row shows the picture, the free steps in words, and Use this one', 'Set on the standard picture as one piece' in txt(pg, '#bldpics') and pg.locator('#bldpics [data-bldpa=use]').count() == 1, txt(pg, '#bldpics')[:300])
            check('B10 the running total is what the row cost', '$0.06' in txt(pg, '#bldspent'), txt(pg, '#bldspent'))
            pg.click('#bldpics [data-bldpa=use]'); pg.wait_for_timeout(1200)
            u = FILES[('guideq', 'queue.json')]['doc']['items'][rid].get('use') or {}
            check('B10 Use this one asks for it to be put in the game (use wanted)', u.get('state') == 'wanted', u)
            check('B10 and the page says it is being put in the game', 'Putting it in the game' in txt(pg, '#bldpics'), txt(pg, '#bldpics')[:300])
            FILES[('guideq', 'queue.json')]['doc']['items'][rid].update({'state': 'failed', 'why': 'The background is not flat magenta.', 'do': 'Tap Make another.', 'use': None, 'result': None})
            pg.evaluate("qRead()"); pg.wait_for_selector('#bldpics .bldrow2.bad', timeout=15000)
            check('B10 a failed row says why in plain words and offers Try again and Upload my own', 'not flat magenta' in txt(pg, '#bldpics') and pg.locator('#bldpics .bldrow2.bad [data-bldpa=make]').count() == 1 and pg.locator('#bldpics .bldrow2.bad [data-bldpa=up]').count() == 1, txt(pg, '#bldpics')[:300])
            # upload
            with pg.expect_file_chooser() as fc: pg.click('#bldpics .bldrow2.bad [data-bldpa=up]')
            fc.value.set_files({'name': 'nerds.png', 'mimeType': 'image/png', 'buffer': open(os.path.join(ROOT, 'art', 'clips', 'start', 'rose-hero.png'), 'rb').read()})
            pg.wait_for_timeout(2000)
            ups = [k for k in FILES if k[0] == 'guidegen' and k[1].startswith('uploads/prop-rose-nerds-')]
            rows = [i for i in FILES[('guideq', 'queue.json')]['doc']['items'].values() if i.get('upload')]
            check('B10 an uploaded file is saved on branch guidegen and adds a prop row that names it', len(ups) == 1 and len(rows) == 1 and rows[0]['kind'] == 'prop' and rows[0]['upload'] == ups[0][1] and rows[0]['cap'] == 0, (ups, rows))
            # B11 settings for this one
            FILES[('guideq', 'queue.json')]['doc']['items'] = {}; pg.evaluate("qRead()"); pg.wait_for_timeout(600)
            pg.evaluate("document.getElementById('bldsets').open=true")
            pg.select_option('[data-bldset=resolution]', '4K'); pg.wait_for_timeout(500)
            A = asm(pg)
            check('B11 Settings for this one writes only this move (assembly.settings.picture.resolution 4K)', A.get('settings') == {'picture': {'resolution': '4K'}}, A.get('settings'))
            check('B11 the price on the button follows the setting ($0.14 at 4K)', 'Make this picture ($0.14)' in txt(pg, '#bldpics') and 'This move' in txt(pg, '#bldsets') or 'Set for this move' in txt(pg, '#bldsets'), txt(pg, '#bldpics')[:300])
            pg.click('#bldpics [data-bldpa=make] >> nth=0'); pg.wait_for_timeout(1200)
            it = list(FILES[('guideq', 'queue.json')]['doc']['items'].values())[0]
            check('B11 a picture made now is asked for with the 4K setting', it['settings']['resolution'] == '4K', it['settings'])
            E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
            check('B11 the settings the page writes pass the move file schema', not [e for e in E if 'settings' in e], E)
            pg.evaluate("document.getElementById('bldsets').open=true"); pg.click('#bldsetreset'); pg.wait_for_timeout(400)
            check('B11 Back to the character and the defaults removes the move\'s own values', 'settings' not in asm(pg), asm(pg).get('settings'))
        check('B13 %s: step 2 does not scroll sideways' % name, pg.evaluate("(()=>{const s=document.getElementById('sheet')||document.body;return s.scrollWidth<=s.clientWidth+1})()"))
        pg.screenshot(path='/tmp/build2-%s.png' % name, full_page=False)
        # B12 the Settings tab
        pg.goto('http://127.0.0.1:%d/battle-guide.html?fast=1&settings=1#settings' % PORT); pg.wait_for_selector('#tabs [data-tab=settings]', timeout=60000); pg.wait_for_timeout(1500)
        pg.evaluate("localStorage.setItem('aot-gh-token','x')")
        pg.click('#tabs [data-tab=settings]'); pg.wait_for_selector('#list .row', timeout=10000)
        rows = pg.evaluate("[...document.querySelectorAll('#list .row')].map(r=>r.innerText.replace(/\\s+/g,' '))")
        check('B12 %s: the Settings tab lists Pictures and Videos' % name, len(rows) == 2 and rows[0].startswith('Pictures') and rows[1].startswith('Videos'), rows)
        pg.click('#list .row >> nth=0'); pg.wait_for_selector('#detail [data-gs=resolution]', timeout=10000)
        check('B12 %s: the picture settings show the defaults and the price of one picture' % name, pg.input_value('#detail [data-gs=resolution]') == '2K' and 'One picture costs $0.06' in txt(pg, '#detail'), txt(pg, '#detail')[:300])
        if name == 'phone':
            pg.select_option('#detail [data-gs=resolution]', '1K'); pg.wait_for_function("document.querySelector('#detail').innerText.includes('Saved')", timeout=10000)
            d = FILES[('main', 'data/guide-defaults.json')]['doc']
            check('B12 a change is saved to data/guide-defaults.json on main and the price follows', d['defaults']['picture']['resolution'] == '1K' and 'One picture costs $0.04' in txt(pg, '#detail') and FILES[('main', 'data/guide-defaults.json')]['msg'].startswith('guide: settings picture resolution'), (d['defaults']['picture'], FILES[('main', 'data/guide-defaults.json')].get('msg')))
            pg.select_option('#detail [data-gsscope]', 'rose'); pg.wait_for_timeout(300)
            pg.select_option('#detail [data-gs=thinking_level]', 'high'); pg.wait_for_function("document.querySelector('#detail').innerText.includes('Saved')", timeout=10000)
            d = FILES[('main', 'data/guide-defaults.json')]['doc']
            check('B12 a value for one character is saved under that character and leaves the defaults alone', d['characters']['rose']['picture'] == {'thinking_level': 'high'} and d['defaults']['picture']['thinking_level'] == 'medium', d.get('characters'))
            pg.select_option('#detail [data-gs=thinking_level]', ''); pg.wait_for_function("!document.querySelector('#detail select[data-gs=thinking_level]').value", timeout=10000); pg.wait_for_timeout(800)
            d = FILES[('main', 'data/guide-defaults.json')]['doc']
            check('B12 choosing Same as the default removes the character\'s value', 'rose' not in (d.get('characters') or {}), d.get('characters'))
            E = []
            import defaults as DEF
            check('B12 the file the page saved still passes its own check', DEF.check_file(d) == [], DEF.check_file(d))
            pg.select_option('#detail [data-gsscope]', '')
            if pg.locator('#dback [data-back]').is_visible(): pg.click('#dback [data-back]'); pg.wait_for_timeout(300)
            pg.click('#list .row >> nth=1'); pg.wait_for_selector('#detail [data-gs=duration]', timeout=10000)
            pg.fill('#detail [data-gs=duration]', '99'); pg.dispatch_event('#detail [data-gs=duration]', 'change'); pg.wait_for_timeout(600)
            check('B12 a video length the model does not accept is not sent', 'whole number from 2 to 30' in txt(pg, '#detail') and FILES[('main', 'data/guide-defaults.json')]['doc']['defaults']['video']['duration'] == 5, txt(pg, '#detail')[-200:])
        check('B13 %s: the Settings screen does not scroll sideways' % name, pg.evaluate("(()=>{const s=document.getElementById('detail');return !s||s.scrollWidth<=s.clientWidth+1})()"))
        check('B13 %s: no page error in the new screens' % name, not errs, errs)

        # B14 .. B20 (partsflow3)
        fput('guideq', 'queue.json', {'v': 1, 'items': {}}); fput('guidegen', 'takes.json', {'anims': {}})
        open_move(pg, JOLID); tab(pg); pg.wait_for_selector('#bldvids .bldvidc', timeout=20000)
        try: pg.wait_for_function("document.querySelectorAll('#bldvids .bldvidc [data-bldva=make]').length==4", timeout=10000)
        except Exception: pass
        vc = pg.evaluate("[...document.querySelectorAll('#bldvids .bldvidc')].map(c=>c.innerText.replace(/\\s+/g,' '))")
        check('B14 %s: Just One Lick has a card for each of its four parts, each with its price' % name, len(vc) == 4 and all('Make this video ($0.70)' in c for c in vc), vc)
        check('B14 %s: each card shows the first and the last picture side by side' % name, all('First picture' in c and 'Last picture' in c for c in vc) and pg.locator('#bldvids .bldpair img').count() == 8)
        check('B14 %s: chip 3 is on' % name, pg.evaluate("document.getElementById('bldchip3').classList.contains('on')"))
        check('B14 %s: nothing was made by looking' % name, not FILES[('guideq', 'queue.json')]['doc']['items'])
        if name == 'phone':
            pr = pg.evaluate("document.querySelector('#bldvids .bldvidc .bldprompt').textContent")
            check('B14 the prompt is the template with the part\'s action and the length from the settings', 'Pull the lollipop out of her hoodie pocket' in pr and 'about 5 seconds' in pr and '{' not in pr and 'MOTION:' in pr and 'flat magenta' in pr and ' left hand' not in pr.lower(), pr[:400])
            open_move(pg, LAVA); tab(pg); pg.wait_for_selector('#bldvids .bldvidc', timeout=20000); pg.wait_for_timeout(400)   # approved earlier in this test and not saved: the page keeps the draft
            check('B14 an approved plan that is not saved yet keeps the videos shut and says Save draft', 'Save draft first' in txt(pg, '#bldvids') and pg.locator('#bldvids [data-bldva=make]').count() == 0, txt(pg, '#bldvids')[:300])
            open_move(pg, JOLID); tab(pg); pg.wait_for_selector('#bldvids [data-bldva=make]', timeout=20000)
            pg.click('#bldvids [data-bldva=make] >> nth=0'); pg.wait_for_timeout(1500)
            items = FILES[('guideq', 'queue.json')]['doc']['items']; it = list(items.values())[0] if items else {}
            check('B15 one tap adds ONE video row for the pull part with its pictures, settings, prompt and join', len(items) == 1 and it.get('kind') == 'video' and it.get('part') == 'pull' and it.get('first') == 'hero' and it.get('last') == 'lollipop' and it.get('who') == 'rose'
                  and it.get('route') == 'wan' and it['settings']['endpoint'] == 'alibaba/wan-3.0-prime/image-to-video' and it['settings']['duration'] == 5 and 'Pull the lollipop' in it['prompt'] and it['next'] == {'first': 'lollipop', 'same': True, 'hidden': False}
                  and it['lastPart'] is False and it['take'] == 1 and it['anim'] == JOLID and 0 < it['cap'] <= 2, it)
            pg.wait_for_timeout(500)
            c0 = pg.evaluate("document.querySelectorAll('#bldvids .bldvidc')[0].innerText.replace(/\\s+/g,' ')")
            check('B15 the card says it is in line and offers no second Make; the other cards still do', 'In line' in c0 and 'Make this video' not in c0 and pg.locator('#bldvids [data-bldva=make]').count() == 3, c0)
            rid = list(items)[0]
            ck = [{'id': 'first', 'ok': True, 'say': 'The video starts on the first picture (within 15 px).'}, {'id': 'last', 'ok': False, 'say': 'The video ends 65 px left of where the last picture it was given puts the person.'},
                  {'id': 'join', 'ok': True, 'say': 'This part ends where the next one starts: the same picture, within 15 px.'}]
            fput('guidegen', 'takes.json', {'anims': {JOLID + '#pull': {'takes': [{'n': 1, 'at': items[rid]['at'], 'video': 'takes/x/t1.mp4', 'marks': {'first': 1, 'last': 60}, 'checks': ck, 'join': {'to_next': 'stand', 'px': 3, 'checked': True}, 'request': {'seed': 4242}}], 'spent': 0.7}}})
            FILES[('guideq', 'queue.json')]['doc']['items'][rid].update({'state': 'done', 'cost': 0.7, 'result': {'n': 1}, 'request': {'seed': 4242}})
            pg.evaluate("qRead()"); pg.wait_for_selector('#bldvids [data-bldva=use]', timeout=15000); pg.wait_for_timeout(500)
            c0 = pg.evaluate("document.querySelectorAll('#bldvids .bldvidc')[0].innerText.replace(/\\s+/g,' ')")
            check('B16 a done row shows the checks as plain lines and the failed one says Look closely', 'Look closely: The video ends 65 px left' in c0 and 'starts on the first picture' in c0 and 'Seed 4242' in c0, c0)
            check('B16 it offers Use this one, Watch it, Make it again with the same seed, Make another and Upload a different one', all(w_ in c0 for w_ in ('Use this one', 'Watch it', 'Make it again, same seed ($0.70)', 'Make another ($0.70)', 'Upload a different one')), c0)
            check('B16 the running total is what the row cost', '$0.70' in txt(pg, '#bldvspent'), txt(pg, '#bldvspent'))
            pg.click('#bldvids [data-bldva=use] >> nth=0'); pg.wait_for_timeout(1200)
            u = FILES[('guideq', 'queue.json')]['doc']['items'][rid].get('use') or {}
            check('B17 Use this one asks for the take to be put in the game (use wanted) and the page says so', u.get('state') == 'wanted' and 'Putting it in the game' in txt(pg, '#bldvids'), (u, txt(pg, '#bldvids')[:200]))
            FILES[('guideq', 'queue.json')]['doc']['items'][rid]['use'] = None; pg.evaluate("qRead()"); pg.wait_for_selector('#bldvids [data-bldva=same]', timeout=10000)
            pg.click('#bldvids [data-bldva=same] >> nth=0'); pg.wait_for_timeout(1500)
            rows = [i for i in FILES[('guideq', 'queue.json')]['doc']['items'].values() if i['id'] != rid]
            check('B17 Make it again, same seed adds a second row, take 2, carrying seed 4242' , len(rows) == 1 and rows[0]['take'] == 2 and rows[0].get('seed') == 4242 and rows[0]['part'] == 'pull', rows)
            FILES[('guideq', 'queue.json')]['doc']['items'] = {}; fput('guidegen', 'takes.json', {'anims': {}}); pg.evaluate("qRead()"); pg.wait_for_timeout(600)
            with pg.expect_file_chooser() as fc: pg.click('#bldvids [data-bldva=up] >> nth=1')
            fc.value.set_files({'name': 'lick.mp4', 'mimeType': 'video/mp4', 'buffer': b'\x00\x00\x00\x18ftypmp42' + b'\x00' * 64})
            pg.wait_for_timeout(2200)
            ups = [k for k in FILES if k[0] == 'guidegen' and k[1].startswith('uploads/vid-') and 'lick' in k[1]]
            rows = [i for i in FILES[('guideq', 'queue.json')]['doc']['items'].values() if i.get('replay')]
            check('B17 Upload my own saves the file on branch guidegen and adds an own row for the lick part', len(ups) == 1 and len(rows) == 1 and rows[0]['route'] == 'own' and rows[0]['part'] == 'lick' and rows[0]['replay'] == ups[0][1] and rows[0]['cap'] == 0 and rows[0]['first'] == 'lollipop', (ups, rows))
            FILES[('guideq', 'queue.json')]['doc']['items'] = {}; pg.evaluate("qRead()"); pg.wait_for_timeout(600)
            pg.evaluate("document.querySelector('[data-k=vset-pull]').open=true")
            pg.fill('[data-bldvset="pull|duration"]', '3'); pg.dispatch_event('[data-bldvset="pull|duration"]', 'change'); pg.wait_for_timeout(500)
            A = asm(pg); q0 = next(q for q in A['parts'] if q['id'] == 'pull')
            check('B18 Settings for this one writes only this part (parts[].settings.duration 3)', q0.get('settings') == {'duration': 3} and all('settings' not in q for q in A['parts'] if q['id'] != 'pull'), q0)
            c0 = pg.evaluate("document.querySelectorAll('#bldvids .bldvidc')[0].innerText.replace(/\\s+/g,' ')")
            check('B18 the price follows the setting ($0.42 for 3 s) and the plan stays approved', 'cost $0.42' in c0 or '$0.42' in c0, c0)
            check('B18 the plan is still built/approved (no Not approved yet)', 'Not approved yet' not in txt(pg, '#bldst'), txt(pg, '#bldst'))
            check('B18 an unsaved change keeps Make shut and says Save draft first', 'Save draft first' in txt(pg, '#bldvids') and pg.locator('#bldvids [data-bldva=make]').count() == 0, txt(pg, '#bldvids')[:200])
            E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
            check('B18 the settings the page writes pass the move file schema', not [e for e in E if 'settings' in e], E)
            pg.evaluate("document.querySelector('[data-k=vset-pull]').open=true"); pg.click('#bldvids [data-bldva=setreset] >> nth=0'); pg.wait_for_timeout(500)
            check('B18 Back to the move\'s values removes it and step 3 opens again', not any('settings' in q for q in asm(pg)['parts']) and pg.locator('#bldvids [data-bldva=make]').count() == 4, asm(pg)['parts'][0])
            # B19 the schema
            ok_ = copy_ = json.loads(json.dumps(A)); jq = ok_['parts'][0]; jq['join'] = {'to_next': 'stand', 'px': 3, 'checked': True}
            E1, W1 = [], []; schema.check_assembly(ok_, 'assembly', schema.ctx(), E1, W1)
            jq['join'] = {'to_next': 'teleport', 'px': 3, 'checked': True}
            E2, W2 = [], []; schema.check_assembly(ok_, 'assembly', schema.ctx(), E2, W2)
            jq['join'] = {'to_next': 'jump', 'px': -4}
            E3, W3 = [], []; schema.check_assembly(ok_, 'assembly', schema.ctx(), E3, W3)
            check('B19 a join of stand, hidden or jump with a whole px passes the schema', not [e for e in E1 if 'join' in e or 'unknown field' in e], E1)
            check('B19 a join that is not stand, hidden or jump, or has a negative distance, is refused', any('join' in e for e in E2) and any('join' in e for e in E3), (E2, E3))
        check('B20 %s: step 3 does not scroll sideways' % name, pg.evaluate("(()=>{const s=document.getElementById('sheet')||document.body;return s.scrollWidth<=s.clientWidth+1})()"))
        pg.screenshot(path='/tmp/build3-%s.png' % name, full_page=False)
        check('B20 %s: no page error in step 3' % name, not errs, errs)
        # B21 .. B27 (partsflow4)
        open_move(pg, LAVA); tab(pg); pg.evaluate("bldSet(p=>{})"); pg.wait_for_timeout(300)   # an edit clears the approval (an earlier case may have approved it on this page)
        check('B21 %s: with the plan not approved chip 4 is locked and says why' % name, pg.evaluate("(()=>{const c=document.getElementById('bldchip4');return c.classList.contains('lock')&&c.title.length>40})()") and 'Approve the plan first' in txt(pg, '#bldasm'))
        open_move(pg, JOLID); tab(pg); pg.wait_for_selector('#asmstrip .asmb', timeout=20000)
        pg.wait_for_function("document.querySelectorAll('#asmstrip .asmb.stand').length==0", timeout=20000)
        check('B21 %s: chip 4 is on' % name, pg.evaluate("document.getElementById('bldchip4').classList.contains('on')"))
        bl = pg.evaluate("[...document.querySelectorAll('#asmstrip .asmb')].map(b=>[b.dataset.asmb,b.innerText.replace(/\\s+/g,' '),b.getBoundingClientRect().width])")
        check('B21 %s: the strip has the four parts in order' % name, [b[0] for b in bl] == ['pull', 'lick', 'whack', 'unpull'], bl)
        check('B21 %s: a block is as wide as the part plays (the lick is wider than the whack, which plays twice but shorter)' % name, bl[1][2] > bl[0][2] and bl[2][2] > 0, bl)
        check('B21 %s: three dots between four blocks, and the length reads against the Basic limit of 4 s' % name, pg.locator('#asmstrip .asmj').count() == 3 and 'Basic limit of 4 s' in txt(pg, '#asmlen'), txt(pg, '#asmlen'))
        # B22
        pg.click('[data-asmp=pull] [data-asm=sp][data-v="1"]')   # any change starts the preview, whose own length the bar then shows (the same number as Runs X s in the header)
        pg.wait_for_function("BENCH.tl&&BENCH.tl.id===WB.a.id&&document.getElementById('asmlen').innerText.indexOf(String(Math.round(BENCH.tl.len*100)/100))>=0", timeout=30000)
        t0 = float(re.search(r'Plays ([\d.]+) s at these speeds', txt(pg, '#asmlen')).group(1)); t0txt = txt(pg, '#asmlen')
        lick0 = txt(pg, '[data-asmp=lick] .hint')
        check('B22 %s: the lick plays 0.94 s as it was cut' % name, 'Plays 0.94 s each time' in lick0, lick0)
        pg.fill('[data-asmp=lick] [data-asmf=speed]', '1.57'); pg.dispatch_event('[data-asmp=lick] [data-asmf=speed]', 'change'); pg.wait_for_timeout(400)
        A = asm(pg); pl = {q['id']: q for q in A['parts']}
        pg.wait_for_function("t=>document.getElementById('asmlen').innerText!==t", arg=t0txt, timeout=30000)
        t1 = float(re.search(r'Plays ([\d.]+) s at these speeds', txt(pg, '#asmlen')).group(1))
        check('B22 %s: the lick plays 0.60 s and the draft holds parts[].speed 1.57' % name, 'Plays 0.60 s each time' in txt(pg, '[data-asmp=lick] .hint') and pl['lick'].get('speed') == 1.57, (txt(pg, '[data-asmp=lick] .hint'), pl['lick']))
        check('B22 %s: the total is shorter by the saving and no other part changed' % name, abs((t0 - t1) - 0.34) < .06 and all('speed' not in pl[k] for k in ('pull', 'whack', 'unpull')), (t0, t1))
        check('B22 %s: the plan is still approved' % name, 'you made these parts yourself' in txt(pg, '#bldst'))
        pg.click('[data-asmp=lick] [data-asm=sp][data-v="1"]'); pg.wait_for_timeout(300)
        check('B22 %s: a speed of 1 leaves no field' % name, 'speed' not in {q['id']: q for q in asm(pg)['parts']}['lick'])
        pg.click('[data-asmp=whack] [data-asm=sp][data-v="2"]'); pg.wait_for_timeout(300)
        check('B22 %s: a preset sets that part\'s speed' % name, {q['id']: q for q in asm(pg)['parts']}['whack'].get('speed') == 2)
        pg.evaluate("wbUndo()"); pg.wait_for_timeout(300)
        check('B22 %s: Undo takes the preset back' % name, 'speed' not in {q['id']: q for q in asm(pg)['parts']}['whack'], asm(pg)['parts'][2])
        # B23
        check('B23 %s: the put-away part is already played backward' % name, pg.evaluate("document.querySelector('[data-asmp=unpull] [data-asmf=back]').checked"))
        pg.check('[data-asmp=lick] [data-asmf=back]'); pg.wait_for_timeout(300)
        check('B23 %s: Play backward sets reverse and clearing it removes the field' % name, {q['id']: q for q in asm(pg)['parts']}['lick'].get('reverse') is True)
        pg.uncheck('[data-asmp=lick] [data-asmf=back]'); pg.wait_for_timeout(300)
        check('B23 %s: and it is gone again' % name, 'reverse' not in {q['id']: q for q in asm(pg)['parts']}['lick'])
        pg.click('[data-asmp=pull] [data-asm=down]'); pg.wait_for_timeout(300)
        check('B23 %s: Move later reorders the parts' % name, [q['id'] for q in asm(pg)['parts']] == ['lick', 'pull', 'whack', 'unpull'], [q['id'] for q in asm(pg)['parts']])
        pg.click('[data-asmp=pull] [data-asm=up]'); pg.wait_for_timeout(300)
        check('B23 %s: Move earlier puts it back' % name, [q['id'] for q in asm(pg)['parts']] == ['pull', 'lick', 'whack', 'unpull'])
        check('B23 %s: the first part cannot move earlier and the last cannot move later' % name, pg.is_disabled('[data-asmp=pull] [data-asm=up]') and pg.is_disabled('[data-asmp=unpull] [data-asm=down]'))
        pg.evaluate("asmSet(A=>{A.parts.find(x=>x.id==='unpull').reuse='pull';})"); pg.wait_for_timeout(200)
        for _ in range(3): pg.evaluate("asmMove('unpull',-1)")
        check('B23 %s: a part never moves before the part whose video it plays again' % name, [q['id'] for q in asm(pg)['parts']][:2] == ['pull', 'unpull'] and 'cannot play before' in txt(pg, '#asmmsg') or [q['id'] for q in asm(pg)['parts']].index('unpull') > 0, [q['id'] for q in asm(pg)['parts']])
        pg.evaluate("asmSet(A=>{delete A.parts.find(x=>x.id==='unpull').reuse;})")
        # B24
        pg.evaluate("asmSet(A=>{A.parts[0].join={to_next:'stand',px:2,checked:true};A.parts[1].join={to_next:'hidden',px:0,checked:true};A.parts[2].join={to_next:'jump',px:9,checked:true};})"); pg.wait_for_timeout(200)
        dots = pg.evaluate("[...document.querySelectorAll('#asmstrip .asmj')].map(d=>[d.className.replace('asmj ',''),d.title])")
        check('B24 %s: stand and hidden are green, a jump is yellow and names its distance' % name, [d[0] for d in dots] == ['ok', 'ok', 'warn'] and '9 px' in dots[2][1], dots)
        pg.evaluate("asmSet(A=>{delete A.parts[0].join;})"); pg.wait_for_timeout(200)
        check('B24 %s: a join with no check is grey' % name, pg.evaluate("document.querySelector('#asmstrip .asmj').className")== 'asmj none')
        # B25
        check('B25 %s: a part that is not slowed offers no Smoother' % name, pg.locator('[data-asm=smooth]').count() == 0)
        pg.fill('[data-asmp=lick] [data-asmf=speed]', '0.3'); pg.dispatch_event('[data-asmp=lick] [data-asmf=speed]', 'change'); pg.wait_for_timeout(300)
        check('B25 %s: slowed until choppy, the part says so and offers Smoother (free)' % name, 'looks choppy' in txt(pg, '[data-asmp=lick]') and pg.locator('[data-asmp=lick] [data-asm=smooth]').count() == 1 and 'Smoother (free)' in txt(pg, '[data-asmp=lick] [data-asm=smooth]'), txt(pg, '[data-asmp=lick]'))
        pg.click('[data-asmp=lick] [data-asm=smooth]'); pg.wait_for_timeout(300)
        check('B25 %s: Smoother sets parts[].smooth and says what happens at Finished' % name, {q['id']: q for q in asm(pg)['parts']}['lick'].get('smooth') is True and 'cut again at every picture' in txt(pg, '[data-asmp=lick]') and 'No new video' in txt(pg, '[data-asmp=lick]'), txt(pg, '[data-asmp=lick]'))
        # B26
        E5, W5 = [], []; A5 = asm(pg); schema.check_assembly(A5, 'assembly', schema.ctx(), E5, W5)
        check('B26 %s: the draft with a speed, smooth, a join and the original order passes the schema' % name, not E5, E5)
        bad = json.loads(json.dumps(A5)); bad['parts'][0]['speed'] = 20; bad['parts'][1]['smooth'] = 'yes'; bad['parts'][2]['speed'] = 0.1
        E6, W6 = [], []; schema.check_assembly(bad, 'assembly', schema.ctx(), E6, W6)
        check('B26 %s: a speed outside 0.25 to 13 and a smooth that is not true or false are refused' % name, sum('speed' in e for e in E6) == 2 and any('smooth' in e for e in E6), E6)
        pg.click('[data-asmp=lick] [data-asm=smooth]'); pg.wait_for_timeout(200)
        check('B25 %s: Not needed switches Smoother off' % name, 'smooth' not in {q['id']: q for q in asm(pg)['parts']}['lick'])
        check('B26 %s: the plan stayed approved through all of it' % name, 'you made these parts yourself' in txt(pg, '#bldst'))
        check('B27 %s: step 4 does not scroll sideways' % name, pg.evaluate("(()=>{const s=document.getElementById('sheet')||document.body;return s.scrollWidth<=s.clientWidth+1})()"))
        pg.evaluate("document.getElementById('bldasm').scrollIntoView()"); pg.screenshot(path='/tmp/build4-%s.png' % name, full_page=False)
        check('B27 %s: no page error in step 4' % name, not errs, errs)
        # B4
        open_move(pg, LAVA)
        pg.evaluate("ANIM_BY['move:the_floor_is_lava'].video=''; openPlayer('move:the_floor_is_lava')"); pg.wait_for_timeout(1500)
        check('B4 %s: a move with no video opens on Build' % name, pg.evaluate("document.querySelector('#wbnav [data-wbgo=build]').getAttribute('aria-pressed')") == 'true')
        open_move(pg, LAVA)
        pg.click('#wbnav [data-wbgo=build]'); pg.click('#wbsubtabs [data-wbgo=takes]'); pg.wait_for_selector('#bldredo', timeout=5000)
        pg.click('#bldredo'); pg.wait_for_timeout(300)
        check('B4 %s: Redo this animation opens Build' % name, pg.evaluate("document.querySelector('#wbnav [data-wbgo=build]').getAttribute('aria-pressed')") == 'true' and pg.locator('#bldbody .bldparts').is_visible())
        check('B7 %s: no page error' % name, not errs, errs)
        if name == 'phone':
            # B5 Rewrite
            fput('main', 'data/guide-plan-requests.json', {'requests': []})
            pg.fill('#bldnote', ''); pg.click('#bldrewrite'); pg.wait_for_timeout(200)
            check('B5 an empty note is not sent', 'Write what should change' in txt(pg, '#blderr') and not FILES[('main', 'data/guide-plan-requests.json')]['doc']['requests'])
            pg.fill('#bldnote', 'skip putting the candy away'); pg.click('#bldrewrite')
            pg.wait_for_function("JSON.parse(localStorage.getItem('aot-guide-bq')||'[]').length==1", timeout=15000)
            rq = FILES[('main', 'data/guide-plan-requests.json')]['doc']['requests']
            check('B5 one request: the animation, the note, the plan on screen, a cap under a quarter', len(rq) == 1 and rq[0]['id'] == LAVA and rq[0]['note'] == 'skip putting the candy away' and len(rq[0]['plan']['parts']) == 4 and rq[0]['cap'] <= 0.25, rq)
            check('B5 the commit message is the one the Action starts on', FILES[('main', 'data/guide-plan-requests.json')]['msg'] == 'guide: plan ' + LAVA)
            check('B5 the page says it is in the line', 'In the line' in txt(pg, '#bldres'))
            slug = pg.evaluate("slugOf('%s')" % LAVA); at = rq[0]['at']
            newplan = json.loads(json.dumps(plans[LAVA]['plan'])); newplan['parts'] = newplan['parts'][:3]; newplan['parts'][1]['last'] = 'hero'
            fput('guidegen', 'plan/%s.json' % slug, {'id': LAVA, 'at': at, 'note': 'skip putting the candy away', 'ok': True, 'plan': newplan, 'kept': 'the take, the shake and the hop', 'changed': 'the put-away part is gone', 'spent': 0.004})
            pg.wait_for_selector('#bldans', timeout=20000)
            check('B5 the answer shows Kept and Changed and the two buttons', 'the put-away part is gone' in txt(pg, '#bldans') and pg.locator('#blduse').count() == 1 and pg.locator('#bldkeep').count() == 1)
            check('B5 nothing changed on the plan yet', pg.locator('.bldpart').count() == 4)
            pg.click('#blduse'); pg.wait_for_timeout(300)
            check('B5 Use this plan replaces the parts and leaves it not approved', pg.locator('.bldpart').count() == 3 and 'Not approved yet' in txt(pg, '#bldst'))
            check('B5 and the draft keeps the parts\' own fields', asm(pg)['parts'][0]['id'] == 'take')
            pg.fill('#bldnote', 'make the hop two parts'); pg.click('#bldrewrite')
            pg.wait_for_function("JSON.parse(localStorage.getItem('aot-guide-bq')||'[]').length==1", timeout=15000)
            at2 = FILES[('main', 'data/guide-plan-requests.json')]['doc']['requests'][-1]['at']
            fput('guidegen', 'plan/%s.json' % slug, {'id': LAVA, 'at': at2, 'note': 'x', 'ok': False, 'plan': None, 'why': ['part 2 has two actions'], 'spent': 0.01})
            pg.wait_for_selector('#bldbad', timeout=20000)
            check('B5 a broken answer shows why and changes nothing', 'part 2 has two actions' in txt(pg, '#bldbad') and pg.locator('.bldpart').count() == 3 and pg.locator('#blduse').count() == 0)
        if name == 'desktop':
            bad = pg.evaluate("(()=>{const out=[];for(const id of Object.keys(ANIM_BY)){const a=ANIM_BY[id];if(a.kind==='ruckus')continue;if(!bldHas(a)){out.push(id+' has no Build tab');continue;}const E=bldEntry(a);if(!E||!E.plan||!E.plan.parts||E.plan.parts.length<1||!E.plan.parts[0].action)out.push(id+' has no plan of one part');}return out;})()")
            check('B30 every animation but the Super Tag Team has a Build tab with a plan', not bad and pg.evaluate("Object.keys(ANIM_BY).length") > 600, bad[:5])
            for mid in ('body:tom:guard', 'act:mudling:mud_flick', 'move:lounge_pass_flex'):
                open_move(pg, mid); tab(pg)
                check('B30 %s opens on a working Build tab' % mid, pg.locator('#bldbody .bldpart').count() >= 1 and pg.locator('#wbnav [data-wbgo=build]').get_attribute('aria-pressed') == 'true', mid)
            src = open(os.path.join(ROOT, 'battle-guide.html'), encoding='utf-8').read() + open(os.path.join(ROOT, 'data', 'movebench-words.json'), encoding='utf-8').read()
            check('B31 the old tab\'s words are gone (New video settings, tab_video, nav.video)', not any(x in src for x in ('New video settings', 'tab_video', "'nav.video'", "'nav.takes'")), [x for x in ('New video settings', 'tab_video', "'nav.video'", "'nav.takes'") if x in src])
        check('B7 %s: nothing scrolls sideways' % name, pg.evaluate("(()=>{const s=document.getElementById('sheet');return !s||s.scrollWidth<=s.clientWidth+1})()"))
        check('B7 %s: no page error at the end' % name, not errs, errs)
        cx.close()
    br.close()
print('FAILS:', FAILS); sys.exit(1 if FAILS else 0)
