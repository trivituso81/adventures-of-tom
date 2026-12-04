// tools/b3-check-s21.js — Battle 3 rule tests for stage 21 (Vibe Mastery is the only progression) and Casual Mode, rewritten for v12ledger (spec v12.1 1.4 and 2.1).
// What it covers: (1) Casual Mode is locked until every Vibe of a member is mastered, opens for all ten, and the Rank picker puts it away again;
// (2) its kit (v12ledger): the Main Vibe keeps its Lean, Basic, Core Skills and Capstone, all three Traits and each Vibe's Portable Counter are on, and the Extra Vibes Picker
// takes 3 MINOR Core Skills from either of the other two Vibes (plus a second Basic if switched on); (3) switching in and out, a new Main while it is on; (4) it earns no Vibe
// Points; (5) a whole fight with every member in Casual Mode in a four-member party; (6) old saves load (no minor, no casual, no fork), a save in the OLD Casual shape (main
// 'freelancer', two Pocket Vibes, a chosen Basic) is read into the new one, and a saved Casual Mode whose Vibes are no longer mastered is put away; (7) no Stampcard, Polish
// Point or Remix Ticket path is left in the files Battle 3 runs on.
// `node tools/b3-sim.js check` runs it after the file for stage 19.
'use strict';
const fs=require('fs'),path=require('path');
module.exports=function(T) {
  const {G,ok,play}=T;
  const NF=G('b3NewFight'),CAST=G('B3_CAST'),VIBES=G('B3_VIBES'),TRAITS=G('B3_TRAITS'),SK=G('B3_SKILLS'),FREE=G('B3_FREELANCER'),
    newL=G('b3NewLoadout'),fix=G('b3FixLoadout'),setMain=G('b3SetMain'),setCasual=G('b3SetCasual'),setPocket=G('b3SetPocket'),setBasic=G('b3SetBasic'),setRank=G('b3SetRank'),
    toggle=G('b3ToggleMinor'),minorOpen=G('b3MinorOpen'),minorList=G('b3MinorList'),
    open=G('b3CasualOpen'),kit=G('b3Kit'),passives=G('b3KitPassives'),award=G('b3AwardVp'),rowOf=G('b3RowOf'),basics=G('b3Basics'),vibeOf=G('b3VibeOf'),
    options=G('b3Options'),J=x=>JSON.stringify(x),RULES=G('B3_RULES');
  const IDS=Object.keys(CAST).filter(id=>G('b3HasKit')(id)),RANK5=RULES.rankVp.length,CORE=RULES.skillSlots.slice(0,4);
  ok(IDS.length===10&&FREE==='freelancer','all ten members have a kit and the Casual Mode card is the id "freelancer"');
  ok(!VIBES[FREE]&&vibeOf(FREE).name==='Freelancer'&&vibeOf(FREE).lean===null,'the Casual Mode card is not in B3_VIBES (the Vibe lists skip it) and has no Lean of its own');
  ok(RULES.casual.minorPick===3&&RULES.minor.pick===2&&RULES.casual.earnsVp===false,'the rules: 3 MINOR picks in Casual Mode, 2 outside it, no Vibe Points');

// ---------- 1. Locked until every Vibe is mastered ----------
  for(const id of IDS) {
    const L=newL(id,4);
    ok(!open(id,L)&&!setCasual(id,L,true)&&!setMain(id,L,FREE)&&!L.casual,id+': Casual Mode is locked at Rank 4');
    const ids=CAST[id].vibes; for(const v of ids.slice(0,-1)) L.vp[v]=G('b3MasterVp')();
    ok(!open(id,L),id+': two mastered Vibes of three do not open it');
    L.vp[ids[ids.length-1]]=G('b3MasterVp')();
    ok(open(id,L),id+': every Vibe mastered opens it');
  }

  // ---------- 2. The kit ----------
  for(const id of IDS) {
    const L=newL(id,RANK5),ids=CAST[id].vibes,a=L.main,others=ids.filter(v=>v!==a),basicA=VIBES[a].basic;
    ok(setCasual(id,L,true)&&L.casual===true&&L.main===a,id+': switches into Casual Mode and keeps its Main Vibe');
    ok(J([L.pocket,L.pocket2])===J(others),id+': the other two Vibes feed the picker: '+J([L.pocket,L.pocket2]));
    ok(L.basic===null,id+': no second Basic is on to begin with');
    const K=kit(id,L);
    ok(K.casual&&K.main===a&&K.lean===VIBES[a].lean&&K.rank===RANK5&&K.row===rowOf(L),id+': the Main Vibe keeps its Lean, Rank '+RANK5+' and row');
    ok(J([...K.traits].sort())===J(ids.map(v=>VIBES[v].trait).sort())&&K.traits[0]===VIBES[a].trait,id+': all three Traits are on, the Main Vibe\'s first: '+J(K.traits));
    ok(K.basic===basicA,id+': the Basic is the Main Vibe\'s');
    const main=[...VIBES[a].skills.filter(s=>SK[s]&&!SK[s].soon)],cap=main.filter(s=>!CORE.includes(SK[s].slot));
    ok(main.every(s=>K.skills.includes(s))&&cap.length>=1,id+': every Core Skill and the Capstone of the Main Vibe are in the kit');
    const fromOthers=others.flatMap(v=>VIBES[v].skills.filter(s=>SK[s]&&!SK[s].soon&&CORE.includes(SK[s].slot)));
    ok(K.pocketSkills.length===RULES.casual.minorPick&&K.pocketSkills.every(s=>fromOthers.includes(s)),id+': 3 MINOR Core Skills from the other two Vibes: '+J(K.pocketSkills));
    ok(K.skills.length===main.length+3,id+': the kit holds the Main Vibe\'s skills and exactly the 3 picks: '+K.skills.length);
    const wantCounters=ids.map(v=>VIBES[v].counter).filter(Boolean).map(c=>c.id).sort();
    ok(J(K.counters.map(c=>c.id).sort())===J(wantCounters),id+': each Vibe\'s Portable Counter builds: '+J(wantCounters));
    const P=passives(K);
    for(const t of ids.map(v=>VIBES[v].trait)) { const T=TRAITS[t]; if(!T||T.soon) continue;
      ok(P.listeners.some(x=>x.id===T.id||x.pid===T.id)||P.mods.some(m=>m.from===T.id)||P.counters.some(c=>T.counter&&c.id===T.counter.id)||T.viaVibe||T.custom||T.immune||T.shieldMods||T.allyMods||P.custom[T.custom],id+': the Trait '+t+' puts a rule on the unit'); }
    // the Extra Vibes Picker: any Core Skill of either other Vibe; none of the Main Vibe's own; the fourth pick takes the oldest one's place
    const open3=minorOpen(id,L); ok(open3.length>=3&&open3.every(s=>fromOthers.includes(s)),id+': the picker offers only Core Skills of the other two Vibes: '+open3.length);
    ok(!toggle(id,L,VIBES[a].skills[0]),id+': a Core Skill of the Main Vibe is not a pick');
    L.minor=[]; for(const s of open3.slice(0,3)) toggle(id,L,s); ok(J(minorList(id,L))===J(open3.slice(0,3)),id+': three picks stand');
    if(open3.length>3) { toggle(id,L,open3[3]); ok(J(minorList(id,L))===J([open3[1],open3[2],open3[3]]),id+': a fourth pick takes the oldest one\'s place: '+J(minorList(id,L))); toggle(id,L,open3[3]); ok(minorList(id,L).length===2,id+': a pick can be put back'); }
    // the second Basic: the Basic of either other Vibe; the Main Vibe's own and anything else are refused
    for(const v of others) { const bs=VIBES[v].basic; ok(setBasic(id,L,bs)&&kit(id,L).skills.includes(bs)&&kit(id,L).pocketSkills.includes(bs),id+': the Basic of '+v+' can be switched on as a second Basic'); }
    ok(!setBasic(id,L,basicA)&&!setBasic(id,L,'pick_me_up')&&!setBasic(id,L,'nope'),id+': the Main Vibe\'s own Basic and anything else are refused');
    ok(setBasic(id,L,null)&&L.basic===null,id+': the second Basic can be switched off');
    ok(!setBasic(id,newL(id,RANK5),VIBES[newL(id,RANK5).pocket].basic)===false,id+': outside Casual Mode the Pocket Vibe\'s Basic is a second Basic too');
  }

  // ---------- 3. In, out and a new Main ----------
  for(const id of IDS) {
    const L=newL(id,RANK5),ids=CAST[id].vibes;
    setCasual(id,L,true);
    ok(!setCasual(id,L,true),id+': switching on twice changes nothing');
    ok(!setPocket(id,L,ids[1],1)&&!setPocket(id,L,ids[2]),id+': the Pocket Vibe is not picked in Casual Mode (both other Vibes feed the picker)');
    const m=ids.find(v=>v!==L.main); L.minor=null; toggle(id,L,minorOpen(id,L)[0]);
    ok(setMain(id,L,m)&&L.casual&&L.main===m&&J([L.pocket,L.pocket2])===J(ids.filter(v=>v!==m))&&L.minor===null&&L.basic===null,id+': a new Main keeps Casual Mode on, the others feed the picker, the picks start again');
    const L2=fix(id,L); ok(L2.casual&&L2.main===L.main&&L2.pocket===L.pocket&&L2.pocket2===L.pocket2&&L2.basic===L.basic,id+': a loadout in Casual Mode survives b3FixLoadout unchanged');
    ok(setCasual(id,L,false)&&!L.casual&&L.pocket2===null&&L.pocket!==L.main&&!!L.pocket&&L.basic===null&&L.minor===null,id+': back out: a real Pocket Vibe, no second slot, no second Basic');
    // the Rank picker puts it away
    setCasual(id,L,true); setRank(id,L,4);
    ok(!L.casual&&L.pocket2===null&&!!VIBES[L.main],id+': the Rank picker at 4 puts Casual Mode away: main '+L.main);
  }

  // ---------- 4. It earns no Vibe Points ----------
  for(const id of IDS) {
    const L=newL(id,RANK5); setCasual(id,L,true); const before=J(L.vp),r=award(id,L,90);
    ok(J(L.vp)===before&&!Object.keys(r.gains).length&&r.lost>0&&!r.ranks.length,id+': 90 VP in Casual Mode go nowhere (all lost), no Vibe moves');
  }
  { const un=newL('tom',3); ok(!open('tom',un)&&J(award('tom',un,30).gains)!=='{}','a member who is not done still earns normally'); }

  // ---------- 5. Whole fights with everyone in Casual Mode, four to a party ----------
  { const parties=[['tom','grace','rose','deedee'],['amy','justin','olivia','nara'],['tnb','boppy','tom','amy']];
    for(const party of parties) {
      const loadouts={}; for(const id of party) { const L=newL(id,RANK5); setCasual(id,L,true); loadouts[id]=L; }
      const F=NF({party,loadouts,level:5,formation:'mudling',seed:3});
      ok(F.party.every(u=>u.casual&&u.vibe!==FREE&&u.lean===VIBES[u.vibe].lean&&u.traits.length===3&&u.pocket&&u.pocket2),party.join()+': the units carry Casual Mode, three Traits, the Main Vibe\'s Lean and the two other Vibes');
      ok(F.party.every(u=>u.skills.filter(s=>!SK[s].soon).length>=5),party.join()+': every member has Skills (the Main Vibe\'s and the 3 picks)');
      const u0=F.party[0],O=options(F,u0,SK[u0.basic]).filter(o=>!o.no); ok(O.length>0,party[0]+': the Basic can be aimed');
      let msg='ok'; try { const r=play({party,loadouts,formation:'mudling',level:5,seed:4},false,{}); if(!['win','lose'].includes(r.result)) msg='no end: '+r.result; } catch(e) { msg=e.message; }
      ok(msg==='ok',party.join()+': a whole fight plays through in Casual Mode: '+msg); }
    // the second Basic really is the one picked
    const L=newL('grace',RANK5); setCasual('grace',L,true); const other=basics('grace').find(b=>b!==VIBES[L.main].basic); setBasic('grace',L,other);
    const F=NF({party:['grace','tom','rose','deedee'],loadouts:{grace:L},level:5,formation:'mudling',seed:2}); ok(F.party[0].skills.includes(other),'Grace fights with the second Basic that was picked: '+other);
  }

  // ---------- 6. Saves ----------
  for(const id of IDS) {
    const ids=CAST[id].vibes,M=G('b3MasterVp')();
    const old={main:ids[0],pocket:ids[1],quirks:[null,null],vp:{}}; for(const v of ids) old.vp[v]=60;   // a save from before stage 21: no pocket2, no basic, none of the v12ledger fields
    const L=fix(id,old); ok(L.pocket2===null&&L.basic===null&&L.minor===null&&L.casual===false&&J(L.fork)==='{}'&&L.main===old.main,id+': a save without the newer fields loads as it was');
    // a save in the old Casual shape: main 'freelancer', two Pocket Vibes and a chosen Basic
    const lie={main:FREE,pocket:ids[0],pocket2:ids[1],basic:basics(id)[0],quirks:[null,null],vp:Object.assign({},old.vp)};
    const L2=fix(id,lie); ok(!L2.casual&&L2.main!==FREE&&L2.pocket2===null&&L2.basic===null&&!!VIBES[L2.main],id+': a saved Casual Mode whose Vibes are not mastered is put away on load');
    const done=Object.assign({},lie,{vp:Object.fromEntries(ids.map(v=>[v,M]))});
    const L3=fix(id,done); ok(L3.casual&&L3.main===ids[0]&&J([L3.pocket,L3.pocket2])===J(ids.filter(v=>v!==ids[0]))&&L3.basic===null,id+': an old-shape Casual Mode with every Vibe mastered becomes the new one: the Vibe whose Basic it chose is the Main');
    const L3b=fix(id,L3); ok(J(L3b)===J(L3),id+': and reading it again changes nothing');
    const pick0=Object.assign({},done,{main:ids[1],casual:true,pocket:null,pocket2:null,basic:VIBES[ids[0]].basic}),first=minorOpen(id,fix(id,pick0))[0];
    const pick=Object.assign({},pick0,{minor:[first,'not_a_skill',VIBES[ids[1]].skills[0]]});
    const L4=fix(id,pick); ok(L4.casual&&L4.main===ids[1]&&L4.basic===VIBES[ids[0]].basic&&J(L4.minor)===J([first])&&!L4.minor.includes('not_a_skill')&&!L4.minor.includes(VIBES[ids[1]].skills[0]),id+': a new-shape Casual Mode keeps its picks that are still open and drops the rest: '+J(L4.minor));
    const bad=Object.assign({},done,{basic:'nope',minor:'junk',fork:'junk'}); const L5=fix(id,bad);
    ok(L5.basic===null&&L5.minor===null&&J(L5.fork)==='{}',id+': an unknown second Basic and junk picks are repaired');
  }

  // ---------- 7. The Stampcard, Polish Points and Remix Tickets are gone from what Battle 3 runs on ----------
  { const ROOT=path.dirname(__dirname),files=fs.readdirSync(path.join(ROOT,'engine')).filter(f=>/^b3-.*\.js$/.test(f)).map(f=>'engine/'+f)
      .concat(fs.readdirSync(path.join(ROOT,'data')).filter(f=>/^b3-.*\.js$/.test(f)).map(f=>'data/'+f));
    const BAD=/b6Stampable|b6SpLeft|b8PpLeft|b8TkLeft|b8Polish|b8UnlockRemix|b8LevelRewards|b2GainFor|b6AutoStamp|b8Equip|\.remix\b|\.stamps\b|B8_SLOTS/;
    const hits=[]; for(const f of files) { const t=fs.readFileSync(path.join(ROOT,f),'utf8').split('\n'); t.forEach((ln,i)=>{ if(BAD.test(ln)&&!/^\s*\/\//.test(ln)) hits.push(f+':'+(i+1)+' '+ln.trim().slice(0,90)); }); }
    ok(!hits.length,'no Stampcard, Polish Point or Remix Ticket code in the Battle 3 files: '+J(hits));
    const prog=fs.readFileSync(path.join(ROOT,'engine/progress.js'),'utf8');
    ok(/const b6CardOn=\(\)=>/.test(prog)&&/roseAuto\(\)&&b6CardOn\(\)/.test(prog),'Rose Mode\'s automatic Stamp Points and the menu\'s Stamp dot stand down while a chapter runs on Battle 3'); }
};
