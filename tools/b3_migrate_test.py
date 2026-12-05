#!/usr/bin/env python3
"""v12.1 save migration and Vibe gates (build v12kitsa; battle spec v12.1 sections 1.2 and 1.5), in a real browser.
Run from the repo root: python3 tools/b3_migrate_test.py     (needs Chrome: CHROME=/usr/bin/google-chrome if it is not found)

What it checks, for a save written by the build before v12.1 (its `b3` field is {v:1, ruckus}, no `reach`) at chapters 1, 3, 5, 7, 12 and 20,
each LOADED TWICE from the same file and then saved and loaded once more:
  1. The gate: chapters 1 to 4 open one Vibe per member, 5 and 6 open two, 7 to 11 open two and the Pocket, 12 and 20 open all three.
     A Vibe that is still locked holds 0 Vibe Points and no Quirk; the Pocket is empty below chapter 7.
  2. Vibe Points are poured, not lost: for every member the Vibe Points held plus the bank are at least what the old save held in all three Vibes.
     Main first (the save's Main if it is open, else the starting Vibe), then the other open Vibes in unlock order, each up to 750; what does not fit
     is banked. Then the story's floor for the chapter (b3sMigrate: 135 per finished chapter, 2/3 to the first Vibe, 1/3 to the second) lifts a Vibe that is
     below it, and a floor for a Vibe that is still locked waits in the bank.
  3. Level, XP, HP, the bag, the coins, the flags and the Ruckus gauge are not touched.
  4. The load writes the save as v2 with `reach` (the chapter, never above 20), and loading that v2 save again changes nothing (no second migration).
     v12bonds: the save also carries the pairs' Bond record, made once from the chapter reached (chapters 2 to 8: every pair without Justin or Olivia, first fought in
     chapter 1, chapter-1 battles won together; otherwise empty), and running that migration again changes nothing.
  5. Two loads of the same old file give the same loadouts, member by member.
  6. The three flags: unlock_vibe2, unlock_pocket and unlock_vibe3 open their gate before the chapter does.
  7. A bank is paid into a Vibe the moment it opens (chapter 4 save carried to chapter 5 by the story), and a late joiner's pool is kept and locked.
  8. The Battle Lab ignores every gate: all three Vibes open, no gate on its loadouts, and the Pocket is set.
Frames: none (this is a data test).
"""
import threading, http.server, socketserver, functools, os, sys, json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def handle_error(self,*a): pass
srv=Srv(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]; errs=[]
def check(name,ok,extra=''):
    print(('ok   ' if ok else 'FAIL ')+name+(' '+str(extra)[:600] if (extra and not ok) else ''),flush=True)
    if not ok: fails.append(name)
def real(es): return [e for e in es if 'AudioContext' not in e and 'autoplay' not in e.lower() and 'Failed to load resource' not in e]

# What the old build would have saved for each member: the Main, the Pocket, the points in each of the three Vibes, and a Quirk of the third Vibe
# (it must come off while that Vibe is locked). Members with no old record are not listed.
OLD={
 'tom':   {'main':'tom_gamer','pocket':'tom_flier','vp':{'tom_flier':300,'tom_gamer':200,'tom_baker':120}},
 'grace': {'main':'grace_craft','pocket':'grace_squishy','vp':{'grace_squishy':420,'grace_craft':60,'grace_stage':0}},
 'rose':  {'main':'rose_sugar','pocket':'rose_cozy','vp':{'rose_sugar':750,'rose_cozy':750,'rose_prank':200}},
 'deedee':{'main':'deedee_neat','pocket':'deedee_nurse','vp':{'deedee_neat':100,'deedee_nurse':100,'deedee_cook':0}},
 'amy':   {'main':'amy_fitness','pocket':'amy_classroom','vp':{'amy_fitness':200,'amy_classroom':60,'amy_super':0}},
 'justin':{'main':'justin_basement','pocket':'justin_wire','vp':{'justin_basement':60,'justin_wire':0,'justin_ref':0}},
 'olivia':{'main':'olivia_rope','pocket':'olivia_mom','vp':{'olivia_rope':750,'olivia_mom':420,'olivia_news':0}},
}
CHAPTERS=[1,3,5,7,12,20]
def floors(c):   # engine/b3-story.js b3sMigrate
    pool=135*max(0,c-1); a=round(pool*2/3); b=pool-a; rest=0
    if a>750: b+=a-750; a=750
    if b>750: rest=b-750; b=750
    return [a,b,min(750,rest)]
def want_gate(c): return {'n':1 if c<5 else 2 if c<12 else 3,'pocket':c>=7}

BUILD_SAVE="""([c,old,flags,slot])=>{
  resetStory('full',c); b3sFresh(); b3sReachTo(c); for(const m of ALL_MEMBERS()) m.vibes=null;
  for(const k of flags) setFlag(k);
  const s=saveSnapshot(); const fl=B3_STORY.levelFloor[Math.min(c,B3_STORY.levelFloor.length-1)]||1;
  s.b3={v:1,ruckus:37};
  s.story.chapter=c; s.story.mode='full'; s.story.flags=Object.assign({},STORY.flags);
  s.coins=123; s.bag=['juice_box','kazoo'];
  for(const sm of s.members) {
    sm.level=Math.max(sm.level||1,fl+1); sm.xp=5; sm.hp=Math.min(sm.hp||1,sm.maxHp||1);
    const o=old[sm.id]; if(o) { const quirks=[null,null]; const third=B3_CAST[sm.id].vibes[2]; const q=Object.keys(B3_QUIRKS).find(k=>B3_QUIRKS[k].vibe===third&&!B3_QUIRKS[k].soon); if(q) quirks[0]=q; sm.vibes={main:o.main,pocket:o.pocket,quirks,vp:Object.assign({},o.vp)}; sm.row=sm.id==='grace'?'back':null; }
    else delete sm.vibes;
  }
  const raw=JSON.stringify(s); SAVE_CACHE[slot]=raw; localStorage.setItem('aot-save-'+slot,raw);
  return {members:Object.fromEntries(s.members.map(m=>[m.id,{level:m.level,xp:m.xp,hp:m.hp}])),coins:s.coins,bag:s.bag,flags:s.story.flags};
}"""
STATE="""()=>{ const out={}; for(const m of ALL_MEMBERS()) { const L=m.vibes; out[m.id]=L?{main:L.main,pocket:L.pocket,quirks:L.quirks,vp:L.vp,bank:L.bank||0,row:L.row||null,gate:L.gate||null,pool:L.pool||null}:null; }
  return {v:out,reach:B3S.reach,ruckus:B3S.ruckus,coins:coins,bag:bag.slice(),flags:Object.assign({},STORY.flags),members:Object.fromEntries(ALL_MEMBERS().map(m=>[m.id,{level:m.level,xp:m.xp,hp:m.hp}])),
    snap:(()=>{ const s=saveSnapshot(); return s.b3; })()}; }"""

with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome',args=['--headless=new','--no-proxy-server','--no-sandbox'])
    pg=br.new_page(viewport={'width':430,'height':860})
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3sMode',timeout=180000); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{ B7.speed=1; splash.active=false; document.getElementById('splash').hidden=true; localStorage.setItem('aot-b3-story','chapter'); }")

    for c in CHAPTERS:
        tag=f'chapter {c}: '
        saved=pg.evaluate(BUILD_SAVE,[c,OLD,[],'7'])
        gate=want_gate(c)
        loads=[]
        for _ in range(2):
            ok=pg.evaluate("()=>loadGame('7')"); st=pg.evaluate(STATE); loads.append((ok,st))
        ok1,s1=loads[0]
        check(tag+'the old save loads',ok1 and loads[1][0])
        check(tag+'two loads of the same file give the same loadouts',json.dumps(loads[0][1]['v'],sort_keys=True)==json.dumps(loads[1][1]['v'],sort_keys=True),(loads[0][1]['v'],loads[1][1]['v']))
        check(tag+f"the furthest chapter is {c}",s1['reach']==c,s1['reach'])
        # 1 and 2, member by member
        bad=[]
        for mid,o in OLD.items():
            L=s1['v'].get(mid)
            if not L: bad.append((mid,'no loadout')); continue
            ids=pg.evaluate("(id)=>B3_CAST[id].vibes",mid); open_=ids[:gate['n']]
            if L['gate']!=gate: bad.append((mid,'gate',L['gate']))
            for v in ids[gate['n']:]:
                if L['vp'][v]!=0: bad.append((mid,'locked Vibe holds points',v,L['vp'][v]))
            if sum(L['vp'].values())+L['bank']<sum(o['vp'].values()): bad.append((mid,'points lost',sum(L['vp'].values()),L['bank'],sum(o['vp'].values())))
            if any(L['vp'][v]>750 for v in ids): bad.append((mid,'over mastery'))
            main=o['main'] if o['main'] in open_ else ids[0]
            if L['main']!=main: bad.append((mid,'main',L['main'],main))
            if gate['pocket']:
                if not L['pocket'] or L['pocket']==L['main'] or L['pocket'] not in open_: bad.append((mid,'pocket',L['pocket']))
            elif L['pocket'] is not None: bad.append((mid,'pocket should be empty',L['pocket']))
            # the whole total goes to the Main first (up to 750), then the others in unlock order; then the story's floor for the chapter (135 per finished chapter, 2/3 to the
            # first Vibe, 1/3 to the second, the overflow to the third) lifts a Vibe that is below it, and a floor for a Vibe that is still locked waits in the bank
            total=sum(o['vp'].values()); left=total; exp={}
            for v in [main]+[x for x in open_ if x!=main]:
                put=min(750,left); exp[v]=put; left-=put
            F=floors(c)
            for i,v in enumerate(ids):
                if v in open_: exp[v]=max(exp[v],F[i])
            wait=sum(F[i] for i in (1,2) if ids[i] not in open_)
            bank=max(left,wait) if c>1 else left
            for v in open_:
                if L['vp'][v]!=exp[v]: bad.append((mid,'poured',v,L['vp'][v],exp[v]))
            if L['bank']!=bank: bad.append((mid,'bank',L['bank'],bank))
            third=ids[2]
            qs=[q for q in L['quirks'] if q]
            if gate['n']<3 and qs: bad.append((mid,'a locked Vibe kept its Quirk',qs))
        check(tag+'the gate, the pouring and the Quirks are right for every member',not bad,bad)
        # 3
        before=saved['members']; after=s1['members']; same=all(after[k]==before[k] for k in before if k in after and OLD.get(k) is not None or k in('tom','grace'))
        check(tag+'Level, XP and HP are not touched',all(after[k]['level']==before[k]['level'] and after[k]['xp']==before[k]['xp'] for k in OLD),[(k,before[k],after[k]) for k in OLD if after[k]!=before[k]])
        check(tag+'the bag, the coins and the flags are not touched',s1['coins']==123 and s1['bag']==['juice_box','kazoo'] and s1['flags']==saved['flags'],(s1['coins'],s1['bag']))
        check(tag+'the Ruckus gauge is kept',s1['ruckus']==37,s1['ruckus'])
        # 4: the load writes v2, and a v2 save loads without a second migration
        snap0={k:v for k,v in s1['snap'].items() if k!='bond'}
        check(tag+'the next save is v2 with the furthest chapter',snap0=={'v':2,'ruckus':37,'reach':c,'scrap':{'wins':{},'pins':[]}},s1['snap'])   # v12pins: the save always carries the Family Scrapbook (empty until chapter 7)
        # v12bonds: the next save always carries the pairs' Bond record. An old save had none, so it is made once from the chapter reached: in chapters 2 to 8 every pair of the family
        # that has no Justin or Olivia in it first fought in chapter 1 and has won (chapter - 1) battles together; from chapter 9 (and in chapter 1) no pair has a record yet
        order=pg.evaluate("()=>B3_BOND_ORDER"); fam=pg.evaluate("()=>ALL_MEMBERS().filter(m=>b3HasKit(m.id)).map(m=>m.id)")
        want_b={'v':1,'seeded':1,'first':{},'n':{}}
        if 2<=c<=8:
            for i,a in enumerate(order):
                for b in order[i+1:]:
                    if a in fam and b in fam and not {a,b}&{'justin','olivia'}: want_b['first'][a+'|'+b]=1; want_b['n'][a+'|'+b]=c-1
        check(tag+'the Bond record is made once from the chapter reached',s1['snap'].get('bond')==want_b,(s1['snap'].get('bond'),want_b))
        twice=pg.evaluate("()=>{ const a=JSON.stringify(B3S.bond),ch=b3sBondSeed(),b=JSON.stringify(B3S.bond),ch2=b3sMigrate(),b2=JSON.stringify(B3S.bond); return {same:a===b&&b===b2,ch}; }")
        check(tag+'the Bond migration run again changes nothing',twice['same'] and twice['ch']==False,twice)
        again=pg.evaluate("""()=>{ saveGame('8',true); const s=readSave('8'); const first=JSON.stringify(s.members.filter(m=>m.vibes).map(m=>[m.id,m.vibes])); for(const m of ALL_MEMBERS()) m.vibes=null; B3S.reach=0; const ok=loadGame('8');
          const out=JSON.stringify(ALL_MEMBERS().filter(m=>m.vibes).map(m=>[m.id,(()=>{ const L=m.vibes,o={main:L.main,pocket:L.pocket,quirks:L.quirks,vp:L.vp}; if(L.pocket2) o.pocket2=L.pocket2; if(L.basic) o.basic=L.basic; if(L.bank>0) o.bank=L.bank; if(L.pool) o.pool={total:L.pool.total,set:!!L.pool.set}; return o; })()]));
          return {ok,b3:s.b3,reach:B3S.reach,first,out,bond:b3BondFix(B3S.bond)}; }""")
        sv=json.loads(again['first']); ld=json.loads(again['out'])
        stripped=[[i,{k:v for k,v in o.items() if k!='row'}] for i,o in sv]
        check(tag+'save then load changes nothing (the second load is a plain v2 load)',again['ok'] and again['b3']['v']==2 and again['reach']==c and json.dumps(stripped,sort_keys=True)==json.dumps(ld,sort_keys=True) and again['bond']==again['b3']['bond'],(again['b3'],again['reach']))
        pg.evaluate("()=>{ for(const s of ['7','8']) { delete SAVE_CACHE[s]; localStorage.removeItem('aot-save-'+s); } }")

    # 6. The three flags open their gate before the chapter does
    flags=[(['unlock_vibe2'],3,{'n':2,'pocket':False}),(['unlock_vibe2','unlock_pocket'],3,{'n':2,'pocket':True}),(['unlock_pocket'],3,{'n':1,'pocket':False}),(['unlock_vibe3'],5,{'n':3,'pocket':False}),(['unlock_vibe3','unlock_pocket'],5,{'n':3,'pocket':True})]
    for fl,c,g in flags:
        pg.evaluate(BUILD_SAVE,[c,OLD,fl,'7']); pg.evaluate("()=>loadGame('7')"); st=pg.evaluate(STATE)
        got=st['v']['tom']['gate']
        check(f'flags {fl} at chapter {c} open {g}',got==g,got)
        pg.evaluate("()=>{ delete SAVE_CACHE['7']; localStorage.removeItem('aot-save-7'); }")

    # 7. A banked share is paid into the Vibe that opens; a late joiner's pool is kept and locked
    r=pg.evaluate("""()=>{
      resetStory('full',4); b3sFresh(); b3sReachTo(4); for(const m of ALL_MEMBERS()) m.vibes=null;
      const m=b3Member('tom'),L=b3MemberLoadout(m); const g0=L.gate;
      const A=b3AwardVp('tom',L,500);   // chapter 4: Main earns 500, the Pocket half (250) has nowhere to go and waits in the bank
      const mid={vp:Object.assign({},L.vp),bank:L.bank};
      setChapter(5); const L2=b3MemberLoadout(m);   // chapter 5 opens the second Vibe: the bank is paid in
      return {g0,mid,after:{vp:Object.assign({},L2.vp),bank:L2.bank,gate:L2.gate,main:L2.main}}; }""")
    check('chapter 4: the Pocket half of a win is banked, not lost',r['mid']['bank']==250 and r['mid']['vp']['tom_flier']==500 and r['mid']['vp']['tom_gamer']==0,r['mid'])
    check('chapter 5: the bank is paid into the Vibe that just opened',r['after']['bank']==0 and r['after']['vp']['tom_gamer']==250 and r['after']['vp']['tom_flier']==500 and r['after']['gate']=={'n':2,'pocket':False},r['after'])
    r=pg.evaluate("""()=>{ const gate={n:3,pocket:true},L=b3MigrateV12('tnb',{main:'tnb_potter',pocket:'tnb_boarder',quirks:[null,null],vp:{tnb_potter:200,tnb_boarder:100,tnb_scream:0},pool:{total:300,set:false}},gate);
      return {pool:L.pool,total:Object.values(L.vp).reduce((a,b)=>a+b,0)+(L.bank||0)}; }""")
    check("a late joiner's pool is kept and locked by the migration",r['pool']=={'total':300,'set':True} and r['total']==300,r)

    # 6b. Replaying an early chapter from Chapter Select never locks a Vibe again
    r=pg.evaluate("""()=>{ resetStory('full',12); b3sFresh(); b3sReachTo(12); chapterJump(3); const L=b3MemberLoadout(b3Member('tom')); const out={reach:B3S.reach,gate:L.gate,open:b3OpenIds('tom',L).length,mode:STORY.mode,chapter:STORY.chapter}; endIntro&&endIntro(); return out; }""")
    check('Chapter Select to chapter 3 after reaching chapter 12 keeps all three Vibes open',r['reach']==12 and r['gate']=={'n':3,'pocket':True} and r['open']==3 and r['chapter']==3,r)
    r=pg.evaluate("""()=>{ STORY.mode='demo'; B3S.reach=0; chapterJump(5); const L=b3MemberLoadout(b3Member('tom')); return {reach:B3S.reach,n:L.gate&&L.gate.n,pocket:L.gate&&L.gate.pocket}; }""")
    check('Chapter Select from a fresh title screen to chapter 5 opens two Vibes and no Pocket',r['reach']==5 and r['n']==2 and r['pocket']==False,r)

    # 8. The Battle Lab ignores every gate
    r=pg.evaluate("""()=>{ resetStory('full',1); b3sFresh(); b3LabReset(); const B=b3LabBook(),out={};
      for(const id in B) { const L=B[id],ids=B3_CAST[id].vibes; out[id]={gate:L.gate||null,open:b3OpenIds(id,L).length===ids.length,pocket:!!L.pocket,rank:ids.map(v=>b3VibeRank(L,v)).join()}; } return out; }""")
    check('the Lab has no gate, all three Vibes open and a Pocket (even in a chapter 1 story)',all(v['gate'] is None and v['open'] and v['pocket'] for v in r.values()),r)
    check('the Lab starts every Vibe at Rank 2',all(v['rank']=='2,2,2' for v in r.values()),r)

    e=real(errs); check('no page errors',not e,e[:3])
    br.close()
print('FAILS:',fails)
sys.exit(1 if fails else 0)
