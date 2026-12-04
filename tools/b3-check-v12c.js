// tools/b3-check-v12c.js — Battle 3 rule tests for spec v12.1 Stage A part c (build v12kitsc): the new moves of TNB, Nara and Boppy
// (spec v12.1 section 4.5 to 4.7, ids in 7.2), the Pizza King rules of 4.5 on its live ids, and the Updated and Retuned marks on live ids.
// New pieces it covers: the Racket-debuff memory and the Trait it feeds (`tgtWeak`), the `row` op on a family member (`row:'swap'`) and the `rowLock` flag, the `passDebuff` op,
// the target word `targetNeighbors`, and the effect conditions `detonated`, `targetDebuffs2` and `actorSpiced`. Overpep, stars and forks are Stage B and later and are not tested here.
// `node tools/b3-sim.js check` runs it after tools/b3-check-v12b.js.
'use strict';
module.exports=function(T) {
  const {G,ok,noCrit}=T;
  const NF=G('b3NewFight'),act=G('b3Act'),SK=G('B3_SKILLS'),VIBES=G('B3_VIBES'),CAST=G('B3_CAST'),ST=G('B3_STATUS'),add=G('b3AddStatus'),newL=G('b3NewLoadout'),setMain=G('b3SetMain'),
    options=G('b3Options'),stat=G('b3Stat'),shieldTotal=G('b3ShieldTotal'),blank=G('b3CheckData'),OPS=G('B3_OPS'),foeTurn=G('b3FoeTurn'),mods=G('b3Mods'),
    J=x=>JSON.stringify(x);
  const THREE=['tnb','nara','boppy'],PARTY=['tnb','nara','boppy','tom'];
  const NEW={tnb:['bisque_shard_sling','stoneware_slip_splash','metro_tap_card_hop','crosswalk_kickturn_spray','pizza_wheel_slice_cut','brick_oven_peel_toss'],
    nara:['clingy_shin_lean','doorbell_panic_bark','backyard_squirrel_lunge','porch_rail_perimeter_bark','floor_kibble_nose_shove','velvet_cushion_claim'],
    boppy:['brass_keyring_jingle','cellblock_roll_call_whistle','crushed_flake_finger_flick','back_porch_scoville_dare','chum_bucket_wake_splash','twin_throttle_sound_swell']};
  // A fight at Rank 5 with each member's Main set to the Vibe named in `mains`; tough, plain monsters (no Pet Peeves, no resists, no statuses).
  const mk=(mains,foes)=>{ const loadouts={};
    for(const id of PARTY) { const L=newL(id,5); if(mains&&mains[id]) setMain(id,L,mains[id]); loadouts[id]=L; }
    const F=NF(Object.assign({party:PARTY,level:2,seed:5,rank:5,loadouts},foes?{foes}:{formation:'mudling'}));
    for(const f of F.foes) { f.hp=f.maxHp=9999; f.st={}; f.peeves=[]; f.resists=[]; f.pips=f.maxPips=0; }
    for(const p of F.party) { p.hp=p.maxHp=Math.max(p.maxHp,400); p.pep=10; }
    const U={}; for(const p of F.party) U[p.id]=p; return {F,U,f0:F.foes[0],f1:F.foes[1],f2:F.foes[2]}; };
  const go=(F,u,skill,key)=>{ F.acting=u; const O=options(F,u,SK[skill]).filter(o=>!o.no); if(!O.some(o=>o.key===key)) key=O.length?O[0].key:key; const r=act(F,u,skill,key);
    if(!r.ok) throw new Error('test move refused: '+skill+': '+r.why); return r.beats; };
  const hits=(b,k)=>b.filter(x=>x.t==='hit'&&(!k||x.tgt===k));
  const has=(b,t,f)=>b.some(x=>x.t===t&&(!f||f(x)));
  const MIX=[{id:'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'back'}];

  // ---------- 1. No move of the three kits is SOON any more, and the data check is clean ----------
  for(const id of THREE) { const soon=CAST[id].vibes.flatMap(v=>[VIBES[v].basic,...VIBES[v].skills]).filter(s=>!SK[s]||SK[s].soon);
    ok(!soon.length,id+': every move of the three Vibes has its rules (no SOON row left): '+J(soon)); }
  ok(J(blank().filter(x=>!/\bt_|\bt13_/.test(x)))==='[]','the data check is clean after part c: '+J(blank().filter(x=>!/\bt_|\bt13_/.test(x))));
  for(const id of THREE) for(const s of NEW[id]) { const S=SK[s];
    ok(S&&!S.soon&&S.effects.length>0&&S.desc&&S.short&&S.short.length<=60&&!/—/.test(S.desc+S.short),s+': effects, one plain sentence and a short of 60 characters at most');
    ok(S&&(S.flavor.includes('support')?S.power===0:typeof S.power==='string'&&S.hits>=1),s+': a hit has a damage tier and hits, a Support move neither');
    ok(S&&S.line===null,s+': no spoken line (the animation thread writes them from the spec words in the handoff)'); }
  ok(!/—/.test(J([ST.slip_splashed,ST.tap_hopped,ST.sliced_open,ST.strung_up,ST.shin_leaned,ST.cushion_claim,ST.counter_bite,ST.perimeter_barked,ST.nose_shoved,ST.keyring_rattled,ST.roll_called,ST.scoville_dared,ST.wake_splashed])),'the new statuses have no em dash');

  // ---------- 2. Every new move is played once, by its owner, in a four-member party ----------
  { let n=0; const bad=[];
    for(const id of THREE) for(const s of NEW[id]) { try { const {F,U}=mk({[id]:SK[s].vibe}); const u=U[id]; U.tom.hp=100;
      const O=options(F,u,SK[s]).filter(o=>!o.no); if(!O.length) throw new Error('no target'); F.acting=u; const r=act(F,u,s,O[0].key); if(!r.ok) throw new Error(r.why); n++; }
      catch(e) { bad.push(s+': '+e.message); } }
    ok(n===18&&!bad.length,'all 18 new moves run: '+n+' '+J(bad)); }

  // ---------- 3. TNB: Ceramicist, Longboarder ----------
  noCrit(()=>{ const {F,U,f0}=mk(); U.boppy.hp=100; U.tom.hp=300; const mx=U.boppy.maxHp,b=go(F,U.tnb,'bisque_shard_sling',f0.key);
    ok(hits(b,f0.key).map(h=>h.flavor).join()==='sizzle,clobber'&&!!f0.st.toasty,'Bisque-Shard Sling: a Sizzle half then a Clobber half, and Toasty: '+hits(b,f0.key).map(h=>h.flavor));
    ok(U.boppy.hp>=100+Math.round(mx*.14)&&has(b,'heal',x=>x.tgt===U.boppy.key),'and the family member with the lowest HP share (Boppy) heals 15%: '+U.boppy.hp+' of '+mx); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk(null,MIX); const b=go(F,U.tnb,'stoneware_slip_splash','row:front');
    ok(hits(b,f0.key).length===2&&hits(b,f1.key).length===2&&!hits(b,f2.key).length,'Stoneware Slip Splash: both halves on each monster of the picked row, nobody in the other row');
    ok(!!f0.st.slip_splashed&&!!f1.st.slip_splashed&&!f2.st.slip_splashed&&ST.slip_splashed.mods[0].stat==='def'&&ST.slip_splashed.mods[0].v===-.15,'Slip-Splashed (15% less Defense) on the row only');
    ok(has(b,'detonate',x=>x.tgt===f0.key)&&!!f0.st.drenched&&!!f1.st.drenched,'the Clobber half sets off Hydro-Slip! on the Drenched the Drench half left, and Drenched is printed after the hit so the monsters are still Drenched'); });
  // Metro TAP-Card Hop: a family member swaps rows, moves up the bar, dodges more
  noCrit(()=>{ const {F,U,f0}=mk(); U.boppy.row='front'; const w=U.boppy.wait,b=go(F,U.tnb,'metro_tap_card_hop',U.boppy.key);
    ok(U.boppy.row==='back'&&has(b,'row',x=>x.tgt===U.boppy.key&&x.row==='back'),'Metro TAP-Card Hop: the ally goes from the Front to the Back: '+U.boppy.row);
    ok(U.boppy.wait<w&&has(b,'pull',x=>x.tgt===U.boppy.key)&&!!U.boppy.st.tap_hopped&&ST.tap_hopped.mods[0].v===.20,'moves 20 ticks up the turn bar and gets 20% more Evasion: '+w.toFixed(1)+' to '+U.boppy.wait.toFixed(1));
    F.acting=U.tnb; U.tnb.pep=10; act(F,U.tnb,'metro_tap_card_hop',U.boppy.key); ok(U.boppy.row==='front','used again, the ally comes back to the Front'); });
  noCrit(()=>{ const {F,U,f0,f1}=mk(null,MIX); const w0=f0.wait,w1=f1.wait,b=go(F,U.tnb,'crosswalk_kickturn_spray','row:front');
    ok(hits(b,f0.key).map(h=>h.flavor).join()==='clobber,razzle'&&!!f0.st.dazzled&&!!f1.st.dazzled&&!f2Has(F),'Crosswalk Kickturn Spray: a Clobber half then a Razzle half on the row, and Dazzled on each (printed after the hit)');
    ok(f0.wait>w0&&f1.wait>w1&&has(b,'push',x=>x.tgt===f0.key&&x.n===15),'each monster of the row is pushed 15 ticks back: '+(f0.wait-w0).toFixed(1)); });
  function f2Has(F) { return !!F.foes[2].st.dazzled; }
  noCrit(()=>{ const {F,U,f0}=mk({tnb:'tnb_scream'}); const b=go(F,U.tnb,'pizza_wheel_slice_cut',f0.key);
    ok(hits(b,f0.key).map(h=>h.flavor).join()==='sizzle,clobber'&&!!f0.st.toasty&&!!f0.st.sliced_open&&ST.sliced_open.mods[0].v===-.20,'Pizza-Wheel Slice Cut (Replaced): Sizzle and Clobber, Toasty, and 20% less Defense'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({tnb:'tnb_scream'},MIX); for(const f of [f0,f1,f2]) add(F,f,'slow',{src:f}); const n0=f0.st.slow.n,n2=f2.st.slow.n,b=go(F,U.tnb,'brick_oven_peel_toss','row:front');
    ok(f0.st.slow.n===n0+1&&f1.st.slow.n===n0+1&&f2.st.slow.n===n2,'Brick-Oven Peel Toss: every debuff on the monsters it hit lasts 1 turn longer, the other row is left alone: '+f0.st.slow.n+' from '+n0);
    ok(!!f0.st.toasty&&hits(b,f0.key).length===2&&SK.brick_oven_peel_toss.power==='heavy','heavy Sizzle and Clobber, Toasty left as it is (a Prime, not a debuff)'); });

  // ---------- 4. Pizza King (live ids): Trait, You Gotta Fold It, Chicago Cheese Pull, Compliments of the Chef ----------
  { const {F,U,f0}=mk({tnb:'tnb_scream'}),t=U.tnb,beh=()=>mods(t,'out',{F,a:t,t:f0,fl:'racket',c:{}}).behind;
    f0.wait=100; t.wait=0; ok(beh()===undefined,'Never Met a Bad Slice: nothing against a clean monster, even a slower one');
    add(F,f0,'bleed',{src:U.tom}); ok(beh()===undefined,'nothing for a debuff a family member put on without a Racket move (Bleed from a plain source)'); f0.st={};
    add(F,f0,'slow',{src:t}); ok(beh()>=.30-1e-9,'+30% against a Slow monster'); f0.st={};
    add(F,f0,'spooked',{src:t}); ok(beh()>=.30-1e-9,'+30% against a Greased monster'); f0.st={};
    f0.st.walkthrough={id:'walkthrough',n:2,unit:'turn',racket:true}; ok(beh()>=.30-1e-9,'+30% against a monster with a debuff a Racket move put on it'); }
  noCrit(()=>{ const {F,U,f0}=mk({nara:'nara_princess'}); go(F,U.nara,'unimpressed_sniff',f0.key); ok(!!f0.st.snubbed&&f0.st.snubbed.racket===true,'a debuff put by a Racket move is remembered as one (Snubbed from the Racket Unimpressed Sniff)');
    const {F:F2,U:U2,f0:g0}=mk({tom:'tom_flier'}); go(F2,U2.tom,'overhead_bin_bag_bash',g0.key); ok(!!g0.st.bag_bash&&!g0.st.bag_bash.racket,'and not for a Clobber move (Bag Bashed)'); });
  noCrit(()=>{ const {F,U,f0}=mk({tnb:'tnb_scream'}); const S=SK.flying_popcorn_jump_scare; ok(S.pep===2&&S.power==='standard','You Gotta Fold It: 2 Pep and a standard hit now');
    const p0=U.tnb.pep; go(F,U.tnb,'flying_popcorn_jump_scare',f0.key); ok(U.tnb.pep===p0-2&&!!f0.st.spooked&&f0.st.spooked.racket===true,'it spends 2 Pep and leaves the monster Greased (a Racket debuff)'); });
  noCrit(()=>{ const {F,U,f0,f1}=mk({tnb:'tnb_scream'}); const nx=F.party.filter(p=>p!==U.tnb).sort((a,b)=>a.wait-b.wait)[0],w=nx.wait,b=go(F,U.tnb,'dont_go_in_the_basement','*');
    ok(!!f0.st.strung_up&&!!f1.st.strung_up&&ST.strung_up.mods[0].stat==='spd'&&ST.strung_up.mods[0].v===-.15,'Chicago Cheese Pull: Strung Up (15% less Speed) on every monster');
    ok(has(b,'pull',x=>x.n===20)&&nx.wait<w,'and the next family member still moves 20 ticks up: '+w.toFixed(1)+' to '+nx.wait.toFixed(1)); });
  noCrit(()=>{ const {F,U,f0,f1}=mk({tnb:'tnb_scream'}); for(const f of [f0,f1]) f.pips=f.maxPips=4; add(F,f1,'slow',{src:U.tom}); add(F,f1,'bleed',{src:U.tom}); add(F,f0,'slow',{src:U.tom});
    const a=f1.pips; go(F,U.tnb,'act_three_mask_reveal',f1.key); const lost2=a-f1.pips; const c=f0.pips; U.tnb.pep=10; go(F,U.tnb,'act_three_mask_reveal',f0.key); const lost1=c-f0.pips;
    ok(lost2>=2&&lost2>lost1,'Compliments of the Chef: 2 Composure pips off a monster with 2 or more debuffs, fewer with one: '+lost2+' against '+lost1); });
  // Colossal Speckled-Clay Planter (Updated): same id, Clobber and Razzle, the vessel is named for the planter
  noCrit(()=>{ const S=SK.grand_amphora_masterpiece; ok(S.name==='Colossal Speckled-Clay Planter'&&S.flavor.join()==='clobber,razzle'&&/speckled/.test(S.desc)&&G('B3_HAZARDS').amphora.name==='Speckled Planter','Colossal Speckled-Clay Planter (Updated): Clobber and Razzle, a speckled stoneware planter, id kept'); });

  // ---------- 5. Nara ----------
  noCrit(()=>{ const {F,U,f0}=mk(); const nx=F.party.filter(p=>p!==U.nara).sort((a,b)=>a.wait-b.wait)[0],w=nx.wait,b=go(F,U.nara,'clingy_shin_lean',f0.key);
    ok(hits(b,f0.key).length===1&&hits(b,f0.key)[0].flavor==='drench'&&!!f0.st.drenched,'Clingy Shin-Lean: one light Drench hit on the monster, Drenched');
    ok(nx.wait<w&&!!nx.st.shin_leaned&&!!U.nara.st.shin_leaned&&ST.shin_leaned.mods[0].v===.20,'the family member due next moves up (15 ticks) and, with Nara, gets 20% more Evasion: '+w.toFixed(1)+' to '+nx.wait.toFixed(1)); });
  noCrit(()=>{ const {F,U,f0}=mk({nara:'nara_pup'}); f0.st={}; const b=go(F,U.nara,'doorbell_panic_bark',f0.key); ok(hits(b,f0.key)[0].flavor==='racket'&&has(b,'push',x=>x.tgt===f0.key&&x.n===25)&&!f0.st.drenched,'Doorbell Panic Bark: a heavy Racket hit pushed 25 ticks back, no Drenched without a Detonation');
    const {F:F2,U:U2,f0:g0}=mk({nara:'nara_pup'}); add(F2,g0,'toasty',{src:U2.tom}); const b2=go(F2,U2.nara,'doorbell_panic_bark',g0.key);
    ok(has(b2,'detonate',x=>x.tgt===g0.key)&&!!g0.st.drenched&&!g0.st.toasty,'with a Detonation (Panic Boil! on Toasty) the monster is Drenched again afterward: '+J(Object.keys(g0.st))); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({nara:'nara_guard'},MIX); const b=go(F,U.nara,'backyard_squirrel_lunge',f2.key);
    ok(f2.row==='front'&&!!f2.st.my_toy&&hits(b,f2.key).length===1&&hits(b,f2.key)[0].flavor==='clobber','Backyard Squirrel Lunge: a standard Clobber hit on a Back-row monster pulls it to the Front and marks it My Toy: '+f2.row);
    const {F:F2,U:U2}=mk({nara:'nara_guard'},[{id:'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'back'}]); const h=F2.foes[3]; h.hp=h.maxHp=9999; go(F2,U2.nara,'backyard_squirrel_lunge',h.key);
    ok(h.row==='back'&&!!h.st.my_toy,'a full Front row takes nobody; it is still hit and marked'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({nara:'nara_guard'},MIX); const w0=f0.spd,b=go(F,U.nara,'porch_rail_perimeter_bark','row:front');
    ok(hits(b,f0.key).map(h=>h.flavor).join()==='clobber,racket'&&!!f0.st.perimeter_barked&&!!f1.st.perimeter_barked&&!f2.st.perimeter_barked&&ST.perimeter_barked.mods[0].v===-.15,'Porch-Rail Perimeter Bark: Clobber and Racket on the row, 15% less Speed on that row only');
    ok(!!U.nara.st.counter_bite&&ST.counter_bite.dur.n===2,'and Nara is in a counter-bite stance for 2 turns'); });
  noCrit(()=>{ const {F,U,f0}=mk({nara:'nara_guard'}); U.nara.st={}; add(F,U.nara,'counter_bite',{src:U.nara});
    for(const p of F.party) if(p!==U.nara) { p.hp=0; p.ko=true; }
    f0.force='wobble'; F.acting=f0; const h0=f0.hp; let n=0; for(;n<6&&f0.hp===h0;n++) { F.acting=f0; foeTurn(F,f0); }
    ok(f0.hp<h0,'Counter-bite: a monster that hits Nara in melee takes a Clobber bite back: '+(h0-f0.hp)+' after '+n+' turns'); });
  noCrit(()=>{ const {F,U,f0}=mk({nara:'nara_princess'}); add(F,U.nara,'fatigue',{src:f0}); add(F,U.nara,'slow',{src:f0}); const b=go(F,U.nara,'floor_kibble_nose_shove',f0.key);
    ok(hits(b,f0.key)[0].flavor==='racket'&&!!f0.st.nose_shoved&&ST.nose_shoved.mods[0].v===-.20,'Floor-Kibble Nose Shove: a standard Racket hit and 20% less Defense');
    const left=['fatigue','slow'].filter(i=>U.nara.st[i]),moved=['fatigue','slow'].filter(i=>f0.st[i]);
    ok(left.length===1&&moved.length===1&&left[0]!==moved[0],'one debuff moves from Nara onto the monster, the other stays: left '+left+', moved '+moved);
    const {F:F2,U:U2,f0:g0}=mk({nara:'nara_princess'}); go(F2,U2.nara,'floor_kibble_nose_shove',g0.key); ok(!g0.st.fatigue&&!g0.st.slow,'with no debuff on Nara nothing moves'); });
  noCrit(()=>{ const {F,U,f0}=mk({nara:'nara_princess'}); for(const p of F.party) { add(F,p,'slow',{src:f0}); add(F,p,'fatigue',{src:f0}); add(F,p,'bleed',{src:f0}); }
    go(F,U.nara,'velvet_cushion_claim',U.nara.key); ok(F.party.every(p=>p.st.cushion_claim&&!p.st.slow&&!p.st.fatigue&&p.st.bleed),'Velvet-Cushion Claim: the whole family gets Royal Cushion, and loses Slow and Fatigue but not other debuffs');
    const M=ST.cushion_claim.mods; ok(M.some(m=>m.stat==='spd'&&m.v===.15)&&M.some(m=>m.stat==='crit'&&m.v===.15)&&ST.cushion_claim.dur.n===2,'15% more Speed and Crit Rate for 2 turns'); });

  // ---------- 6. Boppy ----------
  noCrit(()=>{ const {F,U,f0}=mk(); add(F,f0,'guard_stance',{src:f0}); const b=go(F,U.boppy,'brass_keyring_jingle',f0.key);
    ok(hits(b,f0.key).map(h=>h.flavor).join()==='clobber,racket'&&!f0.st.guard_stance&&!!f0.st.keyring_rattled&&ST.keyring_rattled.mods[0].v===-.20,'Brass-Keyring Jingle: Clobber and Racket, 20% less Defense, and the Guard Stance ends'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk(null,MIX); const b=go(F,U.boppy,'cellblock_roll_call_whistle','row:front');
    ok(hits(b,f0.key).length===1&&!!f0.st.roll_called&&!!f1.st.roll_called&&!f2.st.roll_called&&ST.roll_called.mods[0].stat==='atk'&&ST.roll_called.mods[0].v===-.20,'Cellblock Roll-Call Whistle: a Racket hit and 20% less Attack on the row');
    const c=Object.assign({F,actor:U.boppy,beats:[],g:0,targets:[f2],hit:[f2]},{}); add(F,f2,'roll_called',{src:U.boppy}); OPS.row(F,c,{op:'row',row:'front',to:'target'}); ok(f2.row==='back','and a monster with it cannot change rows (the row op leaves it)');
    delete f2.st.roll_called; add(F,f2,'slow',{src:f2}); OPS.row(F,c,{op:'row',row:'front',to:'target'}); ok(f2.row==='front','while one without it still can'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk(null,[{id:'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'front'}]); const b=go(F,U.boppy,'crushed_flake_finger_flick',f1.key);
    ok(SK.crushed_flake_finger_flick.power==='heavy'&&hits(b,f1.key).length===1&&!!f0.st.toasty&&!!f1.st.toasty&&!!f2.st.toasty,'Crushed-Flake Finger Flick: a heavy Sizzle hit, Toasty on it and on both monsters beside it');
    ok(hits(b,f0.key).length===0&&hits(b,f2.key).length===0,'the neighbors are not hit'); });
  noCrit(()=>{ const {F,U,f0}=mk(null); f0.pips=f0.maxPips=4; const a=f0.pips; go(F,U.boppy,'back_porch_scoville_dare',f0.key); const plain=a-f0.pips;
    const R=mk(null); R.f0.pips=R.f0.maxPips=4; add(R.F,R.U.boppy,'spiced_up',{src:R.U.boppy}); const b=R.f0.pips; const bb=go(R.F,R.U.boppy,'back_porch_scoville_dare',R.f0.key); const spiced=b-R.f0.pips;
    ok(hits(bb,R.f0.key).map(h=>h.flavor).join()==='sizzle,racket'&&!!R.f0.st.toasty&&has(bb,'detonate',x=>x.tgt===R.f0.key)&&!!R.f0.st.scoville_dared&&ST.scoville_dared.mods[0].v===-.25&&SK.back_porch_scoville_dare.power==='heavy','Back-Porch Scoville Dare: a heavy Sizzle and Racket hit and 25% less Attack');
    ok(spiced===plain+1,'1 more Composure pip comes off when Boppy is Spiced Up: '+spiced+' against '+plain); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({boppy:'boppy_angler'},MIX); const t0=U.boppy.counters.tally||0,b=go(F,U.boppy,'chum_bucket_wake_splash','row:front');
    ok(hits(b,f0.key).length===1&&hits(b,f0.key)[0].flavor==='drench'&&!!f0.st.wake_splashed&&!!f1.st.wake_splashed&&!f2.st.wake_splashed&&ST.wake_splashed.mods[0].v===-.20&&!!f0.st.drenched,'Chum-Bucket Wake Splash: a Drench hit on the row, Drenched and 20% less Evasion');
    ok(U.boppy.counters.tally===t0+1,'and 1 Whopper Tally (the Trait counts every Angler action): '+t0+' to '+U.boppy.counters.tally); });
  noCrit(()=>{ const {F,U,f0}=mk({boppy:'boppy_angler'}); const w=F.party.filter(p=>p!==U.boppy).map(p=>p.wait),t0=U.boppy.counters.tally||0,b=go(F,U.boppy,'twin_throttle_sound_swell',U.boppy.key);
    const w2=F.party.filter(p=>p!==U.boppy).map(p=>p.wait); ok(w2.every((x,i)=>x<w[i])&&has(b,'pull'),'Twin-Throttle Sound Swell: every other family member moves up the turn bar');
    ok(shieldTotal(U.boppy)>=Math.round(U.boppy.maxHp*.24)&&F.party.filter(p=>p!==U.boppy).every(p=>!shieldTotal(p)),'Boppy gets a shield of 25% of Max HP, nobody else does: '+shieldTotal(U.boppy));
    ok(U.boppy.counters.tally===t0+1,'and 1 Whopper Tally'); });
  // 1970 Cross-Country Story (Retuned)
  noCrit(()=>{ const {F,U,f0}=mk(); const b=go(F,U.boppy,'cross_country_story_1970',f0.key);
    ok(SK.cross_country_story_1970.power==='standard'&&hits(b,f0.key).length===1&&hits(b,f0.key)[0].flavor==='racket','1970 Cross-Country Story (Retuned): now a standard Racket hit');
    ok(!!f0.st.slow&&!!U.boppy.st.slow&&!!f0.st.story_lock&&!!f0.st.fatigue,'and it still slows Boppy and the monster, locks its aim onto Boppy, and now inflicts Fatigue: '+J(Object.keys(f0.st))); });

  // ---------- 7. The seams on their own ----------
  for(const w of ['detonated','targetDebuffs2','actorSpiced']) ok(G('B3_EFFECT_WHEN').includes(w),'the effect condition '+w+' is known to the data check');
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk(null,[{id:'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'front'}]); const c={F,actor:U.tnb,beats:[],g:0,targets:[f1],hit:[f1]};
    ok(G('b3Who')(F,c,'targetNeighbors').length===2&&!G('b3Who')(F,c,'targetNeighbors').includes(f1),'targetNeighbors: the monsters standing next to the first one chosen'); });
  noCrit(()=>{ const {F,U,f0}=mk(); const c={F,actor:U.nara,beats:[],g:0,targets:[f0],hit:[f0]}; add(F,U.nara,'strung_up',{src:f0}); add(F,U.nara,'slow',{src:f0});
    OPS.passDebuff(F,c,{op:'passDebuff',to:'target'}); ok(Object.keys(f0.st).length===1&&Object.keys(U.nara.st).length===1,'passDebuff moves exactly 1 debuff: '+J(Object.keys(f0.st))+' '+J(Object.keys(U.nara.st)));
  });
};
