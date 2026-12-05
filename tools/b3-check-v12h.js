// tools/b3-check-v12h.js — Battle 3 rule tests for spec v12.1 Stage E (build v12bonds): the Bond ranks of the 45 pairs, Combo Attack (Tag Team and Super Tag Team at each Bond rank), the 135 titles,
// the combo clip and Vibe object lookups with their stand-ins, and (from part b) the 45 riders and (from part c) the 45 auras.
// New pieces it covers: data/b3-bonds.js, engine/b3-bond.js, the rewritten spends of engine/b3-ruckus.js, `combo` in data/b3-rules.js, the selectors carrier, bondPair, bondA, bondB and unit:<id> of engine/b3-ops.js.
// `node tools/b3-sim.js check` runs it after tools/b3-check-v12g.js. Every pair is played in a real fight at each Bond rank (cfg.bondRank), in both orders of who spends.
'use strict';
const fs=require('fs'),path=require('path');
module.exports=function(T) {
  const {G,ok,near,noCrit}=T;
  const NF=G('b3NewFight'),R=G('B3_RULES'),SK=G('B3_SKILLS'),newL=G('b3NewLoadout'),Plan=G('b3RuckusPlan'),Rk=G('b3Ruckus'),stat=G('b3Stat'),BONDS=G('B3_BONDS'),BYKEY=G('B3_BOND_BY_KEY'),ORDER=G('B3_BOND_ORDER'),
    RANKOF=G('b3BondRankOf'),BFIX=G('b3BondFix'),BSEEN=G('b3BondSeen'),BWIN=G('b3BondWin'),BSEED=G('b3BondSeed'),BNEW=G('b3BondNew'),BOF=G('b3BondOf'),BKEY=G('b3BondKey'),BTITLE=G('b3BondTitle'),
    ASSETS=G('B3_COMBO_ASSETS'),J=x=>JSON.stringify(x);
  const spec=fs.readFileSync(path.join(__dirname,'..','claude','battle-spec-v12.1.md'),'utf8');
  const norm=s=>s.replace(/[`*]/g,'').replace(/\s+/g,' ').trim();

  // ---------- 1. The data: 45 rows, the spec's words ----------
  const rows=[...spec.matchAll(/^\| \*\*(\d\d)\*\* \|(.*)\|\s*$/gm)];
  ok(rows.length===45&&BONDS.length===45,'the spec prints 45 pair rows and the data has 45: '+rows.length+', '+BONDS.length);
  { const wrong=[]; for(const m of rows) { const no=+m[1],r=BONDS[no-1],cols=m[2].split(/ \| /); if(!r||r.no!==no) { wrong.push('row '+no+' missing'); continue; }
      const ti=norm(cols[1]).match(/^([^(]*?) -> ([^(]*?) -> (.*?★)/); if(!ti||ti[1]!==r.titles[0]||ti[2]!==r.titles[1]||ti[3]!==r.titles[2]) wrong.push('row '+no+' titles '+J(r.titles));
      if(norm(r.rider.text)!==norm(cols[cols.length-2])) wrong.push('row '+no+' rider'); if(norm(r.aura.text)!==norm(cols[cols.length-1])) wrong.push('row '+no+' aura');
      if(/[—–]/.test(r.titles.join('')+r.rider.text+r.aura.text)) wrong.push('row '+no+' has a dash'); }
    ok(!wrong.length,'every pair has its number, its three titles, its rider and its aura exactly as the spec prints them: '+J(wrong.slice(0,4))); }
  ok(new Set(BONDS.map(r=>r.key)).size===45&&BONDS.every(r=>BKEY(r.a,r.b)===r.key&&BKEY(r.b,r.a)===r.key&&ORDER.includes(r.a)&&ORDER.includes(r.b)&&r.a!==r.b),'45 distinct pairs of the ten family members, the same key in either order');
  ok(BONDS.filter(r=>r.a==='justin'||r.b==='justin'||r.a==='olivia'||r.b==='olivia').length===17,'17 pairs include Justin or Olivia (spec 5.1)');
  ok(BONDS.every(r=>r.titles.length===3&&r.titles[2].endsWith('★')&&!r.titles[0].includes('★')&&r.titles.every(t=>t.length>3))&&BONDS.length*3===135,'135 titles, the Bond III one carries the star');
  ok(BONDS.every(r=>r.set===r.a||r.set===r.b)&&BONDS.filter(r=>r.combined).map(r=>r.no).join()==='2','each pair has one Set-Up partner among its two; #02 is the one with combined clips');

  // ---------- 2. The Bond ranks and the record ----------
  { const early=BYKEY['tom|grace'],late=BYKEY['tom|justin'],S=BNEW(),k=early.key;
    ok(RANKOF(early,S,1,false)===1,'a pair that has never won together is Bond I (chapters 1 to 8 at once)');
    S.first[k]=3; S.n[k]=3; ok(RANKOF(early,S,5,true)===1,'3 battles together are not enough for Bond II');
    S.n[k]=4; ok(RANKOF(early,S,5,true)===2,'Bond II after 4 battles together'); ok(RANKOF(early,S,11,true)===2,'Bond III is not open before chapter 12');
    ok(RANKOF(early,S,12,true)===3&&RANKOF(early,S,20,true)===3,'Bond III from chapter 12 after 4 battles together once both have mastered a Vibe'); ok(RANKOF(early,S,12,false)===2,'without a mastered Vibe the pair stays Bond II');
    ok(RANKOF(late,BNEW(),1,false)===2,'a pair with Justin or Olivia is Bond II at once (Bond I skipped)');
    ok(RANKOF(late,BNEW(),12,true)===2,'Bond III needs 2 battles together even for them'); { const T2=BNEW(); T2.n[late.key]=2; ok(RANKOF(late,T2,12,true)===3&&RANKOF(late,T2,12,false)===2&&RANKOF(late,T2,11,true)===2,'after 2 battles together, from chapter 12 and mastered: Bond III'); }
    { const T3=BNEW(); T3.first[k]=9; ok(RANKOF(early,T3,9,false)===2,'a pair that first fights together from chapter 9 is Bond II at once'); T3.n[k]=2; ok(RANKOF(early,T3,12,true)===3,'and Bond III after 2 battles, from chapter 12, mastered'); T3.first[k]=8; ok(RANKOF(early,T3,9,false)===1,'chapter 8 is still the early track'); }
    // seen / win
    const W=BNEW(); BSEEN(W,['tom','grace','rose'],4); ok(W.first['tom|grace']===4&&W.first['tom|rose']===4&&W.first['grace|rose']===4&&Object.keys(W.first).length===3,'a fight with three members is born three pairs, in chapter 4');
    BSEEN(W,['tom','grace'],9); ok(W.first['tom|grace']===4,'a pair already born keeps its first chapter');
    const mast={vp:{x:750}}; let ups=BWIN(W,['tom','grace'],4,{}); ok(W.n['tom|grace']===1&&!W.n['tom|rose']&&!ups.length,'a won fight counts one battle for the pairs that fought it'); for(let i=0;i<3;i++) ups=BWIN(W,['tom','grace'],4,{});
    ok(W.n['tom|grace']===4&&ups.join()==='tom|grace','the 4th battle together raises the pair to Bond II and names it: '+J(ups));
    // fix and seed: twice changes nothing
    const dirty={v:9,seeded:1,first:{'tom|grace':3,'nope|x':2,'tom|rose':0,'grace|rose':100},n:{'tom|grace':'5.7','tom|rose':-2,'tom|deedee':1e9}},f1=BFIX(dirty),f2=BFIX(f1);
    ok(J(f1)===J(f2)&&f1.first['tom|grace']===3&&f1.n['tom|grace']===5&&f1.n['tom|deedee']===999&&!f1.first['nope|x']&&!f1.first['tom|rose']&&!f1.first['grace|rose']&&!f1.n['tom|rose'],'a Bond record is put right and putting it right again changes nothing: '+J(f1));
    ok(J(BFIX(undefined))===J({v:1,seeded:0,first:{},n:{}})&&J(BNEW())===J({v:1,seeded:1,first:{},n:{}}),'no record reads as unseeded; a new game\'s is seeded');
    const Z=BFIX(undefined),ids=['tom','grace','rose','justin']; ok(BSEED(Z,ids,5)===true,'a save with no record is given one'); const z1=J(Z);
    ok(Z.first['tom|grace']===1&&Z.n['tom|grace']===4&&Z.first['grace|rose']===1&&!Z.first['tom|justin'],'chapters 2 to 8: pairs without Justin or Olivia first fought in chapter 1 and have (chapter - 1) battles: '+z1);
    ok(BSEED(Z,ids,5)===false&&J(Z)===z1,'running the migration again changes nothing'); const Y=BFIX(undefined); BSEED(Y,ids,10); ok(!Object.keys(Y.first).length&&Y.seeded===1,'a save past chapter 8 leaves its pairs to be born at their next fight'); }
  { const F=NF({party:['tom','grace','rose'],level:2,seed:3,foes:[{id:'mudling',row:'front'}]});
    ok(BOF(F,'tom','grace')===1&&BOF(F,'tom','justin')===2,'with no cfg a fight reads each pair at the rank it starts at (Bond I; Bond II for Justin and Olivia)');
    F.cfg.bonds={'tom|grace':3}; ok(BOF(F,'grace','tom')===3&&BOF(F,'tom','rose')===1,'cfg.bonds gives pairs their ranks, in either order'); F.cfg.bondRank=2; ok(BOF(F,'tom','grace')===2&&BOF(F,'tom','rose')===2,'cfg.bondRank puts every pair at one rank (the Battle Lab\'s picker)'); }

  // ---------- 3. Combo Attack: every pair, every rank, both orders, both spends ----------
  const AOE=R.aoeShare!=null?R.aoeShare:.7;
  const mk=(a,b,rank,o)=>{ o=o||{}; const L={}; for(const p of [a,b]) L[p]=newL(p,5);
    const F=NF({party:[a,b],level:2,seed:o.seed||5,rank:5,loadouts:L,bondRank:rank,foes:[{id:'mudling',row:'front'},{id:'mudling',row:'front'}]});
    for(const f of F.foes) { f.hp=f.maxHp=99999; f.st={}; f.peeves=[]; f.resists=[]; f.pips=f.maxPips=8; }
    for(const p of F.party) { p.hp=p.maxHp=Math.max(p.maxHp,500); p.pep=5; }
    return F; };
  const line=(F,u,p)=>{ F.acting=u; for(const x of F.units) x.wait=50; u.wait=0; p.wait=1; };
  const bad=[],badT=[],badS=[],badG=[],badP=[],badO=[],badN=[];
  noCrit(()=>{ for(const row of BONDS) for(const rank of [1,2,3]) for(const flip of [0,1]) {
    const a=flip?row.b:row.a,b=flip?row.a:row.b,tag=row.no+' '+a+'+'+b+' r'+rank;
    try {
      // Tag Team
      { const F=mk(a,b,rank),u=F.party[0],p=F.party[1]; line(F,u,p); F.ruckus=50; const P=Plan(F,u,'double'); const T=R.combo.tag;
        if(!(P.ok&&P.rank===rank&&P.mult===T.mult[rank-1]&&P.pips===T.pips[rank-1]&&P.title===row.titles[rank-1]&&!P.all&&P.A.id===row.set)) badP.push(tag+' plan '+J([P.ok,P.rank,P.mult,P.pips,P.title]));
        const ca=(stat(F.party[0],'atk')+stat(F.party[1],'atk'))/2; const r=Rk(F,u,'double','f0'); if(!r.ok) { bad.push(tag+' Tag Team refused: '+r.why); continue; }
        const hs=r.beats.filter(x=>x.t==='hit'&&x.tgt==='f0'),sp=r.beats.find(x=>x.t==='ruckusSpend'),acts=r.beats.filter(x=>x.t==='act'),want=Math.round(ca*T.mult[rank-1]/2*100/(100+stat(F.foes[0],'def')));
        if(!(sp&&sp.name===row.titles[rank-1]&&sp.rank===rank&&sp.pair===row.no&&sp.secs===4&&acts.length===2&&acts[0].src===(row.set===a?F.party[0].key:F.party[1].key))) badT.push(tag+' beat '+J([sp&&sp.name,sp&&sp.rank,sp&&sp.secs,acts.length]));
        if(!(hs.length>=2&&Math.abs(hs[0].dmg-want)<=1)) badT.push(tag+' half 1 '+(hs[0]&&hs[0].dmg)+' want '+want);
        if(r.beats.some(x=>x.t==='hit'&&x.tgt==='f1')) badT.push(tag+' hit the other monster');
        if(F.ruckus!==0&&rank<2) badG.push(tag+' gauge '+F.ruckus);   // Bond II and up add the rider, which may print a gain (part b)
        if(!(P.pips===T.pips[rank-1])) badP.push(tag+' pips'); }
      // Super Tag Team (N2: every monster, the 70% share, all 45 pairs)
      { const F=mk(a,b,rank),u=F.party[0],p=F.party[1]; line(F,u,p); F.ruckus=100; const P=Plan(F,u,'full'),S=R.combo.sup;
        if(!(P.ok&&P.mult===S.mult[rank-1]&&P.pips===S.pips[rank-1]&&P.all&&P.foeOpts.length===0&&P.title===row.titles[rank-1])) badP.push(tag+' super plan '+J([P.ok,P.mult,P.pips,P.all]));
        const ca=(stat(F.party[0],'atk')+stat(F.party[1],'atk'))/2,r=Rk(F,u,'full',null); if(!r.ok) { bad.push(tag+' Super Tag Team refused: '+r.why); continue; }
        const sp=r.beats.find(x=>x.t==='ruckusSpend'),want=Math.round(ca*S.mult[rank-1]/2*AOE*100/(100+stat(F.foes[0],'def')));
        const h0=r.beats.filter(x=>x.t==='hit'&&x.tgt==='f0'),h1=r.beats.filter(x=>x.t==='hit'&&x.tgt==='f1');
        if(!(h0.length>=2&&h1.length>=2)) badS.push(tag+' did not hit both monsters twice: '+h0.length+', '+h1.length);
        else if(!(Math.abs(h0[0].dmg-want)<=1&&Math.abs(h1[0].dmg-want)<=1)) badS.push(tag+' share '+h0[0].dmg+', '+h1[0].dmg+' want '+want);
        if(!(sp&&sp.name===row.titles[rank-1]&&sp.secs===S.mult.map((_,i)=>R.combo.secs.sup[i])[rank-1]&&sp.seq.length===(rank>=3?3:2))) badS.push(tag+' beat '+J([sp&&sp.name,sp&&sp.secs,sp&&sp.seq&&sp.seq.length]));
        if(F.ruckus!==0&&!r.beats.some(x=>x.t==='ruckus'&&(x.why==='rider'||x.why==='aura'))) badG.push(tag+' super gauge '+F.ruckus);
        // no combo-made gain: the only gauge beats are the spend (and, later, a printed rider or aura gain)
        const gains=r.beats.filter(x=>x.t==='ruckus'&&x.n>0&&x.why!=='rider'&&x.why!=='aura'); if(gains.length) badG.push(tag+' combo gain '+J(gains.map(x=>x.why)));
        // the Set-Up partner's clip comes first and last, the Strike partner's between (A, B, A)
        const who=sp.seq.map(x=>x.unit); if(!(who[0]===who[2]||rank<3)||who[0]===who[1]) badO.push(tag+' seq '+J(who)); } }
    catch(e) { badN.push(tag+' threw '+e.message); } } });
  ok(!badN.length,'all 45 pairs at every rank in both orders play without an error: '+J(badN.slice(0,3)));
  ok(!bad.length,'every pair can spend both ways: '+J(bad.slice(0,3)));
  ok(!badP.length,'the plan of every pair carries the rank, the table\'s multiplier and pip cap and the pair\'s title: '+J(badP.slice(0,3)));
  ok(!badT.length,'Tag Team: one monster, two halves, half 1 is 0.75 x Combo Attack at Bond I (1.5 x at every rank), the Set-Up partner first, 4.0 seconds: '+J(badT.slice(0,3)));
  ok(!badS.length,'Super Tag Team: every monster takes both halves at the 70% share (N2, all 45 pairs), 7.0, 7.0 and 10.0 seconds: '+J(badS.slice(0,3)));
  ok(!badG.length,'the combo adds nothing to the gauge: '+J(badG.slice(0,3)));
  ok(!badO.length,'the clips run Set-Up, Strike, Set-Up: '+J(badO.slice(0,3)));
  ok(J(R.combo.tag.mult)===J([1.5,1.5,1.5])&&J(R.combo.tag.pips)===J([2,3,3])&&J(R.combo.sup.mult)===J([2.4,2.8,3.2])&&J(R.combo.sup.pips)===J([4,4,5])&&R.combo.refund===1&&R.combo.auraRounds===2,'the table of spec 5.1: Tag Team 1.5 x with 2, 3, 3 pips; Super Tag Team 2.4, 2.8, 3.2 x with 4, 4, 5 pips; 1 Pep back; the aura lasts 2 rounds');

  // ---------- 4. Spend rules kept: no Pep, no turn for the partner, Bond III Pep back, the plan before it can go ----------
  noCrit(()=>{ const F=mk('tom','grace',3),u=F.party[0],p=F.party[1]; line(F,u,p); F.ruckus=50; u.pep=1; p.pep=1;
    const r=Rk(F,u,'double','f0'); ok(r.ok&&p.wait<=1.0001&&p.pep===2&&u.pep>=1,'Bond III Tag Team refunds 1 Pep to both and the partner keeps their coming turn: '+J([u.pep,p.pep,p.wait])); });
  noCrit(()=>{ const F=mk('tom','grace',1),u=F.party[0],p=F.party[1]; line(F,u,p); F.ruckus=50; u.pep=1; p.pep=1; const r=Rk(F,u,'double','f0'); ok(r.ok&&p.pep===1&&u.pep===1,'Bond I refunds no Pep: '+J([u.pep,p.pep])); });
  noCrit(()=>{ const F=mk('tom','grace',2),u=F.party[0]; F.acting=u; F.ruckus=10; const P=Plan(F,u,'double'); ok(!P.ok&&P.partner&&P.title===BYKEY['tom|grace'].titles[1]&&P.rank===2,'a spend that cannot go yet still names the partner and the pair\'s title: '+J([P.ok,P.title])); });

  // ---------- 5. The combo clips and the Vibe objects: lookups with stand-ins ----------
  noCrit(()=>{ const F=mk('tom','grace',3),u=F.party[0],p=F.party[1]; line(F,u,p); F.ruckus=100; const sp=Rk(F,u,'full',null).beats.find(x=>x.t==='ruckusSpend'),sq=sp.seq;
    ok(sq.length===3&&sq.map(x=>x.beat).join()==='setup,strike,ext'&&sq[0].unit===sq[2].unit&&sq[0].unit!==sq[1].unit,'Bond III runs Set-Up, Strike, Attack Extension: A, B, A: '+J(sq.map(x=>[x.beat,x.unit])));
    ok(sq.every(x=>x.stand===true&&x.clip===null&&x.move&&SK[x.move]&&/_combo_(setup|strike|ext)$/.test(x.asked)),'with no combo clips yet each beat asks for <hero>_combo_<beat> and takes the partner\'s own Basic move as the stand-in');
    ok(sq.every(x=>x.vobj.stand===true&&x.vobj.obj===null&&/^vobj_/.test(x.vobj.asked)&&x.vobj.icon),'the Vibe object asks for vobj_<vibe id> and takes the Main Vibe\'s icon');
    const name=sq[0].asked; ASSETS.clips[name]=true; const sp2=(()=>{ const F2=mk('tom','grace',3),u2=F2.party[0]; line(F2,u2,F2.party[1]); F2.ruckus=100; return Rk(F2,u2,'full',null).beats.find(x=>x.t==='ruckusSpend'); })();
    delete ASSETS.clips[name]; ok(sp2.seq[0].clip===name&&sp2.seq[0].stand===false&&sp2.seq[0].move===null&&sp2.seq[1].stand===true,'once a clip of that name exists the game takes it and the other beats keep their stand-ins');
    const vn=sq[0].vobj.asked; ASSETS.objects[vn]=true; const sp3=(()=>{ const F3=mk('tom','grace',3),u3=F3.party[0]; line(F3,u3,F3.party[1]); F3.ruckus=100; return Rk(F3,u3,'full',null).beats.find(x=>x.t==='ruckusSpend'); })(); delete ASSETS.objects[vn];
    ok(sp3.seq[0].vobj.obj===vn&&sp3.seq[0].vobj.stand===false,'and the same for a Vibe object cutout'); });
  noCrit(()=>{ const sp=r=>{ const F=mk('tom','rose',r),u=F.party[0]; line(F,u,F.party[1]); F.ruckus=100; return Rk(F,u,'full',null).beats.find(x=>x.t==='ruckusSpend').seq; };
    const C=['tomrose_combined_charge','tomrose_combined_slam'],s1=sp(1),s3=sp(3);
    ok(s1.every(x=>J(x.combined)===J([C[0]])&&x.stand&&x.move)&&s3.every(x=>J(x.combined)===J(C)&&x.stand&&x.move),'#02 Tom and Rose asks for the combined Shoulder-Ride Charge at Bond I and II and Charge then Overhead Slam at Bond III, and meanwhile runs the standard solo stand-ins (N6)');
    ok(s1.length===2&&s3.length===3,'the stand-ins run Set-Up, Strike (Bond I, II) and Set-Up, Strike, Set-Up (Bond III) like every pair');
    for(const n of C) ASSETS.clips[n]=true; const r1=sp(1),r3=sp(3); for(const n of C) delete ASSETS.clips[n];
    ok(r1.length===1&&r1[0].clip===C[0]&&!r1[0].stand&&r3.length===2&&r3[1].clip===C[1],'once both combined clips are made the spend plays them: one at Bond I and II, two at Bond III'); });
  { const keys=(o,acc)=>{ if(o&&typeof o==='object') for(const k of Object.keys(o)) { acc.push(k); keys(o[k],acc); } return acc; };
    const slots=new Set(Object.values(SK).map(s=>s.slot)),rk=keys(R,[]);
    ok(![...slots].some(x=>/^(topper|finisher)/i.test(x))&&!rk.some(k=>/^(topper|finisher)/i.test(k)),'no topper or finisher slot is left in the skill slots or the rules (N4): slots '+[...slots].join()); }
};
