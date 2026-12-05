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
        if(r.beats.some(x=>x.t==='hit'&&x.tgt==='f1'&&!x.splash)) badT.push(tag+' hit the other monster');   // (a rider's bounce or splash may reach it)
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
  // ---------- 6. Part b: the 45 Tag Team riders ----------
  // Every pair is spent as a Tag Team at Bond II in a small fight built so each rider has something to do (a buff, a Guard Stance and a shield on the monster, debuffs and low HP on the family, a back-row monster).
  // The same fight is run again with the rider's row taken out (B3_BOND_FX[no] removed) and the two are compared: what differs is the rider. Bond I must equal that run, Bond III must equal Bond II.
  const FX=G('B3_BOND_FX'),AS=G('b3AddStatus'),ASH=G('b3AddShield'),SHT=G('b3ShieldTotal'),ROW=G('b3EffRow'),ACTOK=G('b3ActOk'),AIM=G('b3AimLocker'),STS=G('B3_STATUS');
  const third=(a,b)=>['rose','nara','deedee','boppy','grace','tom'].find(x=>x!==a&&x!==b);
  const buffN=u=>Object.keys(u.st).filter(id=>STS[id].kind==='buff').length,debN=u=>Object.keys(u.st).filter(id=>['debuff','prime','mark'].includes(STS[id].kind)).length;
  const snap=F=>{ const o={wait:{},hp:{},mhp:{},sh:{},rf:{},st:{},buffs:{},debs:{},pips:{},row:{},crack:{},stance:{}};
    for(const x of F.units) { const k=x.side==='party'?x.id:x.key; o.wait[k]=Math.round(x.wait*1000)/1000; o.hp[k]=x.hp; o.mhp[k]=x.maxHp; o.sh[k]=SHT(x); o.rf[k]=x.shields.map(h=>h.reflect||0).join();
      o.st[k]=Object.keys(x.st).sort().map(i=>i+':'+x.st[i].n+(x.st[i].src?'@'+x.st[i].src:'')).join(); o.buffs[k]=buffN(x); o.debs[k]=debN(x); o.pips[k]=x.pips; o.row[k]=ROW(F,x); o.crack[k]=x.crack||0; o.stance[k]=!!Object.keys(x.st).find(i=>STS[i].kind==='stance'); }
    o.ruckus=F.ruckus; o.grant=F.grant?((F.units.find(x=>x.key===F.grant.key)||{}).id)+':'+(F.grant.free?'free':'')+':'+(F.grant.basic?'basic':''):''; return o; };
  const RUN=(row,rank,flip,o)=>{ o=o||{}; const a=flip?row.b:row.a,b=flip?row.a:row.b,c3=third(row.a,row.b),L={}; for(const q of [a,b,c3]) L[q]=newL(q,5);
    const back=[6,32,41].includes(row.no),F=NF({party:[a,b,c3],level:2,seed:5,rank:5,loadouts:L,bondRank:rank,foes:[{id:o.foe0||(row.no===45?'bigone':'mudling'),row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'back'}]});
    for(const f of F.foes) { f.hp=f.maxHp=99999; f.st={}; f.peeves=[]; f.resists=[]; f.pips=f.maxPips=8; }
    const [u,p,t3]=F.party,[f0,f1,f2]=F.foes; for(const x of F.party) { x.hp=x.maxHp=Math.max(x.maxHp,500); x.pep=5; }
    t3.hp=Math.round(t3.maxHp*.3); p.hp=Math.round(p.maxHp*.4); u.hp=Math.round(u.maxHp*.7);
    F.acting=u; for(const x of F.units) x.wait=90; u.wait=0; p.wait=40; t3.wait=70; F.ruckus=50;
    const hit=back?f2:f0; AS(F,hit,'mend',{src:u,n:2}); AS(F,hit,'jitter_shake',{src:u,n:1}); AS(F,hit,'guard_stance',{src:u,n:2}); ASH(F,hit,40000,{src:u});
    for(const q of [u,p]) { AS(F,q,'mend',{src:t3,n:2}); AS(F,q,'slow',{src:f0,n:2}); } AS(F,p,'fatigue',{src:f0,n:2});
    if(row.no===45||o.charge) { const A=f0.D.acts.find(x=>x.tags.includes('charge_up')); f0.charge=A||null; if(o.noInt&&f0.charge) f0.charge=Object.assign({},A,{noInterrupt:true}); }
    if(o.kind==='full') F.ruckus=100;
    if(o.pre) o.pre(F,{u,p,t3,f0,f1,f2,hit});
    const tgtKey=hit.key,pre=snap(F),saveFx=FX[row.no]; if(o.noRider) delete FX[row.no];
    let r; try { r=o.kind==='full'?Rk(F,u,'full',null):Rk(F,u,'double',tgtKey); } finally { if(saveFx) FX[row.no]=saveFx; }
    return {F,r,u,p,t3,f0,f1,f2,hit,pre,post:snap(F),a,b,c3}; };
  const near2=(x,y,e)=>Math.abs(x-y)<=(e==null?1.01:e);
  // what each rider must do: [label, test(X, B)] where X is the run with the rider and B the same run without it; ids are family ids, keys f0 f1 f2 the monsters
  const MULT=G('b3Mult'),K=X=>MULT(X.u,'healGiven');   // heals and shields grow with the giver's healGiven
  const gain=(X,B,id)=>X.post.hp[id]-B.post.hp[id],hl=(X,B,id,pct)=>near2(gain(X,B,id),X.pre.mhp[id]*pct*K(X)),shd=(X,id,pct)=>near2(X.post.sh[id],X.pre.mhp[id]*pct*K(X));
  const E={
    1:[['pulls Grace 15 ticks forward',(X,B)=>B.post.wait.grace-X.post.wait.grace===15],['marks the monster: +1 Pep for the next ally to hit it',X=>/bd_pepmark/.test(X.post.st[X.hit.key])]],
    2:[['steals 1 buff',(X,B)=>B.post.buffs[X.hit.key]-X.post.buffs[X.hit.key]===1],['builds +10% Ruckus Gauge',(X,B)=>X.post.ruckus-B.post.ruckus===10&&X.r.beats.some(b=>b.t==='ruckus'&&b.why==='rider'&&b.n===10)]],
    3:[['strips 1 buff',(X,B)=>B.post.buffs[X.hit.key]-X.post.buffs[X.hit.key]===1],['heals the lowest-HP ally 20% Max HP',(X,B)=>hl(X,B,X.t3.id,.20)]],
    4:[['locks its single-target aim onto the one who spent it',X=>AIM(X.F,X.hit)===X.u],['cracks 15% Def for 2 turns',X=>/bd_def_d15:2/.test(X.post.st[X.hit.key])]],
    5:[['extends both partners\' buffs by 1 turn',(X,B)=>/mend:\d/.test(X.post.st[X.u.id])&&+X.post.st[X.u.id].match(/mend:(\d)/)[1]-+B.post.st[X.u.id].match(/mend:(\d)/)[1]===1&&+X.post.st[X.p.id].match(/mend:(\d)/)[1]-+B.post.st[X.p.id].match(/mend:(\d)/)[1]===1],['applies Dazzled',X=>/dazzled/.test(X.post.st[X.hit.key])]],
    6:[['pulls the Back-row monster to the Front',X=>X.pre.row[X.hit.key]==='back'&&X.post.row[X.hit.key]==='front'],['-20% Defense for 2 turns',X=>/bd_def_d20:2/.test(X.post.st[X.hit.key])],['gives Tom a 15% shield',(X,B)=>near2(X.post.sh.tom-B.post.sh.tom,X.pre.mhp.tom*.15*K(X))]],
    7:[['-20% Atk and -20% Def for 2 turns',X=>/bd_atk_d20:2/.test(X.post.st[X.hit.key])&&/bd_def_d20:2/.test(X.post.st[X.hit.key])],['pulls both partners 10 ticks forward',(X,B)=>B.post.wait[X.u.id]-X.post.wait[X.u.id]===10&&B.post.wait[X.p.id]-X.post.wait[X.p.id]===10]],
    8:[['shatters every shield and the Guard Stance',X=>X.post.sh[X.hit.key]===0&&!X.post.stance[X.hit.key]],['both partners get 20% shields',(X,B)=>shd(X,X.u.id,.20)&&shd(X,X.p.id,.20)]],
    9:[['inverts 1 buff into a debuff',(X,B)=>B.post.buffs[X.hit.key]-X.post.buffs[X.hit.key]===1&&X.post.debs[X.hit.key]>B.post.debs[X.hit.key]],['reveals and locks its target',X=>X.r.beats.some(b=>b.t==='foresee'&&b.foe===X.hit.key)]],
    10:[['2 extra bounces, one Clobber and one Razzle',X=>X.r.beats.filter(b=>b.t==='hit'&&b.splash).length===2&&['clobber','razzle'].every(f=>X.r.beats.some(b=>b.t==='hit'&&b.splash&&b.flavor===f))],['builds +10% Ruckus Gauge',(X,B)=>X.post.ruckus-B.post.ruckus===10]],
    11:[['cleanses 1 party debuff',(X,B)=>B.post.debs[X.u.id]+B.post.debs[X.p.id]+B.post.debs[X.t3.id]-(X.post.debs[X.u.id]+X.post.debs[X.p.id]+X.post.debs[X.t3.id])===1],['strips 1 buff',(X,B)=>B.post.buffs[X.hit.key]-X.post.buffs[X.hit.key]===1],['applies Dazzled',X=>/dazzled/.test(X.post.st[X.hit.key])]],
    12:[['Toasty and Dazzled together',X=>/toasty/.test(X.post.st[X.hit.key])&&/dazzled/.test(X.post.st[X.hit.key])],['shaves 1 more Composure',(X,B)=>B.post.pips[X.hit.key]-X.post.pips[X.hit.key]===1]],
    13:[['20% Max HP shields on both partners that throw back 30%',X=>shd(X,X.u.id,.20)&&shd(X,X.p.id,.20)&&X.u.shields.every(h=>h.reflect===.3)&&X.p.shields.every(h=>h.reflect===.3)]],
    14:[['pulls Nara and Grace 15 ticks forward',(X,B)=>B.post.wait.nara-X.post.wait.nara===15&&B.post.wait.grace-X.post.wait.grace===15],['+25% Evasion for 1 turn on both',X=>/bd_eva_u25:1/.test(X.post.st.nara)&&/bd_eva_u25:1/.test(X.post.st.grace)]],
    15:[['pulls the third ally to just behind the partner',X=>X.post.wait[X.t3.id]===X.post.wait[X.p.id]+1],['+25% Atk for 2 turns on them',X=>/bd_atk_u25:2/.test(X.post.st[X.t3.id])]],
    16:[['Dazzled for 2 turns',X=>/dazzled:2/.test(X.post.st[X.hit.key])],['-20% Defense for 2 turns',X=>/bd_def_d20:2/.test(X.post.st[X.hit.key])],['Grace\'s next hit is a sure crit',X=>/bd_crit/.test(X.post.st.grace)]],
    17:[['blocks its Evasion for 2 turns',X=>/bd_nododge:2/.test(X.post.st[X.hit.key])],['splashes 40% of the damage to the rest of its row',X=>{ const lost=X.r.beats.filter(b=>b.t==='hit'&&!b.splash&&b.tgt===X.hit.key).reduce((q,b)=>q+b.dmg,0),h=X.r.beats.filter(b=>b.t==='hit'&&b.splash&&b.tgt==='f1'); return h.length===1&&lost>0&&near2(h[0].dmg,lost*.40,Math.max(3,lost*.03)); }]],
    18:[['heals the party 15%',(X,B)=>[X.p,X.t3].every(q=>hl(X,B,q.id,.15))],['20% shields on Rose and Deedee',X=>shd(X,'rose',.20)&&shd(X,'deedee',.20)]],
    19:[['startles it 25 ticks back',(X,B)=>X.post.wait[X.hit.key]-B.post.wait[X.hit.key]===25],['-20% Atk for 2 turns',X=>/bd_atk_d20:2/.test(X.post.st[X.hit.key])]],
    20:[['+25% Speed for 2 turns on both',X=>/bd_spd_u25:2/.test(X.post.st[X.u.id])&&/bd_spd_u25:2/.test(X.post.st[X.p.id])],['15% shields on both',X=>shd(X,X.u.id,.15)&&shd(X,X.p.id,.15)]],
    21:[['steals 1 buff',(X,B)=>B.post.buffs[X.hit.key]-X.post.buffs[X.hit.key]===1],['Drenches it',X=>/drenched/.test(X.post.st[X.hit.key])],['heals both 15%',(X,B)=>hl(X,B,X.p.id,.15)]],
    22:[['cleanses Slow and Fatigue on the whole party',X=>X.F.party.every(q=>!q.st.slow&&!q.st.fatigue)],['a free Basic waits for Rose',X=>X.post.grant==='rose:free:basic']],
    23:[['both halves ignore the shield and the Guard Stance',(X,B)=>X.post.sh[X.hit.key]===X.pre.sh[X.hit.key]&&B.post.sh[X.hit.key]<B.pre.sh[X.hit.key]&&X.pre.hp[X.hit.key]-X.post.hp[X.hit.key]>B.pre.hp[X.hit.key]-B.post.hp[X.hit.key]],['cracks 15% Def for 2 turns',X=>/bd_def_d15:2/.test(X.post.st[X.hit.key])]],
    24:[['-20% Accuracy and Slow for 2 turns on its whole row',X=>['f0','f1'].every(k=>/bd_acc_d20:2/.test(X.post.st[k])&&/slow:2/.test(X.post.st[k]))&&!/bd_acc_d20|slow/.test(X.post.st.f2)]],
    25:[['strips 1 buff',(X,B)=>B.post.buffs[X.hit.key]-X.post.buffs[X.hit.key]===1],['-20% Atk for 2 turns',X=>/bd_atk_d20:2/.test(X.post.st[X.hit.key])],['heals the lowest ally 15%',(X,B)=>hl(X,B,X.t3.id,.15)]],
    26:[['25% Max HP shields on the 2 lowest-HP allies',X=>shd(X,X.t3.id,.25)&&shd(X,X.p.id,.25)&&X.post.sh[X.u.id]===0]],
    27:[['cleanses every debuff on Nara and Deedee',X=>X.post.debs[X.u.id]===0&&X.post.debs[X.p.id]===0],['Drenches its whole row',X=>/drenched/.test(X.post.st.f0)&&/drenched/.test(X.post.st.f1)&&!/drenched/.test(X.post.st.f2)]],
    28:[['strips 1 buff',(X,B)=>B.post.buffs[X.hit.key]-X.post.buffs[X.hit.key]===1],['-25% Atk for 2 turns',X=>/bd_atk_d25:2/.test(X.post.st[X.hit.key])],['cleanses 1 ally',(X,B)=>{ const d=q=>B.post.debs[q.id]-X.post.debs[q.id]; const L=[X.u,X.p,X.t3].filter(q=>d(q)>0); return L.length===1&&X.post.debs[L[0].id]===0; }]],
    29:[['strips every shield and buff',X=>X.post.sh[X.hit.key]===0&&X.post.buffs[X.hit.key]===0],['20% shields on the Front allies',X=>X.F.party.every(q=>ROW(X.F,q)==='front'?shd(X,q.id,.20)&&X.post.sh[q.id]>0:X.post.sh[q.id]===0)&&X.F.party.some(q=>ROW(X.F,q)==='front')]],
    30:[['heals 2 allies 20%',(X,B)=>hl(X,B,X.t3.id,.20)&&hl(X,B,X.p.id,.20)],['clears their debuffs',X=>X.post.debs[X.p.id]===0&&X.post.debs[X.t3.id]===0],['Drenches it',X=>/drenched/.test(X.post.st[X.hit.key])]],
    31:[['Toasty',X=>/toasty/.test(X.post.st[X.hit.key])],['-25% Defense for 2 turns',X=>/bd_def_d25:2/.test(X.post.st[X.hit.key])]],
    32:[['pulls the Back-row monster to the Front',X=>X.pre.row[X.hit.key]==='back'&&X.post.row[X.hit.key]==='front'],['locks its aim onto Boppy',X=>{ const L=AIM(X.F,X.hit); return !!L&&L.id==='boppy'; }],['heals Nara 20%',(X,B)=>hl(X,B,'nara',.20)]],
    33:[['pushes it 25 ticks back',(X,B)=>X.post.wait[X.hit.key]-B.post.wait[X.hit.key]===25],['locks its charge-up and its attack on the whole family for 1 turn',X=>/bd_nocharge:1/.test(X.post.st[X.hit.key])&&!ACTOK(X.F,X.hit,{tags:['charge_up'],when:{}})&&!ACTOK(X.F,X.hit,{tags:['aoe'],hits:'all',when:{}})&&ACTOK(X.F,X.f1,{tags:['charge_up'],when:{}})]],
    34:[['shatters the shields and the Guard Stance',X=>X.post.sh[X.hit.key]===0&&!X.post.stance[X.hit.key]],['cracks 10% of its base Defense, once per monster',X=>{ if(X.post.crack[X.hit.key]!==.10) return false; const c={F:X.F,actor:X.u,src:X.u,tgt:X.hit,targets:[X.hit],hit:[X.hit],beats:[],g:'post'}; G('b3RunEffects')(X.F,c,FX[34].rider.effects); return X.hit.crack===.10; }]],
    35:[['inverts 1 buff into a debuff',(X,B)=>B.post.buffs[X.hit.key]-X.post.buffs[X.hit.key]===1&&X.post.debs[X.hit.key]>B.post.debs[X.hit.key]],['Toasty',X=>/toasty/.test(X.post.st[X.hit.key])],['blocks its Evasion for 2 turns',X=>/bd_nododge:2/.test(X.post.st[X.hit.key])]],
    36:[['Blind for 1 turn',X=>/blind:1/.test(X.post.st[X.hit.key])],['-20% Attack for 2 turns',X=>/bd_atk_d20:2/.test(X.post.st[X.hit.key])],['Drenched for 2 turns',X=>/drenched:2/.test(X.post.st[X.hit.key])],['pulls both partners 15 ticks forward',(X,B)=>B.post.wait[X.u.id]-X.post.wait[X.u.id]===15&&B.post.wait[X.p.id]-X.post.wait[X.p.id]===15]],
    37:[['pulls the slowest other ally 20 ticks forward with +20% Speed for 2 turns',(X,B)=>{ const L=X.F.party.filter(q=>q!==X.u).sort((x,y)=>stat(x,'spd')-stat(y,'spd')||x.slot-y.slot)[0]; return B.post.wait[L.id]-X.post.wait[L.id]===20&&/bd_spd_u20:2/.test(X.post.st[L.id]); }]],
    38:[['Toasty and Dazzled for 2 turns on it and the monster beside it',X=>['f0','f1'].every(k=>/toasty:2/.test(X.post.st[k])&&/dazzled:2/.test(X.post.st[k]))&&!/toasty|dazzled/.test(X.post.st.f2)]],
    39:[['Dazzled',X=>/dazzled/.test(X.post.st[X.hit.key])],['strips 1 buff',(X,B)=>B.post.buffs[X.hit.key]-X.post.buffs[X.hit.key]===1],['pulls an ally 15 ticks forward',(X,B)=>X.F.party.some(q=>q!==X.u&&B.post.wait[q.id]-X.post.wait[q.id]===15)]],
    40:[['pulls Amy 15 ticks forward',(X,B)=>B.post.wait.amy-X.post.wait.amy===15],['heals Nara 20%',(X,B)=>hl(X,B,'nara',.20)],['-20% Defense for 2 turns',X=>/bd_def_d20:2/.test(X.post.st[X.hit.key])]],
    41:[['pulls the Back-row monster to the Front',X=>X.pre.row[X.hit.key]==='back'&&X.post.row[X.hit.key]==='front'],['strips its Guard Stance',X=>X.pre.stance[X.hit.key]&&!X.post.stance[X.hit.key]],['-25% Defense for 2 turns',X=>/bd_def_d25:2/.test(X.post.st[X.hit.key])]],
    42:[['-20% Evasion',X=>/bd_eva_d20:2/.test(X.post.st[X.hit.key])],['anti-dodge for 2 turns',X=>/bd_nododge:2/.test(X.post.st[X.hit.key])],['-20% Defense',X=>/bd_def_d20:2/.test(X.post.st[X.hit.key])]],
    43:[['cracks 15% Def for 2 turns',X=>/bd_def_d15:2/.test(X.post.st[X.hit.key])],['strips its Guard Stance',X=>X.pre.stance[X.hit.key]&&!X.post.stance[X.hit.key]],['pushes it 20 ticks',(X,B)=>X.post.wait[X.hit.key]-B.post.wait[X.hit.key]===20]],
    44:[['heals the party 15%',(X,B)=>[X.p,X.t3].every(q=>hl(X,B,q.id,.15))],['clears 1 debuff',(X,B)=>B.post.debs[X.u.id]+B.post.debs[X.p.id]+B.post.debs[X.t3.id]-(X.post.debs[X.u.id]+X.post.debs[X.p.id]+X.post.debs[X.t3.id])===1],['+20% Speed for 2 turns on both',X=>/bd_spd_u20:2/.test(X.post.st[X.u.id])&&/bd_spd_u20:2/.test(X.post.st[X.p.id])]],
    45:[['cancels its charge-up',X=>X.pre.st[X.hit.key]!==undefined&&!X.hit.charge],['inverts 1 buff',(X,B)=>B.post.buffs[X.hit.key]-X.post.buffs[X.hit.key]===1],['Dazzled for 2 turns',X=>/dazzled:2/.test(X.post.st[X.hit.key])]]
  };
  const badR=[],badRB=[],badRI=[],badRN=[],badNum=[];
  noCrit(()=>{ for(const row of BONDS) for(const flip of [0,1]) { const tag=row.no+' '+row.a+'+'+row.b+(flip?' (flipped)':'');
    try {
      const X=RUN(row,2,flip),B=RUN(row,2,flip,{noRider:true}),X1=RUN(row,1,flip),X3=RUN(row,3,flip);
      if(!(X.r.ok&&B.r.ok)) { badRN.push(tag+' refused: '+(X.r.why||B.r.why)); continue; }
      for(let [label,fn] of E[row.no]) { let good=false; try { good=!!fn(X,B); } catch(e) { good=false; label+=' ('+e.message+')'; } if(!good) { badR.push(tag+': '+label); if(process.env.V12DBG) console.log('DBG',tag,label,J({sh:X.post.sh,mhp:X.pre.mhp,K:K(X),hp:X.post.hp,bhp:B.post.hp,grant:X.post.grant,fgrant:X.F.grant,u:X.u.id,p:X.p.id})); } }
      // Bond I carries no rider: the same fight with the rider's row taken out
      if(J(X1.post)!==J(RUN(row,1,flip,{noRider:true}).post)) badRB.push(tag);
      // Bond III's rider is Bond II's (only the 1 Pep back differs, and the Pep is not in the snapshot)
      if(J(X3.post)!==J(X.post)) badRI.push(tag+' '+Object.keys(X.post).filter(k=>J(X.post[k])!==J(X3.post[k])).join()); }
    catch(e) { badRN.push(tag+' threw '+e.message); } }
    // every number the spec prints for a rider is in its effect list
    for(const row of BONDS) { const txt=row.rider.text,nums=[...txt.matchAll(/\d+/g)].map(m=>+m[0]),E2=J(FX[row.no].rider.effects),have=new Set(); 
      for(const e of FX[row.no].rider.effects) if(e.id&&STS[e.id]&&STS[e.id].on) (function w(o){ if(typeof o==='number') have.add(o); else if(o&&typeof o==='object') for(const k in o) w(o[k]); })(STS[e.id].on);
      (function w(o){ if(typeof o==='number') { have.add(o); have.add(Math.round(o*100)); } else if(typeof o==='string') { for(const m of o.matchAll(/\d+/g)) have.add(+m[0]); } else if(o&&typeof o==='object') for(const k in o) w(o[k]); })(JSON.parse(E2));
      if(/\(1\/foe\)/.test(txt)) have.add(1);
      const miss=nums.filter(n=>!have.has(n)); if(miss.length) badNum.push(row.no+' misses '+miss.join()); } });
  ok(BONDS.every(r=>FX[r.no]&&FX[r.no].rider&&FX[r.no].rider.effects.length>0)&&Object.keys(FX).length===45,'45 riders: one effect list for each pair');
  ok(!badRN.length,'every rider runs in a real Tag Team at Bond II, both ways round, without an error: '+J(badRN.slice(0,3)));
  ok(!badR.length,'each rider does what the spec prints: '+J(badR.slice(0,40))+' ('+badR.length+' off)');
  ok(!badRB.length,'Bond I has no rider: '+J(badRB.slice(0,3)));
  ok(!badRI.length,'the rider is the same at Bond III as at Bond II: '+J(badRI.slice(0,3)));
  ok(!badNum.length,'every number printed in a rider is in its effects: '+J(badNum.slice(0,5)));
  ok(!/[—–]/.test(J(STS.bd_def_d20)+J(STS.bd_nododge)+J(STS.bd_lock)+J(STS.bd_nocharge)+J(STS.bd_pepmark)+J(STS.bd_crit)),'the rider statuses carry no dash in their words');
  // a rider's gauge gain is allowed (pairs 2 and 10 print +10%) and nothing else adds to the gauge: the Tag Team at Bond II adds only a rider gain
  noCrit(()=>{ const g=[]; for(const row of BONDS) { const X=RUN(row,2,0); const gains=X.r.beats.filter(b=>b.t==='ruckus'&&b.n>0); if(gains.some(b=>b.why!=='rider')||(gains.length>0)!==[2,10].includes(row.no)) g.push(row.no+' '+J(gains.map(b=>b.why+b.n))); }
    ok(!g.length,'only the riders of pairs 2 and 10 add to the gauge, and their gain is tagged rider: '+J(g.slice(0,3))); });
  // pair 13's reflective shields: a monster's hit on a shielded partner is thrown back at 30% of what the shield soaked
  noCrit(()=>{ const X=RUN(BONDS[12],2,0),F=X.F,u=X.u,f=X.f0; f.hp=f.maxHp; f.shields=[]; const sh0=SHT(u),c={F,actor:f,src:f,beats:[],g:'pre',soak:{},lost:{}}; G('b3Hurt')(F,c,u,200,{src:f.key,flavor:'clobber'});
    ok(sh0>0&&near2(f.maxHp-f.hp,Math.round(Math.min(200,sh0)*.30),1.5)&&c.beats.some(b=>b.t==='hit'&&b.reflect&&b.tgt===f.key),'a hit of 200 on a reflective shield loses the monster 30% of what the shield soaked: '+(f.maxHp-f.hp)); });
  // pair 22's follow-up is a free Basic with ONE hit (Rose's Basic hits twice on its own turn)
  noCrit(()=>{ const X=RUN(BONDS[21],2,0),F=X.F,rose=X.F.party.find(q=>q.id==='rose'),hits=r=>r.beats.filter(b=>b.t==='hit'&&b.tgt==='f0'&&!b.splash).length;
    const r=G('b3Act')(F,rose,rose.basic,'f0'); const Y=RUN(BONDS[21],1,0); Y.F.grant=null; const r2=G('b3Act')(Y.F,Y.F.party.find(q=>q.id==='rose'),rose.basic,'f0');
    ok(r.ok&&r2.ok&&hits(r)===1&&hits(r2)===2,'Rose takes the free follow-up as a Basic that hits once; the same Basic on her own turn hits twice: '+J([r.ok,hits(r),hits(r2)])); });
  // a charge-up marked noInterrupt is not cancelled by pair 45's rider
  noCrit(()=>{ const X=RUN(BONDS[44],2,0,{noInt:true}); ok(X.f0.charge&&X.f0.charge.noInterrupt===true&&/dazzled/.test(X.post.st.f0),'a wind-up marked noInterrupt stays wound up when a rider cancels charge-ups (the rest of the rider still runs)'); });
  { const keys=(o,acc)=>{ if(o&&typeof o==='object') for(const k of Object.keys(o)) { acc.push(k); keys(o[k],acc); } return acc; };
    const slots=new Set(Object.values(SK).map(s=>s.slot)),rk=keys(R,[]);
    ok(![...slots].some(x=>/^(topper|finisher)/i.test(x))&&!rk.some(k=>/^(topper|finisher)/i.test(k)),'no topper or finisher slot is left in the skill slots or the rules (N4): slots '+[...slots].join()); }
  // ---------- 7. Part c: the 45 Super Tag Team auras ----------
  // Every pair is spent as a Super Tag Team in the same fight as section 6 (RUN with kind 'full'), at each Bond rank, in both orders. What the aura puts on whom, for how long and with which numbers is read off the statuses;
  // what the casts do (heals, shields, statuses on the monsters) is compared with the same spend with the pair's row taken out (noRider also removes the aura).
  // The numbers below are the spec's own: Bond I and II print one value, Bond III the printed one or half again as big (banker's rounding, as the spec's v12.2 lines do).
  const AM={
    1:[['a','cost',-1,-2],['a','crit',.15,.25]], 2:[['a','spd',.20,.30]], 3:[['a','out',.15,.22],['a','reduce',.10,.15]], 4:[['a','reduce',.30,.45]],
    6:[['a','eva',.25,.35],['a','atk',.20,.30]], 7:[['a','moveRec',-.20,-.30]], 8:[['a','def',.25,.38]], 9:[['a','crit',.20,.30]], 10:[['a','spd',.20,.30],['a','critDmg',.15,.22]],
    12:[['a','reduce',.25,.38]], 13:[['a','out',.25,.38],['a','spd',.20,.30]], 15:[['a','out',.25,.35]], 17:[['f','critTaken',.20,.30],['f','spd',-.20,-.30]],
    19:[['f','out',-.30,-.45],['f','taken',.25,.38]], 20:[['a','moveRec',-.15,-.22]], 21:[['a','eva',.20,.30]], 22:[['a','moveRec',-.25,-.38]], 23:[['a','out',.20,.30]],
    25:[['a','reduce',.30,.45]], 27:[['a','out',.15,.22],['a','reduce',.10,.15]], 28:[['a','cost',-1,-2],['a','moveRec',-.25,-.38]], 29:[['a','def',.25,.38],['a','out',.25,.38]],
    31:[['a','out',.25,.38]], 33:[['a','def',.20,.30],['a','spd',.20,.30]], 34:[['a','reduce',.35,.50]], 35:[['a','crit',.25,.35]], 36:[['a','spd',.25,.38],['a','eva',.25,.38]],
    37:[['a','moveRec',-.25,-.35]], 40:[['a','atk',.20,.30],['a','spd',.20,.30]], 41:[['f','taken',.25,.38]], 42:[['a','critDmg',.30,.45]], 43:[['a','atk',.20,.30]], 45:[['a','out',.25,.38]]
  };
  // statuses that last 3 rounds at Bond III (an on or off effect with no printed length), by pair and status letter; every other aura status lasts 2 rounds (pair 45's on the monsters: 1 turn)
  const THREE=new Set(['2b','4b','10b','25b','35a','42a']);
  // what the Super Tag Team does at once, [heal share, shield share II, shield share III] and statuses on every monster, [id, turns]
  const CH={3:[.35,.20,.30],11:[.25],18:[.35],22:[.25],27:[.30],28:[.25],30:[.40],44:[.30]},CS={3:1,21:[.25,.35],25:[.25,.35]};
  const CF={4:[/toasty/],8:[/bd_def_d25:2/],13:[/dazzled/,/toasty/],15:[/bd_atk_d25:2/,/bd_def_d25:2/],18:[/toasty/],28:[/bd_noaoe:1/],30:[/drenched/],33:[/bd_atk_d25:2/,/slow:2/],43:[/bd_atk_d25:2/,/bd_def_d25:2/]};
  const auIds=(x,no,rank)=>Object.keys(x.st).filter(id=>id.startsWith('au'+no+(rank>=3?'c':'a'))&&/^au\d+[ac][a-h]$/.test(id));
  const allAu=x=>Object.keys(x.st).filter(id=>/^au\d+[ac][a-h]$/.test(id));
  const modsOf=ids=>ids.flatMap(id=>STS[id].mods.map(m=>m.stat+':'+Math.round(m.v*1e6)/1e6)).sort();
  const hlc=(X,B,id,pct)=>{ const want=Math.min(X.pre.mhp[id]*pct*K(X),X.pre.mhp[id]-B.post.hp[id]+(B.post.hp[id]-B.post.hp[id])); return near2(gain(X,B,id),Math.min(want,X.pre.mhp[id]-B.post.hp[id]),1.01); };
  const badA=[],badAN=[],badAD=[],badAC=[],badAX=[],badAO=[];
  noCrit(()=>{ for(const row of BONDS) for(const flip of [0,1]) for(const rank of [1,2,3]) { const tag=row.no+' '+row.a+'+'+row.b+(flip?' (flipped)':'')+' r'+rank,ix=rank>=3?1:0;
    try {
      const X=RUN(row,rank,flip,{kind:'full'}),B=RUN(row,rank,flip,{kind:'full',noRider:true});
      if(!(X.r.ok&&B.r.ok)) { badAN.push(tag+' refused: '+(X.r.why||B.r.why)); continue; }
      const AU=FX[row.no].aura,want=AM[row.no]||[],fam=X.F.party,foes=X.F.foes;
      // who wears which aura status: the family (a), every monster (f), or only the Back-row monsters (41)
      const famIds=fam.map(x=>auIds(x,row.no,rank)),foeIds=foes.map(x=>auIds(x,row.no,rank));
      const wantF=want.filter(w=>w[0]==='f').map(w=>w[1]+':'+Math.round(w[2+ix]*1e6)/1e6).sort(),wantA=want.filter(w=>w[0]==='a').map(w=>w[1]+':'+Math.round(w[2+ix]*1e6)/1e6).sort();
      if(!famIds.every(L=>J(modsOf(L))===J(wantA))) badA.push(tag+' family mods '+J(modsOf(famIds[0]))+' want '+J(wantA));
      const foeOk=row.no===41?[foeIds[0],foeIds[1]].every(L=>!L.length)&&J(modsOf(foeIds[2]))===J(wantF):foeIds.every(L=>J(modsOf(L))===J(wantF));
      if(!foeOk) badA.push(tag+' monster mods '+J(foeIds.map(modsOf))+' want '+J(wantF));
      // every aura status of the pair is there on everyone it is for, and nothing of another pair or of the other rank
      const own=new Set(AU[ix?'st3':'st'].map(e=>e.id)),sides=Object.fromEntries(AU[ix?'st3':'st'].map(e=>[e.id,e.to]));
      for(const x of X.F.units) { const have=allAu(x),isFam=x.side==='party',back=ROW(X.F,x)==='back';
        const should=[...own].filter(id=>sides[id]==='allies'?isFam:(sides[id]==='foes'?!isFam:(sides[id]==='backFoes'?!isFam&&x.key===foes[2].key:false)));
        if(J(have.sort())!==J(should.sort())) badAX.push(tag+' '+(isFam?x.id:x.key)+' wears '+J(have)+' want '+J(should)); }
      // lasting: 2 rounds (3 at Bond III for the on or off effects the spec gives no length), 1 turn for pair 45's
      for(const x of X.F.units) for(const id of allAu(x)) { const S=STS[id],letter=id.slice(-1),n=x.st[id].n,wantN=row.no===45&&S.kind==='debuff'?1:(rank>=3&&THREE.has(row.no+letter)?3:2),unit=row.no===45&&S.kind==='debuff'?'turn':'round';
        if(n!==wantN||S.dur.unit!==unit) badAD.push(tag+' '+id+' lasts '+n+' '+S.dur.unit+' want '+wantN+' '+unit); }
      // the casts
      const hp=CH[row.no],sp=CS[row.no]===1?[hp[1],hp[2]]:CS[row.no];
      for(const q of fam) { if(hp&&!hlc(X,B,q.id,hp[0])) badAC.push(tag+' heal '+q.id+' '+gain(X,B,q.id));
        if(sp) { const mh=X.pre.mhp[q.id],cap=Math.round(mh*R.caps.shield),w=Math.min(mh*sp[ix]*K(X),cap),got=X.post.sh[q.id]-B.post.sh[q.id];   // a shield stops at 40% of Max HP; Deedee's own Trait turns healing past full into one more shield
          if(!(q.id==='deedee'&&hp?got>=w-1.01&&got<=Math.min(cap,w+mh*.25)+1.01:near2(got,w))) badAC.push(tag+' shield '+q.id+' '+got+' want '+w); }
        if(!hp&&!sp&&gain(X,B,q.id)>1&&!(row.no===44)) badAC.push(tag+' healed '+q.id+' with no heal printed'); }
      if(CF[row.no]) for(const f of foes) for(const re of CF[row.no]) if(!re.test(X.post.st[f.key])) badAC.push(tag+' '+f.key+' lacks '+re);
      if(row.no===27) for(const f of foes) if(B.post.pips[f.key]-X.post.pips[f.key]!==2) badAC.push(tag+' pips '+f.key+' '+(B.post.pips[f.key]-X.post.pips[f.key]));
      if(!X.r.beats.some(b=>b.t==='aura'&&b.pair===row.no&&b.rank===rank)) badAO.push(tag+' no aura beat');
      // Bond I is Bond II (same statuses, different title and multiplier)
    } catch(e) { badAN.push(tag+' threw '+e.message); } } });
  ok(Object.keys(FX).every(n=>FX[n].aura&&FX[n].aura.st.length>0&&FX[n].aura.st3.length>0)&&Object.keys(FX).length===45,'45 auras: one list of statuses for Bond I and II and one for Bond III on every pair');
  ok(!badAN.length,'every aura runs in a real Super Tag Team at every rank, both ways round, without an error: '+J(badAN.slice(0,3)));
  ok(!badA.length,'every number of the aura mods is the spec\'s printed one, or half again as big at Bond III (banker\'s rounding): '+J(badA.slice(0,6))+' ('+badA.length+' off)');
  ok(!badAX.length,'the aura goes on the family, on every monster, or only on the Back-row monsters, as the spec says, and no other pair\'s statuses come with it: '+J(badAX.slice(0,4)));
  ok(!badAD.length,'an aura lasts 2 rounds (3 for an on or off effect at Bond III; 1 turn for pair 45\'s disabling): '+J(badAD.slice(0,4)));
  ok(!badAC.length,'what the Super Tag Team does at once (heals, shields, statuses on every monster) is the spec\'s: '+J(badAC.slice(0,6))+' ('+badAC.length+' off)');
  ok(!badAO.length,'the aura is announced as a beat: '+J(badAO.slice(0,3)));

  // ---------- 7b. What each aura does once it is on ----------
  // The fight is the one above, after the spend; then a monster hits a family member, a family member acts, or a turn starts, and the effect is read off the beats and the units.
  const AUR=(no,rank,o)=>RUN(BONDS[no-1],rank,0,Object.assign({kind:'full'},o||{})),ixOf=rank=>rank>=3?1:0,Pk=(rank,a,b)=>rank>=3?b:a;
  const mkSk=(id,o)=>{ SK[id]=Object.assign({id,vibe:'tom_flier',slot:'s1',name:id,pep:0,flavor:['clobber'],power:'standard',hits:1,target:'foe',tags:[],composure:0,effects:[{op:'damage'}]},o); return id; };
  const TSK=[]; for(const fl of ['clobber','sizzle','drench','razzle','racket']) TSK.push(mkSk('au_t_'+fl,{flavor:[fl]}));
  mkSk('au_t_multi',{hits:3}); mkSk('au_t_two',{flavor:['drench','clobber']}); mkSk('au_t_all',{target:'all_foes',flavor:['racket']});
  mkSk('au_t_basic',{slot:'basic',vibe:undefined}); mkSk('au_t_sup',{power:0,effects:[],target:'ally',flavor:['support'],hits:0});
  const sk=(F,u,id,tgt)=>{ u.pep=Math.max(u.pep,9); F.acting=u; u.wait=0; return G('b3Act')(F,u,id,tgt); };
  const foeHit=(F,f,t,o)=>{ o=o||{}; const beats=[],tags=o.tags||['melee'],A=(f.D.acts.find(a=>a.power>0)||{}),S={id:'au_hit',name:'Test hit',flavor:[o.flavor||'clobber'],power:o.power!=null?o.power:A.power,hits:1,target:'foe',effects:[]},
      c={F,actor:f,src:f,skill:S,rec:100,targets:[t],hit:[],beats,g:'pre',detonated:{},reacted:{},tags,outExtra:{},ledger:{}};
    G('b3Fire')(F,'actionDeclared',{src:f,g:'pre',c},beats); G('b3DamageOp')(F,c,{}); c.g='post'; G('b3KoCheck')(F,c); G('b3PayLedger')(F,c); G('b3RunReactions')(F,beats); return {c,beats}; };
  const foeFx=(F,f,t,effects)=>{ const beats=[],c={F,actor:f,src:f,skill:null,rec:100,tgt:t,targets:[t],hit:[t],beats,g:'post',detonated:{},reacted:{},tags:['melee'],outExtra:{},ledger:{}}; G('b3RunEffects')(F,c,effects); return beats; };
  const full=(F,weak)=>{ for(const q of F.party) { q.hp=q.maxHp=Math.max(q.maxHp,500); q.pep=5; if(!weak) q.atk*=30; } for(const f of F.foes) { f.hp=f.maxHp=99999; f.mods=(f.mods||[]).filter(m=>m.stat!=='eva'); clearFoe(f); } };   // strong family (so a chip is more than 1) and monsters that cannot dodge
  const dmgOn=(beats,k)=>beats.filter(b=>b.t==='hit'&&b.tgt===k&&!b.splash).reduce((s,b)=>s+b.dmg,0),hitsOn=(beats,k)=>beats.filter(b=>b.t==='hit'&&b.tgt===k&&!b.splash);
  const clearFoe=(f)=>{ for(const id of ['mend','jitter_shake','guard_stance']) delete f.st[id]; f.shields=[]; };
  const badB=[]; const NB=(tag,c,what)=>{ if(!c) badB.push(tag+': '+what); };

  // 2: every hit of a multi-hit move adds a Racket and a Razzle chip, half of 15% (22%) of the hit each
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(2,rank),F=X.F,rose=F.party.find(q=>q.id==='rose'),tag='pair 2 r'+rank; full(F); const r=sk(F,rose,rose.basic,'f0'),hs=hitsOn(r.beats,'f0'),ch=r.beats.filter(b=>b.t==='hit'&&b.splash&&b.tgt==='f0');
      NB(tag,hs.length===2&&ch.length===4,'2 hits and 4 chips, got '+hs.length+' and '+ch.length+' '+J(r.beats.filter(b=>b.t==='hit'||b.t==='miss'||b.t==='swing').map(b=>[b.t,b.tgt,b.dmg,b.splash,b.why])));
      NB(tag,ch.filter(b=>b.flavor==='racket').length===2&&ch.filter(b=>b.flavor==='razzle').length===2,'two Racket and two Razzle chips');
      NB(tag,hs.length===2&&ch.length===4&&ch.every((b,i)=>near2(b.dmg,hs[Math.floor(i/2)].dmg*Pk(rank,.15,.22)/2,Math.max(1.01,hs[0].dmg*.02))),'each chip is half of '+Pk(rank,15,22)+'% of the hit: '+J(ch.map(b=>b.dmg))+' of '+J(hs.map(b=>b.dmg))); } });
  // 4: a melee hit on a family member is answered with a light Clobber hit, once a round for each of them; a thrown hit is not answered
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(4,rank),F=X.F,[u,p,t3]=F.party,tag='pair 4 r'+rank; full(F);
      const mine=b=>b.t==='hit'&&b.tgt==='f0'&&b.src===t3.key;
      const a1=foeHit(F,X.f0,t3,{tags:['melee']}),a2=foeHit(F,X.f0,t3,{tags:['melee']}),a3=foeHit(F,X.f0,p,{tags:['projectile']}),a4=foeHit(F,X.f0,p,{tags:['melee']});
      NB(tag,a1.beats.filter(mine).length===1&&a1.beats.find(mine).flavor==='clobber'&&a1.beats.find(mine).dmg>0,'a melee hit is answered once with a Clobber hit: '+a1.beats.filter(mine).length);
      NB(tag,a2.beats.filter(mine).length===0,'not twice in a round'); NB(tag,a3.beats.filter(b=>b.t==='hit'&&b.tgt==='f0'&&b.src===p.key).length===0,'a thrown hit is not answered');
      NB(tag,a4.beats.filter(b=>b.t==='hit'&&b.tgt==='f0'&&b.src===p.key).length===1,'the next family member is answered once '+J(a4.beats.map(b=>[b.t,b.src,b.tgt,b.dmg,b.why]))); } });
  // 5: shields throw back 30% (45%) of what they soak; a Detonation refunds 2 (3) Pep once a round, inside the 3 a round cap
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(5,rank),F=X.F,t3=X.t3,f=X.f0,tag='pair 5 r'+rank; full(F); ASH(F,t3,1000,{src:t3}); const sh0=SHT(t3),h0=f.hp; const a=foeHit(F,f,t3,{power:200});
      const soaked=sh0-SHT(t3); NB(tag,soaked>0&&near2(h0-f.hp,Math.round(soaked*Pk(rank,.30,.45)),1.5),'the monster loses '+Pk(rank,30,45)+'% of the '+soaked+' soaked: '+(h0-f.hp)); } });
  // 5 (second half): the Detonation refund, once a round, inside the 3-a-round cap (a Detonation itself gives 1)
  const det=(X,m)=>{ const F=X.F,f=X.f0; full(F); AS(F,f,'toasty',{src:m}); m.pepRound=0; m.pep=5; F.acting=m; m.wait=0; const r=G('b3Act')(F,m,'au_t_drench','f0'); return {r,pep:m.pep}; };
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(5,rank),B=AUR(5,rank,{noRider:true}),tag='pair 5 r'+rank,m=X.t3,mb=B.t3;
      const x=det(X,m),b=det(B,mb); const gotD=x.r.beats.some(q=>q.t==='detonate'); const left=R.pep.refundCap-R.pep.detonation;
      NB(tag,gotD&&x.pep-b.pep===Math.min(Pk(rank,2,3),left),'a Detonation refunds '+Pk(rank,2,3)+' Pep inside the cap: '+(x.pep-b.pep));
      const x2=det(X,X.p); NB(tag,x2.pep-5===R.pep.detonation,'and only once a round: '+(x2.pep-5)); } });
  // 8: one extra Composure pip shaved on a hit, once a round (twice at Bond III)
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(8,rank),F=X.F,tag='pair 8 r'+rank; full(F); const f=X.f0,p0=f.pips; for(const q of F.party) sk(F,q,'au_t_clobber','f0'); NB(tag,p0-f.pips===Pk(rank,1,2),'pips shaved in a round of three hits: '+(p0-f.pips)+' want '+Pk(rank,1,2)); } });
  // 9: the monsters' Resistances step down one tier (a resisted hit is a neutral one)
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(9,rank),B=AUR(9,rank,{noRider:true}),tag='pair 9 r'+rank; const dm=Y=>{ full(Y.F); Y.f0.resists=['clobber']; return dmgOn(sk(Y.F,Y.t3,'au_t_clobber','f0').beats,'f0'); }; const x=dm(X),b=dm(B);
      NB(tag,x>0&&near2(x,b/R.resist,Math.max(1.5,b/R.resist*.02)),'a resisted Clobber is neutral: '+x+' vs '+b+' resisted (x'+R.resist+')'); } });
  // 10: nobody is pushed back on the turn bar
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(10,rank),B=AUR(10,rank,{noRider:true}),tag='pair 10 r'+rank; const push=Y=>{ full(Y.F); const w=Y.t3.wait; foeFx(Y.F,Y.f0,Y.t3,[{op:'push',n:20,to:'target'}]); return Y.t3.wait-w; }; const x=push(X),b=push(B);
      NB(tag,x===0&&b>0,'a push of 20 moves them '+x+' with the aura and '+b+' without'); } });
  // 11: debuffs from the monsters do not land; 10% (15%) Max HP healed as a turn starts
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(11,rank),B=AUR(11,rank,{noRider:true}),tag='pair 11 r'+rank; const dz=Y=>{ full(Y.F); foeFx(Y.F,Y.f0,Y.t3,[{op:'status',id:'slow',n:2,to:'target'}]); return !!Y.t3.st.slow; };
      NB(tag,!dz(X)&&dz(B),'a Slow from a monster does not land with the aura, and does without it');
      const tick=Y=>{ const q=Y.p; q.hp=Math.round(q.maxHp*.5); const h0=q.hp,N=G('b3Next')(Y.F); return {who:N.unit&&N.unit.id,gain:q.hp-h0,mh:q.maxHp}; }; const x=tick(X),b=tick(B);
      NB(tag,x.who===X.p.id&&b.who===B.p.id&&near2(x.gain-b.gain,x.mh*Pk(rank,.10,.15)*MULT(X.p,'healGiven'),1.5),'a turn starts with a heal of '+Pk(rank,10,15)+'% Max HP: '+(x.gain-b.gain)+' of '+x.mh+' ('+x.who+')'); } });
  // 12: counters build twice as fast, area attacks do less
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(12,rank),B=AUR(12,rank,{noRider:true}),tag='pair 12 r'+rank;
      const cnt=Y=>{ full(Y.F); const q=Y.t3,id='au_t_ctr'; q.counterInfo[id]={name:'Test',max:9}; q.counters[id]=0; foeFx(Y.F,q,q,[{op:'counter',id,n:1,to:'self'}]); return q.counters[id]; };
      const x=cnt(X),b=cnt(B); NB(tag,x!=null&&b===1&&x===2,'a counter builds '+x+' with the aura and '+b+' without');
      const aoe=Y=>{ full(Y.F); return dmgOn(foeHit(Y.F,Y.f0,Y.t3,{tags:['aoe']}).beats,Y.t3.key); }; const xa=aoe(X),ba=aoe(B);
      NB(tag,near2(xa/ba,1-Pk(rank,.25,.38),.04),'an area attack does '+Pk(rank,75,62)+'% of its damage: '+xa+' of '+ba); } });
  // 13: shielded allies hit harder with Sizzle, Drench and Razzle and are faster
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(13,rank),F=X.F,t3=X.t3,tag='pair 13 r'+rank; full(F); clearFoe(X.f0);
      const spd0=stat(t3,'spd'),out=(fl)=>G('b3OutMult')(t3,{},{F,c:{skill:SK.au_t_clobber},a:t3,t:X.f0,fl,skill:SK.au_t_clobber}); const o0={sizzle:out('sizzle'),drench:out('drench'),razzle:out('razzle'),clobber:out('clobber')};
      ASH(F,t3,100,{src:t3}); const sp=stat(t3,'spd')/spd0;
      NB(tag,near2(sp,1+Pk(rank,.20,.30),.001),'a shielded ally is '+Pk(rank,20,30)+'% faster: x'+sp);
      for(const fl of ['sizzle','drench','razzle']) NB(tag,near2(out(fl)/o0[fl],1+Pk(rank,.25,.38),.001),fl+' hits deal +'+Pk(rank,25,38)+'% while shielded: x'+out(fl)/o0[fl]);
      NB(tag,near2(out('clobber')/o0.clobber,1,.001)&&o0.sizzle===o0.clobber&&o0.drench===o0.clobber,'a Clobber hit, or a hit with no shield, gets nothing'); } });
  // 14: dodging or critting refunds 1 Pep and pulls the one who did it 15 (22) ticks forward, once a round for the whole family
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(14,rank),F=X.F,[u,p,t3]=F.party,tag='pair 14 r'+rank; full(F); F.round=Math.max(F.round,1); for(const q of F.party) { q.pepRound=0; q.pulls=0; q.wait=60; }
      const dodge=(q)=>{ const beats=[],pep=q.pep,w=q.wait; G('b3Fire')(F,'dodge',{src:X.f0,tgt:q,g:'pre'},beats); return {pep:q.pep-pep,pull:w-q.wait}; };
      const d1=dodge(t3),d2=dodge(p); NB(tag,d1.pep===1&&near2(d1.pull,Pk(rank,15,22),.01),'a dodge refunds 1 Pep and pulls '+Pk(rank,15,22)+': '+J(d1)); NB(tag,d2.pep===0&&d2.pull===0,'the second one in the round does nothing: '+J(d2));
      F.round++; for(const q of F.party) { q.pepRound=0; q.pulls=0; }
      const crit=(Z)=>{ R.crit.rate=Z?9:-9; const Y=AUR(14,rank),G2=Y.F; full(G2); G2.round=Math.max(G2.round,1); for(const q of G2.party) { q.pepRound=0; q.pulls=0; } const q=Y.t3,pep0=q.pep; q.pep=5; const r=sk(G2,q,'au_t_clobber','f0'); return {w:q.wait,crit:r.beats.some(b=>b.t==='hit'&&b.crit),pep:q.pep}; };
      const c1=crit(true),c0=crit(false); R.crit.rate=-9;
      NB(tag,c1.crit&&!c0.crit&&near2(c0.w-c1.w,Pk(rank,15,22),.01)&&c1.pep-c0.pep===1,'a crit pulls the one who landed it '+Pk(rank,15,22)+' ticks off the wait that turn sets and refunds 1 Pep: '+J([c1,c0])); } });
  // the turn after the spend: the next family member's turn starts (their Pep and HP at that moment, with the aura and without it)
  const turnTick=(Y,who)=>{ const q=who?Y.F.party.find(z=>z.id===who):Y.p; q.hp=Math.round(q.maxHp*.5); q.pep=3; q.pepRound=0; const h0=q.hp,pe0=q.pep,N=G('b3Next')(Y.F); return {who:N.unit&&N.unit.id,gain:q.hp-h0,pep:q.pep-pe0,mh:q.maxHp,q}; };
  // 15: a Skill used right after another family member's turn deals +25% (+35%); a Basic, or a Skill after a monster's turn, does not
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(15,rank),F=X.F,[u,p]=F.party,tag='pair 15 r'+rank; full(F); const out=(S,prev)=>{ F.turnLog=[prev,p.key]; return G('b3OutMult')(p,{},{F,c:{skill:S},a:p,t:X.f0,fl:'clobber',skill:S}); };
      const o0=out(SK.au_t_clobber,X.f0.key),o1=out(SK.au_t_clobber,u.key),ob=out(SK.au_t_basic,u.key);
      NB(tag,near2(o1/o0,1+Pk(rank,.25,.35),.001)&&near2(ob/o0,1,.001),'a Skill right after an ally deals +'+Pk(rank,25,35)+'%, after a monster or as a Basic it does not: '+J([o1/o0,ob/o0])); } });
  // 16: Razzle and Clobber hits arc 30% (45%) of the hit as splash to the monsters beside the target; Sizzle does not
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(16,rank),F=X.F,t3=X.t3,tag='pair 16 r'+rank; full(F);
      for(const [fl,want] of [['razzle',true],['clobber',true],['sizzle',false]]) { const r=sk(F,t3,'au_t_'+fl,'f0'),h=hitsOn(r.beats,'f0')[0],sp=r.beats.filter(b=>b.t==='hit'&&b.splash&&b.flavor===fl&&b.tgt!=='f0');
        NB(tag,want?sp.length>=1&&sp.every(b=>near2(b.dmg,h.dmg*Pk(rank,.30,.45),Math.max(1.5,h.dmg*.02))):!sp.length,fl+' arcs '+(want?Pk(rank,30,45)+'%':'nothing')+': '+J(sp.map(b=>[b.tgt,b.dmg]))+' of '+h.dmg); } } });
  // 17: the monsters take +20% (+30%) crit chance against them and have 20% (30%) less Speed
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(17,rank),B=AUR(17,rank,{noRider:true}),tag='pair 17 r'+rank; full(X.F); full(B.F); const q=X.t3,qb=B.t3;
      const cc=(Y,z)=>G('b3CritChance')(z,Y.f0,{},{F:Y.F,c:{},a:z,t:Y.f0,fl:'clobber'}); const d=cc(X,q)-cc(B,qb),s=stat(X.f0,'spd')/stat(B.f0,'spd');
      NB(tag,near2(d,Pk(rank,.20,.30),.001)&&near2(s,1-Pk(rank,.20,.30),.001),'crit chance against them +'+Pk(rank,20,30)+'%, Speed x'+s+': '+d); } });
  // 18: a hit that would knock someone out leaves them on 1 HP (twice at Bond III); +1 Pep (and 10% HP at Bond III) as a turn starts
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(18,rank),F=X.F,t3=X.t3,tag='pair 18 r'+rank; full(F); const seq=[]; for(let i=0;i<3;i++) { foeHit(F,X.f0,t3,{power:1e6}); seq.push(t3.ko?'ko':t3.hp); if(t3.ko) break; }
      NB(tag,J(seq)===J(Pk(rank,[1,'ko'],[1,1,'ko'])),'fatal hits leave 1 HP '+Pk(rank,1,2)+' time(s): '+J(seq));
      const Y=AUR(18,rank),Bc=AUR(18,rank,{noRider:true}),x=turnTick(Y),b=turnTick(Bc); NB(tag,x.who===Y.p.id&&x.pep-b.pep===1&&(rank>=3?near2(x.gain-b.gain,x.mh*.10*MULT(Y.p,'healGiven'),1.5):x.gain===b.gain),'a turn starts with +1 Pep'+(rank>=3?' and 10% HP':'')+': '+J([x.pep-b.pep,x.gain-b.gain])); } });
  // 19: a monster below half its Composure deals 30% (45%) less and takes 25% (38%) more
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(19,rank),F=X.F,f=X.f0,tag='pair 19 r'+rank; full(F); const m=()=>[G('b3OutMult')(f,{},{F,c:{},a:f,t:X.t3,fl:'clobber'}),G('b3TakenMult')(f,0,{F,c:{},a:X.t3,t:f,fl:'clobber'})];
      f.pips=8; const hi=m(); f.pips=3; const lo=m(); f.pips=4; const mid=m();
      NB(tag,near2(lo[0]/hi[0],1-Pk(rank,.30,.45),.001)&&near2(lo[1]/hi[1],1+Pk(rank,.25,.38),.001)&&near2(mid[0]/hi[0],1,.001),'below half: x'+lo[0]/hi[0]+' dealt, x'+lo[1]/hi[1]+' taken; at exactly half nothing: x'+mid[0]/hi[0]); } });
  // 20: a Basic hits one more time at 35% (52%) power
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(20,rank),B=AUR(20,rank,{noRider:true}),tag='pair 20 r'+rank; const go=Y=>{ full(Y.F); const q=Y.F.party.find(z=>z.id==='rose'); return hitsOn(sk(Y.F,q,q.basic,'f0').beats,'f0').map(b=>b.dmg); }; const x=go(X),b=go(B);
      NB(tag,b.length===2&&x.length===3&&x[0]===b[0]&&near2(x[2],b[0]*Pk(rank,.35,.52),1.5),'Rose\'s Basic hits '+b.length+' times, with the aura '+x.length+', the extra at '+Pk(rank,35,52)+'%: '+J(x)+' vs '+J(b)); } });
  // every plain stat number in the real functions: the same unit with the aura and without it (the pair's row taken out)
  const FN={ spd:(Y,q)=>stat(q,'spd'), atk:(Y,q)=>stat(q,'atk'), def:(Y,q)=>stat(q,'def'),
    crit:(Y,q)=>G('b3CritChance')(q,Y.f0,{},{F:Y.F,c:{},a:q,t:Y.f0,fl:'clobber'}), critDmg:(Y,q)=>G('b3Sum')(q,'critDmg',{F:Y.F,c:{},a:q,t:Y.f0,fl:'clobber'}),
    eva:(Y,q)=>G('b3Evasion')(q,false,{F:Y.F,c:{},a:Y.f0,t:q,fl:'clobber'}), reduce:(Y,q)=>G('b3TakenMult')(q,0,{F:Y.F,c:{},a:Y.f0,t:q,fl:'clobber'}),
    out:(Y,q)=>G('b3OutMult')(q,{},{F:Y.F,c:{skill:SK.au_t_clobber},a:q,t:Y.f0,fl:'clobber',skill:SK.au_t_clobber}), moveRec:(Y,q)=>G('b3MoveRec')(Y.F,q,SK.au_t_clobber), cost:(Y,q)=>G('b3Cost')(Y.F,q,Object.assign({},SK.au_t_clobber,{pep:3})) };
  const PLAIN={1:['cost','crit'],2:['spd'],3:['out','reduce'],4:['reduce'],6:['eva','atk'],7:['moveRec'],8:['def'],9:['crit'],10:['spd','critDmg'],21:['eva'],27:['out','reduce'],29:['def'],33:['def','spd'],35:['crit'],36:['spd','eva'],37:['moveRec'],40:['atk','spd'],42:['critDmg'],43:['atk']};
  noCrit(()=>{ for(const no of Object.keys(PLAIN)) for(const rank of [1,2,3]) { const X=AUR(+no,rank),B=AUR(+no,rank,{noRider:true}),tag='pair '+no+' r'+rank; full(X.F); full(B.F);
      for(const st of PLAIN[no]) { const w=AM[no].find(m=>m[1]===st),v=w[2+ixOf(rank)]; X.F.party.forEach((q,i)=>{ const x=FN[st](X,q),b=FN[st](B,B.F.party[i]);
        const good=st==='cost'?x===Math.max(1,3+v):['crit','critDmg','eva'].includes(st)?near2(x-b,v,.001):st==='reduce'?near2(x,1-Math.min(R.caps.reduction,(1-b)+v),.001):near2(x/b,1+v,.001);   // reductions add up (to the 60% cap), then the damage is what is left
        NB(tag,good,st+' of '+q.id+' is '+(v>0?'+':'')+Math.round(v*100)+'%: '+J([x,b])); }); } } });
  const selfFx=(F,q,effects)=>{ const beats=[],c={F,actor:q,src:q,skill:null,rec:100,tgt:q,targets:[q],hit:[],beats,g:'post',detonated:{},reacted:{},tags:[],outExtra:{},ledger:{}}; G('b3RunEffects')(F,c,effects); return beats; };
  const sp3=Object.assign({},SK.au_t_clobber,{pep:3}),sp4=Object.assign({},SK.au_t_clobber,{pep:4}),supp=Object.assign({},SK.au_t_sup,{pep:3});
  // 22: everyone is as fast as the fastest family member; Skills that cost 3 Pep or less recover 25% (38%) faster
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(22,rank),B=AUR(22,rank,{noRider:true}),tag='pair 22 r'+rank; const spd=X.F.party.map(q=>stat(q,'spd')),plain=X.F.party.map(q=>G('b3StatPlain')(q,'spd'));
      NB(tag,spd.every(v=>near2(v,Math.max(...plain),1e-6))&&Math.max(...plain)>Math.min(...plain),'every ally has the fastest Speed: '+J(spd)+' from '+J(plain));
      const mr=(Y,S)=>G('b3MoveRec')(Y.F,Y.t3,S); NB(tag,near2(mr(X,sp3)/mr(B,sp3),1-Pk(rank,.25,.38),.001)&&near2(mr(X,sp4)/mr(B,sp4),1,.001)&&near2(mr(X,SK.au_t_basic)/mr(B,SK.au_t_basic),1,.001),'a 3 Pep Skill recovers '+Pk(rank,25,38)+'% faster; a 4 Pep Skill and a Basic do not'); } });
  // 23: Clobber and Racket moves ignore shields and a Guard Stance and deal +20% (+30%); 2x against a Flustered monster
  noCrit(()=>{ ok(!!STS.flustered,'Flustered is a status (pair 23)'); for(const rank of [1,2,3]) { const pre=(F,m)=>{ AS(F,m.f1,'flustered',{src:m.u,n:2}); },X=AUR(23,rank,{pre}),B=AUR(23,rank,{pre,noRider:true}),tag='pair 23 r'+rank; const x1=hitsOn(X.r.beats,'f1')[0],b1=hitsOn(B.r.beats,'f1')[0],x0=hitsOn(X.r.beats,'f0')[0],b0=hitsOn(B.r.beats,'f0')[0];
      NB(tag,!!x1&&!!b1&&near2(x1.dmg/b1.dmg,2,.08)&&near2(x0.dmg/b0.dmg,1,.001),'the combo\'s hits do 2x to the Flustered monster and the usual to the other: '+J([x1&&x1.dmg,b1&&b1.dmg,x0&&x0.dmg,b0&&b0.dmg])); }
    for(const rank of [2,3]) { const tag='pair 23 r'+rank; const go=(fl,aura)=>{ const Y=AUR(23,rank,{noRider:!aura}); full(Y.F,true); const f=Y.f0; ASH(Y.F,f,40000,{src:Y.u}); AS(Y.F,f,'guard_stance',{src:Y.u,n:2}); const sh0=SHT(f),hp0=f.hp; sk(Y.F,Y.t3,'au_t_'+fl,'f0'); return {lost:hp0-f.hp,soaked:sh0-SHT(f)}; };
      const c=go('clobber',1),k=go('racket',1),z=go('sizzle',1),cb=go('clobber',0);
      NB(tag,c.lost>0&&c.soaked===0&&k.lost>0&&k.soaked===0&&z.lost===0&&z.soaked>0&&cb.lost===0,'Clobber and Racket go through a shield and a Guard Stance, Sizzle does not, and without the aura nothing gets through: '+J([c,k,z,cb]));
      const X=AUR(23,rank),B=AUR(23,rank,{noRider:true}); full(X.F,true); full(B.F,true);
      const out=(Y,fl,S)=>G('b3OutMult')(Y.t3,{},{F:Y.F,c:{skill:S},a:Y.t3,t:Y.f0,fl,skill:S}); const mk2=(fl)=>Object.assign({},SK['au_t_'+fl]);
      NB(tag,['clobber','racket'].every(fl=>near2(out(X,fl,mk2(fl))/out(B,fl,mk2(fl)),1+Pk(rank,.20,.30),.001))&&near2(out(X,'sizzle',mk2('sizzle'))/out(B,'sizzle',mk2('sizzle')),1,.001),'+'+Pk(rank,20,30)+'% for Clobber and Racket moves only'); } });
  // 24: heals 12% (18%) Max HP as a turn starts; every extra hit of a multi-hit move builds double Ruckus
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(24,rank),B=AUR(24,rank,{noRider:true}),tag='pair 24 r'+rank; const x=turnTick(X),b=turnTick(B);
      NB(tag,x.who===X.p.id&&near2(x.gain-b.gain,x.mh*Pk(rank,.12,.18)*MULT(X.p,'healGiven'),1.5),'a turn starts with a heal of '+Pk(rank,12,18)+'% Max HP: '+(x.gain-b.gain)+' of '+x.mh);
      const rk=Y=>{ full(Y.F); const q=Y.F.party.find(z=>z.id==='rose'); return sk(Y.F,q,q.basic,'f0').beats.filter(z=>z.t==='ruckus'&&z.why==='hits').map(z=>z.n); }; const xr=rk(X),br=rk(B);
      NB(tag,br.length===1&&xr.length===1&&xr[0]===br[0]*2,'a 2-hit Basic builds double Ruckus for its extra hit: '+J(xr)+' vs '+J(br)); } });
  // 25: area attacks do less to them, and a monster that hits one of them is set Toasty and Drenched, once a round for each
  const AOEFX={12:[.25,.38],25:[.30,.45]};
  noCrit(()=>{ for(const no of [12,25]) for(const rank of [2,3]) { const X=AUR(no,rank),B=AUR(no,rank,{noRider:true}),tag='pair '+no+' r'+rank; full(X.F); full(B.F); const tm=(Y,q,tags)=>G('b3TakenMult')(q,0,{F:Y.F,c:{tags},a:Y.f0,t:q,fl:'clobber'});
      X.F.party.forEach((q,i)=>{ const x=tm(X,q,['aoe']),b=tm(B,B.F.party[i],['aoe']); NB(tag,near2(x,1-Math.min(R.caps.reduction,(1-b)+AOEFX[no][ixOf(rank)]),.001)&&near2(tm(X,q,['melee']),tm(B,B.F.party[i],['melee']),.001),'area attacks do '+Math.round(AOEFX[no][ixOf(rank)]*100)+' points less, others do not: '+J([x,b])); }); } });
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(25,rank),F=X.F,[u,p,t3]=F.party,f=X.f0,tag='pair 25 r'+rank; full(F); const has=()=>!!f.st.toasty&&!!f.st.drenched,clr=()=>{ delete f.st.toasty; delete f.st.drenched; };
      foeHit(F,f,t3); const a=has(); clr(); foeHit(F,f,t3); const b=has(); foeHit(F,f,p); const c=has(); clr(); F.round++; foeHit(F,f,t3); const d=has();
      NB(tag,a&&!b&&c&&d,'the attacker is set Toasty and Drenched once a round for each of them: '+J([a,b,c,d])); } });
  // 26: healing past full HP becomes a shield (up to 40% Max HP) that throws 30% (45%) back; healing short of full does not
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(26,rank),F=X.F,q=X.t3,tag='pair 26 r'+rank; full(F); q.shields=[]; q.hp=q.maxHp; selfFx(F,q,[{op:'heal',pct:.20,to:'self'}]); const sh=q.shields[0],want=Math.min(Math.round(q.maxHp*R.caps.shield),Math.round(q.maxHp*.20*MULT(q,'healGiven')));
      NB(tag,!!sh&&sh.reflect===Pk(rank,.30,.45)&&near2(sh.amt,want,1.5),'healing past full becomes a '+Pk(rank,30,45)+'% reflective shield of the whole overheal: '+J(q.shields.map(h=>[h.amt,h.reflect]))+' want '+want);
      q.shields=[]; q.hp=Math.round(q.maxHp*.5); selfFx(F,q,[{op:'heal',pct:.20,to:'self'}]); NB(tag,q.shields.length===0,'a heal that stays short of full makes no shield'); } });
  // 27: +1 (+2) Pep when the aura ends, 2 rounds later
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(27,rank),F=X.F,tag='pair 27 r'+rank; full(F); const pep0=F.party.map(q=>q.pep),beats=[]; G('b3RoundStart')(F,beats); const mid=F.party.map(q=>q.pep),on=F.party.every(q=>allAu(q).length>0); G('b3RoundStart')(F,beats);
      NB(tag,on&&J(mid)===J(pep0)&&F.party.every((q,i)=>q.pep-pep0[i]===Pk(rank,1,2))&&F.party.every(q=>allAu(q).length===0),'the aura ends after 2 rounds and each ally gets '+Pk(rank,1,2)+' Pep then, not before: '+J([pep0,mid,F.party.map(q=>q.pep)])); } });
  // 28: Support Skills cost 1 (2) less Pep and recover 25% (38%) faster; area attacks of the monsters are locked for a turn
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(28,rank),B=AUR(28,rank,{noRider:true}),tag='pair 28 r'+rank; full(X.F); full(B.F);
      const cs=(Y,S)=>G('b3Cost')(Y.F,Y.t3,S),mr=(Y,S)=>G('b3MoveRec')(Y.F,Y.t3,S); NB(tag,cs(X,supp)===Math.max(1,3-Pk(rank,1,2))&&cs(X,sp3)===3&&near2(mr(X,supp)/mr(B,supp),1-Pk(rank,.25,.38),.001)&&near2(mr(X,sp3)/mr(B,sp3),1,.001),'Support Skills cost '+Pk(rank,1,2)+' less and recover '+Pk(rank,25,38)+'% faster, others do not: '+J([cs(X,supp),cs(X,sp3)]));
      NB(tag,!ACTOK(X.F,X.f0,{tags:['aoe'],hits:'all',when:{}})&&ACTOK(X.F,X.f0,{tags:['melee'],when:{}}),'the monsters cannot use an area attack this turn'); } });
  // 29: +25% (+38%) damage to a Drenched monster or one with no buff
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(29,rank),B=AUR(29,rank,{noRider:true}),tag='pair 29 r'+rank; full(X.F); full(B.F); AS(X.F,X.f0,'mend',{src:X.u,n:2}); AS(B.F,B.f0,'mend',{src:B.u,n:2}); AS(X.F,X.f2,'drenched',{src:X.u,n:2}); AS(X.F,X.f2,'mend',{src:X.u,n:2}); AS(B.F,B.f2,'drenched',{src:B.u,n:2}); AS(B.F,B.f2,'mend',{src:B.u,n:2});
      const out=(Y,t)=>G('b3OutMult')(Y.t3,{},{F:Y.F,c:{skill:SK.au_t_clobber},a:Y.t3,t,fl:'clobber',skill:SK.au_t_clobber}),r=(k)=>out(X,X.F.foes[k])/out(B,B.F.foes[k]);
      NB(tag,near2(r(0),1,.001)&&near2(r(1),1+Pk(rank,.25,.38),.001)&&near2(r(2),1+Pk(rank,.25,.38),.001),'+'+Pk(rank,25,38)+'% against a Drenched monster and one with no buff, nothing against a buffed one: '+J([r(0),r(1),r(2)])); } });
  // 30: blocks the next debuff (the next two at Bond III); +1 Pep (and a 10% shield at Bond III) as a turn starts
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(30,rank),B=AUR(30,rank,{noRider:true}),tag='pair 30 r'+rank; full(X.F); const seq=['slow','fatigue','blind'].map(id=>{ foeFx(X.F,X.f0,X.t3,[{op:'status',id,n:2,to:'target'}]); return !!X.t3.st[id]; });
      NB(tag,J(seq)===J(Pk(rank,[false,true,true],[false,false,true])),'the next '+Pk(rank,1,2)+' debuff(s) from a monster do not land: '+J(seq));
      const x=turnTick(AUR(30,rank)),b=turnTick(AUR(30,rank,{noRider:true})); const shx=SHT(x.q)-SHT(b.q);
      NB(tag,x.pep-b.pep===1&&(rank>=3?near2(shx,x.mh*.10*MULT(x.q,'healGiven'),1.5):shx===0),'a turn starts with +1 Pep'+(rank>=3?' and a 10% shield':'')+': '+J([x.pep-b.pep,shx])); } });
  // 31: no Slow, no pushback; Sizzle and Razzle hits deal +25% (+38%)
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(31,rank),B=AUR(31,rank,{noRider:true}),tag='pair 31 r'+rank; const dz=Y=>{ full(Y.F); foeFx(Y.F,Y.f0,Y.t3,[{op:'status',id:'slow',n:2,to:'target'}]); const w=Y.t3.wait; foeFx(Y.F,Y.f0,Y.t3,[{op:'push',n:20,to:'target'}]); return [!!Y.t3.st.slow,Y.t3.wait-w]; };
      const x=dz(X),b=dz(B); NB(tag,J(x)===J([false,0])&&b[0]===true&&b[1]>0,'Slow and a push do nothing with the aura: '+J([x,b]));
      const out=(Y,fl)=>G('b3OutMult')(Y.t3,{},{F:Y.F,c:{skill:SK['au_t_'+fl]},a:Y.t3,t:Y.f0,fl,skill:SK['au_t_'+fl]}); NB(tag,['sizzle','razzle'].every(fl=>near2(out(X,fl)/out(B,fl),1+Pk(rank,.25,.38),.001))&&near2(out(X,'clobber')/out(B,'clobber'),1,.001),'+'+Pk(rank,25,38)+'% for Sizzle and Razzle hits only'); } });
  // 32: a monster that hits an ally is bitten back for free at 1x (1.5x) power, once a round
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(32,rank),F=X.F,[u,p,t3]=F.party,f=X.f0,tag='pair 32 r'+rank; full(F); const std=hitsOn(sk(F,u,'au_t_clobber','f0').beats,'f0')[0].dmg,bite=a=>a.beats.filter(b=>b.t==='hit'&&b.tgt==='f0'&&b.src===u.key);
      const a1=foeHit(F,f,t3),a2=foeHit(F,f,p),b1=bite(a1),b2=bite(a2); F.round++; const a3=foeHit(F,f,t3),b3=bite(a3);
      NB(tag,b1.length===1&&b2.length===0&&b3.length===1&&near2(b1[0].dmg/std,Pk(rank,1,1.5)/R.power.standard,.05),'one free bite of '+Pk(rank,1,1.5)+'x power a round: '+J([b1.length,b2.length,b3.length])+' '+(b1[0]&&b1[0].dmg)+' vs '+std); } });
  // 34: front-row allies take 35% (50%) less; a Clobber hit shaves one extra Composure pip
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(34,rank),B=AUR(34,rank,{noRider:true}),tag='pair 34 r'+rank; full(X.F); full(B.F); X.t3.row='back'; B.t3.row='back'; const sm=(Y,q)=>G('b3Sum')(q,'reduce',{F:Y.F,c:{},a:Y.f0,t:q,fl:'clobber'});
      X.F.party.forEach((q,i)=>{ const d=sm(X,q)-sm(B,B.F.party[i]); NB(tag,near2(d,ROW(X.F,q)==='front'?Pk(rank,.35,.50):0,.001),q.id+' ('+ROW(X.F,q)+') takes '+(ROW(X.F,q)==='front'?Pk(rank,35,50):0)+'% less: '+d); });
      const go=(fl)=>{ const Y=AUR(34,rank); full(Y.F); const f=Y.f0,p0=f.pips; sk(Y.F,Y.t3,'au_t_'+fl,'f0'); return p0-f.pips; }; NB(tag,go('clobber')===1&&go('sizzle')===0,'a Clobber hit shaves one pip, a Sizzle hit none: '+J([go('clobber'),go('sizzle')])); } });
  // 35 and 42: attacks cannot miss, whatever the monster's Evasion or the attacker's accuracy (and the plain Crit numbers above)
  noCrit(()=>{ for(const no of [35,42]) for(const rank of [2,3]) { const tag='pair '+no+' r'+rank; const miss=(aura)=>{ const Y=AUR(no,rank,{noRider:!aura}); full(Y.F,true); Y.f0.mods.push({stat:'eva',kind:'au_t',v:.9}); Y.t3.mods.push({stat:'acc',kind:'au_t',v:-.5}); let n=0; for(let i=0;i<16;i++) n+=sk(Y.F,Y.t3,'au_t_clobber','f0').beats.filter(b=>b.t==='miss').length; return n; };
      const x=miss(true),b=miss(false); NB(tag,x===0&&b>0,'16 attacks against a dodgy monster miss '+x+' times with the aura and '+b+' without'); } });
  // 38: a Prime put on a monster arcs 30% (45%) of the hit as splash to the monsters beside it: Sizzle for Toasty, Razzle for the others
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(38,rank),F=X.F,t3=X.t3,tag='pair 38 r'+rank; full(F,true);
      for(const [fl,sf] of [['sizzle','sizzle'],['drench','razzle'],['razzle','razzle'],['clobber',null]]) { const r=sk(F,t3,'au_t_'+fl,'f0'),h=hitsOn(r.beats,'f0')[0],sp=r.beats.filter(b=>b.t==='hit'&&b.splash&&b.tgt!=='f0');
        NB(tag,sf?sp.length>=1&&sp.every(b=>b.flavor===sf&&near2(b.dmg,h.dmg*Pk(rank,.30,.45),Math.max(1.5,h.dmg*.03))):!sp.length,fl+' puts '+(sf?'a '+Pk(rank,30,45)+'% '+sf+' splash beside it':'nothing beside it')+': '+J(sp.map(b=>[b.tgt,b.flavor,b.dmg]))+' of '+h.dmg); delete X.f0.st.toasty; delete X.f0.st.drenched; delete X.f0.st.dazzled; } } });
  // 39: a Detonation builds +15% (+22%) extra Ruckus and refunds 1 (2) Pep to both partners (inside the cap)
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(39,rank),B=AUR(39,rank,{noRider:true}),tag='pair 39 r'+rank; const go=Y=>{ full(Y.F,true); for(const q of Y.F.party) { q.pepRound=0; q.pep=5; } const m=Y.t3; AS(Y.F,Y.f0,'toasty',{src:m}); Y.F.acting=m; m.wait=0; const rk0=Y.F.ruckus,r=G('b3Act')(Y.F,m,'au_t_drench','f0'); return {r,u:Y.u.pep,p:Y.p.pep,rk:Y.F.ruckus-rk0}; };
      const x=go(X),b=go(B),left=R.pep.refundCap; NB(tag,x.r.beats.some(z=>z.t==='detonate')&&x.u-b.u===Math.min(Pk(rank,1,2),left)&&x.p-b.p===Math.min(Pk(rank,1,2),left),'both partners get +'+Pk(rank,1,2)+' Pep: '+J([x.u-b.u,x.p-b.p]));
      const g=x.r.beats.filter(z=>z.t==='ruckus'&&z.why==='aura'); NB(tag,g.length===1&&g[0].n===Pk(rank,15,22)&&x.rk-b.rk===Pk(rank,15,22),'and builds +'+Pk(rank,15,22)+'% extra Ruckus: '+J(g.map(z=>z.n))+' '+(x.rk-b.rk)); } });
  // 40 (and 31): the Slow and Fatigue the monsters put on do not land
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(40,rank),B=AUR(40,rank,{noRider:true}),tag='pair 40 r'+rank; const dz=Y=>{ full(Y.F); foeFx(Y.F,Y.f0,Y.t3,[{op:'status',id:'slow',n:2,to:'target'},{op:'status',id:'fatigue',n:2,to:'target'},{op:'status',id:'blind',n:1,to:'target'}]); return [!!Y.t3.st.slow,!!Y.t3.st.fatigue,!!Y.t3.st.blind]; };
      NB(tag,J(dz(X))===J([false,false,true])&&J(dz(B))===J([true,true,true]),'Slow and Fatigue do not land, another debuff does: '+J(dz(X))); } });
  // 41: Back-row monsters lose the 20% Clobber cut and take +25% (+38%) Clobber and Razzle damage
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(41,rank),B=AUR(41,rank,{noRider:true}),tag='pair 41 r'+rank; const hit=(Y,fl)=>{ full(Y.F); const f=Y.f2; const r=sk(Y.F,Y.t3,'au_t_'+fl,'f2'); return {ok:r.ok,d:dmgOn(r.beats,'f2')}; };
      const c=[hit(X,'clobber'),hit(B,'clobber')],z=[hit(X,'razzle'),hit(B,'razzle')],s=[hit(X,'sizzle'),hit(B,'sizzle')],v=Pk(rank,.25,.38);
      NB(tag,c.every(q=>q.ok&&q.d>0)&&near2(c[0].d/c[1].d,(1+v)/(1-R.backRowClobber),.03)&&near2(z[0].d/z[1].d,1+v,.03)&&near2(s[0].d/s[1].d,1,.02),'a Back-row monster takes '+Pk(rank,25,38)+'% more Clobber and Razzle and no row cut: '+J([c.map(q=>q.d),z.map(q=>q.d),s.map(q=>q.d)])); } });
  // 43: one extra Composure pip on a hit on a Pet Peeve (any hit once an action at Bond III)
  noCrit(()=>{ for(const rank of [2,3]) { const tag='pair 43 r'+rank; const go=(aura,peeve,skill)=>{ const Y=AUR(43,rank,{noRider:!aura}); full(Y.F,true); const f=Y.f1; f.peeves=peeve?['clobber']:[]; const p0=f.pips; sk(Y.F,Y.t3,skill,'f1'); return p0-f.pips; };
      const r=[go(1,1,'au_t_clobber')-go(0,1,'au_t_clobber'),go(1,0,'au_t_clobber')-go(0,0,'au_t_clobber'),go(1,0,'au_t_multi')-go(0,0,'au_t_multi')];
      NB(tag,J(r)===J(Pk(rank,[1,0,0],[1,1,1])),'extra pips on a Pet Peeve hit, a plain hit and a 3-hit action: '+J(r)+' want '+J(Pk(rank,[1,0,0],[1,1,1]))); } });
  // 44: buffs do not count down (the aura itself does); +1 Pep (and +15% Speed at Bond III) as a turn starts
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(44,rank),B=AUR(44,rank,{noRider:true}),tag='pair 44 r'+rank; const rb=Object.values(STS).find(s=>s.kind==='buff'&&s.dur&&s.dur.unit==='round'&&!s.aura&&s.id.indexOf('au')!==0&&s.id.indexOf('bd_')!==0);
      const run=Y=>{ full(Y.F,true); const q=Y.p,m0=q.st.mend?q.st.mend.n:null; AS(Y.F,Y.t3,rb.id,{src:Y.u,n:2}); sk(Y.F,q,'au_t_clobber','f0'); const m1=q.st.mend?q.st.mend.n:null; G('b3RoundStart')(Y.F,[]); return {turn:[m0,m1],round:Y.t3.st[rb.id]?Y.t3.st[rb.id].n:0,aura:allAu(Y.t3).length}; };
      const x=run(X),b=run(B); NB(tag,!!rb&&x.turn[0]!=null&&x.turn[1]===x.turn[0]&&b.turn[1]===b.turn[0]-1&&x.round===2&&b.round===1&&x.aura===FX[44].aura[rank>=3?'st3':'st'].length,'a buff keeps its turns and its rounds, and without the aura it counts down: '+J([x,b,rb&&rb.id]));
      const t1=turnTick(AUR(44,rank)),t0=turnTick(AUR(44,rank,{noRider:true})); NB(tag,t1.pep-t0.pep===1&&(rank>=3?!!t1.q.st.bd_spd_u15:!t1.q.st.bd_spd_u15),'a turn starts with +1 Pep'+(rank>=3?' and +15% Speed':'')+': '+J([t1.pep-t0.pep,Object.keys(t1.q.st).filter(i=>/bd_spd/.test(i))])); } });
  // 45: the monsters' buffs and their counter acts are disabled for 1 turn (the Red Pen's Points Off does not answer)
  noCrit(()=>{ for(const rank of [2,3]) { const X=AUR(45,rank),B=AUR(45,rank,{noRider:true}),tag='pair 45 r'+rank; const bf=Y=>{ full(Y.F); foeFx(Y.F,Y.f0,Y.f0,[{op:'status',id:'mend',n:2,to:'target'}]); return !!Y.f0.st.mend; };
      NB(tag,!bf(X)&&bf(B),'a monster cannot put a buff on itself with the aura on');
      const ct=(aura)=>{ const Y=AUR(45,rank,{noRider:!aura,foe0:'redpen'}); full(Y.F,true); AS(Y.F,Y.f0,'strict_grading',{src:Y.f0}); sk(Y.F,Y.u,'au_t_clobber','f0'); return !!Y.u.st.points_off; }; NB(tag,ct(false)&&!ct(true),'the Red Pen counter act (Points Off) answers a hit without the aura and not with it: '+J([ct(true),ct(false)]));
      const out=(Y,fl)=>G('b3OutMult')(Y.t3,{},{F:Y.F,c:{skill:SK['au_t_'+fl]},a:Y.t3,t:Y.f0,fl,skill:SK['au_t_'+fl]}); NB(tag,['razzle','racket'].every(fl=>near2(out(X,fl)/out(B,fl),1+Pk(rank,.25,.38),.001))&&near2(out(X,'clobber')/out(B,'clobber'),1,.001),'+'+Pk(rank,25,38)+'% for Razzle and Racket hits only'); } });
  ok(!badB.length,'what each aura does once it is on: '+J(badB.slice(0,12))+' ('+badB.length+' off)');
  for(const id of Object.keys(SK)) if(/^au_t_/.test(id)) delete SK[id];   // the test moves of this section leave nothing behind
};
