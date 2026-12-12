// tools/b3-check-rank1pep.js — Battle 3 rule tests for build rank1pep (Tom 2026-12-11): Rank 1 is the Trait, the Basic and ONE Core Skill; each later Core Skill
// opens one Rank later (B3_RULES.rankUnlock, a Skill row's own `rank`, b3SkillRank in engine/b3-progress.js); a fight starts with 0 Pep, 4 in Rose Mode
// (b3StartPep in engine/b3-core.js). `node tools/b3-sim.js check` runs it last, with the real starting Pep put back (every earlier group plays with pep.testStart).
'use strict';
module.exports=function(T) {
  const {G,ok,play,startPep}=T;
  const R=G('B3_RULES'),SK=G('B3_SKILLS'),VIBES=G('B3_VIBES'),CAST=G('B3_CAST'),ladder=G('b3Ladder'),rankOf=G('b3SkillRank'),NF=G('b3NewFight'),newL=G('b3NewLoadout'),J=x=>JSON.stringify(x);
  const keep=R.pep.start; R.pep.start=startPep;
  try {
    // 1. The numbers
    ok(J(R.rankUnlock)===J({trait:1,basic:1,s1:1,s2:2,s3:3,s4:4,quirkA:3,cap:4,quirkB:5,overpep:2,stars2:3,fork:5}),'rankUnlock: one Core Skill per Rank, Capstone beside Skill 4: '+J(R.rankUnlock));
    ok(R.pep.start===0&&R.pep.roseStart===4&&R.pep.testStart===4,'Pep: a fight starts at 0, Rose Mode at 4, the tests’ old 4 kept apart');

    // 2. Every Vibe: exactly one Core Skill opens at Ranks 1, 2, 3 and 4, the Capstone at 4, and the Rank 1 Skill costs no more than one Basic gives
    for(const vid in VIBES) { const V=VIBES[vid],core=V.skills.slice(0,4);
      const at=core.map(id=>rankOf(SK[id],R.skillSlots[V.skills.indexOf(id)])).sort().join();
      ok(at==='1,2,3,4',vid+': one Core Skill opens at each of Ranks 1 to 4: '+at);
      ok(rankOf(SK[V.skills[4]],'cap')===4,vid+': the Capstone opens at Rank 4');
      const r1=core.find(id=>rankOf(SK[id],R.skillSlots[V.skills.indexOf(id)])===1),S=SK[r1];
      ok(S&&!S.soon&&S.pep<=R.pep.basic,vid+': the Rank 1 Skill is built and costs at most '+R.pep.basic+' Pep: '+r1+' '+(S&&S.pep));
      const open1=ladder(V,1).filter(x=>x.open&&(x.kind==='skill'||x.kind==='cap')).map(x=>x.id);
      ok(open1.length===1&&open1[0]===r1,vid+': at Rank 1 the ladder opens that one Skill only: '+J(open1)); }

    // 3. The two reordered kits and the two locks of v12.1 override 1
    const order=vid=>[1,2,3,4].map(r=>ladder(VIBES[vid],r).filter(x=>x.open&&x.kind==='skill'&&x.rank===r).map(x=>x.id).join('+'));
    ok(J(order('tom_flier'))===J(['overhead_bin_bag_bash','zone_one_blockade','suite_door_slide','gate_podium_mic_change']),'Frequent Flier opens Overweight Bag Bash, then Baggage Blockade: '+J(order('tom_flier')));
    ok(J(order('grace_squishy'))===J(['sparkle_gel_mochi_bounce','crunchy_sugar_cube_pop','needoh_stretch_pass','mystery_blind_box_unbox']),'Squishy Collector opens Mochi Bounce, then Crunchy Sugar-Cube Pop at Rank 2 (the chapter 1 lock), then Stretch Pass: '+J(order('grace_squishy')));
    ok(order('tnb_potter')[0]==='bisque_shard_sling','TNB keeps Bisque-Shard Sling at Rank 1');
    ok(SK.overhead_bin_bag_bash.slot==='s2'&&SK.crunchy_sugar_cube_pop.slot==='s3'&&SK.needoh_stretch_pass.slot==='s1','a `rank` changes when a Skill opens, never its slot (the slot keeps its Recovery and its length)');
    ok(newL('grace',2)&&J(G('b3Kit')('grace',G('b3FixLoadout')('grace',newL('grace',2))).skills.slice(0,2))===J(['sparkle_gel_mochi_bounce','crunchy_sugar_cube_pop']),'Grace at Rank 2 holds Mochi Bounce and Crunchy Sugar-Cube Pop');

    // 4. The starting Pep
    const party=['tom','grace','rose','deedee'];
    const F0=NF({party,level:2,formation:'mudling',seed:3});
    ok(F0.party.every(p=>p.pep===0),'a fight starts with 0 Pep: '+F0.party.map(p=>p.pep));
    ok(NF({party,level:2,formation:'mudling',seed:3,testPep:true}).party.every(p=>p.pep===4)&&NF({party,level:2,formation:'mudling',seed:3,plain:true}).party.every(p=>p.pep===4),'cfg.testPep and the bare cfg.plain unit keep the old 4');
    G('globalThis.b7Diff=()=>({recommend:true})');
    try { ok(NF({party,level:2,formation:'mudling',seed:3}).party.every(p=>p.pep===4),'Rose Mode starts everyone at 4 Pep'); }
    finally { G('delete globalThis.b7Diff'); }
    // A Skill costs Pep, so on the first turn only the Basic (and other 0 Pep moves) can be used
    { const u=F0.party[0],can=G('b3CanUse'); const sk=u.skills.filter(id=>SK[id]&&SK[id].pep>0);
      ok(sk.length&&sk.every(id=>!can(F0,u,SK[id]).ok),'with 0 Pep no Skill can be used on the first turn: '+J(sk)); }

    // 5. The chapter 1 fights can still be won from 0 Pep by the simple player
    for(const fm of ['mudling','skeeter','bigone']) { let wins=0; for(let s=1;s<=20;s++) if(play({party,level:fm==='bigone'?4:2,formation:fm,seed:s}).result==='win') wins++;
      ok(wins===20,fm+': the simple player wins 20 of 20 from 0 Pep: '+wins); }
  } finally { R.pep.start=keep; }
};
