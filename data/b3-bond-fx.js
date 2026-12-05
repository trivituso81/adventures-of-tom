'use strict';
// data/b3-bond-fx.js — Stage E part b (build v12bondsb): what the 45 Tag Team riders do. Loads after data/b3-bonds.js (which holds the printed words) and data/b3-status.js.
// B3_BOND_FX[<pair no>].rider = {effects, ignoreGuard?}: the effect list that runs once the two halves of a Tag Team have landed, at Bond II and III alike (the spec prints one
//   rider for the pair; Bond III's only extra is the 1 Pep back to both, engine/b3-bond.js). The ops are the game's own (engine/b3-ops.js) plus the few of engine/b3-bond-ops.js.
//   `to:'target'` is the monster the Tag Team hit; `unit:<id>` names a partner; `bondPair` is both partners; `next:true` on a pull holds it for the actor's own turn end.
//   ignoreGuard: the two halves ignore shields and Guard Stance (a rider printed as "Ignores shields/Guard Stance"); Evasion still counts.
// Every number the spec prints is in the list as a number (`n`, `pct`, `share`, the status id): tools/b3-check-v12h.js reads each rider's words and finds them all.
// The auras (the Super Tag Team half of the rows) are built in part c and added to the same rows (`aura`).
//
// The statuses the riders use are made here, from one rule. id `bd_<stat>_<d|u><percent>`: a debuff on a monster (d) or a buff on the family (u) that moves one stat by that
// percent for the turns the effect names (2 turns when it does not). Stacking bucket 'bond'+stat, so two different riders add, a repeat of one only refreshes.
const B3_BOND_WORD={atk:'Attack',def:'Defense',spd:'Speed',eva:'Evasion',acc:'Accuracy'};
function b3BondStatRow(stat,v) {
  const down=v<0,pct=Math.round(Math.abs(v)*100),id='bd_'+stat+(down?'_d':'_u')+pct,W=B3_BOND_WORD[stat];
  B3_STATUS[id]={id,name:W+(down?' -':' +')+pct+'%',kind:down?'debuff':'buff',group:null,dur:{n:2,unit:'turn'},mods:[{stat,kind:'bond'+stat,v}],flags:[],
    short:W.slice(0,3).toUpperCase()+(down?' -':' +')+pct,color:down?'#ff9a8a':'#8fe3a6',weight:3,
    desc:stat==='acc'?'Its attacks miss '+pct+'% of the time.':W+' is '+pct+'% '+(down?'lower':'higher')+'.'};
  return id;
}
[['def',-.15],['def',-.20],['def',-.25],['atk',-.20],['atk',-.25],['acc',-.20],['eva',-.20],['atk',.25],['spd',.25],['spd',.20],['eva',.25]].forEach(r=>b3BondStatRow(r[0],r[1]));
// The few that are not one stat: no dodging, an aim lock, no charge-ups or all-family attacks, Pep for the next hit, a sure crit.
Object.assign(B3_STATUS,{
  bd_nododge:{id:'bd_nododge',name:'Anti-Dodge',kind:'debuff',group:null,dur:{n:2,unit:'turn'},mods:[{stat:'eva',kind:'bondnododge',v:-1}],flags:[],short:'NO DODGE',color:'#ff9a8a',weight:4,
    desc:'It cannot dodge: its Evasion counts as zero.'},
  bd_lock:{id:'bd_lock',name:'Locked On',kind:'debuff',group:null,dur:{n:2,unit:'turn'},mods:[],flags:['lockAim'],short:'LOCKED ON',color:'#ffd27a',weight:6,
    desc:'Its single-target attacks can only aim at the family member who locked it.'},
  bd_nocharge:{id:'bd_nocharge',name:'Locked Down',kind:'debuff',group:null,dur:{n:1,unit:'turn'},mods:[],flags:['noAoe','noCharge'],short:'LOCKED',color:'#ffd27a',weight:6,
    desc:'It cannot start a charge-up or an attack on the whole family.'},
  bd_pepmark:{id:'bd_pepmark',name:'Pep Mark',kind:'mark',group:null,dur:{n:3,unit:'round'},mods:[],flags:[],short:'PEP MARK',color:'#8fe3a6',weight:4,
    on:{afterHit:{carrier:'target',fromParty:true,effects:[{op:'pep',n:1,to:'attacker'}],consume:true}},
    desc:'The next family member who hits it gets 1 Pep.'},
  bd_crit:{id:'bd_crit',name:'Sure Crit',kind:'buff',group:null,dur:{n:2,unit:'turn'},mods:[],flags:['guaranteeCrit'],critFlavors:['clobber','sizzle','drench','razzle','racket'],short:'SURE CRIT',color:'#ffe27a',weight:5,
    desc:'The next hit is a sure crit.'}
});

const B3_BOND_FX={
  // Group A: Tom's nine
  1:{rider:{effects:[{op:'pull',n:15,next:true,to:'unit:grace'},{op:'status',id:'bd_pepmark',to:'target'}]}},
  2:{rider:{effects:[{op:'steal',n:1,to:'target'},{op:'ruckus',n:10,why:'rider'}]}},
  3:{rider:{effects:[{op:'strip',kind:'buff',n:1,to:'target'},{op:'heal',pct:.20,to:'lowestAlly'}]}},
  4:{rider:{effects:[{op:'lock',to:'target'},{op:'status',id:'bd_def_d15',n:2,to:'target'}]}},
  5:{rider:{effects:[{op:'extend',kind:'buff',n:1,to:'bondPair'},{op:'prime',id:'dazzled',to:'target'}]}},
  6:{rider:{effects:[{op:'row',row:'front',room:true,to:'targetBack'},{op:'status',id:'bd_def_d20',n:2,to:'target'},{op:'shield',pct:.15,to:'unit:tom'}]}},
  7:{rider:{effects:[{op:'status',id:'bd_atk_d20',n:2,to:'target'},{op:'status',id:'bd_def_d20',n:2,to:'target'},{op:'pull',n:10,next:true,to:'bondPair'}]}},
  8:{rider:{effects:[{op:'breakShields',stance:true,to:'target'},{op:'shield',pct:.20,to:'bondPair'}]}},
  9:{rider:{effects:[{op:'invert',n:1,to:'target'},{op:'foresee',to:'target'}]}},
  // Group B: Grace's other eight
  10:{rider:{effects:[{op:'bondSplash',of:'dealt',share:.25,flavors:['clobber','razzle'],n:2,to:'randomFoe'},{op:'ruckus',n:10,why:'rider'}]}},
  11:{rider:{effects:[{op:'cleanse',n:1,to:'mostDebuffedAlly'},{op:'strip',kind:'buff',n:1,to:'target'},{op:'prime',id:'dazzled',to:'target'}]}},
  12:{rider:{effects:[{op:'prime',id:'toasty',to:'target'},{op:'prime',id:'dazzled',to:'target'},{op:'composure',n:1,to:'target'}]}},
  13:{rider:{effects:[{op:'shield',pct:.20,reflect:.30,to:'bondPair'}]}},
  14:{rider:{effects:[{op:'pull',n:15,next:true,to:'bondPair'},{op:'status',id:'bd_eva_u25',n:1,to:'bondPair'}]}},
  15:{rider:{effects:[{op:'pullBehind',to:'chosenAlly'},{op:'status',id:'bd_atk_u25',n:2,to:'chosenAlly'}]}},
  16:{rider:{effects:[{op:'prime',id:'dazzled',n:2,to:'target'},{op:'status',id:'bd_def_d20',n:2,to:'target'},{op:'status',id:'bd_crit',to:'unit:grace'}]}},
  17:{rider:{effects:[{op:'status',id:'bd_nododge',n:2,to:'target'},{op:'bondSplash',of:'dealt',share:.40,flavor:'A',to:'targetRowOthers'}]}},
  // Rose's other seven
  18:{rider:{effects:[{op:'heal',pct:.15,to:'allies'},{op:'shield',pct:.20,to:'bondPair'}]}},
  19:{rider:{effects:[{op:'push',n:25,to:'target'},{op:'status',id:'bd_atk_d20',n:2,to:'target'}]}},
  20:{rider:{effects:[{op:'status',id:'bd_spd_u25',n:2,to:'bondPair'},{op:'shield',pct:.15,to:'bondPair'}]}},
  21:{rider:{effects:[{op:'steal',n:1,to:'target'},{op:'prime',id:'drenched',to:'target'},{op:'heal',pct:.15,to:'bondPair'}]}},
  22:{rider:{effects:[{op:'cleanse',ids:['slow','fatigue'],to:'allies'},{op:'grant',basic:true,free:true,maxPep:0,hits:1,to:'unit:rose'}]}},
  23:{rider:{ignoreGuard:true,effects:[{op:'status',id:'bd_def_d15',n:2,to:'target'}]}},
  24:{rider:{effects:[{op:'status',id:'bd_acc_d20',n:2,to:'targetRow'},{op:'status',id:'slow',n:2,to:'targetRow'}]}},
  // Deedee's other six
  25:{rider:{effects:[{op:'strip',kind:'buff',n:1,to:'target'},{op:'status',id:'bd_atk_d20',n:2,to:'target'},{op:'heal',pct:.15,to:'lowestAlly'}]}},
  26:{rider:{effects:[{op:'shield',pct:.25,to:'lowest2Allies'}]}},
  27:{rider:{effects:[{op:'cleanse',to:'bondPair'},{op:'prime',id:'drenched',to:'targetRow'}]}},
  28:{rider:{effects:[{op:'strip',kind:'buff',n:1,to:'target'},{op:'status',id:'bd_atk_d25',n:2,to:'target'},{op:'cleanse',to:'mostDebuffedAlly'}]}},
  29:{rider:{effects:[{op:'breakShields',buffs:true,to:'target'},{op:'shield',pct:.20,to:'frontAllies'}]}},
  30:{rider:{effects:[{op:'heal',pct:.20,to:'lowest2Allies'},{op:'cleanse',to:'lowest2Allies'},{op:'prime',id:'drenched',to:'target'}]}},
  // Boppy's other five
  31:{rider:{effects:[{op:'prime',id:'toasty',to:'target'},{op:'status',id:'bd_def_d25',n:2,to:'target'}]}},
  32:{rider:{effects:[{op:'row',row:'front',room:true,to:'targetBack'},{op:'lock',by:'unit:boppy',to:'target'},{op:'heal',pct:.20,to:'unit:nara'}]}},
  33:{rider:{effects:[{op:'push',n:25,to:'target'},{op:'status',id:'bd_nocharge',n:1,to:'target'}]}},
  34:{rider:{effects:[{op:'breakShields',stance:true,to:'target'},{op:'crack',n:.10,once:'bond34',to:'target'}]}},
  35:{rider:{effects:[{op:'invert',n:1,to:'target'},{op:'prime',id:'toasty',to:'target'},{op:'status',id:'bd_nododge',n:2,to:'target'}]}},
  // TNB's other four
  36:{rider:{effects:[{op:'status',id:'blind',n:1,to:'target'},{op:'status',id:'bd_atk_d20',n:2,to:'target'},{op:'prime',id:'drenched',n:2,to:'target'},{op:'pull',n:15,next:true,to:'bondPair'}]}},
  37:{rider:{effects:[{op:'pull',n:20,next:true,to:'slowestAlly'},{op:'status',id:'bd_spd_u20',n:2,to:'slowestAlly'}]}},
  38:{rider:{effects:[{op:'prime',id:'toasty',n:2,to:'target'},{op:'prime',id:'dazzled',n:2,to:'target'},{op:'prime',id:'toasty',n:2,to:'targetNeighbor'},{op:'prime',id:'dazzled',n:2,to:'targetNeighbor'}]}},
  39:{rider:{effects:[{op:'prime',id:'dazzled',to:'target'},{op:'strip',kind:'buff',n:1,to:'target'},{op:'pull',n:15,next:true,to:'slowestAlly'}]}},
  // Nara's other three
  40:{rider:{effects:[{op:'pull',n:15,next:true,to:'unit:amy'},{op:'heal',pct:.20,to:'unit:nara'},{op:'status',id:'bd_def_d20',n:2,to:'target'}]}},
  41:{rider:{effects:[{op:'row',row:'front',room:true,to:'targetBack'},{op:'strip',kind:'stance',to:'target'},{op:'status',id:'bd_def_d25',n:2,to:'target'}]}},
  42:{rider:{effects:[{op:'status',id:'bd_eva_d20',n:2,to:'target'},{op:'status',id:'bd_nododge',n:2,to:'target'},{op:'status',id:'bd_def_d20',n:2,to:'target'}]}},
  // Amy's other two, then Justin and Olivia
  43:{rider:{effects:[{op:'status',id:'bd_def_d15',n:2,to:'target'},{op:'strip',kind:'stance',to:'target'},{op:'push',n:20,to:'target'}]}},
  44:{rider:{effects:[{op:'heal',pct:.15,to:'allies'},{op:'cleanse',n:1,to:'mostDebuffedAlly'},{op:'status',id:'bd_spd_u20',n:2,to:'bondPair'}]}},
  45:{rider:{effects:[{op:'interrupt',to:'target'},{op:'invert',n:1,to:'target'},{op:'prime',id:'dazzled',n:2,to:'target'}]}}
};
