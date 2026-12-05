'use strict';
// data/b3-bond-aura.js — Stage E part c (build v12bonds): the 45 Super Tag Team effects and 2-round auras of spec 5.3 (the last column), as data.
// Loads after data/b3-bond-fx.js (it adds `aura` to each B3_BOND_FX row) and data/b3-status.js. The rules are the game's own mods, flags and hooks plus engine/b3-bond-aura.js.
// A row's aura is a few statuses, `au<pair no><a (Bond I and II) or c (Bond III)><letter>`, put on the family (`allies`) or the monsters (`foes`, `backFoes`) by b3BondFx (engine/b3-bond.js);
//   `cast` is what the Super Tag Team does at once (a heal, Toasty on every monster, a shield), `cast3` the same at Bond III.
// Bond III: where the row prints a Bond III value it is used; where it prints none, the numbers are half again as big (`H`: whole percent, ties to the even number, as the spec's own v12.2 lines do:
//   15 -> 22, 25 -> 38, 35 -> 52) and an on or off effect lasts 3 rounds instead of 2 (`r3: 3` on that status). A line printed "for 2 rounds" at Bond III stays 2 rounds.
// Each number below is the printed one; where the spec prints none (a chip's size, a counter's power) the choice is listed in docs/handoff/v12bonds.md.
(function(){
  const round6=x=>Math.round(x*1e6)/1e6;
  const half=x=>{ const p=round6(x*100*1.5),f=Math.floor(p),d=round6(p-f); return (d===.5?(f%2===0?f:f+1):Math.round(p))/100; };
  const halfN=n=>{ const p=n*1.5,f=Math.floor(p),d=round6(p-f); return d===.5?(f%2===0?f:f+1):Math.round(p); };
  const pc=x=>Math.round(round6(x*100))+'%';
  const NM={tom:'Tom',grace:'Grace',rose:'Rose',deedee:'Deedee',boppy:'Boppy',tnb:'TNB',nara:'Nara',amy:'Amy',justin:'Justin',olivia:'Olivia'};
  const A={};
  // A status def: {to, mods:[[stat, v, when, selfWhen]], flags, on, extra:{...fields of the status}, r3 (rounds at Bond III when none is printed), unit/n (a monster's 1-turn status), short, d (the words the player reads)}
  A[1]=(r,P)=>({st:[{to:'allies',mods:[['cost',-P(1,2)],['crit',P(.15,.25)]],d:`Skills cost ${P(1,2)} less Pep (never under 1) and crit ${pc(P(.15,.25))} more.`}]});
  A[2]=(r,P,H)=>({st:[
    {to:'allies',mods:[['spd',P(.2,.3)]],d:`Speed +${pc(P(.2,.3))}.`},
    {to:'allies',r3:3,on:{afterHit:{carrier:'source',multiHit:true,effects:[{op:'splash',of:'hit',share:H(.15)/2,flavor:'racket',to:'target'},{op:'splash',of:'hit',share:H(.15)/2,flavor:'razzle',to:'target'}]}},d:`Every hit of a multi-hit move adds a Racket and a Razzle chip (${pc(H(.15))} of the hit in all).`}]});
  A[3]=(r,P,H)=>({cast:[{op:'heal',pct:.35,to:'allies'},{op:'shield',pct:P(.20,.30),to:'allies'}],st:[{to:'allies',mods:[['out',H(.15)],['reduce',H(.10)]],d:`+${pc(H(.15))} outgoing damage, ${pc(H(.10))} less damage taken.`}]});
  A[4]=(r,P)=>({cast:[{op:'prime',id:'toasty',to:'foes'}],st:[
    {to:'allies',mods:[['reduce',P(.30,.45)]],d:`${pc(P(.30,.45))} less damage from every source.`},
    {to:'allies',r3:3,on:{afterHit:{carrier:'target',from:'foe',tags:['melee'],react:true,limit:'round',effects:[{op:'damage',power:'light',flavor:['clobber']}]}},d:'Counters a melee hit with a light Clobber hit (once a round).'}]});
  A[5]=(r,P)=>({st:[
    {to:'allies',extra:{reflectAll:P(.30,.45)},d:`Every active shield throws ${pc(P(.30,.45))} of what it soaks back at the attacker.`},
    {to:'allies',on:{detonation:{carrier:'source',limit:'roundAll',effects:[{op:'pep',n:P(2,3),to:'carrier'}]}},d:`A Detonation refunds ${P(2,3)} Pep (once a round, inside the refund cap).`}]});
  A[6]=(r,P)=>({st:[{to:'allies',mods:[['eva',P(.25,.35)],['atk',P(.20,.30)]],d:`Evasion +${pc(P(.25,.35))}, Attack +${pc(P(.20,.30))}.`}]});
  A[7]=(r,P)=>({cast:[{op:'interrupt',to:'foes'}],st:[{to:'allies',mods:[['moveRec',-P(.2,.3)]],d:`Recovery Ticks ${pc(P(.2,.3))} shorter.`}]});
  A[8]=(r,P)=>({cast:[{op:'status',id:'bd_def_d25',n:2,to:'foes'}],st:[
    {to:'allies',mods:[['def',P(.25,.38)]],d:`Defense +${pc(P(.25,.38))}.`},
    {to:'allies',on:{afterHit:{carrier:'source',limit:'roundAll',effects:[{op:'composure',n:1,to:'target'}]}},d:'One extra Composure pip shaved on a hit (once a round).'}].concat(r?[
    {to:'allies',on:{afterHit:{carrier:'source',limit:'roundAll',effects:[{op:'composure',n:1,to:'target'}]}},d:'A second extra Composure pip shaved on a hit (once a round).'}]:[])});
  A[9]=(r,P)=>({st:[{to:'foes',flags:['resistStep'],short:'RESIST DOWN',d:'Its Resistances step down one tier.'},{to:'allies',mods:[['crit',P(.2,.3)]],d:`Crit Rate +${pc(P(.2,.3))}.`}]});
  A[10]=(r,P,H)=>({st:[{to:'allies',mods:[['spd',P(.2,.3)],['critDmg',H(.15)]],d:`Speed +${pc(P(.2,.3))}, Crit Damage +${pc(H(.15))}.`},{to:'allies',flags:['noPush'],r3:3,d:'Cannot be pushed back on the turn bar.'}]});
  A[11]=(r,P)=>({cast:[{op:'heal',pct:.25,to:'allies'}],st:[{to:'allies',flags:['debuffImmune'],on:{turnStart:{carrier:'source',effects:[{op:'heal',pct:P(.10,.15),to:'carrier'}]}},d:`Debuffs from the monsters do not land. Heals ${pc(P(.10,.15))} Max HP as the turn starts.`}]});
  A[12]=(r,P)=>({st:[{to:'allies',flags:['counterX2'],d:'Counters build twice as fast.'},{to:'allies',mods:[['reduce',P(.25,.38),{aoe:true}]],d:`${pc(P(.25,.38))} less damage from area attacks.`}]});
  A[13]=(r,P)=>({cast:[{op:'prime',id:'dazzled',to:'foes'},{op:'prime',id:'toasty',to:'foes'}],st:[{to:'allies',mods:[['out',P(.25,.38),{shielded:true,flavorAny:['sizzle','drench','razzle']}],['spd',P(.20,.30),{shielded:true},true]],d:`While shielded: +${pc(P(.25,.38))} Sizzle, Drench and Razzle damage and +${pc(P(.20,.30))} Speed.`}]});
  const PULL=(P)=>[{op:'pep',n:1,to:'carrier'},{op:'pull',n:P(15,22),to:'carrier',next:true}];   // next: a crit lands on the actor's own turn, so the pull comes off the wait that turn sets
  A[14]=(r,P)=>({st:[
    {to:'allies',on:{dodge:{carrier:'target',from:'foe',limit:'roundAll',limitKey:'au14',effects:PULL(P)}},d:`Dodging refunds 1 Pep and pulls them ${P(15,22)} ticks forward (once a round).`},
    {to:'allies',on:{crit:{carrier:'source',limit:'roundAll',limitKey:'au14',effects:PULL(P)}},d:`A crit refunds 1 Pep and pulls them ${P(15,22)} ticks forward (once a round).`}]});
  A[15]=(r,P)=>({cast:[{op:'status',id:'bd_atk_d25',n:2,to:'foes'},{op:'status',id:'bd_def_d25',n:2,to:'foes'}],st:[{to:'allies',mods:[['out',P(.25,.35),{afterAlly:true,notBasic:true}]],d:`A Skill used right after another family member's turn deals +${pc(P(.25,.35))}.`}]});
  A[16]=(r,P)=>({st:['razzle','clobber'].map(f=>({to:'allies',on:{afterHit:{carrier:'source',flavor:f,effects:[{op:'splash',of:'hit',share:P(.30,.45),flavor:f,to:'targetNeighbors'}]}},d:`${f==='razzle'?'Razzle':'Clobber'} hits arc ${pc(P(.30,.45))} splash damage to the monsters beside the target.`}))});
  A[17]=(r,P)=>({st:[{to:'foes',mods:[['critTaken',P(.2,.3)],['spd',-P(.2,.3)]],short:'EXPOSED',d:`It takes +${pc(P(.2,.3))} Crit Rate against it and has ${pc(P(.2,.3))} less Speed.`}]});
  A[18]=(r,P)=>({cast:[{op:'heal',pct:.35,to:'allies'},{op:'prime',id:'toasty',to:'foes'}],st:[
    {to:'allies',flags:['survive'],on:{turnStart:{carrier:'source',effects:[{op:'pep',n:1,to:'carrier'}].concat(r?[{op:'heal',pct:.10,to:'carrier'}]:[])}},d:`A hit that would knock them out leaves them at 1 HP. +1 Pep${r?' and 10% Max HP':''} as the turn starts.`}].concat(r?[
    {to:'allies',flags:['survive'],d:'A second hit that would knock them out leaves them at 1 HP.'}]:[])});
  A[19]=(r,P)=>({st:[{to:'foes',mods:[['out',-P(.30,.45),{selfPipsBelow:.5}],['taken',P(.25,.38),{selfPipsBelow:.5}]],short:'SHAKEN',d:`Below half its Composure it deals ${pc(P(.30,.45))} less damage and takes ${pc(P(.25,.38))} more.`}]});
  A[20]=(r,P)=>({st:[{to:'allies',extra:{extraHit:{power:P(.35,.52)}},mods:[['moveRec',-P(.15,.22)]],d:`A Basic hits one more time at ${pc(P(.35,.52))} power. Recovery ${pc(P(.15,.22))} shorter.`}]});
  A[21]=(r,P)=>({cast:[{op:'shield',pct:P(.25,.35),to:'allies'}],st:[{to:'allies',mods:[['eva',P(.20,.30)]],d:`Evasion +${pc(P(.20,.30))}.`}]});
  A[22]=(r,P)=>({cast:[{op:'heal',pct:.25,to:'allies'}],st:[
    {to:'allies',op:'matchSpeed',flags:['matchSpd'],d:"Speed matches the fastest family member's."},
    {to:'allies',mods:[['moveRec',-P(.25,.38),{skillPep:3}]],d:`Skills that cost 3 Pep or less recover ${pc(P(.25,.38))} faster.`}]});
  A[23]=(r,P)=>({vs:{vsStatus:'flustered',vsMult:2},st:[{to:'allies',extra:{pierceFlavors:['clobber','racket']},mods:[['out',P(.2,.3),{skillFlavorAny:['clobber','racket']}]],d:`Clobber and Racket moves ignore shields and deal +${pc(P(.2,.3))}.`}]});
  A[24]=(r,P)=>({st:[{to:'allies',flags:['ruckusHits2'],on:{turnStart:{carrier:'source',effects:[{op:'heal',pct:P(.12,.18),to:'carrier'}]}},d:`Heals ${pc(P(.12,.18))} Max HP as the turn starts. Multi-hit moves build double Ruckus.`}]});
  A[25]=(r,P)=>({cast:[{op:'shield',pct:P(.25,.35),to:'allies'}],st:[
    {to:'allies',mods:[['reduce',P(.30,.45),{aoe:true}]],d:`${pc(P(.30,.45))} less damage from area attacks.`},
    {to:'allies',r3:3,on:{afterHit:{carrier:'target',from:'foe',react:true,limit:'round',effects:[{op:'prime',id:'toasty',to:'attacker'},{op:'prime',id:'drenched',to:'attacker'}]}},d:'Thorns: a monster that hits them is set Toasty and Drenched (once a round).'}]});
  A[26]=(r,P)=>({st:[{to:'allies',extra:{overheal:{share:1,cap:.40,reflect:P(.30,.45)}},d:`Healing past full HP becomes a shield (up to 40% Max HP) that throws ${pc(P(.30,.45))} of what it soaks back.`}]});
  A[27]=(r,P,H)=>({cast:[{op:'composure',n:2,to:'foes'},{op:'heal',pct:.30,to:'allies'}],st:[{to:'allies',mods:[['out',H(.15)],['reduce',H(.10)]],extra:{onEnd:[{op:'pep',n:P(1,2),to:'carrier'}]},d:`+${pc(H(.15))} damage, ${pc(H(.10))} less damage taken, +${P(1,2)} Pep when it ends.`}]});
  A[28]=(r,P)=>({cast:[{op:'status',id:'bd_noaoe',n:1,to:'foes'},{op:'heal',pct:.25,to:'allies'}],st:[{to:'allies',mods:[['cost',-P(1,2),{supportSkill:true}],['moveRec',-P(.25,.38),{supportSkill:true}]],d:`Support Skills cost ${P(1,2)} less Pep and recover ${pc(P(.25,.38))} faster.`}]});
  A[29]=(r,P)=>({st:[{to:'allies',mods:[['def',P(.25,.38)],['out',P(.25,.38),{tgtDrenchedOrBare:true}]],d:`Defense +${pc(P(.25,.38))}. +${pc(P(.25,.38))} damage to Drenched monsters and monsters with no buff.`}]});
  const BLOCK=(r)=>[{to:'allies',flags:['blockDebuff'],on:{turnStart:{carrier:'source',effects:[{op:'pep',n:1,to:'carrier'}].concat(r?[{op:'shield',pct:.10,to:'carrier'}]:[])}},d:`Blocks the next debuff. +1 Pep${r?' and a 10% shield':''} as the turn starts.`}].concat(r?[{to:'allies',flags:['blockDebuff'],d:'Blocks a second debuff.'}]:[]);
  A[30]=(r)=>({cast:[{op:'heal',pct:.40,to:'allies'},{op:'prime',id:'drenched',to:'foes'}],st:BLOCK(r)});
  A[31]=(r,P)=>({st:[{to:'allies',extra:{immune:['slow']},flags:['noPush'],d:'Cannot be Slowed or pushed back.'},{to:'allies',mods:[['out',P(.25,.38),{flavorAny:['sizzle','razzle']}]],d:`Sizzle and Razzle hits deal +${pc(P(.25,.38))}.`}]});
  A[32]=(r,P)=>({st:[{to:'allies',on:{afterHit:{carrier:'target',from:'foe',react:true,answer:'thorns',limit:'roundAll',effects:[{op:'damage',power:P(1,1.5),flavor:['clobber']}]}},d:`A monster that hits a family member is bitten back for free at ${P(1,1.5)}x power (once a round).`}]});
  A[33]=(r,P)=>({cast:[{op:'status',id:'bd_atk_d25',n:2,to:'foes'},{op:'status',id:'slow',n:2,to:'foes'}],st:[{to:'allies',mods:[['def',P(.2,.3)],['spd',P(.2,.3)]],d:`Defense +${pc(P(.2,.3))}, Speed +${pc(P(.2,.3))}.`}]});
  A[34]=(r,P)=>({st:[{to:'allies',mods:[['reduce',P(.35,.50),{inFront:true}]],d:`Front-row allies take ${pc(P(.35,.50))} less damage.`},{to:'allies',on:{afterHit:{carrier:'source',flavor:'clobber',effects:[{op:'composure',n:1,to:'target'}]}},d:'Clobber hits shave one extra Composure pip.'}]});
  A[35]=(r,P)=>({st:[{to:'allies',flags:['trueAim'],r3:3,d:'Attacks cannot miss.'},{to:'allies',mods:[['crit',P(.25,.35)]],d:`Crit Rate +${pc(P(.25,.35))}.`}]});
  A[36]=(r,P)=>({st:[{to:'allies',mods:[['spd',P(.25,.38)],['eva',P(.25,.38)]],d:`Speed +${pc(P(.25,.38))}, Evasion +${pc(P(.25,.38))}.`}]});
  A[37]=(r,P)=>({st:[{to:'allies',mods:[['moveRec',-P(.25,.35)]],d:`Recovery Ticks ${pc(P(.25,.35))} shorter.`}]});
  A[38]=(r,P)=>({st:[
    {to:'allies',on:{primeApplied:{carrier:'source',ids:['toasty'],effects:[{op:'splash',of:'dealt',share:P(.30,.45),flavor:'sizzle',to:'targetNeighbors'}]}},d:`A Toasty set arcs ${pc(P(.30,.45))} Sizzle splash to the monsters beside it.`},
    {to:'allies',on:{primeApplied:{carrier:'source',ids:['drenched','dazzled'],effects:[{op:'splash',of:'dealt',share:P(.30,.45),flavor:'razzle',to:'targetNeighbors'}]}},d:`A Drenched or Dazzled set arcs ${pc(P(.30,.45))} Razzle splash to the monsters beside it.`}]});
  A[39]=(r,P)=>({st:[{to:'allies',on:{detonation:{carrier:'source',effects:[{op:'ruckus',n:P(15,22),why:'aura'},{op:'pep',n:P(1,2),to:'bondPair'}]}},d:`A Detonation builds +${P(15,22)}% extra Ruckus and refunds ${P(1,2)} Pep to both partners.`}]});
  A[40]=(r,P)=>({st:[{to:'allies',mods:[['atk',P(.2,.3)],['spd',P(.2,.3)]],extra:{immune:['slow','fatigue']},d:`Attack +${pc(P(.2,.3))}, Speed +${pc(P(.2,.3))}. Cannot be Slowed or made Fatigued.`}]});
  A[41]=(r,P)=>({st:[{to:'backFoes',flags:['noRowGuard'],mods:[['taken',P(.25,.38),{flavorAny:['clobber','razzle']}]],short:'EXPOSED',d:`Loses the Back-row Clobber protection and takes +${pc(P(.25,.38))} Clobber and Razzle damage.`}]});
  A[42]=(r,P)=>({st:[{to:'allies',flags:['trueAim'],r3:3,d:'Attacks cannot miss.'},{to:'allies',mods:[['critDmg',P(.30,.45)]],d:`Crit Damage +${pc(P(.30,.45))}.`}]});
  A[43]=(r,P)=>({cast:[{op:'status',id:'bd_atk_d25',n:2,to:'foes'},{op:'status',id:'bd_def_d25',n:2,to:'foes'}],st:[
    {to:'allies',mods:[['atk',P(.2,.3)]],d:`Attack +${pc(P(.2,.3))}.`},
    {to:'allies',on:{afterHit:Object.assign({carrier:'source',effects:[{op:'composure',n:1,to:'target'}]},r?{limit:'action'}:{peeveHit:true})},d:r?'One extra Composure pip shaved on a hit (once an action).':'A hit on a Pet Peeve shaves one extra Composure pip.'}]});
  A[44]=(r,P)=>({cast:[{op:'heal',pct:.30,to:'allies'}],st:[{to:'allies',flags:['freezeBuffs'],on:{turnStart:{carrier:'source',effects:[{op:'pep',n:1,to:'carrier'}].concat(r?[{op:'status',id:'bd_spd_u15',n:1,to:'carrier'}]:[])}},d:`Buffs do not count down. +1 Pep${r?' and +15% Speed':''} as the turn starts.`}]});
  A[45]=(r,P)=>({st:[{to:'foes',flags:['noCounterAct','noBuffAct'],unit:'turn',n:1,short:'DISABLED',d:'Its counters and buffs are disabled for 1 turn.'},{to:'allies',mods:[['out',P(.25,.38),{flavorAny:['razzle','racket']}]],d:`Razzle and Racket hits deal +${pc(P(.25,.38))}.`}]});

  // Statuses the casts use that the riders did not make.
  B3_STATUS.bd_noaoe={id:'bd_noaoe',name:'No Area Attacks',kind:'debuff',group:null,dur:{n:1,unit:'turn'},mods:[],flags:['noAoe'],short:'NO AOE',color:'#ffd27a',weight:6,desc:'It cannot use an attack that reaches the whole family.'};
  b3BondStatRow('spd',.15);
  const LET='abcdefgh';
  for(let no=1;no<=45;no++) {
    const row=B3_BONDS[no-1],fx=B3_BOND_FX[no]=B3_BOND_FX[no]||{};
    const who=row.key.split('|').map(k=>NM[k]).join(' + ');
    const out={rounds:[2,2],st:[],st3:[]};
    for(const r of [0,1]) {
      const P=(a,b)=>r?b:a,H=x=>r?(x<1?half(x):halfN(x)):x;
      const D=A[no](r,P,H),list=r?out.st3:out.st;
      if(D.vs) out.vs=D.vs;
      out[r?'cast3':'cast']=D.cast||[];
      D.st.forEach((s,i)=>{
        const id='au'+no+(r?'c':'a')+LET[i],ally=s.to==='allies',turnUnit=s.unit==='turn';
        const n=turnUnit?s.n:(r&&s.r3?s.r3:2);
        B3_STATUS[id]=Object.assign({id,name:who+' Aura',kind:ally?'buff':'debuff',group:null,dur:{n,unit:turnUnit?'turn':'round'},
          mods:(s.mods||[]).map((m,j)=>Object.assign({stat:m[0],kind:'au'+no+LET[i]+j,v:m[1]},m[2]?{when:m[2]}:null,m[3]?{selfWhen:true}:null)),
          flags:s.flags||[],short:s.short||'AURA',color:ally?'#ffd27a':'#ff9a8a',weight:5,aura:ally,desc:(r?'Bond III. ':'')+s.d},
          s.on?{on:s.on}:null,s.extra||null);
        list.push(Object.assign({id,to:s.to,n},s.op?{op:s.op}:null));
      });
      if(r) out.rounds[1]=Math.max(2,...list.map(e=>e.n));
    }
    fx.aura=out;
  }
})();
