'use strict';
// engine/b3-over.js — Overpep (spec v12.1 sections 2.1, 2.3 and 2.7, Stage B, build v12overpep). Loads after engine/b3-core.js and engine/b3-progress.js.
// A Core Skill (slot s1 to s4) of a Vibe at Rank 2 or more may be used with Overpep: it costs 2 Pep more, waits Base Recovery 110, and does what its `overpep` row
// says (data/b3-overpep.js). The row is a patch on the Skill: `set` (fields that change, a wider `target` above all), `fx` (a whole new effect list), `add` (effects put
// after the Skill's own), `addFirst` (effects put before them) and `edit` ({index: fields} changed on an effect of the Skill). b3OverDerive builds the Skill as it plays with
// Overpep on, once; its id is the Skill's own with `~op` after it where one id is needed (b3Act, b3Preview, the deck's commit), so saves, clips and checks keep the Skill's id.
// A Skill turned from one target into a row or all monsters uses `share` (75%) of its tier; one that was a row or all monsters already stays at aoeShare (70%).
// A free action (a Capstone gift, Burpee Blitz's grant) is judged on the Skill's base cost and is never Overpepped. The simple player never picks Overpep (b3Auto).
const b3Dup=x=>JSON.parse(JSON.stringify(x));
const B3_OVER_WIDE=['foe_row','all_foes','foe_front'];
function b3OverDerive(S) {
  if(!S||!S.overpep) return null;
  if(S._over) return S._over;
  const O=S.overpep,R=B3_RULES.overpep,D=Object.assign({},S,b3Dup(O.set||{}));
  let fx=O.fx?b3Dup(O.fx):b3Dup(S.effects);
  for(const k of Object.keys(O.edit||{})) Object.assign(fx[+k],b3Dup(O.edit[k]));
  D.effects=[...b3Dup(O.addFirst||[]),...fx,...b3Dup(O.add||[])];
  D.pep=S.pep+R.pep; D.rec=R.rec; D.over=true; D.overOf=S.id;
  D.widened=S.target==='foe'&&B3_OVER_WIDE.includes(D.target);
  D.short=O.text; D.desc=S.desc+' Overpep: '+O.text;
  delete D.overpep; delete D._over;
  Object.defineProperty(S,'_over',{value:D,enumerable:false,writable:true});
  return D;
}
// A Skill id as the rules take it: 'name~op' is the Skill with Overpep on.
const b3SkillBy=id=>typeof id==='string'&&id.endsWith('~op')?b3OverDerive(B3_SKILLS[id.slice(0,-3)]):B3_SKILLS[id];
// Overpep is open to this member for this Skill: the Skill has an Overpep row and its Vibe is at Rank 2 or more (the kit list `u.overpep`, engine/b3-progress.js).
const b3OverOpen=(u,S)=>!!(S&&u&&S.overpep&&(u.overpep||[]).includes(S.id));
// Why this Skill cannot be Overpepped now, or '' when it can. `base` is the Skill's own row. The Pep check is on the Overpepped cost.
function b3OverWhy(F,u,base) {
  if(!b3OverOpen(u,base)) return 'Overpep is not open for this move yet.';
  if(F.grant&&F.grant.key===u.key) return 'A free move is never Overpepped.';
  const D=b3OverDerive(base),c=b3Cost(F,u,D);
  if(c>u.pep) return 'Overpep costs '+c+' Pep. '+u.name+' has '+u.pep+'.';
  if(!b3Options(F,u,D).some(o=>!o.no)) return 'Nobody to use Overpep on right now.';
  return '';
}
// Rose Mode (spec 2.7): the starred move is Overpepped by the game, only when it is a Core Skill with an Overpep row, the member holds 8 or more Pep and 2 or more monsters stand.
function b3RoseOver(F,u,S) {
  const R=B3_RULES.overpep;
  if(!S||!b3OverOpen(u,S)||u.pep==null||u.pep<R.roseMinPep||b3Live(F,b3Other(u.side)).length<R.roseMinFoes) return false;
  return !b3OverWhy(F,u,S);
}
// The move and aim Rose Mode plays for a starred move (b3Recommend): the Overpepped Skill when the rule holds, with the aim carried over (a monster picked becomes the row or all
// monsters it stands in), else the move as starred.
function b3RosePick(F,u,rec) {
  const S=B3_SKILLS[rec.skill]; if(!S||!b3RoseOver(F,u,S)) return {skill:rec.skill,target:rec.target,over:false};
  const D=b3OverDerive(S),O=b3Options(F,u,D).filter(o=>!o.no); if(!O.length) return {skill:rec.skill,target:rec.target,over:false};
  const base=b3Options(F,u,S).find(o=>o.key===rec.target),aim=base&&base.units[0],hit=O.find(o=>o.key===rec.target)||(aim&&O.find(o=>o.units.includes(aim)))||O[0];
  return {skill:S.id+'~op',target:hit.key,over:true};
}
