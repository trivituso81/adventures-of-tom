'use strict';
// engine/b3-ruckus.js — Battle 3 Super Tag Team (spec 2.10): the gauge's gains and the two spends. RULES FILE: no drawing, no page, no timers.
//
// The gauge is F.ruckus (0 to 100, shared by the party; cfg.ruckus is what the party walks in with, and the screen keeps it between fights).
// Gains (numbers in B3_RULES.ruckus):
//   Mix        +5   two different allies hit the same monster with two different flavors inside one round. Counted once per monster per round.
//   Detonation +8   any Detonation a family member sets off. Gamer's Intuition's +5 is extra on top, as the spec prints it.
//   Extra hits +1   each hit after the first of a multi-hit move that lands (Can't Sit Still's +2 per hit is extra on top).
//   Break      +15  a family member's action Breaks a monster.
// Spends (Combo Attack, Stage E, spec v12.1 section 5.1): on an ally's turn, when the next unit on the turn bar is also a family member, the two may spend the gauge in
// place of the first ally's action. It costs no Pep and the partner keeps their own coming turn (their wait is not touched).
//   Tag Team          50   one hit on one monster: B3_RULES.combo.tag.mult[Bond rank] x Combo Attack, the pair's rider from Bond II, at most 2 / 3 / 3 pips, and at Bond III 1 Pep back to both.
//   Super Tag Team   100   one hit on every monster at the standard 70% share: B3_RULES.combo.sup.mult[Bond rank] x Combo Attack, the pair's aura for 2 rounds, at most 4 / 4 / 5 pips.
// COMBO ATTACK = (Partner A's Attack + Partner B's Attack) / 2, each with its buffs at that moment (b3ComboAttack). The damage is two equal halves: half 1 in the flavor of Partner A's Main Vibe Basic,
// half 2 in the flavor of Partner B's (the first flavor, if a Basic has two); half 1 can Prime and half 2 can Detonate it. Partner A is the pair's Set-Up partner (data/b3-bonds.js `set`).
// The combo's own gauge gains (a Mix, a Detonation, extra hits, a Break) are not added: only a rider or an aura that prints a gain adds to the gauge (F.comboNoGain, b3RuckusAdd).
// The pair is ONE action: one Composure ledger and one cap, one Detonation per monster at most, and one turn end for the first ally. Half 2 is a second `act` beat marked `part2`, with its hit groups
// numbered after half 1's (c.gOff in engine/b3-resolve.js b3DamageOp), so the screen plays them one after the other (the stand-ins of 5.2a: each partner's own Basic clip).
// Beats: ruckus {n, v, why, src}  (why: mix, detonation, hits, break, trait, rider, aura or spend)   ruckusSpend {kind, src, partner, name (the pair's title), rank, pair (the pair's number)}

// Adds to the gauge and writes the beat. Returns what was really added.
function b3RuckusAdd(F,beats,g,n,src,why) {
  if(F.comboNoGain&&why!=='rider'&&why!=='aura'&&why!=='spend') return 0;   // Stage E: the combo's own hits add nothing to the gauge (spec 5.1)
  // Stage 19, LivNews Breaking Exclusive (`ruckusBoost`): this action's Ruckus gains are 25% bigger.
  if(n>0&&src) { const su=b3Unit(F,src); if(su&&b3HasFlag(su,'ruckusBoost')) n=Math.round(n*1.25); }
  const was=F.ruckus; F.ruckus=Math.max(0,Math.min(B3_RULES.ruckus.full,was+n));
  const d=F.ruckus-was; if(d) beats.push({t:'ruckus',n:d,v:F.ruckus,why:why||'',src:src||null,g});
  return d;
}
// A landed hit by a family member on a monster: the Mix check (once per monster per round, two allies, two flavors).
// `hot`: this hit struck a Pet Peeve or set off a Detonation. When the Mix is made, the `mix` hook fires with `hot` true if this hit or any earlier
// hit of the round on this monster was hot (Amy's Four-Tab Binder).
function b3RuckusMix(F,c,a,t,fl,hot) {
  if(a.side!=='party'||t.side!=='foe') return;
  const M=F.mix&&F.mix.round===F.round?F.mix:(F.mix={round:F.round,hits:{},done:{}}),L=M.hits[t.key]||(M.hits[t.key]=[]);
  if(!M.done[t.key]&&L.some(h=>h.a!==a.key&&h.fl!==fl)) { M.done[t.key]=true; b3FrameMove(a); for(const h of L) if(h.a!==a.key&&h.fl!==fl) b3FrameMove(b3Unit(F,h.a)); b3RuckusAdd(F,c.beats,c.g,B3_RULES.ruckus.mix,a.key,'mix'); c.beats.push({t:'mix',src:a.key,tgt:t.key,g:c.g});
    b3Fire(F,'mix',{src:a,tgt:t,hot:!!hot||L.some(h=>h.hot),mixers:[a.key,...L.filter(h=>h.a!==a.key&&h.fl!==fl).map(h=>h.a)],g:c.g,c},c.beats); }   // v12pins: `mixers` are the allies who made the Mix (Reading Glasses)
  L.push({a:a.key,fl,hot:!!hot});
}

// ---------- The spends ----------
const b3RuckusName=kind=>kind==='full'?'Super Double Team':'Double Team';   // the kind the player sees beside the pair's title; the one source of the two names (doubleteam1, Tom 12-05: reverses the 12-04 Tag Team names)
const b3RuckusCost=kind=>kind==='full'?B3_RULES.ruckus.full:B3_RULES.ruckus.doubleTeam;
// The choices a Tag Team may take: a move aimed at a monster or a family member (Baby-Wipe Swipe) is only ever used on a monster here.
const b3RkOpts=(F,x,S)=>b3Options(F,x,S).filter(o=>!o.no&&!(S.target==='either'&&o.ally));
// The flavor of a member's Main Vibe Basic: its first flavor when it has two.
const b3ComboFlavor=x=>{ const S=B3_SKILLS[x.basic]; return S&&S.flavor&&S.flavor.length?S.flavor[0]:'clobber'; };
// Combo Attack: (A's Attack + B's Attack) / 2, each with its buffs at this moment.
const b3ComboAttack=(a,b)=>(b3Stat(a,'atk')+b3Stat(b,'atk'))/2;
// The rank, the multiplier and the pip cap of a spend for this pair: {rank, mult (of Combo Attack, both halves together), pips}.
function b3ComboNumbers(F,x,y,kind) {
  const rank=b3BondOf(F,x,y),T=B3_RULES.combo[kind==='full'?'sup':'tag'];
  return {rank,mult:T.mult[rank-1],pips:T.pips[rank-1]};
}
// Can this member spend the gauge now, and on what? {ok, why, kind, cost, partner, parts:[{unit, S (their Basic), opts}], foeOpts, rank, row, A, B, title, mult, pips, all}.
// foeOpts: the monsters the player picks from (a Tag Team hits one; a Super Tag Team hits every monster, so nobody is picked: foeOpts is empty and `all` is true).
function b3RuckusPlan(F,u,kind) {
  // A plan that cannot go yet still names the next family member and the pair's title, so the Combo list can show the title (spec 5.1: the 135 titles always show).
  const cost=b3RuckusCost(kind),nx=F.over||!b3Alive(u)||u.side!=='party'?null:b3TurnOrder(F).find(x=>x!==u),pp=nx&&nx.side==='party'?nx:null,prow=pp?b3BondRow(u.id,pp.id):null,
    no=why=>Object.assign({ok:false,why,kind,cost,parts:[],foeOpts:[]},prow?{partner:pp,row:prow,rank:b3BondOf(F,u,pp),title:b3BondTitle(prow,b3BondOf(F,u,pp))}:null);
  if(F.over||!b3Alive(u)||u.side!=='party') return no('Only the family can use the '+b3RuckusName(kind)+'.');
  if(F.grant) return no('A free Skill is waiting. Take it first.');
  if(F.ruckus<cost) return no('The Double Team gauge is at '+F.ruckus+'%. '+b3RuckusName(kind)+' needs '+cost+'%.');
  const partner=b3TurnOrder(F).find(x=>x!==u);
  if(!partner||partner.side!=='party') return no('A monster is up next. '+b3RuckusName(kind)+' needs a family member next on the turn bar.');
  const row=b3BondRow(u.id,partner.id); if(!row) return no(u.name+' and '+partner.name+' have no Bond.');
  const A=u.id===row.set?u:partner,B=A===u?partner:u,parts=[];
  for(const x of [A,B]) { const S=B3_SKILLS[x.basic]; if(!S) return no(x.name+' has no Basic Action.'); parts.push({unit:x,S,opts:[]}); }
  let foeOpts=[];
  if(kind==='full') { if(!b3Live(F,'foe').length) return no('Nobody to hit right now.'); }
  else { foeOpts=b3RkOpts(F,A,parts[0].S); if(!foeOpts.length) return no('Nobody to hit right now.'); parts[0].opts=foeOpts; parts[1].opts=foeOpts; }
  const N=b3ComboNumbers(F,u,partner,kind);
  return {ok:true,why:'',kind,cost,partner,parts,foeOpts:kind==='full'?[]:foeOpts.map(o=>({key:o.key,label:o.label||o.key,units:o.units})),rank:N.rank,mult:N.mult,pips:N.pips,row,A,B,title:b3BondTitle(row,N.rank),all:kind==='full'};
}
// Spends the gauge. optKey: the monster the player picked (a Tag Team's; a Super Tag Team hits them all).
function b3Ruckus(F,u,kind,optKey) {
  const P=b3RuckusPlan(F,u,kind); if(!P.ok) return {ok:false,why:P.why};
  if(P.foeOpts.length&&!P.foeOpts.some(o=>o.key===optKey)) return {ok:false,why:'Pick a monster.'};
  const beats=[],S1=B3_SKILLS[u.basic],rec=b3MoveRec(F,u,S1),O=P.all?null:P.foeOpts.find(o=>o.key===optKey),
    targets=P.all?b3Live(F,'foe'):O.units.slice(),flav=[b3ComboFlavor(P.A),b3ComboFlavor(P.B)];
  F.grant=null;
  const c={F,actor:u,src:u,skill:S1,rec,targets:[],hit:[],beats,g:'pre',detonated:{},reacted:{},tags:[],ledger:{},
    comboAtk:b3ComboAttack(P.A,P.B),pipCap:P.pips,gOff:0,combo:{kind,rank:P.rank,row:P.row,A:P.A,B:P.B}};
  F.ruckus-=P.cost;
  beats.push({t:'ruckus',n:-P.cost,v:F.ruckus,why:'spend',src:u.key,g:'pre'});
  beats.push({t:'ruckusSpend',kind,src:u.key,partner:P.partner.key,name:P.title,rank:P.rank,pair:P.row.no,seq:b3ComboSeq(P),secs:b3ComboSecs(kind,P.rank),g:'pre'});
  const allHit=[],ran=[],guard=!P.all&&P.rank>=2&&!!((typeof B3_BOND_FX!=='undefined'&&B3_BOND_FX[P.row.no]||{}).rider||{}).ignoreGuard;   // v12bondsb: Rose and Justin's rider: both halves ignore shields and Guard Stance
  const vs=((typeof B3_BOND_FX!=='undefined'&&B3_BOND_FX[P.row.no]||{}).aura||{}).vs||null;   // v12bondsc: a Super Tag Team that deals more to a monster in some state (pair 23: Flustered)
  F.comboNoGain=true;
  [P.A,P.B].forEach((x,i)=>{
    if(!b3Alive(x)) return;
    // A Tag Team's monster was picked before anything happened; the monster may be gone by half 2.
    let tg=P.all?b3Live(F,'foe'):targets.filter(b3Alive); if(!tg.length&&!P.all) tg=b3Live(F,'foe').slice(0,1); if(!tg.length) return;   // the monster picked fell to half 1: half 2 takes the first one left
    // Each half is a damage action of its own: a plain tier of Combo Attack in one flavor (the tier is half the table's multiplier).
    const Sh={id:'combo_'+(i?'b':'a'),name:P.title,slot:'combo',flavor:[flav[i]],power:P.mult/2,hits:1,pep:0,target:P.all?'all_foes':'foe',tags:P.all?['aoe']:[]};
    Object.assign(c,{actor:x,src:x,skill:Sh,targets:tg.slice(),hit:[],landed:0,didDamage:false,tags:Sh.tags,g:'pre'});
    const act={t:'act',src:x.key,id:P.parts[i].S.id,name:P.title,flavor:Sh.flavor,shape:'strike',hits:1,tgts:tg.map(t=>t.key),free:true,via:'ruckus',g:'pre',half:i+1};
    if(ran.length) act.part2=true;
    beats.push(act);
    b3Fire(F,'actionDeclared',{src:x,g:'pre'},beats);
    b3RunEffects(F,c,[Object.assign({op:'damage',ignoreGuard:guard},P.all&&vs?vs:null)]);
    c.g='post';
    b3KoCheck(F,c);
    for(const t of c.hit) if(!allHit.includes(t)) allHit.push(t);
    c.gOff+=1;
    ran.push(x);
  });
  Object.assign(c,{actor:u,src:u,skill:S1,hit:allHit,g:'post',tags:P.all?['aoe']:[],targets:allHit.length?allHit.slice():targets.filter(b3Alive)});
  b3BondFx(F,c,P);   // the rider (Tag Team, Bond II and up) or the aura (Super Tag Team), the Bond III Pep back (data/b3-bond-fx.js, engine/b3-bond.js)
  b3SpendCounters(F,c);
  b3PayLedger(F,c);   // a Break paid here is the combo's own too: it adds nothing to the gauge
  F.comboNoGain=false;
  b3RunReactions(F,beats);
  for(const x of ran) { c.actor=x; c.src=x; b3Fire(F,'actionEnd',{src:x,g:'post',c},beats); }
  Object.assign(c,{actor:u,src:u});
  b3PayLedger(F,c);
  b3KoCheck(F,c);
  b3IntentRefresh(F);
  b3EndTurn(F,u,rec,beats);
  return {ok:true,beats,partner:P.partner.key,title:P.title,rank:P.rank};
}

// ---------- The simple player ----------
// Super Tag Team whenever it is there. Tag Team when the gauge allows and the member could only Basic this turn (no Skill they
// can pay for), so the gauge is spent where a turn would be spent on a Basic. Returns {kind, target} or null.
function b3AutoRuckus(F,u) {
  for(const kind of ['full','double']) {
    const P=b3RuckusPlan(F,u,kind); if(!P.ok) continue;
    if(kind==='double'&&b3Auto(F,u,S=>S.slot!=='basic')) continue;
    // Aim at the monster the first partner's Basic would pick, or the first monster.
    let target=null;
    if(P.foeOpts.length) { const pt=P.parts[0],sc=o=>b3AutoScore(F,pt.unit,pt.S,pt.opts.find(q=>q.key===o.key)||o);
      target=P.foeOpts.slice().sort((a,b)=>sc(b)-sc(a))[0].key; }
    return {kind,target};
  }
  return null;
}
