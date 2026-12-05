'use strict';
// engine/b3-bond-ops.js — Stage E part b (build v12bondsb): the few ops and selectors the 45 Tag Team riders need beyond the game's own (data/b3-bond-fx.js). RULES FILE: no drawing, no page, no timers.
// Loads after engine/b3-ops.js and engine/b3-fork.js (it adds to B3_OPS; b3Who calls b3BondWho).
//   lock          a monster's single-target attacks can only aim at one family member (status bd_lock, flag lockAim): `by` names who (a `unit:<id>` selector; the one who spent the combo when left out).
//   breakShields  every shield on the monster is shattered; `stance:true` also drops its Guard Stance, `buffs:true` also every buff it wears.
//   pullBehind    the unit moves up the turn bar to just behind the partner who is due next (`to:'chosenAlly'`).
//   bondSplash    `splash` that may run `n` times, each on a monster the dice pick again, in the flavors `flavors` in turn (a flavor named A or B is the flavor of the pair's Set-Up or Strike partner, b3ComboFlavor).
// Selectors (b3BondWho): lowest2Allies (the two family members with the least share of HP), mostDebuffedAlly (whoever wears the heaviest debuff a cleanse can take),
//   targetBack (the monster hit, if it stands in the Back row), chosenAlly (a Tag Team has no pick: the family member outside the pair who is furthest back on the turn bar).
function b3BondWho(F,c,to) {
  if(to==='lowest2Allies') return b3Live(F,c.actor.side).sort((x,y)=>x.hp/x.maxHp-y.hp/y.maxHp||x.slot-y.slot).slice(0,2);
  if(to==='mostDebuffedAlly') {
    const w=u=>Math.max(0,...Object.keys(u.st).filter(id=>['debuff','prime','mark'].includes(B3_STATUS[id].kind)&&!u.st[id].noCleanse&&!B3_STATUS[id].flags.includes('noCleanse')).map(id=>B3_STATUS[id].weight));
    const L=b3Live(F,c.actor.side).filter(u=>w(u)>0).sort((x,y)=>w(y)-w(x)||x.slot-y.slot);
    return L.slice(0,1);
  }
  if(to==='targetBack') { const p=c.tgt||c.targets[0]; return p&&b3Alive(p)&&b3EffRow(F,p)==='back'?[p]:[]; }
  if(to==='backFoes') return b3Live(F,b3Other(c.actor.side)).filter(o=>b3EffRow(F,o)==='back');   // pair 41's aura
  if(to==='chosenAlly') {
    const K=c.combo?[c.combo.A.key,c.combo.B.key]:[];
    return b3Live(F,c.actor.side).filter(o=>!K.includes(o.key)).sort((x,y)=>y.wait-x.wait||x.slot-y.slot).slice(0,1);
  }
  return null;
}
Object.assign(B3_OPS,{
  lock(F,c,e) {
    const by=(e.by&&b3Who(F,c,e.by)[0])||c.actor;
    for(const t of b3Who(F,c,e.to)) if(b3Alive(t)&&t.side!==by.side) b3PutStatus(F,Object.assign({},c,{actor:by}),t,{id:'bd_lock',n:e.n});
  },
  breakShields(F,c,e) {
    const keep=c.tgt;
    for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)) continue;
      while(t.shields.length) { const sh=t.shields.shift(); c.stripped=(c.stripped||0)+1;
        c.beats.push({t:'shieldEnd',tgt:t.key,sh:b3ShieldTotal(t),why:'strip',g:c.g}); b3Fire(F,'shieldEnded',{src:t,tgt:t,by:sh.src,g:c.g,c},c.beats); }
      c.tgt=t;
      if(e.stance) B3_OPS.strip(F,c,{kind:'stance',to:'target'});
      if(e.buffs) B3_OPS.strip(F,c,{kind:'buff',all:true,to:'target'}); }
    c.tgt=keep;
  },
  pullBehind(F,c,e) {
    const K=c.combo?[c.combo.A.key,c.combo.B.key]:[],anchor=K.map(k=>b3Unit(F,k)).filter(o=>o&&b3Alive(o)&&o!==c.actor)[0]||c.actor;
    for(const t of b3Who(F,c,e.to)) { const w=Math.max(0,anchor.wait)+1; if(!(t.wait>w)) continue;
      const amt=t.wait-w; t.wait=w; b3FrameMove(t);
      c.beats.push({t:'pull',tgt:t.key,n:amt,bar:b3BarSnap(F,F.acting,c.rec),g:c.g}); b3Fire(F,'barMoved',{src:c.actor,tgt:t,n:-amt,g:c.g,c},c.beats); }
  },
  bondSplash(F,c,e) {
    const FL=e.flavors||[e.flavor];
    for(let i=0;i<(e.n||1);i++) { const f=FL[i%FL.length],fl=f==='A'?b3ComboFlavor(c.combo.A):f==='B'?b3ComboFlavor(c.combo.B):f;
      B3_OPS.splash(F,c,Object.assign({},e,{flavor:fl})); }
  }
});
