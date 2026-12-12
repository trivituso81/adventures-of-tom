'use strict';
// engine/b3-spec.js (movebench3, 2026-11-26): the one table of what the game plays for each animation (claude/movebench-plan.md section b).
// data/move-specs.js (written by tools/movebench/bundle.py from data/moves/*.json) fills MOVE_SPECS: for each Guide animation id, the `live` part of its file.
//   msLive(id)   what the game plays for that animation, or null (null means the defaults: nothing here, nothing waits)
//   msSet(id, live)   puts a spec in the table for this page only (the preview plays a draft this way; null puts the file's own back); nothing is saved
//   msReset()   puts every file's own back
// movebench4: the engine reads the timing and the effects from this table (engine/b3-vfx.js, engine/b3-play.js, engine/b3-stage.js, engine/b3-clips.js through msTiming and msEffects below). Phases 8 and 12 move the stage and the clips onto it,
// each under tools/movebench/golden_test.py.
// movebench12: which video an animation plays is the spec's `body` (msClipOf, msMotion, msPairOf, msCutOf, msAnimOf, msStateClip, msWindClip below): a move, an attack, a wind-up ('wind:<monster>:<act>') or a body state ('body:<owner>:<state>').
const MS={by:Object.assign({},typeof MOVE_SPECS!=='undefined'?MOVE_SPECS:{}),n:typeof MOVE_SPECS!=='undefined'?Object.keys(MOVE_SPECS).length:0};
function msLive(id) { const s=MS.by[String(id)]; return s?s:null; }
function msSet(id,live) {
  id=String(id);
  if(live==null) { if(typeof MOVE_SPECS!=='undefined'&&MOVE_SPECS[id]) MS.by[id]=MOVE_SPECS[id]; else delete MS.by[id]; return msLive(id); }
  MS.by[id]=live; return live;
}
function msReset() { MS.by=Object.assign({},typeof MOVE_SPECS!=='undefined'?MOVE_SPECS:{}); return MS.n; }

// ---------- what a fight asks of a spec (movebench4) ----------
// The spec's id of the move a beat plays: 'move:<skill id>' for a family move, 'act:<monster id>:<act id>' for a monster's attack. null for a beat that is not a move.
function msIdOf(head) {
  try {
    if(head&&head.t==='ruckusSpend'&&(head.kind==='double'||head.kind==='full')) return 'ruckus:'+head.kind;   // movebench15: the Super Tag Team spend beat has a spec of its own ('ruckus:double', 'ruckus:full')
    if(!head||head.t!=='act'||!head.id) return null;
    if(head.src&&head.src[0]==='f') { const u=typeof b3Unit==='function'&&typeof B3!=='undefined'&&B3.F?b3Unit(B3.F,head.src):null; return u&&u.id?'act:'+u.id+':'+head.id:null; }
    return 'move:'+head.id;
  } catch(e) { return null; }
}
const MS_DEFAULTS={hitStop:0,shake:0,approach:'auto',approachSec:.55,returnSec:.5,gap:.35};
// The timing the game plays for a move (section b.2 `timing`): every field, the spec's own or the default. A move with no spec (or no timing) plays all defaults, so nothing here can wait on anything.
function msTiming(head) {
  const s=msLive(msIdOf(head)),t=(s&&s.timing)||{},num=(v,d,lo,hi)=>typeof v==='number'&&isFinite(v)?Math.max(lo,Math.min(hi,v)):d;
  return {contact:t.contact==null?'auto':t.contact,noHit:!!t.noHit,impactMs:typeof t.impactMs==='number'&&isFinite(t.impactMs)?t.impactMs:null,
    hitStop:Math.round(num(t.hitStop,MS_DEFAULTS.hitStop,0,12)),shake:num(t.shake,MS_DEFAULTS.shake,0,12),approach:t.approach==='stay'||t.approach==='run'?t.approach:'auto',
    approachSec:num(t.approachSec,MS_DEFAULTS.approachSec,.2,1.2),returnSec:num(t.returnSec,MS_DEFAULTS.returnSec,.2,1.2),gap:num(t.gap,MS_DEFAULTS.gap,.15,.8)};
}
// The effects a move plays, in the spec's order, with the ones switched off left out: [{fx, at, on, params, sfx}] (an `at` of 'contact', `on` of 'auto' when the spec says nothing). [] for no spec.
function msEffects(head) {
  const s=msLive(msIdOf(head)); if(!s||!Array.isArray(s.effects)) return [];
  return s.effects.filter(e=>e&&typeof e.fx==='string'&&!e.off).map(e=>({fx:e.fx,at:e.at==null?'contact':e.at,on:e.on||'auto',params:e.params&&typeof e.params==='object'?e.params:null,sfx:e.sfx||null}));
}

// ---------- the stage of a move (movebench8) ----------
// A move is staged when its spec has a `stage` section. msStageRow answers the row engine/b3-stage.js plays, built from the spec: {body:{clip,marks,hand}, budget, hit, late, steps, lasting, setpiece, assets}.
// `hit` is the mark or step id of timing.contact; a move with no hit of its own (timing.noHit) shows its results at that moment, which is hit 'late' with `late` naming it.
// The row is kept for as long as the spec object is the same one, so msSet (a draft in the preview) makes a new one. null for a move with no stage.
// movefile1: a spec may also carry `assembly`, the same move made of parts (docs/MOVE_FILES.md): assembly.parts (one action of one video each, in play order), assembly.timing (approachSec, returnSec, hits: the moment of each hit),
// assembly.stage (steps, setpiece, objects) and `assembling` (stand-ins in the Workbench and the Battle Lab for what is not made yet). msStageRow answers that row while it can play (every clip and picture baked, or stand-ins
// allowed) and otherwise the plain row above it, so a move whose clips are not made yet plays what it played before.
const MS_ROWS=new WeakMap();
function msAssemblyRow(s) {
  const A=s.assembly; if(!A) return null;
  if(A.nobody===true&&(!Array.isArray(A.parts)||!A.parts.length)) {   // tomanswers1: a staged moment with no body video of its own (Sugar Kick's glow, the Caramelized Crust shards, the Sparklers starburst): the stage steps play on the stand-in of the budget, the mover stays on his idle video
    const st=A.stage||{},at=A.timing||{};
    return {body:{clip:null,marks:{},hand:null,cut:null},nobody:true,hitsAt:Array.isArray(at.hits)&&at.hits.length?at.hits:null,assembling:false,timing:at,budget:typeof A.budget==='number'&&A.budget>0?A.budget:1,steps:st.steps||null,lasting:st.lasting||null,guests:null,setpiece:null,assets:st.objects||{},anchors:st.anchors||null};
  }
  if(!Array.isArray(A.parts)||!A.parts.length) return null;
  const st=A.stage||{},at=A.timing||{};
  const parts=A.parts.map(p=>({id:String(p.id),clip:msStr(p.clip)||null,marks:p.marks||{},budget:typeof p.budget==='number'&&p.budget>0?p.budget:1,at:p.at==='target'?'target':'home',plays:p.plays>1?Math.min(4,p.plays|0):1,start:typeof p.start==='number'?p.start:null,cut:p.cut||null,reverse:p.reverse===true,speed:typeof p.speed==='number'&&p.speed>=.25&&p.speed<=B3C_SPEEDMAX?p.speed:1,pad:typeof p.pad==='number'&&p.pad>=0&&p.pad<=.5?p.pad:null,lipsync:p.lipsync&&typeof p.lipsync==='object'?p.lipsync:null,talk:p.talk&&typeof p.talk==='object'&&msStr(p.talk.clip)?p.talk:null,life:p.life===false?false:null}));   // animpace1c: life false = a still Tom approved, no automatic life on this part   // studiowire1: talk = the mouth-open copy of the part's pictures (clip, line, at, sec, toggle)   // reservecard1: speed up to 13 (the pocket draw at 5.8x, its reverse at 12.8x), pad (the hold on the last picture), lipsync (a part of two stills that follow a spoken line)
  return {body:{clip:parts[0].clip,marks:{},hand:(s.body&&s.body.hand)||null,cut:null},parts,life:A.life===false?false:null,hit:typeof at.late==='string'&&at.late?'late':undefined,late:typeof at.late==='string'&&at.late?at.late:undefined,hitsAt:Array.isArray(at.hits)&&at.hits.length?at.hits:null,assembling:A.assembling!==false,timing:at,budget:typeof A.budget==='number'?A.budget:3,steps:st.steps||null,lasting:st.lasting||null,guests:st.guests||null,setpiece:st.setpiece||null,assets:st.objects||{},anchors:st.anchors||null};   // candystagea: an assembly may carry the lasting things of its status (the glow on the one who got the buff) and a guest (Ms. Cathy)
}
// cozyrosie2: the part of a move that waits for the next turn (the `later` op: Lamby Launch's tackle) can be an assembly of its own: `assembly.later` has the same
// shape as `assembly` (parts, timing, stage). msLaterRow answers its row, or null when the spec has none or it is not baked.
function msLaterRow(sid) {
  const s=msLive('move:'+sid); if(!s||!s.assembly||!s.assembly.later) return null;
  const k=s.assembly.later; let R=MS_ROWS.get(k); if(!R) { R=msAssemblyRow({assembly:k,body:s.body}); if(!R) return null; MS_ROWS.set(k,R); }
  return typeof b3gDefined==='function'&&b3gDefined(R)?R:null;
}
// tomanswers1: the moments a move's effects set off on their own (a counter, a Quirk's answer, a splash, a shield's shards) are `assembly.on['<kind>:<id>']`, each the same shape as `assembly` (parts or `nobody`, timing, stage):
// react:<status or Quirk id> (the answer plays as a move of its own inside the monster's turn), passive:<Quirk id> (the Quirk's pill, then its hit) and via:<status or Quirk id> (a splash the listener set off).
// msOnRow answers {R, id (the move that holds it), name} or null when no spec has the key or it is not baked, so what is not made yet plays what it played before.
function msOnRow(key) {
  for(const id in MS.by) { const s=MS.by[id],k=s&&s.assembly&&s.assembly.on&&s.assembly.on[key]; if(!k||id.slice(0,5)!=='move:') continue;
    let R=MS_ROWS.get(k); if(!R) { R=msAssemblyRow({assembly:k,body:s.body}); if(!R) continue; MS_ROWS.set(k,R); }
    if(typeof b3gDefined==='function'&&b3gDefined(R)) return {R,id:id.slice(5),name:typeof k.name==='string'?k.name:null}; }
  return null;
}
// every row of a move's `on` section (b3gWarmMove loads their clips and pictures while the move is read)
function msOnRowsOf(mid) { const s=msLive('move:'+mid),O=s&&s.assembly&&s.assembly.on,out=[]; if(O) for(const key in O) { const r=msOnRow(key); if(r&&r.id===mid) out.push(r.R); } return out; }
function msStageRow(id) {
  const base=msStageRow0(id); if(!base) return null;
  const alt=base.alt; return alt&&typeof b3gDefined==='function'&&b3gDefined(alt)?alt:base;
}
function msStageRow0(id) {
  const s=msLive(id); if(!s||!s.stage) return null;
  let R=MS_ROWS.get(s); if(R) return R;
  const b=s.body||{},t=s.timing||{},st=s.stage,c=t.contact,name=c&&typeof c==='object'?(c.mark||c.step||null):null;
  const nobody=id.slice(0,7)==='ruckus:';   // movebench15: the Super Tag Team has no body video of its own (each member plays their own move), so its stage runs on a stand-in of its budget (1 s unless the spec says)
  R={body:{clip:b.clip||null,marks:b.marks||{},hand:b.hand||null,cut:msCutOf(id)},budget:typeof t.budget==='number'?t.budget:(nobody?1:3),steps:st.steps||null,lasting:st.lasting||null,setpiece:st.setpiece||null,assets:st.objects||{},anchors:st.anchors||null};
  if(nobody) R.nobody=true;
  if(name) { if(t.noHit) { R.hit='late'; R.late=name; } else R.hit=name; }
  const alt=msAssemblyRow(s); if(alt) R.alt=alt;
  if(alt&&alt.timing&&alt.timing.spark===false) R.timing={spark:false};   // polishloop7c: while the assembly's clips are not baked (an animatic), the stand-in row keeps the move's own hit look: no square burst when the assembly turns it off (rule E36)
  MS_ROWS.set(s,R); return R;
}
// The spec ids that have a stage, in the table's order.
function msStagedIds() { const out=[]; for(const id in MS.by) if(MS.by[id]&&MS.by[id].stage&&id.slice(0,5)==='move:') out.push(id); return out; }

// ---------- the answer of a move (movebench11) ----------
// A move that answers a hit (a ward, a counter) has `answer: {clip, effects}`: the counter video (null until it is made) and the library effects that play with it, timed from the answer's start (an `at` of 'contact'
// is the start). null when the spec has none or both are empty. engine/b3-stage.js plays it on the react or intercept beat of the move's status.
function msAnswer(id) {
  const s=msLive(id),a=s&&s.answer; if(!a||typeof a!=='object') return null;
  const clip=typeof a.clip==='string'&&a.clip?a.clip:null,E=(Array.isArray(a.effects)?a.effects:[]).filter(e=>e&&typeof e.fx==='string'&&!e.off).map(e=>({fx:e.fx,at:e.at==null?'contact':e.at,on:e.on||'auto',params:e.params&&typeof e.params==='object'?e.params:null,sfx:e.sfx||null}));
  return clip||E.length?{clip,effects:E,lipsync:clip&&a.lipsync&&typeof a.lipsync==='object'?a.lipsync:null}:null;   // polishloop5: a counter's mouth (two stills on the line)
}

// ---------- which video plays (movebench12) ----------
// The `body` of a spec (section b.2): clip (the video's id in data/clips/), motion (strike, cast, throw or give: the default motion while there is no clip), pair ({with, clip}: a two-person video), cut (the recipe of the Cut tab, see engine/b3-clips.js b3cCut), sound ({at: picture, sfx}) and until (the baked video a move plays while its `clip` is not baked yet, or, for a staged move, while its stage is not ready: so a move keeps the video it had until the new one is made). Nothing here ever waits: no spec, no body or
// a clip that is not baked answer null and the game plays the default motion or the stand-in, as before.
const MS_MOTIONS=['strike','cast','throw','give'];
function msBodyOf(id) { const s=msLive(id),b=s&&s.body; return b&&typeof b==='object'?b:null; }
const msStr=v=>typeof v==='string'&&v?v:null;
// The clip an animation plays on its own (not through a stage row). A staged move (it has a `stage`) plays its clip inside its stage when the stage is ready (engine/b3-stage.js); when it is not ready it plays `until`, the
// video it played before its stage was made, or nothing (the default motion). Any other animation plays its own `clip` when baked, else `until` when that is baked, else the clip's name (null when it has none).
function msClipOf(id) {
  const b=msBodyOf(id); if(!b) return null;
  const c=msStr(b.clip),u=msStr(b.until),have=typeof BCLIPS!=='undefined'?BCLIPS:{},s=msLive(id);
  if(s.stage) return u;
  return c&&have[c]?c:u&&have[u]?u:c;
}
function msMotion(id) { const b=msBodyOf(id),m=b&&b.motion; return MS_MOTIONS.includes(m)?m:null; }
function msPairOf(id) { const b=msBodyOf(id),p=b&&b.pair; return p&&typeof p==='object'&&msStr(p.with)&&msStr(p.clip)?{with:p.with,clip:p.clip}:null; }
// cutdraft1: the cut of a body (engine/b3-clips.js b3cCut): the Cut tab's recipe, checked so a bad one is the whole clip instead of a broken move. null for none or a recipe the engine cannot read.
function msCutOf(id) {
  const b=msBodyOf(id),k=b&&b.cut; if(!k||typeof k!=='object'||!Array.isArray(k.parts)||!k.parts.length) return null;
  const I=Number.isInteger; if(!I(k.n)||!I(k.lo)||!I(k.hi)||k.lo<0||k.hi<k.lo||k.hi>=k.n||(k.hit!=null&&!I(k.hit))) return null;
  let nxt=0; for(const p of k.parts) { if(!p||!I(p.from)||!I(p.to)||p.from!==nxt||p.to<p.from||p.to>=k.n||typeof p.speed!=='number'||!(p.speed>=.25&&p.speed<=4)||!I(p.hold)||p.hold<0||p.hold>60) return null; nxt=p.to+1; }
  return nxt===k.n?{n:k.n,lo:k.lo,hi:k.hi,hit:k.hit==null?null:k.hit,parts:k.parts.map(p=>({from:p.from,to:p.to,speed:p.speed,hold:p.hold,del:!!p.del}))}:null;
}
// What a move beat plays (what the row's `anim` was): {kind:'clip', clip, pair, sound, cut, own}, or null when the animation has no clip. `own` is the clip the move's own `clip` names (the pair video is separate).
function msAnimOf(head) {
  const id=head&&head.via==='ruckus'?null:msIdOf(head); if(!id) return null;   // a Super Tag Team move plays its default motion, as it always did
  const clip=msClipOf(id); if(!clip) return null;
  const b=msBodyOf(id),sn=b&&b.sound&&typeof b.sound==='object'&&msStr(b.sound.sfx)&&typeof b.sound.at==='number'?b.sound:null;
  return {kind:'clip',clip,pair:msPairOf(id),sound:sn,cut:msCutOf(id)};
}
// The default motion a move plays while it has no clip: its `motion`, else null (the caller says strike).
const msShapeOf=skillId=>msMotion('move:'+skillId);
// A body state's clip id (data/clips): the owner's idle, hit, guard... or null.
const msStateClip=(owner,state)=>msClipOf('body:'+owner+':'+state);
// The wind-up clip of a monster's act that charges ('wind:<monster>:<act>'), or null.
const msWindClip=(foeId,actId)=>msClipOf('wind:'+foeId+':'+actId);
// The body states of an owner that have a clip, {state: clip id}, in the table's order.
function msStatesOf(owner) { const out={},pre='body:'+owner+':'; for(const id in MS.by) if(id.slice(0,pre.length)===pre) { const c=msStr(MS.by[id]&&MS.by[id].body&&MS.by[id].body.clip); if(c) out[id.slice(pre.length)]=c; } return out; }
// The spec ids of the body states, in the table's order (the workbench and the golden list them).
function msStateIds() { const out=[]; for(const id in MS.by) if(id.slice(0,5)==='body:'&&MS.by[id]&&MS.by[id].body&&MS.by[id].body.clip) out.push(id); return out; }
