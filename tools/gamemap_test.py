#!/usr/bin/env python3
"""Game Map test (gamemap1, plan claude/gamemap-plan.md, card c-gamemap1): python3 tools/gamemap_test.py [outdir]
Checks (the page runs the maths itself, so most checks call window.__GM in the page):
 G1 rollup maths on a made-up map (thread stage x 25, part = mean of staged threads, pillar = mean of parts, a thread with no stage left out, Tools has no percent) and on the
    real data/gamemap.json against a second calculation done here.
 G2 the Quiet flag: Active and nothing changed for more than quiet_hours, a Stuck twice card (`unstick`), no card at all; never on a thread that is not Active; a recent change clears it.
 G3 the limit: a fifth Active thread is refused with the four to pick from; pausing one in the same save lets it through; a stage of 4 is Done and a Done thread dropped out of Done goes to stage 3.
 G4 data/gamemap.json is valid (gamemap_check) and the checker refuses the broken shapes; board_check accepts a known `thread` and refuses an unknown one; every open card and every Done card
    of the last 7 days has a thread; Tom: Gamer Geek and Tom: Star Baker start Active.
 G5 the page through the stub GitHub: a stage tap and a status tap are saved to data/gamemap.json (PUT with the sha), the fifth Active asks which to pause and saves both, the blob fallback
    works for a file over 1 MiB, with no token the page reads but a tap says why it cannot save, an unknown thread in the address does nothing.
 G6 pictures at 951 x 648 and iPhone portrait 390 x 844 (and the folded Duo 382 x 580): no sideways scroll, header one row, the Quiet flag on Star Baker; outdir/*.png are for looking at.
Prints FAILS: []."""
import base64, copy, datetime, json, os, re, shutil, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'art-library'))
import gamemap_check
from board_shots import Rig, INIT
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gamemap'; os.makedirs(out, exist_ok=True)
fails = []
def ok(c, m):
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

GM = json.load(open(os.path.join(ROOT, 'data', 'gamemap.json'), encoding='utf-8'))
BD = json.load(open(os.path.join(ROOT, 'data', 'board.json'), encoding='utf-8'))
NOWMS = int(datetime.datetime(2026, 12, 7, 20, 0, tzinfo=datetime.timezone.utc).timestamp() * 1000)
INIT_NOW = "window.__GM_NOW=%d;" % NOWMS

# ---- G1 and G2 and G3 in the page, on made-up data
def fixture():
    return {'version': 1, 'limit': 4, 'quiet_hours': 48,
            'steps': {'gen': ['a', 'b', 'c', 'd', 'e']},
            'pillars': [{'id': 'p1', 'name': 'P1', 'pct': True}, {'id': 'p2', 'name': 'P2', 'pct': True}, {'id': 'tl', 'name': 'Tools', 'pct': False}],
            'parts': [{'id': 'a', 'pillar': 'p1', 'name': 'A', 'steps': 'gen'}, {'id': 'b', 'pillar': 'p1', 'name': 'B', 'steps': 'gen'}, {'id': 'c', 'pillar': 'p2', 'name': 'C', 'steps': 'gen'},
                      {'id': 'tp', 'pillar': 'tl', 'name': 'Tools', 'steps': 'gen'}],
            'threads': [{'id': 'a1', 'part': 'a', 'name': 'A1', 'status': 'done', 'stage': 4}, {'id': 'a2', 'part': 'a', 'name': 'A2', 'status': 'backlog', 'stage': 2},
                        {'id': 'a3', 'part': 'a', 'name': 'A3', 'status': 'backlog', 'stage': 0}, {'id': 'b1', 'part': 'b', 'name': 'B1', 'status': 'backlog', 'stage': 1},
                        {'id': 'b2', 'part': 'b', 'name': 'B2 shared', 'status': 'backlog'},
                        {'id': 'c1', 'part': 'c', 'name': 'C1', 'status': 'active', 'stage': 3}, {'id': 'c2', 'part': 'c', 'name': 'C2', 'status': 'active', 'stage': 1},
                        {'id': 'c3', 'part': 'c', 'name': 'C3', 'status': 'active', 'stage': 1}, {'id': 'c4', 'part': 'c', 'name': 'C4', 'status': 'active', 'stage': 1},
                        {'id': 'c5', 'part': 'c', 'name': 'C5', 'status': 'backlog', 'stage': 0}, {'id': 't1', 'part': 'tp', 'name': 'Tool 1', 'status': 'backlog'}]}
def card(i, thread, col='up', lane='claude', changed='2026-12-07', **kw):
    d = {'id': i, 'thread': thread, 'col': col, 'lane': lane, 'title': 'T ' + i, 'next': 'Next of ' + i + '\nsecond line', 'changed': changed, 'created': changed, 'blocks': [], 'history': []}
    d.update(kw); return d
def pyroll(g):   # the same maths, done here a second way
    pp = {}
    for p in g['parts']:
        ss = [t['stage'] * 25 for t in g['threads'] if t['part'] == p['id'] and 'stage' in t]
        pp[p['id']] = sum(ss) / len(ss) if ss else None
    pl = {}
    for p in g['pillars']:
        v = [pp[x['id']] for x in g['parts'] if x['pillar'] == p['id'] and pp[x['id']] is not None]
        pl[p['id']] = (sum(v) / len(v) if v else None) if p['pct'] else None
    return pp, pl

def main():
    port = 8140
    ports = [port, port + 2, port + 4, port + 6]
    rigs = []
    try:
        # ---- the rigs: the real map and board, a map with five Active, a map over 1 MiB, and the real map with no token
        rig = Rig(BD, ports[0], {'STUB_GAMEMAP': os.path.join(ROOT, 'data', 'gamemap.json')}); rigs.append(rig)
        g5 = copy.deepcopy(GM)
        for t in g5['threads']:
            if t['status'] == 'active': t['status'] = 'backlog'
        names = [t['id'] for t in g5['threads'] if t.get('stage') is not None and t['stage'] < 4][:6]
        for n in names[:4]:
            [t for t in g5['threads'] if t['id'] == n][0]['status'] = 'active'
        t5 = tempfile.mkdtemp(); p5 = os.path.join(t5, 'gamemap.json'); json.dump(g5, open(p5, 'w'), indent=1)
        rig5 = Rig(BD, ports[1], {'STUB_GAMEMAP': p5}); rigs.append(rig5)
        gbig = copy.deepcopy(GM); gbig['pad'] = 'x' * 1100000
        tb = tempfile.mkdtemp(); pb = os.path.join(tb, 'gamemap.json'); json.dump(gbig, open(pb, 'w'), indent=1)
        rigb = Rig(BD, ports[2], {'STUB_GAMEMAP': pb}); rigs.append(rigb)
        rig0 = Rig(BD, ports[3], {'STUB_GAMEMAP': os.path.join(ROOT, 'data', 'gamemap.json')}); rigs.append(rig0)
        U = lambda r: r.url.replace('board.html', 'gamemap.html')

        with sync_playwright() as p:
            br = p.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None)
            ctx = br.new_context(viewport={'width': 951, 'height': 648}, device_scale_factor=1)
            ctx.add_init_script(INIT + INIT_NOW)
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            pg.goto(U(rig)); pg.wait_for_selector('.pl', timeout=20000)

            # ---- G1 rollup
            fx = fixture()
            r = pg.evaluate('g=>__GM.rollup(g)', fx)
            ok(r['parts']['a'] == (100 + 50 + 0) / 3, 'G1 part A is the mean of its three staged threads (%s)' % r['parts']['a'])
            ok(r['parts']['b'] == 25, 'G1 part B leaves out the thread with no stage (%s)' % r['parts']['b'])
            ok(r['pillars']['p1'] == ((150 / 3) + 25) / 2, 'G1 pillar P1 is the mean of its parts, not of its threads (%s)' % r['pillars']['p1'])
            ok(r['pillars']['tl'] is None and r['parts']['tp'] is None, 'G1 Tools has no percent')
            ok(abs(r['pillars']['p2'] - (75 + 25 + 25 + 25 + 0) / 5) < 1e-9, 'G1 planned threads count at 0 (%s)' % r['pillars']['p2'])
            real = pg.evaluate('g=>__GM.rollup(g)', GM); pp, pl = pyroll(GM)
            ok(all(abs((real['parts'][k] if real['parts'][k] is not None else -1) - (v if v is not None else -1)) < 1e-9 for k, v in pp.items()), 'G1 every part of the real map agrees with a second calculation')
            ok(all(abs((real['pillars'][k] if real['pillars'][k] is not None else -1) - (v if v is not None else -1)) < 1e-9 for k, v in pl.items()), 'G1 every pillar of the real map agrees with a second calculation (%s)' % {k: round(v) for k, v in pl.items() if v is not None})
            shown = pg.evaluate("[...document.querySelectorAll('.pl:not(.tools)')].map(e=>[e.dataset.p,e.querySelector('.ph .pct').textContent])")
            ok(all(d[1] == '%d%%' % round(pl[d[0]]) for d in shown) and len(shown) == 6, 'G1 the page shows each pillar with its rounded percent (%s)' % shown)

            # ---- G2 quiet
            def info(thr_id, cards, g=None):
                return pg.evaluate('([g,id,c,n])=>{const i=__GM.info(g,g.threads.find(t=>t.id===id),c,n);return {q:i.quiet,next:i.next,nid:i.nextId,w:i.waiting,open:i.open.length}}', [g or fx, thr_id, cards, NOWMS])
            old = card('c-old', 'c1', changed='2026-12-04'); new = card('c-new', 'c1', changed='2026-12-07')
            ok(info('c1', [old])['q'] != '', 'G2 Active and no card changed for 3 days is Quiet')
            ok(info('c1', [old, new])['q'] == '', 'G2 a card changed today clears it')
            recent = card('c-h', 'c1', changed='2026-12-05', history=[{'d': '2026-12-07', 't': 'x', 'at': '2026-12-07T19:00:00Z'}])
            ok(info('c1', [recent])['q'] == '', 'G2 a history stamp an hour old counts as a change')
            stale = card('c-h2', 'c1', changed='2026-12-07', history=[{'d': '2026-12-05', 't': 'x', 'at': '2026-12-05T01:00:00Z'}])
            ok(info('c1', [card('c-x', 'c1', changed='2026-12-05')])['q'] == '', 'G2 a card changed on 12-05 is 44 hours old at 20:00 on 12-07, under the 48 (a date counts to the end of its day)')
            ok(info('c1', [card('c-x', 'c1', changed='2026-12-05'), card('c-z', 'c1', changed='2026-12-05')])['q'] == '' and info('c1', [card('c-x', 'c1', changed='2026-12-04')])['q'] != '', 'G2 and a card from 12-04 is over it')
            ok(info('c1', [stale])['q'] == '', 'G2 a card changed today stays fresh even with an old history stamp')
            stk = card('t-stuck', 'c1', lane='tom', unstick={'card': 'c-x', 'kind': 'stuck'})
            ok('Stuck twice' in info('c1', [new, stk])['q'], 'G2 a Stuck twice card makes it Quiet even when something changed today')
            ok(info('c1', [])['q'] != '', 'G2 Active with no board card is Quiet')
            ok(info('c1', [card('c-d', 'c1', col='done')])['q'] != '', 'G2 Active with every card Done and nothing waiting is Quiet')
            ok(info('a2', [old])['q'] == '', 'G2 a thread that is not Active is never Quiet')
            iw = info('c1', [new, card('t-w', 'c1', lane='tom', changed='2026-12-06')])
            ok(iw['nid'] == 'c-new' and iw['next'] == 'Next of c-new' and iw['w'] == 'Claude', 'G2 next step is the first line of the newest open card, waiting on its owner (%s)' % iw)
            ok(info('c1', [card('t-y', 'c1', lane='tom')])['w'] == 'you', 'G2 a Tom card means waiting on you')
            ok(info('c1', [card('c-s', 'c1', col='wait', blocks=[]), card('x-svc', 'zz', lane='xai', service='clip-gen', blocks=['c-s'])])['w'] == 'a service', 'G2 a card waiting on a service run says a service')

            # ---- G3 limit and stage rules
            def patch(g, tid, pt, opts=None):
                return pg.evaluate('([g,id,p,o])=>{try{const r=__GM.applyPatch(g,id,p,o);return {g:r}}catch(e){return {err:e.message,pause:e.pause||null}}}', [g, tid, pt, opts or {}])
            res = patch(copy.deepcopy(fx), 'c5', {'status': 'active'})
            ok(res.get('pause') and sorted(res['pause']) == ['c1', 'c2', 'c3', 'c4'], 'G3 a fifth Active is refused and the four are named (%s)' % res)
            res = patch(copy.deepcopy(fx), 'c5', {'status': 'active'}, {'pause': 'c2'})
            st = {t['id']: t['status'] for t in res['g']['threads']} if 'g' in res else {}
            ok(st.get('c5') == 'active' and st.get('c2') == 'paused' and sum(1 for v in st.values() if v == 'active') == 4, 'G3 pausing one in the same change lets it through')
            ok(not gamemap_check.check_doc(res['g']), 'G3 the result is a valid map (%s)' % gamemap_check.check_doc(res.get('g', {})))
            res = patch(copy.deepcopy(fx), 'a2', {'stage': 4}); t = [x for x in res['g']['threads'] if x['id'] == 'a2'][0]
            ok(t['stage'] == 4 and t['status'] == 'done' and t['by'] == 'tom', 'G3 stage 4 makes a thread Done, marked as your change')
            f3 = copy.deepcopy(fx); [x for x in f3['threads'] if x['id'] == 'c4'][0]['status'] = 'backlog'
            res = patch(f3, 'a1', {'status': 'active'}); t = [x for x in res['g']['threads'] if x['id'] == 'a1'][0]
            ok(t['status'] == 'active' and t['stage'] == 3, 'G3 a Done thread moved back to Active drops to stage 3')
            res = patch(copy.deepcopy(fx), 'a3', {'status': 'done'}); t = [x for x in res['g']['threads'] if x['id'] == 'a3'][0]
            ok(t['stage'] == 4, 'G3 marking a staged thread Done sets its stage to 4')
            res = patch(copy.deepcopy(fx), 'b2', {'status': 'done'}); t = [x for x in res['g']['threads'] if x['id'] == 'b2'][0]
            ok(t['status'] == 'done' and 'stage' not in t, 'G3 a thread with no stage can be Done without gaining one')
            res = patch(copy.deepcopy(fx), 't1', {'stage': 2})
            ok(res.get('err'), 'G3 a tool thread has no stage to set')
            ok(patch(copy.deepcopy(fx), 'nope', {'status': 'paused'}).get('err'), 'G3 an unknown thread is refused')
            ok(not errs, 'G1 to G3 the page raised no error (%s)' % errs[:2])

            # ---- G4 the data and the checkers
            ok(not gamemap_check.check_doc(GM), 'G4 data/gamemap.json passes gamemap_check (%s)' % gamemap_check.check_doc(GM)[:2])
            def bad(mut): d = copy.deepcopy(GM); mut(d); return gamemap_check.check_doc(d)
            ok(bad(lambda d: d['threads'][0].update(part='zzz')), 'G4 a thread naming no part is refused')
            ok(bad(lambda d: [t for t in d['threads'] if t['id'].startswith('tool-')][0].update(stage=1)), 'G4 a stage on a Tools thread is refused')
            ok(bad(lambda d: d['threads'][0].update(status='done', stage=2)), 'G4 Done with a stage under 4 is refused')
            ok(bad(lambda d: [t.update(status='active') for t in d['threads'][:6]]), 'G4 more than four Active is refused')
            ok(bad(lambda d: d['threads'].append(dict(d['threads'][0]))), 'G4 a duplicate thread id is refused')
            ok(bad(lambda d: d['threads'][0].update(est='a \u2014 b')), 'G4 an em dash is refused')
            tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, 'data'))
            shutil.copy(os.path.join(ROOT, 'data', 'gamemap.json'), os.path.join(tmp, 'data', 'gamemap.json'))
            [shutil.copy(os.path.join(ROOT, 'data', f), os.path.join(tmp, 'data', f)) for f in ('board-archive.json',) if os.path.exists(os.path.join(ROOT, 'data', f))]   # a stub on the archive resolves old ids
            bb = copy.deepcopy(BD); some = [c for c in bb['cards'] if c.get('thread')][0]
            def bc(thread):
                c2 = copy.deepcopy(bb)
                [x for x in c2['cards'] if x['id'] == some['id']][0]['thread'] = thread
                path = os.path.join(tmp, 'data', 'board.json'); json.dump(c2, open(path, 'w'), indent=1)
                r = subprocess.run([sys.executable, os.path.join(HERE, 'board_check.py'), path], capture_output=True, text=True, cwd=ROOT)
                return r.returncode, (r.stdout + r.stderr)
            rc, o = bc(GM['threads'][5]['id']); ok(rc == 0, 'G4 board_check accepts a card whose thread is a real thread (%s)' % o.strip()[-120:])
            rc, o = bc('no-such-thread'); ok(rc != 0 and 'no-such-thread' in o, 'G4 board_check refuses an unknown thread id (%s)' % o.strip()[-140:])
            ids = {t['id'] for t in GM['threads']}
            today = '2026-12-07'; cutoff = (datetime.date(2026, 12, 7) - datetime.timedelta(days=7)).isoformat()
            need = [c for c in BD['cards'] if (c.get('col') != 'done' or (c.get('changed') or c.get('done') or '') >= cutoff or (c.get('done') or '') >= cutoff)]
            miss = [c['id'] for c in need if c.get('thread') not in ids and not (c.get('col') == 'done' and (c.get('done') or c.get('changed') or '') < cutoff)]
            ok(not miss, 'G4 every open card and every Done card of the last 7 days has a thread (%d without: %s)' % (len(miss), miss[:5]))
            ok(all(c.get('thread') in ids for c in BD['cards'] if c.get('thread')), 'G4 every `thread` on the board is on the map')
            act = {t['id']: t for t in GM['threads'] if t['status'] == 'active'}
            ok(sorted(act) == ['anim-tom-2', 'anim-tom-3'] and 'Gamer Geek' in act['anim-tom-2']['name'] and 'Star Baker' in act['anim-tom-3']['name'], 'G4 Tom: Gamer Geek and Tom: Star Baker start Active (%s)' % list(act))
            ok(not any('\u2014' in json.dumps(c) for c in [GM]), 'G4 no em dash in the map')

            # ---- G6 pictures on the real data (951 x 648), and the Star Baker flag
            pg.goto(U(rig)); pg.wait_for_selector('.tc', timeout=20000)
            ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), 'G6 951 x 648 no sideways scroll')
            sb = pg.locator('.tc[data-t="anim-tom-3"]')
            ok(sb.count() == 1 and sb.locator('.chip.q').count() == 1, 'G6 Star Baker shows the Quiet flag (stuck twice since 12-06)')
            ok(pg.locator('.tc[data-t="anim-tom-2"]').count() == 1, 'G6 Gamer Geek is in Active')
            ok(pg.locator('.seg button.on').inner_text().startswith('Active 2 of 4'), 'G6 the Active tab says 2 of 4 (%s)' % pg.locator('.seg button.on').inner_text())
            pg.screenshot(path=os.path.join(out, 'wide-951x648.png'))
            pg.locator('.pl[data-p="battle"] .ph').click(); pg.wait_for_timeout(200)
            pg.screenshot(path=os.path.join(out, 'wide-battle-open.png'))
            sb.click(); pg.wait_for_selector('#sheet', state='visible'); pg.wait_for_timeout(200)
            ok(pg.locator('#sheet .lad button').count() == 5 and pg.locator('#sheet .sts button').count() == 4 and pg.locator('#sheet .cl').count() >= 1, 'G6 the thread sheet has the five-step ladder, four statuses and its board cards')
            ok(pg.locator('#sheet .cl a, #sheet a.cl').first.get_attribute('href').startswith('board.html?card='), 'G6 each board card in the sheet links to its card on the board')
            pg.screenshot(path=os.path.join(out, 'wide-sheet.png'))
            pg.keyboard.press('Escape')
            for (w, h, nm) in ((390, 844, 'portrait-390x844'), (382, 580, 'duo-382x580')):
                c2 = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True); c2.add_init_script(INIT + INIT_NOW)
                q = c2.new_page(); q.goto(U(rig)); q.wait_for_selector('.tc', timeout=20000)
                ok(q.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), 'G6 %s no sideways scroll' % nm)
                hh = q.evaluate("document.querySelector('header').getBoundingClientRect().height")
                ok(hh <= 56, 'G6 %s header is one row (%spx)' % (nm, hh))
                q.screenshot(path=os.path.join(out, nm + '.png'))
                q.locator('.pl[data-p="battle"] .ph').click(); q.wait_for_timeout(200)
                q.screenshot(path=os.path.join(out, nm + '-battle-open.png'), full_page=False)
                q.locator('.tc[data-t="anim-tom-3"]').click(); q.wait_for_selector('#sheet', state='visible'); q.wait_for_timeout(200)
                ok(q.evaluate("(()=>{const s=document.getElementById('sheet').getBoundingClientRect();return s.left>=0&&s.right<=innerWidth+1})()"), 'G6 %s the sheet fits the width' % nm)
                q.screenshot(path=os.path.join(out, nm + '-sheet.png'))
                c2.close()

            # ---- G5 saving, through the stub
            def log(r):
                import urllib.request
                return json.load(urllib.request.urlopen('http://127.0.0.1:%d/log' % (r.stub_port)))
            for r_ in rigs: r_.stub_port = int(re.search(r'gh=http://127.0.0.1:(\d+)', r_.url).group(1))
            def stored(r_):
                import urllib.request
                req = urllib.request.Request('http://127.0.0.1:%d/repos/trivituso81/adventures-of-tom/contents/data/gamemap.json' % r_.stub_port, headers={'Authorization': 'Bearer test'})
                j = json.load(urllib.request.urlopen(req))
                if not j.get('content'):
                    req = urllib.request.Request('http://127.0.0.1:%d/repos/trivituso81/adventures-of-tom/git/blobs/%s' % (r_.stub_port, j['sha']), headers={'Authorization': 'Bearer test'})
                    j = json.load(urllib.request.urlopen(req))
                return json.loads(base64.b64decode(j['content']))
            pg.goto(U(rig)); pg.wait_for_selector('.tc', timeout=20000)
            ok(pg.evaluate("document.getElementById('src').textContent") == 'live', 'G5 with a token the page reads the live file')
            pg.locator('.tc[data-t="anim-tom-2"]').click(); pg.wait_for_selector('#sheet', state='visible')
            pg.locator('#sheet .lad button[data-st="2"]').click(); pg.wait_for_function("document.getElementById('toast').style.display==='block'")
            s = stored(rig); t = [x for x in s['threads'] if x['id'] == 'anim-tom-2'][0]
            puts = [l for l in log(rig) if l.get('github') == 'PUT' and l.get('path') == 'data/gamemap.json']
            ok(t['stage'] == 2 and t['by'] == 'tom' and len(puts) == 1 and puts[0]['msg'].startswith('gamemap:'), 'G5 a stage tap is one PUT of data/gamemap.json with the new stage (%s, %d PUT)' % (t.get('stage'), len(puts)))
            ok(pg.locator('#sheet .lad button.on').inner_text().startswith('50%'), 'G5 the sheet shows the new stage at once')
            pg.locator('#sheet .sts button[data-ss="paused"]').click(); pg.wait_for_timeout(700)
            t = [x for x in stored(rig)['threads'] if x['id'] == 'anim-tom-2'][0]
            ok(t['status'] == 'paused', 'G5 a status tap is saved (%s)' % t['status'])
            pg.locator('#sheet .lad button[data-st="4"]').click(); pg.wait_for_timeout(700)
            t = [x for x in stored(rig)['threads'] if x['id'] == 'anim-tom-2'][0]
            ok(t['status'] == 'done' and t['stage'] == 4, 'G5 stage 4 saves Done')
            ok(not gamemap_check.check_doc(stored(rig)), 'G5 what was stored passes gamemap_check')
            # the limit, on a map with four Active
            q5 = ctx.new_page(); q5.goto(U(rig5)); q5.wait_for_selector('.tc', timeout=20000)
            nm5 = [t for t in json.load(open(p5))['threads'] if t['status'] == 'backlog' and 'stage' in t and t['stage'] < 4][0]
            q5.locator('.pl .ph').first.click()
            q5.evaluate("id=>__GM.openSheet(id)", nm5['id']); q5.wait_for_selector('#sheet', state='visible')
            q5.locator('#sheet .sts button[data-ss="active"]').click(); q5.wait_for_selector('#cdlg', timeout=5000)
            ok(q5.locator('#cdlg button.pick').count() == 4, 'G5 a fifth Active asks which of the four to pause')
            q5.screenshot(path=os.path.join(out, 'wide-limit-chooser.png'))
            before = len([l for l in log(rig5) if l.get('github') == 'PUT'])
            ok(before == 0, 'G5 asking wrote nothing yet')
            q5.locator('#cdlg button.pick').first.click(); q5.wait_for_function("document.getElementById('toast').style.display==='block'")
            s5 = stored(rig5); stt = [t['status'] for t in s5['threads']]
            ok(stt.count('active') == 4 and stt.count('paused') == 1 and [t for t in s5['threads'] if t['id'] == nm5['id']][0]['status'] == 'active', 'G5 the pick is paused and the new one Active in one save (%d Active, %d Paused)' % (stt.count('active'), stt.count('paused')))
            ok(len([l for l in log(rig5) if l.get('github') == 'PUT']) == 1, 'G5 that was one PUT')
            q5.locator('#sheet .sts button[data-ss="active"]').count()
            # keeping them all does nothing
            q5.evaluate("id=>__GM.openSheet(id)", [t for t in s5['threads'] if t['status'] == 'backlog' and 'stage' in t and t['stage'] < 4][0]['id'])
            q5.locator('#sheet .sts button[data-ss="active"]').click(); q5.wait_for_selector('#cdlg'); q5.locator('#cdlg [data-pausecancel]').click()
            ok(q5.locator('#cdlg').count() == 0 and len([l for l in log(rig5) if l.get('github') == 'PUT']) == 1, 'G5 Keep them all active saves nothing')
            # a file over 1 MiB reads through the blob
            qb = ctx.new_page(); qb.goto(U(rigb)); qb.wait_for_selector('.tc', timeout=20000)
            blobs = [l for l in log(rigb) if l.get('blob') == 'data/gamemap.json']
            ok(len(blobs) >= 1 and qb.evaluate("document.getElementById('src').textContent") == 'live', 'G5 a map over 1 MiB is read through the blob API (%d blob reads)' % len(blobs))
            qb.locator('.tc[data-t="anim-tom-3"]').click(); qb.wait_for_selector('#sheet', state='visible')
            qb.locator('#sheet .lad button[data-st="1"]').click(); qb.wait_for_function("document.getElementById('toast').style.display==='block'")
            ok([t for t in stored(rigb)['threads'] if t['id'] == 'anim-tom-3'][0]['stage'] == 1 and 'pad' in stored(rigb), 'G5 a save of the big map keeps the rest of the file')
            # no token: reads, cannot save
            c0 = br.new_context(viewport={'width': 951, 'height': 648}); c0.add_init_script(INIT_NOW)
            q0 = c0.new_page(); q0.goto(U(rig0).split('?')[0]); q0.wait_for_selector('.tc', timeout=20000)
            ok(q0.evaluate("document.getElementById('src').textContent") == 'site copy', 'G5 with no token the page reads the site copy')
            q0.locator('.tc[data-t="anim-tom-3"]').click(); q0.wait_for_selector('#sheet', state='visible')
            q0.locator('#sheet .lad button[data-st="1"]').click(); q0.wait_for_timeout(500)
            ok('no GitHub token' in q0.locator('#serr').inner_text(), 'G5 with no token a tap says it cannot save (%s)' % q0.locator('#serr').inner_text()[:60])
            # an address naming an unknown thread, and a known one
            qu = ctx.new_page(); qu.goto(U(rig) + '&thread=nope'); qu.wait_for_selector('.tc', timeout=20000)
            ok(qu.locator('#sheet').is_hidden(), 'G5 an unknown thread in the address opens nothing')
            qu.goto(U(rig) + '&thread=anim-tom-3'); qu.wait_for_selector('#sheet', state='visible', timeout=20000)
            ok('Star Baker' in qu.locator('#sheet h3').inner_text(), 'G5 ?thread= opens that thread (the link a card can carry)')
            ok(not errs, 'G5 the page raised no error (%s)' % errs[:2])
            # the Dashboard's Change page menu offers the page, and a pane opened on it shows it (the menu reads admin.html's list)
            dc = br.new_context(viewport={'width': 3440, 'height': 1440}); dc.add_init_script(INIT + INIT_NOW); dp = dc.new_page(); dp.goto(rig.url.replace('board.html', 'dashboard.html')); dp.wait_for_selector('#pane4 [data-a=change]', timeout=120000); dp.wait_for_function("()=>{try{return __DASH.P[4].frame.contentWindow.document.readyState==='complete'}catch(e){return false}}", timeout=120000); dp.wait_for_timeout(2500)
            dp.click('#pane4 [data-a=change]'); dp.wait_for_selector('#menu button', state='visible')
            ok('Game Map' in dp.evaluate("[...document.querySelectorAll('#menu button')].map(b=>b.textContent)"), 'G6 the Dashboard Change page menu lists Game Map')
            dp.click('#menu button:text-is("Game Map")'); dp.wait_for_timeout(3500)
            ok(dp.evaluate("__DASH.P[4].frame.contentWindow.location.pathname.endsWith('gamemap.html')") and dp.evaluate("__DASH.P[1].frame.contentWindow.location.pathname.endsWith('board.html')"), 'G6 pane 4 shows the Game Map and the Board stays in pane 1')
            dp.screenshot(path=os.path.join(out, 'dashboard-gamemap-pane.png'))
            br.close()

        # ---- links to the page
        b_ = open(os.path.join(ROOT, 'board.html'), encoding='utf-8').read(); a_ = open(os.path.join(ROOT, 'admin.html'), encoding='utf-8').read()
        ok('id="maplink" href="gamemap.html"' in b_, 'G6 the Board has a Map link at the top')
        ok('"gamemap.html"' in a_, 'G6 Admin lists Game Map, so the Dashboard menus offer it as a page for any pane')
    finally:
        for r_ in rigs: r_.stop()
    print('FAILS:', fails)
    sys.exit(1 if fails else 0)
main()
