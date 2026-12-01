"""partsflow1: the Build tab of the Move Workbench (battle-guide.html, claude/parts-flow-plan.md section 8). Run: python3 -I tools/movebench/build_test.py
B1 the tab is first in the rail of a move that has a plan and absent from one that has none; four step chips, step 1 on, steps 2 to 4 locked with words saying what they will do;
B2 Just One Lick shows as approved with no edits; a first draft shows Not approved yet; the length bar names the limit (Basic 4, first skill 5) and turns yellow over it;
B3 Approve plan writes assembly.plan.approved (by tom) into the draft and the status says so; an edit to a line clears it and marks the part; Undo brings it back;
B4 a move with no video opens on Build; the Redo this animation button on the Video tab opens Build;
B5 Rewrite sends one request to data/guide-plan-requests.json with the plan on screen and Tom's note, waits, then shows the answer's Kept and Changed lines with Use this plan or Keep mine;
   a broken answer shows why and changes nothing;
B6 the draft the page writes passes the move file schema; every plan in data/guide-plans.json passes check_plan; a file plan has the same part ids as its move file;
B7 nothing scrolls sideways and no page error at phone, Duo and desktop sizes."""
import os, sys, re, json, base64, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'movebench')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'guidegen'))
import schema, plan as PLAN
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
    doc = json.loads(base64.b64decode(body['content']).decode()); fput(br, path, doc); FILES[(br, path)]['msg'] = body['message']
    return route.fulfill(status=200, content_type='application/json', body=json.dumps({'content': {'sha': FILES[(br, path)]['sha']}}))
fput('main', 'data/guide-plan-requests.json', {'requests': []})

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
        # B1
        open_move(pg, LP)
        check('B1 %s: a move with no plan has no Build tab' % name, pg.evaluate("!document.querySelector('#wbnav [data-wbgo=build]')&&!document.getElementById('s-build')"))
        open_move(pg, LAVA)
        tabs = pg.evaluate("[...document.querySelectorAll('#wbnav [data-wbgo]')].map(b=>b.dataset.wbgo)")
        check('B1 %s: Build is the first tab' % name, tabs[0] == 'build' and len(tabs) == 6, tabs)
        tab(pg)
        chips = pg.evaluate("[...document.querySelectorAll('.bldchips .chip')].map(c=>[c.innerText.replace(/\\s+/g,' '),c.classList.contains('on'),c.classList.contains('lock'),c.title])")
        check('B1 %s: four step chips, step 1 on' % name, len(chips) == 4 and chips[0][1] and chips[0][0].startswith('1 Plan') and not any(c[1] for c in chips[1:]), chips)
        check('B1 %s: steps 2 to 4 are locked and say what they will do' % name, all(c[2] and 'Not open yet' in c[0] and len(c[3]) > 40 for c in chips[1:]), chips)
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
        # B4
        open_move(pg, LAVA)
        pg.evaluate("ANIM_BY['move:the_floor_is_lava'].video=''; openPlayer('move:the_floor_is_lava')"); pg.wait_for_timeout(1500)
        check('B4 %s: a move with no video opens on Build' % name, pg.evaluate("document.querySelector('#wbnav [data-wbgo=build]').getAttribute('aria-pressed')") == 'true')
        open_move(pg, LAVA)
        pg.click('#wbnav [data-wbgo=video]'); pg.wait_for_selector('#bldredo', timeout=5000)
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
        check('B7 %s: nothing scrolls sideways' % name, pg.evaluate("(()=>{const s=document.getElementById('sheet');return !s||s.scrollWidth<=s.clientWidth+1})()"))
        check('B7 %s: no page error at the end' % name, not errs, errs)
        cx.close()
    br.close()
print('FAILS:', FAILS); sys.exit(1 if FAILS else 0)
