'use strict';
// engine/b3-stage.js: the stage layer of a move (movestage2, plan claude/move-staging-plan.md). movebench8: the steps, lasting things, set piece, objects, marks and budget come from the move's spec (engine/b3-spec.js msStageRow).
// A move has three layers: BODY (the baked video of the person acting, engine/b3-clips.js), STAGE (what this file draws across the battlefield from the
// row, timed to marks on the body clip) and, for a Capstone, a SET PIECE (the row's `setpiece`: dim, the stage fills the screen, restore).
// Drawing and timing only: nothing here changes the fight (Battle 3 resolved the whole result before this plays). A move whose row exists but whose body clip or
// assets are not ready plays what the move plays today (b3PlayMove). Times in a row are seconds at 1x on the BATTLE CLOCK: B3_TEMPO is not applied.
// The only stage actions are those of plan 4.1: fly hover drop cross rain surround place pop words foe shake flash dim glow sfx (and, since movefile1, candystagea and candystageb: freeze cutin say status guest spot sprinkles music; since pausehold1 pause; since polishloop1 the polish kit at the end of this file: punch impact beat slow takeover paint). No move has code of its own.
// Assets (data/stage/*.js, baked by tools/clip-bake/bake_stage.py) are lazy atlases named clip_stage_<owner>-<name>: they are asked for through B3C.need like a clip,
// so they count toward the clip memory limit (b3cLoaded) and are released with the clips.
// Field: the monsters stand on the LEFT, the party on the right; a fighter faces left.
const B3G={at:null,stand:{},A:{},els:[],ins:[],words:[],cutins:[],dim:{from:0,to:0,t0:0,dur:0},spot:null,spr:[],shake:null,glows:[],lflash:[],hops:[],tfs:[],run:null,hits:0,guest:null,held:[],rolls:[],ghosts:{}};
const B3G_KEEP=9000;   // ms an asset stays wanted after it was last asked for

// The baked stage assets (data/stage/*.js, written by tools/clip-bake/bake_stage.py) call b3gDefine; those files load right after this one (index.html).
const B3G_DATA={};
function b3gDefine(key,D){ B3G_DATA[key]=D; b3gRegister(key,D); }
// One stage asset (a data/stage/*.js file calls b3gDefine; the tests register their own through this).
function b3gRegister(key,D) {
  const fk=key.replace('/','-'),rects={}; D.rects.forEach((r,i)=>{ rects[i]=r; });
  B3G.A[key]={key,fk,D,atlas:paintedAtlas('clip_stage_'+fk,D.src,rects,1)};
}

const b3gAssetsOf=R=>Object.keys(R.assets||{});
// movebench2: cfg.bench is set only by the Move Workbench preview fight (engine/b3-bench.js). There, a row whose body video is not made yet plays its stage steps,
// effects, freeze, shake and sounds over the mover's idle video, and the pictures of its marks fall at 24 pictures a second inside its budget. The game never sets it.
const b3gBench=()=>!!(typeof B3!=='undefined'&&B3.active&&B3.cfg&&B3.cfg.bench);
// movefile1: a move that is being assembled from parts (spec `assembling: true`) plays on stand-ins for the clips and pictures that are not made yet, in the Move Workbench and in the Battle Lab (cfg.lab), never in a story fight.
const b3gAssembling=R=>!!(R&&R.assembling&&typeof B3!=='undefined'&&B3.active&&B3.cfg&&(B3.cfg.bench||B3.cfg.lab));
const b3gPartsOf=R=>R&&R.parts&&R.parts.length?R.parts:null;
const b3gPartClips=p=>p.talk&&p.talk.clip?[p.clip,p.talk.clip]:[p.clip];   // studiowire1: a part with a mouth-open copy (`talk`) needs that clip loaded and baked too   // movefile1: body.parts of the spec, in the order they play
// candystagea: a guest is another person who stands beside the mover for part of a move (Ms. Cathy in Chocolate Sharesies). The move file's `stage.guests` describes her ({name, dx, dy, rows, hand, sparkle, tint, sparkle_scale}) and the step `guest`
// (op arrive, play, sparkle, leave) moves her: she appears in a warm sparkle beside and behind the mover on the mover's own ground line, plays baked videos of herself (a clip named by the step, cut like a part's), and leaves in a sparkle.
// She is not a party member: the rules never see her, she takes no turn and no hit. Her clips are ordinary baked clips (data/clips/), so they load, count toward the clip memory limit and are let go with the move's other clips.
const b3gGuestClips=R=>{ const out=[]; for(const s of [].concat((R&&R.steps)||[],(R&&R.setpiece&&R.setpiece.steps)||[])) if(s.do==='guest'&&s.clip&&!out.includes(s.clip)) out.push(s.clip); return out; };
const b3gHoldsAll=R=>!!(R&&[].concat(R.steps||[],R.setpiece&&R.setpiece.steps||[]).some(s=>(s.do==='status'&&s.all===true)||(s.do==='hug'&&s.beat==='care')));   // lambyhug1: the hug's care beat lands the heals and shields one member at a time
const b3gHoldsStrip=R=>!!(R&&[].concat(R.steps||[],R.setpiece&&R.setpiece.steps||[]).some(s=>s.do==='status'&&s.strip===true));   // sstmatte1: a `status` step with strip:true also holds the strip beat (a shield or buff taken off the monster) until the step (Safety-Scissor Trim's third snip)
const b3gHoldsPull=R=>!!(R&&[].concat(R.steps||[],R.setpiece&&R.setpiece.steps||[]).some(s=>s.do==='status'&&s.pull===true));   // gspkf4: a `status` step with pull:true shows the turn-bar jump (the end group's `pull` beat) at that step, not after the move
const b3gHolds=R=>!!(R&&[].concat(R.steps||[],R.setpiece&&R.setpiece.steps||[]).some(s=>s.do==='status'||(s.do==='hug'&&s.beat==='care')));   // candystagea: the move shows its status beat itself, at a step (the buff lands when the first bar does)
const b3gNoVideo=R=>!!(R&&R.body&&(R.nobody||(!BCLIPS[R.body.clip]&&(b3gBench()||b3gAssembling(R)))));   // movebench15: a row with no body at all (the Super Tag Team, R.nobody) always plays on the stand-in, in the game too
// The stand-in for the missing clip: as long as the row's budget, with a picture every 1/24 s (a mark {pic:n} is n/24 s, never past 95% of the budget).
function b3gStandIn(R) {
  const key=R.body.clip+'|'+(R.budget||3); if(B3G.stand[key]) return B3G.stand[key];
  const dur=Math.round((R.budget||3)*1000),n=Math.max(2,Math.round(dur/1000*24)),ms=[]; for(let i=0;i<n;i++) ms.push(Math.min(i*1000/24,dur*.95));
  return B3G.stand[key]={id:null,dur,n,ms,standIn:true};
}
const b3gClipOf=R=>BCLIPS[R.body.clip]?b3cCut(BCLIPS[R.body.clip],R.body.cut):(b3gNoVideo(R)?b3gStandIn(R):null);   // movebench12: a spec's cut
// A row is usable when its body clip and every asset are baked into this build (otherwise the move plays what it plays today).
// movebench10: in the workbench preview only (cfg.pink, set by engine/b3-bench.js; never by the game or the golden recorder) an object with no baked picture is a pink dashed box of its size, so a row whose picture is
// not made yet still plays its stage. The game plays a row only when every picture is baked, as before.
const b3gPink=()=>!!(typeof B3!=='undefined'&&B3.active&&B3.cfg&&B3.cfg.pink)||!!B3G.pinkRun;   // movefile1: pinkRun is on while an assembling move plays in the Battle Lab
const b3gDefined0=R=>!!(R&&R.body&&(R.nobody?(b3gPink()||b3gAssetsOf(R).every(k=>B3G.A[k])):((BCLIPS[R.body.clip]&&(b3gPink()||b3gAssetsOf(R).every(k=>B3G.A[k])))||b3gNoVideo(R))));
// movefile1: a row with parts is usable when every part's clip is baked (or stand-ins are allowed) and every picture is baked (or pink boxes are allowed).
const b3gDefined=R=>{ const P=b3gPartsOf(R); if(!P) return b3gDefined0(R); if(!R.body) return false; const ok=b3gBench()||b3gAssembling(R); return (P.every(p=>b3gPartClips(p).every(c=>BCLIPS[c]))||ok)&&(b3gGuestClips(R).every(c=>BCLIPS[c])||ok)&&(b3gPink()||b3gAssembling(R)||b3gAssetsOf(R).every(k=>B3G.A[k])); };   // candystagea: a guest's clips must be baked too
function b3gWarm(R) {
  const P=b3gPartsOf(R); if(P) for(const p of P) for(const c of b3gPartClips(p)) b3cWant(c,B3G_KEEP); else b3cWant(R.body.clip,B3G_KEEP);
  for(const c of b3gGuestClips(R)) b3cWant(c,B3G_KEEP);
  for(const k of b3gAssetsOf(R)) if(B3G.A[k]) B3C.need.set('stage_'+B3G.A[k].fk,performance.now()+B3G_KEEP);
}
// ownclips2: asked when a move is highlighted in the deck (b3Select), before it is used: an assembled move's clips are the parts', not the spec's one body clip, so they load while the player reads it
// instead of after the press (a cold phone waited about a second for them). Returns the clip ids asked for.
function b3gWarmMove(id) { try { for(const OR of (typeof msOnRowsOf==='function'?msOnRowsOf(String(id).replace(/^move:/,'')):[])) b3gWarm(OR);   // tomanswers1: and the clips and pictures of the moments the move leaves behind (assembly.on)
    const LR=typeof msLaterRow==='function'?msLaterRow(String(id).replace(/^move:/,'')):null; if(LR) b3gWarm(LR);   // cozyrosie2: the clips of the next-turn part load with the rest
    const R=typeof msStageRow==='function'?msStageRow(id):null; if(!R||!b3gDefined(R)) return []; b3gWarm(R); const P=b3gPartsOf(R);
    for(const st of [].concat(R.steps||[],(R.setpiece&&R.setpiece.steps)||[])) if(st&&st.do==='cutin'&&st.story===true) { const V=b3gVictoryOf(st.asset); if(V) b3cWant(V.cid,B3G_KEEP); }   /* capvictory1: a story cut-in's victory video loads while the move is read */
    { const S=typeof B3_SKILLS!=='undefined'&&B3_SKILLS[String(id).replace(/^move:/,'')]; if(S&&S.slot==='cap'&&typeof B3_VIBES!=='undefined'&&B3_VIBES[S.vibe]) { const v=b3cOf(B3_VIBES[S.vibe].owner,'victory'); if(v) b3cWant(v,B3G_KEEP); } }   /* and a Capstone's banner video */ return (P?[].concat(...P.map(b3gPartClips)).filter(Boolean):[R.body.clip]).concat(b3gGuestClips(R).filter(c=>BCLIPS[c])); } catch(e) { return []; } }
// The move is over: its video and pictures are no longer asked for, so paintedTick lets them go 3 s later (a phone holds about 16 clip pictures; the next move's own are loading by then).
// A lasting element that is still on screen asks again every frame (b3gWarmDef), so it keeps what it draws.
function b3gLetGo(R) { const P=b3gPartsOf(R); if(P) for(const p of P) for(const c of b3gPartClips(p)) B3C.need.delete(c); else B3C.need.delete(R.body.clip); for(const c of b3gGuestClips(R)) B3C.need.delete(c); for(const k of b3gAssetsOf(R)) if(B3G.A[k]) B3C.need.delete('stage_'+B3G.A[k].fk); }
const b3gReady0=R=>b3gDefined(R)&&(b3gNoVideo(R)||b3gPink()?b3gAssetsOf(R).every(k=>!B3G.A[k]||B3G.A[k].atlas.ready)&&(b3gNoVideo(R)||b3cReady(R.body.clip)):b3cReady(R.body.clip)&&b3gAssetsOf(R).every(k=>B3G.A[k].atlas.ready));
const b3gReady=R=>{ const P=b3gPartsOf(R); if(!P) return b3gReady0(R); if(!b3gDefined(R)) return false; return P.every(p=>b3gPartClips(p).every(c=>!BCLIPS[c]||b3cReady(c)))&&b3gGuestClips(R).every(c=>!BCLIPS[c]||b3cReady(c))&&b3gAssetsOf(R).every(k=>!B3G.A[k]||B3G.A[k].atlas.ready); };
// The row of the move or attack this `act` beat plays, or null (a move or attack with no stage in its spec, a row that is not baked yet). movebench14: a monster's attack has one too, from its spec 'act:<monster>:<attack>'.
function b3gRowFor(head) {
  if(head&&head.t==='act'&&head.row) return head.row;   // tomanswers1: a staged answer (assembly.on['react:...'], engine/b3-spec.js msOnRow) carries its own row
  if(!head||(head.t!=='act'&&head.t!=='ruckusSpend')||!head.id||!head.src) return null;   // movebench15: the Super Tag Team spend beat (a head made by b3RuckusHead in engine/b3-play.js) has a row too
  if(head.later&&typeof msLaterRow==='function') return msLaterRow(head.id);   // cozyrosie2: the next-turn part of a move (b3LaterHead in engine/b3-play.js)
  const id=msIdOf(head),R=id?msStageRow(id):null;
  { const S0=id&&typeof msLive==='function'?msLive(id):null,only=S0&&S0.stage&&S0.stage.only;   // pmu1d: `stage.only` limits a shared move's staging to the people it names (Pick-Me-Up is Tom's own video; everyone else keeps their own give motion)
    if(Array.isArray(only)&&head.src) { const u=typeof b3Unit==='function'&&typeof B3!=='undefined'&&B3.F?b3Unit(B3.F,head.src):null; if(!u||only.indexOf(u.id)<0) return null; } }
  return R&&b3gDefined(R)?R:null;
}

// ---------- time and place ----------
const b3gEase=q=>{ q=Math.max(0,Math.min(1,q)); return q*q*(3-2*q); };
function b3gMarkMs(R,CL,name) { const m=R.body.marks&&R.body.marks[name]; if(!m) return null; return m.pic!=null?(CL.ms[Math.max(0,Math.min(CL.n-1,b3cPos(CL,m.pic)))]||0):m.f!=null?m.f*CL.dur:m.ms!=null?m.ms:null; }
// Seconds from the start of the move for an `at`: a number, a mark name, a step id, {mark,plus} or {step,plus}.
function b3gAt(R,CL,at,ids,O) {   // stageapproach1: O is the run-in, in seconds: a moment named on the video is measured from the video's start, which is O seconds into the move
  O=O||0;
  if(typeof at==='number') return at;
  if(typeof at==='string') { if(ids[at]!=null) return ids[at]; const m=b3gMarkMs(R,CL,at); return m==null?0:m/1000+O; }
  if(at&&at.mark) return (b3gMarkMs(R,CL,at.mark)||0)/1000+O+(at.plus||0);
  if(at&&at.step) return (ids[at.step]||0)+(at.plus||0);
  if(at&&at.hit) return (ids.$hit||0)+(at.plus||0);   // movebench9: the hit as the move's own timing names it (a mark, or the clip's hit picture), so a step that follows the hit moves with it
  return 0;
}
// movebench14: a monster's attack plays a stage too. It stands on the left and faces right, so everything that is "in front of", "behind", "at the hand", "the other side" or "the way across" is mirrored for it: b3gIsFoe, b3gHomeOf, b3gDir.
const b3gIsFoe=key=>!!key&&key[0]==='f';
function b3gH(key) { const u=b3Unit(B3.F,key); if(u.side==='foe'&&B3P.foe[key]) return b3FoeBox(key).h; const sp=b3Sp(u); return sp?sp.idle.length*sp.scale:60; }
const b3gHome=key=>b3PartyHome(b3Unit(B3.F,key));
// Where a unit stands and which way it faces: {cx, base, sc, dir}; dir is 1 for a family member (faces left, toward the monsters) and -1 for a monster (faces right), so `cx - 38*dir` is in front of either.
function b3gHomeOf(key) {
  if(b3gIsFoe(key)&&B3P.foe[key]) { const b=b3FoeBox(key); return {cx:b.x,base:B3P.foe[key].py,sc:B3P.foe[key].sc,dir:-1}; }
  const h=B3G.at&&B3G.at.key===key?{cx:B3G.at.cx,base:B3G.at.base}:b3gHome(key),sp=b3Sp(b3Unit(B3.F,key))||{scale:1}; return {cx:h.cx,base:h.base,sc:sp.scale,dir:1};   // stageapproach1: a member who ran to the monster holds the hand and the front where he stands now
}
const b3gDir=key=>b3gIsFoe(key)?-1:1;
// The other units on the mover's side that are up: family members for a family member, standing monsters for a monster.
function b3gAllies(src) {
  if(b3gIsFoe(src)) return B3.F.foes.filter(f=>f.key!==src&&B3P.foe[f.key]&&!B3.view.u[f.key].ko).map(f=>f.key);
  return B3.F.party.filter(u=>u.key!==src&&!B3.view.u[u.key].ko).map(u=>u.key);
}
// The units the mover is against: the monsters that are standing for a family member, the family members who are up for a monster.
function b3gOpponents(src) {
  if(b3gIsFoe(src)) return B3.F.party.filter(u=>!B3.view.u[u.key].ko).map(u=>u.key);
  return b3gLiveFoes();
}
const b3gFoeBase=key=>{ const L=B3P.foe[key]; return L?L.py:250; };
function b3gLiveFoes() { return B3.F.foes.filter(f=>B3P.foe[f.key]&&!B3.view.u[f.key].ko&&B3P.fa[f.key]&&B3P.fa[f.key].die==null).map(f=>f.key); }
// One anchor as a list of {x,y}. ctx: {src, tgts, attacker, carrier, CL, R}.
function b3gPts(name,ctx) {
  const src=ctx.src,out=[],one=(x,y)=>[{x,y}],fm=b3gIsFoe(src);
  if(fm) name={screen_left:'screen_right',screen_right:'screen_left'}[name]||name;   // movebench14: a monster crosses toward the family, the other way
  const sp=k=>b3Spot(k);
  { const mf=/^foe_(\d)$/.exec(name||''); if(mf) { const ks=b3gLiveFoes(); if(!ks.length) return one(220,200); const z=b3Spot(ks[(+mf[1])%ks.length]); return one(z.x,z.y); } }   // bbu2: foe_0, foe_1 ... the middle of the n-th live monster (wrapping), so a fan spreads over the whole row
  { const mt=/^(fam|tgt)(head|feet)?_(\d)$/.exec(name||''); if(mt) { const ks=mt[1]==='fam'?b3gKeysOf('family',ctx):(ctx.tgts||[]); const k=ks[+mt[3]]; if(!k) return []; const z=b3Spot(k); return one(z.x,mt[2]==='head'?z.top-4:mt[2]==='feet'?z.base-3:z.y); } }   // deedeekf7: fam_0 to fam_3 (famhead_N just over the head, tgtfeet_N where the target stands) (each family member standing, the mover too: one cherry cup each) and tgt_0, tgt_1 (each target of a pair: one blanket each); a missing one is empty, so its step draws nothing
  const front=()=>{
    if(fm) { const ks=b3gOpponents(src); let l=1e9,y=0; for(const k of ks) { const z=b3Spot(k); l=Math.min(l,z.x); y+=z.base; } return {x:Math.max(156,(ks.length?l:360)-70),y:ks.length?y/ks.length-30:230}; }   // the family's front: its left edge, mirrored from the monsters' right edge
    const ks=b3gLiveFoes(); let r=0,y=0; for(const k of ks) { const b=b3FoeBox(k); r=Math.max(r,b.x+b.w*.5); y+=b.y; } return {x:Math.min(420,r+70),y:ks.length?y/ks.length-30:230}; };
  switch(name) {
    case 'self': { const s=sp(src); return one(s.x,s.y); }
    case 'shield_unit': { const k=B3G.shieldAt&&b3Spot(B3G.shieldAt)?B3G.shieldAt:src,s=sp(k); return one(s.x,s.y); }   // tomanswers1: the one whose shield just broke or ran out (set by b3Show on the shieldBroken and shieldEnd beats)
    case 'self_front': { const h=b3gHomeOf(src); return one(h.cx-38*h.dir,h.base-12); }
    case 'above_self': { const s=sp(src); return one(s.x,s.top-26); }
    case 'self_feet': { const s=sp(src); return one(s.x,s.base-3); }   // reservecard1: the feet of the one acting, where he or she stands (the home slot): a landing puff
    case 'stand_feet': { const h=b3gHomeOf(src); return one(h.cx,h.base-3); }   // reservecard1: the feet where the mover strikes (after the run in, the strike slot): a braking puff
    case 'hand': { const h=b3gHomeOf(src),sc=h.sc,hd=(ctx.R.body.hand)||[16,.5*b3gH(src)/sc]; return one(h.cx-hd[0]*sc*h.dir,h.base-hd[1]*sc); }
    case 'target': return (ctx.tgts||[]).slice(0,1).map(k=>{ const s=sp(k); return {x:s.x,y:s.y}; });
    case 'each_target': return (ctx.tgts||[]).map(k=>{ const s=sp(k); return {x:s.x,y:s.y}; });
    case 'each_foe': return b3gLiveFoes().map(k=>{ const s=sp(k); return {x:s.x,y:s.y}; });   // mpmkf5: every living monster, whoever the move's rules hit (a capstone's blast reads on the whole enemy row)
    case 'target_near': return (ctx.tgts||[]).slice(0,1).map(k=>{ if(b3gIsFoe(k)&&B3P.foe[k]) { const b=b3FoeBox(k); return {x:b.x+b.w*.5,y:b.y+b.h*.5}; } const s=sp(k); return {x:s.x,y:s.y}; });   // studiowire1: where a monster's body ends on the side the family stands (its box's right edge), for a thing that slides up to it
    case 'each_target_near': return (ctx.tgts||[]).map(k=>{ const s=sp(k); if(b3gIsFoe(k)&&B3P.foe[k]) { const b=b3FoeBox(k); return {x:b.x+b.w*.5,y:s.y}; } return {x:s.x,y:s.y}; });   // ovskf4: one point on every target at once, where each monster's body ends on the family's side (a roll that sweeps over the whole row)
    case 'target_arm': return (ctx.tgts||[]).slice(0,1).map(k=>{ const s=sp(k),H=s.base-s.top; return {x:s.x-.12*H,y:s.top+.5*H}; });   // dmbpolish2: the outer arm of the one a move is aimed at, below the oversized head, from that one's own live height (x .12 of it off the middle, y half way down), so a thing stuck there sits right on Grace, Tom, Rose and Deedee alike
    case 'target_feet': return (ctx.tgts||[]).slice(0,1).map(k=>{ const s=sp(k); return {x:s.x,y:s.base-3}; });   // polishloop7c: where the one a move is aimed at stands (a family member's feet, a monster's floor point): Sheet-Pan Bribe's pan skids to a stop there
    case 'each_target_feet': return (ctx.tgts||[]).map(k=>{ const s=sp(k); return {x:s.x,y:s.base-3}; });   // rosekf16 (The Floor Is Lava!): one point on the floor under every target at once, where each one stands (target_feet for the whole row)
    case 'above_target': return (ctx.tgts||[]).slice(0,1).map(k=>{ const s=sp(k); return {x:s.x,y:s.top-30}; });
    case 'prev_target': return ctx.prevTgts&&ctx.prevTgts.length?(k=>{ const s=sp(k); return one(s.x,s.y); })(ctx.prevTgts[0]):b3gPts('hand',ctx);   // movefile1: where the step before this one (the previous hit) landed; the hand for the first
    case 'attacker': return ctx.attacker?(k=>{ const s=sp(k); return one(s.x,s.y); })(ctx.attacker):[];
    case 'carrier': return ctx.carrier?(k=>{ const s=sp(k); return one(s.x,s.y); })(ctx.carrier):[];
    case 'above_carrier': return ctx.carrier?(k=>{ const s=sp(k); return one(s.x,s.top-26); })(ctx.carrier):[];
    case 'most_hurt': return b3gKeysOf('most_hurt',ctx).map(k=>{ const z=sp(k); return {x:z.x,y:z.y}; });   // cozyrosie2: the family member the move's heal goes to
    case 'family': return b3gKeysOf('family',ctx).map(k=>{ const s=sp(k); return {x:s.x,y:s.y}; });
    case 'lowest_pep': return b3gKeysOf('lowest_pep',ctx).map(k=>{ const z=sp(k); return {x:z.x,y:z.y}; });   // bbu1: the family member who got the move's Pep (Mystery Blind-Box Unbox's golden card)
    case 'ally': case 'each_ally': return b3gAllies(src).map(k=>{ const s=sp(k); return {x:s.x,y:s.y}; }).slice(0,name==='ally'?1:9);
    case 'foes_front': return one(front().x,front().y);
    case 'foes_floor': { const ks=b3gLiveFoes(); let r=0,y=0; for(const k of ks) { const b=b3FoeBox(k),z=b3Spot(k); r=Math.max(r,b.x+b.w*.5); y=Math.max(y,z.base); } return ks.length?one(r,y):one(220,300); }   // polishloop5: the family-side edge of the monsters, on the floor line of the front row (where a thing that lands on them stands: Million Miler Perk's staircase, on one big monster or three small ones)
    case 'foes_body': { const ks=b3gLiveFoes(); let r=0,y=0; for(const k of ks) { const b=b3FoeBox(k),z=b3Spot(k); r=Math.max(r,b.x+b.w*.5); y+=z.y+(z.base-z.y)*.3; } return ks.length?one(r,y/ks.length):one(220,200); }   // milertransfer1: the family-side edge of the monsters, a little below the middle of their bodies (where the private stairs' steps come down on them)
    case 'screen_center': return one(288,162);
    case 'screen_left': return one(-70,162);
    case 'screen_right': return one(650,162);
    case 'top': return one(b3gHomeOf(src).cx,-50);
    case 'floor': return one(288,300);
    case 'guest': { const g=B3G.guest; return g?one(g.x,g.base-g.H*.5):[]; }   // candystagea: the middle of the guest's body
    case 'guest_hand': { const g=B3G.guest,hd=g&&g.D.hand; return g&&hd?one(g.x+(g.flip?-1:1)*hd[0]*g.sc,g.base-hd[1]*g.sc):[]; }   // where her baked clip holds the thing she throws (rows right of her middle, rows above her feet, before any turn)
    default: { const A=ctx.R&&ctx.R.anchors&&ctx.R.anchors[name]; if(!A) return []; const h=b3gHomeOf(src),hd=A; return one(h.cx-hd[0]*h.sc*h.dir,h.base-hd[1]*h.sc); }   // nerdstoss1: a point on the body the move file names (stage.anchors: rows left of the middle, rows above the feet), like `hand`
  }
}
const b3gPt=(name,ctx)=>(b3gPts(name,ctx)[0]||{x:288,y:162});
// The units an anchor names (movebench10: who a placed, floating or surrounding object belongs to).
function b3gKeysOf(name,ctx) {
  const n=String(name||'self').replace(/^above_/,''),others=()=>b3gAllies(ctx.src);
  switch(n) {
    case 'self': return [ctx.src];
    case 'target': return (ctx.tgts||[]).slice(0,1);
    case 'each_target': return (ctx.tgts||[]).slice();
    case 'each_foe': return b3gLiveFoes().slice();
    case 'attacker': return ctx.attacker?[ctx.attacker]:[];
    case 'carrier': return ctx.carrier?[ctx.carrier]:[];
    case 'most_hurt': { const l=B3.F.party.filter(u=>B3.view.u[u.key]&&!B3.view.u[u.key].ko).sort((x,y)=>B3.view.u[x.key].hp/B3.view.u[x.key].maxHp-B3.view.u[y.key].hp/B3.view.u[y.key].maxHp||x.slot-y.slot); return l.length?[l[0].key]:[ctx.src]; }   // cozyrosie2: the same pick as the heal's lowestAlly (engine/b3-ops.js)
    case 'lowest_pep': { let k=ctx.pepTo; if(!k) { const l=B3.F.party.filter(u=>B3.view.u[u.key]&&!B3.view.u[u.key].ko&&B3.view.u[u.key].pep!=null).sort((x,y)=>B3.view.u[x.key].pep-B3.view.u[y.key].pep||x.slot-y.slot); const o=l.filter(u=>u.key!==ctx.src); k=(o.length?o:l).length?(o.length?o:l)[0].key:ctx.src; } return [k]; }   // bbu1: the member the move's Pep beat names; with none, the one with the least Pep shown (the rule's own pick, engine/b3-ops.js lowestPepAlly)
    case 'ally': return others().slice(0,1);
    case 'each_ally': return others();
    case 'family': return b3gAllies(ctx.src).concat([ctx.src]).filter(k=>B3.view.u[k]&&!B3.view.u[k].ko);   // cozyrosie3: everyone on the mover's side, the mover too
    default: return [ctx.src];
  }
}
// Where a `words` sits: 'over:<anchor>' is above it, anything else is the anchor itself.
// rosekf1g (Tom 12-10 23:02): `scale: 'target'` on a pop draws the picture larger on a bigger monster: the share of the first target's height to the mover's, halved, never under 1 or over 2.2.
function b3gTargetScale(ctx,boost) { const k=(b3gKeysOf('target',ctx)||[]).find(x=>b3gIsFoe(x)); const v=k?Math.max(1,Math.min(2.2,b3gH(k)/b3gH(ctx.src)*.5)):1; return boost>1?Math.min(3,1+(v-1)*boost):v; }   // filfix1: `tboost` (1 to 3) on a pop step grows only the extra size a big target earned, so a boss gets a bigger picture and a small monster the same one
function b3gWordsAt(where,ctx) {
  const m=/^over:(.+)$/.exec(where||'screen_center'),out=[];
  for(const p of b3gPts(m?m[1]:where,ctx)) out.push({x:p.x,y:m?(m[1]==='target'||m[1]==='attacker'||m[1]==='carrier'||m[1]==='each_ally'||m[1]==='family'||m[1]==='self'?p.y-b3gH(ctx.src)*(m[1]==='self'||m[1]==='each_ally'||m[1]==='family'?.6:.9):p.y-26):p.y});
  return out;
}
function b3gLane(lane,ctx) { return lane==='floor'?300:lane==='mid'?250:lane==='foes'?(()=>{ const ks=b3gOpponents(ctx.src); return ks.length?ks.reduce((s,k)=>s+(b3gIsFoe(k)?b3gFoeBase(k):b3Spot(k).base),0)/ks.length-30:230; })():250; }

// ---------- sizes and drawing ----------
function b3gSize(key,spec,ctx) {   // {h: share of the mover's standing height} or {sw: share of the screen width}
  const A=B3G.A[key],D=A&&A.D; if(!D&&!b3gPink()) return {w:0,h:0};
  const s=spec||{h:.3}; let h,w; const ar=s.ar>0?s.ar:1;   // movebench10: a pink box (no picture yet) is square; polishloop7c: `ar` (width over height) gives it the planned picture's shape, a baked picture keeps its own
  if(s.sw!=null) { w=s.sw*576; h=D?w*D.h/D.w:w/ar; } else { h=(s.h||.3)*b3gH(ctx.src); w=D?h*D.w/D.h:h*ar; }
  return {w,h};
}
function b3gFrameAt(A,ms) { const D=A.D; if(D.n<2) return 0; const L=D.dur||1; const t=D.loop?ms%L:Math.max(0,Math.min(ms,D.dur-1)); let i=0; while(i<D.n-1&&t>=D.ms[i+1]) i++; return i; }
// Draw one asset centred at x,y at the size, frame by time (ms into its video). o: {blend,alpha,flip,rot,sq}
function b3gDraw1(key,x,y,sz,ms,o) {
  const A=B3G.A[key]; if(!A||!A.atlas.ready||!A.atlas.img) return false;
  A.atlas.used=performance.now();
  const D=A.D,R=D.rects[b3gFrameAt(A,ms)],sx=sz.w/D.w,sy=sz.h/D.h;
  gfx.save(); gfx.translate(x,y); if(o&&o.rot) gfx.rotate(o.rot); if(o&&o.flip) gfx.scale(-1,1);
  if(o&&o.sq) gfx.scale(1,o.sq);
  gfx.globalAlpha=Math.max(0,Math.min(1,o&&o.alpha!=null?o.alpha:1));
  if(o&&o.blend==='add') gfx.globalCompositeOperation='lighter';
  gfx.drawImage(o&&o.tint?b3gTinted(A,o.tint):A.atlas.img,R[0],R[1],R[2],R[3],-sz.w/2+R[4]*sx,-sz.h/2+R[5]*sy,R[2]*sx,R[3]*sy);
  if(B3X.tap) b3xTap(key,sz,false);
  gfx.restore(); return true;
}

// nerdstoss1: does the monster this step is aimed at carry one of the step's `if_target_has` statuses (or, for `unless_target_has`, none of them)?
const b3gScaled=(sz,k)=>k>0&&k!==1?{w:sz.w*k,h:sz.h*k}:sz;   // nerdstoss1: a step may draw its picture at a share of the object's size (the small sparkle is the sugar burst at .5)
function b3gTargetHas(ctx,a) {
  const ids=a.if_target_has||a.unless_target_has,k=(ctx.tgts||[])[0],vu=k&&B3.view&&B3.view.u&&B3.view.u[k],st=(vu&&vu.st)||[];
  const has=Array.isArray(ids)&&ids.some(id=>st.includes(id));
  return a.if_target_has?has:!has;
}
// nerdstoss1: a picture of the stage object recoloured to `hex` (the picture's own light and dark are kept, its colour is replaced): one purple, pink or yellow Nerd from one grey Nerd, a sugar burst tinted per flavour. Cached per atlas and colour.
const B3G_TINT={};
function b3gTinted(A,hex) {
  const k=A.fk+'|'+hex,c=B3G_TINT[k]; if(c&&c.src===A.atlas.img) return c.cv;
  const img=A.atlas.img,cv=document.createElement('canvas'); cv.width=img.width; cv.height=img.height; const x=cv.getContext('2d');
  x.drawImage(img,0,0); x.globalCompositeOperation='color'; x.fillStyle=hex; x.fillRect(0,0,cv.width,cv.height);
  x.globalCompositeOperation='destination-in'; x.drawImage(img,0,0);
  B3G_TINT[k]={src:img,cv}; return cv;
}

// ---------- stage actions ----------
// Each action is run at a moment (b3gDo) with the move's context and pushes what to draw (B3G.ins) or changes the screen (dim, shake, flash).
function b3gDo(a,ctx0,t0) {
  let ctx=ctx0;
  // movefile1: `for_hit: n` (1 to 12) aims a step at the monster the n-th hit lands on (and `prev_target` at the one before it), so a ricochet visits each monster its hit visits.
  if(a.for_hit&&ctx0.hitTgts) { const k=a.for_hit-1,H=ctx0.hitTgts[k]; if(H&&H.length) ctx=Object.assign({},ctx0,{tgts:H,prevTgts:k>0?ctx0.hitTgts[k-1]:null}); }
  // nerdstoss1: `if_target_has: [status ids]` / `unless_target_has: [...]` run a step only when the monster of its hit (`for_hit`) carries one of those statuses, or none of them (Nerds Toss: a bigger gold pop and a louder crackle on a Toasty or Dazzled monster). The status is read from the view as the move starts.
  if((a.if_target_has||a.unless_target_has)&&!b3gTargetHas(ctx,a)) return;
  if(a.if_carrier&&!ctx0.carrier) return;   // candystagea: a step for the one who got the buff runs only when someone did (the rules found no next family member: nobody)
  const R=ctx.R,now=B3P.t;
  const push=o=>{ B3G.ins.push(Object.assign({t0:t0==null?now:t0,key:null},o,a.under===true?{under:true}:null)); };   // polishloop7c: `under: true` draws the thing in the back layer, behind the people (a pan skidding on the grass behind the family standing in front of the mover)
  switch(a.do) {
    case 'sfx': b3Sfx(a.sfx); break;
    // tomanswers1: `bodyclip` puts the move owner's body on one of the move's own videos `after` seconds from now (Suite Door: he settles on the held picture once the doors have taken the hit). `unless_react: true` keeps it off when the same monster turn goes on to a staged answer of his (Million-Miler Status), so he goes straight from the hit into the answer with no settle between.
    case 'bodyclip': { const mid=ctx.el&&ctx.el.def&&ctx.el.def.id,ow=b3gOwnerKey(mid,ctx.src),C=BCLIPS[a.clip]; if(!ow||!C) break;
      if(a.unless_react&&(B3P.curBeats||[]).some(x=>x&&x.t==='react'&&x.src===ow)) break;
      b3After(a.after||0,()=>{ if(!B3.active||!B3.F||!B3.view.u[ow]||B3.view.u[ow].ko||!b3cReady(a.clip)) return; const h=b3gHome(ow); B3P.body[ow]={kind:'cmove',t0:B3P.t,T0:0,jx:h.cx,jy:h.base,C,back:0,dur:Math.min(a.hold||C.dur/1000,C.dur/1000)+.12}; }); break; }
    // sundaestack1: icfinisher1: the show of Ice Cream Fling (camera, step out, sky wash, launch, shadows, scoop pictures that stack, the cone hat, the burst) lives in engine/b3-sundae.js
    case 'hug': if(typeof b3hgDo==='function') b3hgDo(a,ctx,now); break;   // lambyhug1: Lamby Group Hug's three acts (engine/b3-hug.js)
    case 'whoopee': if(typeof b3wpDo==='function') b3wpDo(a,ctx,now); break;   // whoopee1: Mega Whoopee-Cushion Trap's three acts (engine/b3-whoopee.js)
    case 'punch': case 'impact': case 'beat': case 'slow': case 'takeover': case 'paint': b3xDo(a,ctx,now); break;   // polishloop1: the polish kit (end of this file)
    case 'cam': case 'stepout': case 'wash': case 'launch': case 'shadow': case 'scoop': case 'conehat': case 'detonate': if(typeof b3sdDo==='function') b3sdDo(a,ctx,now); break;
    // candystagea: the status beats the move held back (b3PlayMove, env.held) show now: the buff lands on the one who caught the first bar.
    case 'status': { const hb=B3G.held.filter(b=>(b.t==='pull')===(a.pull===true)); B3G.held=B3G.held.filter(b=>!hb.includes(b)); for(const b of hb) { b._sh=true; b3Show(b); } if(hb.length&&typeof b3ViewSync==='function') b3ViewSync(); break; }   // gspkf4: a step with pull:true shows only the turn-bar jump; one without it shows the rest, as before
    // candystagea: the guest (see b3gGuestClips). arrive: she stands in a warm sparkle; play: one of her baked videos (cut and speed like a part's; `face` turns her so a throw goes toward that anchor);
    // sparkle: hides a join between two videos that do not end and start on the same pose; leave: a sparkle and gone. A clip not baked yet (the Workbench and the Lab only) is a pink box of her size.
    case 'guest': {
      const D=((R.guests||{})[a.guest]);
      if(!D) break;
      const sparkle=(x,y,k)=>{ const ob=D.sparkle; if(ob&&R.assets[ob]) push({kind:'pop',asset:ob,name:R.assets[ob].name,x,y,dur:D.sparkle_dur||.5,blend:D.sparkle_blend||'add',grow:!!D.sparkle_grow,fadeOut:D.sparkle_dur?D.sparkle_dur*.45:0,tint:D.tint||null,size:b3gScaled(b3gSize(ob,R.assets[ob].size,ctx),(D.sparkle_scale||3)*(k||1))}); };
      if(a.op==='arrive') {
        const h=b3gHome(ctx.src),sp=b3Sp(b3Unit(B3.F,ctx.src))||{scale:1,pal:{}};
        const H0=(D.rows||132.8)*sp.scale;
        let gx=Math.max(46,Math.min(540,h.cx+(D.dx||0)));
        // sharesiesback (Tom 12-01 18:18: "back a few yards from Rose as long as she's not overlapping an enemy"): she asks for a distance (dx) but never stands over a standing monster: her middle stays a body's width right of the monsters' right edge, and never closer to the mover than the old 38.
        try { let fr=-1e9; for(const k of b3gLiveFoes()) { const bx=b3FoeBox(k); fr=Math.max(fr,bx.x+bx.w*.5); } if(fr>-1e9) gx=Math.min(h.cx-38,Math.max(gx,fr+H0*.3+16)); } catch(e) {}
        const g=B3G.guest={src:ctx.src,key:a.guest,D,x:gx,base:h.base+(D.dy||0),sc:sp.scale,pal:sp.pal,H:H0,t0:now,play:null,flip:false,leaving:null};
        if(D.under) g.t0=now+D.under;   // sharesiessmoke: she shows up as the puff covers her (D.under seconds in)
        sparkle(g.x,g.base-g.H*.45); b3Sfx(a.sfx||'pickup'); break; }
      const g=B3G.guest; if(!g||g.key!==a.guest) break;
      if(a.op==='play') {
        const C0=BCLIPS[a.clip]; let C=null; if(C0) C=b3cSpeed(b3cCut(C0,a.cut||null),a.speed);
        g.play={C,t0:now,name:a.clip,missing:!C0,loop:!!(C0&&C0.kind==='loop')};
        if(a.face) { const p=b3gPts(a.face,ctx)[0]; if(p) g.flip=p.x<g.x-6; }   // her baked throw goes toward the right of the picture; turned, it goes left
      } else if(a.op==='sparkle') sparkle(g.x,g.base-g.H*.45,a.scale);
      else if(a.op==='leave') { sparkle(g.x,g.base-g.H*.45); b3Sfx(a.sfx||'pickup'); g.leaving={t0:now+(D.under||0),dur:D.under?.15:.3}; }
      break; }
    // nerdstoss1: the mover speaks one of their own lines (data/lines.js, kind `kind`), at this moment: a toss shouts its flavour as it lands. Plays the baked clip when there is one and speech synthesis until then.
    case 'say': try { const u=b3Unit(B3.F,ctx.src); if(u&&a.kind&&typeof say==='function') say(a.who||u.id,a.kind); } catch(e) {} break;   // candystagea: `who` names another speaker of data/lines.js (Ms. Cathy)
    // movefile1: a freeze marker. The mover and the monsters of that moment are held on the picture they show for `ms` (the same hold a move's first hit has, engine/b3-vfx.js b3vHold), so each hit of a many-hit move can have its own.
    case 'freeze': try { if(typeof b3vHold==='function'&&ctx.head) b3vHold(Object.assign({},ctx.head,{tgts:ctx.tgts||ctx.head.tgts}),now,{hitStop:Math.max(1,Math.round((a.ms||70)/1000*24))}); } catch(e) {} break;
    // pausehold1: a monster pause. The monsters the move is aimed at are held on the picture they show for `dur` seconds and then let go; nothing else changes. Hold On's PAUSED.
    case 'pause': try { if(typeof b3vPause==='function'){ const ks=(ctx.tgts||(ctx.head&&ctx.head.tgts)||[]).filter(k=>{ const u=b3Unit(B3.F,k); return u&&u.side==='foe'; }); b3vPause(ks,now,a.dur||1,a.id); } } catch(e) {} break;
    // movefile1: a cut-in. A diagonal banner slides across the middle with a close-up picture of the mover (an object of the row) and the move's name; the mover's standing picture keeps breathing under it, so a join of two body clips can hide behind it.
    case 'cutin': { b3Sfx('banner'); if(a.story===true) { const V=b3gVictoryOf(a.asset); if(V) b3cWant(V.cid,B3G_KEEP); }   // capvictory1   // icfbanner1 (Tom: "a cool sound effect for this and all capstone banners")
      const o=R.assets[a.asset]; B3G.cutins.push({t0:now,dur:a.dur||1.6,asset:a.asset,name:(o||{}).name||'cut-in',text:a.text||'',story:a.story===true,color:a.color||'#fff1cb',size:b3gSize(a.asset,(o&&o.size)||{sw:.38},ctx)}); break; }
    case 'shake': B3G.shake={t0:now,dur:a.dur||.3,amp:a.amp||3,axis:a.axis==='y'||a.axis==='x'?a.axis:null,curve:a.curve||null,freq:a.freq>0?a.freq:0}; break;   // polishloop1: `curve` jolt (hard, gone in a third of the time), rumble (swells then dies) or even; `freq` (shakes a second) makes it a steady judder instead of a random one   // icfinisher1: `axis: 'y'` shakes up and down only (a slam from above)
    case 'flash':
      if(a.on==='anchor'&&a.anchor) { try { const P0=b3gPts(a.anchor,ctx)[0]; if(P0) B3G.lflash.push({x:P0.x,y:P0.y,r:Math.max(30,b3gH(ctx.src)*(a.r||.75)),t0:now,dur:a.dur||.1,color:a.color||'#ffffff'}); } catch(e) {} }   // lpspolish1 (Tom 12-11: the white flash fogged the whole battlefield): `on: anchor` is a white flash on one place, an anchor of the move (the mover's chest), `r` its radius as a share of the mover's height, and the rest of the field is untouched
      else if(a.on==='carrier'&&ctx.carrier) B3G.glows.push({key:ctx.carrier,t0:now,dur:a.dur||.3,color:a.color||'#ffffff'});
      else B3P.flash={t0:now,dur:a.dur||.3,color:a.color||'#ffffff',a:.55};
      break;
    case 'dim': { const cur=b3gDimAt(now); B3G.dim={from:cur,to:a.amount||0,t0:now,dur:Math.max(.01,a.in||a.out||.3),solo:a.solo?ctx.src:(B3G.dim.solo||null)}; break; }   // sundaestack1: `solo: true` puts the dim over the other family members too, so the mover stands alone in the light (b3gSoloKey)
    case 'glow': { const ks=a.on==='target'||a.on==='each_target'||a.on==='each_foe'||a.on==='most_hurt'||a.on==='lowest_pep'||a.on==='family'?b3gKeysOf(a.on,ctx):a.on==='self'?[ctx.src]:a.on==='carrier'&&ctx.carrier?[ctx.carrier]:[ctx.src]; for(const k of ks) B3G.glows.push({key:k,t0:now,dur:a.dur||1,color:a.color||'#ffd27a',under:a.under===true,a:a.under===true&&a.alpha>0?a.alpha:null}); break; }   // filfix1: `under: true` draws the glow in the back layer, a soft pool of light on the ground under the member (behind the people, so nobody is washed out); `alpha` (0.05 to 0.55) is its strength   // throwstage1: on 'target' the glow is on whoever the move is for (the one a passed thing lands on)
    // tts (kfttsx4, Tom 12-10 17:26): `sway` is a transform of the mover's own pictures about his feet, never a new picture: kind 'bob' (a gentle breath: `amp` percent of his height, `hz` times a second, for `dur`
    // seconds, eased in and out) or kind 'pitch' (a lean of `deg` degrees toward the monsters, in over `in`, held, out over `out`, ending at `dur`). b3gMemberTf answers b3DrawMember.
    case 'sway': B3G.tfs.push({key:ctx.src,t0:now,dur:a.dur||1,kind:a.kind==='pitch'?'pitch':'bob',amp:(a.amp==null?1.2:a.amp)/100,hz:a.hz||.8,deg:a.deg==null?4.5:a.deg,inn:a.in||.4,out:a.out||.5}); break;
    // bait1 (rosekf11): `ghost` draws the mover see-through from this moment (alpha `a`, 0.1 to 0.9, fading in over `in` seconds): Backup-Lamby Bait & Switch's stealth. It stays while the mover is untargetable (the lamby_hide status), or for `dur` seconds when there is no status (the Workbench).
    case 'ghost': B3G.ghosts[ctx.src]={t0:now,a:a.a==null?.4:a.a,inn:Math.max(.05,a.in==null?.3:a.in),dur:a.dur||3,hard:a.hard===true}; break;   // bas2kf4: `hard: true` ends the see-through at `dur` even while the hiding status is still on (Bait & Switch's leap-out clears at its puff)
    case 'hop': { const ks=a.on==='carrier'&&ctx.carrier?[ctx.carrier]:a.on==='target'||a.on==='each_target'?b3gKeysOf(a.on,ctx):[ctx.src]; for(const k of ks) B3G.hops.push({key:k,t0:now,dur:a.dur||.3,px:a.px||14}); break; }   // sharesiesback2: a family member hops straight up px pixels (Tom's order, 14 px for the one the buff lands on)
    case 'words': {
      if(a.style==='pill') {   // polishloop3a (rule E35, Tom 12-05 16:37: ""not on the list" and any other attribute like that needs to appear in the same pill style as when one is applied to a party member (eg eyes on me)"): the words are the status pill the fight hangs over a head (engine/b3-book.js coPill), on each unit the `where` names
        const who=String(a.where||'over:target').replace(/^over:/,''); if(typeof coPill==='function') for(const k of b3gKeysOf(who,ctx)) if(k) coPill(k,a.text,'debuff',null);
        break; }
      const where=b3gWordsAt(a.where,ctx); const sc=a.size||2;
      if(a.glyphs) { const p=where[0]||{x:288,y:162}; B3G.words.push({glyphs:a.glyphs,x:p.x,y:p.y,sc,color:a.color||'#fff1cb',t0:now,each:a.each||.2,hold:a.hold||.6}); }
      else for(const p of where) B3G.words.push({text:a.text,x:p.x+(a.dx||0),y:p.y+(a.dy||0),sc,color:a.color||'#fff1cb',t0:now,hold:a.hold||1,style:a.style==='story'?'story':null});   // polishloop1: `style: story` is the Capstone banner's storybook lettering with an ink outline, popped in, instead of pixel letters; polishloop6e: dx and dy move the words that many pixels (Konami Code's +30 LIVES sits 40 px lower)
      break; }
    case 'foe': { const ks=a.on==='attacker'&&ctx.attacker?[ctx.attacker]:a.on==='carrier'&&ctx.carrier?[ctx.carrier]:(ctx.tgts||[]).filter(k=>k[0]==='f'); const aim=ctx.attacker&&!ks.length?[ctx.attacker]:ks;
      for(const k of aim) if(B3P.fa[k]) B3P.fa[k].stage=a.react==='squash'&&a.sy?{t0:now,dur:a.dur||.14,kind:'squash',sy:a.sy,sx:a.sx||1,dy:a.dy||0}:a.react==='buzz'?{t0:now,dur:a.dur||.5,kind:'buzz',px:a.px||4,hz:a.hz||26}:{t0:now,dur:a.react==='squash'?.5:.55,kind:a.react||'knock',px:a.px||14}; break; }   // njbfx1: `buzz` is a rapid side to side electric judder (px each way, hz a second, over dur) that settles in its last sixth; a following `knock` is the recoil   // icfinisher1: a squash may name its own shape (sy, sx: how flat and how wide at the hit; dy: pixels down) and springs back over dur
    case 'pop': {
      const pts=a.on==='floor'?[{x:288,y:300}]:b3gPts(a.on,ctx),sz=k=>b3gSize(a.asset,R.assets[a.asset].size,ctx);
      for(const p of pts) push({kind:'pop',asset:a.asset,name:(R.assets[a.asset]||{}).name,x:p.x+(a.dx||0),y:p.y+(a.dy||0)-(a.sit?sz().h*.5+2:0),ghost:a.while_ghost?ctx.src:null,dur:a.hold||.8,blend:a.blend,tint:a.tint||null,size:(k=>{ let z=b3gScaled(sz(),a.scale==='target'?b3gTargetScale(ctx,a.tboost):a.scale); if(a.cap_target>0&&(ctx.tgts||[]).length) { const t0=b3Spot(ctx.tgts[0]),cap=a.cap_target*(t0.base-t0.top); if(z.h>cap) z={w:z.w*cap/z.h,h:cap}; } return z; })(),grow:Array.isArray(a.grow)?a.grow:null,flip:a.flip===true,squish:a.squish===true,squishAt:Array.isArray(a.squishAt)?a.squishAt:null,fadeOut:a.fade>0?a.fade:null,rot:+a.rot||0,flat:a.flat>0?a.flat:0,shade:a.shade===true,top:a.top===true}); break; }   // gracekf2e: `fade` (seconds, 0.05 to 1) is how long the picture fades out at the end of its stay (default 0.12)   // nspfix1: `squish: true` squashes the picture flat on its foot, springs it tall, then settles (a ball landing); cozyrosie3: `grow` [from, to] scales the picture over its whole stay (the lamb spirits of the Group Hug swell to fill the screen)
    case 'place': case 'hover': case 'surround': {   // movebench10: the three lasting actions as timed steps: the object stands in front of, floats over or closes around each one for `hold` seconds
      const asset=a.asset; if(!asset||!R.assets[asset]) break;
      const sz=b3gSize(asset,R.assets[asset].size,ctx);
      for(const k of b3gKeysOf(a.on||'self',ctx)) push({kind:a.do,asset,name:R.assets[asset].name,key:k,dur:a.hold||2,size:sz,pair:!!a.pair,blend:a.blend});
      break; }
    // cozyrosie2: a small heart the game draws (no picture) that floats from one point to another: Lamby Bop's pat sends one to whoever it heals.
    // rosepace1: three effects drawn in code, no pictures (the work order's $0 rule): ribbon (a glowing comet trail that arcs from one point to another: Sneaky Nose Boop's stolen speed), rings (concentric comic sound rings that
    // grow from a point: Supersonic Raspberry's waves) and poof (a puff of dust: Backup Lamby's hiding place).
    // zoneone1 (Zone One Blockade): a prop that rolls along the ground line BEHIND the mover, drawn in the back layer (b3gDrawRolls) so it is never over a person. `rest` is where it stands, like an anchor
    // ([rows left of the middle, rows above the feet], the middle is where the mover stands now, so a mover who ran forward carries it with him); `keys` are its moments, [{t: seconds after this step, x: pixels
    // toward the front (the monsters), y: pixels up, rot: degrees (turning about the foot of the picture), a: alpha, ease: out, in, smooth or lin for the way TO this key}]. The picture's foot is the ground line.
    // studiowire1 (Overhead-Bin Bag Bash): four small additions to the roll step. `front: true` draws it in the front layer, over the people (the bag always stands in front of Tom); a key's `x` may be a share of the
    // slide to the monster ("100%"), measured when the step fires from the thing's front edge at its resting place to the near edge of the step's `to` anchor (`target_near`: where the monster's body ends), so the
    // bag arrives at any monster; keys may carry `sy` and `sx` (a squash about the picture's foot, 1 is as drawn); `pivot: "front"` turns the picture about its bottom front corner instead of its foot (a bag
    // tipping forward). `rot` is degrees, negative toward the front for a family member, as it always was (a mover who faces the other way is mirrored).
    case 'roll': { const asset=a.asset; if(!asset||!R.assets[asset]||!Array.isArray(a.keys)||a.keys.length<2) break;
      const rk=a.as==='carrier'&&ctx.carrier?ctx.carrier:ctx.src;   // tomanswers1: `as: carrier` stands the thing by the one the lasting element belongs to (the DO NOT DISTURB hanger swings on the doors of the one they guard)
      const sz=b3gSize(asset,R.assets[asset].size,ctx); let reach=0;
      if(a.to) { const P=b3gPts(a.to,ctx)[0],h=b3gHomeOf(rk),rs=a.rest||[0,0]; if(P) reach=Math.max(0,((h.cx-rs[0]*h.sc*h.dir-h.dir*sz.w*.5)-P.x)*h.dir); }
      const keys=a.keys.map(k=>{ const m=typeof k.x==='string'?/^(-?[0-9.]+)%$/.exec(k.x):null; return m?Object.assign({},k,{x:reach*parseFloat(m[1])/100}):k; });
      let base=null;
      if(a.on==='target_feet') {   // onefly1 (Tom 12-10, Bao-Bun Squishy Pop: two buns at once): a roll that starts where a thrown thing lands on the monster. Keys may say `y: 'face'` (the height of the target's middle above its floor point, plus an optional `yo`) and `x: 'near'` (the distance from the target's middle to its edge on the family's side, plus an optional `xo`, toward the family), so one picture can go from the hit to the grass in front of any monster
        const P=b3gPts('target',ctx)[0],F=b3gPts('target_feet',ctx)[0],N=b3gPts('target_near',ctx)[0];
        if(P&&F&&N) for(let i=0;i<keys.length;i++) { const k=keys[i]; keys[i]=Object.assign({},k,k.y==='face'?{y:(F.y-P.y)+(k.yo||0)}:null,k.x==='near'?{x:-((N.x-P.x)+(k.xo||0))}:null); }
      }
 if(a.on&&/^each_/.test(a.on)) { for(const P of b3gPts(a.on,ctx)) B3G.rolls.push({asset,name:R.assets[asset].name,key:rk,rest:a.rest||[0,0],keys,t0:now,size:sz,front:a.front==='mover'?'mover':a.front==='top'?'top':a.front===true,pivot:null,base:{cx:P.x,base:P.y},flip:a.flip===true}); break; }   // ovskf4: `on: each_target_near` sends a copy over every target
 if(a.on) { const P=b3gPts(a.on,ctx)[0]; if(P) base={cx:P.x,base:P.y}; } else if(a.home) { const u=b3Unit(B3.F,rk); if(u&&!b3gIsFoe(rk)) { const h0=b3PartyHome0(u); base={cx:h0.cx,base:h0.base}; } }   // milertransfer1: `on` stands the thing at an anchor (where it is when the step starts: the monsters' back edge), `home` at the mover's home spot even while he has stepped out of it
      B3G.rolls.push({asset,name:R.assets[asset].name,key:rk,rest:a.rest||[0,0],keys,t0:now,size:sz,front:a.front==='mover'?'mover':a.front==='top'?'top':a.front===true,pivot:a.pivot==='front'?'front':null,base,flip:a.flip===true}); break; }   // polishloop5: `flip` draws the picture mirrored (a staircase made facing the other way)
    case 'ribbon': push({kind:'ribbon',from:b3gPt(a.from||'target',ctx),to:b3gPt(a.to||'self',ctx),dur:a.dur||.8,arc:a.arc!=null?a.arc:46,color:a.color||'#ffe27a'}); break;
    case 'rings': push({kind:'rings',at:b3gPt(a.on||a.from||'self_front',ctx),dur:a.dur||1,r:a.px||190,n:Math.max(1,Math.min(6,a.n||3)),color:a.color||'#ffb3d9'}); break;
    case 'poof': push({kind:'poof',at:b3gPt(a.on||'self',ctx),dur:a.dur||.7,r:a.px||46,color:a.color||'#eadfc7'}); break;
    case 'heart': { const f=b3gPt(a.from||'self',ctx); for(const t2 of (a.to==='family'?b3gPts('family',ctx):[b3gPt(a.to||'most_hurt',ctx)])) push({kind:'heart',from:f,to:t2,dur:a.dur||.7,arc:a.arc!=null?a.arc:40,color:a.color||'#ff7aa8',size:{h:a.h||14}}); break; }   // to: family sends one to everyone
    case 'fly': case 'drop': case 'cross': {
      const asset=a.asset||(ctx.el&&ctx.el.L.asset); if(!asset||!R.assets[asset]) break;
      if(/^(fam|tgt)(head|feet)?_\d$/.test(a.to||'')&&!b3gPts(a.to,ctx).length) break;   // deedeekf7: no fourth family member, no fourth cup
      const fromP=a.do==='drop'?null:b3gPt(a.from||'self',ctx),toName=a.to||a.onto,toP=b3gPt(toName,ctx);
      const sz=b3gSize(asset,R.assets[asset].size,ctx);
      let from,to;
      if(a.do==='drop') { to=b3gPt(a.onto,ctx); from={x:to.x,y:-60}; }   // cozyrosie3: fly takes `dx`, `dy` (pixels off its end point) and `grow` [from, to]
      else if(a.do==='cross') {
        const y=a.lane?b3gLane(a.lane,ctx):b3gPt(a.from,ctx).y; const f=b3gPt(a.from||'screen_right',ctx),tt=b3gPt(a.stop||a.to||'screen_left',ctx);
        from={x:f.x,y}; to={x:tt.x,y}; }
      else { from=fromP; to=toP; if(toName==='top') to={x:from.x,y:-60}; if(a.dx||a.dy) { to={x:to.x+(a.dx||0),y:to.y+(a.dy||0)}; from={x:from.x+(a.dx||0)*.2,y:from.y}; } if(a.fdx||a.fdy) from={x:fromP.x+(a.fdx||0),y:fromP.y+(a.fdy||0)}; }   // bas2fix2: `fdx`, `fdy` start a fly that many pixels off its start point (a second leg of a flight begins where the first ended)
      if(a.sit&&a.do==='fly') to={x:to.x,y:to.y-sz.h*.5-2};   // bait2: the picture stands on the floor point (its foot, not its middle, rests there): the same spot as a `pop` with `sit`
      const o={kind:a.do,asset,name:(R.assets[asset]||{}).name,from,to,dur:a.dur||.4,arc:a.arc||0,spin:a.spin||0,blend:a.blend,tint:a.tint||null,size:b3gScaled(sz,a.scale),back:a.back||null,skid:a.skid||0,id:a.id,grow:Array.isArray(a.grow)?a.grow:null,flip:a.flip===true,turns:a.turns||0,sizes:Array.isArray(a.sizes)?a.sizes:null,wob:+a.wob||0,rot0:+a.rot0||0,rot1:+a.rot1||0,shade:a.shade===true,top:a.top===true};   // dmbpolish1: a fly may carry `sizes` [[progress, factor],...] (its size over the flight, a share of the object's size, eased between keys), `rot0`/`rot1` (degrees at the start and the end) with `wob` (a flutter of that many degrees that fades out), and `shade` (a soft warm drop shadow so a pale picture reads on the sky)   // bbu1: `turns` (1 to 12) is how many half turns a card flips on its way (width 1 to 0 to 1, mirrored on the far side); polishloop6f: `flip: true` on a fly or pop draws the picture mirrored (Konami's wave curls toward the monsters)
      if(a.back===true) o.back={to:a.from||'self_front'}; else if(a.back&&a.back.to) o.back={to:a.back.to,at:a.back.at};
      if(a.hide&&ctx.el) ctx.el.hideUntil=now+(a.dur||.4)*(o.back?2:1)+.2;
      if(o.back) { o.backTo=b3gPt(o.back.to,ctx);
        if(o.back.at!=null&&ctx.ids) o.hold=Math.max(0,b3gAt(R,ctx.CL,o.back.at,ctx.ids,ctx.O)-(ctx.stepT||0)-o.dur); }   // the thing waits where it landed until the mark (a catch)
      if(a.cap_target>0&&o.sizes&&(ctx.tgts||[]).length) { const z=b3Spot(ctx.tgts[0]),H=z.base-z.top,last=o.sizes[o.sizes.length-1][1]; o.endCap=Math.min(1,a.cap_target*H/Math.max(1,o.size.h*last)); }   // dmbpolish2: at its end the thing is no longer than cap_target of the target's height
      push(o); break; }
    // candystageb: a warm spotlight on the mover (Ice Cream Fling): a soft beam from the top of the screen and a pool of light on the ground, drawn over the dimmed backdrop and under the people. `amount` 0 to .95 is how bright (0 puts it out), `in` / `out` how long it takes.
    case 'spot': { const cur=b3gSpotAt(now); B3G.spot={key:ctx.src,from:cur,to:a.amount||0,t0:now,dur:Math.max(.01,a.in||a.out||.4),rgb:a.rgb||(B3G.spot&&B3G.spot.rgb)||null,wide:a.wide!=null?!!a.wide:!!(B3G.spot&&B3G.spot.wide),radial:a.radial!=null?!!a.radial:!!(B3G.spot&&B3G.spot.radial),cx:a.cx!=null?a.cx:(B3G.spot&&B3G.spot.cx)||330,cy:a.cy!=null?a.cy:(B3G.spot&&B3G.spot.cy)||175,r:a.r!=null?a.r:(B3G.spot&&B3G.spot.r)||205}; break; }   // lambyhug1: `wide: true` spreads the light over the whole family   // sundaestack1: `rgb` is the light's colour as "r,g,b" (the warm yellow when left out)
    // candystageb: rainbow sprinkles that rain down over the whole screen (the cone's hit): `n` of them (default 60) start over `dur` seconds (default 1.4) and each falls for about a second, tumbling.
    // kfttsx4: `embers: true` makes them rise instead of fall, gold, around screen x `cx` (576 wide) with `spread`, starting at screen y `y0` and rising `rise` (Tom 12-10 17:26: rising gold confetti above the cake)
    case 'sprinkles': { const n=Math.min(120,a.n||60),dur=a.dur||1.4; if(a.embers) { const cx=a.cx==null?270:a.cx,sp=a.spread==null?90:a.spread,y0=a.y0==null?190:a.y0,rise=a.rise==null?150:a.rise; for(let i=0;i<n;i++) B3G.spr.push({x:cx+(Math.random()-.5)*2*sp,y0:y0-Math.random()*30,t0:now+Math.random()*dur,fall:1+Math.random()*.7,hue:38+Math.round(Math.random()*16),up:rise*(.6+Math.random()*.6),rot:Math.random()*6.28,vr:(Math.random()-.5)*8,sway:(Math.random()-.5)*40,w:2+Math.random()*2}); break; } for(let i=0;i<n;i++) B3G.spr.push({x:Math.random()*576,y0:-12-Math.random()*30,t0:now+Math.random()*dur,fall:.8+Math.random()*.5,hue:Math.round(Math.random()*360),rot:Math.random()*6.28,vr:(Math.random()-.5)*10,sway:(Math.random()-.5)*50,w:3+Math.random()*3}); break; }
    // candystageb: a move's own music (Ice Cream Fling's truck jingle). `track` is a Music Library track id: it plays like a jingle (the battle track steps aside for its length), `stop: true` puts it out. A track with no mp3 yet plays nothing.
    case 'music': { if(typeof mcMoveMusic!=='function') break; if(a.stop) { mcMoveMusic(null,false); break; } const tr=a.track; if(typeof MC_TRACKS!=='undefined'&&!MC_TRACKS[tr]) break; const go=k=>{ if(mcMoveMusic(tr,true)||k>=8) return; b3After(.25,()=>go(k+1)); }; if(tr) go(0); break; }
    case 'rain': {
      const ks=a.on==='allies'?b3gKeysOf('family',ctx):a.on==='self'?[ctx.src]:b3gOpponents(ctx.src),n=a.n||12,dur=a.dur||2,list=a.assets||[a.asset];   // ttepolish3: `on: self` rains on the mover's own feet (Triple-Threat)   // cozyrosie3: `on: allies` rains on the family (Fort Lamby's pillows)
      const xs=ks.map(k=>b3Spot(k).x),x0=Math.min.apply(null,xs.concat([300]))-60,x1=Math.max.apply(null,xs.concat([200]))+60;
      for(let i=0;i<n;i++) { const k=ks.length?ks[i%ks.length]:null,tx=k?b3Spot(k).x+(Math.random()-.5)*40:x0+(x1-x0)*Math.random(),ty=k?(a.feet?b3Spot(k).base+(Math.random()-.5)*16:b3Spot(k).y+(Math.random()-.5)*30):230,asset=list[i%list.length];   // tte-fall (round 6): `feet: true` lands each rose on the ground line at her feet (b3Spot base), not at body height
        const settle=a.until!=null?now+a.until:null;   // tte-fall (round 6): `until: S` keeps each rose on the floor until S seconds after the step, fading over the last 0.2 s
        if(!R.assets[asset]) continue;
        push({kind:'fall',asset,name:(R.assets[asset]||{}).name,from:a.flank!=null?{x:tx+(i%2?1:-1)*a.flank,y:ty+(a.rise==null?-120:a.rise)}:{x:tx+60,y:-70},to:{x:tx,y:ty},t0:now+(dur*.7)*i/n,dur:dur*.3+.15,blend:a.blend,size:b3gSize(asset,R.assets[asset].size,ctx),burst:!a.nodust,settle}); }   // round4: `flank: N` starts each rose N px to the left or right of its landing spot at `rise` px above the feet (default 120), so it falls past her sides, never over her head   // ttepolish3: `nodust` leaves out the gold burst on each landing
      break; }
    default: break;
  }
}
function b3gSpotAt(t) { const d=B3G.spot; if(!d) return 0; return d.from+(d.to-d.from)*b3gEase((t-d.t0)/d.dur); }
// sundaestack1: the family member a solo dim leaves in the light, or null. While it answers a key, engine/b3-play.js draws the other family members under the dim.
function b3gSoloKey(t) { const d=B3G.dim; return d&&d.solo&&b3gDimAt(t)>.01?d.solo:null; }
// lambyhug3: the guaranteed cleanup of a set piece (what a `finally` is for). The move's own steps fade the dark layer, the spotlight and the camera zoom out; if any of them is still on when the
// move ends (a step cut short, a move that never wrote its fade), all three fade to nothing over .35 s from that moment, so the next turn never starts under a stuck dim or cone.
function b3gCleanup(now,src) {
  try { const d=b3gDimAt(now); if(d>.01||B3G.dim.to>.01) B3G.dim={from:d,to:0,t0:now,dur:.35,solo:null}; } catch(e) {}
  try { const sp=B3G.spot; if(sp) { const k=b3gSpotAt(now); if(k>.01||sp.to>.01) B3G.spot={key:sp.key,from:k,to:0,t0:now,dur:.35,rgb:sp.rgb,wide:sp.wide,radial:sp.radial,cx:sp.cx,cy:sp.cy,r:sp.r}; } } catch(e) {}
  try { if(typeof b3sdZoomAt==='function'&&Math.abs(b3sdZoomAt(now)-1)>.01&&typeof b3sdDo==='function') b3sdDo({do:'cam',zoom:1,in:.35},{src:src||B3SD.cam.key,tgts:[]},now); } catch(e) {}
}
function b3gDimAt(t) { const d=B3G.dim; if(!d.dur) return d.to; return d.from+(d.to-d.from)*b3gEase((t-d.t0)/d.dur); }
function b3gShakeAt(t) { const s=B3G.shake; if(!s) return null; const q=(t-s.t0)/s.dur; if(q>=1) { B3G.shake=null; return null; } if(q<0) return null; const k=s.amp*(s.curve==='jolt'?Math.exp(-5*q):s.curve==='rumble'?Math.sin(Math.PI*q):s.curve==='even'?1:(1-q)); if(s.freq&&!s.wave) { const w=2*Math.PI*s.freq*(t-s.t0); return {x:s.axis==='y'?0:Math.round(Math.sin(w)*k),y:s.axis==='x'?0:Math.round(Math.cos(w*1.31)*k*(s.axis==='y'?1:.6))}; } if(s.wave) return {x:Math.round(Math.sin(q*Math.PI*5)*k),y:0};   // lambyhug1: `wave` swings side to side (a directional shake), settling over dur
  return {x:s.axis==='y'?0:Math.round((Math.random()-.5)*2*k),y:s.axis==='x'?0:Math.round((Math.random()-.5)*2*k)}; }
// icfinisher1: how much of a named squash is left at q (0 to 1 of its time): all of it at the hit, then a spring back with one small overshoot.
const b3gSquashK=q=>{ q=Math.max(0,Math.min(1,q)); return (1-q)*(1-q)*Math.cos(q*4.2); };
// A monster pushed back (knock) or squashed (squash) by the stage: b3DrawFoe adds this to where it stands.
function b3gFoeOffset(key,t) {
  const A=B3P.fa[key],S=A&&A.stage; if(!S) return null;
  const q=(t-S.t0)/S.dur; if(q>=1) { A.stage=null; return null; }
  if(S.kind==='keys'&&typeof b3hgKeysAt==='function') { const k=b3hgKeysAt(S.keys,t-S.t0); return {dx:0,dy:k.dy||0,sq:k.sy,sx:k.sx}; }   // lambyhug1: a shape over time from keys [t, sx, sy], at the feet
  if(S.kind==='squash'&&S.sy) { const k=b3gSquashK(q); return {dx:0,dy:(S.dy||0)*k,sq:1+(S.sy-1)*k,sx:1+((S.sx||1)-1)*k}; }
  if(S.kind==='squash') return {dx:0,dy:0,sq:1-.35*Math.sin(Math.PI*Math.min(1,q))};
  if(S.kind==='buzz') return {dx:S.px*Math.sin(2*Math.PI*S.hz*(t-S.t0))*(q<.84?1:(1-q)/.16),dy:0,sq:1};   // njbfx1
  if(S.kind==='lunge') { const k=Math.sin(Math.PI*Math.min(1,q)); return {dx:S.px*k,dy:-.35*S.px*k,sq:1}; }   // milertransfer1: the monster lurches toward the family and back (they all turn on Tom)
  return {dx:-S.px*Math.sin(Math.PI*Math.min(1,q)*.5+(q>.5?Math.PI*.5*(q-.5)*0:0))*(q<.5?1:2*(1-q)),dy:0,sq:1};
}

// ---------- a row with parts (movefile1) ----------
// A move's body is a list of parts, each ONE action of one video (the spec's body.parts: id, clip, marks, budget, at, plays, start). They play one after another on the mover: a part with at:'home' where the mover stands, a part
// with at:'target' after the run to the monster (the run video, timing.approachSec) and, after the last of them, the run home (timing.returnSec). A part with plays: 2 plays its video twice in a row (one video, two hits). A part
// with `start` waits until that second (the cut-in covers the wait). Every part's marks become named moments of the whole move, `<part id>.<mark>` (the second play's `<part id>.<mark>#2`), so a stage step or a hit can say
// "at whack.hit#2". A part whose clip is not made yet plays as a stand-in as long as its `budget`: the mover stays on the idle video and the marks fall at 24 pictures a second (an {f} mark at that share of the budget).
function b3gStandInFor(p) {
  const sp=p.speed||1,key='part|'+p.id+'|'+p.budget+'|'+sp; if(B3G.stand[key]) return B3G.stand[key];
  const dur=Math.round(p.budget/sp*1000),n=Math.max(2,Math.round(dur/1000*24)),ms=[]; for(let i=0;i<n;i++) ms.push(Math.min(i*1000/24,dur*.95));
  return B3G.stand[key]={id:null,dur,n,ms,standIn:true};
}
// reservecard1: the baked line a lip-sync part follows (data/lipsync.js, key 'tom|Do you take AmEx?'), or null: then the mouth uses the fixed toggle for the part's own `sec`.
const b3gLipLine=sp=>typeof B3LIP!=='undefined'&&sp&&sp.line&&B3LIP[sp.line]||null;
function b3gPlan(R,head,env) {
  const src=head.src,fm=b3gIsFoe(src),home=fm?null:b3gHome(src),TM=Object.assign({},msTiming(head),R.timing||{}),now=B3P.t;   // the assembly's own timing (approachSec, returnSec, gap) wins over the spec's
  const tgA=env.hits.length&&env.hits[0].swing.tgts[0],onFoe=!!tgA&&tgA[0]==='f',marks={},plays=[],fwd=!fm&&!onFoe&&(TM.approach==='run'||TM.approach==='slide')&&typeof TM.forward==='number'&&TM.forward>0?Math.min(120,TM.forward):0;
  let t=0,lastTarget=-1,there=false,CL0=null,plantAt=null,stx=null;
  R.parts.forEach((p,i)=>{ if(p.at==='target') lastTarget=i; });
  // gracefix1 (Tom 12-11: "she should cartwheel to the enemy not walk to it"): a part's dx or dx0 may be a percent string ("60%"): that share of the way from the mover's home to the spot she stands at for a strike on the monster (reachTall and standoff applied), worked out when the move plays, so a big monster and a row of small ones both get the whole trip
  const pctPx=(v,CLp)=>{ if(typeof v!=='string'||!/^-?[0-9.]+%$/.test(v)) return typeof v==='number'?v:null; if(fm||!onFoe) return 0;
    if(stx===null) { const st=b3cStand(src,CLp,tgA); let x=st.x; const rt=TM.reachTall,fb=B3P.foe[tgA]?b3FoeBox(tgA):null; if(rt&&fb&&fb.h>=rt.minH) x=Math.max(0,x-Math.min(60,rt.px||0)); if(typeof TM.standoff==='number') x+=TM.standoff; stx=x; }
    return parseFloat(v)/100*(stx-home.cx); };
  R.parts.forEach((p,i)=>{
    const baked=!!BCLIPS[p.clip];let CLp=baked?(p.lipsync?b3cLip(BCLIPS[p.clip],p.lipsync,b3gLipLine(p.lipsync)):b3cSpeed(p.reverse?b3cRev(b3cCut(BCLIPS[p.clip],p.cut||null)):b3cCut(BCLIPS[p.clip],p.cut||null),p.speed)):b3gStandInFor(p);const dur=CLp.dur/1000,stand=!!CLp.standIn;   // partsflow4: the part's own speed; reservecard1: a part with lipsync is two still pictures that alternate while a line is said (b3cLip)
    if(!CL0) CL0=CLp;
    if(p.start!=null) t=Math.max(t,p.start);
    if(baked&&p.talk&&BCLIPS[p.talk.clip]&&!p.lipsync) CLp=b3cTalk(CLp,b3cSpeed(p.reverse?b3cRev(b3cCut(BCLIPS[p.talk.clip],p.cut||null)):b3cCut(BCLIPS[p.talk.clip],p.cut||null),p.speed),p.talk,b3gLipLine(p.talk),t-(p.talk.at||0));   // kfkc3: the open-mouth copy is cut, reversed and sped like the part's own clip, so a backward hop swaps in the same pictures; studiowire1: the mouth is open on the pictures where the line's mouth timeline is, from the line's start `at`
    const travel=!fm&&!stand&&p.at==='target'&&(onFoe&&TM.approach!=='stay'||fwd>0);   // zoneone1: a move with no monster to run to (a ward on himself) runs fwd px toward the monsters when its timing says `forward`
    for(let pl=1;pl<=p.plays;pl++) {
      const T0=travel&&!there?TM.approachSec:0,back=travel&&i===lastTarget&&pl===p.plays?TM.returnSec:0,pad=stand?0:(typeof p.pad==='number'?p.pad:.12);   // reservecard1: p.pad is the hold on the part's last picture, .12 s unless the move file says less (Reserve Card Flex: 0, so its seven states meet exactly)
      let jx,jy; if(travel&&fwd>0) { jx=home.cx-fwd; jy=home.base; } else if(travel) { const st=b3cStand(src,CLp,tgA); jx=st.x; jy=st.y; const rt=TM.reachTall,fb=B3P.foe[tgA]?b3FoeBox(tgA):null; if(rt&&fb&&fb.h>=rt.minH) jx=Math.max(0,jx-Math.min(60,rt.px||0)); if(typeof TM.standoff==='number') jx+=TM.standoff; }   // bas2fix1: timing.standoff, pixels away from the monsters (plus) or toward them (minus) from where she would stand   // snbpolish1: timing.reachTall {minH, px}: a monster at least minH tall is stood up to px closer, so a fingertip lands on it
      if(travel&&TM.plant===true&&!fwd) { if(plantAt) { jx=plantAt.x; jy=plantAt.y; } else plantAt={x:jx,y:jy}; }   // lpspolish1 (Tom 12-11: the front foot slid about 50 px in the lunge): timing.plant keeps every part at the first part's place, so the feet stay where the run stopped (each picture sits on the part's own standing middle) and a part's own reach no longer moves her
      if(jx===undefined&&!fm) { jx=home.cx; jy=home.base; }   // rosekf10: this stay-in-place branch had been swallowed by the comment above, so a move with timing.approach stay drew its mover at no place (NaN)
      plays.push({at:t,p,CL:CLp,stand,dur,T0,back,pad,jx,jy,travel,dx0:pctPx(p.dx0,CLp),dx1:pctPx(p.dx,CLp)});   // lpspolish1: parts[].dx (px, minus = toward the monsters) is where the mover has moved to by the part's end, dx0 where it starts (the last part's dx; 0): a smooth step across the part
      for(const m in (p.marks||{})) { const ms=b3gMarkMs({body:{marks:p.marks}},CLp,m); if(ms!=null) marks[p.id+'.'+m+(pl>1?'#'+pl:'')]=t+T0+ms/1000; }
      if(travel) there=true;
      t+=T0+dur+pad+back;
    }
  });
  if(plays.length&&typeof TM.blendSec==='number'&&TM.blendSec>0) { const q=plays[plays.length-1]; q.blend=Math.min(.5,TM.blendSec,q.dur+q.pad); }   // bbfix1: timing.blendSec dissolves the last picture of the move into the idle video over its last seconds, so a move that ends in another pose does not snap
  return {marks,total:t+(typeof TM.tailSec==='number'&&TM.tailSec>0?Math.min(.5,TM.tailSec):0),CL:CL0,plays,begin() {   // zoneone1: timing.tailSec is the time on the idle video after the run home (the move's own end, so a move can be exactly its length)
    for(const q of plays) {
      const go=()=>{ if(q.stand) return;
        if(fm) { B3P.fa[src].cl={id:q.p.clip,C:q.CL,t0:B3P.t,dur:q.dur}; return; }
        if(q.travel) B3G.at={key:src,cx:q.jx+(q.dx1||0),base:q.jy};
        B3P.body[src]={kind:'cmove',t0:B3P.t,T0:q.T0,jx:q.jx,jy:q.jy,dx0:q.dx0,dx1:q.dx1,C:q.CL,back:q.back,pad:q.pad,blend:q.blend||0,dur:q.T0+q.dur+q.pad+q.back,slide:TM.approach==='slide'}; };   // polishloop3b (rule E37): approach slide glides there and back on the part's own first and last pictures, no run video
      if(q.at<=.001) go(); else b3After(q.at,go);
    }
  }};
}

// ---------- playing a move's row (b3PlayMove hands over here) ----------
// env: the pieces of b3PlayMove: head, hits, late, reveal, finishNow, cue (arms the move's library effects). Returns true when the row plays the move.
function b3gPlay(R,env) {
  const head=env.head,src=head.src,PL=b3gPartsOf(R)?b3gPlan(R,head,env):null,CL=PL?PL.CL:b3gClipOf(R),standIn=PL?false:!!CL.standIn,fm=b3gIsFoe(src),home=fm?null:b3gHome(src),dur=PL?PL.total:CL.dur/1000,now=B3P.t;
  B3G.pinkRun=b3gAssembling(R);   // movefile1: pictures not made yet are pink boxes, in the Battle Lab as in the Workbench
  const tg0=env.hits.length?env.hits[0].swing.tgts:head.tgts||[];
  B3G.guest=null; B3G.held=(env.held||[]).slice();   // candystagea: status beats the move shows itself
  const ctx={R,CL,src,head,pepTo:env.pepTo||null,tgts:tg0.length?tg0:(head.tgts||[]),hitTgts:env.hits.map(h=>h.swing.tgts||[]),attacker:null,carrier:B3G.held.length&&B3G.held[0].tgt?B3G.held[0].tgt:null,O:0};
  // BODY: the clip plays where the fighter stands, on the clip's own clock.
  // stageapproach1: how he gets there. The spec's `approach` is 'run' (the member crosses to the monster before the video starts and back after it), 'stay' or 'auto'; auto on a staged move stays in place, exactly as every staged move always played. The video's marks, the stage steps and the hit are measured from the video's start, so they all come O seconds later.
  const TMv=msTiming(head),tgA=env.hits.length&&env.hits[0].swing.tgts[0],travel=!PL&&!fm&&!standIn&&TMv.approach==='run'&&!!tgA&&tgA[0]==='f',O=travel?TMv.approachSec:0,back0=travel?TMv.returnSec:0;
  B3G.at=null;
  if(PL) PL.begin();   // movefile1: the parts play one after another (b3gPlan)
  else if(!standIn) { if(fm) B3P.fa[src].cl={id:R.body.clip,C:CL,t0:now,dur};
    else if(travel) { const st=b3cStand(src,CL,tgA); B3G.at={key:src,cx:st.x,base:st.y}; B3P.body[src]={kind:'cmove',t0:now,T0:O,jx:st.x,jy:st.y,C:CL,back:back0,dur:O+dur+.12+back0}; }   // b3cStand and the cmove body are the plain clip's own (engine/b3-play.js)
    else B3P.body[src]={kind:'cmove',t0:now,T0:0,jx:home.cx,jy:home.base,C:CL,back:0,dur:dur+.12}; }   // a stand-in leaves the mover on the idle video; a monster plays it where it stands (movebench14)
  // STAGE: the steps of the row and, for a Capstone, of its set piece, each at its moment.
  const ids=Object.assign({},PL?PL.marks:{}),steps=[].concat(R.steps||[],R.setpiece?R.setpiece.steps:[]);
  const marks=Object.assign({},PL?PL.marks:{}); for(const m in (R.body.marks||{})) marks[m]=(b3gMarkMs(R,CL,m)||0)/1000+O;
  // movebench9: where `at:{hit:true}` lands. A hit named by a mark is that mark; a row that names none (a move whose spec has steps but leaves the contact automatic) hits where its clip does.
  const hitName0=R.hit==='late'?R.late:R.hit; let hit0=null;
  if(hitName0&&marks[hitName0]!=null) hit0=marks[hitName0]; else if(!hitName0&&!R.hitsAt) { try { hit0=b3cLandAt(CL,msTiming(head))+O; } catch(e) { hit0=null; } }
  if(hit0!=null) ids.$hit=hit0;
  let hitT=null,lastEnd=dur+O;
  for(const s of steps) { const T=b3gAt(R,CL,s.at,ids,O); if(s.id) ids[s.id]=T; s._T=T; if(!s.while_ghost&&s.do!=='ghost') lastEnd=Math.max(lastEnd,T+(s.dur||s.hold||0)); }   // bait2: a pop that waits for the see-through to end never holds the move open
  const hitName=R.hit;
  if(hitName&&hitName!=='late') hitT=ids[hitName]!=null?ids[hitName]:(marks[hitName]!=null?marks[hitName]:null);
  for(const s of steps) { if(s.hit===true&&hitT==null) hitT=s._T+(s.dur||0); if(s.hit==='first'&&hitT==null) hitT=s._T+(s.dur||2)*.35; }
  // A step that carries the hit refines a hit named by its id: a thing that lands (hit:true) hits at its end; a rain (hit:'first') when the first thing lands.
  for(const s of steps) if(s.id&&s.id===hitName&&hitT!=null) { if(s.hit===true) hitT=s._T+(s.dur||0); else if(s.hit==='first') hitT=s._T+(s.dur||2)*.3+.15; }
  const lateT=!hitName&&hit0!=null?hit0:b3gAt(R,CL,(hitName==='late'?R.late:hitName)||0,ids,O);
  if(hitT==null) hitT=lateT;
  // movefile1: timing.hits names the moment of each hit (a part's mark, a step and some seconds after it, or seconds), so hits need not be evenly spaced; the first is the move's hit.
  const hitsAt=R.hitsAt&&env.hits.length?R.hitsAt.map(a=>b3gAt(R,CL,a,ids,O)):null;
  if(hitsAt) hitT=hitsAt[0];
  const gp=(R.timing&&R.timing.gap)||msTiming(head).gap,hitMoment=k=>hitsAt?(k<hitsAt.length?hitsAt[k]:hitsAt[hitsAt.length-1]+(k-hitsAt.length+1)*gp):hitT+k*gp;
  const run=B3G.run={id:head.id,t0:now,hitAt:env.hits.length?hitT:lateT,hitReal:null,marks,ids:Object.assign({},ids),setpiece:!!R.setpiece,budget:R.budget,end:null,len:null,noVideo:standIn&&!R.nobody,clipSec:dur,lift:R.timing&&R.timing.lift===true?src:null,wrap:R.timing&&typeof R.timing.wrap==='number'?Math.max(0,R.timing.wrap):null};   // lambyhug1: timing.wrap is the wait after the move before the next turn (.6 s when left out)
  ctx.ids=ids; ctx.O=O;
  if(env.cue&&!PL) env.cue(env.hits.length?hitT:lateT);   // movefile1: a move of parts has its freezes, shakes and effects as steps   // vfxfight1: the move's library effects play from the hit's moment (engine/b3-vfx.js)
  b3xBegin(steps,run);   // polishloop1: the painted effects of the move are asked for now; the run notes how long its holds and slow motion add
  for(const s of steps) { b3After(s._T,()=>{ ctx.stepT=s._T; b3gDo(s,ctx); }); }
  // THE HIT (or, for a move with no hit, its effects) shows at its moment.
  const reveal=env.reveal,mark=()=>{ if(run.hitReal==null) run.hitReal=B3P.t-run.t0; };
  const gap=msTiming(head).gap;   // movebench4: the time between hits of a many-hit move is the spec's `gap`
  const stg=R.timing&&R.timing.stagger>0?Math.min(.5,R.timing.stagger):0;   // lambyhug1: timing.stagger shows the hit on each monster that many seconds after the one before
  const pls=R.timing&&Array.isArray(R.timing.pills)&&R.timing.pills.length===2?R.timing.pills:null;   // whoopee1: timing.pills [after, each] shows the status pills of a hit after the damage, one at a time
  if(env.hits.length) env.hits.forEach((h,k)=>b3After(hitMoment(k),()=>{ mark(); run.hitK=k; run.look=R.timing||null; try { if(pls) b3gPills(h,pls); if(stg) b3gStagger(h,stg); reveal(); } finally { run.look=null; } }));   // sundaestack1: b3gHitLook reads which hit is showing
  else b3After(lateT,()=>{ mark(); for(const b of env.late) b3Show(b); });
  const SE=R.timing&&typeof R.timing.settle==='number'?Math.max(0,Math.min(.15,R.timing.settle)):null;   // zoneone1: timing.settle is the time kept after the move's own end before it hands over (.1 and .15 when left out); a move that is exactly its length (Zone One Blockade, 5.00 s) says 0
  const end=Math.max(O+dur+(SE==null?.1:SE),lastEnd+(SE==null?.15:SE),(env.hits.length?hitMoment(env.hits.length-1):lateT)+.3,R.setpiece?R.setpiece.dur:0);
  run.len=end;
  b3After(end,()=>{ run.end=B3P.t-run.t0; run.extra=B3X.extra-(run.x0||0); b3xEnd(); b3gCleanup(B3P.t,src); if(typeof b3sdEnd==='function') b3sdEnd(); if(typeof b3hgEnd==='function') b3hgEnd(); if(typeof b3wpEnd==='function') b3wpEnd(); B3G.dim.solo=null; b3gLetGo(R); B3G.at=null; B3G.pinkRun=false; B3G.guest=null; for(const b of B3G.held.splice(0)) b3Show(b); try { if(steps.some(s=>s.do==='music')&&typeof mcMoveMusic==='function') mcMoveMusic(null,false); } catch(e) {} env.finishNow(); });
  return true;
}

// whoopee1: take the status beats (a new status, a lost stance, cracked Composure pips) out of one hit and show them `after` seconds later, `each` seconds apart
// (squeezed so the last one shows within 0.8 s), so the damage lands at once and the pills never sit on each other.
function b3gPills(h,P) {
  const later=h.beats.filter(b=>b.tgt&&b.tgt[0]==='f'&&(b.t==='status'||b.t==='statusEnd'||b.t==='pips')); if(!later.length) return;
  h.beats=h.beats.filter(b=>!later.includes(b));
  const after=Math.max(0,Math.min(1,+P[0]||0)),each=Math.min(Math.max(.05,+P[1]||.22),.8/Math.max(1,later.length));
  later.forEach((b,i)=>b3After(after+i*each,()=>{ if(B3.active) { b3Show(b); try { if(typeof b3RenderCards==='function') b3RenderCards(); } catch(e) {} } }));
}
// lambyhug1: split one hit's beats by monster; the first monster's show with the hit, each next one `st` seconds after the one before.
function b3gStagger(h,st) {
  const order=[]; for(const b of h.beats) if(b.tgt&&b.tgt[0]==='f'&&!order.includes(b.tgt)) order.push(b.tgt);
  if(order.length<2) return;
  const later=h.beats.filter(b=>b.tgt&&order.indexOf(b.tgt)>0); h.beats=h.beats.filter(b=>!later.includes(b));
  order.slice(1).forEach((tg,i)=>b3After(st*(i+1),()=>{ for(const b of later.filter(x=>x.tgt===tg)) b3Show(b); }));
}
// sundaestack1: how the hit that is showing right now should look, or null for the usual look. A move of parts may say in its timing: `spark: false` (no orange damage burst, no small burst, no white flash
// of the monster: the move draws its own splat) and `popScale: [first, last]` (the damage number of each hit grows from the first size to the last over the move's hits).
function b3gHitLook() {
  const run=B3G.run,L=run&&run.look; if(!L||(L.spark!==false&&!L.popScale)) return null;
  const n=Math.max(2,Array.isArray(L.hits)?L.hits.length:2),k=Math.min(n-1,run.hitK||0),ps=Array.isArray(L.popScale)?L.popScale:[1,1];   // icfinisher1: two numbers are the first and the last size; one number per hit is that hit's size
  return {spark:L.spark!==false,scale:ps.length===n?ps[k]:ps.length===2?ps[0]+(ps[1]-ps[0])*k/(n-1):1,k,n};
}

// ---------- lasting elements: tied to the view's statuses ----------
// An element exists exactly while a unit's status (vu.st) names it. The status beat's show gives it its entrance; a statusEnd gives it its exit; a react or an
// intercept beat sets off its `then`. Reconciled every frame, so a fight that starts with the status on shows it too.
function b3gLastingDefs() { const out=[]; for(const sid of msStagedIds()) { const R=msStageRow(sid),id=sid.slice(5); if(R&&R.lasting&&b3gDefined(R)) for(const L of R.lasting) out.push({id,R,L}); } return out; }
// polishloop3b (rule E48): a Fork renames the status a move puts on (engine/b3-fork.js b3FkVariant: '<id>_f<tag>', and an Overpep row's '<id>_o'), so a lasting thing that waits for
// zone_one also stands for zone_one_fa (the Gate Agent fork Tom has in the reel). Before this the bags of Baggage Blockade never drew with a Fork chosen.
const b3gIsStatus=(sid,base)=>sid===base||(typeof sid==='string'&&!!base&&sid.startsWith(base)&&/^(_o)?(_f[a-z])?$/.test(sid.slice(base.length)));
function b3gCarriers(def) {
  const F=B3.F,V=B3.view,out=[];
  for(const u of F.units) { const vu=V.u[u.key]; if(vu&&!vu.ko&&vu.st.some(x=>b3gIsStatus(x,def.L.while))) out.push(u.key); }
  return out;
}
function b3gReconcile(t) {
  if(!B3.active||!B3.F||!B3.view) { B3G.els.length=0; return; }
  try { b3gWarmOns(); } catch(e) {}   // tomanswers1
  const defs=b3gLastingDefs(),want=[];
  for(const def of defs) for(const key of b3gCarriers(def)) want.push({def,key});
  for(const e of B3G.els) b3gWarmDef(e.def);
  for(const w of want) { let e=B3G.els.find(x=>x.def.id===w.def.id&&x.def.L.while===w.def.L.while&&x.def.L.asset===w.def.L.asset&&String(x.def.L.offset)===String(w.def.L.offset)&&x.key===w.key&&!x.leaving);   // polishloop3d: two doors of one picture are told apart by where they stand   // zonewall1: several things of one ward (a wall of bags) are told apart by their picture
    if(!e) { b3gWarmDef(w.def); e={def:w.def,L:w.def.L,key:w.key,t0:t,leaving:null,hideUntil:0}; B3G.els.push(e); } }
  for(const e of B3G.els) if(!e.leaving&&!want.some(w=>w.def.id===e.def.id&&w.def.L.while===e.L.while&&w.def.L.asset===e.L.asset&&String(w.def.L.offset)===String(e.L.offset)&&w.key===e.key)) e.leaving={t0:t,dur:(e.L.exit&&e.L.exit.dur)||.35};
  B3G.els=B3G.els.filter(e=>!e.leaving||t-e.leaving.t0<e.leaving.dur+.05);
}
function b3gWarmDef(def) { for(const k of b3gAssetsOf(def.R)) if(B3G.A[k]) B3C.need.set('stage_'+B3G.A[k].fk,performance.now()+B3G_KEEP); const A=msAnswer('move:'+def.id); if(A&&A.clip) b3cWant(A.clip,B3G_KEEP); }
// A react or intercept beat shown: any element whose `then` waits for it answers.
function b3gBeat(b) {
  if(!B3.active) return;
  const kind=b.t,answered=new Set(); let quiet=false;
  for(const e of B3G.els) {
    const T=e.L.then; if(e.leaving||!T||T.beat!==kind) continue;
    // react: the status named by the beat (b.id) and a holder that is one of its two units (the ward's owner, or the monster carrying a shell).
    // intercept: the family member the hit was aimed at (b.tgt) holds the status.
    if(kind==='react'?(!b3gIsStatus(b.id,e.L.while)||(e.key!==b.src&&e.key!==b.tgt)):e.key!==b.tgt) continue;
    const R=e.def.R,ctx={R,CL:b3gClipOf(R),src:b.src,tgts:[b.tgt],attacker:kind==='react'?b.tgt:null,carrier:e.key,el:e};
    if(T.do) b3gDo(Object.assign({},T,{hide:true,asset:T.asset||e.L.asset}),ctx);   // movebench11: a then with no `do` plays only its `also` steps and the move's answer
    for(const a of T.also||[]) { if(a.after>0) b3After(Math.min(2,a.after),()=>b3gDo(a,ctx)); else b3gDo(a,ctx); }   // polishloop4: an `also` step may wait `after` seconds (the thump when the thrown bag lands, not when it leaves)
    if(T.spark===false) { quiet=true; B3G.quietHit=B3P.t+1.5; }   // polishloop4 (rule E36): the answer draws its own painted thump: no code ball, no square burst, no white flash on the hit that follows
    e.thenAt=B3P.t; answered.add(e.def.id); b3gAnswer(e.def.id,b,kind==='react'?b.tgt:null); }
  // the answer of a move whose status this react beat names, when it has no lasting thing of its own that answered
  if(kind==='react'&&b.id) for(const mid of b3gAnswerIds(b.id)) if(!answered.has(mid)) { answered.add(mid); b3gAnswer(mid,b,b.tgt); }
  return quiet;
}
const b3gQuietHit=()=>!!(B3G.quietHit&&B3P.t<B3G.quietHit);   // polishloop4: a staged answer with `spark: false` is drawing its own hit
// ---------- movebench11: the answer of a move (spec `answer`: a counter video and the effects that play with it) ----------
// The family member who made the move: the unit whose id is the owner of the move's Vibe, else the holder named by the beat.
function b3gOwnerKey(mid,fallback) {
  try { const S=B3_SKILLS[mid],V=S&&B3_VIBES[S.vibe],o=V&&V.owner,u=o&&B3.F.party.find(x=>x.id===o); return u?u.key:fallback; } catch(err) { return fallback; }
}
// The moves with an answer that put the status `sid` on someone (its skill row has a status or taunt effect with that id).
function b3gAnswerIds(sid) {
  const out=[]; for(const id in MS.by) { if(id.slice(0,5)!=='move:'||!msAnswer(id)) continue;
    const S=B3_SKILLS[id.slice(5)]; if(S&&(S.effects||[]).some(x=>x&&x.id===sid&&(x.op==='status'||x.op==='taunt'))) out.push(id.slice(5)); }
  return out;
}
function b3gAnswer(mid,b,attacker) {
  const A=msAnswer('move:'+mid); if(!A||!B3.active||!B3.F) return;
  const owner=b3gOwnerKey(mid,b.src); if(!owner||!B3.view.u[owner]||B3.view.u[owner].ko) return;
  // polishloop5: an answer with `lipsync` shows its two stills (mouth closed and open) on the line, like a part with lipsync
  if(A.clip) { const C0=BCLIPS[A.clip],CL=C0&&A.lipsync?b3cLip(C0,A.lipsync,b3gLipLine(A.lipsync)):C0; if(CL&&b3cReady(A.clip)) { const home=b3gHome(owner); B3P.body[owner]={kind:'cmove',t0:B3P.t,T0:0,jx:home.cx,jy:home.base,C:CL,back:0,blend:.2,dur:CL.dur/1000+.12}; } }   // a counter video that is not baked plays nothing
  let aim=attacker; if(!aim||!b3Unit(B3.F,aim)||b3Unit(B3.F,aim).side!=='foe') { const f=B3.F.foes.find(q=>B3P.foe[q.key]&&!(B3.view.u[q.key]&&B3.view.u[q.key].ko)); aim=f?f.key:null; }
  if(aim&&A.effects.length&&typeof b3vArmAnswer==='function') b3vArmAnswer(mid,A.effects,owner,aim);
}

// ---------- tomanswers1: the moments a move's effects set off on their own ----------
// A counter, a Quirk's answer, a splash and a shield's shards used to play the engine's stand-ins (the old give video, a code ball, an ANSWER pill). They are staged from the move's file now: `assembly.on['<kind>:<id>']`
// (docs/MOVE_FILES.md "assembly.on"). b3OnKey names the key a beat looks up. A react beat plays as a move of its own inside the monster's turn (b3AnswerPlay, engine/b3-play.js); a passive or a via-splash beat plays only
// the steps (b3gOverlay) beside what the fight is already showing, and holds the hit that follows until the row's first `timing.hits` moment, so a thing that flies lands before the number.
const b3OnBase=id=>String(id).replace(/(_o)?(_f[a-z])?$/,'');   // a Fork or an Overdrive renames a status (winged_shell_fa): the staged row is the base one's
function b3OnKey(b) {
  if(!b) return null;
  if(b.t==='react') { const k=b.id||b.pid; return k?'react:'+b3OnBase(k):null; }
  if(b.t==='passive') return b.id?'passive:'+b3OnBase(b.id):null;
  if(b.t==='hit'&&b.via) return 'via:'+b3OnBase(b.via);
  return null;
}
// Seconds after now when the hit that goes with an overlay should show: 0 for a row with no timing.hits. The steps run on their own clock beside the fight (no B3G.run, no body).
function b3gOverlay(R,info) {
  const steps=[].concat(R.steps||[]),ids={},tg=info.tgts||[],head={t:'act',src:info.src,id:'on_overlay',name:'',flavor:['clobber'],shape:'strike',hits:[],tgts:tg};
  const ctx={R,CL:null,src:info.src,head,tgts:tg,hitTgts:[tg],attacker:null,carrier:null,O:0,ids};
  b3gWarm(R); try { b3xBegin(steps,{}); } catch(e) {}
  for(const st of steps) { const T=b3gAt(R,null,st.at,ids,0); if(st.id) ids[st.id]=T; st._T=T; }
  for(const st of steps) b3After(st._T,()=>{ if(B3.active&&B3.F) { ctx.stepT=st._T; b3gDo(st,ctx); } });
  return R.hitsAt&&R.hitsAt.length?Math.max(0,b3gAt(R,null,R.hitsAt[0],ids,0)):0;
}
// Which `on` keys the fight can set off right now, so their clips and pictures are loaded before the moment comes (a phone holds about 16 clip pictures, so only the rows that can play are asked for).
function b3gWarmOns() {
  if(!B3.active||!B3.F||!B3.view||typeof MS==='undefined') return;
  const nowMs=performance.now(); if(B3G.onWarmAt&&nowMs-B3G.onWarmAt<600) return; B3G.onWarmAt=nowMs;
  const V=B3.view,units=B3.F.units; let shield=false;
  for(const u of units) if(V.u[u.key]&&!V.u[u.key].ko&&(V.u[u.key].sh>0||(u.shields&&u.shields.length))) shield=true;
  for(const id in MS.by) { const O=MS.by[id]&&MS.by[id].assembly&&MS.by[id].assembly.on; if(!O||id.slice(0,5)!=='move:') continue;
    for(const key in O) { const kind=key.slice(0,key.indexOf(':')),name=key.slice(key.indexOf(':')+1); let want=false;
      for(const u of units) { if(u.ko) continue; const vu=V.u[u.key];
        if((kind==='react'||kind==='via')&&vu&&vu.st.some(x=>b3gIsStatus(x,name))) want=true;
        if((u.passives||[]).some(P=>P.pid===name)&&(kind==='passive'?shield:kind==='react'||kind==='via')) want=true; }
      if(want) { const r=msOnRow(key); if(r) b3gWarm(r.R); } } }
}
// ---------- drawing ----------
// candystageb: the spotlight (step `spot`): a soft beam from the top and a pool on the floor under the mover, added to the dimmed backdrop (it is drawn before the people, so she stands in it).
function b3gDrawSpot(t) {
  const d=B3G.spot; if(!d) return; const k=b3gSpotAt(t);
  if(k<.01) { if(d.to<.01&&t-d.t0>=d.dur) B3G.spot=null; return; }
  if(d.radial) { const C0=/^\d+,\d+,\d+$/.test(d.rgb||'')?d.rgb:'255,226,150'; gfx.save(); gfx.globalCompositeOperation='lighter'; gfx.translate(d.cx,d.cy); gfx.scale(1,.72); const r=gfx.createRadialGradient(0,0,6,0,0,d.r);   // kfttsx4: a radial pool of light that is 0 well inside the screen edges: no box, no cone, no straight edge
    r.addColorStop(0,'rgba('+C0+','+(.26*k)+')'); r.addColorStop(.45,'rgba('+C0+','+(.14*k)+')'); r.addColorStop(.8,'rgba('+C0+','+(.03*k)+')'); r.addColorStop(1,'rgba('+C0+',0)'); gfx.fillStyle=r; gfx.beginPath(); gfx.arc(0,0,d.r,0,Math.PI*2); gfx.fill(); gfx.restore(); return; }
  const sp=b3Spot(d.key); if(!sp) return; let x=sp.x,base=sp.base,hw=64; const C=/^\d+,\d+,\d+$/.test(d.rgb||'')?d.rgb:'255,236,170';
  if(d.wide) { let a=x,b=x; try { for(const k of b3gKeysOf('family',{src:d.key})) { const s=b3Spot(k); a=Math.min(a,s.x); b=Math.max(b,s.x); base=Math.max(base,s.base); } } catch(e) {} x=(a+b)/2; hw=(b-a)/2+56; }
  gfx.save(); gfx.globalCompositeOperation='lighter';
  // rosepace1: soft edges. The cone is six nested cones, each a sixth of the strength, widest first, so the light falls off across the edge instead of ending on a straight line.
  const g=gfx.createLinearGradient(0,0,0,base); g.addColorStop(0,'rgba('+C+',0)'); g.addColorStop(1,'rgba('+C+','+(.32*k/6)+')'); gfx.fillStyle=g;
  for(let i=0;i<6;i++) { const w=hw*(1.3-i*.13); gfx.beginPath(); gfx.moveTo(x-w*.22,0); gfx.lineTo(x+w*.22,0); gfx.lineTo(x+w,base+4); gfx.lineTo(x-w,base+4); gfx.closePath(); gfx.fill(); }
  gfx.translate(x,base); gfx.scale(hw/64,.28); const r=gfx.createRadialGradient(0,0,4,0,0,80); r.addColorStop(0,'rgba('+C+','+(.6*k)+')'); r.addColorStop(1,'rgba('+C+',0)'); gfx.fillStyle=r; gfx.beginPath(); gfx.arc(0,0,80,0,Math.PI*2); gfx.fill();
  gfx.restore();
}
// candystageb: the sprinkles of step `sprinkles`: small rainbow bars that fall and tumble across the whole screen, fading in the last tenth of their fall.
function b3gDrawSprinkles(t) {
  if(!B3G.spr.length) return;
  const keep=[]; for(const p of B3G.spr) {
    const e=t-p.t0; if(e<0) { keep.push(p); continue; } if(e>p.fall) continue;
    const q=e/p.fall,x=p.x+Math.sin(q*5+p.rot)*p.sway*.3,y=p.up?p.y0-p.up*(1-(1-q)*(1-q)):p.y0+(340-p.y0)*q*q;
    gfx.save(); gfx.translate(x,y); gfx.rotate(p.rot+p.vr*e); gfx.globalAlpha=q>.9?Math.max(0,(1-q)/.1):1; gfx.fillStyle='hsl('+p.hue+',90%,'+(p.up?'64%':'60%')+')'; gfx.fillRect(-p.w,-1.2,p.w*2,2.4); gfx.restore(); keep.push(p); }
  B3G.spr=keep;
}
function b3gDrawDim(t) { const d=b3gDimAt(t); if(d>.001) { gfx.globalAlpha=Math.min(.95,d); rect(0,0,576,324,'#02030a'); gfx.globalAlpha=1; } }
function b3gPosOf(i,q) {   // position of a flying instance at q (0 to 1) with the arc
  let x=i.from.x+(i.to.x-i.from.x)*q,y=i.from.y+(i.to.y-i.from.y)*q;
  if(i.arc) y-=Math.sin(Math.PI*q)*i.arc; return {x,y};
}
// movebench10: the pink dashed box of an object with no picture yet (workbench preview only). It is the object's size, moves along the object's real path at the real moments, and says what it is and that it is not final.
function b3gDrawPink(i,x,y,rot,sq,alpha) {
  const w=Math.max(14,i.size.w),h=Math.max(14,i.size.h); B3G.pink=true;
  gfx.save(); gfx.translate(x,y); if(rot) gfx.rotate(rot); if(sq!==1) gfx.scale(1,sq); gfx.globalAlpha=Math.max(0,Math.min(1,alpha));
  gfx.fillStyle='rgba(255,91,210,.22)'; gfx.fillRect(-w/2,-h/2,w,h); gfx.strokeStyle='#ff5bd2'; gfx.lineWidth=2; gfx.setLineDash([6,4]); gfx.strokeRect(-w/2,-h/2,w,h); gfx.setLineDash([]);
  gfx.rotate(-(rot||0)); gfx.fillStyle='#ff5bd2'; gfx.font='700 9px sans-serif'; gfx.textAlign='center'; gfx.textBaseline='middle';
  gfx.fillText(String(i.name||'object').slice(0,18),0,h>26?-5:0); if(h>26) gfx.fillText('NOT FINAL',0,9);
  if(B3X.tap) { b3xTap(String(i.name||i.asset||'object'),{w,h},true); }
  gfx.restore();
}
// movebench10: a placed, floating or surrounding object (a step, not a lasting thing): slides or drops in over .3 s, stays for `dur`, fades out over the last .25 s.
function b3gDrawHeld(i,t,e) {
  const s=b3Spot(i.key); if(!s) return;
  const inq=b3gEase(Math.min(1,e/.3)),out=i.dur-e<.25?Math.max(0,(i.dur-e)/.25):1,al=Math.min(inq*1.3,1)*out;
  const draw=(x,y,flip)=>{ if(!b3gDraw1(i.asset,x,y,i.size,e*1000,{alpha:al,flip,blend:i.blend})&&b3gPink()&&!B3G.A[i.asset]) b3gDrawPink(i,x,y,0,1,al); };
  const dir=b3gDir(i.key);   // movebench14: in front of a monster is to its right
  if(i.kind==='place') draw(s.x-(38-(1-inq)*40)*dir,s.base-i.size.h*.5-2,false);
  else if(i.kind==='surround') for(const side of i.pair?[-1,1]:[0]) draw(s.x+side*(26+(1-inq)*40),s.base-i.size.h*.5,side>0);
  else draw(s.x,s.top-i.size.h*.55+Math.sin(t*1.2*Math.PI*2)*4-(1-inq)*70,false);
}
function b3gDrawIns(t,under,topPass) {   // polishloop7c: the back pass (under true) draws only the `under` things and keeps the list; the front pass draws the rest and clears the finished ones
  const keep=[];
  for(const i of B3G.ins) {
    if(!!i.under!==!!under) { keep.push(i); continue; }
    if(!!i.top!==!!topPass) { keep.push(i); continue; }   // dmbpolish2: a thing with `top` is drawn in a last pass over every glow, flash and burst of the stage row
    const e=t-i.t0; if(e<0) { keep.push(i); continue; }
    let x,y,alpha=1,rot=0,sq=1,flip=false,drawSz=null;
    if(i.ghost) { if(B3G.ghosts[i.ghost]) i.seen=true; else if(i.seen) i.dur=Math.min(i.dur,e+(i.fadeOut||.12)); }   // bait2: `while_ghost` keeps a pop on screen until the mover's see-through ends (Backup Lamby sits where she landed while Rose hides)
    const total=i.settle!=null?Math.max(i.dur,i.settle-i.t0):i.back?i.dur*2+(i.hold||0):i.dur;   // tte-fall (round 6): a settled rose stays until its settle time
    if(e>total+(i.kind==='pop'?0:.05)) { if(i.kind==='fall'&&i.burst&&!i.burstDone) { i.burstDone=true; B3P.fx.push({kind:'burst',x:i.to.x,y:i.to.y,color:'#ffd27a',t0:t,dur:.35}); } continue; }
    if(i.kind==='ribbon') { const q=Math.min(1,e/i.dur),pt=u=>{ const z=b3gEase(Math.max(0,Math.min(1,u))); return {x:i.from.x+(i.to.x-i.from.x)*z,y:i.from.y+(i.to.y-i.from.y)*z-Math.sin(Math.PI*z)*i.arc}; },al=e>i.dur-.15?Math.max(0,(i.dur-e)/.15):1;
      gfx.save(); gfx.globalAlpha=al; gfx.lineCap='round'; for(let k=0;k<14;k++) { const a0=pt(q-k*.03),a1=pt(q-(k+1)*.03),w=Math.max(1,6-k*.4); gfx.strokeStyle='rgba(60,34,15,'+(.9-k*.05)+')'; gfx.lineWidth=w+2.4; gfx.beginPath(); gfx.moveTo(a0.x,a0.y); gfx.lineTo(a1.x,a1.y); gfx.stroke(); gfx.strokeStyle=i.color; gfx.globalAlpha=al*(1-k/15); gfx.lineWidth=w; gfx.beginPath(); gfx.moveTo(a0.x,a0.y); gfx.lineTo(a1.x,a1.y); gfx.stroke(); }
      const h=pt(q); gfx.globalAlpha=al; gfx.fillStyle='#fffbe0'; gfx.strokeStyle=i.color; gfx.lineWidth=2; gfx.beginPath(); gfx.arc(h.x,h.y,5,0,Math.PI*2); gfx.fill(); gfx.stroke(); gfx.restore(); keep.push(i); continue; }
    if(i.kind==='rings') { gfx.save(); for(let k=0;k<i.n;k++) { const q=(e-k*.13)/i.dur; if(q<=0||q>=1) continue; const r=8+(i.r-8)*Math.sqrt(q); gfx.globalAlpha=Math.min(1,(1-q)*1.4); gfx.lineWidth=5; gfx.strokeStyle='#3c220f'; gfx.beginPath(); gfx.ellipse(i.at.x,i.at.y,r,r*.62,0,-1.25,1.25); gfx.stroke(); gfx.beginPath(); gfx.ellipse(i.at.x,i.at.y,r,r*.62,0,Math.PI-1.25,Math.PI+1.25); gfx.stroke(); gfx.lineWidth=2.6; gfx.strokeStyle=i.color; gfx.beginPath(); gfx.ellipse(i.at.x,i.at.y,r,r*.62,0,-1.25,1.25); gfx.stroke(); gfx.beginPath(); gfx.ellipse(i.at.x,i.at.y,r,r*.62,0,Math.PI-1.25,Math.PI+1.25); gfx.stroke(); } gfx.restore(); keep.push(i); continue; }
    if(i.kind==='poof') { const q=Math.min(1,e/i.dur); gfx.save(); for(let k=0;k<7;k++) { const ang=k*Math.PI*2/7+.4,d=i.r*(.25+.75*Math.sqrt(q))*(k%2?1:.7),rr=i.r*(.28+.34*q)*(k%3?1:1.2); gfx.globalAlpha=Math.max(0,(1-q)*.85); gfx.fillStyle=k%2?i.color:'#fffaf0'; gfx.strokeStyle='rgba(90,70,45,.5)'; gfx.lineWidth=1.5; gfx.beginPath(); gfx.arc(i.at.x+Math.cos(ang)*d,i.at.y+Math.sin(ang)*d*.6-q*10,rr,0,Math.PI*2); gfx.fill(); gfx.stroke(); } gfx.restore(); keep.push(i); continue; }
    if(i.kind==='heart') { const q=b3gEase(Math.min(1,e/i.dur)),hx=i.from.x+(i.to.x-i.from.x)*q,hy=i.from.y+(i.to.y-i.from.y)*q-Math.sin(Math.PI*q)*i.arc,hs=i.size.h*(.8+.3*Math.sin(q*Math.PI)),al=e>i.dur-.15?Math.max(0,(i.dur-e)/.15):1;
      gfx.save(); gfx.globalAlpha=al; gfx.translate(hx,hy); gfx.scale(hs/14,hs/14); gfx.fillStyle=i.color; gfx.strokeStyle='#fff'; gfx.lineWidth=1.5; gfx.beginPath(); gfx.moveTo(0,5); gfx.bezierCurveTo(-12,-3,-6,-12,0,-5); gfx.bezierCurveTo(6,-12,12,-3,0,5); gfx.closePath(); gfx.fill(); gfx.stroke(); gfx.restore(); keep.push(i); continue; }
    if(i.kind==='place'||i.kind==='hover'||i.kind==='surround') { b3gDrawHeld(i,t,e); keep.push(i); continue; }
    if(i.kind==='pop') { x=i.x; y=i.y; flip=!!i.flip; alpha=e<.08?e/.08:1; const fo=i.fadeOut||.12; if(i.dur>0&&e>i.dur-fo) alpha=Math.max(0,(i.dur-e)/fo); if(i.grow) { const gk=.4+.6*b3gEase(Math.min(1,e/(i.dur*.4))); drawSz={w:i.size.w*gk,h:i.size.h*gk}; } }
    else if(i.kind==='fall') { const q=Math.min(1,e/i.dur); ({x,y}=b3gPosOf(i,q*q)); rot=i.settle!=null?q*.4:q*2; if(i.settle!=null&&t>i.settle-.2) alpha=Math.max(0,(i.settle-t)/.2); }   // tte-fall (round 6): a settled rose tilts 0.4 rad as it lands and fades out over its last 0.2 s
    else if(i.kind==='drop') { const q=Math.min(1,e/i.dur); ({x,y}=b3gPosOf(i,q*q)); if(q>.9) sq=1-(q-.9)*1.2; }
    else if(i.kind==='cross') { const q=b3gEase(Math.min(1,e/i.dur)); x=i.from.x+(i.to.x-i.from.x)*(i.skid?1-Math.pow(1-Math.min(1,e/i.dur),2):q); y=i.from.y; flip=i.to.x>i.from.x; }
    else { // fly (and back)
      const out=e<i.dur,hd=i.hold||0,held=!out&&e<i.dur+hd; const q=out?b3gEase(e/i.dur):held?1:b3gEase((e-i.dur-hd)/i.dur);
      if(out) ({x,y}=b3gPosOf(i,q)); else if(held) { x=i.to.x; y=i.to.y; } else { const f=i.to,t2=i.backTo||i.from; x=f.x+(t2.x-f.x)*q; y=f.y+(t2.y-f.y)*q-Math.sin(Math.PI*q)*(i.arc||0); }
      rot=i.spin?i.spin*Math.PI*2*(e/total):0; if(i.flip) flip=true;
      if(i.rot0||i.rot1||i.wob) { const u=Math.max(0,Math.min(1,e/Math.max(.01,i.dur))); rot=(i.rot0+(i.rot1-i.rot0)*u+i.wob*Math.sin(u*Math.PI*3)*(1-u))*Math.PI/180; } }
    let isz=i.size; if(i.turns){ const c=Math.cos(Math.PI*i.turns*Math.min(1,e/Math.max(.01,total))); isz={w:isz.w*Math.max(.07,Math.abs(c)),h:isz.h}; if(c<0) flip=!flip; }
    if(i.sizes&&i.kind==='fly'){ const u=Math.max(0,Math.min(1,e/Math.max(.01,i.dur))),K=i.sizes; let k=1; while(k<K.length-1&&u>K[k][0]) k++; const a0=K[k-1],b0=K[k],w=b0[0]>a0[0]?Math.max(0,Math.min(1,(u-a0[0])/(b0[0]-a0[0]))):1,g=(a0[1]+(b0[1]-a0[1])*(w*w*(3-2*w)))*(i.endCap!=null?1+(i.endCap-1)*u*u:1); isz={w:i.size.w*g,h:i.size.h*g}; }
    if(i.grow){ const g=i.grow[0]+(i.grow[1]-i.grow[0])*b3gEase(Math.min(1,e/Math.max(.01,i.dur))); isz={w:i.size.w*g,h:i.size.h*g}; }
    if(i.squish&&i.kind==='pop'){ const u=Math.min(1,e/Math.max(.01,i.dur)),K=[[0,1.0,1.0],[.12,1.5,.55],[.32,.85,1.25],[.55,1.08,.94],[.8,1,1],[1,1,1]]; let k=1; while(k<K.length-1&&u>K[k][0]) k++; const a0=K[k-1],b0=K[k],q=b0[0]>a0[0]?(u-a0[0])/(b0[0]-a0[0]):1,sx2=a0[1]+(b0[1]-a0[1])*q,sy2=a0[2]+(b0[2]-a0[2])*q; isz={w:isz.w*sx2,h:isz.h*sy2}; y+=(i.size.h-isz.h)/2; }   // nspfix1: the squash holds the picture's foot still
    if(i.squishAt&&i.kind==='pop'){ let u2=-1; for(const s0 of i.squishAt) { const w=(e-s0)/.3; if(w>=0&&w<1) u2=w; } if(u2>=0){ const K=[[0,1,1],[.25,1.15,.8],[.6,.96,1.05],[1,1,1]]; let k=1; while(k<K.length-1&&u2>K[k][0]) k++; const a0=K[k-1],b0=K[k],q=(u2-a0[0])/(b0[0]-a0[0]),sx2=a0[1]+(b0[1]-a0[1])*q,sy2=a0[2]+(b0[2]-a0[2])*q; isz={w:isz.w*sx2,h:isz.h*sy2}; y+=(i.size.h-isz.h)/2; } }   // filbig1: `squishAt` [seconds after the picture appears]: a short, mild squash of the picture on its foot at each of those moments (a cushion taking Rose's landings), 0.3 s each
    if(i.rot) rot=i.rot*Math.PI/180; if(i.flat) isz={w:isz.w*i.flat,h:isz.h};   // rosekf10: a landed pop may lie turned (rot, degrees) and flattened (flat: the picture's width, which turned 90 degrees is its thickness on the floor)
    if(i.shade) { gfx.save(); gfx.shadowColor='rgba(70,40,12,.5)'; gfx.shadowBlur=7; gfx.shadowOffsetY=2; }
    const drawn=b3gDraw1(i.asset,x,y,isz,e*1000,{blend:i.blend,alpha,rot,sq,flip,tint:i.tint}); if(i.shade) gfx.restore();
    if(!drawn&&b3gPink()&&!B3G.A[i.asset]) b3gDrawPink(Object.assign({},i,{size:isz}),x,y,rot,sq,alpha);
    keep.push(i);
  }
  if(!under) B3G.ins=B3G.ins.filter(i=>t-i.t0<=(i.back?i.dur*2+(i.hold||0):i.dur)+(i.kind==='pop'?0:.05)||t<i.t0);
}
function b3gDrawEls(t,only) {   // polishloop3d: a lasting thing with layer mover is drawn right after its unit (b3gDrawAfter), never in the front pass
  for(const e of B3G.els) {
    if(only?(e.L.layer!=='mover'||e.key!==only):e.L.layer==='mover') continue;
    const L=e.L,R=e.def.R,asset=L.asset; if(!asset||t<e.hideUntil) { if(L.do!=='glow') continue; }
    const key=e.key,vu=B3.view.u[key]; if(!vu) continue;
    const ctx={R,CL:b3gClipOf(R),src:key,carrier:key,tgts:[]};
    let q=1,qx=0; const age=t-e.t0-(L.enter&&L.enter.delay||0); if(!e.leaving&&age<0) continue; if(L.enter) q=Math.min(1,Math.max(0,age)/(L.enter.dur||.4));   // zoneone1: enter.delay waits that many seconds after the status landed before the thing comes in (the carry-on rolls away behind Tom first)
    let al=1; if(e.leaving) { const lq=(t-e.leaving.t0)/e.leaving.dur; al=1-lq; q=1; }
    if(L.do==='glow') { const s=b3Spot(key); gfx.save(); gfx.globalCompositeOperation='lighter'; gfx.globalAlpha=.35+.1*Math.sin(t*5); const g=gfx.createRadialGradient(s.x,s.y,4,s.x,s.y,b3gH(key)*.8); g.addColorStop(0,L.color||'#ffd27a'); g.addColorStop(1,'rgba(0,0,0,0)'); gfx.fillStyle=g; gfx.fillRect(s.x-70,s.y-70,140,140); gfx.restore(); continue; }
    const ownP=b3gIsFoe(key)?B3.F.party.find(u=>u.id===String(asset).split('/')[0]):null,sz=b3gSize(asset,R.assets[asset].size,ownP?Object.assign({},ctx,{src:ownP.key}):ctx);   // cozyrosie3: a thing its owner left on a monster is drawn at the owner's scale, the size it had in flight
    if(L.do==='place') {   // the carry-on stands in front of the fighter, slid in from behind on entry, away across the floor on exit
      const foeP=b3gIsFoe(key)?b3Spot(key):null,h=foeP?null:b3gHome(key),fx=(foeP?foeP.x-38*b3gDir(key):h.cx-38)-(L.offset?L.offset[0]*(foeP?b3gDir(key):1):0),fy=(foeP?foeP.base:h.base)-sz.h*.5-2-(L.offset?L.offset[1]:0); let drop=0,bob=0; if(L.enter&&L.enter.from==='above') { const ed=L.enter.dur||.4,dq=Math.min(1,Math.max(0,age)/ed),ba=age-ed; drop=-(L.enter.rise||190)*(1-dq*dq); if(ba>0&&ba<.2) bob=-5*Math.sin(Math.PI*ba/.2); }   // zonewall1: `offset` [dx toward the monsters, dy up] in pixels puts each thing of a wall at its own spot; enter.from above drops it from the top of the screen (it falls faster and faster and bounces once on landing) instead of fading in
      let x=fx+(1-b3gEase(q))*(L.enter&&L.enter.from==='behind'?40:0),y=fy+drop+bob,a=al;   // cozyrosie3: on a monster it stands on the ground in front of it (Lamby waits where Rose tackles)
      if(e.leaving&&L.exit&&L.exit.do==='cross') { const lq=b3gEase((t-e.leaving.t0)/e.leaving.dur); x=fx+(650-fx)*lq; a=1; }
      if(e.leaving&&L.exit&&L.exit.do==='fly') y-=b3gEase((t-e.leaving.t0)/e.leaving.dur)*120;   // movebench11: Tom can choose that it flies up and out instead
      if(L.shadow&&!b3gIsFoe(key)) { const ed=L.enter&&L.enter.from==='above'?(L.enter.dur||.4):.15,sq=Math.min(1,Math.max(0,age/ed)); ellipse(x,fy+sz.h*.5+1,Math.max(8,(sz.w||sz.h)*.42),4+sq*2,'rgba(30,45,28,'+(.34*sq*sq*(e.leaving?al:1)).toFixed(3)+')'); }   // bbfix1: `shadow: true` puts a soft ground shadow under a placed thing, growing as it comes down, so it does not look pasted on
      const aa=a*(L.enter&&L.enter.from==='above'?1:b3gEase(Math.min(1,age/.15))); if(!b3gDraw1(asset,x,y,sz,age*1000,{alpha:aa,flip:!!foeP})&&b3gPink()&&!B3G.A[asset]) b3gDrawPink({name:R.assets[asset].name,size:sz},x,y,0,1,aa); }   // on a monster it is turned the other way (Tom: it faced the wrong way)
    else if(L.do==='surround') {   // a pair of doors, one each side of the carrier
      const s=b3Spot(key),gap=26,k=L.pair?[-1,1]:[0]; const slide=e.leaving?(L.exit&&L.exit.do==='fade'?1:1-b3gEase((t-e.leaving.t0)/e.leaving.dur)):b3gEase(q);   // movebench11: exit fade only fades
      for(const side of k) b3gDraw1(asset,s.x+side*(gap+(1-slide)*40),s.base-sz.h*.5,sz,0,{alpha:e.leaving&&L.exit&&L.exit.do==='fade'?al:Math.min(1,slide*1.3),flip:side>0}); }
    else if(L.do==='hover') {   // the shell floats above its carrier, bobbing; it drops in from the top on entry and flies up on exit
      const s=b3Spot(key),bob=Math.sin(t*(L.rate||1.2)*Math.PI*2)*(L.amp||4); let y=s.top-sz.h*.55+bob-(1-b3gEase(q))*70;
      let hx=s.x; if(e.leaving&&!(L.exit&&L.exit.do==='fade')) { const lq=b3gEase((t-e.leaving.t0)/e.leaving.dur); if(L.exit&&L.exit.do==='cross') hx+=(650-s.x)*lq; else y-=lq*120; }   // movebench11: it flies up (as before), slides off to the right, or only fades
      b3gDraw1(asset,hx,y,sz,age*1000,{alpha:al}); }
  }
}
function b3gDrawWords(t) {
  const keep=[];
  for(const w of B3G.words) {
    const e=t-w.t0; const n=w.glyphs?w.glyphs.length:1,life=w.glyphs?n*w.each+w.hold:w.hold+.25;
    if(e>life) continue; keep.push(w);
    const q=e/life,al=e<.1?e/.1:q>.85?Math.max(0,(1-q)/.15):1; gfx.globalAlpha=al;
    if(w.glyphs) { const shown=Math.min(n,Math.floor(e/w.each)+1),sw=w.sc*7+6,x0=w.x-(n*sw)/2+sw/2;
      for(let k=0;k<shown;k++) { const g=w.glyphs[k],x=x0+k*sw;
        if(g.length>1) { gfx.save(); gfx.translate(x,w.y); gfx.rotate({up:Math.PI,down:0,left:Math.PI/2,right:-Math.PI/2}[g]||0); gfx.scale(w.sc/2,w.sc/2); b3Arrow(0,-3,w.color); gfx.restore(); }
        else b3Text(g,x,w.y-w.sc*2,w.color,w.sc); } }
    else if(w.style==='story') b3xStoryWord(w,e,life);
    else b3Text(w.text,Math.max(40,Math.min(536,w.x)),Math.max(6,w.y-Math.min(1,e)*8),w.color,w.sc);
    gfx.globalAlpha=1;
  }
  B3G.words=keep;
}
// movefile1: the cut-in banner: a slanted band across the middle (it slides in from the left in .22 s and out in the last .2 s), light streaks along it, the close-up on its left and the words on its right.
// rosepace1 (Tom 2026-12-02, work order 2): a story banner (every Capstone's) is drawn on its own canvas above the whole screen (#b3-top, over the monsters' letter pills,
// the Winding up banner, the bars and the callouts), not on the battle canvas under them. It copies the battle canvas's box each time it draws.
const B3TOP={wrap:null,cv:null,ctx:null,key:'',on:false};
function b3TopLayer() {
  const cv=document.getElementById('battle-canvas'),st=cv&&cv.parentNode; if(!st||!st.parentNode||st.style.position!=='absolute') return null;
  if(!B3TOP.wrap||!B3TOP.wrap.isConnected) { const w=document.createElement('div'); w.id='b3-top'; const c=document.createElement('canvas'); c.width=cv.width; c.height=cv.height; w.appendChild(c); st.parentNode.insertBefore(w,st.nextSibling); B3TOP.wrap=w; B3TOP.cv=c; B3TOP.ctx=c.getContext('2d'); B3TOP.key=''; }
  const key=st.style.cssText+'|'+cv.style.cssText+'|'+cv.width;
  if(key!==B3TOP.key) { B3TOP.key=key; B3TOP.wrap.style.cssText=st.style.cssText+';z-index:5000;pointer-events:none;background:none;border:0;margin:0'; if(B3TOP.cv.width!==cv.width) { B3TOP.cv.width=cv.width; B3TOP.cv.height=cv.height; } B3TOP.cv.style.cssText=cv.style.cssText; }
  return B3TOP;
}
function b3gDrawCutins(t) {
  B3G.cutins=B3G.cutins.filter(c=>t-c.t0<c.dur+.05);
  const top=B3G.cutins.filter(c=>c.story),T=top.length?b3TopLayer():null;
  if(!T&&B3TOP.on&&B3TOP.ctx) { B3TOP.ctx.setTransform(1,0,0,1,0,0); B3TOP.ctx.clearRect(0,0,B3TOP.cv.width,B3TOP.cv.height); B3TOP.wrap.style.display='none'; B3TOP.on=false; }
  b3gDrawCutinList(t,T?B3G.cutins.filter(c=>!c.story):B3G.cutins);
  if(T) { const prev=gfx; try { B3TOP.wrap.style.display=''; B3TOP.on=true; gfx=T.ctx; gfx.setTransform(1,0,0,1,0,0); gfx.clearRect(0,0,T.cv.width,T.cv.height); gfx.setTransform(BS,0,0,BS,0,0); b3gDrawCutinList(t,top); } finally { gfx=prev; } }
}
function b3gDrawCutinList(t,list) {
  for(const c of list) {
    const e=Math.max(0,t-c.t0),inq=b3gEase(Math.min(1,e/.22)),outq=c.dur-e<.2?Math.max(0,(c.dur-e)/.2):1,al=Math.min(1,inq*1.6)*outq,sk=26,y0=92,y1=232;
    gfx.save(); gfx.globalAlpha=al; gfx.translate((1-inq)*-640,0);
    gfx.beginPath(); gfx.moveTo(-10,y0+sk); gfx.lineTo(586,y0-sk); gfx.lineTo(586,y1-sk); gfx.lineTo(-10,y1+sk); gfx.closePath();
    const TL=c.look==='turn'?B3G_CAPLOOK:null;
    gfx.fillStyle=TL?TL.band:'rgba(38,18,10,.86)'; gfx.fill(); gfx.save(); gfx.clip();
    gfx.strokeStyle=TL?TL.streak:'rgba(255,226,160,.22)'; gfx.lineWidth=2;
    for(let k=0;k<16;k++) { const x=((k*53+e*820)%760)-90,y=y0-sk+((k*37)%(y1-y0+2*sk)); gfx.beginPath(); gfx.moveTo(x,y); gfx.lineTo(x+70,y-9); gfx.stroke(); }
    const px=130-(1-inq)*40,py=162+(1-(px/576))*0-4+Math.sin(e*5)*1.5;
    if(c.story) { const A=B3G.A[c.asset],hh=A&&A.D&&A.D.w?c.size.w*A.D.h/A.D.w:c.size.h; if(!b3gDrawVictory(c,e,px,y0+sk*.3+hh*.5,hh,al)&&!b3gDraw1(c.asset,px,y0+sk*.3+hh*.5,{w:c.size.w,h:hh},e*1000,{alpha:al})&&b3gPink()&&!B3G.A[c.asset]) b3gDrawPink({name:c.name,size:c.size},px,py,0,1,al); }   // capvictory1: the owner's victory video, else the still bust   // icfinisher1: a bust stands inside the band, cut by its lower edge
    gfx.restore(); gfx.strokeStyle=TL?TL.edge:'#ffe7a8'; gfx.lineWidth=3; gfx.beginPath(); gfx.moveTo(-10,y0+sk); gfx.lineTo(586,y0-sk); gfx.moveTo(-10,y1+sk); gfx.lineTo(586,y1-sk); gfx.stroke();
    if(!c.story&&!b3gDraw1(c.asset,px,py,c.size,e*1000,{alpha:al})&&b3gPink()&&!B3G.A[c.asset]) b3gDrawPink({name:c.name,size:c.size},px,py,0,1,al);
    if(c.text&&TL) { const vx=b3gSeenX(),bx=px+c.size.w*.5+8,x0=Math.max(bx,vx[0]+8),x1=vx[1]-10; gfx.save(); gfx.translate((x0+x1)/2-(1-inq)*30,py); gfx.rotate(-.045); b3gTurnText(c.text,Math.max(120,x1-x0)); gfx.restore(); }   // polishloop3f: level with the bust, inside what the screen shows
    else if(c.text&&c.story) { gfx.save(); gfx.translate(384-(1-inq)*30,150); gfx.rotate(-.09); b3gCutinText(c.text,c.color); gfx.restore(); }   // storybook display lettering with the ink outline
    else if(c.text) b3Text(c.text,392,152-(1-inq)*10,c.color,3);
    gfx.restore();
  }
}
// capbanner1 (Tom 2026-12-02: "All capstones should have a banner like roses ice cream fling"): every family Capstone opens with the Ice Cream Fling cut-in (the same band, storybook
// lettering and banner sound) for exactly 1.5 s (capbanner2 set 1 s, Tom 12-02: "each banner should be displayed for 1 second, no more no less"; fix-capbanner-look, Tom 12-06: "They need to stay for 1.5 seconds they go away too fast"), with the mover's bust (<id>/bust, cut from their approved Hero picture by tools/clip-bake/make_bust.py) and the move's name. The move itself starts
// when the banner has gone (b3PlayMove in engine/b3-play.js waits for it). A move whose own stage already has a cut-in (Ice Cream Fling, Lamby Group Hug) keeps its own, and Rose's are left to her own cards.
const B3G_CAPBANNER={dur:1.5,color:'#FFF6D6',h:182,skip:[],title:{rose:'ROSE / '},bust:{rose:'rose/proud'}};
// polishloop3f (rule E46, Tom 12-05 16:37 on Million Miler Perk: "change the style to match the look of the "Tom's turn" label in the battle ui (ie use similar colors and fonts). needs a voice-over while the banner displays
// where Tom says Million Miller Perks! the slogan needs to be shited so its horizontally aligned with tom / the characters portrait, as its cut off in iphone duo unfolded landscape"): every Capstone banner the engine adds
// has the turn label's look (the radial menu's header plate: navy #2E3358 band, cream #F6E2CC edge, Barlow Condensed 800 italic cream lettering with a navy shadow); the title stands level with the bust and inside
// what the screen shows of the field; `vo` names the line a move's owner says while its banner shows (data/lines.js). Rose's own banners (skip, their own cut-ins) keep the storybook look.
const B3G_CAPLOOK={band:'rgba(46,51,88,.95)',edge:'#F6E2CC',streak:'rgba(246,226,204,.16)',ink:'#F6E2CC',shadow:'rgba(10,12,30,.7)',font:'Barlow Condensed, Arial Narrow, sans-serif',max:34,min:18};
B3G_CAPBANNER.vo={tarmac_porsche_transfer:'miler_perks'};   // rosepace1: Rose's three read ROSE / <Move Name> (the move's name as written), the others their move's name in capitals   // h: the bust's height on the 576 x 324 stage, the height of Rose's proud bust in Ice Cream Fling
function b3gCapBanner(head) {
  try {
    if(!head||head.t!=='act'||!head.src||head.src[0]==='f'||typeof B3_SKILLS==='undefined') return null;
    const S=B3_SKILLS[head.id]; if(!S||S.slot!=='cap') return null;
    const u=b3Unit(B3.F,head.src); if(!u||!u.id||B3G_CAPBANNER.skip.includes(u.id)) return null;
    const asset=B3G_CAPBANNER.bust[u.id]||u.id+'/bust'; if(!B3G.A[asset]) return null;
    const R=b3gRowFor(head),own=R&&[].concat(R.steps||[],(R.setpiece&&R.setpiece.steps)||[]).some(s=>s.do==='cutin'||s.beat==='cutin');
    if(own) return null;
    const n0=String(S.name||head.name||''),wrapped=/^[“"][^“”"]*[”"]$/.test(n0),nm=wrapped?n0.slice(1,-1):n0,pre=B3G_CAPBANNER.title[u.id],text=pre?pre+nm:nm.toUpperCase();   // quotes come off only when they wrap the whole name ("Michael, Grab the Kids!")
    return {asset,text,dur:B3G_CAPBANNER.dur,id:head.id,who:u.id};
  } catch(e) { return null; }
}
const b3gCapBannerReady=CB=>{ const A=B3G.A[CB.asset]; B3C.need.set('stage_'+A.fk,performance.now()+B3G_KEEP); const V=b3gVictoryOf(CB.asset); if(V) b3cWant(V.cid,B3G_KEEP); return !!A.atlas.ready; };   // capvictory1: the victory video is asked for here and when the Capstone is highlighted (b3gWarmMove); the banner never waits for it (the still bust shows until it has loaded)
// capvictory1 (Tom 12-05 18:08: "in the banner, for every single character, replace the current static image with the new victory animation, cropped exactly like the static image is (close up) the character will perform the
// animation fully and it will end on the last frame of the animation and stay there"): a story cut-in (every Capstone banner the engine adds, and Rose's own) shows its owner's victory video in place of the still bust,
// cut the way tools/clip-bake/make_bust.py cuts the Hero picture (from a little above the hair down to CUT of the standing figure, the first picture of the video), turned to face the words. The banner is exactly
// 1.5 s (fix-capbanner-look), so a video longer than 1.2 s (0.8 of the banner) plays faster to finish at 1.2 s and holds its last picture to the end.
const B3G_CAPCUT={tom:.56,grace:.55,amy:.54,boppy:.57,deedee:.54,justin:.55,olivia:.53,tnb:.55,nara:.62,rose:.55};
function b3gVictoryOf(asset) { const id=String(asset||'').split('/')[0],cid=typeof b3cOf==='function'?b3cOf(id,'victory'):null; return cid?{id,cid,C:BCLIPS[cid]}:null; }
function b3gVictoryCrop(V) {
  const C=V.C; if(C._bust) return C._bust;
  const R=C.rects[0],top=R[5],bot=R[5]+R[3],pad=.05*(bot-top),cut=B3G_CAPCUT[V.id]||.55;
  const x0=Math.max(0,R[4]-pad),x1=Math.min(C.w*C.k,R[4]+R[2]+pad),y0=Math.max(0,top-pad),y1=top+cut*(bot-top);
  return C._bust={x:x0,y:y0,w:x1-x0,h:y1-y0};
}
function b3gDrawVictory(c,e,cx,cy,h,al) {
  const V=b3gVictoryOf(c.asset); if(!V||!bclipReady(V.cid)) return false;
  const C=V.C,rate=Math.max(1,(C.dur/1000)/Math.max(.2,(c.dur||1)*.8)),cv=paintedCanvas(bclipFrameAt(C,Math.min(C.dur-1,e*1000*rate))); if(!cv) return false;
  const K=b3gVictoryCrop(V),w=h*K.w/K.h;
  gfx.save(); gfx.globalAlpha=al; gfx.translate(cx,cy); gfx.scale(-1,1); gfx.drawImage(cv,K.x,K.y,K.w,K.h,-w/2,-h/2,w,h); gfx.restore(); return true;
}
function b3gCapBannerShow(CB) {
  const A=B3G.A[CB.asset],h=B3G_CAPBANNER.h; b3Sfx('banner');
  B3G.cutins.push({t0:B3P.t,dur:CB.dur,asset:CB.asset,name:CB.text,text:CB.text,story:true,look:'turn',color:B3G_CAPLOOK.ink,size:{w:h*A.D.w/A.D.h,h}});
  const vo=CB.id&&B3G_CAPBANNER.vo[CB.id]; if(vo&&typeof say==='function') try { say(CB.who,vo); } catch(e) {}   // polishloop3f: the banner's voice-over
  B3G.banner={t0:B3P.t,dur:CB.dur};   // rosepace1: the Battle Lab's clock pill reports the banner and the move apart
}
// polishloop3f: the part of the 576-wide field the screen shows (the field is cut at the sides on a wide phone held sideways, 951 x 648: about 50 to 526).
function b3gSeenX() { try { const cv=document.getElementById('battle-canvas'),r=cv.getBoundingClientRect(),W=innerWidth; if(!r.width) return [0,576]; return [Math.max(0,-r.left)/r.width*576,Math.min(r.width,W-r.left)/r.width*576]; } catch(e) { return [0,576]; } }
// polishloop3f: the banner title in the turn label's lettering, on one line when it fits in `max`, else two, each as large as fits, never under 18 px.
function b3gTurnText(text,max) {
  const L=B3G_CAPLOOK,font=px=>'italic 800 '+px+'px '+L.font; gfx.font=font(L.max); let lines=[text];
  if(gfx.measureText(text).width>max) { const w=text.split(' '); let best=null; for(let i=1;i<w.length;i++) { const a=w.slice(0,i).join(' '),b=w.slice(i).join(' '),m=Math.max(gfx.measureText(a).width,gfx.measureText(b).width); if(!best||m<best.m) best={a,b,m}; } if(best) lines=[best.a,best.b]; }
  const wide=Math.max(...lines.map(l=>gfx.measureText(l).width)),px=Math.max(L.min,Math.min(L.max,Math.floor(L.max*max/Math.max(1,wide))));
  gfx.font=font(px); gfx.textAlign='center'; gfx.textBaseline='middle'; const gap=px*1.05;
  lines.forEach((l,i)=>{ const y=(i-(lines.length-1)/2)*gap; gfx.fillStyle=L.shadow; gfx.fillText(l,0,y+2); gfx.fillStyle=L.ink; gfx.fillText(l,0,y); });
}
// capbanner1: the storybook lettering of a cut-in, on one line at 34 px when it fits (Ice Cream Fling does), else on two lines, each as large as fits, never under 18 px.
function b3gCutinText(text,color) {
  const MAX=372,font=px=>'italic 900 '+px+'px Fraunces, Georgia, serif';
  gfx.font=font(34); let lines=[text];
  if(gfx.measureText(text).width>MAX) { const w=text.split(' '); let best=null; for(let i=1;i<w.length;i++) { const a=w.slice(0,i).join(' '),b=w.slice(i).join(' '),m=Math.max(gfx.measureText(a).width,gfx.measureText(b).width); if(!best||m<best.m) best={a,b,m}; } if(best) lines=[best.a,best.b]; }
  const wide=Math.max(...lines.map(l=>gfx.measureText(l).width)),px=Math.max(18,Math.min(34,Math.floor(34*MAX/Math.max(1,wide))));
  gfx.font=font(px); gfx.textAlign='center'; gfx.textBaseline='middle'; gfx.lineJoin='round'; gfx.strokeStyle='#3A2618'; gfx.lineWidth=Math.max(4,Math.round(px*7/34));
  const gap=px*1.08; lines.forEach((l,i)=>{ const y=(i-(lines.length-1)/2)*gap; gfx.strokeText(l,0,y); gfx.fillStyle=color; gfx.fillText(l,0,y); });
}
function b3gMemberTf(key,t) {
  B3G.tfs=B3G.tfs.filter(o=>t<o.t0+o.dur+.02); let sx=1,sy=1,k=0,any=false;
  for(const o of B3G.tfs) { if(o.key!==key||t<o.t0) continue; const e=t-o.t0,env=Math.max(0,Math.min(1,e/Math.max(.05,o.inn),(o.dur-e)/Math.max(.05,o.out))),w=env*env*(3-2*env); any=true;
    if(o.kind==='pitch') { k+=Math.tan(o.deg*Math.PI/180)*w; sy*=1-(1-Math.cos(o.deg*Math.PI/180))*w; }
    else { const b=Math.sin(Math.PI*2*o.hz*e)*w*o.amp; sy*=1+b; sx*=1-b*.4; } }
  return any?{sx,sy,k}:null;
}
// bait1: the see-through of a hidden mover (the `ghost` step): 1 is solid. Dropped once the status is gone and the step's own time is up.
function b3gHidden(u) { const vu=B3.view&&B3.view.u&&B3.view.u[u.key]; return vu&&vu.st?vu.st.some(id=>B3_STATUS[id]&&B3_STATUS[id].flags.includes('untargetable')):b3HasFlag(u,'untargetable'); }   // bait2: what the screen shows (the view), not the rules' state that is already a turn ahead
function b3gGhostA(u,t) { const g=B3G.ghosts[u.key]; if(!g) return 1; if(t<g.t0) return 1; if((g.hard||!b3gHidden(u))&&t>g.t0+g.dur) { delete B3G.ghosts[u.key]; return 1; } return 1-(1-g.a)*Math.min(1,(t-g.t0)/g.inn); }
function b3gHopOf(key,t) { let h=0; for(const o of B3G.hops) if(o.key===key&&t>=o.t0&&t<o.t0+o.dur) h+=o.px*Math.sin(Math.PI*(t-o.t0)/o.dur); return h; }
function b3gDrawGlows(t,under) {   // filfix1: the front pass (under falsy) draws the glows over the people; the back pass (under true) draws only the `under` ones, a pool on the ground behind them
  if(!under) { B3G.glows=B3G.glows.filter(g=>t-g.t0<g.dur); B3G.hops=B3G.hops.filter(o=>t-o.t0<o.dur); }
  // mpmkf5: the filled square covers the whole gradient (it was a fixed 160 px box that cut a big monster's glow into a light rectangle)
  if(!under) { B3G.lflash=B3G.lflash.filter(f=>t-f.t0<f.dur); for(const f of B3G.lflash) { if(t<f.t0) continue; const q=(t-f.t0)/f.dur,al=Math.min(1,q*5,(1-q)*2.5)*.95; gfx.save(); gfx.globalAlpha=al; const r=gfx.createRadialGradient(f.x,f.y,2,f.x,f.y,f.r); r.addColorStop(0,f.color); r.addColorStop(.35,f.color); r.addColorStop(1,'rgba(255,255,255,0)'); gfx.fillStyle=r; gfx.fillRect(f.x-f.r,f.y-f.r,f.r*2,f.r*2); gfx.restore(); } }
  for(const g of B3G.glows) { if(!!g.under!==!!under||t<g.t0||t-g.t0>=g.dur) continue; const s=b3Spot(g.key),q=(t-g.t0)/g.dur; gfx.save(); gfx.globalCompositeOperation='lighter';
    const c=g.color==='rainbow'?'hsl('+Math.round(t*180%360)+',90%,60%)':g.color;
    if(g.under) { const R=Math.max(34,b3gH(g.key)*.6),cy=s.base-4,fade=Math.min(1,q*6,(1-q)*3); gfx.globalAlpha=Math.min(g.a||.3,.55)*fade; gfx.translate(s.x,cy); gfx.scale(1,.42); const r=gfx.createRadialGradient(0,0,2,0,0,R); r.addColorStop(0,c); r.addColorStop(1,'rgba(0,0,0,0)'); gfx.fillStyle=r; gfx.fillRect(-R,-R,R*2,R*2); gfx.restore(); continue; }
    gfx.globalAlpha=Math.min(.55,(1-q)*1.2);
    const R=Math.max(40,b3gH(g.key)*.85),r=gfx.createRadialGradient(s.x,s.y,4,s.x,s.y,R); r.addColorStop(0,c); r.addColorStop(1,'rgba(0,0,0,0)'); gfx.fillStyle=r; gfx.fillRect(s.x-R,s.y-R,R*2,R*2); gfx.restore(); }
}
// Called by b3Draw: before the monsters (the backdrop's dim) and after the things in flight (props, glows, words).
// candystagea: the guest, behind the party (she stands beside and behind the mover): her baked video at the mover's picture scale, mirrored when she faces the other way.
function b3gDrawGuest(t) {
  const g=B3G.guest; if(!g) return;
  let al=Math.min(1,(t-g.t0)/.12); if(g.leaving) { const q=Math.max(0,(t-g.leaving.t0)/g.leaving.dur); if(q>=1) { B3G.guest=null; return; } al*=1-q; }
  const P=g.play; let fr=null;
  if(P&&P.C) { const ms=Math.max(0,(t-P.t0)*1000); fr=P.loop?bclipLoopFrame(P.C,ms):b3cOnce(P.C,ms); }
  if(fr) { if(g.flip) fr=b3cMirror(fr); const w=fr[0].length*g.sc,h=fr.length*g.sc,ft=feetOf(fr);
    gfx.save(); gfx.globalAlpha=al; ellipse(g.x+ft.dx*g.sc,g.base-1,Math.max(ft.w*g.sc*.62,w*.3),5,'rgba(47,73,54,.34)'); drawSprite(fr,g.pal,Math.round(g.x-w/2),Math.round(g.base-h),g.sc,{flash:0}); gfx.restore(); }
  else if(P&&P.missing&&b3gPink()) b3gDrawPink({name:(g.D.name||'Guest')+': '+P.name,size:{w:g.H*.4,h:g.H}},g.x,g.base-g.H/2,0,1,al);
}
// zoneone1: the rolling props of step `roll`, in the back layer under the people. Between two keys the value moves by the later key's ease (out is a caster that slows to a stop).
const B3G_ROLLEASE={out:q=>1-(1-q)*(1-q)*(1-q),in:q=>q*q*q,smooth:b3gEase,lin:q=>q};
function b3gRollAt(keys,e) {
  if(e<=keys[0].t) return Object.assign({ms:0},keys[0]); const L=keys[keys.length-1]; if(e>=L.t) return Object.assign({ms:0},L);
  let i=0; while(i<keys.length-2&&e>=keys[i+1].t) i++;
  const a=keys[i],b=keys[i+1],q=(e-a.t)/Math.max(.001,b.t-a.t),z=(B3G_ROLLEASE[b.ease]||b3gEase)(q),m=(k,d)=>(a[k]!=null?a[k]:d)+((b[k]!=null?b[k]:d)-(a[k]!=null?a[k]:d))*z;
  const ms=a.ms!=null&&b.ms!=null?a.ms+(b.ms-a.ms)*q:(a.ms!=null?a.ms:0);   // polishloop5: ms, where the baked object clip is (milliseconds into its video), always linear between two keys (a held picture is two keys with the same ms; a cut is two keys close together)
  return {x:m('x',0),y:m('y',0),rot:m('rot',0),a:m('a',1),sx:m('sx',1),sy:m('sy',1),cw:m('cw',1),ms};   // milertransfer1: cw, the share of the picture shown from its front edge (a carpet rolling out)
}
function b3gDrawRolls(t,front,only) {   // polishloop3d: `only` (a unit key) draws just the rolls of the mover layer that belong to that unit (b3gDrawAfter)
  if(!B3G.rolls.length) return;
  if(!front) B3G.rolls=B3G.rolls.filter(r=>t-r.t0<=r.keys[r.keys.length-1].t+.05);   // studiowire1: the back layer clears the finished ones; the front layer (drawn after it in the same frame) draws what is left
  for(const r of B3G.rolls) {
    if(front==='top'?r.front!=='top':r.front==='top') continue;   // tomanswers1: `front: top` is drawn after everything else of the front layer, over the lasting things (the hanger on the suite doors)
    if(only?(r.front!=='mover'||r.key!==only):(r.front==='mover'||!!r.front!==!!front)) continue;
    const e=t-r.t0; if(e<0) continue; const h0=b3gHomeOf(r.key),h=r.base?Object.assign({},h0,r.base):h0,v=b3gRollAt(r.keys,e),sz=r.size;
    const x=h.cx-r.rest[0]*h.sc*h.dir-(v.x||0)*h.dir,y=h.base-r.rest[1]*h.sc-(v.y||0),al=v.a!=null?v.a:1;
    if(al<=0) continue;
    gfx.save();
    if(r.pivot==='front') { gfx.translate(x-h.dir*sz.w*.5,y); if(v.rot) gfx.rotate((v.rot||0)*h.dir*Math.PI/180); gfx.translate(h.dir*sz.w*.5,0); gfx.scale(v.sx||1,v.sy||1); }   // the corner stays where it is while the picture turns about it; a squash is about the picture's own foot
    else { gfx.translate(x,y); if(v.rot) gfx.rotate((v.rot||0)*h.dir*Math.PI/180); gfx.scale(v.sx||1,v.sy||1); }
    if(v.cw<1) { if(v.cw<=0) { gfx.restore(); continue; } gfx.beginPath(); const cw=sz.w*v.cw; if(h.dir>0) gfx.rect(-sz.w*.5-1,-sz.h-2,cw+1,sz.h+4); else gfx.rect(sz.w*.5-cw,-sz.h-2,cw+1,sz.h+4); gfx.clip(); }   // milertransfer1: the front edge (the monsters' side) shows first and the rest unrolls toward the mover
    if(!b3gDraw1(r.asset,0,-sz.h/2,sz,v.ms||0,{alpha:al,flip:r.flip})&&b3gPink()&&!B3G.A[r.asset]) b3gDrawPink({name:r.name,size:sz},0,-sz.h/2,0,1,al);
    gfx.restore();
  }
}
// polishloop3d (rule E39, Tom 12-05 16:37: "the doors should not cover any party members that are standing in front of it"): the mover layer. The fight draws the family back to front;
// right after a unit it draws that unit's rolls with front 'mover' and its lasting things with layer 'mover', so whoever stands in front of the mover is drawn over them and whoever stands behind is not.
function b3gDrawAfter(key,t) { try { b3gDrawRolls(t,true,key); b3gDrawEls(t,key); } catch(e) { gameFault('stage',e); } }
function b3gDrawBack(t) { try { b3gReconcile(t); b3gDrawDim(t); b3gDrawSpot(t); b3gDrawRolls(t); if(B3G.ins.some(i=>i.under)) b3gDrawIns(t,true); b3gDrawGlows(t,true); b3xDrawPaints(t,true); if(typeof b3sdDrawBack==='function') b3sdDrawBack(t); if(typeof b3hgDrawBack==='function') b3hgDrawBack(t); if(typeof b3wpDrawBack==='function') b3wpDrawBack(t); b3gDrawGuest(t); } catch(e) { gameFault('stage',e); } }
function b3gDrawFront(t) { try { b3gDrawRolls(t,true); b3gDrawEls(t); b3gDrawIns(t); b3gDrawRolls(t,'top'); if(typeof b3sdDrawFront==='function') b3sdDrawFront(t); if(typeof b3hgDrawFront==='function') b3hgDrawFront(t); if(typeof b3wpDrawFront==='function') b3wpDrawFront(t); b3xDrawPaints(t,false); b3gDrawGlows(t); if(B3G.ins.some(i=>i.top)) b3gDrawIns(t,false,true); b3gDrawCutins(t); b3gDrawSprinkles(t); b3gDrawWords(t); } catch(e) { gameFault('stage',e); } }
function b3gReset() { B3G.quietHit=0; B3G.ghosts={}; if(typeof b3sdReset==='function') b3sdReset(); if(typeof b3hgReset==='function') b3hgReset(); if(typeof b3wpReset==='function') b3wpReset(); B3G.guest=null; B3G.held=[]; B3G.rolls=[]; B3G.pinkRun=false; B3G.cutins=[]; B3G.banner=null; B3G.els=[]; B3G.ins=[]; B3G.words=[]; B3G.glows=[]; B3G.lflash=[]; B3G.hops=[]; B3G.tfs=[]; B3G.dim={from:0,to:0,t0:0,dur:0}; B3G.spot=null; B3G.spr=[]; B3G.shake=null; B3G.run=null; b3xReset(); try { if(typeof mcMoveMusic==='function') mcMoveMusic(null,false); } catch(e) {} }

// ---------- polishloop1: the polish kit (claude/studio/polish-loop.md section 6; Tom 2026-12-05: "I want polish. I want the timing to be perfect ... the capstone needs to be epic") ----------
// Six stage actions any move file may use, so a move is staged like a finished animation and not only moved around the field:
//   punch    {zoom, on, in, hold, out}     a camera punch-in: the field snaps to `zoom` (1.02 to 1.6) about a point (self, target, targets or any anchor), overshoots a little, holds, eases back
//   impact   {frames, style, color}        an impact frame: for 1 to 4 pictures (24 a second) the whole field is shown as its negative (`invert`), or as one flat `white` or `black` frame
//   beat     {sec}                         everything on screen holds still for `sec` real seconds (0.04 to 1.2): a comic pause before the punchline, or a full hit-stop
//   slow     {rate, sec}                   slow motion for one beat: the fight's clock runs at `rate` (0.1 to 0.9) for `sec` real seconds (0.1 to 1.5)
//   takeover {bars, in, sting} / {end, out}  the fight's panels fade and the field stands alone on black (centred on a phone held upright; with two bars closing in when the field fills the screen); `sting` is a Music Library jingle
//   paint    {fx, on, h, dur, tint, rot, dx, dy, back, flip}   a painted battle effect (Art Library group Battle effects, engine/vfx-paint.js: clobber-impact, racket-rings, sizzle-wave ...) in place of rings and puffs drawn in code
// and two options on old actions: a shake's `curve` and `freq` (b3gShakeAt), and `style: 'story'` on words (b3xStoryWord).
// beat and slow change how fast the BATTLE CLOCK runs (engine/b3-play.js b3Update asks b3xDt), so the body video, the stage objects and the effects hold or slow together. Sound does not slow,
// so a move never holds or slows while its line is spoken (tools/polish/lint.py refuses it). B3X.extra counts the real seconds they add: a move's time on screen is its clock length plus run.extra.
// Nothing here changes the fight. Everything ends with the move (b3xEnd) and with the fight (b3xReset); a takeover also ends by itself after 14 s, so no panel can stay hidden.
const B3X={punch:null,impact:null,rate:null,take:null,paints:[],extra:0,wall:0,log:[],tap:null};
const b3xClamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const b3xBack=q=>{ const s=1.70158; q=b3xClamp(q,0,1)-1; return 1+(s+1)*q*q*q+s*q*q; };   // out-back: passes its end by about a tenth, then settles on it
// engine/b3-play.js b3Update: the real seconds of this frame in, the battle clock's seconds out.
function b3xDt(dt) {
  B3X.wall+=dt;
  if(B3X.impact&&B3X.wall-B3X.impact.w0>=B3X.impact.dur) B3X.impact=null;   // what the kit shows ends here, on the clock's own step, so it ends whether or not a picture is drawn
  if(B3X.paints.length) B3X.paints=B3X.paints.filter(p=>B3P.t-p.t0<p.dur);
  if(B3X.take&&B3X.wall>B3X.take.until) b3xTakeEnd(.2);
  const r=B3X.rate; if(!r) return dt;
  const use=Math.min(dt,r.left); r.left-=use; if(r.left<=1e-6) B3X.rate=null;
  B3X.extra+=use*(1-r.k); return use*r.k+(dt-use);
}
function b3xFocus(on,ctx) {
  let p=null;
  try {
    if(!on||on==='self') { const s=b3Spot(ctx.src); p={x:s.x,y:s.y}; }
    else if(on==='targets') { const ks=(ctx.tgts||[]); let x=0,y=0,n=0; for(const k of ks) { const s=b3Spot(k); x+=s.x; y+=s.y; n++; } if(n) p={x:x/n,y:y/n}; }
    else p=b3gPts(on,ctx)[0]||null;
  } catch(e) {}
  p=p||{x:288,y:200}; return {x:b3xClamp(p.x,0,576),y:b3xClamp(p.y,0,324)};
}
function b3xDo(a,ctx,now) {
  switch(a.do) {
    case 'punch': { const f=b3xFocus(a.on,ctx);
      B3X.punch={t0:now,z:b3xClamp(a.zoom||1.2,1.02,1.6),inn:b3xClamp(a.in||.08,.03,.5),hold:b3xClamp(a.hold==null?.12:a.hold,0,1.5),out:b3xClamp(a.out||.3,.05,1.5),fx:f.x,fy:f.y};
      B3X.log.push({do:'punch',t:now,zoom:B3X.punch.z,x:f.x,y:f.y}); break; }
    case 'impact': B3X.impact={w0:B3X.wall,dur:b3xClamp(Math.round(a.frames||2),1,4)/24,style:a.style==='white'||a.style==='black'?a.style:'invert',color:a.color||null}; B3X.log.push({do:'impact',t:now,frames:Math.round(B3X.impact.dur*24)}); break;
    case 'beat': B3X.rate={k:0,left:b3xClamp(a.sec||.3,.04,1.2)}; B3X.log.push({do:'beat',t:now,sec:B3X.rate.left}); break;
    case 'slow': B3X.rate={k:b3xClamp(a.rate||.3,.1,.9),left:b3xClamp(a.sec||.5,.1,1.5)}; B3X.log.push({do:'slow',t:now,rate:B3X.rate.k,sec:B3X.rate.left}); break;
    case 'takeover': if(a.end===true) b3xTakeEnd(a.out); else b3xTake(a,now); break;
    case 'paint': {
      if(a.fx!=='crust-dome'&&(typeof vpDraw!=='function'||typeof VFXPAINT_DATA==='undefined'||!VFXPAINT_DATA[a.fx])) break;   // kfhdb4: crust-dome is drawn by b3xCrust (a translucent hollow golden-brown dome, normal blend), not a painted picture
      const H=b3gIsFoe(ctx.src)?60:b3gH(ctx.src),side=H*b3xClamp(a.h||1,.2,6);
      for(const p of (a.on==='floor'?[{x:288,y:300}]:b3gPts(a.on||'target',ctx))) B3X.paints.push({fx:a.fx,x:p.x+(a.dx||0),y:p.y+(a.dy||0),side,t0:now,dur:b3xClamp(a.dur||.5,.1,4),tint:a.tint||null,alpha:typeof a.alpha==='number'?b3xClamp(a.alpha,.05,1):null,rot:(a.rot||0)*Math.PI/180,back:a.back===true,flip:a.flip===true});   // snbpolish1: `alpha` (.05 to 1) makes a painted light see-through
      B3X.log.push({do:'paint',t:now,fx:a.fx,share:side/H}); break; }
  }
}
// The camera punch: b3Draw asks once a frame (after the sundae camera): null, or {z, fx, fy}.
function b3xCam(t) {
  const p=B3X.punch; if(!p) return null; const e=t-p.t0; if(e<0) return null; let k;
  if(e<p.inn) k=b3xBack(e/p.inn); else if(e<p.inn+p.hold) k=1; else { const q=(e-p.inn-p.hold)/p.out; if(q>=1) { B3X.punch=null; return null; } k=1-b3gEase(q); }
  const z=1+(p.z-1)*k; return Math.abs(z-1)<.0005?null:{z,fx:p.fx,fy:p.fy};
}
// Over everything on the field (b3Draw's last step): the impact frame, timed on real seconds so it also shows through a beat.
function b3xDrawOver(t) {
  const m=B3X.impact;
  if(m&&B3X.wall-m.w0<m.dur) { gfx.save(); gfx.setTransform(BS,0,0,BS,0,0); gfx.globalAlpha=1;
    if(m.style==='invert') { gfx.globalCompositeOperation='difference'; gfx.fillStyle='#ffffff'; } else gfx.fillStyle=m.color||(m.style==='white'?'#ffffff':'#0b0d12');
    gfx.fillRect(0,0,576,324); gfx.restore(); }
}
// kfhdb4 (Tom 12-10 17:27, Five-Hundred-Degree Boule's golden crust): a hollow dome round one family member, toasted amber-gold and crust-brown at the rim with a few scored-crust marks, a see-through inside
// (alpha .15), normal blend and no white, so the person stays fully readable. It grows in over the first quarter, holds, and thins away over the last third.
function b3xCrust(p,u) {
  const k=u<.22?b3xBack(u/.22):1,al=u>.68?Math.max(0,(1-u)/.32):1,rx=p.side*.36*k,ry=p.side*.6*k; if(rx<1) return;
  gfx.save(); gfx.translate(p.x,p.y); gfx.globalAlpha=al; gfx.globalCompositeOperation='source-over';
  const g=gfx.createRadialGradient(0,0,ry*.2,0,0,ry); g.addColorStop(0,'rgba(242,184,75,0)'); g.addColorStop(.8,'rgba(222,150,52,.10)'); g.addColorStop(1,'rgba(176,104,38,.18)');
  gfx.beginPath(); gfx.ellipse(0,0,rx,ry,0,0,Math.PI*2); gfx.fillStyle=g; gfx.fill();
  const r=gfx.createLinearGradient(-rx,-ry,rx,ry); r.addColorStop(0,'#f0b648'); r.addColorStop(.5,'#c9822f'); r.addColorStop(1,'#8a5222');
  gfx.lineWidth=Math.max(2,p.side*.034); gfx.strokeStyle=r; gfx.stroke();
  gfx.lineWidth=Math.max(1.2,p.side*.02); gfx.strokeStyle='rgba(120,72,28,.8)'; gfx.lineCap='round';
  for(const m of [[-.62,-.55],[.1,-.97],[.7,-.45],[-.85,.2],[.8,.35],[-.3,.95]]) { const a0=Math.atan2(m[1]*ry,m[0]*rx),x0=Math.cos(a0)*rx,y0=Math.sin(a0)*ry,x1=x0*.86,y1=y0*.86+ry*.07; gfx.beginPath(); gfx.moveTo(x0*1.02,y0*1.02); gfx.lineTo(x1,y1); gfx.stroke(); }
  gfx.restore();
}
function b3xDrawPaints(t,back) {
  if(!B3X.paints.length) return;
  for(const p of B3X.paints) { if(!!p.back!==!!back) continue; const u=(t-p.t0)/p.dur; if(u<0||u>=1) continue;
    try { if(p.fx==='crust-dome') { b3xCrust(p,u); continue; }
      if(vpDraw(gfx,p.fx,p.x,p.y,p.side,u,{tint:p.tint,rot:p.rot,flip:p.flip,alpha:p.alpha==null?undefined:p.alpha})&&B3X.tap) { gfx.save(); gfx.translate(p.x,p.y); b3xTap('paint:'+p.fx,{w:p.side,h:p.side},false); gfx.restore(); } } catch(e) {} }
}
// The part of the 576 x 324 field the screen really shows: where the field is wider or taller than its box the sides or the top are cut off (at 951 x 648 about 50 units each side), so
// lettering is kept inside what is seen, not inside the whole field. A page with no battle screen (the Workbench preview) shows the whole field.
function b3xView() {
  try { const cv=document.getElementById('battle-canvas'),st=cv&&cv.parentNode; if(st) { const c=cv.getBoundingClientRect(),b=st.getBoundingClientRect();
    if(c.width>4&&c.height>4&&b.width>4&&b.height>4) return {l:Math.max(0,(b.left-c.left)/c.width*576),r:Math.min(576,(b.right-c.left)/c.width*576),t:Math.max(0,(b.top-c.top)/c.height*324),b:Math.min(324,(b.bottom-c.top)/c.height*324)}; } } catch(e) {}
  return {l:0,r:576,t:0,b:324};
}
// Storybook lettering for a words step (`style: story`): the Capstone banner's face and ink outline, popped in over 0.16 s, tilted a little, kept on the screen.
function b3xStoryWord(w,e,life) {
  const px=10+w.sc*6,k=.5+.5*b3xBack(e/.16),al=e>life-.2?Math.max(0,(life-e)/.2):1;
  gfx.save(); gfx.font='italic 900 '+px+'px Fraunces, Georgia, serif'; const half=gfx.measureText(w.text).width/2+8,V=b3xView(),mid=(V.l+V.r)/2;
  const x=b3xClamp(w.x,Math.min(mid,V.l+half),Math.max(mid,V.r-half)),y=b3xClamp(w.y,V.t+px,V.b-px); B3X.word={x,y,half,l:V.l,r:V.r};
  gfx.globalAlpha=al; gfx.translate(x,y); gfx.rotate(-.07); gfx.scale(k,k);
  gfx.textAlign='center'; gfx.textBaseline='middle'; gfx.lineJoin='round'; gfx.strokeStyle='#3A2618'; gfx.lineWidth=Math.max(3,Math.round(px*.2)); gfx.strokeText(w.text,0,0); gfx.fillStyle=w.color; gfx.fillText(w.text,0,0);
  gfx.restore();
}
// The takeover. The panels are faded by a class on #b3-app (b3-deck.css, .b3x-take); the damage numbers and callouts stay. On a phone held upright the field is a band at the top of the
// screen, so it slides to the middle of the black screen (the dark above and below is the letterbox); where the field fills the screen two bars close in instead.
function b3xTake(a,now) {
  const sec=b3xClamp(a.in||.25,.05,1),bars=b3xClamp(a.bars==null?.1:a.bars,0,.2);
  B3X.take={t0:now,until:B3X.wall+14,bars,sting:a.sting||null}; B3X.log.push({do:'takeover',t:now,bars});
  try { const app=document.getElementById('b3-app'),cv=document.getElementById('battle-canvas'),st=cv&&cv.parentNode;
    if(app&&st) { const sr=st.getBoundingClientRect(),ar=app.getBoundingClientRect(),tall=sr.height<ar.height*.6;
      let w=document.getElementById('b3x-take'); if(!w) { w=document.createElement('div'); w.id='b3x-take'; w.innerHTML='<i></i><i></i>'; app.appendChild(w); }
      w.style.cssText='left:'+(sr.left-ar.left)+'px;top:'+(sr.top-ar.top)+'px;width:'+sr.width+'px;height:'+sr.height+'px';
      app.style.setProperty('--b3x-sec',sec+'s'); app.style.setProperty('--b3x-dy',tall?Math.round((ar.height-sr.height)/2-(sr.top-ar.top))+'px':'0px'); app.style.setProperty('--b3x-bar',tall?'0px':Math.round(sr.height*bars)+'px');
      B3X.take.tall=tall; void app.offsetWidth; app.classList.remove('b3x-out'); app.classList.add('b3x-take'); } } catch(e) {}
  if(a.sting) { let ok=false; try { if(typeof mcMoveMusic==='function'&&typeof MC_TRACKS!=='undefined'&&MC_TRACKS[a.sting]) { ok=true; const go=k=>{ if(mcMoveMusic(a.sting,true)||k>=8) return; b3After(.25,()=>go(k+1)); }; go(0); } } catch(e) {} if(!ok) b3Sfx('banner'); }   // a jingle that is not made yet: the banner sound, so the moment is never silent
}
function b3xTakeEnd(out) {
  const T=B3X.take; if(!T) return; B3X.take=null;
  try { const app=document.getElementById('b3-app'); if(app) { app.style.setProperty('--b3x-sec',b3xClamp(out||.3,.05,1)+'s'); app.classList.add('b3x-out'); app.classList.remove('b3x-take'); setTimeout(()=>{ if(!B3X.take) app.classList.remove('b3x-out'); },1100); } } catch(e) {}
  try { if(T.sting&&typeof mcMoveMusic==='function') mcMoveMusic(null,false); } catch(e) {}
}
const b3xTakeOn=()=>!!B3X.take;
// A move starts: its painted effects are asked for (a picture not loaded draws nothing), and the run notes the kit's clock so its extra seconds can be read at the end.
function b3xBegin(steps,run) { try { run.x0=B3X.extra; if(typeof vpPreload==='function') vpPreload(steps.filter(s=>s.do==='paint'&&s.fx).map(s=>s.fx),steps.filter(s=>s.do==='paint'&&s.fx&&s.tint).map(s=>({id:s.fx,hex:s.tint}))); } catch(e) {} }
// A move ends: nothing of the kit outlives it (the clock runs at full speed again, the panels come back).
function b3xEnd() { B3X.rate=null; B3X.impact=null; B3X.punch=null; if(B3X.take) b3xTakeEnd(.3); }
function b3xReset() { B3X.rate=null; B3X.impact=null; B3X.punch=null; B3X.paints=[]; B3X.log=[]; if(B3X.take) b3xTakeEnd(.05); try { const app=document.getElementById('b3-app'); if(app) app.classList.remove('b3x-take','b3x-out'); } catch(e) {} }
// The real seconds a row's holds and slow motion add to its clock length (the same sum tools/polish/lint.py makes from the move file).
function b3xExtraOf(R) { let x=0; for(const s of [].concat((R&&R.steps)||[],(R&&R.setpiece&&R.setpiece.steps)||[])) { if(s.do==='beat') x+=b3xClamp(s.sec||.3,.04,1.2); else if(s.do==='slow') x+=b3xClamp(s.sec||.5,.1,1.5)*(1-b3xClamp(s.rate||.3,.1,.9)); } return x; }
// The polish recorder (tools/polish/record.py) sets B3X.tap to a list: every stage picture and pink box drawn is noted with where it is and how big it shows on the field (576 x 324 units), zoom included.
function b3xTap(name,sz,pink) { try { const m=gfx.getTransform(),k=Math.hypot(m.a,m.b)/BS; B3X.tap.push({k:name,t:B3P.t,x:m.e/BS,y:m.f/BS,w:sz.w*k,h:sz.h*k,pink:!!pink}); } catch(e) {} }
