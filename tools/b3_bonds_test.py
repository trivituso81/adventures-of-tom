#!/usr/bin/env python3
"""Stage E screens of Battle spec v12.1 (build v12bonds, card c-v12bonds): the Bond ranks and the 135 titles of the 45 pairs, Tag Team and Super Tag Team in a Battle Lab fight, and the save.
The rules themselves (the 45 rows against the spec's words, the rank rules, every pair at every rank in both orders, the table's numbers and pip caps, no gauge gain from the combo,
Super Tag Team hitting every monster at the 70% share, the clip and Vibe object lookups with their stand-ins, and later the 45 riders and 45 auras) are checked in node by
tools/b3-check-v12h.js through `node tools/b3-sim.js check`.

Part A  titles at the five sizes of tools/m2_test.py (the folded Duo, an iPhone upright, an iPhone sideways, the folded Duo upright, a desktop): in a Lab fight the Tag Team and
        Super Tag Team rows read the pair's Bond title at Bond I, II and III (the star on the third); the three longest of the 135 titles fit the highlighted row, the
        list panel and the herald ribbon; nothing overflows the screen, no dash in any title.
Part B  a Lab fight with two monsters: at each Bond rank a Tag Team hits one monster for its table share and costs the gauge 50, a Super Tag Team hits both monsters, costs 100 and
        adds nothing to the gauge, the ribbon names the pair's title, the spend is 4 s, 7 s, 7 s and 10 s at Bond III, and it runs Set-Up, Strike, Set-Up at Bond III
        (a clip that is not made yet is covered by the partner's own Basic move). The Battle Lab list has a BOND RANK row that turns the rank I, II, III and is kept on the device.
Part C  a real story fight: the fight is handed every pair's Bond rank, a won fight counts one battle for every pair that fought it, the 4th battle together names the new Bond on the
        victory card (portrait and landscape), and a pair with Justin or Olivia starts at Bond II.
Part D  the save: the Bond record goes into a save and comes back; a save from before has one made once; a damaged record is put right and loading twice changes nothing.
Part E  (part b, v12bondsb) the 45 Tag Team riders on screen: in a Lab fight with Tom, Grace, Rose and Amy a Tag Team at Bond I leaves no Bond status, at Bond II and III a rider that puts a
        status on the monster shows it on the monster (the rules and the view), a rider's beats play out and the fight goes on without a page error; Rose's follow-up from Amy's pair
        (pair 22) is handed to the screen as a free Basic that hits once.
Part F  (part c, v12bonds) the 45 Super Tag Team auras on screen: in the same Lab fight a Super Tag Team at Bond I, II and III puts the pair's aura statuses on every family member
        (and the monsters' on the monsters), the aura beat plays, the screen's status list shows them, an aura that heals or shields leaves the family better off, and the fight goes
        on without a page error.
Run (repo root): python3 tools/b3_bonds_test.py     Env: OUT = folder for the screenshots (default tools/shots).
"""
import functools, http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('OUT', os.path.join(ROOT, 'tools', 'shots'))
os.makedirs(OUT, exist_ok=True)
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg)
        print('FAIL', msg)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def handle_error(self, *a):
        pass


srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

PAGE_SIZES = [('duo', 951, 648, '?duo=1'), ('phone', 393, 852, ''), ('land', 852, 393, ''), ('fold', 466, 657, ''), ('desk', 1280, 720, '')]


def real(errs):
    return [e for e in errs if 'AudioContext' not in e and 'autoplay' not in e.lower() and 'Failed to load resource' not in e]


START = """([id,seed])=>{ b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; const i=B3_LAB.findIndex(L=>L.id===id); b3Lab(i,{seed}); }"""
WAIT_DECK = "()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&!!B3.actor&&!!B3.F"


def lab_fight(br, w, h, q, fight_id, tag, speed=1):
    pg = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1).new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html' + q)
    pg.wait_for_function('()=>window.__LE&&window.__LE.b2Start&&window.__LE.b3Lab', timeout=120000)
    pg.evaluate("()=>{ try { localStorage.removeItem('aot-b3-bond'); localStorage.removeItem('aot-b3-ruckus'); } catch(e) {} }")
    pg.evaluate(START, [fight_id, 7])
    pg.wait_for_function(WAIT_DECK, timeout=60000)
    pg.evaluate("(s)=>{ B7.speed=s; }", speed)
    pg.wait_for_timeout(600)
    return pg, errs


READY = "()=>{ b3Set({ruckus:100}); const e=B3.deck.find(d=>d.ruckus==='full'); return !!(e&&e.P&&e.P.partner); }"
PLAY1 = "()=>{ for(const p of B3.F.party){ p.hp=p.maxHp; p.pep=Math.max(p.pep,5); } for(const f of B3.F.foes){ f.hp=f.maxHp=99999; } const p=b3Auto(B3.F,B3.actor); b3Commit(p.skill,p.target); }"


def to_partner(pg):
    """Play basics until the one up has a family member next on the turn bar (a Combo needs a partner)."""
    for _ in range(14):
        pg.wait_for_function(WAIT_DECK, timeout=90000)
        if pg.evaluate(READY):
            return True
        pg.evaluate(PLAY1)
        pg.wait_for_function("()=>battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=90000)
    return False


# The highlighted Combo row: set the rank (what the Lab's picker sets), the gauge, and highlight the spend; read the row and measure it.
SHOW = """([kind,rank,title])=>{ B3.F.cfg.bondRank=rank; B3.F.ruckus=100; b3Set({ruckus:100,move:'ruckus:'+kind});
  const e=B3.deck.find(d=>d.ruckus===kind); if(title){ e.name=title; b3RenderList(); }
  const nm=document.querySelector('#b3-list .pnl .row.hi .nm'),pnl=document.querySelector('#b3-list .pnl'),row=document.querySelector('#b3-list .pnl .row.hi');
  const r=nm&&nm.getBoundingClientRect(),pr=pnl&&pnl.getBoundingClientRect(),rr=row&&row.getBoundingClientRect();
  return {id:e&&e.id,name:e&&e.name,partner:e&&e.P&&e.P.partner&&e.P.partner.id,actor:B3.actor.id,text:nm?nm.innerText:'',
    fits:!!(nm&&rr&&r.right<=rr.right+1&&r.left>=rr.left-1&&nm.scrollWidth<=nm.clientWidth+1),inPanel:!!(pr&&rr&&rr.right<=pr.right+1&&rr.left>=pr.left-1),
    inScreen:!!(pr&&pr.right<=innerWidth+1&&pr.left>=-1&&pr.bottom<=innerHeight+1&&pr.top>=-1),lines:nm?Math.round(r.height/parseFloat(getComputedStyle(nm).lineHeight||18)):0}; }"""
RIBBON = """([text])=>{ coWord(text.toUpperCase()); }"""
RIBBON_READ = """()=>{ const b=document.querySelector('#b3-app .co.rib b,.co.rib b'); if(!b) return null; const r=b.getBoundingClientRect(),p=b.closest('.co').getBoundingClientRect();
  return {text:b.textContent,inScreen:r.left>=-1&&r.right<=innerWidth+1&&p.left>=-1&&p.right<=innerWidth+1&&p.top>=-1&&p.bottom<=innerHeight+1,w:Math.round(r.width),h:Math.round(p.height)}; }"""


def part_a(br):
    for name, w, h, q in PAGE_SIZES:
        if w >= 900: continue   # oldlist1: the wide sizes have the radial Double Team screen (its titles: tools/doubleteam_test.py D4 and D9), not the storybook list
        pg, errs = lab_fight(br, w, h, q, 'new1', 'a')
        t = f'titles {name}'
        check(to_partner(pg), f'{t}: a turn with a partner next came up')
        data = pg.evaluate("()=>({by:B3_BOND_BY_KEY,titles:B3_BONDS.flatMap(r=>r.titles)})")
        check(len(data['titles']) == 135 and not any(('—' in x or '–' in x) for x in data['titles']), f'{t}: 135 titles and no dash in any')
        longest = sorted(set(data['titles']), key=lambda x: -len(x))[:3]
        order = pg.evaluate("()=>B3_BOND_ORDER")
        for kind in ('double', 'full'):
            for rank in (1, 2, 3):
                v = pg.evaluate(SHOW, [kind, rank, None])
                key = '|'.join(sorted([v['actor'], v['partner']], key=order.index)) if v['partner'] else None
                want = data['by'][key]['titles'][rank - 1] if key else None
                check(v['partner'] and v['name'] == want, f'{t}: the {kind} row of {v["actor"]} with {v["partner"]} at Bond {rank} reads its Bond title {want}: {v["name"]}')
                check(want in v['text'], f'{t}: the highlighted row shows the title {want}: {v["text"]!r}')
                check(v['inPanel'] and v['inScreen'], f'{t}: the list panel and its row stay inside the screen: {v}')
                if rank == 3:
                    check('★' in v['name'], f'{t}: the Bond III title carries the star: {v["name"]}')
                if kind == 'full' and rank == 3 and name in ('duo', 'phone', 'fold'):
                    pg.screenshot(path=os.path.join(OUT, f'b3-bonds-title-{name}.png'))
        for ln in longest:
            v = pg.evaluate(SHOW, ['full', 3, ln])
            check(v['fits'] and v['inPanel'] and v['inScreen'] and v['lines'] <= 2, f'{t}: the long title {ln!r} fits its row and the panel (at most 2 lines): {v}')
            pg.evaluate(RIBBON, [ln + '!'])
            pg.wait_for_timeout(520)   # the ribbon springs in for about .36 s; measure it once it has settled
            r = pg.evaluate(RIBBON_READ)
            check(r is not None and r['inScreen'] and r['text'].upper() == (ln + '!').upper() and r['h'] <= 120, f'{t}: the herald ribbon shows {ln!r} (the ribbon draws capitals) and stays on the screen: {r}')
            if ln == longest[0] and name in ('duo', 'phone', 'fold'):
                pg.screenshot(path=os.path.join(OUT, f'b3-bonds-long-{name}.png'))
        check(not real(errs), f'{t}: page errors {real(errs)[:3]}')
        pg.context.close()


# Spend one combo for real: wrap the beat player to keep its beats, commit, give back what the rules did at once.
SPEND = """([kind,rank,gauge])=>{ B3.F.cfg.bondRank=rank; B3.F.ruckus=gauge; for(const f of B3.F.foes) { f.hp=f.maxHp=99999; } for(const p of B3.F.party) { p.hp=p.maxHp; p.pep=Math.max(p.pep,5); }
  b3ViewSync(); b3Render(); b3Set({ruckus:gauge,move:'ruckus:'+kind}); const e=B3.deck.find(d=>d.ruckus===kind); if(!e||!e.can.ok) return {err:'cannot: '+(e&&e.can.why)};
  const key=(e.opts&&e.opts[0])?e.opts[0].key:null,hp0=B3.F.foes.map(f=>f.hp),actor=B3.actor.id,partner=e.P.partner&&e.P.partner.id,o=window.b3Play; let beats=null; window.b3Play=function(b,cb){ beats=b; window.b3Play=o; return o.apply(this,arguments); };
  const ok=b3Commit('ruckus:'+kind,key); window.b3Play=o; const F=B3.F;
  const sp=beats&&beats.find(x=>x.t==='ruckusSpend'),gains=(beats||[]).filter(x=>x.t==='ruckus'&&x.n>0&&x.why!=='rider'&&x.why!=='aura').length,rider=(beats||[]).filter(x=>x.t==='ruckus'&&x.n>0&&x.why==='rider').length;
  return {ok,key,actor,partner,hp:F.foes.map((f,i)=>hp0[i]-f.hp),gauge:F.ruckus,gains,rider,name:sp&&sp.name,secs:sp&&sp.secs,rank:sp&&sp.rank,seq:sp&&sp.seq?sp.seq.map(s=>[s.beat,s.unit,s.stand,s.asked]):null,hits:(beats||[]).filter(x=>x.t==='hit').map(x=>x.tgt)}; }"""
RIB = "()=>{ const b=document.querySelector('.co.rib b'); return b?b.textContent:null; }"


def part_b(br):
    t = 'lab fight'
    pg = br.new_context(viewport={'width': 393, 'height': 852}).new_page()
    pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    pg.wait_for_function('()=>window.__LE&&window.__LE.b2Start&&window.__LE.b3Lab', timeout=120000)
    lst = pg.evaluate("""()=>{ try { localStorage.removeItem('aot-b3-bond'); } catch(e) {} splash.active=true; document.getElementById('splash').hidden=false; splashSetMode('lab'); const r=splash.list.find(x=>x.bond); const out=[r&&r.name]; for(let i=0;i<3;i++) { splash.list.find(x=>x.bond).act(); out.push(splash.list.find(x=>x.bond).name+'|'+localStorage.getItem('aot-b3-bond')); } return out; }""")
    check(lst == ['BOND RANK: III', 'BOND RANK: I|1', 'BOND RANK: II|2', 'BOND RANK: III|3'], f'{t}: the Battle Lab list has a BOND RANK row that turns III, I, II, III and keeps it: {lst}')
    pg.context.close()
    pg, errs = lab_fight(br, 393, 852, '', 'new1', 'b', speed=2)
    check(pg.evaluate("()=>B3.F.cfg.bondRank")==3, f'{t}: a Lab fight starts at Bond III (the picker\'s start)')
    by = pg.evaluate("()=>B3_BOND_BY_KEY")
    order = pg.evaluate("()=>B3_BOND_ORDER")
    secs = {'double': [4, 4, 4], 'full': [7, 7, 10]}
    for kind, gauge in (('double', 50), ('full', 100)):
        for rank in (1, 2, 3):
            tag = f'{t}: {kind} at Bond {rank}'
            check(to_partner(pg), f'{tag}: a turn with a partner next came up')
            v = pg.evaluate(SPEND, [kind, rank, gauge])
            if v.get('err'):
                check(False, f'{tag}: {v["err"]}')
                continue
            key = '|'.join(sorted([v['actor'], v['partner']], key=order.index))
            want = by[key]['titles'][rank - 1]
            check(v['ok'] and v['name'] == want and v['rank'] == rank, f'{tag}: the spend names the pair\'s Bond title {want}: {v["name"]}')
            check(v['secs'] == secs[kind][rank - 1], f'{tag}: it is meant to run {secs[kind][rank - 1]} seconds: {v["secs"]}')
            check(v['gauge'] == 10 * v['rider'] and v['gains'] == 0, f'{tag}: it cost the whole {gauge}% and the combo itself added nothing (only a rider\'s own 10% may, pairs 2 and 10): gauge {v["gauge"]}, gains {v["gains"]}, rider gains {v["rider"]}')
            if kind == 'double':
                check(sum(1 for x in v['hp'] if x > 0) == 1 and len(set(v['hits'])) == 1, f'{tag}: a Tag Team hits one monster: {v["hp"]} {v["hits"]}')
                check(len(v['seq']) == (3 if rank >= 3 else 2), f'{tag}: {len(v["seq"])} clip beats: {v["seq"]}')
            else:
                check(all(x > 0 for x in v['hp']), f'{tag}: a Super Tag Team hits every monster (N2): {v["hp"]}')
                check(len(v['seq']) == (3 if rank >= 3 else 2) and all(s[2] for s in v['seq']), f'{tag}: Set-Up, Strike{", Set-Up" if rank >= 3 else ""}, each covered by a stand-in: {v["seq"]}')
                if rank >= 3:
                    check(v['seq'][0][1] == v['seq'][2][1] and v['seq'][0][1] != v['seq'][1][1], f'{tag}: the Set-Up partner opens and closes: {v["seq"]}')
                check(all(re_ok(s[3]) for s in v['seq']), f'{tag}: each beat asks for <hero>_combo_<beat>: {v["seq"]}')
            seen = []
            for _ in range(40):
                r_ = pg.evaluate(RIB)
                if r_ and r_ not in seen:
                    seen.append(r_)
                if want.upper() + '!' in [x.upper() for x in seen]:
                    break
                pg.wait_for_timeout(100)
            check(want.upper() + '!' in [x.upper() for x in seen], f'{tag}: the ribbon on screen reads {want}!: {seen}')
            if kind == 'full' and rank == 3:
                pg.screenshot(path=os.path.join(OUT, 'b3-bonds-fire.png'))
            # let the beats play out so the next turn can come
            pg.wait_for_function("()=>battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=90000)
    check(not real(errs), f'{t}: page errors {real(errs)[:3]}')
    pg.context.close()


def re_ok(s):
    import re
    return bool(re.match(r'^[a-z]+_combo_(setup|strike|ext)$', s or ''))


FIGHT = """([reach,land,pre])=>{ B7.speed=2; splash.active=false; document.getElementById('splash').hidden=true; if(land) toggleLayout();
  localStorage.setItem('aot-b3-story','chapter'); resetStory('full',reach); b3sFresh(); B3S.reach=reach; currentMap=worlds.hollow; for(const p of ALL_MEMBERS()) p.hp=p.maxHp;
  for(const x of Object.values(worlds)) if(x.fallen&&x.fallen.length) x.npcs.push(...x.fallen.splice(0));
  for(const k of Object.keys(pre||{})) { B3S.bond.first[k]=1; B3S.bond.n[k]=pre[k]; }
  window.__m=findMonster('mudling'); MONSTERS.mudling.drop=null; playScene([{battle:'mudling'}]); }"""


def story_fight(br, land, pre, tag):
    pg = br.new_page(viewport={'width': 390, 'height': 844})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    pg.wait_for_function('()=>window.__LE&&window.__LE.b3sMode', timeout=180000)
    pg.wait_for_timeout(1500)
    pg.evaluate(FIGHT, [7, land, pre])
    pg.wait_for_function('()=>battle.v3&&B3.active&&B3.F', timeout=30000)
    pg.wait_for_timeout(2500)
    start = pg.evaluate("()=>({party:B3.F.party.map(p=>p.id),bonds:B3.F.cfg.bonds,seen:JSON.parse(JSON.stringify(B3S.bond))})")
    pg.evaluate("()=>{ for(const f of B3.F.foes) f.hp=1; B3.cfg.auto=true; if(B3.ui==='deck'&&B3.actor){ const p=b3Auto(B3.F,B3.actor); b3Commit(p.skill,p.target); } }")
    shown = False
    for _ in range(120):
        if pg.evaluate("()=>!document.getElementById('b7-card').hidden"):
            shown = True
            break
        if pg.evaluate("()=>B3.ui==='done'"):
            pg.evaluate('()=>b3Pick(0)')
        pg.wait_for_timeout(1000)
    check(shown, f'{tag}: the victory card came up')
    out = None
    if shown:
        pg.wait_for_timeout(6000)
        out = pg.evaluate("""()=>{ const c=document.getElementById('b7-card'),bench=[...c.querySelectorAll('.b7-learn.bench')];
          const shown=bench.filter(b=>!b.hidden&&getComputedStyle(b).display!=='none').map(b=>b.textContent);
          const box=c.querySelector('.b7-cbox'); const r=box.getBoundingClientRect();
          return {shown,scroll:box.scrollHeight>box.clientHeight+2,inside:r.left>=-1&&r.top>=-1&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1,bond:JSON.parse(JSON.stringify(B3S.bond))}; }""")
        out['start'] = start
        pg.screenshot(path=os.path.join(OUT, f'b3-bonds-card-{tag}.png'))
    pg.evaluate('()=>b7CloseCard(true)')
    pg.wait_for_timeout(1500)
    pg.close()
    check(not real(errs), f'{tag}: page errors {real(errs)[:3]}')
    return out


def part_c(br):
    # a first fight together: every pair of the party is born, Bond I (Bond II for Justin and Olivia), and wins count one battle each
    o = story_fight(br, False, None, 'first')
    if o is not None:
        ids = o['start']['party']
        pairs = [a + '|' + b for i, a in enumerate(ids) for b in ids[i + 1:]]
        later = lambda k: bool(set(k.split('|')) & {'justin', 'olivia'})
        check(len(ids) >= 3 and len(o['start']['bonds']) == len(pairs), f'the fight is handed a Bond rank for every pair of the party ({len(pairs)}): {o["start"]["bonds"]}')
        check(all(v == (2 if later(k) else 1) for k, v in o['start']['bonds'].items()), f'every pair starts at Bond I at chapter 7, and Bond II when Justin or Olivia is in it: {o["start"]["bonds"]}')
        check(all(o['bond']['n'].get(k) == 1 for k in o['bond']['n']) and len(o['bond']['n']) == len(pairs), f'a win counts 1 battle together for every pair that fought it: {o["bond"]["n"]}')
        check(not any('Bond up' in s for s in o['shown']), f'no Bond line on the card of a win that raised nothing: {o["shown"]}')
    # the 4th battle together: Bond II named on the card, in portrait and in landscape
    for land, tag in ((False, 'portrait'), (True, 'landscape')):
        o = story_fight(br, land, {'tom|grace': 3}, 'fourth-' + tag)
        if o is None:
            continue
        lines = [s for s in o['shown'] if 'Bond up:' in s]
        check(o['bond']['n']['tom|grace'] == 4, f'{tag}: Tom and Grace have won 4 battles together: {o["bond"]["n"]}')
        check(any('Charged Tata-Niece Alley-Oop (Bond II).' in s for s in lines), f'{tag}: the card says Bond up: Charged Tata-Niece Alley-Oop (Bond II).: {o["shown"]}')
        check(not o['scroll'] and o['inside'], f'{tag}: the card fits on the screen with the Bond line: scroll {o["scroll"]} inside {o["inside"]}')
        check(not any('—' in s or '–' in s for s in o['shown']), f'{tag}: no dash on the card')
    # a pair with Justin or Olivia is Bond II at once; ranks never fall
    pg = br.new_page(viewport={'width': 390, 'height': 844})
    pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    pg.wait_for_function('()=>window.__LE&&window.__LE.b3sMode', timeout=180000)
    r = pg.evaluate("""()=>{ const S=b3BondNew(); const f=(a,b,c,m)=>b3BondRankOf(b3BondRow(a,b),S,c,m); const out={justin:f('tom','justin',3,false),olivia:f('grace','olivia',3,false),plain:f('tom','grace',3,false)};
      for(let i=0;i<5;i++) b3BondWin(S,['tom','grace'],3,{}); out.after=f('tom','grace',3,false); out.later=f('tom','grace',20,false); out.mastered=f('tom','grace',20,true); return out; }""")
    check(r['justin'] == 2 and r['olivia'] == 2 and r['plain'] == 1 and r['after'] == 2 and r['later'] == 2 and r['mastered'] == 3, f'ranks: Justin and Olivia pairs start at Bond II, others at Bond I, Bond II after 4 battles, Bond III only from chapter 12 with a mastered Vibe each: {r}')
    pg.close()


def part_d(br):
    pg = br.new_context(viewport={'width': 393, 'height': 852}).new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    pg.wait_for_function('()=>window.__LE&&window.__LE.b2Start', timeout=60000)
    E = pg.evaluate
    r = E("""()=>{ STORY.mode='full'; resetStory('full',5); b3sFresh(); B3S.reach=5; const B=B3S.bond; B.first['tom|grace']=2; B.n['tom|grace']=4; B.first['grace|rose']=3; B.n['grace|rose']=1;
      const out={}; saveGame('8',true); const s=readSave('8'); out.saved=JSON.stringify(s.b3.bond);
      B3S.bond=b3BondNew(); const ok=loadGame('8'); out.ok=ok; out.back=JSON.stringify(B3S.bond);
      // a save from before: no record at all, in chapter 5 with the family of the new game
      const old=JSON.parse(JSON.stringify(readSave('8'))); delete old.b3.bond; SAVE_CACHE['8']=JSON.stringify(old); localStorage.setItem(SAVE_PREFIX+'8',SAVE_CACHE['8']); B3S.bond=b3BondNew(); loadGame('8');
      out.seeded=JSON.stringify(B3S.bond); out.seedFirst=Object.keys(B3S.bond.first).length; out.seedN=Object.values(B3S.bond.n);
      const a=JSON.stringify(B3S.bond); b3sBondSeed(); loadGame('8'); out.twice=JSON.stringify(B3S.bond)===a;
      // a damaged record: a pair that does not exist, a chapter that is not one, a count that is not a number
      const bad=JSON.parse(JSON.stringify(readSave('8'))); bad.b3.bond={v:3,seeded:1,first:{'tom|grace':2,'nope|x':3,'tom|rose':'x'},n:{'tom|grace':'6','tom|rose':-4,'zz|yy':9}}; SAVE_CACHE['8']=JSON.stringify(bad); localStorage.setItem(SAVE_PREFIX+'8',SAVE_CACHE['8']);
      B3S.bond=b3BondNew(); loadGame('8'); out.bad=JSON.stringify(B3S.bond); const b1=JSON.stringify(B3S.bond); loadGame('8'); out.badTwice=JSON.stringify(B3S.bond)===b1;
      delete SAVE_CACHE['8']; localStorage.removeItem(SAVE_PREFIX+'8'); return out; }""")
    check(r['ok'] and json.loads(r['saved']) == json.loads(r['back']) and json.loads(r['back'])['n'] == {'tom|grace': 4, 'grace|rose': 1}, f'save: the Bond record goes into a save and comes back as it was: {r["saved"]} {r["back"]}')
    seeded = json.loads(r['seeded'])
    check(seeded['seeded'] == 1 and r['seedFirst'] > 0 and all(n == 4 for n in r['seedN']) and all(c == 1 for c in seeded['first'].values()), f'save: a save from before gets a record made once from chapter 5 (every pair first fought in chapter 1, 4 battles together): {r["seeded"][:200]}')
    check(r['twice'], 'save: loading again changes nothing the second time')
    bad = json.loads(r['bad'])
    check(bad['first'] == {'tom|grace': 2} and bad['n'] == {'tom|grace': 6} and bad['v'] == 1 and r['badTwice'], f'save: a damaged record is put right (a pair that is not one, a chapter that is not one, a count that is not a number) and loading again changes nothing: {r["bad"]}')
    check(not real(errs), f'save: page errors {real(errs)[:3]}')
    pg.context.close()


# Part E (v12bondsb): the riders on screen. A spend that keeps what the rider left behind: the statuses on every unit, the gauge, the door of a granted action.
RSPEND = """([rank,gauge])=>{ B3.F.cfg.bondRank=rank; B3.F.ruckus=gauge; for(const f of B3.F.foes) { f.hp=f.maxHp=99999; f.st={}; } for(const p of B3.F.party) { p.hp=p.maxHp; p.pep=Math.max(p.pep,5); for(const id of Object.keys(p.st)) if(id.startsWith('bd_')) delete p.st[id]; }
  const rose0=B3.F.party.find(u=>u.id==='rose'),granted0=rose0?rose0.granted:0;
  b3ViewSync(); b3Render(); b3Set({ruckus:gauge,move:'ruckus:double'}); const e=B3.deck.find(d=>d.ruckus==='double'); if(!e||!e.can.ok) return {err:'cannot: '+(e&&e.can.why)};
  const key=(e.opts&&e.opts[0])?e.opts[0].key:null,actor=B3.actor.id,partner=e.P.partner&&e.P.partner.id,o=window.b3Play; let beats=null; window.b3Play=function(b,cb){ beats=b; window.b3Play=o; return o.apply(this,arguments); };
  const ok=b3Commit('ruckus:double',key); window.b3Play=o; const F=B3.F,row=B3_BOND_BY_KEY[[actor,partner].sort((x,y)=>B3_BOND_ORDER.indexOf(x)-B3_BOND_ORDER.indexOf(y)).join('|')];
  const tgt=(beats||[]).filter(x=>x.t==='hit').map(x=>x.tgt)[0];
  return {ok,actor,partner,no:row.no,rank,tgt,fx:(B3_BOND_FX[row.no]||{}).rider||null,gauge:F.ruckus,beatTypes:(beats||[]).map(x=>x.t),
    foeSt:F.foes.map(f=>[f.key,Object.keys(f.st)]),partySt:F.party.map(u=>[u.key,Object.keys(u.st)]),
    grant:F.grant?{key:F.grant.key,id:b3Unit(F,F.grant.key).id,hits:F.grant.hits,basic:F.grant.basic,free:F.grant.free}:null,
    riderGain:(beats||[]).filter(x=>x.t==='ruckus'&&x.n>0&&x.why==='rider').length,granted0,per:B3_RULES.grantedPerRound}; }"""
AFTER = """()=>({view:Object.fromEntries(B3.F.foes.map(f=>[f.key,(B3.view.u[f.key]||{}).st||[]])),actor:B3.actor&&B3.actor.id,granted:!!(B3.F.grant),ui:B3.ui,
  deck:(B3.deck||[]).filter(d=>!d.ruckus).map(d=>d.id)})"""
BASIC_HITS = """()=>{ const F=B3.F,G=F.grant,u=B3.actor; if(!G||!u) return {err:'no grant'}; const p=b3Auto(F,u); const o=window.b3Play; let beats=null; window.b3Play=function(b,cb){ beats=b; window.b3Play=o; return o.apply(this,arguments); };
  const ok=b3Commit(p.skill,p.target); window.b3Play=o; return {ok,skill:p.skill,hits:(beats||[]).filter(x=>x.t==='hit'&&x.src===u.key).length,grantAfter:!!F.grant}; }"""


def part_e(br):
    t = 'riders'
    pg, errs = lab_fight(br, 393, 852, '', 'new28', 'e', speed=3)
    order = pg.evaluate("()=>B3_BOND_ORDER")
    seen = {'status': 0, 'status3': 0, 'rank1': 0, 'gain': 0, 'grant': 0}
    pairs = set()
    for turn in range(40):
        if seen['status'] >= 3 and seen['status3'] >= 1 and seen['rank1'] >= 1 and seen['grant'] >= 1 and seen['gain'] >= 1:
            break
        check(to_partner(pg), f'{t}: a turn with a partner next came up (turn {turn})')
        rank = (1, 2, 3)[turn % 3]
        v = pg.evaluate(RSPEND, [rank, 50])
        if v.get('err'):
            check(False, f'{t}: Tag Team at Bond {rank}: {v["err"]}')
            break
        pairs.add(v['no'])
        tag = f'{t}: pair {v["no"]} ({v["actor"]} and {v["partner"]}) at Bond {rank}'
        mine = [x for st in v['foeSt'] + v['partySt'] for x in st[1] if x.startswith('bd_')]
        if rank == 1:
            seen['rank1'] += 1
            check(not mine, f'{tag}: Bond I has no rider, so no Bond status is left on anyone: {mine}')
        else:
            ids = [e['id'] for e in ((v['fx'] or {}).get('effects') or []) if e.get('op') == 'status' and e.get('to') == 'target' and e['id'].startswith('bd_')]
            if ids:
                seen['status'] += 1
                if rank == 3:
                    seen['status3'] += 1
                on = dict(v['foeSt']).get(v['tgt'], [])
                check(all(i in on for i in ids), f'{tag}: the rider put {ids} on the monster it hit ({v["tgt"]}): {on}')
            if any(e.get('op') == 'ruckus' for e in ((v['fx'] or {}).get('effects') or [])):
                seen['gain'] += 1
                check(v['riderGain'] == 1 and v['gauge'] == 10, f'{tag}: the rider builds 10% of the gauge after the spend took 50: gauge {v["gauge"]}, gains {v["riderGain"]}')
            if v['no'] == 22:
                seen['grant'] += 1
                g = v['grant']
                if v['granted0'] >= v['per']:
                    # one granted action for each unit in a round (spec 2.2): Rose had hers already, so the door stays shut
                    seen['grant'] -= 1
                    check(not g, f'{tag}: Rose was already granted this round, so no second free Basic: {g}')
                else:
                    check(bool(g) and g['id'] == 'rose' and g['basic'] and g['free'] and g['hits'] == 1, f'{tag}: Rose is handed a free Basic that hits once: {g}')
        pg.wait_for_function("()=>battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=90000)
        a = pg.evaluate(AFTER)
        if rank >= 2 and v['no'] == 22 and v['grant']:
            check(a['granted'] and a['actor'] == 'rose', f'{tag}: the screen gives the turn to Rose: {a["actor"]} (grant {a["granted"]})')
            r = pg.evaluate(BASIC_HITS)
            check(r.get('ok') and r['hits'] == 1 and not r['grantAfter'], f'{tag}: the follow-up is one hit and the door closes: {r}')
            pg.wait_for_function("()=>battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=90000)
        if rank >= 2:
            ids = [e['id'] for e in ((v['fx'] or {}).get('effects') or []) if e.get('op') == 'status' and e.get('to') == 'target' and e['id'].startswith('bd_')]
            if ids:
                got = dict(v['foeSt']).get(v['tgt'], [])
                shown = a['view'].get(v['tgt'], [])
                # a status that ran out in the turns the player played since is not an error; only ones still on the unit must be in the view
                again = pg.evaluate("(k)=>Object.keys(B3.F.foes.find(f=>f.key===k).st)", v['tgt'])
                check(all(i in shown for i in ids if i in again), f'{tag}: the screen shows what the rider left on the monster: {shown}')
        if rank == 3 and v['no'] == 1:
            pg.screenshot(path=os.path.join(OUT, 'b3-bonds-rider.png'))
    check(seen['status'] >= 3 and seen['status3'] >= 1, f'{t}: saw riders that put a status on the monster at Bond II ({seen["status"]}) and III ({seen["status3"]}) among pairs {sorted(pairs)}')
    check(seen['rank1'] >= 1 and seen['gain'] >= 1, f'{t}: saw Bond I ({seen["rank1"]}) and a rider that builds the gauge ({seen["gain"]})')
    check(seen['grant'] >= 1, f'{t}: saw pair 22 hand Rose her follow-up ({seen["grant"]}); pairs seen {sorted(pairs)}')
    check(not real(errs), f'{t}: page errors {real(errs)[:3]}')
    pg.context.close()


# Part F (v12bonds): the auras on screen.
FSPEND = """([rank,gauge])=>{ B3.F.cfg.bondRank=rank; B3.F.ruckus=gauge; for(const f of B3.F.foes) { f.hp=f.maxHp=99999; f.st={}; } for(const p of B3.F.party) { p.hp=Math.round(p.maxHp*.6); p.pep=Math.max(p.pep,5); }
  const hp0=B3.F.party.map(p=>p.hp),sh0=B3.F.party.map(p=>b3ShieldTotal(p));
  b3ViewSync(); b3Render(); b3Set({ruckus:gauge,move:'ruckus:full'}); const e=B3.deck.find(d=>d.ruckus==='full'); if(!e||!e.can.ok) return {err:'cannot: '+(e&&e.can.why)};
  const actor=B3.actor.id,partner=e.P.partner&&e.P.partner.id,o=window.b3Play; let beats=null; window.b3Play=function(b,cb){ beats=b; window.b3Play=o; return o.apply(this,arguments); };
  const ok=b3Commit('ruckus:full',null); window.b3Play=o; const F=B3.F,row=B3_BOND_BY_KEY[[actor,partner].sort((x,y)=>B3_BOND_ORDER.indexOf(x)-B3_BOND_ORDER.indexOf(y)).join('|')];
  const A=(B3_BOND_FX[row.no]||{}).aura||null,L=A?(rank>=3?A.st3:A.st):[];
  const C=A?((rank>=3&&A.cast3)?A.cast3:A.cast)||[]:[];
  return {ok,actor,partner,no:row.no,rank,aura:L.map(e=>({id:e.id,to:e.to})),castFoe:C.filter(e=>e.op==='status'&&e.to==='foes').map(e=>e.id),
    foeSt:F.foes.map(f=>[f.key,Object.keys(f.st)]),partySt:F.party.map(u=>[u.key,Object.keys(u.st)]),beatTypes:(beats||[]).map(x=>x.t),auraBeat:(beats||[]).filter(x=>x.t==='aura').length,
    better:F.party.map((u,i)=>[u.id,u.hp-hp0[i],b3ShieldTotal(u)-sh0[i]])}; }"""
VIEWST = """()=>({party:Object.fromEntries(B3.F.party.map(u=>[u.key,(B3.view.u[u.key]||{}).st||[]])),foes:Object.fromEntries(B3.F.foes.map(f=>[f.key,(B3.view.u[f.key]||{}).st||[]]))})"""


def part_f(br):
    t = 'auras'
    pg, errs = lab_fight(br, 393, 852, '', 'new28', 'f', speed=3)
    pairs, three, shot = set(), 0, False
    for turn in range(45):
        if len(pairs) >= 6 and three >= 2:
            break
        check(to_partner(pg), f'{t}: a turn with a partner next came up (turn {turn})')
        rank = (1, 2, 3)[turn % 3]
        v = pg.evaluate(FSPEND, [rank, 100])
        if v.get('err'):
            check(False, f'{t}: Super Tag Team at Bond {rank}: {v["err"]}')
            break
        pairs.add(v['no'])
        three += 1 if rank == 3 else 0
        tag = f'{t}: pair {v["no"]} ({v["actor"]} and {v["partner"]}) at Bond {rank}'
        ally = [e['id'] for e in v['aura'] if e['to'] == 'allies']
        foe = [e['id'] for e in v['aura'] if e['to'] in ('foes', 'backFoes')]
        check(bool(v['aura']) and all(i.startswith(f'au{v["no"]}{"c" if rank >= 3 else "a"}') for e in v['aura'] for i in [e['id']]), f'{tag}: the aura is the pair\'s own {"Bond III" if rank >= 3 else "Bond I and II"} set: {v["aura"]}')
        check(all(i in st for _, st in v['partySt'] for i in ally), f'{tag}: every family member wears the aura {ally}: {v["partySt"]}')
        check(all(i in st for _, st in v['foeSt'] for i in foe) or v['no'] == 41, f'{tag}: every monster wears the aura {foe}: {v["foeSt"]}')
        check(all(i in st for _, st in v['foeSt'] for i in v['castFoe']), f'{tag}: every monster wears what the spend cast on it {v["castFoe"]}: {v["foeSt"]}')
        check(v['auraBeat'] == 1 and 'ruckusSpend' in v['beatTypes'], f'{tag}: the spend plays its beat and then the aura\'s ({v["auraBeat"]})')
        if v['no'] in (3, 11, 18, 21, 22, 25, 30, 44):
            check(any(h > 0 or s > 0 for _, h, s in v['better']), f'{tag}: a heal or a shield came with it: {v["better"]}')
        pg.wait_for_function("()=>battle.state==='command'&&(B3.actor||B3.ui==='done')", timeout=90000)
        a = pg.evaluate(VIEWST)
        for k, st in v['partySt']:
            now = pg.evaluate("(k)=>Object.keys(B3.F.party.find(u=>u.key===k).st)", k)
            check(all(i in a['party'][k] for i in ally if i in now), f'{tag}: the screen\'s status list for {k} shows the aura: {a["party"][k]}')
        if rank == 3 and not shot and ally:
            # the fight screen's family cards draw no status icons (Details is off since deckfit2): a member's aura is read on the All details sheet a tap opens
            shot = True
            key = pg.evaluate("()=>B3.F.party.find(u=>u!==B3.actor).key")
            pg.click(f'#b3-cards .pc[data-key="{key}"]')
            pg.wait_for_function("()=>!$('b3-sheet').hidden", timeout=5000)
            sheet = pg.evaluate("()=>$('b3-sheet').innerText")
            name = pg.evaluate("(id)=>B3_STATUS[id].name", ally[0])
            check(name in sheet and 'rounds left' in sheet, f'{tag}: tapping a member opens her details with the aura "{name}" and its rounds left: {sheet!r}')
            pg.wait_for_timeout(600)   # the sheet fades in
            pg.screenshot(path=os.path.join(OUT, 'b3-bonds-aura.png'))
            pg.click('#b3-sheet [data-close]')
    check(len(pairs) >= 6 and three >= 2, f'{t}: saw {len(pairs)} pairs {sorted(pairs)} and {three} spends at Bond III')
    check(not real(errs), f'{t}: page errors {real(errs)[:3]}')
    pg.context.close()


with sync_playwright() as p:
    br = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    part_a(br)
    part_b(br)
    part_c(br)
    part_d(br)
    part_e(br)
    part_f(br)
    br.close()

if fails:
    print(f'\n{len(fails)} failed')
    sys.exit(1)
print('b3_bonds_test: all passed (screens in %s/b3-bonds-*.png)' % OUT)
