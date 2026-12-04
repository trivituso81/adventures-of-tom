// tools/b3-check-v12f-paths.js — the rule checks of the fork paths written for one Skill alone (spec v12.1 section 4, Stage C, build v12ledger). Loaded by tools/b3-check-v12f.js.
// One function per path, keyed 'skill id:A' or 'skill id:B'. Each plays the Skill twice in the same fight (seed, foes and Pep alike), once with no path and once with the path on, and returns
// '' when the path did what its line says, or one sentence when it did not. The template paths are checked in b3-check-v12f.js.
'use strict';
module.exports=function(X) {
  const {G,near,J,SK,ST,HZ,R,pair,play,derive,forkFor,dmgBeats,dmgTotal,healTotal,shieldTotal,foeTurn,reactions,runEffects,mult,stat,T_}=X;
  const hit=G('b3Hit'),later=G('b3RunLater'),forkDerive=G('b3ForkDerive'),tripHazard=G('b3HazardTrip'),beginTurn=G('b3BeginTurn');
  const U=(r,k)=>[...r.F.party,...r.F.foes].find(u=>u.key===k);
  const n=(r,k,id)=>{ const u=U(r,k); return u&&u.st[id]?u.st[id].n:0; };
  const sh=(r,k)=>U(r,k).shields.reduce((s,y)=>s+y.amt,0);
  const beats=(r,t)=>r.b.filter(b=>b.t===t);
  // a status or Prime put on k by the move: still there, or put on in a beat (a Prime a later effect of the same move used up counts too)
  const had=(r,k,id)=>n(r,k,id)>0||r.b.some(b=>b.tgt===k&&b.id===id&&(b.t==='status'||b.t==='prime'));
  const gain=(x,k,id,want)=>{ const a=n(x.base,k,id),b=n(x.fk,k,id); return (a===0&&b>0&&(want==null||b===want))?'':k+' '+id+': '+a+' > '+b+(want!=null?' (wanted '+want+')':''); };
  const gainBeat=(x,k,id)=>(!had(x.base,k,id)&&had(x.fk,k,id))?'':k+' '+id+' not put on by the path';
  const gone=(x,k,id)=>(n(x.base,k,id)>0&&n(x.fk,k,id)===0)?'':k+' '+id+': '+n(x.base,k,id)+' > '+n(x.fk,k,id)+' (wanted it taken off)';
  const cnt=(r,t,f)=>r.b.filter(b=>b.t===t&&(!f||f(b))).length;
  // the status a unit carries that is a variant of `id` (the row the path put on): its data row, or null
  const variant=(r,k,id)=>{ const u=U(r,k),v=u&&Object.keys(u.st).find(i=>i.startsWith(id+'_f')); return v?ST[v]:null; };
  const mod=(S,stat_,pred)=>S&&S.mods.find(m=>m.stat===stat_&&(!pred||pred(m)));
  const sum=(a)=>a.reduce((s,y)=>s+y,0);
  // a monster's act on the family, run as the monsters do (hooks and reactions included): fx is the effect list, default one standard hit
  const foeAct=(r,fi,tk,fx,tags,flavor)=>{ const F=r.F,f=F.foes[fi],t=U(r,tk),fl=flavor||'clobber',list=fx||[{op:'damage'}];
    const targets=tags&&tags.includes('aoe')?F.party.filter(p=>p.hp>0):[t];
    const c={F,actor:f,src:f,skill:{id:'x',flavor:[fl],power:'standard',hits:1,target:tags&&tags.includes('aoe')?'all_foes':'foe',effects:list,slot:'s1',tags:[]},targets,hit:[],beats:[],g:'pre',detonated:{},reacted:{},tags:tags||['melee'],ledger:{},outExtra:{}};
    const hp=t.hp; runEffects(F,c,list); reactions(F,c.beats); return {c,dmg:hp-t.hp,beats:c.beats}; };
  const both=(x,fn)=>{ x.base.x=fn(x.base); x.fk.x=fn(x.fk); return x; };
  const buffs=['zoomies','victory_trot','protein_boost','tandem_lane'];
  const kind=(u,k)=>Object.keys(u.st).filter(i=>ST[i].kind===k).length;
  const hpLost=(r,k)=>{ const u=U(r,k); return u.maxHp-u.hp; };
  const splashOn=(r,k)=>r.b.filter(b=>b.t==='hit'&&b.tgt===k&&b.splash).reduce((s,y)=>s+y.dmg,0);
  const out={};
  const row=(id,p,fn)=>{ out[id+':'+p]=fn; };

  // ================================ Tom ================================
  row('zone_one_blockade','A',()=>{ const x=pair('zone_one_blockade','A'); both(x,r=>foeAct(r,0,'p0')); return gain(x,'f0','slow',2)||T_(n(x.base,'f0','slow')===0,'the plain counter already slows'); });
  row('zone_one_blockade','B',()=>{ const x=pair('zone_one_blockade','B'),u=x.fk.u,want=u.maxHp*R.fork.poise*mult(u,'healGiven')*R.stars.pot;
    return T_(sh(x.base,'p0')===0&&sh(x.fk,'p0')>0,'no shield on cast: '+sh(x.fk,'p0'))||T_(Math.abs(sh(x.fk,'p0')/want-1)<.12,'the shield is '+sh(x.fk,'p0')+', 15% Max HP is about '+Math.round(want)); });
  row('suite_door_slide','A',()=>{ const x=pair('suite_door_slide','A'); both(x,r=>foeAct(r,0,'p1')); const a=U(x.base,'p0').pep,b=U(x.fk,'p0').pep;
    return T_(b-a===1,'a redirected hit pays Tom '+(a)+' > '+(b)+' Pep (wanted 1 more)'); });
  row('suite_door_slide','B',()=>{ const x=pair('suite_door_slide','B'); both(x,r=>foeAct(r,0,'p1',[{op:'damage'},{op:'status',id:'slow',to:'target'}],['aoe']));   // an area act is not redirected: its riders reach every family member
    return T_(!!variant(x.fk,'p1','suite_door'),'the covered ally does not wear the Privacy Screen')||T_(n(x.base,'p1','slow')>0,'the plain Skill already blocks riders')||T_(n(x.fk,'p1','slow')===0,'the rider got through the screen: slow '+n(x.fk,'p1','slow'))||T_(n(x.fk,'p0','slow')>0&&n(x.fk,'p2','slow')>0,'only the covered ally is safe'); });
  row('cartridge_blow','A',()=>{ const x=pair('cartridge_blow','A'); return gain(x,'f0','dust_storm',2)||T_(ST.dust_storm.mods[0].v===-.20,'-20% Def'); });
  row('cartridge_blow','B',()=>{ const x=pair('cartridge_blow','B'),main=x.fk.b.find(b=>b.t==='hit'&&b.tgt==='f0'&&!b.splash),sp=x.fk.b.filter(b=>b.t==='hit'&&b.splash&&b.tgt!=='f0');
    return T_(sp.length===1,sp.length+' second hits (wanted 1)')||T_(Math.abs(sp[0].dmg/main.dmg-.6)<.1,'second hit '+sp[0].dmg+' of '+main.dmg)||T_(!x.base.b.some(b=>b.splash&&b.tgt!=='f0'),'the plain Skill already splashes'); });
  // Winged Shell: the surge goes off when the monster winds up its next act (the way tools/b3-check-s5b.js drives it)
  const surge=(id,p,pre)=>{ const r=play(id,p,{pre}); const f0=r.F.foes[0]; f0.turns=5; f0.lastUse={}; r.sb=[...foeTurn(r.F,f0),...foeTurn(r.F,f0)]; return r; };
  const surgeDmg=(r,k,splash)=>sum(r.sb.filter(b=>b.t==='hit'&&b.tgt===k&&/^r/.test(String(b.g))&&!!b.splash===!!splash).map(b=>b.dmg));
  row('winged_shell_lock_on','A',()=>{ const pre={foes:{0:['zoomies']}},a=surge('winged_shell_lock_on',null,pre),b=surge('winged_shell_lock_on','A',pre),la=surgeDmg(a,'f0'),lb=surgeDmg(b,'f0'),c=surge('winged_shell_lock_on','A',{}),d=surge('winged_shell_lock_on',null,{});
    return T_(la>0,'the plain surge did nothing')||T_(Math.abs(lb/la-1.5)<.05,'the surge on a buffed monster did '+la+' then '+lb+' (wanted 1.5x)')||T_(surgeDmg(c,'f0')>=surgeDmg(d,'f0')&&surgeDmg(c,'f0')<surgeDmg(d,'f0')*1.6,'an unbuffed monster that is not the fastest takes the plain surge or the bonus (it is the fastest here)'); });
  row('winged_shell_lock_on','B',()=>{ const a=surge('winged_shell_lock_on',null,{}),b=surge('winged_shell_lock_on','B',{}),main=surgeDmg(b,'f0'),sp=sum(['f1','f2'].map(k=>surgeDmg(b,k,true))),sp0=sum(['f1','f2'].map(k=>surgeDmg(a,k,true)));
    return T_(sp>0&&sp0===0&&main>0,'the surge splashed '+sp0+' then '+sp)||T_(Math.abs(sp/main-.5)<.15&&surgeDmg(b,'f0')===surgeDmg(a,'f0'),'splash '+sp+' of '+main+' (wanted half), the surge itself the same'); });
  row('sheet_pan_bribe','A',()=>{ const o={pre:{hurt:.4}},x=pair('sheet_pan_bribe','A',o),first=r=>r.b.find(b=>b.t==='heal'&&b.tgt==='p1'),a=first(x.base),b=first(x.fk);
    return T_(a&&b,'no heal')||T_(Math.abs(b.n/a.n-.25/R.heal.small)<.12,'first heal '+a.n+' then '+b.n+' (wanted x'+(.25/R.heal.small).toFixed(2)+')'); });
  row('sheet_pan_bribe','B',()=>{ const o={pre:{hurt:.4}},x=pair('sheet_pan_bribe','B',o),run=r=>{ const bb=[]; later(r.F,r.u,bb); return bb; },a=run(x.base),b=run(x.fk),pl=bb=>bb.filter(y=>y.t==='pull'&&y.tgt==='p1').length;
    return T_(pl(b)-pl(a)===1,'Sugar Kick pulls: '+pl(a)+' > '+pl(b))||T_(b.some(y=>y.t==='pull'&&y.tgt==='p1'&&y.n===20),'the pull is 20 ticks: '+J(b.filter(y=>y.t==='pull').map(y=>y.n))); });
  row('five_hundred_degree_boule','A',()=>{ const o={pre:{foes:{'*':['drenched']}}},x=pair('five_hundred_degree_boule','A',o),lost=r=>sum(r.F.foes.map(f=>f.maxPips-f.pips));
    return T_(lost(x.fk)-lost(x.base)===x.fk.F.foes.length,'Composure lost '+lost(x.base)+' > '+lost(x.fk)+' for '+x.fk.F.foes.length+' Drenched monsters'); });
  row('five_hundred_degree_boule','B',()=>{ const o={pre:{setup:(F,u)=>{ u.counters.oven=1; }}},x=pair('five_hundred_degree_boule','B',o),u=x.fk.u,want=u.maxHp*.05*mult(u,'healGiven')*R.stars.pot,d=sh(x.fk,'p1')-sh(x.base,'p1');   // one stage (a family shield stops at 40% Max HP)
    return T_(Math.abs(d/want-1)<.15,'the shield grew '+Math.round(d)+', 5% Max HP more for 1 stage is about '+Math.round(want)); });
  // ================================ Grace ================================
  row('needoh_stretch_pass','A',()=>{ const o={pre:{allies:['slow','fatigue']}},x=pair('needoh_stretch_pass','A',o);
    return gone(x,'p1','slow')||gone(x,'p1','fatigue'); });
  row('needoh_stretch_pass','B',()=>{ const x=pair('needoh_stretch_pass','B'),v=variant(x.fk,'p1','stress_melted'),m=mod(v,'atk');
    return T_(!!v&&m&&m.v===.20,'Double Squeeze: no +20% Attack on the ally')||T_(!!mod(v,'spd'),'it keeps the Speed'); });
  row('crunchy_sugar_cube_pop','A',()=>{ const o={pre:{setup:(F)=>{ F.foes[0].charge={id:'zz',name:'Big Wind-Up',tags:['charge_up'],hits:'one'}; }}},x=pair('crunchy_sugar_cube_pop','A',o);
    return T_(cnt(x.fk,'interrupt')===1,'no act was cancelled')||gain(x,'f0','loud_crunch',2); });
  row('crunchy_sugar_cube_pop','B',()=>{ const o={pre:{setup:(F)=>{ F.foes[0].charge={id:'zz',name:'Big Wind-Up',tags:['charge_up'],hits:'one'}; }}},x=pair('crunchy_sugar_cube_pop','B',o),
      o2={},y=pair('crunchy_sugar_cube_pop','B',o2);
    return T_(U(x.fk,'p0').pep-U(x.base,'p0').pep===1,'cancelling a wind-up pays Grace '+U(x.base,'p0').pep+' > '+U(x.fk,'p0').pep)||T_(U(y.fk,'p0').pep===U(y.base,'p0').pep,'it pays with nothing to cancel'); });
  row('open_string_violin_screech','A',()=>{ const x=pair('open_string_violin_screech','A'),v=variant(x.fk,'f0','off_key');
    return T_(!!v&&mod(v,'atk')&&mod(v,'spd')&&mod(v,'spd').v===-.15,'Rosin Cloud: no -15% Spd next to the Atk cut'); });
  row('open_string_violin_screech','B',()=>{ const solo=[{id:'mudling',row:'front'}],x=pair('open_string_violin_screech','B',{foes:solo}),y=pair('open_string_violin_screech','B');
    return T_(Math.abs(dmgTotal(x.fk.F,x.fk.b)/dmgTotal(x.base.F,x.base.b)-1.35)<.06,'one monster: '+dmgTotal(x.base.F,x.base.b)+' then '+dmgTotal(x.fk.F,x.fk.b)+' (wanted 1.35x)')||T_(Math.abs(dmgTotal(y.fk.F,y.fk.b)/dmgTotal(y.base.F,y.base.b)-1)<.03,'three monsters: no bonus'); });
  const trip=(r,fi)=>{ const f=r.F.foes[fi],c={F:r.F,beats:[],outExtra:{},ledger:{},detonated:{},reacted:{},tags:[]}; tripHazard(r.F,f,{power:1,tags:['melee'],then:null},c); return c.beats; };
  row('bedazzle_gun_glue_trap','A',()=>{ const x=pair('bedazzle_gun_glue_trap','A'); both(x,r=>trip(r,0)); const a=hpLost(x.base,'f0'),b=hpLost(x.fk,'f0');
    return T_(a>0&&Math.abs(b/a-2)<.1,'the glue chip: '+a+' then '+b+' (wanted double)'); });
  row('bedazzle_gun_glue_trap','B',()=>{ const x=pair('bedazzle_gun_glue_trap','B'); both(x,r=>trip(r,0)); const v=ST.super_glued;
    return gain(x,'f0','super_glued',2)||T_(v.flags.includes('rowLock'),'Super-Glued does not lock the row')||T_(!x.base.F.foes[0].st.super_glued,'the plain glue locks the row'); });
  row('five_six_seven_eight','A',()=>{ const x=pair('five_six_seven_eight','A'); return gain(x,'p0','airborne',1)||T_(ST.airborne.flags.includes('airborne'),'Airborne is not the Airborne status'); });
  row('five_six_seven_eight','B',()=>{ const x=pair('five_six_seven_eight','B'),k=x.fk.F.foes.map(f=>f.key),who=k.filter(i=>n(x.fk,i,'slow')>0);
    return T_(who.length===1&&who.every(i=>n(x.base,i,'slow')===0),'Slow on the swapped monster: '+J(who))||T_(x.fk.u.st.airborne===undefined,'that path is not Aerial Prep'); });
  row('good_scrunchie_pirouette','A',()=>{ const x=pair('good_scrunchie_pirouette','A'),u=U(x.fk,'p0'),G_=G('b3Sum');
    return gain(x,'p0','double_turn',3)||T_(ST.double_turn.mods[0].stat==='critDmg'&&ST.double_turn.mods[0].v===.25,'+25% Crit Damage')||T_(G_(u,'critDmg')>=.25,'Crit Damage does not reach her: '+G_(u,'critDmg')); });
  row('good_scrunchie_pirouette','B',()=>{ const x=pair('good_scrunchie_pirouette','B'); return gain(x,'p1','poise_duet',3)||T_(n(x.fk,'p0','poise_duet')===0,'it went on Grace')||T_(ST.poise_duet.mods[0].stat==='crit'&&ST.poise_duet.mods[0].v===.25,'+25% Crit Rate'); });

  // ================================ Rose ================================
  row('the_floor_is_lava','A',()=>{ const x=pair('the_floor_is_lava','A'),bad=[];
    for(const f of x.fk.F.foes) { const b=x.fk.b.filter(y=>y.t==='hit'&&y.tgt===f.key&&!y.splash&&!y.tick).length; if((b>=1)!==(n(x.fk,f.key,'sour_batch')>0)||(b>=2)!==(n(x.fk,f.key,'sour_batch_2')>0)) bad.push(f.key+' '+b+' bounces, sour '+n(x.fk,f.key,'sour_batch')+'/'+n(x.fk,f.key,'sour_batch_2')); }
    return T_(!bad.length,J(bad))||T_(!x.base.F.foes.some(f=>f.st.sour_batch),'the plain Skill makes it sour'); });
  row('the_floor_is_lava','B',()=>{ const x=pair('the_floor_is_lava','B'),on=k=>x.fk.b.filter(y=>y.t==='hit'&&y.tgt===k&&!y.splash).length;
    return T_(on('f0')===3&&on('f1')===0&&on('f2')===0,'bounces on one monster: '+on('f0')+', '+on('f1')+', '+on('f2')); });
  row('giddyup_tata_launch','A',()=>{ const x=pair('giddyup_tata_launch','A'),v=variant(x.fk,'p2','giddyup'),m=mod(v,'atk'); return T_(!!v&&m&&m.v===.30,'the ally Attack buff is '+(m&&m.v)+' (wanted .30)'); });
  row('giddyup_tata_launch','B',()=>{ const x=pair('giddyup_tata_launch','B'); return T_(n(x.base,'f0','toasty')===2&&n(x.fk,'f0','toasty')===3,'Toasty '+n(x.base,'f0','toasty')+' > '+n(x.fk,'f0','toasty')); });
  row('tattered_lamby_boomerang','A',()=>{ const x=pair('tattered_lamby_boomerang','A'),run=r=>{ const bb=[]; later(r.F,r.u,bb); return bb; },a=run(x.base),b=run(x.fk),on=(bb,pred)=>bb.filter(y=>y.t==='shield'&&pred(y.tgt));
    return T_(on(b,k=>k!=='p0').length-on(a,k=>k!=='p0').length===1,'a shield for another ally: '+on(a,k=>k!=='p0').length+' > '+on(b,k=>k!=='p0').length)||T_(on(a,k=>k==='p0').length===1&&on(b,k=>k==='p0').length===1,'Rose keeps her own shield'); });
  row('tattered_lamby_boomerang','B',()=>{ const x=pair('tattered_lamby_boomerang','B'),v=variant(x.fk,'f0','lamby_stuck'),m=mod(v,'spd'); return T_(!!v&&m&&m.v===-.20,'Ankle Latch: no -20% Spd on the stuck monster'); });
  row('sofa_cushion_citadel','A',()=>{ const x=pair('sofa_cushion_citadel','A'),v=variant(x.fk,'p1','pillow_fort'),m=mod(v,'out');
    return T_(!!m&&m.v===.15&&m.when&&m.when.shielded&&m.when.flavorAny.includes('clobber')&&m.when.flavorAny.includes('sizzle'),'Pillow Turret: '+J(m)); });
  row('sofa_cushion_citadel','B',()=>{ const x=pair('sofa_cushion_citadel','B'),a=x.base.u.cd.sofa_cushion_citadel-x.base.F.round,b=x.fk.u.cd.sofa_cushion_citadel-x.fk.F.round;
    return T_(a===3&&b===2,'cooldown '+a+' > '+b); });
  row('supersonic_raspberry','A',()=>{ const x=pair('supersonic_raspberry','A'); return gain(x,'f0','rattled_loud',2)||T_(ST.rattled_loud.mods[0].stat==='atk'&&ST.rattled_loud.mods[0].v===-.25,'-25% Atk'); });
  row('supersonic_raspberry','B',()=>{ const o={pre:{peeve:['racket']}},x=pair('supersonic_raspberry','B',o),y=pair('supersonic_raspberry','B');
    return T_(U(x.fk,'p0').pep-U(x.base,'p0').pep===1,'a Pet Peeve hit pays Rose '+U(x.base,'p0').pep+' > '+U(x.fk,'p0').pep)||T_(U(y.fk,'p0').pep===U(y.base,'p0').pep,'it pays with no Pet Peeve'); });
  row('backup_lamby_bait_and_switch','A',()=>{ const x=pair('backup_lamby_bait_and_switch','A'),run=r=>{ const bb=[]; later(r.F,r.u,bb); return bb; },a=run(x.base),b=run(x.fk),crit=bb=>bb.some(y=>y.t==='hit'&&y.crit);
    return T_(!crit(a)&&crit(b),'the ambush crits: '+crit(a)+' > '+crit(b)); });
  row('backup_lamby_bait_and_switch','B',()=>{ const x=pair('backup_lamby_bait_and_switch','B'),v=variant(x.fk,'p0','lamby_hide'); both(x,r=>foeAct(r,0,'p1'));
    return T_(!!v&&v.flags.includes('decoy'),'Rose does not wear the decoy')||T_(x.fk.x.beats.filter(b=>b.t==='soak').length===1&&x.fk.x.dmg===0,'the hit on Grace was soaked: damage '+x.fk.x.dmg)||T_(x.base.x.dmg>0&&!U(x.base,'p0').st.lamby_hide_fb,'the plain Skill soaks it too'); });
  // ================================ Deedee ================================
  row('deedee_makes_it_better','A',()=>{ const o={pre:{hurt:.5}},x=pair('deedee_makes_it_better','A',o),a=cnt(x.base,'heal'),b=cnt(x.fk,'heal'),extra=healTotal(x.fk.b)-healTotal(x.base.b),want=R.heal.standard*.5*x.fk.u.maxHp;
    return T_(b-a===1,'heal beats '+a+' > '+b)||T_(extra>0&&extra<want*1.6&&extra>want*.4,'the bounce healed '+extra+', about '+Math.round(want)+' expected'); });
  row('deedee_makes_it_better','B',()=>{ const x=pair('deedee_makes_it_better','B'); return gain(x,'p1','all_better',2)||T_(ST.all_better.mods.some(m=>m.stat==='atk'&&m.v===.20),'+20% Atk'); });
  row('alcohol_swab_wipe','A',()=>{ const o={pre:{foes:{0:['zoomies','victory_trot']}}},x=pair('alcohol_swab_wipe','A',o); return T_(kind(U(x.base,'f0'),'buff')===1&&kind(U(x.fk,'f0'),'buff')===0,'buffs left on the monster: '+kind(U(x.base,'f0'),'buff')+' > '+kind(U(x.fk,'f0'),'buff')); });
  row('alcohol_swab_wipe','B',()=>{ const x=pair('alcohol_swab_wipe','B'); return gain(x,'f0','sharp_sting',2)||T_(n(x.fk,'f0','drenched')===2,'Drenched for 2 turns')||T_(ST.sharp_sting.mods[0].stat==='def'&&ST.sharp_sting.mods[0].v===-.20,'-20% Def'); });
  row('wet_floor_hazard','A',()=>{ const x=pair('wet_floor_hazard','A'),u=r=>r.F.hazards.find(h=>h.id.startsWith('wet_floor')); return T_(u(x.base).uses===2&&u(x.fk).uses===3,'trips: '+u(x.base).uses+' > '+u(x.fk).uses); });
  row('wet_floor_hazard','B',()=>{ const x=pair('wet_floor_hazard','B'); both(x,r=>trip(r,0)); const p=r=>r.x.filter(b=>b.t==='push');
    return T_(p(x.fk).length-p(x.base).length===1&&p(x.fk).some(b=>b.n===20),'pushes when a monster slips: '+p(x.base).length+' > '+p(x.fk).length+' '+J(p(x.fk).map(b=>b.n))); });
  row('hand_me_my_glasses_scrub','A',()=>{ const x=pair('hand_me_my_glasses_scrub','A'),a=U(x.base,'f0'),b=U(x.fk,'f0'),da=stat(a,'def'),db=stat(b,'def');
    return T_(Math.abs(db/da-.9)<.02,'Def '+da+' > '+db+' (wanted 10% less)'); });
  row('hand_me_my_glasses_scrub','B',()=>{ const o={pre:{foes:{0:['zoomies','victory_trot']}}},x=pair('hand_me_my_glasses_scrub','B',o),a=x.base.u.wait,b=x.fk.u.wait;
    return T_(Math.abs((a-b)-30)<=1,'Deedee waits '+a+' > '+b+' (wanted 30 less for 2 buffs)'); });
  row('warm_apple_muffins','A',()=>{ const x=pair('warm_apple_muffins','A'),k=['p0','p1','p2','p3'];
    return T_(k.every(i=>sh(x.base,i)===0&&sh(x.fk,i)>0),'shields: '+J(k.map(i=>sh(x.fk,i))))||T_(Math.abs(sh(x.fk,'p1')/(U(x.fk,'p1').maxHp*.15*mult(x.fk.u,'healGiven')*R.stars.pot)-1)<.12,'15% Max HP'); });
  row('warm_apple_muffins','B',()=>{ const x=pair('warm_apple_muffins','B'); return T_(n(x.fk,'p1','stuffed_ward')-n(x.base,'p1','stuffed_ward')===1&&n(x.fk,'p1','stuffed_ward')===3,'Stuffed Ward '+n(x.base,'p1','stuffed_ward')+' > '+n(x.fk,'p1','stuffed_ward')); });
  row('wine_o_clock_pour','A',()=>{ const x=pair('wine_o_clock_pour','A'),pep=r=>sum(['p1','p2','p3'].map(k=>U(r,k).pep)); return T_(pep(x.fk)-pep(x.base)===1,'allies Pep '+pep(x.base)+' > '+pep(x.fk)); });
  row('wine_o_clock_pour','B',()=>{ const x=pair('wine_o_clock_pour','B'); return T_(!had(x.base,'f2','drenched')&&n(x.fk,'f2','drenched')===2,'the monster behind is Drenched: '+n(x.base,'f2','drenched')+' > '+n(x.fk,'f2','drenched'))||T_(n(x.fk,'f0','drenched')>0&&n(x.fk,'f1','drenched')>0,'the hit row stays Drenched'); });
  // ================================ TNB ================================
  row('center_the_bowl','A',()=>{ const x=pair('center_the_bowl','A'),a=sh(x.base,'p1'),b=sh(x.fk,'p1'),mx=U(x.fk,'p1').maxHp; return T_(b>a&&b<=mx*.4+1,'shield '+a+' > '+b+' (Max HP '+mx+', the cap is 40%)'); });
  row('center_the_bowl','B',()=>{ const x=pair('center_the_bowl','B'),p=r=>r.b.filter(b=>b.t==='pull'&&b.tgt==='p1'); return T_(p(x.fk).length-p(x.base).length===1,'pulls on the ally: '+p(x.base).length+' > '+p(x.fk).length); });
  row('three_am_kiln_firing','A',()=>{ const o={pre:{foes:{'*':['toasty']}}},x=pair('three_am_kiln_firing','A',o); return gain(x,'f0','cone_ten',2)||gain(x,'f1','cone_ten',2); });
  row('three_am_kiln_firing','B',()=>{ const o={pre:{hurt:.5,setup:(F,u)=>{ for(const p of F.party) G('b3AddShield')(F,p,40,{src:u,clay:true}); }}},x=pair('three_am_kiln_firing','B',o),a=healTotal(x.base.b),b=healTotal(x.fk.b),want=sum(x.fk.F.party.map(p=>p.maxHp*.15*mult(x.fk.u,'healGiven')));
    return T_(b>a&&Math.abs((b-a)/want-1)<.2,'healing '+a+' > '+b+' (about '+Math.round(want)+' more expected)'); });
  row('e_bike_tag_along','A',()=>{ const x=pair('e_bike_tag_along','A'); return T_(U(x.fk,'p1').pep-U(x.base,'p1').pep===1,'ally Pep '+U(x.base,'p1').pep+' > '+U(x.fk,'p1').pep); });
  row('e_bike_tag_along','B',()=>{ const x=pair('e_bike_tag_along','B'); return gain(x,'p0','tandem_lane',2)||T_(ST.tandem_lane.mods[0].stat==='spd'&&ST.tandem_lane.mods[0].v===.15,'+15% Spd'); });
  row('waymo_tailgate_rescue','A',()=>{ const x=pair('waymo_tailgate_rescue','A'); return T_(x.fk.F.foes.every((f,i)=>n(x.fk,f.key,'dazzled')===3&&n(x.base,f.key,'dazzled')===2),'Dazzled turns '+J(x.base.F.foes.map(f=>n(x.base,f.key,'dazzled')))+' > '+J(x.fk.F.foes.map(f=>n(x.fk,f.key,'dazzled')))); });
  row('waymo_tailgate_rescue','B',()=>{ const x=pair('waymo_tailgate_rescue','B'),mx=U(x.fk,'p1').maxHp,want=mx*.25*mult(x.fk.u,'healGiven')*R.stars.pot,d=sh(x.fk,'p1')-sh(x.base,'p1');
    return T_(Math.abs(d/want-1)<.15,'the ally got a '+Math.round(d)+' shield, 25% Max HP is about '+Math.round(want)); });
  row('flying_popcorn_jump_scare','A',()=>{ const x=pair('flying_popcorn_jump_scare','A',{pre:{actor:['slow']}}),y=pair('flying_popcorn_jump_scare','A',{pre:{allies:['slow']}}),adj=G('b3Adjacent')(y.fk.F,y.fk.u).map(o=>o.key);
    return gone(x,'p0','slow')||T_(adj.length>=1&&adj.every(k=>n(y.fk,k,'slow')===0&&n(y.base,k,'slow')>0)||adj.length===0,'an ally beside TNB is not cleansed: '+J(adj.map(k=>n(y.fk,k,'slow'))))||T_(!y.fk.F.party.some(p=>!adj.includes(p.key)&&p!==y.fk.u&&n(y.fk,p.key,'slow')===0),'it cleansed someone who is not beside him'); });
  row('flying_popcorn_jump_scare','B',()=>{ const x=pair('flying_popcorn_jump_scare','B'); return gainBeat(x,'f0','toasty'); });
  row('dont_go_in_the_basement','A',()=>{ const x=pair('dont_go_in_the_basement','A'); return T_(['p0','p1','p2','p3'].every(k=>sh(x.base,k)===0&&sh(x.fk,k)>0),'every ally has a shield'); });
  row('dont_go_in_the_basement','B',()=>{ const x=pair('dont_go_in_the_basement','B'),v=variant(x.fk,'f0','strung_up'),m=mod(v,'spd'); return T_(!!v&&m&&m.v===-.25,'-25% Spd instead of -15%: '+(m&&m.v)); });

  // ================================ Nara ================================
  row('jittery_shake_it_off','A',()=>{ const x=pair('jittery_shake_it_off','A'); return gain(x,'f0','soaking_coat',1)||T_(ST.soaking_coat.mods[0].stat==='atk'&&ST.soaking_coat.mods[0].v===-.20,'-20% Atk'); });
  row('jittery_shake_it_off','B',()=>{ const x=pair('jittery_shake_it_off','B'); return gain(x,'p0','zoomies',2)||T_(ST.zoomies.mods[0].stat==='spd'&&ST.zoomies.mods[0].v===.25,'+25% Spd'); });
  row('vacuum_cleaner_bolt','A',()=>{ const x=pair('vacuum_cleaner_bolt','A'); return gain(x,'p1','behind_tom',1)||T_(ST.behind_tom.mods[0].v===.35,'35% less area damage'); });
  row('vacuum_cleaner_bolt','B',()=>{ const x=pair('vacuum_cleaner_bolt','B'); return gain(x,'f0','blind',1)||T_(!x.fk.F.foes[1].st.blind,'the second monster is blind too'); });
  row('relentless_tug_of_war','A',()=>{ const x=pair('relentless_tug_of_war','A'),v=variant(x.fk,'f0','tugged'),m=mod(v,'def'); return T_(!!v&&m&&m.v===-.30,'Jaw Lock: '+(m&&m.v)); });
  row('relentless_tug_of_war','B',()=>{ const o={pre:{foes:{0:['zoomies']}}},x=pair('relentless_tug_of_war','B',o),y=pair('relentless_tug_of_war','B'),lost=(r,k)=>U(r,k).maxPips-U(r,k).pips;
    return T_(lost(x.fk,'f0')-lost(x.base,'f0')===1,'Composure on the buffed monster '+lost(x.base,'f0')+' > '+lost(x.fk,'f0'))||T_(lost(y.fk,'f0')===lost(y.base,'f0'),'a bare monster loses one too'); });
  row('no_take_only_throw','A',()=>{ const o={pre:{foes:{0:['zoomies']}}},x=pair('no_take_only_throw','A',o),others=r=>r.F.party.filter(p=>p!==r.u&&p.st.zoomies).length;
    return T_(others(x.fk)-others(x.base)===1,'allies that got the stolen buff: '+others(x.base)+' > '+others(x.fk)); });
  row('no_take_only_throw','B',()=>{ const x=pair('no_take_only_throw','B'); return gain(x,'p0','victory_trot',2)||T_(ST.victory_trot.mods[0].stat==='spd'&&ST.victory_trot.mods[0].v===.25,'+25% Spd'); });
  row('weaponized_puppy_eyes','A',()=>{ const x=pair('weaponized_puppy_eyes','A'),v=variant(x.fk,'f0','puppy_eyes'),m=mod(v,'out'); return T_(!!v&&m&&m.v===-.45,'Tragic Tilt: '+(m&&m.v)); });
  row('weaponized_puppy_eyes','B',()=>{ const x=pair('weaponized_puppy_eyes','B'),p=r=>r.b.filter(b=>b.t==='push'&&b.tgt==='f0'); return T_(p(x.fk).length-p(x.base).length===1&&p(x.fk).some(b=>b.n===15),'pushes: '+p(x.base).length+' > '+p(x.fk).length); });
  row('only_off_your_plate','A',()=>{ const x=pair('only_off_your_plate','A'),v=variant(x.fk,'p1','plate_warm'),m=mod(v,'critDmg'); return T_(!!v&&m&&m.v===.25,'Prime Cut: '+(m&&m.v)); });
  row('only_off_your_plate','B',()=>{ const o={pre:{actor:['slow'],allies:['slow']}},x=pair('only_off_your_plate','B',o); return gone(x,'p0','slow')||gone(x,'p1','slow'); });

  // ================================ Boppy ================================
  row('nobody_gets_past_me','A',()=>{ const x=pair('nobody_gets_past_me','A'); both(x,r=>foeAct(r,0,'p0')); return gain(x,'f0','iron_cuff',2)||T_(ST.iron_cuff.mods[0].stat==='def'&&ST.iron_cuff.mods[0].v===-.15,'-15% Def'); });
  row('nobody_gets_past_me','B',()=>{ const x=pair('nobody_gets_past_me','B'),adj=G('b3Adjacent')(x.fk.F,x.fk.u).map(o=>o.key);
    return T_(adj.length>=1&&adj.every(k=>n(x.fk,k,'shift_commander')===2&&n(x.base,k,'shift_commander')===0),'the allies beside Boppy: '+J(adj))||T_(!x.fk.F.party.some(p=>p.st.shift_commander&&!adj.includes(p.key)),'someone not beside him got it')||T_(ST.shift_commander.mods[0].stat==='def'&&ST.shift_commander.mods[0].v===.20,'+20% Def'); });
  row('its_nothing_its_fine_chomp','A',()=>{ const x=pair('its_nothing_its_fine_chomp','A'),v=variant(x.fk,'p0','spiced_up'),m=mod(v,'crit'); return T_(!!v&&m&&m.v===.25,'Extra Raw: '+(m&&m.v)); });
  row('its_nothing_its_fine_chomp','B',()=>{ const x=pair('its_nothing_its_fine_chomp','B'),k=['p1','p2','p3'].filter(i=>n(x.fk,i,'spiced_share')>0);
    return T_(k.length===1,'one ally gets the jar: '+J(k))||T_(ST.spiced_share.mods[0].stat==='out'&&ST.spiced_share.mods[0].v===.20&&ST.spiced_share.mods[0].when.flavor==='sizzle','+20% Sizzle'); });
  row('pickle_jar_bomb_1989','A',()=>{ const x=pair('pickle_jar_bomb_1989','A'),k=x.fk.F.foes.map(f=>f.key); return T_(k.every(i=>n(x.base,i,'toasty')===2&&n(x.fk,i,'toasty')===3&&n(x.base,i,'five_alarm')===2&&n(x.fk,i,'five_alarm')===3),'Toasty and Five-Alarm turns '+J(k.map(i=>[n(x.base,i,'toasty'),n(x.fk,i,'toasty'),n(x.base,i,'five_alarm'),n(x.fk,i,'five_alarm')]))); });
  row('pickle_jar_bomb_1989','B',()=>{ const o={pre:{foes:{'*':['five_alarm']}}},x=pair('pickle_jar_bomb_1989','B',o); return T_(x.fk.F.foes.every(f=>f.st.melted_armor&&f.st.melted_armor.n===2)&&x.base.F.foes.every(f=>!f.st.melted_armor),'Melted Armor on the Five-Alarm monsters')||T_(ST.melted_armor.mods[0].v===-.30,'-30% Def'); });
  row('lead_sinker_boat_slam','A',()=>{ const x=pair('lead_sinker_boat_slam','A'); return gain(x,'f0','heavy_tackle',2)||T_(ST.heavy_tackle.mods[0].v===-.20,'-20% Def'); });
  row('lead_sinker_boat_slam','B',()=>{ const x=pair('lead_sinker_boat_slam','B'),a=x.base.u.counters.tally||0,b=x.fk.u.counters.tally||0; return T_(b-a===1,'Tally '+a+' > '+b); });
  row('trophy_striper_haul','A',()=>{ const o={pre:{hurt:.5}},x=pair('trophy_striper_haul','A',o),a=sum(x.base.b.filter(y=>y.t==='heal'&&y.tgt==='p0').map(y=>y.n)),b=sum(x.fk.b.filter(y=>y.t==='heal'&&y.tgt==='p0').map(y=>y.n)),want=x.fk.u.maxHp*.15*mult(x.fk.u,'healGiven');
    return T_(Math.abs((b-a)/want-1)<.15,'Boppy healed '+a+' > '+b+' (about '+Math.round(want)+' more expected)'); });
  row('trophy_striper_haul','B',()=>{ const x=pair('trophy_striper_haul','B'),p=r=>r.b.filter(b=>b.t==='push'),hitFoes=x.fk.F.foes.filter(f=>x.fk.b.some(b=>b.t==='hit'&&b.tgt===f.key&&!b.splash)).length;
    return T_(p(x.fk).length-p(x.base).length===hitFoes&&hitFoes>=2,'pushes '+p(x.base).length+' > '+p(x.fk).length+' for '+hitFoes+' monsters hit'); });

  // ================================ (Boppy, continued) ================================
  row('cross_country_story_1970','A',()=>{ const x=pair('cross_country_story_1970','A'),l=r=>U(r,'f0').maxPips-U(r,'f0').pips; return T_(l(x.fk)-l(x.base)===1,'Composure '+l(x.base)+' > '+l(x.fk)); });
  row('cross_country_story_1970','B',()=>{ const o={pre:{hurt:.5}},x=pair('cross_country_story_1970','B',o),h=r=>sum(r.b.filter(y=>y.t==='heal'&&y.tgt==='p0').map(y=>y.n)),want=x.fk.u.maxHp*.2*mult(x.fk.u,'healGiven');
    return T_(Math.abs((h(x.fk)-h(x.base))/want-1)<.15,'Boppy healed '+h(x.base)+' > '+h(x.fk)+' (about '+Math.round(want)+' more expected)'); });

  // ================================ Amy ================================
  row('burpee_blitz','A',()=>{ const o={pre:{setup:(F,u)=>{ u.counters.reps=3; }}},x=pair('burpee_blitz','A',o),gs=r=>G('b3GrantSkills')(r.F,r.u,r.F.grant).length;
    return T_(x.base.F.grant&&x.fk.F.grant&&x.base.F.grant.maxPep===2&&x.fk.F.grant.maxPep===3,'the mini-turn allows '+(x.base.F.grant&&x.base.F.grant.maxPep)+' then '+(x.fk.F.grant&&x.fk.F.grant.maxPep)+' Pep (wanted 2, then 3)')||T_(gs(x.fk)>gs(x.base),'Skills she may take in it: '+gs(x.base)+' > '+gs(x.fk)); });
  row('burpee_blitz','B',()=>{ const o={pre:{setup:(F,u)=>{ u.counters.reps=3; }}},x=pair('burpee_blitz','B',o),y=pair('burpee_blitz','B');
    return T_(sh(x.fk,'p0')>0&&sh(x.base,'p0')===0,'the shield with 3 Reps: '+sh(x.fk,'p0'))||T_(sh(y.fk,'p0')===0,'a shield with no Reps: '+sh(y.fk,'p0')); });
  row('pace_partner_run','A',()=>{ const x=pair('pace_partner_run','A'); return gain(x,'p1','pace_run_atk',2)||gain(x,'p0','pace_run_atk',2)||T_(ST.pace_run_atk.mods[0].stat==='atk'&&ST.pace_run_atk.mods[0].v===.20,'+20% Atk'); });
  row('pace_partner_run','B',()=>{ const o={pre:{actor:['slow','fatigue'],allies:['slow','fatigue']}},x=pair('pace_partner_run','B',o); return gone(x,'p0','slow')||gone(x,'p1','slow')||gone(x,'p0','fatigue')||gone(x,'p1','fatigue'); });
  row('green_pen_checkmark','A',()=>{ const x=pair('green_pen_checkmark','A'); return gain(x,'f0','slow',2); });
  row('green_pen_checkmark','B',()=>{ const x=pair('green_pen_checkmark','B'),g=gain(x,'f0','extra_credit',2),f=U(x.fk,'f0'),a=U(x.fk,'p1'); a.hp=Math.round(a.maxHp*.5); const hp=a.hp; X_hit(x.fk,a,f);
    return g||T_(a.hp>hp+a.maxHp*.05&&!f.st.extra_credit,'the next family member to hit it healed '+(a.hp-hp)+' (10% is about '+Math.round(a.maxHp*.1)+')'); });
  row('four_tab_binder','A',()=>{ const x=pair('four_tab_binder','A'),f=U(x.fk,'f0'),b=G('b3Cond'); return gain(x,'f0','quiet_corner',1)||T_(ST.quiet_corner.flags.includes('noBuff'),'Quiet Corner is not a buff lock'); });
  row('four_tab_binder','B',()=>{ const x=pair('four_tab_binder','B'),v=variant(x.fk,'f0','binder'),e=v&&v.on.mix.effects.find(y=>y.op==='pep'),b=ST.binder.on.mix.effects.find(y=>y.op==='pep'); return T_(!!e&&e.n===2&&b.n===1,'the Mix pays '+(e&&e.n)+' Pep (wanted 2, the plain one pays '+b.n+')'); });
  row('mom_arm_seatbelt_stop','A',()=>{ const x=pair('mom_arm_seatbelt_stop','A'),c=r=>r.F.party.filter(p=>p.st.seatbelt).length; return T_(c(x.base)===2&&c(x.fk)===3,'allies covered '+c(x.base)+' > '+c(x.fk)); });
  row('mom_arm_seatbelt_stop','B',()=>{ const x=pair('mom_arm_seatbelt_stop','B'); both(x,r=>foeAct(r,0,'p0',null,['aoe'])); const la=hpLost(x.base,'f0'),lb=hpLost(x.fk,'f0');
    return T_(la===0&&lb>0,'the scold: '+la+' > '+lb)||T_(variant(x.fk,'p0','seatbelt')!==null,'the ally has no Counter Scold'); });
  row('dairy_free_snack_pack','A',()=>{ const x=pair('dairy_free_snack_pack','A'); return T_(['p0','p1','p2','p3'].every(k=>n(x.base,k,'protein_boost')===0&&n(x.fk,k,'protein_boost')===2),'+15% Atk for 2 turns on every ally')||T_(ST.protein_boost.mods[0].v===.15,'+15%'); });
  row('dairy_free_snack_pack','B',()=>{ const o={pre:{hurt:.5}},x=pair('dairy_free_snack_pack','B',o),a=cnt(x.base,'heal'),b=cnt(x.fk,'heal'),extra=healTotal(x.fk.b)-healTotal(x.base.b),want=x.fk.u.maxHp*.15*mult(x.fk.u,'healGiven');
    return T_(b-a===1&&Math.abs(extra/want-1)<.3,'one more heal, '+extra+' of about '+Math.round(want)); });

  // ================================ Justin ================================
  row('demo_day_prybar','A',()=>{ const x=pair('demo_day_prybar','A'); return gain(x,'f0','crowbar_leverage',2)||T_(ST.crowbar_leverage.mods[0].v===-.20,'-20% Def'); });
  row('demo_day_prybar','B',()=>{ const o={pre:{setup:(F,u)=>{ G('b3AddShield')(F,F.foes[0],100,{src:u}); }}},x=pair('demo_day_prybar','B',o),d=sh(x.fk,'p0')-sh(x.base,'p0');
    return T_(Math.abs(d-50)<=8,'Justin gains '+Math.round(d)+' of the 100 shield (wanted half)'); });
  row('hang_fresh_drywall','A',()=>{ const x=pair('hang_fresh_drywall','A'),v=variant(x.fk,'p1','drywall'); return T_(!!v&&v.hits.n===3&&ST.drywall.hits.n===2,'Double Sheet blocks '+(v&&v.hits.n)); });
  row('hang_fresh_drywall','B',()=>{ const x=pair('hang_fresh_drywall','B'); both(x,r=>foeAct(r,0,'p1',null,['aoe'],'sizzle')); const dmg=r=>r.x.c.targets.length&&r.x.dmg;
    const a=hpLost(x.base,'p1'),b=hpLost(x.fk,'p1'); return T_(a>0&&Math.abs(b/a-.5)<.1,'a Sizzle area hit does '+a+' then '+b+' (wanted half)'); });
  row('dont_touch_the_copper_banner','A',()=>{ const x=pair('dont_touch_the_copper_banner','A'),c=r=>r.F.foes.filter(f=>f.st.copper_link).length,two=pair('dont_touch_the_copper_banner','A',{foes:[{id:'mudling',row:'front'},{id:'mudling',row:'front'}]});
    return T_(c(x.base)===2&&c(x.fk)===3,'monsters linked '+c(x.base)+' > '+c(x.fk))||T_(c(two.fk)===2,'with two monsters, two are linked: '+c(two.fk)); });
  row('dont_touch_the_copper_banner','B',()=>{ const x=pair('dont_touch_the_copper_banner','B'),k=x.fk.F.foes.filter(f=>f.st.copper_link).map(f=>f.key); return T_(k.length>=1&&k.every(i=>n(x.fk,i,'live_arc')===2)&&!x.fk.F.foes.some(f=>!f.st.copper_link&&f.st.live_arc),'Live Arc on the linked monsters: '+J(k))||T_(ST.live_arc.mods[0].v===.15&&ST.live_arc.mods[0].when.flavor==='razzle','15% more Razzle'); });
  row('main_breaker_flip','A',()=>{ const x=pair('main_breaker_flip','A'); return T_(['p0','p1','p2','p3'].every(k=>n(x.base,k,'surge_protector')===0&&n(x.fk,k,'surge_protector')===1),'the family wears it')||T_(ST.surge_protector.mods[0].v===.20,'20% less'); });
  row('main_breaker_flip','B',()=>{ const boss={setup:(F)=>{ F.foes[0].D=Object.assign({},F.foes[0].D,{role:'boss'}); }},lost=(r,k)=>U(r,k).maxPips-U(r,k).pips,x=pair('main_breaker_flip','B',{pre:boss}),y=pair('main_breaker_flip','B');   // the blackout it leaves is what makes a boss Wired
    return T_(lost(x.fk,'f0')-lost(x.base,'f0')===2,'Composure on a Wired Boss '+lost(x.base,'f0')+' > '+lost(x.fk,'f0'))||T_(lost(y.fk,'f0')===lost(y.base,'f0'),'a monster that is not a boss loses extra'); });
  row('flag_on_the_play','A',()=>{ const x=pair('flag_on_the_play','A'); return gain(x,'f0','unsportsmanlike',2)||T_(ST.unsportsmanlike.mods[0].stat==='atk'&&ST.unsportsmanlike.mods[0].v===-.20,'-20% Atk'); });
  row('flag_on_the_play','B',()=>{ const x=pair('flag_on_the_play','B'),p=r=>r.b.find(b=>b.t==='push'&&b.tgt==='f0'); return T_(p(x.base)&&p(x.fk)&&p(x.fk).n-p(x.base).n===10,'the push '+(p(x.base)&&p(x.base).n)+' > '+(p(x.fk)&&p(x.fk).n)); });
  row('giant_dad_sneeze','A',()=>{ const x=pair('giant_dad_sneeze','A'),p=r=>r.b.filter(b=>b.t==='pull'&&b.tgt!=='p0'); return T_(p(x.fk).length-p(x.base).length===1&&p(x.fk).some(b=>b.n===15),'pulls on an ally: '+p(x.base).length+' > '+p(x.fk).length); });
  row('giant_dad_sneeze','B',()=>{ const x=pair('giant_dad_sneeze','B'); return T_(x.fk.F.foes.every(f=>f.st.fatigue&&f.st.fatigue.n===2)&&x.base.F.foes.every(f=>!f.st.fatigue),'Fatigue on every monster'); });

  // ================================ Olivia ================================
  row('camera_crew_spotlight','A',()=>{ const x=pair('camera_crew_spotlight','A'),a=sum(['f1','f2'].map(k=>splashOn(x.base,k))),b=sum(['f1','f2'].map(k=>splashOn(x.fk,k))); return T_(a>0&&Math.abs(b/a-.45/.25)<.2,'splash '+a+' > '+b+' (wanted x1.8)'); });
  row('camera_crew_spotlight','B',()=>{ const x=pair('camera_crew_spotlight','B'); return gain(x,'f0','blind',1)||T_(!x.fk.F.foes[1].st.blind,'the second monster is blind'); });
  row('is_this_real_fact_check','A',()=>{ const o={pre:{foes:{0:['zoomies','victory_trot']}}},x=pair('is_this_real_fact_check','A',o); return T_(kind(U(x.base,'f0'),'buff')===1&&kind(U(x.fk,'f0'),'buff')===0,'buffs left '+kind(U(x.base,'f0'),'buff')+' > '+kind(U(x.fk,'f0'),'buff')); });
  row('is_this_real_fact_check','B',()=>{ const x=pair('is_this_real_fact_check','B'),v=variant(x.fk,'f0','fact_exposed'),m=mod(v,'def'),l=r=>U(r,'f0').maxPips-U(r,'f0').pips; return T_(!!v&&m&&m.v===-.30,'Live Chyron: '+(m&&m.v))||T_(l(x.fk)-l(x.base)===1,'Composure on the unbuffed monster '+l(x.base)+' > '+l(x.fk)); });
  row('diaper_bag_snack_drop','A',()=>{ const o={pre:{setup:(F,u)=>{ u.counters.momprep=3; }}},x=pair('diaper_bag_snack_drop','A',o),a=x.base.u.counters.momprep,b=x.fk.u.counters.momprep; return T_(b-a===1,'Mom Prep left '+a+' > '+b+' (one more is kept)'); });
  row('diaper_bag_snack_drop','B',()=>{ const o={pre:{actor:['fatigue','bleed'],allies:['fatigue','bleed']}},x=pair('diaper_bag_snack_drop','B',o); return gone(x,'p1','fatigue')||gone(x,'p1','bleed')||gone(x,'p0','fatigue'); });
  row('cool_mist_humidifier','A',()=>{ const o={pre:{hurt:.5}},x=pair('cool_mist_humidifier','A',o),v=variant(x.fk,'p1','cool_mist'),hp=r=>U(r,'p1').hp;
    both(x,r=>{ const bb=[]; const u=U(r,'p1'); const h=u.hp; beginTurn(r.F,u,bb); return u.hp-h; });
    return T_(!!v&&v.regen===.10,'Vitamin C Mist has no regen')||T_(x.fk.x-x.base.x>0&&Math.abs((x.fk.x-x.base.x)/(U(x.fk,'p1').maxHp*.10)-1)<.15,'a turn starts with '+x.base.x+' then '+x.fk.x+' HP back'); });
  row('cool_mist_humidifier','B',()=>{ const x=pair('cool_mist_humidifier','B'); return T_(x.fk.F.foes.every(f=>f.st.sticky_berry&&f.st.sticky_berry.n===2)&&x.base.F.foes.every(f=>!f.st.sticky_berry),'Sticky Berry on every monster')||T_(ST.sticky_berry.mods[0].stat==='acc'&&ST.sticky_berry.mods[0].v===-.20,'-20% Acc'); });
  row('criss_cross_double_under','A',()=>{ const o={pre:{setup:(F,u)=>{ u.counters.cadence=9; }}},x=pair('criss_cross_double_under','A',o),h=r=>r.b.filter(b=>b.t==='hit'&&b.tgt==='f0'&&!b.splash).length;
    return T_(h(x.base)===5&&h(x.fk)===6,'hits at the top of the ladder: '+h(x.base)+' > '+h(x.fk)); });
  row('criss_cross_double_under','B',()=>{ const x=pair('criss_cross_double_under','B'),v=variant(x.fk,'p0','criss_cross'),m=mod(v,'spd'); return T_(!!v&&m&&m.v===.20,'Footwork: '+(m&&m.v)); });
  row('better_than_bobby_hype','A',()=>{ const x=pair('better_than_bobby_hype','A'); return gain(x,'p0','sibling_rivalry',2)||T_(ST.sibling_rivalry.mods[0].stat==='atk'&&ST.sibling_rivalry.mods[0].v===.25,'+25% Atk'); });
  row('better_than_bobby_hype','B',()=>{ const x=pair('better_than_bobby_hype','B'),a=x.base.u.counters.cadence||0,b=x.fk.u.counters.cadence||0; return T_(b===3&&a<3,'Cadence '+a+' > '+b); });
  // a family member's hit on a monster (Extra Credit's mark)
  function X_hit(r,t,f) { const c={F:r.F,actor:t,src:null,skill:{id:'x',flavor:['clobber'],power:'standard',hits:1,target:'foe',effects:[],slot:'s1',tags:[]},targets:[f],hit:[],beats:[],g:'pre',detonated:{},reacted:{},tags:[],ledger:{}};
    hit(r.F,c,f,1,['clobber'],{},true); reactions(r.F,c.beats); }
  return out;
};
