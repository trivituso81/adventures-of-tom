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
    const back=[6,32,41].includes(row.no),F=NF({party:[a,b,c3],level:2,seed:5,rank:5,loadouts:L,bondRank:rank,foes:[{id:row.no===45?'bigone':'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'back'}]});
    for(const f of F.foes) { f.hp=f.maxHp=99999; f.st={}; f.peeves=[]; f.resists=[]; f.pips=f.maxPips=8; }
    const [u,p,t3]=F.party,[f0,f1,f2]=F.foes; for(const x of F.party) { x.hp=x.maxHp=Math.max(x.maxHp,500); x.pep=5; }
    t3.hp=Math.round(t3.maxHp*.3); p.hp=Math.round(p.maxHp*.4); u.hp=Math.round(u.maxHp*.7);
    F.acting=u; for(const x of F.units) x.wait=90; u.wait=0; p.wait=40; t3.wait=70; F.ruckus=50;
    const hit=back?f2:f0; AS(F,hit,'mend',{src:u,n:2}); AS(F,hit,'jitter_shake',{src:u,n:1}); AS(F,hit,'guard_stance',{src:u,n:2}); ASH(F,hit,40000,{src:u});
    for(const q of [u,p]) { AS(F,q,'mend',{src:t3,n:2}); AS(F,q,'slow',{src:f0,n:2}); } AS(F,p,'fatigue',{src:f0,n:2});
    if(row.no===45) { const A=f0.D.acts.find(x=>x.tags.includes('charge_up')); f0.charge=A||null; if(o.noInt&&f0.charge) f0.charge=Object.assign({},A,{noInterrupt:true}); }
    const tgtKey=hit.key,pre=snap(F),saveFx=FX[row.no]; if(o.noRider) delete FX[row.no];
    let r; try { r=Rk(F,u,'double',tgtKey); } finally { if(saveFx) FX[row.no]=saveFx; }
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
};
