'use strict';
// engine/b3-fork.js — Stars and forks (spec v12.1 sections 1.3 and 4, Stage C, build v12ledger). Loads after engine/b3-ops.js and engine/b3-over.js. RULES FILE: no drawing, no page.
//
// STARS. A Core Skill (slot s1 to s4) of a Vibe at Rank 3 or more has two stars: its damage, healing and shields are 10% bigger (B3_RULES.stars.pot). The kit lists those Skills
// (`u.stars`, engine/b3-progress.js b3StarList); b3Act reads the number into `c.pot`, and the damage, heal, shield and splash ops multiply it in through b3Sc(c). There is no VP wallet.
//
// FORKS. At Rank 5 each Core Skill has Path A (the default) and Path B (data/b3-forks.js: `fk(id, A, B)` puts {A, B} on the Skill as `fork`). A path is a patch on the Skill as it
// is played (the plain Skill, or the Skill with Overpep on): `tpl` names one of the eight templates of spec 1.3, and the rest of a row is its own: `set` (fields), `edit`
// ([[match, fields]], the first effect that has every field of `match`), `addFirst` and `add` (effects put before and after the Skill's own), `potMul`, `potWide`, `rec` (a number
// added to the Base Recovery), `over` (a second patch used only when the Skill is Overpepped, for the seven Overpep rows that replace the whole effect list). b3ForkDerive
// builds the Skill with a path on, once per path; the id stays the Skill's own. The loadout's `fork` ({skill id: 'B'}) decides each Core Skill's path; the kit gives it to the unit
// as `u.fork` ({skill id: 'A' or 'B'}, every Core Skill of a Vibe at Rank 5). Rose Mode always plays Path A (its loadout has no `fork`).
// The templates (spec 1.3):
//   Lingering Effect  statuses, buffs and shields this Skill applies last 1 turn longer      Pep Spark   refunds 1 Pep on a Pet Peeve hit or a debuff taken off an ally, once a round
//   Wide Reach        damage, healing and shields 20% bigger when it reaches 2 or more       Tempo Shove each monster it hits is pushed 15 ticks (only ally targets: each pulled 15)
//   Breaker Edge      1 more Composure from a monster it hits that held a Prime or a debuff  Iron Poise  the user gains a shield of 15% Max HP
//   Quick Tempo       Base Recovery 15 lower                                                  Heavy Impact damage, healing and shields 25% bigger
const B3_FORK_FOE_TARGETS=['foe','foe_row','all_foes','foe_front','random_foes'];
// The size multiplier of an action: the rider share (engine/b3-custom.js `scale`) times the stars, Heavy Impact and Wide Reach (`pot`).
const b3Sc=(c,F)=>(c.scale||1)*(c.pot||1)*((c.potWide&&F&&b3ReachOf(F,c)>=2)?c.potWide:1);
// How many different units this Skill's damage, healing and shield effects reach (Wide Reach: 20% bigger when it is 2 or more). Counted once per action, before the first effect lands; a
// random pick counts as one. The Skill's `later` part is a separate action and does not count.
function b3ReachOf(F,c) {
  if(c.reach!=null) return c.reach; const seen=new Set(),S=c.skill;
  for(const e of (S&&S.effects)||[]) { if(!['damage','heal','shield','splash'].includes(e.op)) continue;
    const to=e.to||'target'; if(e.op==='damage'&&!e.to) { for(const t of c.targets) seen.add(t.key); continue; }
    if(/^random/.test(to)) { seen.add('?'+to); continue; }
    let L=[]; try { L=b3Who(F,c,to); } catch(x) { L=[]; } for(const t of L) seen.add(t.key); }
  return c.reach=seen.size;
}
// The potency of this Skill for this unit: stars (the base Skill's id) and Heavy Impact (potMul). Wide Reach (potWide) is read by b3Sc, once it is known how many units the Skill reaches.
function b3PotOf(u,S,targets) {
  const base=S.overOf||S.id; let p=1;
  if(u&&(u.stars||[]).includes(base)) p*=B3_RULES.stars.pot;
  if(S.potMul) p*=S.potMul;
  return p;
}
// The Core Skills of a kit that carry two stars: a Core Skill whose own Vibe is at Rank 3 or more.
function b3StarList(L,vibes,skills) {
  const need=B3_RULES.rankUnlock.stars2,ok=new Set();
  for(const V of vibes) if(V&&b3VibeRank(L,V.id)>=need) for(const s of V.skills) ok.add(s);
  return skills.filter(s=>ok.has(s)&&B3_SKILLS[s]&&B3_RULES.skillSlots.slice(0,4).includes(B3_SKILLS[s].slot));
}
// The Core Skills of a kit whose fork is open (their own Vibe at Rank 5), each with its path: the loadout's pick, or A.
function b3ForkMap(L,vibes,skills) {
  const need=B3_RULES.rankUnlock.fork,ok=new Set(),out={};
  for(const V of vibes) if(V&&b3VibeRank(L,V.id)>=need) for(const s of V.skills) ok.add(s);
  for(const s of skills) if(ok.has(s)&&B3_SKILLS[s]&&B3_SKILLS[s].fork&&B3_RULES.skillSlots.slice(0,4).includes(B3_SKILLS[s].slot)) out[s]=(L.fork&&L.fork[s]==='B')?'B':'A';
  return out;
}
// ---------- The templates ----------
const b3FkTurns=e=>{ const S=B3_STATUS[e.id]; return S&&S.dur.unit!=='permanent'?(e.n||S.dur.n):null; };
function b3FkLinger(list) {
  for(const e of list) {
    if(['status','prime','intercept','taunt'].includes(e.op)&&!e.oneOf) { const n=b3FkTurns(e); if(n!=null) e.n=n+B3_RULES.fork.lingering; }
    else if(e.op==='shield') e.turns=(e.turns||B3_RULES.shieldTurns)+B3_RULES.fork.lingering;
    else if(e.op==='later') b3FkLinger(e.effects);
  }
}
const B3_FORK_TPL={
  lingering:D=>{ b3FkLinger(D.effects); },
  spark:D=>{ D.effects.push({op:'forkSpark'}); },
  wide:D=>{ D.potWide=B3_RULES.fork.wide; },
  shove:D=>{
    if(B3_FORK_FOE_TARGETS.includes(D.target)) { D.effects.push({op:'push',n:B3_RULES.fork.shove,to:'target'}); return; }
    const toAll=D.target==='self'&&D.effects.some(e=>e.to==='allies');
    D.effects.push({op:'pull',n:B3_RULES.fork.shove,to:toAll?'allies':'target'});   // an ally Skill: each ally it reaches is pulled
  },
  breaker:D=>{ D.effects.unshift({op:'forkBreakerMark'}); D.effects.push({op:'forkBreaker'}); },
  poise:D=>{ D.effects.push({op:'shield',pct:B3_RULES.fork.poise,to:'self'}); },
  quick:D=>{ D.rec=(D.rec!=null?D.rec:B3_RULES.recovery[D.slot])-B3_RULES.fork.quick; },
  heavy:D=>{ D.potMul=(D.potMul||1)*B3_RULES.fork.heavy; }
};
// The ops the templates (and the rows that need one) add.
// forkSpark: +1 Pep to the user when this action hit a Pet Peeve or took a debuff off someone, once a round.
B3_OPS.forkSpark=(F,c,e)=>{
  const u=c.actor; if(u.pep==null||u.used.spark===F.round) return;
  const peeve=(c.hit||[]).some(t=>c.ledger&&c.ledger[t.key]&&c.ledger[t.key].peeve);
  if(!peeve&&!(c.cleansed>0)) return;
  const got=b3Pep(F,u,B3_RULES.fork.spark||1,'effect'); u.used.spark=F.round; if(got) c.beats.push({t:'pep',tgt:u.key,n:got,pep:u.pep,g:c.g});
};
// forkBreakerMark / forkBreaker: Breaker Edge looks at the monsters before the Skill lands (the Primes and debuffs it puts on do not count), then shaves 1 more Composure from those it hit.
B3_OPS.forkBreakerMark=(F,c,e)=>{ const m=c.fkBreak=c.fkBreak||{};
  for(const t of c.targets) if(b3Alive(t)&&t.side==='foe'&&Object.keys(t.st).some(id=>['debuff','prime','mark'].includes(B3_STATUS[id].kind))) m[t.key]=true; };
B3_OPS.forkBreaker=(F,c,e)=>{ for(const t of (c.hit&&c.hit.length?c.hit:c.targets)) if(b3Alive(t)&&c.fkBreak&&c.fkBreak[t.key]) b3Pips(c,t,B3_RULES.fork.breaker); };
// ---------- Deriving a path ----------
const b3FkDup=x=>JSON.parse(JSON.stringify(x));
const b3FkHas=(e,m)=>Object.keys(m).every(k=>e[k]===m[k]);
function b3ForkPatch(D,P,strict) {
  if(P.set) Object.assign(D,b3FkDup(P.set));
  for(const [m,x] of (P.edit||[])) { const e=D.effects.find(y=>b3FkHas(y,m)); if(e) Object.assign(e,b3FkDup(x)); else if(strict) throw new Error('fork edit finds no effect '+JSON.stringify(m)+' in '+D.id); }
  D.effects=[...b3FkDup(P.addFirst||[]),...D.effects,...b3FkDup(P.add||[])];
  if(P.potMul) D.potMul=(D.potMul||1)*P.potMul;
  if(P.potWide) D.potWide=P.potWide;
  if(P.rec) D.rec=(D.rec!=null?D.rec:B3_RULES.recovery[D.slot])+P.rec;
  if(P.fn) P.fn(D,b3FkTools);   // a path written for one Skill alone: a function that changes the copy
}
// The small tools a path's `fn` uses. find: the first effect with every field of `m` (looking inside a `later` too); edit: change it (a miss throws, except on an Overpepped Skill whose row replaced the list); add / addFirst: put effects after / before the Skill's own.
const b3FkTools={
  find:(D,m)=>{ const hit=l=>{ for(const e of l) { if(b3FkHas(e,m)) return e; if(e.op==='later'&&e.effects) { const x=hit(e.effects); if(x) return x; } } return null; }; return hit(D.effects); },
  edit(D,m,x) { const e=this.find(D,m); if(e) Object.assign(e,b3FkDup(x)); else if(!D.over) throw new Error('fork finds no effect '+JSON.stringify(m)+' in '+D.id); return e; },
  add:(D,x)=>{ D.effects.push(...b3FkDup(x)); },
  addFirst:(D,x)=>{ D.effects.unshift(...b3FkDup(x)); },
  later(D,x) { const e=D.effects.find(y=>y.op==='later'); if(e) e.effects.push(...b3FkDup(x)); else if(!D.over) throw new Error('fork finds no later in '+D.id); },
  // swap: every status effect of the Skill that names `from` (a status id, or a list of them; an Overpep row may use its own '_o' copy) puts a variant of that status instead: the variant is
  // the status row copied, then changed by `mut` (b3FkVariant). A miss throws, except on an Overpepped Skill whose row replaced the list.
  swap(D,from,tag,mut) { const ids=[].concat(from).flatMap(i=>[i,i+'_o']); let n=0;
    const walk=l=>{ for(const e of l) { if(['status','prime','intercept','taunt'].includes(e.op)&&ids.includes(e.id)&&B3_STATUS[e.id]) { e.id=b3FkVariant(e.id,tag,mut); n++; } if(e.op==='later'&&e.effects) walk(e.effects); } };
    walk(D.effects); if(!n&&!D.over) throw new Error('fork swap finds no status '+JSON.stringify(from)+' in '+D.id); return n; },
  // hswap: the same for the hazard a Skill lays (op 'hazard').
  hswap(D,from,tag,mut) { const ids=[from,from+'_o']; let n=0;
    for(const e of D.effects) if(e.op==='hazard'&&ids.includes(e.id)&&B3_HAZARDS[e.id]) { e.id=b3FkVariantH(e.id,tag,mut); n++; }
    if(!n&&!D.over) throw new Error('fork hswap finds no hazard '+from+' in '+D.id); return n; }
};
// A status (or hazard) variant: the row copied under the id `<id>_f<tag>` and changed by mut. Kept off the enumerable tables, so the lists the guide and the checks walk do not change.
function b3FkVariant(id,tag,mut) { const v=id+'_f'+tag; if(B3_STATUS[v]) return v;
  const S=b3FkDup(B3_STATUS[id]); S.id=v; mut(S); Object.defineProperty(B3_STATUS,v,{value:S,enumerable:false,writable:true,configurable:true}); return v; }
function b3FkVariantH(id,tag,mut) { const v=id+'_f'+tag; if(B3_HAZARDS[v]) return v;
  const H=b3FkDup(B3_HAZARDS[id]); H.id=v; mut(H); Object.defineProperty(B3_HAZARDS,v,{value:H,enumerable:false,writable:true,configurable:true}); return v; }
// S is the Skill as it is played (the plain row, or the derived Overpep row). Returns it with the path on, or S itself when it has no such path.
function b3ForkDerive(S,path) {
  const base=S&&B3_SKILLS[S.overOf||S.id],P=base&&base.fork&&base.fork[path]; if(!P) return S;
  if(S._fk&&S._fk[path]) return S._fk[path];
  const D=Object.assign({},S); D.effects=b3FkDup(S.effects);
  if(P.tpl) B3_FORK_TPL[P.tpl](D);
  b3ForkPatch(D,P.over&&S.over?Object.assign({},P,P.over):P,!S.over);   // an Overpep row that replaced the list may not hold what a path edits: only the plain Skill must
  D.fk=path; D.forkOf=base.id; D.forkName=P.n; D.forkText=P.t; D.short=(S.short||'')+' '+path+': '+P.t; D.desc=S.desc+' Path '+path+(P.n?' '+P.n:'')+': '+P.t;
  delete D._over; delete D._fk;
  if(!S._fk) Object.defineProperty(S,'_fk',{value:{},enumerable:false,writable:true});
  return S._fk[path]=D;
}
// The Skill as this unit plays it: its fork path on, if the kit says that Skill's fork is open.
function b3ForkFor(u,S) { if(!S||!u||!u.fork) return S; const p=u.fork[S.overOf||S.id]; return p?b3ForkDerive(S,p):S; }
// ---------- What the paths written for one Skill alone need from the rules ----------
// Selectors (b3Who falls back on this): randomOtherFoe (one monster other than the first chosen), interruptedTargets (the monsters this move cancelled), alliesWith:<id> and foesWithout:<id>
// (units that wear / do not wear a status), targetsGuarded (the monsters reached that hold a shield or a buff), thirdLinked (Three-Phase: the monsters without a Copper Link, so 3 are linked in all).
function b3ForkWho(F,c,to) {
  const foes=()=>b3Live(F,b3Other(c.actor.side)),reached=()=>(c.didDamage?c.hit:c.targets);
  if(to==='randomOtherFoe') { const p=c.tgt||c.targets[0],L=foes().filter(o=>o!==p); return L.length?[L[Math.floor(b3Rand(F)*L.length)]]:[]; }
  if(to==='interruptedTargets') return (c.interrupted||[]).filter(b3Alive);
  if(typeof to==='string'&&to.startsWith('alliesWith:')) { const id=to.slice(11); return b3Live(F,c.actor.side).filter(o=>o.st[id]); }
  if(typeof to==='string'&&to.startsWith('foesWithout:')) { const id=to.slice(12); return foes().filter(o=>!o.st[id]); }
  if(to==='swappedFoe') return c.swapped&&b3Alive(c.swapped)?[c.swapped]:[];
  if(to==='thirdLinked') { const have=foes().filter(o=>o.st.copper_link).length; return foes().filter(o=>!o.st.copper_link).slice(0,Math.max(0,3-have)); }   // Three-Phase: monsters not yet linked, up to 3 linked in all
  if(to==='alliesWithGlaze') return b3Live(F,c.actor.side).filter(o=>o.shields.some(sh=>sh.glaze));
  if(to==='targetsGuarded') return reached().filter(t=>b3Alive(t)&&(b3ShieldTotal(t)>0||Object.keys(t.st).some(id=>B3_STATUS[id].kind==='buff')));
  return null;
}
// Bonus conditions (b3Cond falls back on this): soloFoe (only one monster stands: Solo Earworm), buffedOrFastest (the monster holds a buff, or is the fastest standing: Screen Glare).
const B3_FORK_COND={
  soloFoe:(F,c)=>b3Live(F,b3Other(c.actor.side)).length===1,
  buffedOrFastest:(F,c,cond,t)=>Object.keys(t.st).some(id=>B3_STATUS[id].kind==='buff')||b3Live(F,t.side).every(o=>b3Stat(o,'spd')<=b3Stat(t,'spd'))
};
B3_CONDS.push(...Object.keys(B3_FORK_COND));
// Suite Door Slide, Path A Pod Upgrade: the Pep a redirected hit pays Tom is 2 (instead of 1) once a round. Returns the Pep to add to the usual one.
function b3PodPep(F,t,forKey) {
  const X=b3Unit(F,forKey); if(!X||t.used.pod===F.round) return 0;
  const id=Object.keys(X.st).find(i=>B3_STATUS[i].intercept&&B3_STATUS[i].intercept.pep&&X.st[i].src===t.key); if(!id) return 0;
  t.used.pod=F.round; return B3_STATUS[id].intercept.pep-B3_RULES.pep.intercept;
}
const b3FkHitKeys=c=>[...new Set((c.hit||[]).map(t=>t.key))];
// forkIf: run `effects` only when `cond` holds (interrupted: this move cancelled a wound-up act).
B3_OPS.forkIf=(F,c,e)=>{ if(e.cond==='interrupted'&&!(c.interrupted&&c.interrupted.length)) return; if(e.cond==='swapped'&&!c.swapped) return; b3RunEffects(F,c,e.effects); };
// forkMarkWith / forkPipsWith (Five-Hundred-Degree Boule, Path A Crispy Ear): the monsters that hold a status BEFORE the move lands (the move's own Sizzle uses a Drenched up), then 1 more Composure off those it hit.
B3_OPS.forkMarkWith=(F,c,e)=>{ const m=c.fkWith=c.fkWith||{}; for(const t of c.targets) if(b3Alive(t)&&t.st[e.id]) m[e.id+':'+t.key]=true; };
B3_OPS.forkPipsWith=(F,c,e)=>{ for(const t of (c.hit&&c.hit.length?c.hit:c.targets)) if(b3Alive(t)&&c.fkWith&&c.fkWith[e.id+':'+t.key]) b3Pips(c,t,e.n); };
// forkSour (Nerds Toss, Path A Sour Batch): each bounce puts -10% Defense on the monster it lands on, two bounces on one monster stack to -20%.
B3_OPS.forkSour=(F,c,e)=>{ for(const t of (c.hit||[]).filter((x,i,a)=>a.indexOf(x)===i)) { if(!b3Alive(t)) continue;
  const n=c.beats.filter(x=>x.t==='hit'&&x.tgt===t.key&&!x.splash&&!x.tick).length;
  b3PutStatus(F,c,t,{id:'sour_batch'}); if(n>=2) b3PutStatus(F,c,t,{id:'sour_batch_2'}); } };
// forkBelly (Supersonic Raspberry, Path B Belly Laugh): +1 Pep to the user for a Pet Peeve hit (every time, no round limit).
B3_OPS.forkBelly=(F,c,e)=>{ const u=c.actor; if(u.pep==null) return;
  if(!(c.hit||[]).some(t=>c.ledger&&c.ledger[t.key]&&c.ledger[t.key].peeve)) return;
  const got=b3Pep(F,u,1,'effect'); if(got) c.beats.push({t:'pep',tgt:u.key,n:got,pep:u.pep,g:c.g}); };
// forkOverload (Main Breaker Flip, Path B Overload): 2 more Composure off a Wired Boss.
B3_OPS.forkOverload=(F,c,e)=>{ for(const t of (c.hit&&c.hit.length?c.hit:c.targets)) if(b3Alive(t)&&t.st.wired&&t.D&&t.D.role==='boss') b3Pips(c,t,2); };
// forkNapkins (You Gotta Fold It, Path A Extra Napkins): one debuff comes off the user, or else off an ally standing beside.
B3_OPS.forkNapkins=(F,c,e)=>{ const has=u=>Object.keys(u.st).some(id=>['debuff','mark'].includes(B3_STATUS[id].kind)&&!B3_STATUS[id].flags.includes('noCleanse')&&!u.st[id].noCleanse);
  const w=[c.actor,...b3Adjacent(F,c.actor)].find(u=>b3Alive(u)&&has(u)); if(!w) return;
  const keep=c.tgt; c.tgt=w; B3_OPS.cleanse(F,c,{n:1,to:'target'}); c.tgt=keep; };
// forkPullPer (Vacuum Ram, Path B Carpet Lines): the user is pulled forward `n` ticks for every buff the move took.
B3_OPS.forkPullPer=(F,c,e)=>{ if(c.stripped>0) B3_OPS.pull(F,c,{n:e.n*c.stripped,to:'self',next:true}); };
// Decoy Fluff (Backup-Lamby Bait & Switch, Path B): while Rose hides, a family member holding a status with the `decoy` flag soaks one single-target hit aimed at the family. The hit does not
// land, nothing rides on it, and the status is used up. Returns true when it took the hit.
function b3DecoyTake(F,c,tg,h) {
  if(!tg.some(t=>t.side==='party')) return false;
  const D=b3Live(F,'party').find(o=>Object.keys(o.st).some(i=>B3_STATUS[i].flags.includes('decoy'))); if(!D) return false;
  const id=Object.keys(D.st).find(i=>B3_STATUS[i].flags.includes('decoy'));
  b3EndStatus(F,D,id,'used'); c.soak=c.soak||{}; for(const t of tg) c.soak[t.key]=(c.soak[t.key]||0)+1;
  c.beats.push({t:'soak',tgt:tg[0].key,id,g:h},{t:'statusEnd',tgt:D.key,id,why:'used',g:h}); return true;
}
// Rose Mode (the difficulty with `recommend`, engine/feel.js) always plays Path A: a unit built while it is on has no fork map. The simulator has no difficulty, so it is never on there.
function b3RoseA() { try { return !!b7Diff().recommend; } catch(e) { return false; } }
