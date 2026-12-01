#!/usr/bin/env python3
"""movebench/assembly_test.py (movefile1): a move made of parts (docs/MOVE_FILES.md) plays as its file says. Plays Just One Lick and Don't Tell Mom in the bench's stub fight with the clips and pictures
not made yet standing in, and checks:
  - Just One Lick: a lick part, a whack part played twice; two hits, each at its own whack mark with a freeze, a burst and a knock; the words at the second; the move is 1.7 to 4.3 s long;
  - Don't Tell Mom: three parts (bite, fling, guilty smile), no cut-in (Tom 2026-12-01), six hits one after the other each with a freeze, and a bigger last hit; the move is 6 to 10 s long (the Capstone limit);
  - the order of the parts and of the hits, no game fault, and `freeze` holds for the length the file says (24 fps frames);
  - in the real game (no Workbench, no Lab) the plain clip row plays while the clips are not made, and so it does when the parts are taken away from the file;
  - the Workbench shows the parts section with a prompt for each clip and, in portrait and landscape, a picture of the preview in the middle of each move (tools/shots/movebench/).
Run (repo root): python3 -I tools/movebench/assembly_test.py [outdir]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import golden
from playwright.sync_api import sync_playwright
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else os.path.join(ROOT, 'tools', 'shots', 'movebench'); os.makedirs(OUT, exist_ok=True)
fails = []
def check(n, ok, d=''):
    print(('ok   ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(d)[:300]))
    if not ok: fails.append(n)
JOL, DTM = 'move:lamb_tuck_ankle_tackle', 'move:double_lamby_return_cart_blitz'
def steps_of(r, do): return [s['t'] for s in r.get('stage', []) if s['do'] == do]
with sync_playwright() as pw:
    srv = golden.serve(); base = 'http://127.0.0.1:%d' % srv.server_address[1]
    br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, base)
    a = pg.evaluate('(id)=>B3BENCH.golden(id)', JOL); b = pg.evaluate('(id)=>B3BENCH.golden(id)', DTM)
    check('Just One Lick plays', a.get('finished') and not a.get('faults'), a)
    hits = [x['t'] for x in a['beats']]
    check('Just One Lick: two hits, in order', len(hits) == 2 and hits[0] < hits[1], hits)
    mk = a['run']['marks']
    check('Just One Lick: the hits are the two whack marks', abs(hits[0] - mk['whack.hit']) < .05 and abs(hits[1] - mk['whack.hit#2']) < .05, (hits, mk))
    check('Just One Lick: the lick comes before the first hit', mk['lick.lick'] < hits[0], mk)
    check('Just One Lick: a freeze, a burst and a knock at each hit', len(steps_of(a, 'freeze')) == 2 and len(steps_of(a, 'pop')) == 2 and len(steps_of(a, 'foe')) == 2, a['stage'])
    check('Just One Lick: the words land with the second hit', [s['t'] for s in a['stage'] if s['do'] == 'words'] == [steps_of(a, 'freeze')[1]], a['stage'])
    check('Just One Lick: 1.7 to 4.3 s long (the Basic limit is 4 s, Tom 2026-12-01; the pocket clip at both ends makes it about 3.9 s, and the approach run is not counted in the limit)', 1.7 <= a['len'] <= 4.3, a['len'])
    check("Don't Tell Mom plays", b.get('finished') and not b.get('faults'), b)
    hb = [x['t'] for x in b['beats']]
    check("Don't Tell Mom: six hits, in order", len(hb) == 6 and all(hb[i] < hb[i + 1] for i in range(5)), hb)
    check("Don't Tell Mom: three parts in order", b['run']['marks']['bite.chomp'] < b['run']['marks']['fling.release'] < b['run']['marks']['guilty.smile'], b['run']['marks'])
    check("Don't Tell Mom: the first thing flies at the release", abs(steps_of(b, 'fly')[0] - b['run']['marks']['fling.release']) < .1, (steps_of(b, 'fly'), b['run']['marks']))
    check("Don't Tell Mom: six things fly, six freezes, no cut-in, a flash", len(steps_of(b, 'fly')) == 6 and len(steps_of(b, 'freeze')) == 6 and len(steps_of(b, 'cutin')) == 0 and len(steps_of(b, 'flash')) == 1, [s['do'] for s in b['stage']])
    check("Don't Tell Mom: the smile comes after the last hit", b['run']['marks']['guilty.smile'] > hb[-1], hb)
    check("Don't Tell Mom: the last freeze is the longest", b['hold'][-1]['dur'] > max(h['dur'] for h in b['hold'][:-1]), b['hold'])
    # nerdstoss1: Nerds Toss, built from Tom's two videos (take-out, fastball): present, three tosses, the take-out played backward
    NT = 'move:the_floor_is_lava'; c = pg.evaluate('(id)=>B3BENCH.golden(id)', NT); hc = [x['t'] for x in c['beats']]; mc = c['run']['marks']
    check('Nerds Toss plays', c.get('finished') and not c.get('faults'), c)
    check('Nerds Toss: three hits, in order, each after its own toss', len(hc) == 3 and hc[0] < hc[1] < hc[2] and mc['toss1.release'] < hc[0] and mc['toss2.release'] < hc[1] and mc['toss3.release'] < hc[2], (hc, mc))
    check('Nerds Toss: five parts in order (present, three tosses, put away)', mc['present.box'] < mc['present.line'] < mc['toss1.release'] < mc['toss2.release'] < mc['toss3.release'] < mc['putaway.gone'], mc)
    fl = [s for s in c['stage'] if s['do'] == 'fly']
    check('Nerds Toss: three Nerds fly, one at each release', [s['id'] for s in fl] == ['nerd1', 'nerd2', 'nerd3'] and all(abs(fl[i]['t'] - mc['toss%d.release' % (i + 1)]) < .1 for i in range(3)), (fl, mc))
    check('Nerds Toss: a freeze and a knock at each landing, the third with a shake', len(steps_of(c, 'freeze')) == 3 and len(steps_of(c, 'foe')) == 3 and len(steps_of(c, 'shake')) >= 1 and min(steps_of(c, 'shake')) > steps_of(c, 'freeze')[2] - .05, c['stage'])
    check('Nerds Toss: the four lines are said (Have some Nerds, then one per toss, each after its landing)', len(steps_of(c, 'say')) == 4 and steps_of(c, 'say')[1] >= steps_of(c, 'freeze')[0] and steps_of(c, 'say')[3] >= steps_of(c, 'freeze')[2], steps_of(c, 'say'))
    check('Nerds Toss: 4 to 5 s long (the first skill target and limit is 5 s, Tom 2026-12-01)', 4 <= c['len'] <= 5, c['len'])
    sp = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-the-floor-is-lava.json')))['live']['assembly']['stage']['steps']
    asset = {s['id']: s['asset'] for s in sp if s.get('do') == 'fly'}
    check('Nerds Toss: each Nerd is its own picture (grape, strawberry, lemon), not one picture tinted', asset == {'nerd1': 'rose/nerdgrape', 'nerd2': 'rose/nerdstrawberry', 'nerd3': 'rose/nerdlemon'} and not any(s.get('tint') for s in sp if s.get('do') == 'fly'), asset)
    bon = [s for s in sp if s.get('do') == 'pop' and s.get('if_target_has')]; nor = [s for s in sp if s.get('do') == 'pop' and s.get('unless_target_has')]
    check('Nerds Toss: a Toasty or Dazzled monster gets a bigger gold pop (and a louder crackle) than a plain one', len(bon) == 3 and len(nor) == 3 and all(b['tint'] == '#ffc933' and b['scale'] > n['scale'] and b['if_target_has'] == ['toasty', 'dazzled'] for b, n in zip(bon, nor)), (bon, nor))
    pl = pg.evaluate("()=>{const R=msStageRow('move:the_floor_is_lava'); return {parts:!!(R&&R.parts), plain:!!msLive('move:the_floor_is_lava').body}}")
    check('Nerds Toss: the Nerd picture is not made yet, so the real game plays the move it was until it is baked', not pl['parts'] and pl['plain'], pl)
    check("Don't Tell Mom: 6 to 10 s long (the Capstone limit is 10 s, Tom 2026-12-01; a limit, not a target)", 6 <= b['len'] <= 10, b['len'])
    # ownclips2: highlighting the move asks for every part's clip ahead of the press (a cold phone waited about a second after it)
    wm = pg.evaluate("()=>{B3C.need.clear(); const got=b3gWarmMove('move:lamb_tuck_ankle_tackle'); return {got, asked:[...B3C.need.keys()].filter(k=>k.indexOf('rose_jol')===0).sort()};}")
    check(JOL + ': highlighting it asks for the pocket, lick and whack clips before the press', wm['asked'] == ['rose_jol_lick', 'rose_jol_pull', 'rose_jol_whack'], wm)
    # the file without its parts is the move it was: the plain row (one clip) answers, not the parts
    r = pg.evaluate("""()=>{const out={}; for(const id of ['move:lamb_tuck_ankle_tackle','move:double_lamby_return_cart_blitz']){ const R=msStageRow(id); out[id]={parts:!!(R&&R.parts), assembling:!!(R&&R.assembling)};
      const s=JSON.parse(JSON.stringify(msLive(id))); delete s.assembly; msSet(id,s); const P=msStageRow(id); out[id].plain={parts:!!(P&&P.parts), clip:P&&P.body&&P.body.clip}; msReset(); } return out;}""")
    check(DTM + ': outside the Workbench and the Lab (the real game) its clips are not all made, so the plain clip row answers', not r[DTM]['parts'] and not r[DTM]['assembling'] and r[DTM]['plain']['clip'], r[DTM])
    # ownclips1: Just One Lick has all its clips (Tom's own videos) and its still, so the real game plays the assembly
    check(JOL + ': every clip and still is baked, so the real game plays the parts', r[JOL]['parts'] and r[JOL]['assembling'], r[JOL])
    for id in (JOL, DTM):
        check(id + ': without its parts the plain clip row plays', not r[id]['plain']['parts'] and r[id]['plain']['clip'], r[id])
    # the Workbench: the parts section and a picture of each move in the middle, in both orientations
    for (w, h, tag) in ((466, 657, 'upright'), (951, 648, 'sideways')):
        for id, nm, hit_wait in ((JOL, 'jol', 1.3), (DTM, 'dtm', 3.6)):
            p2 = br.new_page(viewport={'width': w, 'height': h}); errs = []; p2.on('pageerror', lambda e: errs.append(str(e)[:200]))
            p2.goto(base + '/battle-guide.html#anims/' + id)
            p2.wait_for_selector('#wbstg', state='attached', timeout=90000)
            if tag == 'upright':
                n = p2.evaluate("()=>document.querySelectorAll('#s-parts .wbpart').length"); pr = p2.evaluate("()=>[...document.querySelectorAll('#s-parts .wbpartpr')].filter(x=>x.textContent.indexOf('MOTION')>=0).length")
                check(id + ': the Workbench lists the parts (clips and stills), each clip with its prompt (Just One Lick: the four clips are your own videos, so none has a prompt)', n == 5 and pr == (3 if id == DTM else 0), (n, pr))
            p2.wait_for_selector('#bnstart', state='visible', timeout=90000); p2.click('#bnstart')
            p2.wait_for_function("()=>{const c=document.getElementById('bnplay');return c&&c.textContent==='Pause';}", timeout=120000)
            p2.wait_for_timeout(int(hit_wait * 1000))
            p2.screenshot(path=os.path.join(OUT, 'assembly-%s-%s.png' % (nm, tag)))
            check(id + ' ' + tag + ': no page error', not errs, errs); p2.close()
    br.close()
print('FAILS:' if fails else 'all passed', fails if fails else '')
sys.exit(1 if fails else 0)
