'use strict';
// engine/b3-clips.js — Battle 3 video clips (stage 8, architecture 2.7). Drawing only: nothing here changes the fight.
// Which clip shows which body state, and which clip a move, an act or a wind-up plays, is the animation's spec (data/moves/*.json, engine/b3-spec.js: msStateClip, msAnimOf, msWindClip; movebench12).
// The clips themselves are defined by engine/clips.js (bclipDefine) and loaded as lazy atlases (engine/painted.js).
//
// Memory (architecture risk 7, docs/BATTLE3.md "Clips"): a clip's picture is about 10 MB once decoded, so a fight keeps only the idle
// loops loaded for the whole fight (b3cWanted). Every other clip is asked for the moment it is about to be needed (b3cWant) and is
// released a few seconds after its last picture (engine/painted.js paintedTick). A move waits up to 2.5 s for its clip, then plays its
// default animation instead; a body state with no loaded clip shows the painted frame.
const B3C={need:new Map(),peak:0,waitMax:2.5,waitAsm:8,over:null,gs:{}};   // polishloop6e: waitAsm, the most a move made of parts waits for its clips (Konami Code loads seven at once; at 2.5 s the test fight played it without them)
const B3C_KEEP=4500;   // ms a clip stays wanted after it was last asked for

// wanproof: a fight may carry its own clips on top of the body specs (msStateClip) (B3C.over={F, map:{owner:{state:id}}}, set by the Lab row
// PROOF: GRACE'S GUARD (VIDEO), engine/b3-lab.js). Only for that one fight.
function b3cOver(owner) { const O=B3C.over; return O&&typeof B3!=='undefined'&&B3.active&&B3.F===O.F?O.map[owner]||null:null; }
// The clip id for an owner (a family member's or a monster's id) in a state, or null.
// levelup1: `levelup` is a standard state beside victory (B3_STD_STATES, data/b3-clips.js); body:<owner>:levelup has no spec until that person's video is made, so this answers null and the level-up turn keeps the idle loop and the glow.
// gbfopenc, stdanim3: a fighter whose main Vibe has its own clip for a state (B3C_VIBE_STATE, data/b3-clips.js, Vibe id to {state: clip id}) plays it in place of the owner's body spec clip for that state.
// A state the Vibe has no clip for (and every other Vibe of the same person) stays as the owner's body specs say.
function b3cVibeState(owner,state) { if(typeof B3==='undefined'||!B3.active||!B3.F||typeof B3C_VIBE_STATE==='undefined') return null; const u=B3.F.units.find(x=>x.id===owner&&x.side==='party'); const V=u&&B3C_VIBE_STATE[u.vibe]; const id=V&&V[state]; return id&&BCLIPS[id]?id:null; }
function b3cOf(owner,state) { const V=b3cOver(owner),id=(V&&V[state])||b3cVibeState(owner,state)||msStateClip(owner,state)||b3cVictoryFallback(owner,state); return id&&BCLIPS[id]?id:null; }
// levelupswap1 (Tom 2026-12-05 23:05: "move all the current victory animations into the level up animations ... then we should just redo all the victory animations to be generic proud stances"): the nine old
// victory videos are the levelup clips now. Until a person's new proud stance is baked (their id is in B3_VICTORY_WAITING, data/b3-clips.js) their victory state, and so the Capstone banner picture (capvictory1), shows their levelup clip.
// The session that bakes the ninth new victory deletes this function, the list, the b3cStateCut line and the test's fallback check.
function b3cVictoryFallback(owner,state) { return state==='victory'&&typeof B3_VICTORY_WAITING!=='undefined'&&B3_VICTORY_WAITING.includes(owner)?msStateClip(owner,'levelup'):null; }
const b3cVictoryWaiting=owner=>!!b3cVictoryFallback(owner,'victory')&&!msStateClip(owner,'victory');
// cutdraft1 (Tom 2026-11-30: "i should be able to preview something immediately after editing it"): a spec may cut a clip (`body.cut`, the recipe the Cut tab of the Battle Guide builds):
//   {n, lo, hi, hit, parts:[{from,to,speed,hold,name,del}]}  n is how many pictures the clip had when the cut was made, lo and hi the first and last picture kept, parts cover 0..n-1 one after
//   the other (speed 0.5 to 3 plays the part's pictures slower or faster, hold repeats the part's last picture that many times, del drops the part), hit the picture the hit lands on (absent: the clip's own).
// The cut clip is a view that shares the pictures (cached on the clip), so every user of a clip (a move, a state, a wind-up) draws the same pictures and the same length. A cut of another picture count
// than the clip has now (a new take was put in the game) or one that keeps every picture in order answers the clip itself. This is the ONE arithmetic: battle-guide.html edSeqOf is a copy of
// b3cCutSeq, and tools/movebench/cut_golden.json holds the cases both must give word for word.
function b3cCutSeq(K) {
  const seq=[];
  for(const p of K.parts) {
    if(p.del) continue;
    const a=Math.max(p.from,K.lo),b=Math.min(p.to,K.hi); if(a>b) continue;
    const cnt=b-a+1,m=Math.max(1,Math.floor(cnt/p.speed+0.5));
    for(let j=0;j<m;j++) seq.push(a+Math.min(cnt-1,Math.floor(j*p.speed)));
    for(let h=0;h<p.hold;h++) seq.push(seq[seq.length-1]);
  }
  return seq;
}
// How long one picture plays when the cut changes the speed or repeats one: the clip's average (the Cut tab says the same, ED.tick).
const b3cCutTick=C=>C.n>1?Math.max(16,Math.round((C.ms[C.n-1]-C.ms[0])/(C.n-1))):66;
function b3cCut(C,K) {
  if(!C||!K||K.n!==C.n||!Array.isArray(K.parts)) return C;
  const key=JSON.stringify(K),cache=C._tr||(C._tr={}); if(cache[key]) return cache[key];
  const seq=b3cCutSeq(K);
  if(seq.length<2||seq.some(i=>!(i>=0&&i<C.n))||(seq.length===C.n&&seq.every((v,i)=>v===i))) return cache[key]=C;
  const tick=b3cCutTick(C),ms=[],m0=C.ms[seq[0]];
  for(let k=0;k<seq.length;k++) ms.push(k===0?0:ms[k-1]+(seq[k]===seq[k-1]+1?C.ms[seq[k]]-C.ms[seq[k-1]]:tick));   // a picture that follows its own at normal speed keeps its own spacing (a cut that only trims changes no time)
  const last=seq[seq.length-1],dLast=last+1<C.n?C.ms[last+1]-C.ms[last]:Math.max(1,C.dur-C.ms[last]);
  // where an original picture number is in the cut: its first place, the nearest kept picture when it was cut away, the first picture before the first kept one, the last after the last
  const kept=[],pmap=[]; seq.forEach((v,k)=>{ if(kept[v]==null) kept[v]=k; });
  const have=[]; for(let i=0;i<C.n;i++) if(kept[i]!=null) have.push(i);
  for(let i=0;i<C.n;i++) { if(kept[i]!=null) { pmap.push(kept[i]); continue; }
    if(i>have[have.length-1]) { pmap.push(seq.length-1); continue; }
    let best=have[0]; for(const h of have) if(Math.abs(h-i)<Math.abs(best-i)) best=h; pmap.push(kept[best]); }
  const V=Object.assign({},C,{n:seq.length,ms,frames:seq.map(i=>C.frames[i]),dur:ms[ms.length-1]+dLast,cut:K,seq,pmap,_tr:null,_sp:null,_rev:null});
  V.impact=K.hit!=null&&seq.includes(K.hit)?seq.indexOf(K.hit):C.impact==null?null:pmap[Math.max(0,Math.min(C.n-1,C.impact))];
  if(C.rise!=null) V.rise=pmap[Math.max(0,Math.min(C.n-1,C.rise))]; if(C.lower!=null) V.lower=pmap[Math.max(0,Math.min(C.n-1,C.lower))];
  return cache[key]=V;
}
// ownclips1: a clip played backward (a part with reverse:true: the lollipop going back into the pocket is the pocket clip run in reverse). Same pictures, last to first,
// each held as long as it was held going forward; no hit and no rise or lower of its own. The same object comes back for the same clip.
// revbug1 (2026-12-11, card c-revbug1): every view (backward, cut) starts with empty caches of its own (_sp, _tr, _rev). A view that kept its clip's speed cache answered b3cSpeed with the
// FORWARD, uncut view whenever a forward part of the same clip had already run at exactly that speed, so a backward part at its forward part's speed played forward.
function b3cRev(C) {
  if(!C||C.standIn) return C; if(C._rev) return C._rev;
  const n=C.n,d=[]; for(let i=0;i<n;i++) d.push(i+1<n?C.ms[i+1]-C.ms[i]:Math.max(1,C.dur-C.ms[i]));
  const ms=[0],seq=[]; for(let k=0;k<n;k++) seq.push(n-1-k);
  for(let k=1;k<n;k++) ms.push(ms[k-1]+d[seq[k-1]]);
  const V=Object.assign({},C,{frames:seq.map(i=>C.frames[i]),ms,dur:ms[n-1]+d[seq[n-1]],impact:null,rise:null,lower:null,seq,pmap:seq.slice().reverse(),_tr:null,_rev:null,_sp:null,rev:true});
  return C._rev=V;
}
// partsflow4: a part's play speed (parts[].speed of an assembly, 0.25 to 13, 1 is the clip as baked). A view of the clip with every picture held 1/speed as long (the same pictures, so no new
// video and no rebake); a speed under .75 holds each picture longer than the 15 a second the part clips are cut at, which the Assemble step says and offers a free recut for (tools/guidegen/recut.py).
// reservecard1 (Tom's Reserve Card Flex): the top is 13, not 4: the pocket draw plays at 5.8x and its reverse at 12.8x. A part that fast must still show at least 8 pictures a second after the speed
// (pictures per second of the clip times the speed; B3C_MINPPS), which the move's checks measure (tools/movebench/reservecard_test.py).
const B3C_SPEEDMAX=13,B3C_MINPPS=8;
function b3cSpeed(C,s) {
  if(!C||C.standIn||typeof s!=='number'||!(s>=.25&&s<=B3C_SPEEDMAX)||s===1) return C;
  const cache=C._sp||(C._sp={}); if(cache[s]) return cache[s];
  const V=Object.assign({},C,{ms:C.ms.map(v=>Math.round(v/s)),dur:Math.max(1,Math.round(C.dur/s)),speed:s,_sp:null,_tr:null,_rev:null});
  return cache[s]=V;
}
// reservecard1: lip-sync for a part whose clip is two still pictures, 0 closed mouth and 1 open (Reserve Card Flex: the tagline). Not a video: the game alternates the two pictures every
// `toggle` seconds (0.10) while the line plays and ends on the closed one. `env` is the loudness of the baked line, computed once at bake (data/lipsync.js, tools/clip-bake/lipsync_env.py): one 0 or 1
// per 0.05 s, 1 where the voice is loud; the mouth follows it but never changes faster than `toggle`. A line with no baked clip yet (speech synthesis) has no envelope: the mouth opens and
// closes on the fixed toggle for `sec` seconds. `hold` is how long the part lasts at least (the line's length when that is longer). Returns a view of the clip with the sequence in it
// (the same pictures, `seq` the picture numbers, `ms` when each shows), cached on the clip. The mouth is closed at the end: the last entry of the sequence is always picture 0.
// zoneone1 (card c-zoneone1): a line that is not baked yet (no envelope) can name the exact windows the mouth is open, `windows: [[from, to], ...]` seconds from the part's start (Zone One Blockade: Zone, One, on-, ly).
// The mouth is closed everywhere else and at the end; a baked line's envelope, when there is one, wins over the windows.
function b3cLipWin(W) {
  const seq=[0],ms=[0]; for(const w of W) { const a=Math.round(w[0]*1000),b=Math.round(w[1]*1000); if(a<=0) seq[0]=1; else { seq.push(1); ms.push(a); } seq.push(0); ms.push(b); }
  return {seq,ms,sec:ms[ms.length-1]/1000};
}
function b3cLipSeq(spec,line) {
  if((spec.force===true||!(line&&Array.isArray(line.env)))&&Array.isArray(spec.windows)&&spec.windows.length) return b3cLipWin(spec.windows);   // bbfix1: `force` makes the windows win over a baked line's envelope (a long steady open mouth on a computer voice's envelope reads as one open mouth, not words)
  const T=Math.max(.04,spec.toggle||.1),sec=Math.max(T,line&&line.sec||spec.sec||.5),env=line&&Array.isArray(line.env)?line.env:null,step=line&&line.step||.05;
  const seq=[],ms=[]; let open=false,t=0;
  const n=Math.ceil(sec/T-1e-6);
  for(let k=0;k<n;k++) {
    const at=k*T,w=Math.floor(at/step+1e-6),e=env?(w<env.length?env[w]:0):(k%2===0?1:0);   // polishloop3a: past the envelope's last loud window the voice has ended, so the mouth is closed (it used to stay open on the last window until the clip's end)   // the fixed toggle starts with the mouth open, as a line starts
    open=!!e; seq.push(open?1:0); ms.push(Math.round(at*1000));
  }
  if(seq.length===0||seq[seq.length-1]!==0) { seq.push(0); ms.push(Math.round(n*T*1000)); }   // ends closed
  // equal neighbours are one picture held longer (a mouth that stays open is not "toggled")
  const s2=[],m2=[]; for(let i=0;i<seq.length;i++) if(!s2.length||s2[s2.length-1]!==seq[i]) { s2.push(seq[i]); m2.push(ms[i]); }
  return {seq:s2,ms:m2,sec:m2[m2.length-1]/1000+T};
}
// studiowire1: a part that starts after its line did (Overhead-Bin Bag Bash: Tom says it at 0.15 s, the hold begins at 0.98 s) has `skip`, the seconds of the line already said when the part starts;
// the same mouth timeline, cut at that moment: the state the mouth is in at `skip`, then every change after it.
function b3cLipFrom(L,skip) {
  const k=Math.round((skip||0)*1000); if(k<=0) return L;
  let s0=0; for(let i=0;i<L.ms.length;i++) if(L.ms[i]<=k) s0=L.seq[i];
  const seq=[s0],ms=[0]; for(let i=0;i<L.ms.length;i++) if(L.ms[i]>k) { seq.push(L.seq[i]); ms.push(L.ms[i]-k); }
  if(seq[seq.length-1]!==0) { seq.push(0); ms.push(Math.max(ms[ms.length-1]+1,Math.round(L.sec*1000)-k)); }   // ends closed
  return {seq,ms,sec:Math.max(0,L.sec-skip)};
}
// studiowire1: the mouth on a video part. A part whose pictures were made with the mouth closed has a copy of the same pictures with the mouth open (`talk.clip`, the same number of pictures, baked from the same
// frames); while the line's mouth timeline says open, each picture is swapped for its copy. `offset` is the seconds from the line's start to the part's start (negative before the line starts); picture k shows at
// ms[k] after the part's start. The timeline is the lip-sync part's own (b3cLipSeq): the same loudness envelope, never changing faster than `toggle`, so the mouth of the video parts and of the hold agree.
// A part whose copy is missing or has another picture count plays as it is (closed). Returns a view of the clip with `talk: true`.
function b3cTalk(C,T,spec,line,offset) {
  if(!C||!T||C.standIn||T.standIn||T.n!==C.n||!C.frames||C.frames.length!==T.frames.length) return C;
  const L=b3cLipSeq(spec,line),openAt=ms=>{ if(ms<0||ms>=L.sec*1000) return false; let st=0; for(let i=0;i<L.ms.length;i++) if(L.ms[i]<=ms) st=L.seq[i]; return st===1; };
  const frames=C.frames.map((f,k)=>openAt(Math.round((offset||0)*1000)+C.ms[k])?T.frames[k]:f);
  return Object.assign({},C,{frames,talk:true,_sp:null,_tr:null,_rev:null});
}
function b3cLip(C,spec,line) {
  if(!C||C.standIn||C.n<2) return C;
  let L=b3cLipFrom(b3cLipSeq(spec,line),spec.skip); const dur=spec.trim===true?Math.round((spec.hold||0)*1000):Math.max(Math.round((spec.hold||0)*1000),Math.round(L.sec*1000));
  if(spec.trim===true) { const k=L.ms.findIndex(m=>m>=dur); if(k>0) L={seq:L.seq.slice(0,k),ms:L.ms.slice(0,k),sec:dur/1000}; }   // polishfix1: `trim` ends the part at `hold` while the line goes on (the next part carries the mouth on: Overweight Bag Bash's arms come down mid-line)
  const ms=L.ms.slice();
  return Object.assign({},C,{n:L.seq.length,ms,frames:L.seq.map(i=>C.frames[i]),dur,seq:L.seq,pmap:null,lip:true,_sp:null,_tr:null,_rev:null,impact:null,rise:null,lower:null});
}
// Where a picture number of the clip (a named moment's `pic`, a sound's `at`) is in the clip the game plays: the same number for a clip that was not cut.
const b3cPos=(C,pic)=>C&&C.pmap?C.pmap[Math.max(0,Math.min(C.pmap.length-1,pic))]:pic;
// The cut a body state's spec names.
const b3cStateCut=(owner,state)=>msCutOf('body:'+owner+':'+(state==='victory'&&b3cVictoryWaiting(owner)?'levelup':state));
// A guard clip (kind guard, wanproof; every fight since wanch1): the owner's guard comes up, holds and goes down from the one video.
function b3cGuardClip(u) { const id=b3cOf(u.id,'guard'),C=id&&BCLIPS[id]; return C&&C.kind==='guard'?b3cCut(C,b3cStateCut(u.id,'guard')):null; }
const b3cReady=id=>!!id&&!!BCLIPS[id]&&bclipReady(id);
// Ask for a clip to be loaded (and kept for a few seconds). True when the clip exists at all.
function b3cWant(id,ms) { if(!id||!BCLIPS[id]) return false; B3C.need.set(id,performance.now()+(ms||B3C_KEEP)); return true; }
// The clip of an owner's state if it is loaded now (asking for it either way), else null.
// tier0fix1 (Tom 2026-12-12 00:55: "chain ko1 (idle -> koa) directly into ko2 (koa -> kob) with ZERO hold/freeze gap between kneeling and collapsing to the floor"): a kit's knock-out clip is two
// bridges baked one after the other, and the first one holds the kneel for about half a second before the second starts. B3C_KO_JOIN (data/b3-clips.js, measured by tools/studio/ko_join.py) names the
// pictures that repeat the one before them; the clip is played without them, as a cut like the ones the Move Workbench saves. A cut Tom saved on the state itself wins.
function b3cKoJoin(C) {
  const J=C&&typeof B3C_KO_JOIN!=='undefined'?B3C_KO_JOIN[C.id]:null; if(!J||J.n!==C.n||!Array.isArray(J.drop)||!J.drop.length) return null;
  const parts=[]; let at=0;
  for(const [a,b] of J.drop) { if(!(a>at&&b>=a&&b<C.n-1)) return null; parts.push({from:at,to:a-1,speed:1,hold:0,del:false},{from:a,to:b,speed:1,hold:0,del:true}); at=b+1; }
  parts.push({from:at,to:C.n-1,speed:1,hold:0,del:false});
  return {n:C.n,lo:0,hi:C.n-1,hit:null,parts};
}
function b3cGet(owner,state,ms) { const id=b3cOf(owner,state); if(!id) return null; b3cWant(id,ms); if(!bclipReady(id)) return null; const C=BCLIPS[id],K=b3cStateCut(owner,state); return b3cCut(C,K&&K.n===C.n?K:state==='ko'?b3cKoJoin(C):K); }
// What the fight wants loaded right now (engine/clips.js bclipWanted): every fighter's idle loop, the guard video of whoever is guarding,
// plus what was asked for lately.
function b3cWanted() {
  const out=[]; if(!B3.active||!B3.F) return out;
  for(const u of B3.F.units) { for(const st of ['idle','guard','guardidle']) { const id=b3cOf(u.id,st); if(id&&(st==='idle'||(st==='guard'?BCLIPS[id].kind==='guard'&&b3cGuarding(u):b3cGuarding(u)))&&!out.includes(id)) out.push(id); } }
  // runwarm1 (Tom 2026-11-28: "he glides without using the running animation"): the run video was asked for only when the move began, and it is a big
  // picture (Tom's is 19 MB), so it was not ready during the half second he crosses and the idle video slid across instead. The run video of the
  // family member whose turn it is is loaded while the player chooses, one at a time.
  if(B3.actor&&B3.actor.side==='party') { const id=b3cOf(B3.actor.id,'run'); if(id&&BCLIPS[id]&&!out.includes(id)) out.push(id);
    const vc=b3cOf(B3.actor.id,'victory'); if(vc&&BCLIPS[vc]&&!out.includes(vc)) out.push(vc); }   // capvictory1: the victory video is the Capstone banner's picture, so it is loaded with the run while the player chooses (a small clip)
  const now=performance.now();
  for(const [id,until] of B3C.need) { if(until<now) B3C.need.delete(id); else if(!out.includes(id)) out.push(id); }
  return out;
}
// How many clip pictures are decoded right now (about 10 MB each). B3C.peak is the most seen this page load.
function b3cLoaded() { let n=0; for(const id in PAINTED) if(/^clip_/.test(id)&&PAINTED[id].img) n++; if(n>B3C.peak) B3C.peak=n; return n; }
setInterval(()=>{ try { if(typeof B3!=='undefined'&&B3.active) b3cLoaded(); } catch(e) {} },500);

// A clip's frame ms after its start: it plays once and holds its last picture.
const b3cOnce=(C,ms)=>bclipFrameAt(C,Math.max(0,Math.min(ms,C.dur)));
// The same frame turned to face the other way (a runner coming home). Cached on the frame; keeps the shadow's place.
function b3cMirror(fr) {
  if(fr._mir) return fr._mir;
  const m=mirrorRows(fr); m._clip=true; if(fr._ft) m._ft={dx:-fr._ft.dx,w:fr._ft.w}; if(fr._below) m._below=fr._below;
  return fr._mir=m;
}
// Where a clip fighter stands to land a move on a monster: the clip's leading point (a fist, a spray) on the monster's near side.
function b3cStand(src,C,tgtKey) {
  const sc=((BATTLE_SPRITES[C.owner]||{scale:1}).scale)*b3StoryFigKId(C.owner),z=b3Spot(tgtKey),b=B3P.foe[tgtKey]?b3FoeBox(tgtKey):null;
  const tipX=b?b.x+b.w*.5-8:z.x,tipY=z.y,dx=C.reach?C.reach[0]*sc:0,up=C.reach?C.reach[1]*sc:0;
  return {x:Math.min(548,Math.max(z.sx-30,tipX+dx)),y:Math.max(z.sb-12,Math.min(z.sb+6,tipY+up))};
}
// pairmove1 (Tom 2026-11-21 20:07: "she jumps on the shoulders and then jumps off and says giddy up"): a move whose video shows two family
// members (the move's spec: body.pair = {with: <member id>, clip: <clip id>}). It plays when that member is in the party, standing, and the clip
// exists: the video is drawn as the partner's body at the partner's spot and the mover is hidden for its length (b3PlayMove). Otherwise the
// move's own clip (body.clip) plays. Returns {key, clip} or null.
function b3cPair(head) {
  const AN=head&&head.t==='act'?msAnimOf(head):null,P=AN&&AN.pair;
  if(!P||!head.src||head.src[0]==='f'||typeof B3==='undefined'||!B3.F||!BCLIPS[P.clip]) return null;
  const u=B3.F.party.find(x=>x.id===P.with&&x.key!==head.src),vu=u&&B3.view&&B3.view.u[u.key];
  return u&&vu&&!vu.ko?{key:u.key,clip:P.clip}:null;
}
// When, in seconds after a clip starts, its move lands: the marked impact frame, or `at` of its length for a clip with no impact.
// Where in a clip the hit lands, in seconds: the move's own `contact` (engine/b3-spec.js msTiming) when it gives a time ({sec}); else the clip's hit picture (a strike clip's impact); else {share} of the clip's length, half of it when the move names none.
function b3cLandAt(C,TM) { const ct=TM&&TM.contact; if(ct&&typeof ct==='object'&&typeof ct.sec==='number'&&isFinite(ct.sec)) return Math.max(0,ct.sec);
  return (C.kind==='strike'&&C.impact!=null?C.ms[C.impact]:C.dur*(ct&&typeof ct==='object'&&typeof ct.share==='number'&&isFinite(ct.share)?ct.share:.5))/1000; }

// ---------- Asking ahead ----------
// A move is about to play: load what its beats will show, so the pictures are there when the hit lands.
function b3cWarmBeats(beats) {
  for(const b of beats) {
    const AN=b.t==='act'?msAnimOf(b):null;
    if(AN) { b3cWant(AN.clip,8000); if(AN.pair) b3cWant(AN.pair.clip,8000); const u=b3Unit(B3.F,b.src); if(u&&u.side==='party') b3cWant(b3cOf(u.id,'run'),8000); }
    else if(b.t==='telegraph'&&b3cWindOf(b)) b3cWant(b3cWindOf(b),8000);
    else if(b.t==='hit'||b.t==='miss'||b.t==='ko') { const id=b.tgt,u=id&&b3Unit(B3.F,id); if(!u) continue;
      const st=b.t==='ko'?(u.side==='foe'?'die':'ko'):b.t==='miss'?'dodge':'hit'; b3cWant(b3cOf(u.id,st),6000); }
    else if(b.t==='hazardTrip') { const u=b3Unit(B3.F,b.tgt); if(u) b3cWant(b3cOf(u.id,'slip'),6000); }
    else if(b.t==='break') { const u=b3Unit(B3.F,b.tgt); if(u) b3cWant(b3cOf(u.id,'flustered'),9000); }
    else if(b.t==='act') { const u=b3Unit(B3.F,b.src); if(u&&u.side==='party') b3cWant(b3cOf(u.id,b.shape==='strike'?'run':b.shape==='give'?'give':'cast'),6000); }
  }
}
// A fighter starts a one-shot body clip (hit, dodge, give, cast): {kind:'cs'} on the body. Returns how long it plays, or 0 when there is no loaded clip.
// The wind-up clip a telegraph beat shows: the spec of the monster's act that charges ('wind:<monster>:<act>').
function b3cWindOf(b) { const u=b&&b.t==='telegraph'&&b.src&&b.src[0]==='f'?b3Unit(B3.F,b.src):null; return u?msWindClip(u.id,b.id):null; }
function b3cBodyClip(key,state,keepIfPlaying) {
  const u=b3Unit(B3.F,key),C=u&&b3cGet(u.id,state);
  if(!C) return 0;
  const B=B3P.body[key];
  if(keepIfPlaying&&B&&B.kind==='cs'&&B.state===state&&B3P.t-B.t0<C.dur/1000*.4) return C.dur/1000;
  B3P.body[key]={kind:'cs',state,id:C.id,C,t0:B3P.t,dur:C.dur/1000};
  return C.dur/1000;
}
// Does the family member wear a guard (a stance, a shield, or a Mark) in the view? Then the guard loop shows in place of the idle loop.
function b3cGuarding(u) {
  const vu=B3.view.u[u.key]; if(!vu) return false;
  return vu.sh>0||vu.st.some(id=>B3_STATUS[id]&&B3_STATUS[id].kind==='stance')||b3ViewMarked(u.key);
}
// A guard clip's picture right now (kind guard): standing on its first picture; when the guard goes up, the rise plays once, then the
// held stretch (pictures rise..lower-1) loops forward and back; when it comes down, the lowering plays once and the first picture is
// held again. Going up in the middle of a lowering (or down in the middle of a rise) starts from the picture of the same height.
function b3cGuardFrame(C,key,on,t,I) {
  const G=B3C.gs[key]||(B3C.gs[key]={on:false,t0:-99,from:0}),up=C.ms[C.rise],dn=C.ms[C.lower];
  if(on!==G.on) { const was=b3cGuardMs(C,G,t),wasOut=!!G.t0out; G.on=on; G.t0=t;
    // tier0std1 (guard_out): for a Vibe whose row in B3C_TIER0 has it, lowering is the RISE played backward, eased (b3cGuardMs), not the clip's own lowering pictures.
    G.t0out=!on&&typeof b3t0GuardOut==='function'&&b3t0GuardOut(key); G.t0up=was<up?was:up;
    G.from=on?(wasOut?Math.max(0,Math.min(up,was)):(was>=dn&&was<C.dur?Math.max(0,up*(1-(was-dn)/Math.max(1,C.dur-dn))):0)):(was<up?dn+(C.dur-dn)*(1-was/Math.max(1,up)):dn); }
  const ms=b3cGuardMs(C,G,t);
  // guardidle1 (Tom 2026-12-05): once the rise is done and while the guard stays up, the guard idle video (I, the owner's 'guardidle' state) loops
  // from its first picture, which is the pose the rise ends on; when the guard ends, the lowering plays from the pose as before.
  if(on&&I&&ms>=up) return bclipLoopFrame(I,Math.max(0,t-G.t0-Math.max(0,up-G.from)/(B3C_GUARD_SPEED*1000))*1000);
  return bclipFrameAt(C,ms);
}
// guardfast1 (Tom 2026-11-28: "Why is the guard animation so slow"): the videos raise a guard in about a second (Tom 1.07 s, Rose 1.20, TNB 1.33,
// Grace 0.93). The rise and the lowering play at this speed; the held stretch stays at the video's own speed. One number for everyone.
const B3C_GUARD_SPEED=2;
function b3cGuardMs(C,G,t) {
  const e=(t-G.t0)*1000,up=C.ms[C.rise],dn=C.ms[C.lower],K=B3C_GUARD_SPEED;
  if(G.on) { const r=G.from+e*K; if(r<up) return r; const len=dn-up,q=(e-Math.max(0,up-G.from)/K)%(2*len); return up+Math.max(0,q<len?q:2*len-q-1); }   // stdanim3: the turn of the hold's back-and-forth can land a fraction of a millisecond under `up` (2*len-q-1 with q just under 2*len), which showed one picture of the rise between two guard idle pictures; never below `up`
  if(G.t0<-90) return 0;
  if(G.t0out) { const q=e*K*B3T0.guard_out.speed/Math.max(1,up); return q>=1?0:Math.max(0,G.t0up*(1-b3t0E(q))); }   // tier0std1: back down the rise, 1.25 times as fast as it rose, eased at both ends
  const r=G.from+e*K; return r<C.dur?r:0;
}
// Is the guard clip showing anything right now (up, holding, or still lowering)? When not, the idle loop shows (wanch1).
function b3cGuardActive(C,key,on,t) { const G=B3C.gs[key]; if(on||(G&&G.on)) return true; if(!G||G.t0<-90) return false; if(G.t0out) return (t-G.t0)*1000*B3C_GUARD_SPEED*B3T0.guard_out.speed<C.ms[C.rise]; return (t-G.t0)*1000*B3C_GUARD_SPEED+G.from<C.dur; }
// idea-tomgrace: a family member in B3_VIDEO_ONLY (data/b3-clips.js) is drawn from videos only, never a painted frame.
function b3cVideoOnly(u) { return !!u&&typeof B3_VIDEO_ONLY!=='undefined'&&B3_VIDEO_ONLY.includes(u.id); }
// The video picture that stands in for a painted one (video-only members). reach: a reaching move began at t0, so their give video plays
// once from then (a member with no give video keeps the idle loop). Otherwise the idle, guard or victory loop. Null until a video is loaded.
function b3cStandIn(u,vu,t,reach,t0) {
  if(reach) { const G=b3cGet(u.id,'give',6000); if(G) return b3cOnce(G,(t-t0)*1000); }
  return b3cMemberFrame(u,vu,t,null);
}
// A knocked-out video-only member whose knock-out video is not loaded (or not made): their hit video plays to its middle (the deepest wince) and holds there.
function b3cKoStandIn(u,t,e) { const H=b3cGet(u.id,'hit',8000),I=H?null:b3cGet(u.id,'idle',9000);
  return H?b3cOnce(H,Math.min(e*1000,H.dur*.5)):I?bclipFrameAt(I,0):null; }
// The picture of a family member's clip right now, or null (draw the painted frame). e0 is the time the body started this state.
function b3cMemberFrame(u,vu,t,B) {
  const cheering=!vu.ko&&(B3P.cheer||B3P.cheerKey===u.key);   // a won fight: the victory video beats a guard that is still up (guardwin1)
  const GC=!vu.ko&&!cheering&&b3cGuardClip(u),gon=GC&&b3cGuarding(u);
  if(GC&&(!B||(B.kind==='hit'&&B.guard))&&(b3cGuardActive(GC,u.key,gon,t)||!b3cOf(u.id,'idle'))) { b3cWant(GC.id,9000); if(bclipReady(GC.id)) return b3cGuardFrame(GC,u.key,gon,t,gon?b3cGet(u.id,'guardidle',9000):null); }   // not loaded yet: the idle video below until it is
  if(vu.ko) { const C=b3cGet(u.id,'ko',8000); if(!C) return null; return b3cOnce(C,B&&B.kind==='ko'?(t-B.t0)*1000:C.dur); }   // plays from the moment they went down, then holds its last picture
  if(B&&B.kind==='cs') { const C=B.C||BCLIPS[B.id]; b3cWant(B.id,3000); return C&&bclipReady(B.id)?b3cOnce(C,(t-B.t0)*1000):null; }
  if(B) return null;   // a painted pose or a path is playing
  // levelup1: this person's turn in the level-up sequence: their level-up video plays once from its first picture and holds its last (it ends on the standing pose); with no such video, or until it is loaded, their idle loop.
  if(B3P.lv&&B3P.lv.key===u.key) { const L=B3P.lv;
    // levelupswap1: a person holding their own victory stance first plays that video backward to the idle (the same pictures, nothing new made), then the level-up video starts. Someone still on the fallback has no stance to leave (their victory is the level-up video), so no lead-in.
    if(L.at==null&&!b3cVictoryWaiting(u.id)&&msStateClip(u.id,'victory')) { const V=b3cGet(u.id,'victory',9000); if(V) { const R=b3cRev(V); if(L.lead==null) L.lead=R.dur/1000; if(B3P.t-L.t0<L.lead) return b3cOnce(R,(B3P.t-L.t0)*1000); } }
    if(b3cOf(u.id,'levelup')) { const C=b3cGet(u.id,'levelup',9000); if(C) { if(L.at==null) L.at=t; L.clip=C.dur/1000; return b3cOnce(C,(t-L.at)*1000); } }
    const I=b3cGet(u.id,'idle',9000); return I?bclipLoopFrame(I,t*1000+(B3C_IDLE_SET[u.id]?0:u.slot*700)):null; }
  if(B3P.cheer||B3P.cheerKey===u.key) { const C=b3cGet(u.id,'victory',9000); if(!C) return null; if(B3P.cheerAt==null) B3P.cheerAt=t; return b3cOnce(C,(t-B3P.cheerAt)*1000); }
  const guard=b3cGuarding(u)?b3cGet(u.id,'guard'):null;
  if(guard) return bclipLoopFrame(guard,t*1000+u.slot*700);
  const I=b3cGet(u.id,'idle',9000);
  return I?bclipLoopFrame(I,t*1000+(B3C_IDLE_SET[u.id]?0:u.slot*700)):null;   // idlerate1: the nine family idles are 20 s loops that already start each person at their own point (tools/idle_loop.py), so no slot shift on top
}
// A monster's clip picture right now, or null. Order: dying, a hit or slip playing, a move's clip, a wound-up hold, Flustered, the idle loop.
function b3cFoeFrame(f,A,vu,t,hurtish) {
  const id=f.id;
  if(A.die!=null) { const C=b3cGet(id,'die',9000); if(C) return {fr:b3cOnce(C,(t-A.die)*1000),dur:C.dur/1000}; return null; }
  const cl=A.cl; if(cl&&t<cl.t0+cl.dur+.05) { const C=cl.C||BCLIPS[cl.id]; b3cWant(cl.id,3000); if(C&&bclipReady(cl.id)) return {fr:b3cOnce(C,(t-cl.t0)*1000)}; }
  if(A.windId&&!(vu.st.includes('flustered'))) { const C=b3cCut(BCLIPS[A.windId],A.windCut); b3cWant(A.windId,5000); if(C&&bclipReady(A.windId)) { if(A.windT0==null) A.windT0=t; return {fr:b3cOnce(C,(t-A.windT0)*1000)}; } }
  if(vu.st.includes('flustered')) { const C=b3cGet(id,'flustered',9000); if(C) return {fr:b3cOnce(C,(t-(A.flusT==null?t:A.flusT))*1000)}; return null; }
  const I=b3cGet(id,'idle',9000);
  return I?{fr:bclipLoopFrame(I,t*1000+f.slot*900)}:null;
}
// A monster starts a one-shot clip on itself (hit, slip). A clip already playing past 40% is left to finish (a many-hit move would restart it forever).
function b3cFoeClip(key,state) {
  const f=b3Unit(B3.F,key),A=B3P.fa[key],C=f&&A&&b3cGet(f.id,state);
  if(!C) return false;
  if(A.cl&&B3P.t<A.cl.t0+A.cl.dur*.4) return true;
  A.cl={id:C.id,C,t0:B3P.t,dur:C.dur/1000}; return true;
}
const B3C_IDLE_SET={tom:1,tnb:1,rose:1,amy:1,olivia:1,grace:1,deedee:1,boppy:1,justin:1};   // idlerate1: whose idle loop carries its own offset (blinks and breaths of two people never line up)
