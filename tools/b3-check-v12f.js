// tools/b3-check-v12f.js — Battle 3 rule tests for spec v12.1 Stage C (build v12ledger): two stars at Rank 3, the fork paths (spec 1.3 and the fork line of every Vibe in section 4),
// the Extra Vibes Picker (the MINOR list and the second Basic), the new Casual Mode and the save migration (spec 1.4, 1.5, 2.7).
// New pieces it covers: engine/b3-fork.js, data/b3-forks.js (240 paths), the setters of engine/b3-progress.js. `node tools/b3-sim.js check` runs it after tools/b3-check-v12e.js.
// Every one of the 240 paths is played once: the same fight twice with the same seed, once with the Skill's path on and once with no path, and what the path says it does is looked for.
'use strict';
module.exports=function(T) {
  const {G,ok,near,noCrit}=T;
  const NF=G('b3NewFight'),act=G('b3Act'),SK=G('B3_SKILLS'),VIBES=G('B3_VIBES'),ST=G('B3_STATUS'),HZ=G('B3_HAZARDS'),add=G('b3AddStatus'),newL=G('b3NewLoadout'),setMain=G('b3SetMain'),
    options=G('b3Options'),OPS=G('B3_OPS'),TG=G('B3_TARGETS'),R=G('B3_RULES'),J=x=>JSON.stringify(x),derive=G('b3OverDerive'),forkFor=G('b3ForkFor'),forkDerive=G('b3ForkDerive'),
    moveRec=G('b3MoveRec'),foeTurn=G('b3FoeTurn'),reactions=G('b3RunReactions'),damageOp=G('b3DamageOp'),runEffects=G('b3RunEffects'),mult=G('b3Mult'),stat=G('b3Stat'),
    WHEN=G('B3_EFFECT_WHEN'),CONDS=G('B3_CONDS'),kitOf=G('b3Kit'),fixL=G('b3FixLoadout'),setFork=G('b3SetFork'),beginTurn=G('b3BeginTurn');
  const CORE=['s1','s2','s3','s4'];
  const ids=Object.values(SK).filter(S=>CORE.includes(S.slot)&&S.fork).map(S=>S.id);
  const owner=id=>VIBES[SK[id].vibe].owner;
  const party=o=>[o,...['tom','grace','rose','deedee'].filter(x=>x!==o)].slice(0,4);
  const MIX=[{id:'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'back'}];
  const SOLO=[{id:'mudling',row:'front'}];
  // One fight: the Skill's owner leads, rank 5 for everyone, three Mudlings (or the foes asked for) that cannot be killed, `path` on this Skill only ('A', 'B' or none).
  const mk=(id,path,o)=>{ o=o||{}; const own=owner(id),P=party(own),L={};
    for(const p of P) L[p]=newL(p,o.rank||5); setMain(own,L[own],SK[id].vibe);
    const F=NF({party:P,level:2,seed:5,rank:o.rank||5,loadouts:L,foes:o.foes||MIX});
    for(const f of F.foes) { f.hp=f.maxHp=9999; f.st={}; f.peeves=[]; f.resists=[]; f.pips=f.maxPips=5; }
    for(const p of F.party) { p.hp=p.maxHp=Math.max(p.maxHp,400); p.pep=10; p.fork={}; }
    const u=F.party.find(p=>p.id===own); for(const p of F.party) if(p!==u) p.pep=4;
    if(path) u.fork={[id]:path};
    return {F,u,P}; };
  // The Skill played in a fresh fight: returns the fight, the user, the beats and the Skill as it was played.
  const play=(id,path,o)=>{ o=o||{}; const {F,u}=mk(id,path,o),pre=o.pre||{};
    if(pre.hurt) for(const p of F.party) p.hp=Math.round(p.maxHp*pre.hurt);
    for(const s of (pre.actor||[])) add(F,u,s,{src:u}); for(const s of (pre.allies||[])) for(const p of F.party) if(p!==u) add(F,p,s,{src:p});
    for(const k of Object.keys(pre.foes||{})) for(const s of (k==='*'?F.foes:[F.foes[+k]])) for(const x of pre.foes[k]) add(F,s,x,{src:s});
    if(pre.peeve) for(const f of F.foes) f.peeves=[].concat(pre.peeve);
    if(pre.pips!=null) for(const f of F.foes) f.pips=f.maxPips=pre.pips;
    if(pre.setup) pre.setup(F,u);
    const base=o.over?derive(SK[id]):SK[id],S=forkFor(u,base); F.acting=u;
    const O=options(F,u,S).filter(x=>!x.no); if(!O.length) throw new Error('no choice');
    const key=o.key||(O.find(x=>!x.units.includes(u))||O[0]).key,r=act(F,u,id+(o.over?'~op':''),key); if(!r.ok) throw new Error(r.why);
    return {F,u,r,b:r.beats,S,key}; };
  const pair=(id,path,o)=>({base:play(id,null,o),fk:play(id,path,o)});
  // ----- facts over beats and units -----
  const isFoe=(F,k)=>F.foes.some(f=>f.key===k);
  const sum=(b,f,F)=>b.filter(f).reduce((s,x)=>s+(x.dmg||x.n||0),0);
  const dmgBeats=(F,b)=>b.filter(x=>x.t==='hit'&&isFoe(F,x.tgt)&&!x.tick);
  const dmgTotal=(F,b)=>dmgBeats(F,b).reduce((s,x)=>s+x.dmg,0);
  const healTotal=b=>b.filter(x=>x.t==='heal').reduce((s,x)=>s+x.n,0);
  const shieldTotal=b=>b.filter(x=>x.t==='shield').reduce((s,x)=>s+x.n,0);
  const shieldOn=u=>u.shields.reduce((s,x)=>s+x.amt,0);
  const pipsLost=f=>f.maxPips-f.pips;
  const stN=(u,id)=>u.st[id]?u.st[id].n:0;
  const foeSwing=(F,f,t,tags,fx)=>{ const c={F,actor:f,src:f,skill:{id:'x',flavor:['clobber'],power:'standard',hits:1,target:'foe',effects:fx||[{op:'damage'}],slot:'s1',tags:[]},targets:[t],hit:[],beats:[],g:'pre',detonated:{},reacted:{},tags,ledger:{}};
    runEffects(F,c,c.skill.effects); reactions(F,c.beats); return c; };
  const T_=(cond,msg)=>cond?'':msg;
  const bad=[];
  const check=(name,fn)=>{ try { const m=noCritRun(fn); if(m) bad.push(name+': '+m); } catch(e) { bad.push(name+': '+e.message); } };
  const noCritRun=fn=>{ let m=''; noCrit(()=>{ m=fn(); }); return m; };

  // ---------- 1. The data: 240 paths ----------
  ok(ids.length===120,'every one of the 120 Core Skills has a fork: '+ids.length);
  { const TXT=G('FK_TEXT'),NM=G('FK_NAMES'),errs=[]; let n=0,tpl=0,own=0;
    for(const id of ids) { const S=SK[id];
      for(const p of ['A','B']) { const P=S.fork[p]; n++;
        if(!P||!P.n||!P.t||P.t.length>110||/[—–]/.test(P.n+P.t)) { errs.push(id+' '+p+': name or text'); continue; }
        if(P.tpl) { tpl++; if(!TXT[P.tpl]||P.t!==TXT[P.tpl]||P.n!==NM[P.tpl]) errs.push(id+' '+p+': template text'); } else own++;
        for(const e of [...(P.add||[]),...(P.addFirst||[])]) { if(!OPS[e.op]) errs.push(id+' '+p+': op '+e.op);
          if(['status','prime','upgrade'].includes(e.op)&&!ST[e.id]) errs.push(id+' '+p+': status '+e.id);
          if(e.op==='hazard'&&!HZ[e.id]) errs.push(id+' '+p+': hazard '+e.id);
          if(e.when&&!WHEN.includes(e.when)) errs.push(id+' '+p+': when '+e.when); } } }
    ok(n===240&&!errs.length,'240 paths, each with a name and one plain line, the template paths with exactly the words of spec 1.3: '+n+' '+J(errs.slice(0,6)));
    ok(tpl>=100&&own>=100,'both kinds are there: '+tpl+' template paths, '+own+' written for one Skill'); }
  { // a path is a patch: it changes the copy, never the data row; the same path derives to the same object
    const before=J(Object.values(SK).map(S=>[S.id,S.effects,S.rec,S.target,S.cooldown,S.hitsBy,S.pair3,S.potMul,S.potWide]));
    const errs=[];
    for(const id of ids) for(const p of ['A','B']) for(const over of [false,true]) { try { const S=over?derive(SK[id]):SK[id],D=forkDerive(S,p);
      if(D.id!==id&&D.id!==S.id) errs.push(id+': id changed'); if(D===S) errs.push(id+' '+p+': no path derived');
      if(D.fk!==p||D.forkOf!==id||forkDerive(S,p)!==D) errs.push(id+' '+p+': derived shape');
      const keep=[S.effects,S.rec,S.target,S.cooldown,S.hitsBy,S.pair3,S.potMul,S.potWide,S.hits,S.pep];
      if(J(keep)===J([D.effects,D.rec,D.target,D.cooldown,D.hitsBy,D.pair3,D.potMul,D.potWide,D.hits,D.pep])&&!D.potWide&&!D.potMul) errs.push(id+' '+p+(over?' (Overpep)':'')+': the path changed nothing'); } catch(e) { errs.push(id+' '+p+(over?' (Overpep)':'')+': '+e.message); } }
    ok(!errs.length,'all 240 paths derive on the plain Skill and on the Overpep Skill, and each changes something: '+J(errs.slice(0,8)));
    ok(J(Object.values(SK).map(S=>[S.id,S.effects,S.rec,S.target,S.cooldown,S.hitsBy,S.pair3,S.potMul,S.potWide]))===before,'deriving paths leaves the data rows as they were');
    ok(!Object.keys(ST).some(k=>/_f[ab]$/.test(k)),'the status variants a path makes are kept off the enumerable table'); }
  ok(R.rankUnlock.stars2===3&&R.rankUnlock.fork===5&&R.stars.pot===1.10&&R.fork.wide===1.2&&R.fork.shove===15&&R.fork.poise===.15&&R.fork.quick===15&&R.fork.heavy===1.25,'the rules table: stars at Rank 3 (10%), forks at Rank 5, the template numbers');

  // ---------- 2. Two stars ----------
  { const a=mk('cartridge_blow',null,{rank:2}),b=mk('cartridge_blow',null,{rank:3}),c=mk('cartridge_blow',null,{rank:4});
    ok(!a.u.stars.includes('cartridge_blow')&&b.u.stars.includes('cartridge_blow')&&c.u.stars.includes('cartridge_blow'),'two stars arrive at Rank 3: '+J([a.u.stars,b.u.stars].map(x=>x.length)));
    const k3=mk('overhead_bin_bag_bash',null,{rank:3}).u; ok(!k3.stars.some(s=>SK[s].slot==='basic'||SK[s].slot==='cap'),'never the Basic or the Capstone');
    const two=mk('zone_one_blockade',null,{rank:2}).u; ok(two.stars.length===0,'no stars below Rank 3'); }
  noCrit(()=>{ // 10% bigger damage, healing and shield (no wallet)
    const withStars=play('cartridge_blow',null),u2=mk('cartridge_blow',null); u2.u.stars=[]; u2.F.acting=u2.u; const O=options(u2.F,u2.u,SK.cartridge_blow).filter(x=>!x.no); const r2=act(u2.F,u2.u,'cartridge_blow',O[0].key);
    near(dmgTotal(withStars.F,withStars.b),dmgTotal(u2.F,r2.beats)*R.stars.pot,1.2,'a Core Skill with two stars hits 10% harder: '+dmgTotal(withStars.F,withStars.b)+' / '+dmgTotal(u2.F,r2.beats));
    const h1=play('tupperware_leftover_pack',null,{pre:{hurt:.5}}),h0=mk('tupperware_leftover_pack',null); for(const p of h0.F.party) p.hp=Math.round(p.maxHp*.5); h0.u.stars=[]; h0.F.acting=h0.u;
    const O2=options(h0.F,h0.u,SK.tupperware_leftover_pack).filter(x=>!x.no),r0=act(h0.F,h0.u,'tupperware_leftover_pack',h1.key);
    near(healTotal(h1.b)/healTotal(r0.beats),R.stars.pot,.03,'its healing is 10% bigger: '+healTotal(h1.b)+' / '+healTotal(r0.beats)); near(shieldTotal(h1.b)/shieldTotal(r0.beats),R.stars.pot,.05,'and so is its shield: '+shieldTotal(h1.b)+' / '+shieldTotal(r0.beats)); });

  // ---------- 3. Fork gates ----------
  { const lo=mk('overhead_bin_bag_bash',null,{rank:4}).u,hi=mk('overhead_bin_bag_bash',null,{rank:5}).u,L=newL('tom',5);
    const kit4=kitOf('tom',fixL('tom',newL('tom',4))),kit5=kitOf('tom',fixL('tom',L));
    ok(!Object.keys(kit4.fork).length,'no fork is open below Rank 5');
    ok(VIBES.tom_flier.skills.filter(k=>SK[k].fork).every(k=>kit5.fork[k]==='A')&&Object.values(kit5.fork).every(p=>p==='A'),'Rank 5: every Core Skill of the Main Vibe is on Path A by default: '+J(kit5.fork));
    const L2=fixL('tom',newL('tom',5)); ok(setFork('tom',L2,'zone_one_blockade','B')&&kitOf('tom',L2).fork.zone_one_blockade==='B'&&kitOf('tom',L2).fork.overhead_bin_bag_bash==='A','a Skill is switched to Path B (the others stay)');
    ok(!setFork('tom',L2,'zone_one_blockade','B')&&setFork('tom',L2,'zone_one_blockade','A')&&!L2.fork.zone_one_blockade,'back to A drops the entry, the same path twice is no change');
    const L4=fixL('tom',newL('tom',4)); ok(!setFork('tom',L4,'zone_one_blockade','B'),'refused below Rank 5');
    ok(!setFork('tom',L2,'cross_country_story_1970','B')&&!setFork('tom',L2,'zone_one_blockade','C'),'a Skill of another person, or a path that does not exist, is refused'); }
  noCrit(()=>{ // Path B is played when the loadout says so; Rose Mode (the engine's difficulty hook) always plays Path A
    const a=play('zone_one_blockade','B'),p=play('zone_one_blockade',null); ok(shieldTotal(a.b)>0&&shieldTotal(p.b)===0,'Pre-Board (Path B) is on when the unit says so');
    const L=newL('tom',5); setMain('tom',L,'tom_flier'); L.fork={zone_one_blockade:'B'}; const Fx=NF({party:['tom','grace','rose','deedee'],level:2,seed:5,rank:5,loadouts:{tom:L},foes:MIX}); ok(Fx.party.find(x=>x.id==='tom').fork.zone_one_blockade==='B','the loadout reaches the unit'); });

  // ---------- 4. The eight templates, played ----------
  const effIds=l=>{ const o=new Set(); for(const e of l||[]) { if(['status','prime','intercept','taunt'].includes(e.op)&&e.id) o.add(e.id); if(e.op==='later') for(const i of effIds(e.effects)) o.add(i); } return o; };
  // damage, healing and shields come out as whole numbers hit by hit: a total is right to within one point for each beat
  const sized=(a,b,f,beats)=>Math.abs(b-a*f)<=Math.max(a*f*.04,beats);
  const tplCheck={
    lingering:(base,fk)=>{ let n=0,bad=''; const primes={};
      const units=F=>[...F.party,...F.foes],mine=effIds(base.S.effects);   // only what the Skill's own effect list puts on (a Trait's stance or a Sizzle hit's Toasty is not the Skill's)
      for(const u of units(base.F)) { const v=[...fk.F.party,...fk.F.foes].find(x=>x.key===u.key);
        for(const id of Object.keys(u.st)) if(mine.has(id)&&v.st[id]&&u.st[id].src===v.st[id].src&&ST[id].dur.unit!=='permanent') { n++; const d=v.st[id].n-u.st[id].n;
          if(ST[id].kind==='prime') { if(d!==1&&d!==0) bad+=u.key+':'+id+' '+u.st[id].n+'>'+v.st[id].n+' '; else if(d===1) primes[id]=true; }   // a Sizzle hit's own Toasty is not the Skill's effect, so one monster has to show the extra turn
          else if(d!==1) bad+=u.key+':'+id+' '+u.st[id].n+'>'+v.st[id].n+' '; }
        u.shields.forEach((sh,i)=>{ const w=v.shields[i]; if(w&&sh.src===w.src) { n++; if(w.n!==sh.n+1) bad+=u.key+':shield '+sh.n+'>'+w.n+' '; } }); }
      for(const id of mine) if(ST[id].kind==='prime'&&[...base.F.party,...base.F.foes].some(u=>u.st[id])&&!primes[id]) bad+=id+' never shows the extra turn ';
      return n&&!bad?'':'lingering: '+n+' effects compared, '+bad; },
    spark:(base,fk)=>(fk.u.pep-base.u.pep===1?'':'spark: Pep '+base.u.pep+' > '+fk.u.pep),
    wide:(base,fk)=>{ const d0=dmgTotal(base.F,base.b),d1=dmgTotal(fk.F,fk.b),h0=healTotal(base.b),h1=healTotal(fk.b),s0=shieldTotal(base.b),s1=shieldTotal(fk.b),m=[];
      const nb=t=>fk.b.filter(x=>x.t===t).length;
      for(const [a,b,w,k] of [[d0,d1,'damage',nb('hit')],[h0,h1,'heal',nb('heal')],[s0,s1,'shield',nb('shield')]]) if(a>0&&!sized(a,b,R.fork.wide,k)) m.push(w+' '+a+'>'+b);
      return (d0+h0+s0>0&&!m.length)?'':'wide: '+J(m)+' '+[d0,h0,s0]; },
    shove:(base,fk)=>{ const foes=fk.F.foes.filter(f=>fk.b.some(x=>x.t==='hit'&&x.tgt===f.key&&!x.splash&&!x.tick)),pushes=b=>b.filter(x=>x.t==='push').length,pulls=b=>b.filter(x=>x.t==='pull').length;
      if(foes.length) { const dp=pushes(fk.b)-pushes(base.b); return dp===foes.length?'':'shove: '+dp+' more pushes for '+foes.length+' monsters'; }
      const dl=pulls(fk.b)-pulls(base.b); return dl>=1?'':'shove: '+dl+' more pulls'; },
    breaker:(base,fk)=>{ const m=[]; for(const f of base.F.foes) { const g=fk.F.foes.find(x=>x.key===f.key); if(dmgBeats(base.F,base.b).some(x=>x.tgt===f.key)||base.b.some(x=>x.tgt===f.key&&x.t==='statusEnd')) if(pipsLost(g)-pipsLost(f)!==1&&pipsLost(f)<R.composure.capPerAction) m.push(f.key+' '+pipsLost(f)+'>'+pipsLost(g)); }
      const hit=base.F.foes.filter(f=>dmgBeats(base.F,base.b).some(x=>x.tgt===f.key)).length; return hit&&!m.length?'':'breaker: '+J(m)+' hit '+hit; },
    poise:(base,fk)=>{ const want=Math.round(fk.u.maxHp*R.fork.poise*mult(fk.u,'healGiven')*(fk.u.stars.includes(fk.S.overOf||fk.S.id)?R.stars.pot:1)),d=shieldOn(fk.u)-shieldOn(base.u);
      return Math.abs(d-want)<=1?'':'poise: shield '+d+', wanted '+want; },
    quick:(base,fk)=>{ const a=moveRec(base.F,base.u,base.S),b=moveRec(fk.F,fk.u,fk.S),r0=base.S.rec!=null?base.S.rec:R.recovery[base.S.slot];   // a Vibe's own waits (Justin's Clobber +15%) scale it
      return Math.abs(b-a*(r0-R.fork.quick)/r0)<.01?'':'quick: '+a+' > '+b+' (Base Recovery '+r0+')'; },
    heavy:(base,fk)=>{ const d0=dmgTotal(base.F,base.b),d1=dmgTotal(fk.F,fk.b),h0=healTotal(base.b),h1=healTotal(fk.b),s0=shieldTotal(base.b),s1=shieldTotal(fk.b),m=[];
      const nb=t=>fk.b.filter(x=>x.t===t).length;
      for(const [a,b,w,k] of [[d0,d1,'damage',nb('hit')],[h0,h1,'heal',nb('heal')],[s0,s1,'shield',nb('shield')]]) if(a>0&&!sized(a,b,R.fork.heavy,k)) m.push(w+' '+a+'>'+b);
      return (d0+h0+s0>0&&!m.length)?'':'heavy: '+J(m)+' '+[d0,h0,s0]; }
  };
  // What each template needs in the fight to show itself.
  const prepFor=(id,tpl)=>{ const S=SK[id],pre={};
    if(tpl==='spark') { pre.peeve=S.flavor; pre.allies=['slow','fatigue']; pre.setup=(F,u)=>{ for(const f of F.foes) f.mark=null; const a=F.party.find(p=>p!==u); F.foes[0].mark=a.key; }; }
    if(tpl==='breaker') pre.foes={'*':['slow']};
    if(tpl==='wide'||tpl==='heavy') pre.hurt=.5;
    return {pre}; };
  let nt=0;
  for(const id of ids) for(const p of ['A','B']) { const P=SK[id].fork[p]; if(!P.tpl) continue; nt++;
    check(id+' '+p+' '+P.tpl,()=>{ const o=prepFor(id,P.tpl),x=pair(id,p,o); return tplCheck[P.tpl](x.base,x.fk); }); }
  ok(nt>=100,'every template path is played: '+nt);
  // Pep Spark: once a round, and only for a Pet Peeve or a cleanse
  noCrit(()=>{ const x=play('overhead_bin_bag_bash','B'),y=play('overhead_bin_bag_bash',null); ok(x.u.pep===y.u.pep,'Pep Spark pays nothing when no Pet Peeve was hit and no debuff came off');
    const a=play('overhead_bin_bag_bash','B',{pre:{peeve:['clobber']}}); ok(a.u.pep-y.u.pep===1&&a.u.used.spark===a.F.round,'a Pet Peeve hit pays 1 Pep and marks the round');
    a.F.acting=a.u; a.u.pep=10; const O=options(a.F,a.u,forkFor(a.u,SK.overhead_bin_bag_bash)).filter(o=>!o.no); const r=act(a.F,a.u,'overhead_bin_bag_bash',O[0].key); ok(a.u.pep===10-SK.overhead_bin_bag_bash.pep,'but only once a round: '+a.u.pep); });
  // ---------- 5. The Extra Vibes Picker (spec 1.4, 2.1): 2 Core Skills of the Pocket Vibe and a second Basic ----------
  { const MO=G('b3MinorOpen'),ML=G('b3MinorList'),tog=G('b3ToggleMinor'),setP=G('b3SetPocket'),setB=G('b3SetBasic'),setC=G('b3SetCasual'),M=G('b3MasterVp')(),CAST=G('B3_CAST'),
      L=fixL('tom',newL('tom',5)),open=MO('tom',L),mainBasic=VIBES[L.main].basic,pockBasic=VIBES[L.pocket].basic;
    ok(!!L.pocket&&open.length===4&&open.every(s=>SK[s].vibe===L.pocket),'the picker offers the 4 Core Skills of the Pocket Vibe: '+J(open));
    ok(J(ML('tom',L))===J(open.slice(0,2)),'with no picks saved the first 2 open Skills are picked: '+J(ML('tom',L)));
    ok(tog('tom',L,open[3])&&J(ML('tom',L))===J([open[1],open[3]]),'a third pick takes the place of the oldest: '+J(ML('tom',L)));
    ok(tog('tom',L,open[1])&&J(ML('tom',L))===J([open[3]]),'a pick is put back with a second tap: '+J(ML('tom',L)));
    ok(!tog('tom',L,VIBES[L.main].skills.find(s=>SK[s].slot==='s1')),'a Skill of the Main Vibe is not offered');
    const K=kitOf('tom',L); ok(J(K.pocketSkills)===J([open[3]])&&K.skills.includes(open[3]),'the kit carries the picks as its MINOR list: '+J(K.pocketSkills));
    ok(!setB('tom',L,mainBasic)&&setB('tom',L,pockBasic)&&L.basic===pockBasic,'the second Basic is the Pocket Vibe\'s Basic, never the Main Vibe\'s');
    ok(kitOf('tom',L).pocketSkills.includes(pockBasic)&&kitOf('tom',L).basic===mainBasic,'it joins the MINOR list and the Main Basic stays');
    ok(setB('tom',L,null)&&!L.basic&&!kitOf('tom',L).pocketSkills.includes(pockBasic),'and is switched off again');
    L.basic=pockBasic; const third=CAST.tom.vibes.find(v=>v!==L.main&&v!==L.pocket);
    ok(setP('tom',L,third)&&L.minor===null&&L.basic===null&&L.pocket===third,'a new Pocket Vibe clears the picks and the second Basic');
    const E=fixL('tom',newL('tom',5,null,{n:2,pocket:false}));
    ok(E.pocket===null&&!MO('tom',E).length&&!setP('tom',E,third)&&!kitOf('tom',E).pocketSkills.length,'before chapter 7 there is no Pocket Vibe, so nothing to pick from');
    // Casual Mode: every Vibe mastered, 3 picks from both other Vibes, every Trait, the Main Vibe's Lean and Capstone
    const C=fixL('tom',newL('tom',5)); for(const v of CAST.tom.vibes) C.vp[v]=M;
    ok(!setC('tom',fixL('tom',newL('tom',4)),true),'Casual Mode stays shut until every Vibe is mastered (Rank 5)');
    ok(setC('tom',C,true)&&C.casual&&!!C.pocket&&!!C.pocket2&&C.pocket!==C.pocket2,'Casual Mode opens, both other Vibes feed the picker');
    const KC=kitOf('tom',C),oth=CAST.tom.vibes.filter(v=>v!==C.main);
    ok(MO('tom',C).length===8&&KC.pocketSkills.length===3&&KC.traits.length===3&&KC.lean===VIBES[C.main].lean&&KC.skills.includes(VIBES[C.main].skills.find(s=>SK[s].slot==='cap')),'3 picks from 8 Core Skills, all 3 Traits, the Main Vibe\'s Lean and Capstone: '+J([MO('tom',C).length,KC.pocketSkills.length,KC.traits.length]));
    ok(oth.every(v=>MO('tom',C).some(s=>SK[s].vibe===v)),'the list holds both other Vibes\' Skills');
    ok(tog('tom',C,MO('tom',C)[7])&&ML('tom',C).length===3,'a fourth pick takes the place of the oldest');
    ok(!KC.fork||Object.keys(KC.fork).every(k=>SK[k].fork),'forks only on Skills with a fork row'); }
  // ---------- 6. The save: the loadout is kept as is, and fixing it twice changes nothing ----------
  { const CAST=G('B3_CAST'),M=G('b3MasterVp')(),mig=G('b3MigrateV12'),vs=CAST.tom.vibes,fix=l=>fixL('tom',l),all=[];
    const a=fix(newL('tom',5)); all.push(['default',a]);
    const b=fix(newL('tom',5)); b.minor=[G('b3MinorOpen')('tom',b)[2],G('b3MinorOpen')('tom',b)[3]]; b.basic=VIBES[b.pocket].basic; b.fork={zone_one_blockade:'B',cartridge_blow:'B'}; all.push(['picks, second Basic and forks',b]);
    const c=fix(newL('tom',5)); for(const v of vs) c.vp[v]=M; G('b3SetCasual')('tom',c,true); G('b3ToggleMinor')('tom',c,G('b3MinorOpen')('tom',c)[5]); all.push(['Casual Mode',c]);
    const d=fix(newL('tom',2)); all.push(['rank 2',d]);
    const legacy={main:'freelancer',pocket:vs[1],pocket2:vs[2],basic:VIBES[vs[1]].basic,vp:Object.fromEntries(vs.map(v=>[v,M])),quirks:[null,null]}; all.push(['a Casual Mode of before',legacy]);
    for(const [nm,l] of all) { const x=fix(JSON.parse(J(l))),y=fix(JSON.parse(J(x))); ok(J(x)===J(y),'fixing the loadout twice changes nothing ('+nm+')'); }
    const fb=fix(JSON.parse(J(b))); ok(J(fb.minor)===J(b.minor)&&fb.basic===b.basic&&J(fb.fork)===J(b.fork),'picks, second Basic and forks are kept through a fix: '+J([fb.minor,fb.basic,fb.fork]));
    const fl=fix(JSON.parse(J(legacy))); ok(fl.casual&&VIBES[fl.main].basic===legacy.basic&&fl.basic===null&&J(fl)===J(fix(JSON.parse(J(fl)))),'a Casual Mode of before keeps its Basic\'s Vibe as Main and has no second Basic: '+J([fl.main,fl.casual,fl.basic]));
    const old={main:vs[0],pocket:vs[1],vp:{[vs[0]]:300,[vs[1]]:120,[vs[2]]:0},bank:0,quirks:[null,null]},m1=mig('tom',old,null),m2=mig('tom',m1,null),m3=mig('tom',JSON.parse(J(m2)),null);
    ok(J(m1)===J(m2)&&J(m2)===J(m3),'the save migration runs twice and the second run changes nothing'); }
  // ---------- 7. Rose Mode plays Path A ----------
  { const L=newL('tom',5); L.fork={zone_one_blockade:'B'}; const P=['tom','grace','rose','deedee'],LS={}; for(const p of P) LS[p]=p==='tom'?L:newL(p,5);
    const mkU=()=>NF({party:P,level:2,seed:5,rank:5,loadouts:LS,foes:MIX}).party.find(x=>x.id==='tom');
    ok(mkU().fork.zone_one_blockade==='B'&&mkU().fork.overhead_bin_bag_bash==='A','a unit takes the loadout\'s paths: '+J(mkU().fork).slice(0,80));
    G('b7Diff=()=>({recommend:true})'); let rose; try { rose=mkU(); } finally { G('(function(){ delete globalThis.b7Diff; })()'); }
    ok(J(rose.fork)==='{}'&&!forkFor(rose,SK.zone_one_blockade).fk,'Rose Mode always plays Path A: the unit has no fork path on'); }
  // ---------- 8. One counter badge on a portrait: the Main Vibe's counter (spec 2.7) ----------
  { const CAST=G('B3_CAST'),M=G('b3MasterVp')(),ctr=v=>VIBES[v].counter?VIBES[v].counter.id:null;
    const mkA=(who,L)=>{ const LS={tom:newL('tom',5),grace:newL('grace',5),rose:newL('rose',5)}; LS[who]=L; const party=[who,...['tom','grace','rose'].filter(x=>x!==who)];
      return NF({party,level:2,seed:5,rank:5,loadouts:LS,foes:MIX}).party.find(x=>x.id===who); };
    for(const who of ['amy','olivia','deedee']) { const vs=CAST[who].vibes;
      for(const main of vs) { const L=newL(who,5); G('b3SetMain')(who,L,main); const u=mkA(who,L);
        ok(u.badge===(ctr(main)||null)&&(!u.badge||u.counterInfo[u.badge]),who+' with '+main+' as Main: the badge is the Main Vibe\'s counter ('+ctr(main)+'): '+u.badge); }
      const L=newL(who,5); for(const v of vs) L.vp[v]=M; G('b3SetCasual')(who,L,true);
      for(const main of vs) { const L2=newL(who,5); for(const v of vs) L2.vp[v]=M; G('b3SetCasual')(who,L2,true); G('b3SetMain')(who,L2,main); const u=mkA(who,L2);
        ok(L2.casual&&u.badge===(ctr(main)||null),who+' in Casual Mode with '+main+' as Main: one badge, the Main Vibe\'s ('+ctr(main)+'): '+u.badge+' of '+J(Object.keys(u.counterInfo))); } }
    // a counter the Main Vibe does not own still builds and is read from the tap list, but is not the badge
    const L=newL('olivia',5); for(const v of CAST.olivia.vibes) L.vp[v]=M; G('b3SetCasual')('olivia',L,true); const free=CAST.olivia.vibes.find(v=>!ctr(v)); if(free) { G('b3SetMain')('olivia',L,free); const u=mkA('olivia',L);
      ok(Object.keys(u.counterInfo).length>=2&&u.badge===null,'a Main Vibe with no counter shows no badge even when Casual Mode carries other counters: '+J(Object.keys(u.counterInfo))); } }
  const CUS=require('./b3-check-v12f-paths.js')({G,ok,near,noCrit,J,SK,ST,HZ,R,mk,play,pair,check,add,act,options,forkFor,derive,dmgBeats,dmgTotal,healTotal,shieldTotal,shieldOn,pipsLost,stN,foeSwing,foeTurn,reactions,damageOp,runEffects,mult,stat,moveRec,beginTurn,isFoe,T_});
  ok(Object.keys(CUS).length>=100,'paths written for one Skill: '+Object.keys(CUS).length);
  for(const k of Object.keys(CUS)) check(k,()=>CUS[k]());
  ok(!bad.length,'all 240 paths do what their line says ('+(240-bad.length)+' of 240): '+J(bad.slice(0,Number(process.env.V12F_N||10))));
  { // every path has its check: a template path by its template, the others by a row of the table
    const missing=[]; for(const id of ids) for(const p of ['A','B']) if(!SK[id].fork[p].tpl&&!CUS[id+':'+p]) missing.push(id+':'+p);
    ok(!missing.length,'every path written for one Skill has a rule check: '+J(missing.slice(0,8))); }
};
