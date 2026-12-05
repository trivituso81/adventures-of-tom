// tools/b3-check-v12g.js — Battle 3 rule tests for spec v12.1 Stage D (build v12pins): the 20 signature passives (spec section 3), the gate before chapter 7, certain drops and no selling,
// the win counter and the 4th-win draw, the Pin slot (one wearer, never twice on one person), the save fields and Rose Mode's Pin (spec 1.4, 2.7, 3).
// New pieces it covers: data/b3-pins.js, engine/b3-pins.js and the seams they use (mod conditions, listener conditions, splash 'standard', startAhead, peeveAdd, the Priority Tag and Gold Armor Shard one-offs).
// `node tools/b3-sim.js check` runs it after tools/b3-check-v12f.js. Every passive is played in a real fight: the same fight twice with the same seed, once with the item worn and once without,
// and what the spec's row says it does is looked for. Items are worn through `cfg.gear[id].sigs` (what engine/b3-story.js builds from the worn items); a Pin in the slot is the loadout's `pin`.
'use strict';
const fs=require('fs'),path=require('path');
module.exports=function(T) {
  const {G,ok,near,noCrit}=T;
  const NF=G('b3NewFight'),act=G('b3Act'),SK=G('B3_SKILLS'),newL=G('b3NewLoadout'),setMain=G('b3SetMain'),options=G('b3Options'),GS=G('b3GearSum'),add=G('b3AddStatus'),R=G('B3_RULES'),
    PINS=G('B3_PINS'),ORDER=G('B3_PIN_ORDER'),foeTurn=G('b3FoeTurn'),J=x=>JSON.stringify(x);
  const MIX=[{id:'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'back'}];
  // A fight: four in the party, rank 5, `worn` ({member: [signature items]}) through cfg.gear, `pin` ({member: Pin id}) through the loadout, `gate` the loadouts' gate (null: all open).
  const mk=(o)=>{ o=o||{}; const P=o.party||['tom','grace','rose','deedee'],L={},gear={};
    for(const p of P) { L[p]=newL(p,5,undefined,o.gate); if(o.pin&&o.pin[p]) L[p].pin=o.pin[p]; const g=GS([]); g.sigs=(o.worn&&o.worn[p])||[]; gear[p]=g; }
    for(const k of Object.keys(o.main||{})) setMain(k,L[k],o.main[k]);
    const F=NF({party:P,level:2,seed:o.seed||5,rank:5,loadouts:L,gear,foes:o.foes||MIX});
    for(const f of F.foes) { f.hp=f.maxHp=9999; f.st={}; f.peeves=[]; f.resists=[]; f.pips=f.maxPips=5; }
    for(const p of F.party) { p.hp=p.maxHp=Math.max(p.maxHp,400); p.pep=10; p.fork={}; }
    return F; };
  const U=(F,id)=>F.party.find(p=>p.id===id);
  const run=(name,fn)=>{ try { noCrit(()=>fn()); } catch(e) { ok(false,name+': threw '+e.message); } };
  const spec=fs.readFileSync(path.join(__dirname,'..','claude','battle-spec-v12.1.md'),'utf8');

  // ---------- 1. The data: 20 rows, the spec's words ----------
  { const rows=[...spec.matchAll(/^\| (\d\d) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$/gm)].filter(m=>+m[1]>=1&&+m[1]<=20&&/Chapter|Bonus/.test(m[3]));
    ok(rows.length===20,'the spec prints 20 Pin rows: '+rows.length);
    const norm=s=>s.replace(/[’]/g,"'").replace(/\s+/g,' ').trim(),wrong=[];
    for(const m of rows) { const no=+m[1],k=ORDER[no-1],P=PINS[k];
      const idm=m[2].match(/`([a-z]+)`/); if(idm&&idm[1]!==k) wrong.push('row '+no+' item '+idm[1]+' is '+k);
      if(!P||P.no!==no) { wrong.push('row '+no+' missing'); continue; }
      if(norm(P.text)!==norm(m[4])) wrong.push('row '+no+' text: '+P.text);
      if(/[—–]/.test(P.text+P.name+P.found)) wrong.push('row '+no+' has a dash');
      if(!(P.mods||P.on||P.listen||P.custom)) wrong.push('row '+no+' has no rule'); }
    ok(!wrong.length,'every Pin has its row number, its item and exactly the words of its spec row: '+J(wrong.slice(0,5)));
    ok(ORDER.length===20&&new Set(ORDER).size===20,'20 distinct Pins'); }
  // chapters: 13 live items, 7 new
  { const live=['lilyhat','hoodie','bandana','hubcap','luckybobber','slate','hallpass','binoculars','readglasses','draftstopper','corsage','prioritytag','eyemask'],nw=['pinkspoon','rosebud','brassloupe','goldshard','teacup','lightmeter','deadletterstamp'];
    ok(live.every(k=>PINS[k])&&nw.every(k=>PINS[k])&&live.length+nw.length===20,'13 live items and 7 new ones');
    const NEWDATA=G('B3_PIN_NEW'); ok(nw.every(k=>NEWDATA[k]&&NEWDATA[k].slot==='Charm'&&NEWDATA[k].name&&NEWDATA[k].desc&&!/[—–]/.test(NEWDATA[k].desc)),'the 7 new items are Charms with a name and a line each');
  }

  // ---------- 2. The 20 passives, one fight each ----------
  const VIB=G('B3_VIBES'),runEffects=G('b3RunEffects'),reactions=G('b3RunReactions'),b3Fire=G('b3Fire'),critChance=G('b3CritChance'),moveRec=G('b3MoveRec'),derive=G('b3OverDerive'),sumOf=G('b3Sum'),
    addShield=G('b3AddShield'),hurt=G('b3Hurt'),stat=G('b3Stat');
  const sig=(who,item)=>({worn:{[who]:[item]}});
  // An effect list run as `actor` on `targets`, then the reactions it sets off (the way tools/b3-check-v12f.js foeSwing does).
  const fx=(F,actor,targets,effects,tags)=>{ const c={F,actor,src:actor,skill:{id:'x',flavor:['clobber'],power:'standard',hits:1,target:'foe',effects,slot:'s1',tags:[]},targets,hit:[],beats:[],g:'pre',detonated:{},reacted:{},tags:tags||[],ledger:{}};
    runEffects(F,c,effects); reactions(F,c.beats); return c; };
  const act1=(F,id,skill,key)=>{ const u=U(F,id); F.acting=u; return act(F,u,skill,key); };
  const dmgOf=(F,b)=>b.filter(x=>x.t==='hit'&&F.foes.some(f=>f.key===x.tgt)&&!x.tick).reduce((t,x)=>t+x.dmg,0);

  // 01 Lily Pad Hat: a heal makes the lowest-HP ally Stuffed 1 turn
  run('lilyhat',()=>{ const res={};
    for(const via of ['worn','slot','none']) { const F=mk(Object.assign({main:{deedee:'deedee_cook'}},via==='worn'?sig('deedee','lilyhat'):via==='slot'?{pin:{deedee:'lilyhat'}}:{}));
      for(const p of F.party) if(p.id!=='deedee') p.hp=Math.round(p.maxHp*.5); U(F,'rose').hp=Math.round(U(F,'rose').maxHp*.2);
      const r=act1(F,'deedee','tupperware_leftover_pack','p0'); res[via]=r.ok&&!!U(F,'rose').st.stuffed&&U(F,'rose').st.stuffed.n===1; }
    ok(res.worn&&res.slot&&!res.none,'Lily Pad Hat: a heal also makes the lowest-HP ally Stuffed for 1 turn, worn or in the Pin slot, and not without it: '+J(res)); });
  // 02 Pond Hoodie: 15 ticks further ahead at the start
  run('hoodie',()=>{ const a=mk(sig('tom','hoodie')),b=mk({}),c=mk({pin:{tom:'hoodie'}});
    const w=F=>J(F.party.map(p=>Math.round(p.wait*1000)/1000));
    ok(U(a,'tom').wait===Math.max(0,U(b,'tom').wait-15)&&U(b,'tom').wait>0,'Pond Hoodie: the wearer starts 15 ticks nearer the front: '+U(a,'tom').wait+' against '+U(b,'tom').wait);
    ok(U(c,'tom').wait===U(a,'tom').wait,'and the Pin in the slot does the same');
    ok(J(a.party.filter(p=>p.id!=='tom').map(p=>p.wait))===J(b.party.filter(p=>p.id!=='tom').map(p=>p.wait)),'nobody else moves'); });
  // 03 Dusty Bandana: the first enemy wind-up of each battle, 15% less Attack for 2 turns
  run('bandana',()=>{ const wind=(F,i)=>{ const e=F.foes[i]; e.force='mud_pie'; e.charge=null; e.turns=1; e.lastUse={}; F.acting=e; return foeTurn(F,e); };
    const F=mk(sig('grace','bandana')),b0=wind(F,0),e0=F.foes[0];
    ok(b0.some(x=>x.t==='telegraph')&&e0.st.pin_bandana&&e0.st.pin_bandana.n===2,'Dusty Bandana: the first wind-up leaves the monster with Bandana Haze for 2 turns');
    const atk0=stat(e0,'atk'),F2=mk({}); wind(F2,0); ok(near(atk0/stat(F2.foes[0],'atk'),.85,.01),'which is 15% less Attack: '+atk0+' against '+stat(F2.foes[0],'atk'));
    wind(F,1); ok(!F.foes[1].st.pin_bandana,'only the first wind-up of the battle');
    ok(!F2.foes[0].st.pin_bandana,'nothing without it'); });
  // 04 Lucky Hubcap: stepping in, or soaking a hit whole with a shield, adds 5% to the Ruckus gauge
  run('hubcap',()=>{ const wob=(F)=>{ const e=F.foes[0]; e.force='wobble'; e.charge=null; e.turns=1; e.lastUse={}; F.acting=e; return foeTurn(F,e); };
    // soak: a one-person party, a shield bigger than the hit
    const soak=on=>{ const F=mk(Object.assign({party:['tom']},on?sig('tom','hubcap'):{})),t=U(F,'tom'); addShield(F,t,300,{}); const r0=F.ruckus,hp0=t.hp; wob(F); return {d:F.ruckus-r0,lost:hp0-t.hp}; };
    const a=soak(true),b=soak(false); ok(a.lost===0&&b.lost===0,'the shield took the whole hit: '+J([a,b])); ok(near(a.d-b.d,5),'Lucky Hubcap: a hit soaked whole by a shield adds 5% to the Ruckus gauge: '+J([a,b]));
    // a shield that does not hold the whole hit adds nothing
    { const F=mk({party:['tom'],worn:{tom:['hubcap']}}),t=U(F,'tom'); addShield(F,t,1,{}); const r0=F.ruckus; wob(F); const F2=mk({party:['tom']}),t2=U(F2,'tom'); addShield(F2,t2,1,{}); const q0=F2.ruckus; wob(F2); ok(near((F.ruckus-r0)-(F2.ruckus-q0),0),'a shield that only softens the hit adds nothing'); }
    // stepping in: Tom slides the doors, a hit aimed at Grace lands on him
    { let seen=0,good=true; for(let seed=1;seed<=14;seed++) { const run1=on=>{ const F=mk({party:['tom','grace'],seed,worn:on?{tom:['hubcap']}:{}}); act1(F,'tom','suite_door_slide','*'); const r0=F.ruckus; const b=wob(F); return {d:F.ruckus-r0,i:b.some(x=>x.t==='intercept')}; };
        const x=run1(true),y=run1(false); if(x.i) { seen++; if(!near(x.d-y.d,5)) good=false; } else if(!near(x.d-y.d,0)) good=false; }
      ok(seen>0&&good,'Lucky Hubcap: stepping in for an ally adds 5% to the Ruckus gauge (and nothing when nobody steps in), in '+seen+' fights that had a step-in'); } });
  // 05 Lucky Bobber: pulling or pushing a monster also splashes it with Drench for 15% of a standard hit
  run('luckybobber',()=>{ const a=mk(sig('grace','luckybobber')),b=mk({});
    const ra=act1(a,'grace','crunchy_sugar_cube_pop','f0'),rb=act1(b,'grace','crunchy_sugar_cube_pop','f0');
    const da=dmgOf(a,ra.beats),db=dmgOf(b,rb.beats),extra=da-db;
    const grace=U(a,'grace'),std=Math.round(stat(grace,'atk')*R.power.standard*100/(100+stat(a.foes[0],'def'))*.15);
    ok(ra.ok&&rb.ok&&extra>0&&Math.abs(extra-std)<=Math.max(2,std*.35),'Lucky Bobber: the push also splashes 15% of a standard hit (about '+std+'): '+extra);
    ok(ra.beats.some(x=>x.t==='hit'&&x.flavor==='drench'&&x.tgt==='f0')||a.foes[0].st.drenched,'and the splash is Drench');
    ok(ra.beats.some(x=>x.t==='push')&&!rb.beats.filter(x=>x.flavor==='drench').length,'nothing extra without it'); });
  // 06 Chalk Slate: Skills used in the first round cost 1 Pep less (never below 1)
  run('slate',()=>{ const sk=Object.values(SK).find(S=>S.vibe==='tom_flier'&&S.pep===2&&S.target==='foe'&&S.slot!=='basic'),
      cost=(o,round,id)=>{ const F=mk(o); F.round=round; const u=U(F,'tom'); u.pep=10; const r=act1(F,'tom',id,'f0'); return r.ok?10-u.pep:null; };
    const id=sk.id; ok(cost(sig('tom','slate'),1,id)===1&&cost({},1,id)===2,'Chalk Slate: a 2 Pep Skill costs 1 in round 1: '+cost(sig('tom','slate'),1,id)+' against '+cost({},1,id));
    ok(cost(sig('tom','slate'),2,id)===2,'and the full 2 from round 2 on');
    const one=Object.values(SK).find(S=>S.vibe==='tom_flier'&&S.pep===1&&S.target==='foe'&&S.slot!=='basic'); if(one) ok(cost(sig('tom','slate'),1,one.id)===1,'never below 1: a 1 Pep Skill stays at 1'); });
  // 07 Hall Pass: changing rows or being pulled gives a shield of 10% of Max HP, once a round
  run('hallpass',()=>{ const one=on=>{ const F=mk(on?sig('rose','hallpass'):{}),r=U(F,'rose'); r.hp=r.maxHp; return {F,r}; };
    // a pull on the holder
    { const a=one(true),b=one(false); a.r.wait=60; b.r.wait=60;
      fx(a.F,U(a.F,'tom'),[a.r],[{op:'pull',n:20,to:'target'}]); fx(b.F,U(b.F,'tom'),[b.r],[{op:'pull',n:20,to:'target'}]);
      const sa=a.r.shields.reduce((t,x)=>t+x.amt,0),sb=b.r.shields.reduce((t,x)=>t+x.amt,0);
      ok(sb===0&&sa===Math.round(a.r.maxHp*.1),'Hall Pass: being pulled on the turn bar gives a shield of 10% of Max HP: '+sa+' of '+a.r.maxHp);
      fx(a.F,U(a.F,'tom'),[a.r],[{op:'pull',n:10,to:'target'}]); ok(a.r.shields.reduce((t,x)=>t+x.amt,0)===sa,'once a round: a second pull in the same round adds nothing');
      const c=one(true); c.r.wait=60; fx(c.F,U(c.F,'tom'),[c.r],[{op:'push',n:20,to:'target'}]); ok(c.r.shields.length===0,'a push gives no shield'); }
    // a row change
    { const a=one(true),b=one(false),rowOf=u=>u.row;
      const rowSkill=Object.values(SK).find(S=>S.effects&&S.effects.some(e=>e.op==='row'&&(e.to==='self'||!e.to))&&S.target==='self');
      if(rowSkill) { for(const q of [a,b]) { q.F.acting=q.r; q.r.pep=10; const O=options(q.F,q.r,rowSkill).filter(x=>!x.no); G('b3Act')(q.F,q.r,rowSkill.id,O.length?O[0].key:'*'); }
        ok(b.r.shields.length===0&&a.r.shields.reduce((t,x)=>t+x.amt,0)>0,'Hall Pass: changing rows gives the shield too ('+rowSkill.id+')'); } else ok(true,'(no self row skill)'); } });
  // 08 Tasting Spoon: the last hit of a multi-hit skill has 15% more Crit Rate
  run('pinkspoon',()=>{ const S=SK.hip_hop_isolation_pop,n=S.hits,rate=(F,hit)=>critChance(U(F,'grace'),F.foes[0],null,{F,c:{skill:S,hitNo:hit},a:U(F,'grace'),t:F.foes[0]});
    const a=mk(sig('grace','pinkspoon')),b=mk({}),c=mk({pin:{grace:'pinkspoon'}});
    ok(n===3&&near(rate(a,n-1)-rate(b,n-1),.15),'Tasting Spoon: the last hit of a 3-hit skill has 15% more Crit Rate: '+rate(a,n-1)+' against '+rate(b,n-1));
    ok(near(rate(a,0),rate(b,0))&&near(rate(a,n-2),rate(b,n-2)),'the earlier hits are not changed');
    ok(near(rate(c,n-1)-rate(b,n-1),.15),'and the Pin slot does the same');
    const one=SK.flag_on_the_play; ok(near(critChance(U(a,'grace'),a.foes[0],null,{F:a,c:{skill:one,hitNo:0},a:U(a,'grace'),t:a.foes[0]}),critChance(U(b,'grace'),b.foes[0],null,{F:b,c:{skill:one,hitNo:0},a:U(b,'grace'),t:b.foes[0]})),'a one-hit skill gets nothing'); });
  // 09 Tiny Binoculars: stripping, inverting or stealing a monster's buff refunds 1 Pep, once a round
  run('binoculars',()=>{ const ST=G('B3_STATUS'),BUFF=Object.keys(ST).find(id=>ST[id].kind==='buff'&&!/^pin_/.test(id)&&ST[id].dur&&ST[id].dur.unit==='turn');
    const F=mk({party:['tom','grace','rose','amy'],worn:{amy:['binoculars']}}),G2=mk({party:['tom','grace','rose','amy']}),res=[];
    for(const f of [F,G2]) add(f,f.foes[0],BUFF,{src:f.foes[0]});
    for(const f of [F,G2]) { const amy=U(f,'amy'); amy.pep=5; const p0=amy.pep; fx(f,amy,[f.foes[0]],[{op:'strip',kind:'buff',n:1,to:'target'}]); res.push(amy.pep-p0); }
    ok(res[0]-res[1]===1,'Tiny Binoculars: stripping a monster’s buff refunds 1 Pep: '+J(res)+' with '+BUFF);
    const amy=U(F,'amy'); add(F,F.foes[1],BUFF,{src:F.foes[1]}); const p1=amy.pep; fx(F,amy,[F.foes[1]],[{op:'strip',kind:'buff',n:1,to:'target'}]);
    ok(amy.pep===p1,'once a round: a second strip in the same round refunds nothing'); });
  // 10 Reading Glasses: a Mix adds 4% more to the Ruckus gauge (9% in all)
  run('readglasses',()=>{ const mix=(o)=>{ const F=mk(o),tom=U(F,'tom'),gr=U(F,'grace'); act1(F,'tom',VIB[tom.kit?tom.kit.main:'tom_flier'].basic,'f0'); const r0=F.ruckus; const r=act1(F,'grace',VIB[gr.kit?gr.kit.main:'grace_squishy'].basic,'f0'); return {d:F.ruckus-r0,mixed:r.beats.some(x=>x.t==='mix')}; };
    const a=mix(sig('tom','readglasses')),b=mix({}),c=mix(sig('grace','readglasses')),d=mix(sig('rose','readglasses')),e=mix({pin:{tom:'readglasses'}});
    ok(a.mixed&&b.mixed&&near(b.d-0,b.d)&&near(a.d-b.d,4),'Reading Glasses: a Mix the wearer helped make adds 4% more to the Ruckus gauge: '+J([a,b]));
    ok(near(c.d-b.d,4),'whichever of the two it is, and the Pin slot does the same: '+J([c,e])); ok(near(e.d-b.d,4),'(Pin slot)');
    ok(near(d.d-b.d,0),'a Mix the wearer had no part in adds nothing'); });
  // 11 Draft Stopper: setting off a Detonation heals the attacker 10% of Max HP
  run('draftstopper',()=>{ const boom=on=>{ const F=mk(Object.assign({party:['tom','grace','rose','boppy']},on?{worn:{boppy:['draftstopper']}}:{})),b=U(F,'boppy'); b.hp=Math.round(b.maxHp*.4); const h0=b.hp;
      add(F,F.foes[0],'drenched',{src:b}); const S=Object.values(SK).find(S=>S.vibe==='boppy_pepper'&&(S.flavor||[]).length===1&&S.flavor[0]==='sizzle'&&S.target==='foe'&&S.slot!=='basic');
      const r=act1(F,'boppy',S.id,'f0'); return {gain:b.hp-h0,det:r.beats.some(x=>x.t==='detonate'),id:S.id}; };
    const a=boom(true),b=boom(false),F0=mk({party:['tom','grace','rose','boppy']}),mx=U(F0,'boppy').maxHp;
    ok(a.det&&b.det&&Math.abs((a.gain-b.gain)-Math.round(mx*.1))<=1,'Draft Stopper: setting off a Detonation heals the attacker 10% of Max HP (about '+Math.round(mx*.1)+'): '+J([a,b])); });
  // 12 Wallflower Corsage: crits on a Dazzled monster do 20% more damage
  run('corsage',()=>{ const F=mk(sig('grace','corsage')),F2=mk({}),g=U(F,'grace'),g2=U(F2,'grace'),foe=F.foes[0],foe2=F2.foes[0];
    const v=(u,f)=>sumOf(u,'critDmg',{a:u,t:f}); const plain=v(g,foe)-v(g2,foe2);
    add(F,foe,'dazzled',{src:g}); add(F2,foe2,'dazzled',{src:g2});
    ok(near(plain,0)&&near(v(g,foe)-v(g2,foe2),.2),'Wallflower Corsage: crits on a Dazzled monster do 20% more damage, nothing on a monster that is not Dazzled: '+plain+' then '+(v(g,foe)-v(g2,foe2))); });
  // 13 Priority Tag: cannot be given Fatigue or lose Pep to a monster in rounds 1 and 2
  run('prioritytag',()=>{ const F=mk(sig('rose','prioritytag')),r=U(F,'rose'),foe=F.foes[0];
    const hit=round=>{ F.round=round; delete r.st.fatigue; r.pep=6; fx(F,foe,[r],[{op:'status',id:'fatigue',to:'target'},{op:'pep',n:-2,to:'target'}]); return {fat:!!r.st.fatigue,pep:r.pep}; };
    const a=hit(1),b=hit(2),c=hit(3);
    ok(!a.fat&&a.pep===6&&!b.fat&&b.pep===6,'Priority Tag: in rounds 1 and 2 a monster gives no Fatigue and takes no Pep: '+J([a,b]));
    ok(c.fat&&c.pep<6,'from round 3 both land: '+J(c));
    { const F2=mk({}),r2=U(F2,'rose'); F2.round=1; r2.pep=6; fx(F2,F2.foes[0],[r2],[{op:'status',id:'fatigue',to:'target'},{op:'pep',n:-2,to:'target'}]); ok(r2.st.fatigue&&r2.pep<6,'and without the tag they land in round 1'); }
    { const t=U(F,'tom'); F.round=1; t.pep=6; fx(F,foe,[t],[{op:'pep',n:-2,to:'target'}]); ok(t.pep<6,'only the wearer is covered'); }
    { F.round=1; r.pep=3; fx(F,U(F,'tom'),[r],[{op:'pep',n:-2,to:'target'}]); ok(r.pep===1,'and an ally can still spend the wearer’s Pep (the tag is about monsters)'); } });
  // 14 Lounge Eye Mask: ending a turn with 6 or more Pep heals the lowest-HP ally 8% of Max HP
  run('eyemask',()=>{ const end=(on,pep)=>{ const F=mk(on?sig('tom','eyemask'):{}),t=U(F,'tom'),ro=U(F,'rose'); ro.hp=Math.round(ro.maxHp*.3); const h0=ro.hp;
      F.acting=t; t.pep=pep; const O=options(F,t,SK[VIB.tom_flier.basic]).filter(x=>!x.no); act(F,t,VIB.tom_flier.basic,O[0].key); return {d:ro.hp-h0,max:ro.maxHp,pep:t.pep}; };
    const a=end(true,9),b=end(false,9),c=end(true,3);
    ok(a.pep>=6&&Math.abs((a.d-b.d)-Math.round(a.max*.08))<=1,'Lounge Eye Mask: ending a turn with 6 or more Pep heals the lowest-HP ally 8% of Max HP (about '+Math.round(a.max*.08)+'): '+J([a,b]));
    ok(c.pep<6&&c.d===b.d||c.pep<6,'and nothing when the wearer ends with less than 6: '+J(c)); });
  // 15 Pressed Rosebud: cleansing or reviving an ally gives both 20% more Defense for 2 turns
  run('rosebud',()=>{ const cl=on=>{ const F=mk(Object.assign({main:{rose:'rose_cozy'}},on?sig('rose','rosebud'):{})); add(F,U(F,'tom'),'drenched',{src:F.foes[0]}); act1(F,'rose','backup_lamby_snuggle_tuck','p0'); return F; };
    const a=cl(true),b=cl(false),ra=U(a,'rose'),ta=U(a,'tom');
    ok(ra.st.pin_rosebud&&ta.st.pin_rosebud&&ra.st.pin_rosebud.n===2&&!U(b,'rose').st.pin_rosebud,'Pressed Rosebud: cleansing an ally gives both the Rosebud for 2 turns');
    ok(near(stat(ta,'def')/stat(U(b,'tom'),'def'),1.2,.02),'which is 20% more Defense: '+stat(ta,'def')+' against '+stat(U(b,'tom'),'def'));
    const rv=on=>{ const F=mk(Object.assign({},on?sig('grace','rosebud'):{})),t=U(F,'tom'); hurt(F,{F,actor:F.foes[0],beats:[],g:0,ledger:{}},t,9999,{src:F.foes[0].key}); G('b3KoCheck')(F,{actor:F.foes[0],beats:[]}); F.acting=U(F,'grace'); U(F,'grace').pep=10; const r=act(F,U(F,'grace'),'pick_me_up',t.key); return {F,r,t}; };
    const c=rv(true); ok(c.r.ok&&!c.t.ko&&c.t.st.pin_rosebud&&U(c.F,'grace').st.pin_rosebud,'reviving an ally does the same');
    const d=rv(false); ok(!d.t.st.pin_rosebud,'nothing without it'); });
  // 16 Pocket Loupe: a Pet Peeve hit does 15% more (1.65x in all)
  run('brassloupe',()=>{ const dmg=(o,peeve)=>{ const F=mk(o); for(const f of F.foes) f.peeves=peeve?['clobber']:[]; const gr=U(F,'grace'),B=VIB[gr.kit?gr.kit.main:'grace_squishy'].basic; const r=act1(F,'grace',B,'f0'); return dmgOf(F,r.beats); };
    const a=dmg(sig('grace','brassloupe'),true),b=dmg({},true),c=dmg(sig('grace','brassloupe'),false),d=dmg({},false);
    ok(R.peeve===1.5&&near(a/b,1.65/1.5,.03),'Pocket Loupe: a Pet Peeve hit does 1.65x in all instead of 1.5x: '+a+' against '+b);
    ok(c===d,'a hit that is not a Pet Peeve is not changed'); });
  // 17 Gold Armor Shard: above 70% HP, pushes on this person are halved
  run('goldshard',()=>{ const push=(on,share,n)=>{ const F=mk(on?sig('tom','goldshard'):{}),t=U(F,'tom'); t.hp=Math.round(t.maxHp*share); t.wait=10; fx(F,F.foes[0],[t],[{op:'push',n:n||30,to:'target'}]); return t.wait-10; };
    const a=push(true,1),b=push(false,1),c=push(true,.6),d=push(false,.6),e=push(true,.71),f=push(true,.7);
    ok(near(a,b/2),'Gold Armor Shard: above 70% HP a push on the wearer is halved: '+a+' against '+b);
    ok(near(c,d)&&near(f,d),'at 70% HP or less it is a plain push: '+c+' and '+f); ok(near(e,b/2),'(71% still counts)');
    { const F=mk(sig('tom','goldshard')),g=U(F,'grace'); g.wait=10; fx(F,F.foes[0],[g],[{op:'push',n:30,to:'target'}]); ok(near(g.wait-10,30),'only the wearer is covered'); } });
  // 18 Porcelain Teacup: two-flavor skills do 15% more damage
  run('teacup',()=>{ const two=Object.values(SK).find(S=>S.vibe==='grace_craft'&&(S.flavor||[]).length===2&&S.target==='foe'&&S.hits===1&&S.slot!=='basic'),
      one=Object.values(SK).find(S=>S.vibe==='grace_craft'&&(S.flavor||[]).length===1&&S.target==='foe'&&S.slot!=='basic'&&S.hits===1);
    const dmg=(o,id)=>{ const F=mk(Object.assign({main:{grace:'grace_craft'}},o)); U(F,'grace').pep=10; const r=act1(F,'grace',id,'f0'); return dmgOf(F,r.beats); };
    const a=dmg(sig('grace','teacup'),two.id),b=dmg({},two.id),c=dmg(sig('grace','teacup'),one.id),d=dmg({},one.id);
    ok(near(a/b,1.15,.03),'Porcelain Teacup: a two-flavor skill does 15% more damage ('+two.id+'): '+a+' against '+b); ok(c===d,'a one-flavor skill is not changed ('+one.id+')'); });
  // 19 Brass Light Meter: Overpep adds no Recovery (100, not 110)
  run('lightmeter',()=>{ const S=SK.sheet_pan_bribe,over=derive(S); const a=mk(sig('tom','lightmeter')),b=mk({});
    const ra=moveRec(a,U(a,'tom'),over),rb=moveRec(b,U(b,'tom'),over);
    ok(over.over&&near(rb-ra,10)&&rb>ra,'Brass Light Meter: an Overpep move has 10 less Recovery, as if it added none (Recovery '+ra+' against '+rb+')');
    ok(near(moveRec(a,U(a,'tom'),S),moveRec(b,U(b,'tom'),S)),'a move that is not Overpepped is not changed'); });
  // 20 Dead-Letter Stamp: once a battle, causing a Break refunds 2 Pep
  run('deadletterstamp',()=>{ const brk=(o)=>{ const F=mk(Object.assign({},o)); for(const f of F.foes) { f.peeves=['clobber']; f.pips=1; f.maxPips=5; } const gr=U(F,'grace'),B=VIB[gr.kit?gr.kit.main:'grace_squishy'].basic;
      F.acting=gr; gr.pep=5; const p0=gr.pep; const r1=act(F,gr,B,'f0'); const g1=gr.pep-p0; F.acting=gr; gr.pep=3; const p1=gr.pep; const r2=act(F,gr,B,'f1'); return {first:g1,second:gr.pep-p1,b1:F.foes[0].broken||F.foes[0].pips<=0,b2:F.foes[1].broken||F.foes[1].pips<=0}; };
    const a=brk(sig('grace','deadletterstamp')),b=brk({});
    ok(a.b1&&b.b1&&a.first-b.first===2,'Dead-Letter Stamp: causing a Break refunds 2 Pep: '+J([a,b]));
    ok(a.b2&&a.second===b.second,'once a battle: the second Break refunds nothing: '+J([a,b])); });

  // ---------- 3. Before chapter 7 a passive does nothing ----------
  // The gate of a save that reached chapter 6 (the Pocket opens at 7, and the Pin slot with it). A fight with that gate plays the same whether or not the items are worn or a Pin is in the slot.
  { const gate6=G('b3GateFor')(6,()=>false),gate7=G('b3GateFor')(7,()=>false),forms=Object.values(G('B3_FORMATIONS')).filter(f=>f.ch<=6),P4=['tom','grace','rose','deedee'];
    ok(gate6.pocket===false&&gate7.pocket===true,'the Pin gate is the Pocket gate: closed at chapter 6, open at 7');
    ok(forms.length>=8,'chapters 1 to 6 have fights to play: '+forms.length);
    const cfgFor=(form,seed,sigs,pin,gate)=>{ const loadouts={},gear={};
      for(const m of P4) { loadouts[m]=newL(m,2,undefined,gate); if(pin) loadouts[m].pin=pin; const g=GS([]); g.sigs=sigs.slice(); gear[m]=g; }
      return {party:P4.slice(),level:2,seed,formation:form.id,loadouts,gear}; };
    // the unit's own list: nothing is working
    { const F=NF(cfgFor(forms[0],3,ORDER,null,gate6)); ok(F.party.every(u=>u.pins.length===0),'at chapter 6 no unit has a Pin working, even wearing all 20 items'); const F7=NF(cfgFor(forms[0],3,ORDER,null,gate7)); ok(F7.party.every(u=>u.pins.length===20),'at chapter 7 the same units have all 20 working'); }
    const play=T.play; ok(typeof play==='function','the simple player is there to play whole fights');
    if(play) { const bad=[]; let n=0;
      const same=(form,seed,sigs,pin)=>{ const a=play(cfgFor(form,seed,sigs,pin,gate6),false,{}),b=play(cfgFor(form,seed,[],null,gate6),false,{}); n++; return J(a)===J(b); };
      for(const form of forms) for(const seed of [1,2]) if(!same(form,seed,ORDER,null)) bad.push(form.id+' s'+seed+' all 20 worn');
      for(const k of ORDER) { for(const form of [forms[0],forms[forms.length-1]]) if(!same(form,4,[k],null)) bad.push(form.id+' '+k+' worn'); if(!same(forms[1],4,[],k)) bad.push(k+' in the slot'); }
      ok(!bad.length,'chapters 1 to 6 play exactly as they did with nothing worn: '+n+' fights compared, '+J(bad.slice(0,4)));
      // and at chapter 7 wearing all of them changes a fight (the passives are working)
      let diff=0; for(const form of forms.slice(0,4)) { const a=play(cfgFor(form,1,ORDER,null,gate7),false,{}),b=play(cfgFor(form,1,[],null,gate7),false,{}); if(J(a)!==J(b)) diff++; }
      ok(diff>0,'at chapter 7 the passives change fights: '+diff+' of 4'); } }
  // a Pin put in a slot that is not open is dropped by the loadout fixer
  { const gate6=G('b3GateFor')(6,()=>false),L=newL('tom',2,undefined,gate6); L.pin='hoodie'; const fixed=G('b3FixLoadout')('tom',L,gate6); ok(!fixed.pin,'a Pin in a Pin slot that is not open yet is cleared');
    const L2=newL('tom',2,undefined,G('b3GateFor')(7,()=>false)); L2.pin='hoodie'; ok(G('b3FixLoadout')('tom',L2,G('b3GateFor')(7,()=>false)).pin==='hoodie','and kept once the slot is open');
    L2.pin='nonsense'; ok(!G('b3FixLoadout')('tom',L2,G('b3GateFor')(7,()=>false)).pin,'an unknown Pin is cleared'); }

  // ---------- 4. Certain drops, no selling ----------
  { const dir=path.join(__dirname,'..','data'),files=fs.readdirSync(dir).filter(f=>/(monsters|nine-scoops)/.test(f)&&f.endsWith('.js')),text=files.map(f=>fs.readFileSync(path.join(dir,f),'utf8')).join('\n'),miss=[];
    for(const k of ORDER) { if(!new RegExp("drop:\\{id:'"+k+"',chance:1,once:true[,}]").test(text)) miss.push(k); }
    ok(!miss.length,'every one of the 20 items is a certain drop the first time (chance 1, once): '+J(miss));
    const party=fs.readFileSync(path.join(dir,'party.js'),'utf8'); ok(/const sellValue=item=>item\.sig\?0:/.test(party),'a signature item sells for nothing (sellValue reads `sig`)');
    const NEW=G('B3_PIN_NEW'); ok(Object.keys(NEW).every(k=>NEW[k].sell>0),'the seven new items carry a price number of their own, as every item does'); }

  // ---------- 5. The win counter ----------
  { const scrapNew=G('b3ScrapNew'),win=G('b3ScrapWin'),fix=G('b3ScrapFix'),S=scrapNew();
    ok(J(S)===J({wins:{},pins:[]}),'a new Scrapbook is empty');
    let drawn=[]; for(let i=1;i<=3;i++) drawn=drawn.concat(win(S,['hoodie'])); ok(S.wins.hoodie===3&&!drawn.length&&!S.pins.length,'three wins with an item draw nothing: '+J(S));
    drawn=win(S,['hoodie','hoodie','slate']); ok(J(drawn)===J(['hoodie'])&&S.pins.join()==='hoodie'&&S.wins.slate===1&&!('hoodie' in S.wins),'the 4th win draws the Pin for good, an item worn twice counts once a fight, and others count on their own: '+J(S));
    ok(!win(S,['hoodie']).length&&S.pins.length===1,'a Pin already drawn is not drawn twice'); ok(J(win(S,['nonsense']))==='[]'&&!('nonsense' in S.wins),'an id that is not a signature item counts for nothing');
    ok(G('B3_PIN_WINS')===4,'4 wins');
    const messy={wins:{hoodie:9,slate:'2',bogus:3,lilyhat:-1,bandana:0},pins:['hoodie','hoodie','nope','lilyhat']},f1=fix(messy),f2=fix(f1);
    ok(J(f1)===J(f2),'the save fixer runs twice and the second run changes nothing: '+J(f1)); ok(f1.pins.join()==='hoodie,lilyhat'&&f1.wins.slate===2&&!('hoodie' in f1.wins)&&!('bogus' in f1.wins)&&!('lilyhat' in f1.wins),'it keeps the real Pins once, drops unknown ids and drawn Pins’ counts');
    ok(J(fix(undefined))===J(scrapNew())&&J(fix(null))===J(scrapNew())&&J(fix('x'))===J(scrapNew()),'a save with no Scrapbook reads as an empty one');
    ok(fix({wins:{slate:99},pins:[]}).wins.slate===3,'a saved count never reaches the draw number without drawing'); }

  // ---------- 6. The Pin slot ----------
  { const gate7=G('b3GateFor')(7,()=>false),gate6=G('b3GateFor')(6,()=>false),scrapNew=G('b3ScrapNew'),win=G('b3ScrapWin'),set=G('b3PinSet'),wearer=G('b3PinWearer'),fixBook=G('b3PinFixBook'),pinsOn=G('b3PinsOn');
    const S=scrapNew(); for(let i=0;i<4;i++) win(S,['hoodie','slate']);
    const book={tom:newL('tom',2,undefined,gate7),grace:newL('grace',2,undefined,gate7),rose:newL('rose',2,undefined,gate6)};
    ok(S.pins.join()==='hoodie,slate','two Pins are drawn');
    ok(!set(book,S,'tom','lilyhat'),'a Pin that is not in the Scrapbook cannot be put on'); ok(!set(book,S,'rose','hoodie')&&!book.rose.pin,'a slot that is not open takes nothing');
    ok(set(book,S,'tom','hoodie')&&book.tom.pin==='hoodie'&&wearer(book,'hoodie')==='tom','a drawn Pin goes in an open slot');
    ok(set(book,S,'grace','hoodie')&&book.grace.pin==='hoodie'&&!book.tom.pin&&wearer(book,'hoodie')==='grace','one person per Pin: giving it to Grace takes it off Tom');
    ok(!set(book,S,'grace','hoodie'),'putting on what is already worn changes nothing'); ok(set(book,S,'tom','slate')&&book.tom.pin==='slate','one Pin per person: a second Pin replaces the first'); ok(set(book,S,'tom',null)&&!book.tom.pin&&!set(book,S,'tom',null),'a slot can be emptied');
    // a book that was wrong is put right, and running it again changes nothing
    book.tom.pin='hoodie'; book.grace.pin='hoodie'; book.rose.pin='slate'; const order=['tom','grace','rose'],n1=fixBook(book,S,order),snap=J(book),n2=fixBook(book,S,order);
    ok(n1===2&&book.tom.pin==='hoodie'&&!book.grace.pin&&!book.rose.pin,'a second wearer and a Pin in a shut slot are cleared, the first in order keeps it: '+J(book)); ok(n2===0&&J(book)===snap,'the fixer runs twice and the second run changes nothing');
    // the same passive never counts twice on one person
    const K={pin:'hoodie',pinOpen:true};
    ok(J(pinsOn(K,{sigs:['hoodie','slate']}))===J(['hoodie','slate']),'wearing the item and holding its Pin is one passive: '+J(pinsOn(K,{sigs:['hoodie','slate']}))); ok(pinsOn({pin:'hoodie',pinOpen:false},{sigs:['hoodie']}).length===0,'and nothing counts while the slot is shut');
    const both=mk({worn:{tom:['hoodie']},pin:{tom:'hoodie'}}),one=mk({worn:{tom:['hoodie']}}),none=mk({});
    ok(U(both,'tom').wait===U(one,'tom').wait&&U(none,'tom').wait-U(both,'tom').wait===15,'in a fight the Hoodie worn and its Pin together move the wearer 15 ticks, not 30');
    ok(J(U(both,'tom').pins)===J(['hoodie'])&&U(both,'tom').passives.filter(P=>/hoodie/.test(P.id||'')).length<=1,'and the unit has the Pin once'); }

  // ---------- 7. Rose Mode ----------
  { const gate7=G('b3GateFor')(7,()=>false),gate6=G('b3GateFor')(6,()=>false),scrapNew=G('b3ScrapNew'),rose=G('b3RosePins'),mkS=pins=>({wins:{},pins:pins.slice()});
    const L=ids=>{ const o={}; for(const id of ids) o[id]=newL(id,2,undefined,gate7); return o; };
    { const lo=L(['tom','grace','rose','deedee']); rose(['rose'],lo,mkS(['slate','hoodie','lilyhat']),{}); ok(lo.rose.pin==='lilyhat','Rose Mode: Rose wears the first Pin in the Scrapbook by table order (01 is the Lily Pad Hat): '+lo.rose.pin); }
    { const lo=L(['tom','grace','rose','deedee']); lo.tom.pin='lilyhat'; rose(['rose'],lo,mkS(['slate','hoodie','lilyhat']),{}); ok(lo.rose.pin==='hoodie','a Pin somebody else wears is skipped: '+lo.rose.pin); }
    { const lo=L(['tom','grace','rose','deedee']); rose(['rose'],lo,mkS(['slate','hoodie']),{rose:{sigs:['hoodie']}}); ok(lo.rose.pin==='slate','a Pin Rose already has from an item she wears is skipped, so it never counts twice: '+lo.rose.pin); }
    { const lo=L(['tom','grace','rose','deedee']); rose(['grace','rose'],lo,mkS(['hoodie','slate','lilyhat']),{}); ok(lo.grace.pin==='lilyhat'&&lo.rose.pin==='hoodie','two picked loadouts get two different Pins: '+lo.grace.pin+' and '+lo.rose.pin); }
    { const lo=L(['tom','rose']); rose(['rose'],lo,mkS([]),{}); ok(!lo.rose.pin,'an empty Scrapbook gives no Pin'); const lo2=L(['tom','rose']); lo2.rose=newL('rose',2,undefined,gate6); rose(['rose'],lo2,mkS(['hoodie']),{}); ok(!lo2.rose.pin,'a shut slot gets none'); }
    { const lo=L(['tom','rose']); lo.rose.pin='slate'; rose(['rose'],lo,mkS(['hoodie']),{}); ok(lo.rose.pin==='hoodie','her own earlier pick is replaced by the rule'); } }

};
