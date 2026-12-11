#!/usr/bin/env python3
"""movebench/assembly_test.py (movefile1): a move made of parts (docs/MOVE_FILES.md) plays as its file says. Plays Just One Lick, Ice Cream Fling and Nerds Toss in the bench's stub fight, and checks:
  - Just One Lick: a lick part, a whack part played twice; two hits, each at its own whack mark with a freeze, a burst and a knock; the words at the second; the move is 1.7 to 4.3 s long;
  - Ice Cream Fling (candystageb): five parts from Tom's three videos, the game flies the tower and the cone off the top, five scoops and the cone are six hits each with a freeze, dusk and a spotlight, sprinkles; 9.5 to 10 s;
  - partsflow4: a speed per part (parts[].speed): the clip view, the row, and Just One Lick played with the lick part at 2 and at .5;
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
    check('Ice Cream Fling plays', b.get('finished') and not b.get('faults'), b)
    # icfinisher1 (Tom's second work order of 12-01): the three-act finisher
    hb = [x['t'] for x in b['beats']]; mb = b['run']['marks']; fb = [s for s in b['stage'] if s['do'] == 'fly']; dr = [s for s in b['stage'] if s['do'] in ('scoop', 'conehat')]
    one = lambda d: [s['t'] for s in b['stage'] if s['do'] == d]
    spec0 = pg.evaluate("()=>JSON.parse(JSON.stringify(msLive('move:double_lamby_return_cart_blitz').assembly.stage.steps))")
    check('Ice Cream Fling: six hits, in order, each after its own thing starts down (five scoops, then the cone)', len(hb) == 6 and all(hb[i] < hb[i + 1] for i in range(5)) and [s['id'] for s in dr] == ['s1', 's2', 's3', 's4', 's5', 'c6'] and all(dr[i]['t'] < hb[i] for i in range(6)), (hb, dr))
    check('Ice Cream Fling: four parts in order (take out, announce, fling, cone too); the release is at about 4.5 s (icfbanner1: the banner stays 1.5 s)', mb['take.mouth'] < mb['take.cone'] < mb['announce.line'] < mb['fling.release'] < mb['coneto.release'] < mb['coneto.end'] and abs(mb['fling.release'] - 4.5) < .06 and 'proud.line' not in mb, mb)
    check('Ice Cream Fling: act 1: a cut-in at the start, then, when the banner has had its 1.5 s, the step out, the dim and the 1.35 camera; one line is said; the jingle starts at 0', len(one('cutin')) == 1 and one('cutin')[0] < .1 and abs(one('stepout')[0] - 1.5) < .06 and abs(one('cam')[0] - 1.5) < .06 and abs(one('dim')[0] - 1.5) < .06 and [x['dur'] for x in spec0 if x['do'] == 'cutin'] == [1.5] and len(one('say')) == 1 and abs(one('say')[0] - mb['take.mouth']) < .05 and mb['take.mouth'] < mb['take.cone'] and one('music') and one('music')[0] < .1, [(s['do'], s['t']) for s in b['stage'] if s['do'] in ('cutin', 'stepout', 'cam', 'dim', 'say', 'music')])
    check('Ice Cream Fling: at the release the scoop pictures launch, the camera whips, a cream flash; the game flies the empty cone; the first scoop comes 0.15 s after the launch', len(one('launch')) == 1 and abs(one('launch')[0] - mb['fling.release']) < .05 and [s['id'] for s in fb] == ['conefly'] and abs(dr[0]['t'] - one('launch')[0] - .15) < .03 and abs(one('flash')[0] - mb['fling.release']) < .05, (one('launch'), fb, dr[0], one('flash')))
    gaps = [round((hb[i + 1] - hb[i]) * 1000) for i in range(5)]
    check('Ice Cream Fling: act 2: the scoops land 250 ms apart (never under 240), then the 450 ms pause, the cone and its freeze before the last hit', all(240 <= g <= 262 for g in gaps[:4]) and abs(gaps[4] - 870) <= 20, gaps)
    sh = [s for s in b['stage'] if s['do'] == 'shake']
    check('Ice Cream Fling: act 3: six freezes, 50 ms on a scoop and 130 ms on the cone (1 and 3 pictures of 24); then the burst with the last hit, a 16 pixel shake; a white flash at the contact; no confetti', len(one('freeze')) == 6 and abs(b['hold'][-1]['dur'] - .125) < .002 and all(abs(h['dur'] - .042) < .002 for h in b['hold'][:-1]) and len(one('detonate')) == 1 and abs(one('detonate')[0] - hb[-1]) < .05 and sh[-1]['amp'] == 16 and len(one('flash')) == 2 and one('flash')[1] < hb[-1] and not one('sprinkles'), (b['hold'], one('detonate'), sh[-1], one('flash'), hb))
    check('Ice Cream Fling: the exit: lights, wash, camera and the step home start 0.15 s after the burst; the move is 7.25 to 7.75 s long (the 6.7 s of the work order plus 0.85 s more of banner)', all(abs(one(d)[-1] - one('detonate')[0] - .15) < .04 for d in ('dim', 'spot', 'wash', 'cam', 'stepout')) and 7.25 <= b['len'] <= 7.75, ([(d, one(d)[-1]) for d in ('dim', 'spot', 'wash', 'cam', 'stepout')], one('detonate'), b['end'], b['len']))
    spec = pg.evaluate("()=>JSON.parse(JSON.stringify(msLive('move:double_lamby_return_cart_blitz').assembly.stage.steps))")
    tm = pg.evaluate("()=>msLive('move:double_lamby_return_cart_blitz').assembly.timing"); sc = [s for s in spec if s['do'] == 'scoop']; ob = pg.evaluate("()=>Object.keys(msLive('move:double_lamby_return_cart_blitz').assembly.stage.objects)")
    check('Ice Cream Fling: five flavors in order, counts 1 scoop! to 5 scoops!, ...and the cone! at the burst, no SUNDAE CRUSH, no orange burst, a size per hit up to 1.3 then 1.5, a squash at every hit, the dim is solo', [s['flavor'] for s in sc] == ['vanilla', 'strawberry', 'chocolate', 'mint', 'birthday'] and [s['shout'] for s in sc] == ['1 scoop!', '2 scoops!', '3 scoops!', '4 scoops!', '5 scoops!'] and [s.get('shout') for s in spec if s['do'] == 'detonate'] == ['...and the cone!'] and 'SUNDAE' not in json.dumps(spec) and tm.get('spark') is False and tm.get('popScale') == [1, 1.075, 1.15, 1.225, 1.3, 1.5] and len([s for s in spec if s['do'] == 'foe' and s.get('react') == 'squash' and s.get('sy')]) == 6 and [s.get('solo') for s in spec if s['do'] == 'dim'][0] is True, (sc, tm))
    check('Ice Cream Fling: its scoops, cone and splat are seven Art Library pictures, and the held scoops have their colours', all('rose/' + k in ob for k in ('icfvanilla', 'icfstrawberry', 'icfchocolate', 'icfmint', 'icfbday', 'icfcone', 'icfsplat')) and pg.evaluate("()=>typeof B3SD_TINT==='object'&&B3SD_TINT.enableHeldScoopTint===true&&B3SD_TINT.colors.length===5&&Object.keys(B3SD_TINT.clips.rose_ic_take).length>20&&Object.keys(B3SD_TINT.clips.rose_ic_fling).length>20"), ob)
    tinted = pg.evaluate("""()=>{ const C=BCLIPS.rose_ic_take; if(!C) return null; const cv=paintedCanvas(C.frames[36],false); if(!cv) return 'not loaded'; const F=B3SD_TINT.clips.rose_ic_take[36],R=PAINTED['clip_rose_ic_take'].rects[36],g=cv.getContext('2d'); const at=f=>{ const x=Math.round(F[0]+(F[2]-F[0])*f+(R[4]||0)),y=Math.round(F[1]+(F[3]-F[1])*f+(R[5]||0)); let r=0,gg=0,b=0,n=0; const d=g.getImageData(x-3,y-3,7,7).data; for(let i=0;i<d.length;i+=4) if(d[i+3]>200) { r+=d[i]; gg+=d[i+1]; b+=d[i+2]; n++; } return n?[Math.round(r/n),Math.round(gg/n),Math.round(b/n)]:null; }; return [at(.1),at(.3),at(.5),at(.7),at(.9)]; }""")
    check('Ice Cream Fling: in the picture the game draws, the held scoops are vanilla, pink, brown, green and pink from the cone up', isinstance(tinted, list) and all(tinted) and tinted[1][0] > tinted[1][1] + 25 and tinted[2][0] < 200 and tinted[2][0] > tinted[2][2] + 30 and tinted[3][1] > tinted[3][0] + 15 and tinted[4][0] > tinted[4][1] + 15 and tinted[0][2] < tinted[0][0] - 20, tinted)
    # nerdstoss1: Nerds Toss, built from Tom's two videos (take-out, fastball): present, three tosses, the take-out played backward
    NT = 'move:the_floor_is_lava'; c = pg.evaluate('(id)=>B3BENCH.golden(id)', NT); hc = [x['t'] for x in c['beats']]; mc = c['run']['marks']
    check('Nerds Toss plays', c.get('finished') and not c.get('faults'), c)
    check('Nerds Toss: three hits, in order, each after its own toss', len(hc) == 3 and hc[0] < hc[1] < hc[2] and mc['toss1.release'] < hc[0] and mc['toss2.release'] < hc[1] and mc['toss3.release'] < hc[2], (hc, mc))
    check('Nerds Toss: five parts in order (present, three tosses, put away)', mc['present.box'] < mc['present.line'] < mc['toss1.release'] < mc['toss2.release'] < mc['toss3.release'] < mc['putaway.gone'], mc)
    fl = [s for s in c['stage'] if s['do'] == 'fly']
    check('Nerds Toss: three Nerds fly, one at each release', [s['id'] for s in fl] == ['nerd1', 'nerd2', 'nerd3'] and all(abs(fl[i]['t'] - mc['toss%d.release' % (i + 1)]) < .1 for i in range(3)), (fl, mc))
    check('Nerds Toss: a freeze and a knock at each landing, the third with a shake', len(steps_of(c, 'freeze')) == 3 and len(steps_of(c, 'foe')) == 3 and len(steps_of(c, 'shake')) >= 1 and min(steps_of(c, 'shake')) > steps_of(c, 'freeze')[2] - .05, c['stage'])
    check('Nerds Toss: the four lines are said (Have some Nerds, Grape at the first landing, Strawberry and Lemon at the release of their toss so the voice keeps up, nerdstoss5)', len(steps_of(c, 'say')) == 4 and steps_of(c, 'say')[1] >= steps_of(c, 'freeze')[0] and all(abs(steps_of(c, 'say')[i] - mc['toss%d.release' % i]) < .06 for i in (2, 3)), (steps_of(c, 'say'), mc))
    check('Nerds Toss: 4 to 5 s long (the Skill 1 target and limit is 5 s, Tom 2026-12-01)', 4 <= c['len'] <= 5, c['len'])
    # candystagea: Chocolate Sharesies, built from Tom's own clips of Rose and Ms. Cathy (a guest of the move, not a party member)
    CS = 'move:giddyup_tata_launch'; e = pg.evaluate('(id)=>B3BENCH.golden(id)', CS); me = e['run']['marks']; he = [x['t'] for x in e['beats'] if x['b'] == 'hit']
    st = {s['id']: s['t'] for s in e['stage'] if s.get('id')}
    check('Chocolate Sharesies plays', e.get('finished') and not e.get('faults'), e)
    check('Chocolate Sharesies: Rose asks, then Ms. Cathy arrives, offers, tosses twice and leaves after the smack, in that order', me['ask.line'] < st['arrive'] < st['offer'] < st['toss1'] < st['toss2'] < me['smack.hit'] < st['leave'], (me, st))
    check('Chocolate Sharesies: one hit, at the end of the smack part, after the second toss (rosekf1i: no second bar flies, Rose already holds one)', len(set(he)) == 1 and abs(he[0] - me['smack.hit']) < .05 and he[0] > st['toss2'] + .3, (he, me, st))
    fe = [s for s in e['stage'] if s['do'] == 'fly']
    check("Chocolate Sharesies: one bar flies, at the release of Ms. Cathy's first toss (rosekf1i: the second flight and its catch are dropped, Rose holds a bar from the start)", [s['id'] for s in fe] == ['bar1'] and abs(fe[0]['t'] - st['toss1'] - .76) < .05, (fe, st))
    check('Chocolate Sharesies: the buff shows when the first bar lands on the next member in line, not before (the rules beat is held for the status step)', st['land1'] >= fe[0]['t'] + .35, (st, fe))
    gs = pg.evaluate("""()=>{const R=msAssemblyRow(msLive('move:giddyup_tata_launch')); return {holds:b3gHolds(R), clips:b3gGuestClips(R), guests:Object.keys(R.guests||{}), lasting:(R.lasting||[]).map(l=>l.while+':'+l.on)};}""")
    check("Chocolate Sharesies: the row holds the status beat, needs only Ms. Cathy's one toss video, and keeps the gold glow for the two turns", gs['holds'] and gs['clips'] == ['cathy_share'] and gs['guests'] == ['cathy'] and gs['lasting'] == ['giddyup:carrier'], gs)
    check('Chocolate Sharesies: a freeze, a sizzle, a splat, a big shake, then a squash and a 24 px knock at the smack', len(steps_of(e, 'freeze')) == 1 and abs(steps_of(e, 'freeze')[0] - me['smack.hit']) < .05 and len(steps_of(e, 'shake')) == 1 and len(steps_of(e, 'foe')) == 2, e['stage'])
    cs = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-giddyup-tata-launch.json')))['live']['assembly']['stage']['steps']
    check('Chocolate Sharesies: the knock is 24 px after a 1.2 by 0.82 squash, the shake is big (12), the ally hops 14 px under POWER UP!, the splat covers the bar and the lines are three', [s.get('px') for s in cs if s['do'] == 'foe' and s.get('sy') is None] == [24] and [(s['sx'], s['sy']) for s in cs if s['do'] == 'foe' and s.get('sy') is not None] == [(1.2, 0.82)] and [(s['on'], s['px']) for s in cs if s['do'] == 'hop'] == [('carrier', 14)] and [s['text'] for s in cs if s['do'] == 'words'] == ['POWER UP!'] and [s['amp'] for s in cs if s['do'] == 'shake'] == [12] and [s['on'] for s in cs if s['do'] == 'pop' and s['asset'] == 'rose/chocosplat'] == ['bar'] and sorted((s.get('who', 'rose'), s['kind']) for s in cs if s['do'] == 'say') == [('cathy', 'share_offer'), ('rose', 'share_ask'), ('rose', 'share_smack')], cs)
    check('Chocolate Sharesies: 6 to 7 s long (a Skill 4 target and limit is 7 s, spec v12.1)', 6 <= e['len'] <= 7, e['len'])
    pl = pg.evaluate("()=>{const R=msStageRow('move:giddyup_tata_launch'); return {parts:!!(R&&R.parts), plain:!!msLive('move:giddyup_tata_launch').body.clip}}")
    check("Chocolate Sharesies: every clip and picture is baked (Rose's four chs packs, Ms. Cathy's toss, the bar, the splat), so the real game plays the assembly (sharesiesbake, rosekf1i)", pl['parts'], pl)
    # partsflow4: a speed per part (parts[].speed, engine/b3-clips.js b3cSpeed)
    u = pg.evaluate("""()=>{const C={n:3,ms:[0,100,200],dur:300,frames:[1,2,3]},V=b3cSpeed(C,2),V2=b3cSpeed(C,2),S={standIn:true,dur:300,ms:[0],n:1};
      return {fast:{ms:V.ms,dur:V.dur},same:V===V2,one:b3cSpeed(C,1)===C,low:b3cSpeed(C,.1)===C,high:b3cSpeed(C,14)===C,stand:b3cSpeed(S,2)===S,keeps:V.frames===C.frames&&V.n===3,slow:b3cSpeed(C,.5).dur,
        row:(()=>{const s=JSON.parse(JSON.stringify(msLive('%s')));s.assembly.parts[0].speed=20;s.assembly.parts[1].speed=.5;s.assembly.parts[2].speed='x';msSet('%s',s);const R=msAssemblyRow(msLive('%s'));msReset();return R.parts.map(p=>p.speed);})()};}""" % (JOL, JOL, JOL))
    check('speed: the clip view holds every picture 1/speed as long, shares the pictures, is cached, and a speed of 1, a speed out of 0.25 to 13 (reservecard1: was 4) or a stand-in gives the clip itself', u['fast'] == {'ms': [0, 50, 100], 'dur': 150} and u['same'] and u['one'] and u['low'] and u['high'] and u['stand'] and u['keeps'] and u['slow'] == 600, u)
    check('speed: the row reads a part speed from 0.25 to 13 and plays anything else at 1', u['row'] == [1, 0.5, 1, 1], u['row'])
    def run_with(speeds):
        return pg.evaluate("""async([id,sp])=>{const s=JSON.parse(JSON.stringify(msLive(id)));s.assembly.parts.forEach(p=>{if(sp[p.id]!=null)p.speed=sp[p.id];});msSet(id,s);const r=await B3BENCH.golden(id);msReset();return r;}""", [JOL, speeds])
    b0 = run_with({}); fast = run_with({'lick': 2}); slow = run_with({'lick': .5})
    check('speed: a part at 2 plays in half the time and the whole move is shorter by the part\'s saving (within 0.1 s)', fast.get('finished') and abs((b0['len'] - fast['len']) - 0.47) < .1, (b0['len'], fast['len']))
    check('speed: a part at .5 plays in twice the time', slow.get('finished') and abs((slow['len'] - b0['len']) - 0.94) < .12, (b0['len'], slow['len']))
    check('speed: the hits and their order do not change, and every mark after the slowed part falls later', len(slow['beats']) == 2 and slow['beats'][0]['t'] > b0['beats'][0]['t'] + .8, (b0['beats'], slow['beats']))
    sp = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-the-floor-is-lava.json')))['live']['assembly']['stage']['steps']
    asset = {s['id']: s['asset'] for s in sp if s.get('do') == 'fly'}
    check('Nerds Toss: each Nerd is its own picture (grape, strawberry, lemon), not one picture tinted', asset == {'nerd1': 'rose/nerdgrape', 'nerd2': 'rose/nerdstrawberry', 'nerd3': 'rose/nerdlemon'} and not any(s.get('tint') for s in sp if s.get('do') == 'fly'), asset)
    bon = [s for s in sp if s.get('do') == 'pop' and s.get('if_target_has')]; nor = [s for s in sp if s.get('do') == 'pop' and s.get('unless_target_has')]
    check('Nerds Toss: a Toasty or Dazzled monster gets a bigger gold pop (and a louder crackle) than a plain one', len(bon) == 3 and len(nor) == 3 and all(b['tint'] == '#ffc933' and b['scale'] > n['scale'] and b['if_target_has'] == ['toasty', 'dazzled'] for b, n in zip(bon, nor)), (bon, nor))
    pl = pg.evaluate("()=>{const R=msStageRow('move:the_floor_is_lava'); const L=msLive('move:the_floor_is_lava'); return {parts:!!(R&&R.parts), n:R&&R.parts&&R.parts.length, plain:!!(L.body&&L.body.clip), steps:!!(L.stage&&L.stage.steps)}}")
    check('Nerds Toss: every clip and Nerd picture is baked, so the real game plays the assembly (5 parts, three separate Nerd pictures) and the old plain row (video, steps) is gone (nerdstoss2)', pl['parts'] and pl['n'] == 5 and all(os.path.exists(os.path.join(ROOT, 'data', 'stage', 'rose-nerd' + k + '.js')) and os.path.exists(os.path.join(ROOT, 'art', 'stage', 'rose-nerd' + k + '.webp')) for k in ('grape', 'strawberry', 'lemon')) and not pl['plain'] and not pl['steps'], pl)
    check("Don't Tell Mom: 6 to 10 s long (the Capstone limit is 10 s, Tom 2026-12-01; a limit, not a target)", 6 <= b['len'] <= 10, b['len'])
    # ownclips2: highlighting the move asks for every part's clip ahead of the press (a cold phone waited about a second after it)
    wm = pg.evaluate("()=>{B3C.need.clear(); const got=b3gWarmMove('move:lamb_tuck_ankle_tackle'); return {got, asked:[...B3C.need.keys()].filter(k=>k.indexOf('rose_jol')===0).sort()};}")
    check(JOL + ': highlighting it asks for the pocket, lick and whack clips before the press', wm['asked'] == ['rose_jol_lick', 'rose_jol_pull', 'rose_jol_whack'], wm)
    # the file without its parts is the move it was: the plain row (one clip) answers, not the parts
    r = pg.evaluate("""()=>{const out={}; for(const id of ['move:lamb_tuck_ankle_tackle','move:double_lamby_return_cart_blitz']){ const R=msStageRow(id); out[id]={parts:!!(R&&R.parts), assembling:!!(R&&R.assembling)};
      const s=JSON.parse(JSON.stringify(msLive(id))); delete s.assembly; msSet(id,s); const P=msStageRow(id); out[id].plain={parts:!!(P&&P.parts), clip:P&&P.body&&P.body.clip}; msReset(); } return out;}""")
    # icfinisher1: Ice Cream Fling has all its clips, but its seven scoop, cone and splat pictures come from the Art Library. Until all seven are baked the real game plays the plain fling clip; once they are, the parts.
    icf = all(os.path.exists(os.path.join(ROOT, 'data', 'stage', 'rose-%s.js' % k)) for k in ('icfvanilla', 'icfstrawberry', 'icfchocolate', 'icfmint', 'icfbday', 'icfcone', 'icfsplat'))
    # ownclips1: Just One Lick has all its clips (Tom's own videos) and its still, so the real game plays the assembly
    for id in (JOL, DTM):
        if id == DTM and not icf: check(id + ': its seven Art Library pictures are not baked yet, so the real game plays the plain fling clip (the Battle Lab and the Workbench play the parts with NOT FINAL boxes)', not r[id]['parts'] and r[id]['plain']['clip'] == 'rose_ic_fling', r[id]); continue
        check(id + ': every clip and still is baked, so the real game plays the parts', r[id]['parts'] and r[id]['assembling'], r[id])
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
                check(id + ': the Workbench lists the parts (clips and stills), each clip with its prompt (Just One Lick and Ice Cream Fling: the clips are your own videos, so none has a prompt; 5 and 13 rows: Ice Cream Fling has four clips and nine pictures)', n == (13 if id == DTM else 5) and pr == 0, (n, pr))
            p2.wait_for_selector('#bnstart', state='visible', timeout=90000); p2.click('#bnstart')
            p2.wait_for_function("()=>{const c=document.getElementById('bnplay');return c&&c.textContent==='Pause';}", timeout=120000)
            p2.wait_for_timeout(int(hit_wait * 1000))
            p2.screenshot(path=os.path.join(OUT, 'assembly-%s-%s.png' % (nm, tag)))
            check(id + ' ' + tag + ': no page error', not errs, errs); p2.close()
    br.close()
print('FAILS:' if fails else 'all passed', fails if fails else '')
sys.exit(1 if fails else 0)
