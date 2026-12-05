'use strict';
// engine/clips.js: battle clips. A clip is a short hand-off from still painted poses to real animation: a strip of
// frames cut from an AI video of the character (tools/clip-bake/bake_clip.py), with a marked impact frame.
// Loaded after engine/painted.js; the data/clips/*.js files (generated) load right after and call bclipDefine.
//
// A clip frame is an ordinary painted frame (engine/painted.js): blank row strings tagged with its place in the clip's
// atlas. The baker sizes the rows so the STANDING figure is exactly as many rows tall as the owner's battle idle, so
// a clip is drawn at the owner's own sprite scale and follows BATTLE_SIZE like every other pose.
//
// Kinds (D.kind, set by the baker; clipkinds1):
//   strike  (default) a one-shot move with an impact frame.
//   loop    an idle that repeats (D.wrap: forward only, see bclipLoopFrame). It plays forward, then backward (bclipLoopFrame), so the
//           repeat has no jump: a video's last picture never matches its first (the video model is only given the first picture).
//   state   a one-shot that ends in a held pose.
// Battle 3 plays them (engine/b3-clips.js).
// Picture (clippack1): each frame is trimmed to its own painted pixels and the trimmed frames are packed tightly, so the
// picture the phone holds in memory is under half the size of a grid of full frames. D.rects[i] says where frame i is.
// Memory: a clip atlas is lazy (never loaded at boot). It loads when a fight that uses it starts (bclipWanted) and is
// released with the other fight sheets (paintedTick).
const BCLIPS={};
function bclipDefine(id,D) {
  const fw=D.w*D.k,fh=D.h*D.k,rects={},blank='.'.repeat(D.w),frames=[];
  for(let i=0;i<D.n;i++) rects[i]=D.rects[i].concat(fw,fh);   // x,y,w,h in the picture; ox,oy inside the full fw x fh frame (paintedCanvas puts it back)
  paintedAtlas('clip_'+id,D.src,rects,D.k);
  const shown={};   // idlerate1: a loop built with --seq shows the same picture many times (its rect is the same); one entry, one canvas copy, shared
  for(let i=0;i<D.n;i++) { const key=D.rects[i].join(','); if(shown[key]!==undefined) { frames.push(frames[shown[key]]); continue; } shown[key]=i;
    const rows=paintRows(Array(D.h).fill(blank),'clip_'+id,i,false);
    rows._clip=true; rows._ft={dx:D.feet[i][0],w:D.feet[i][1]};   // where the shadow goes (feetOf, engine/battle-draw.js): measured by the baker
    frames.push(rows); }
  BCLIPS[id]=Object.assign({id,frames,kind:'strike'},D);
}
// The frame showing at ms into the clip.
function bclipFrameAt(C,ms) { let i=0; while(i<C.n-1&&ms>=C.ms[i+1]) i++; return C.frames[i]; }
// Which clips the current fight needs: Battle 3's list (engine/b3-clips.js b3cWanted). Battle 2 plays no clips.
function bclipWanted() { return typeof B3!=='undefined'&&B3.active?b3cWanted():[]; }
// A loop clip at ms: forward to its last picture, then backward to its first, over and over. A wrap loop (D.wrap, clipch1fix: something in it
// falls or turns, which the backward half would send back up or turn back) plays forward only; the baker ends it on the picture nearest the first.
function bclipLoopLen(C) { return C.wrap?C.dur:2*C.dur; }
function bclipLoopFrame(C,ms) { if(C.wrap) return bclipFrameAt(C,ms%C.dur); const t=ms%(2*C.dur); return bclipFrameAt(C,t>=C.dur?2*C.dur-t-1:t); }
function bclipReady(id) { const a=PAINTED['clip_'+id]; return !!(a&&a.ready); }
