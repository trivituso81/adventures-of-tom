'use strict';
// engine/b3-sundae.js (icfinisher1, Tom's second work order of 2026-12-01): the show of Rose's Ice Cream Fling, a three-act finisher.
// Every scoop, the cone and the splat are PICTURES from the Art Library (stage objects rose/icf*, baked to art/stage/): nothing here draws a scoop, a cone, a sprinkle or
// a confetti bar in code. A picture that is not made yet shows as the pink NOT FINAL box in the Battle Lab and the Workbench, like every stage object.
// The move file (data/moves/move-double-lamby-return-cart-blitz.json) calls it through stage steps that engine/b3-stage.js hands over (b3gDo):
//   cam      {zoom, on: 'self'|'targets', in}   the field eases to that zoom about the mover or about the monsters the move hits; {tug: px, dur} a whip up and back
//   stepout  {px, in}                           the mover slides that far out of the party line toward the monsters (0 slides her home; milertransfer1: a negative px backs away, off the far side)
//   wash     {rgb, amount, in}                  a soft colour wash over the sky (0 takes it away)
//   launch   {from: anchor, dur}                the five scoop pictures streak from the cone off the top of the screen
//   shadow   {grow, for_hit, big}               a dark wobbling shadow grows under the monsters the move hits (for_hit: only that hit's monster), until the burst
//   scoop    {flavor, for_hit, dur, shout}      one scoop picture drops on a steep diagonal, wedges onto the top of its monster's stack and splats
//   conehat  {for_hit, dur}                     the giant upside-down cone picture drops straight down over that monster's stack and jams onto its head
//   detonate {shout}                            the jammed cone and every stack burst outward; the words pop beside the cone
// The stack of each monster is B3SD.stacks[key] (the work order's sundaeStack); it lives only while the move plays.
// Held scoops: b3sdTint colours the five white scoops Rose holds in her own videos, picture by picture, on the offscreen copy the game draws from (engine/painted.js
// paintedCanvas). The video files and the baked clip pictures are not changed. Its numbers are data/clips/rose-ic-tint.js, written by tools/clip-bake/tint_scoops.py.
const B3SD={cam:{from:1,to:1,t0:0,dur:0,on:'self',key:null,keys:[],f0:null},tug:null,step:null,wash:null,shadows:[],fall:[],stacks:{},fx:[],labels:[],hat:null,log:[]};
const B3SD_INK='#3A2618';
const B3SD_PIC={vanilla:'rose/icfvanilla',strawberry:'rose/icfstrawberry',chocolate:'rose/icfchocolate',mint:'rose/icfmint',birthday:'rose/icfbday',cone:'rose/icfcone',splat:'rose/icfsplat'};
const B3SD_ORDER=['vanilla','strawberry','chocolate','mint','birthday'];
function b3sdReset() { Object.assign(B3SD,{cam:{from:1,to:1,t0:0,dur:0,on:'self',key:null,keys:[],f0:null},tug:null,step:null,wash:null,shadows:[],fall:[],stacks:{},fx:[],labels:[],hat:null,log:[]}); }
const b3sdEase=q=>{ q=Math.max(0,Math.min(1,q)); return q*q*(3-2*q); };
const b3sdClamp=(v,a,b)=>Math.max(a,Math.min(b,v));

// ---------- pictures ----------
function b3sdAspect(key) { const A=B3G.A[key]; return A&&A.D&&A.D.w?A.D.h/A.D.w:(key===B3SD_PIC.cone?1.25:.9); }
// one picture, `w` wide, its middle at x,y; o: rot, sx, sy, alpha. Returns its height.
function b3sdPic(key,x,y,w,o) {
  o=o||{}; const h=w*b3sdAspect(key),al=o.alpha==null?1:o.alpha;
  gfx.save(); gfx.translate(x,y); if(o.rot) gfx.rotate(o.rot); if(o.sx||o.sy) gfx.scale(o.sx||1,o.sy||1);
  if(!b3gDraw1(key,0,0,{w,h},0,{alpha:al})&&b3gPink()&&!B3G.A[key]) b3gDrawPink({name:key.split('/')[1],size:{w,h}},0,0,0,1,al);
  gfx.restore(); return h;
}
// a piece of a picture (a waffle crumb is a small piece of the cone picture): u,v,s are shares of the picture
function b3sdPiece(key,x,y,w,u,v,s,rot,alpha) {
  const A=B3G.A[key]; if(!A||!A.atlas.ready||!A.atlas.img) return; const R=A.D.rects[0];
  gfx.save(); gfx.translate(x,y); gfx.rotate(rot); gfx.globalAlpha=b3sdClamp(alpha,0,1); gfx.drawImage(A.atlas.img,R[0]+R[2]*u,R[1]+R[3]*v,R[2]*s,R[3]*s,-w/2,-w/2,w,w); gfx.restore();
}

// ---------- the camera ----------
function b3sdZoomAt(t) { const c=B3SD.cam; if(!c.dur) return c.to; return c.from+(c.to-c.from)*b3sdEase((t-c.t0)/c.dur); }
function b3sdFocusOf(c,t) {
  try {
    if(c.on==='targets'&&c.keys.length) { let x=0,n=0; for(const k of c.keys) { try { x+=b3Spot(k).x; n++; } catch(e) {} } if(n) return {fx:x/n,fy:300}; }   // about the ground line under the monsters, so their feet and shadows stay in view
    if(c.key) { const s=b3Spot(c.key); return {fx:s.x,fy:s.y}; }
  } catch(e) {}
  return {fx:288,fy:200};
}
// the most the field may zoom about the monsters while the top of every stack (and the cone's tip) stays on screen
function b3sdZoomCap(c,t) { if(c.on!=='targets'||c.free) return 9; let top=1e9; for(const k of c.keys) { try { top=Math.min(top,b3sdGeo(k,t).top); } catch(e) {} } return top>1e8?9:Math.max(1,300/(300-Math.max(0,top-6))); }
// b3Draw asks this once a frame: null, or how to move the field ({z, fx, fy, dy})
function b3sdCam(t) {
  const c=B3SD.cam; let z=Math.min(b3sdZoomAt(t),b3sdZoomCap(c,t)),dy=0;
  if(B3SD.tug) { const q=(t-B3SD.tug.t0)/B3SD.tug.dur; if(q>=1) B3SD.tug=null; else if(q>=0) dy=B3SD.tug.px*Math.sin(Math.PI*q); }
  if(Math.abs(z-1)<.0005&&!dy) return null;
  const f=b3sdFocusOf(c,t),q=c.dur?b3sdEase((t-c.t0)/c.dur):1,f0=c.f0||f;
  const fy=f0.fy+(f.fy-f0.fy)*q; dy=Math.max(0,Math.min(dy,fy*(z-1)));   // a whip never shows what is above the top of the field
  if(Math.abs(z-1)<.0005&&!dy) return null;
  return {z,fx:f0.fx+(f.fx-f0.fx)*q,fy,dy};
}
// ---------- the mover's step out of the line ----------
function b3sdStepDx(key,t) { const s=B3SD.step; if(!s||s.key!==key) return 0; if(t==null) t=B3P.t; return s.from+(s.to-s.from)*b3sdEase((t-s.t0)/s.dur); }
function b3sdStepDy(key,t) { const s=B3SD.step; if(!s||s.key!==key||!(s.fy||s.ty)) return 0; if(t==null) t=B3P.t; return (s.fy||0)+((s.ty||0)-(s.fy||0))*b3sdEase((t-s.t0)/s.dur); }   // polishloop6f: `py` on a step-out moves the mover down (plus) or up (minus) the field too, so his feet land on a spot of a thing lying on the floor (Konami Code's floor controller)

// ---------- where a monster's stack stands, and how big its sundae is ----------
// The scoops are 35% and the cone 55% of the monster's width (with a floor and a ceiling in pixels, so a tiny monster still gets a scoop that reads and a huge one does not
// fill the field). A monster whose head is near the top of the screen keeps its big scoops: they wedge deeper into each other, then the sundae gets a little smaller, and
// what still does not fit sinks the stack's foot into the top of its head, so the cone's tip is never cut off by the screen edge.
function b3sdGeo(key,t) {
  const s=b3Spot(key),b=b3FoeBox(key),A=B3P.fa[key],S=A&&A.stage; let dx=0,sy=1,dy=0;
  if(S) { const q=(t-S.t0)/S.dur; if(q>=0&&q<1) { if(S.sy) { const k=b3gSquashK(q); sy=1+(S.sy-1)*k; dy=(S.dy||0)*k; } else if(S.kind!=='squash') dx=-S.px*Math.sin(Math.PI*Math.min(1,q)*.5)*(q<.5?1:2*(1-q)); } }
  const sw0=b3sdClamp(b.w*.35,26,64),sh0=sw0*b3sdAspect(B3SD_PIC.vanilla),cw0=b3sdClamp(b.w*.55,40,104),ch0=cw0*b3sdAspect(B3SD_PIC.cone),room=s.top-8;
  // to fit under the top edge: first the scoops wedge deeper into each other (a step of half a scoop down to a quarter), then the sundae shrinks (to 70%), then its foot sinks into the head
  const st0=sh0*b3sdClamp((room-sh0*.75-ch0*.28)/(4*sh0),.25,.5),need=sh0*.75+4*st0+ch0*.28,k=b3sdClamp(room/need,.7,1),sink=Math.min(Math.max(0,need*k-room),b.h*.45);
  const crown=s.base-(s.base-s.top)*sy+dy+sink;
  return {x:s.x+dx,y:crown,k,sw:sw0*k,sh:sh0*k,step:st0*k,cw:cw0*k,ch:ch0*k,base:s.base,W:b.w,H:b.h,top:s.top+sink-need*k,sy,right:s.x+b.w*.5,mid:s.y};
}
function b3sdStack(key) { return B3SD.stacks[key]||(B3SD.stacks[key]={scoops:[],last:0}); }
// the middle of the n-th scoop (0 is the lowest) of a monster's stack: a swaying, teetering tower
function b3sdSeat(key,n,t) {
  const g=b3sdGeo(key,t),S=B3SD.stacks[key],amp=S?.6+2.4*Math.exp(-Math.max(0,t-S.last)*3):0,lean=Math.sin(t*6.5)*amp*.012;
  return {x:g.x+Math.sin(t*6.5+n*.55)*amp*(n+1)*.5,y:g.y-g.sh*.42-n*g.step,rot:lean*(n+1),g};
}

// ---------- the steps (engine/b3-stage.js b3gDo hands these over) ----------
function b3sdFoesOf(ctx) { const out=[]; for(const H of ctx.hitTgts||[]) for(const k of H||[]) if(k&&k[0]==='f'&&!out.includes(k)) out.push(k); if(!out.length) for(const k of ctx.tgts||[]) if(k&&k[0]==='f'&&!out.includes(k)) out.push(k); return out; }
function b3sdDo(a,ctx,now) {
  switch(a.do) {
    case 'cam': {
      if(a.tug) { B3SD.tug={t0:now,dur:a.dur||.22,px:a.tug}; B3SD.log.push({do:'tug',t:now,px:a.tug}); }
      if(a.zoom) { const old=B3SD.cam,z0=Math.min(b3sdZoomAt(now),b3sdZoomCap(old,now)),cur=b3sdCam(now),f0=cur?{fx:cur.fx,fy:cur.fy}:null;
        B3SD.cam={from:z0,to:b3sdClamp(a.zoom,1,1.5),t0:now,dur:Math.max(.01,a.in||.3),on:a.on==='targets'?'targets':'self',key:ctx.src,keys:b3sdFoesOf(ctx),f0,free:a.free===true};   // lambyhug1: `free: true` is the exact zoom asked (no room kept for a sundae stack)
        B3SD.log.push({do:'cam',t:now,zoom:B3SD.cam.to,on:B3SD.cam.on,in:B3SD.cam.dur}); }
      return true; }
    case 'stepout': { const cur=b3sdStepDx(ctx.src,now); let px=a.px||0;
      // lambyhug3: `clear: N` steps the mover out far enough that she stands at least N px from every family member (the slots of a small party can sit 20 px apart), never more than 200 px
      if(px&&a.clear) try { const me=B3.F.party.find(u=>u.key===ctx.src),h0=b3PartyHome0(me).cx; for(const u of B3.F.party) if(u.key!==ctx.src) { const x=b3PartyHome0(u).cx; if(x<=h0) px=Math.max(px,h0-x+a.clear); } px=Math.min(200,px); } catch(e) {}
      B3SD.step={key:ctx.src,from:cur,to:-px,fy:b3sdStepDy(ctx.src,now),ty:a.py||0,t0:now,dur:Math.max(.01,a.in||.3)}; B3SD.log.push({do:'stepout',t:now,px,py:a.py||0}); return true; }
    case 'wash': { const w=B3SD.wash,cur=w?w.from+(w.to-w.from)*b3sdEase((now-w.t0)/w.dur):0; B3SD.wash={from:cur,to:a.amount||0,t0:now,dur:Math.max(.01,a.in||.3),rgb:a.rgb||(w&&w.rgb)||'255,196,214'}; return true; }
    case 'launch': { const p=b3gPt(a.from||'above_self',ctx),h=b3gHomeOf(ctx.src),w=8*h.sc+10;
      B3SD_ORDER.forEach((fl,i)=>B3SD.fx.push({kind:'launch',key:B3SD_PIC[fl],x:p.x,y:p.y+(2-i)*w*.62,w,t0:now+(4-i)*.018,dur:a.dur||.3}));
      B3SD.log.push({do:'launch',t:now,x:p.x,y:p.y}); return true; }
    case 'shadow': { const ks=a.for_hit?(ctx.tgts||[]).slice(0,1):b3sdFoesOf(ctx);
      for(const k of ks) { const o=B3SD.shadows.find(s=>s.key===k); if(o) { if(a.big&&!o.big) o.big=now; } else B3SD.shadows.push({key:k,t0:now,grow:a.grow||.3,end:null,big:a.big?now:null}); }
      B3SD.log.push({do:'shadow',t:now,keys:ks,big:!!a.big}); return true; }
    case 'scoop': {
      const key=(ctx.tgts||[])[0]; if(!key) return true;
      const S=b3sdStack(key),n=S.scoops.length+B3SD.fall.filter(f=>f.key===key).length;
      const f={key,n,flavor:B3SD_PIC[a.flavor]?a.flavor:'vanilla',t0:now,dur:a.dur||.4,shout:a.shout||null,hit:a.for_hit||0};
      B3SD.fall.push(f); b3After(f.dur,()=>{ if(B3SD.fall.includes(f)) { B3SD.fall=B3SD.fall.filter(x=>x!==f); b3sdLand(f,B3P.t); } });   // it lands on the fight's clock, so a slow frame cannot land it after the burst
      return true; }
    case 'conehat': { const key=(ctx.tgts||[])[0]; if(!key) return true; const h=B3SD.hat={key,t0:now,dur:a.dur||.3,landed:null,gone:null}; b3After(h.dur-.001,()=>{ if(B3SD.hat===h) b3sdHatLand(h,B3P.t); }); return true; }
    case 'detonate': b3sdDetonate(now,a.shout||null); return true;
  }
  return false;
}
function b3sdSplat(x,y,w,t0,big) {
  B3SD.fx.push({kind:'splat',x,y,w,t0,dur:big?.5:.32});
  const n=big?9:5; for(let i=0;i<n;i++) { const a=(i/n)*Math.PI*2+Math.random()*.6,v=(big?210:120)*(.6+Math.random()*.6);
    B3SD.fx.push({kind:'fleck',x,y,w:w*(.16+Math.random()*.12),vx:Math.cos(a)*v,vy:Math.sin(a)*v-(big?90:60),g:big?420:330,rot:Math.random()*6,vr:(Math.random()-.5)*10,t0,dur:.42+Math.random()*.2}); }
}
// the count BESIDE the monster (icfbanner1, Tom: words above it are hidden by the turn order ribbon): a column on the side that faces the family, from its lower body up, each one a step higher than the last
function b3sdBeside(key,t) { const g=b3sdGeo(key,t),s=b3Spot(key); return {x:b3sdClamp(g.right+44,60,520),y:s.y+g.H*.22,g}; }
function b3sdLabel(text,key,n,t0) { if(!text) return; let p; try { p=b3sdBeside(key,t0); } catch(e) { return; }
  // icfcount1 (Tom: each count bigger than the last, the cone's words the biggest): 12 px letters for the first, 2 px more for each one after (12 to 20), packed close so all five fit between the ground and the ribbon; each sits its own height and a gap above the one before
  let up=0; for(let i=1;i<=n;i++) up+=b3sdCountPx(i)+4;
  B3SD.labels.push({text,key,x:p.x+n*2,y:p.g.base-7-up,t0,dur:9,kind:'count',px:b3sdCountPx(n)}); }   // from the ground line up: the biggest, last count ends about 185 on a monster that stands at 300, under the reach of the turn order ribbon
const b3sdCountPx=n=>12+2*n;
function b3sdLand(f,t) {
  let ok=true; try { b3Spot(f.key); } catch(e) { ok=false; } if(!ok) return;
  const S=b3sdStack(f.key); S.scoops.push({flavor:f.flavor,t0:t}); S.last=t;
  const p=b3sdSeat(f.key,S.scoops.length-1,t); b3sdSplat(p.x,p.y+p.g.sh*.25,p.g.sw*1.9,t,false);
  b3sdLabel(f.shout,f.key,S.scoops.length-1,t);
  B3SD.log.push({do:'land',t,key:f.key,hit:f.hit,flavor:f.flavor,height:S.scoops.length,x:p.x,y:p.y,w:p.g.sw,share:p.g.sw/p.g.W});
}
function b3sdHatRest(key,t) { const g=b3sdGeo(key,t),S=B3SD.stacks[key],n=S?S.scoops.length:0,top=n?b3sdSeat(key,n-1,t):null,tip=(top?top.y-g.sh*.5:g.y)-g.ch*.22; return {x:top?(top.x+g.x)/2:g.x,tip,cy:tip+g.ch/2,g}; }
function b3sdHatLand(h,t) { if(h.landed!=null) return; h.landed=t; let r; try { r=b3sdHatRest(h.key,t); } catch(e) { return; } B3SD.log.push({do:'cone',t,key:h.key,x:r.x,tip:r.tip,w:r.g.cw,share:r.g.cw/r.g.W}); }
function b3sdDetonate(t,shout) {
  const h=B3SD.hat; if(h&&h.landed==null) b3sdHatLand(h,t);   // the cone and the burst share a moment: the cone lands first
  const keys=Object.keys(B3SD.stacks); let n=0;
  for(const k of keys) { const S=B3SD.stacks[k]; let c; try { c=b3sdGeo(k,t); } catch(e) { continue; }
    S.scoops.forEach((s,i)=>{ const p=b3sdSeat(k,i,t),a=-Math.PI/2+(i-(S.scoops.length-1)/2)*.75+(Math.random()-.5)*.4,v=230+Math.random()*90;
      B3SD.fx.push({kind:'fly',key:B3SD_PIC[s.flavor],x:p.x,y:p.y,w:c.sw,vx:Math.cos(a)*v,vy:Math.sin(a)*v,g:520,rot:0,vr:(Math.random()-.5)*14,t0:t,dur:.55}); n++; });
    b3sdSplat(c.x,c.y-c.step*2,c.W*.95,t,true); }
  if(h) { let r=null; try { r=b3sdHatRest(h.key,t); } catch(e) {}
    if(r) { B3SD.fx.push({kind:'fly',key:B3SD_PIC.cone,x:r.x,y:r.cy,w:r.g.cw,vx:60,vy:-300,g:620,rot:0,vr:5,t0:t,dur:.6});
      for(let i=0;i<10;i++) { const a=Math.random()*Math.PI*2,v=150+Math.random()*150; B3SD.fx.push({kind:'crumb',x:r.x,y:r.cy,w:r.g.cw*(.1+Math.random()*.08),u:.25+Math.random()*.4,v:.3+Math.random()*.45,vx:Math.cos(a)*v,vy:Math.sin(a)*v-80,g:480,rot:Math.random()*6,vr:(Math.random()-.5)*16,t0:t,dur:.5+Math.random()*.2}); }
      if(!keys.includes(h.key)) b3sdSplat(r.x,r.g.y,r.g.W*.95,t,true);
      if(shout) { let p=null; try { p=b3sdBeside(h.key,t); } catch(e) {} B3SD.labels.push({text:shout,key:h.key,x:b3sdClamp((p?p.x:r.x)+34,128,446),y:Math.max(205,(p?p.y:r.g.mid)-r.g.H*.3),t0:t,dur:.75,kind:'cone'}); } }
    B3SD.hat=null; }
  B3SD.labels=B3SD.labels.filter(l=>l.kind!=='count');
  B3SD.log.push({do:'detonate',t,keys,scoops:n});
  B3SD.stacks={}; for(const s of B3SD.shadows) if(s.end==null) s.end=t;
}
// the damage number of a hit of this move (engine/b3-play.js b3Show asks for it): inked letters on the monster's front shoulder (the side that faces the family), bigger hit by hit
function b3sdDamage(key,text,scale,k) { let x=200,y=120; try { const s=b3Spot(key),b=b3FoeBox(key); x=Math.min(548,s.x+b.w*.2); y=Math.max(100,s.y-b.h*.02-(k%2)*12); } catch(e) {}
  B3SD.labels.push({text,key,x,y:Math.max(16,y),t0:B3P.t,dur:.7,kind:'dmg',scale:scale||1}); B3SD.log.push({do:'damage',t:B3P.t,key,text,scale,x,y}); }
// the move is over (or was cut short): nothing of it stays on screen
function b3sdEnd() { const t=B3P.t; B3SD.stacks={}; B3SD.fall=[]; B3SD.hat=null; B3SD.labels=B3SD.labels.filter(l=>l.kind!=='count'); for(const s of B3SD.shadows) if(s.end==null) s.end=t;
  if(Math.abs(b3sdZoomAt(t)-1)>.001) { const cur=b3sdCam(t); B3SD.cam=Object.assign({},B3SD.cam,{from:cur?cur.z:1,to:1,t0:t,dur:.2,f0:cur?{fx:cur.fx,fy:cur.fy}:null}); }
  if(B3SD.step&&(b3sdStepDx(B3SD.step.key,t)||b3sdStepDy(B3SD.step.key,t))) B3SD.step={key:B3SD.step.key,from:b3sdStepDx(B3SD.step.key,t),to:0,fy:b3sdStepDy(B3SD.step.key,t),ty:0,t0:t,dur:.2};
  if(B3SD.wash&&B3SD.wash.to) B3SD.wash=Object.assign({},B3SD.wash,{from:B3SD.wash.to,to:0,t0:t,dur:.2}); }

// ---------- drawing ----------
// under the monsters: the sky wash and the shadows of what is coming down
function b3sdDrawBack(t) {
  const w=B3SD.wash; if(w) { const a=w.from+(w.to-w.from)*b3sdEase((t-w.t0)/w.dur); if(a>.004) { const g=gfx.createLinearGradient(0,0,0,210); g.addColorStop(0,'rgba('+w.rgb+','+a+')'); g.addColorStop(1,'rgba('+w.rgb+',0)'); gfx.fillStyle=g; gfx.fillRect(-60,-60,696,270); } else if(!w.to&&t-w.t0>=w.dur) B3SD.wash=null; }
  if(!B3SD.shadows.length) return; const keep=[];
  for(const s of B3SD.shadows) { const e=t-s.t0; if(e<0) { keep.push(s); continue; } let a=.5; if(s.end!=null) { const q=(t-s.end)/.18; if(q>=1) continue; a*=1-q; }
    let c; try { c=b3sdGeo(s.key,t); } catch(err) { continue; }
    const big=s.big!=null?1+.75*b3sdEase((t-s.big)/.4):1,wd=b3sdClamp(c.W*.42,22,74)*big,k=b3sdEase(e/s.grow)*(1+.07*Math.sin(t*15+s.t0*9));
    gfx.save(); gfx.globalAlpha=a+(big>1?.12:0); gfx.beginPath(); gfx.ellipse(c.x,c.base+1,Math.max(1,wd*k),Math.max(.6,wd*.24*k),0,0,Math.PI*2); gfx.fillStyle='#070403'; gfx.fill(); gfx.restore(); keep.push(s); }
  B3SD.shadows=keep;
}
function b3sdDrawStacks(t) {
  for(const k of Object.keys(B3SD.stacks)) { const S=B3SD.stacks[k]; let ok=true; try { b3Spot(k); } catch(e) { ok=false; } if(!ok) continue;
    S.scoops.forEach((s,i)=>{ const p=b3sdSeat(k,i,t),age=t-s.t0; let sx=1;
      if(age<.1) sx=1.25; else if(age<.2) sx=1.25+(.92-1.25)*((age-.1)/.1); else if(age<.32) sx=.92+.08*((age-.2)/.12);   // squash and stretch on landing
      b3sdPic(B3SD_PIC[s.flavor],p.x,p.y+(1-1/sx)*p.g.sh*.3,p.g.sw,{rot:p.rot,sx,sy:1/sx}); }); }
}
function b3sdDrawFalling(t) {
  const keep=[];
  for(const f of B3SD.fall) { const e=t-f.t0; if(e<0) { keep.push(f); continue; } if(e>=f.dur+.2) continue;   // its landing was lost (the fight ended under it)
    let to; try { to=b3sdSeat(f.key,f.n,t); } catch(err) { continue; }
    const q=Math.min(1,e/f.dur),x0=to.x+150,y0=-to.g.sh,key=B3SD_PIC[f.flavor];   // a steep diagonal from the sky on the family's side: across at a steady pace, down faster and faster
    for(let k=2;k>=1;k--) { const qq=Math.max(0,q-.06*k); b3sdPic(key,x0+(to.x-x0)*qq,y0+(to.y-y0)*qq*qq,to.g.sw*(1-.06*k),{alpha:.2,rot:qq*4}); }
    b3sdPic(key,x0+(to.x-x0)*q,y0+(to.y-y0)*q*q,to.g.sw,{rot:q*4*(1-q*q),sx:.92,sy:1.12}); keep.push(f); }
  B3SD.fall=keep;
}
function b3sdDrawHat(t) {
  const h=B3SD.hat; if(!h) return; let r; try { r=b3sdHatRest(h.key,t); } catch(e) { B3SD.hat=null; return; }
  const e=t-h.t0;
  if(h.landed==null&&e<h.dur) { const q=e/h.dur,y=-r.g.ch*.6+(r.cy+r.g.ch*.6)*q*q; b3sdPic(B3SD_PIC.cone,r.x,y,r.g.cw,{sx:.94,sy:1.08}); return; }
  // jammed on: it squashes with the monster under it, from its rim
  const sy=r.g.sy,sx=1+(1-sy)*.9; b3sdPic(B3SD_PIC.cone,r.x,r.cy+(1-sy)*r.g.ch*.5,r.g.cw,{sx,sy});
}
function b3sdDrawFx(t) {
  if(!B3SD.fx.length) return; const keep=[];
  for(const p of B3SD.fx) { const e=t-p.t0; if(e<0) { keep.push(p); continue; } if(e>p.dur) continue; const q=e/p.dur;
    if(p.kind==='splat') b3sdPic(B3SD_PIC.splat,p.x,p.y,p.w*(.55+.6*Math.min(1,q*2.4)),{alpha:q>.55?(1-q)/.45:1,rot:p.t0*7%6});
    else if(p.kind==='fleck') b3sdPic(B3SD_PIC.splat,p.x+p.vx*e,p.y+p.vy*e+.5*p.g*e*e,p.w,{alpha:q>.7?(1-q)/.3:1,rot:p.rot+p.vr*e});
    else if(p.kind==='fly') b3sdPic(p.key,p.x+p.vx*e,p.y+p.vy*e+.5*p.g*e*e,p.w,{alpha:q>.6?(1-q)/.4:1,rot:p.rot+p.vr*e});
    else if(p.kind==='crumb') b3sdPiece(B3SD_PIC.cone,p.x+p.vx*e,p.y+p.vy*e+.5*p.g*e*e,p.w,p.u,p.v,.14,p.rot+p.vr*e,q>.7?(1-q)/.3:1);
    else if(p.kind==='launch') { const y=p.y-(p.y+90)*q*q; for(let k=3;k>=1;k--) b3sdPic(p.key,p.x,y+k*p.w*.55*(.4+q),p.w*(1-.1*k),{alpha:.22,sy:1+.5*q}); b3sdPic(p.key,p.x,y,p.w,{sy:1+.35*q,sx:1-.12*q}); }
    keep.push(p); }
  B3SD.fx=keep;
}
// words: cream storybook letters with the dark-brown ink outline
function b3sdDrawLabels(t) {
  if(!B3SD.labels.length) return; const keep=[];
  for(const s of B3SD.labels) { const e=t-s.t0; if(e<0) { keep.push(s); continue; } if(e>s.dur) continue; const q=e/s.dur;
    const pop=e<.08?.3+1.05*(e/.08):e<.2?1.35-.35*((e-.08)/.12):1+.05*Math.sin((e-.2)*20)*Math.exp(-(e-.2)*6),px=s.kind==='cone'?26:s.kind==='dmg'?16*s.scale:(s.px||13);
    gfx.save(); gfx.translate(s.x,s.y-(s.kind==='dmg'?q*14:0)); gfx.rotate(s.kind==='cone'?-.06:s.kind==='count'?-.04:0); gfx.scale(pop,pop); gfx.globalAlpha=s.kind==='count'?1:(q>.78?(1-q)/.22:1);
    gfx.font=(s.kind==='count'||s.kind==='cone'?'italic ':'')+'900 '+px+'px Fraunces, Georgia, serif'; gfx.textAlign='center'; gfx.textBaseline='middle'; gfx.lineJoin='round';
    gfx.strokeStyle=B3SD_INK; gfx.lineWidth=s.kind==='cone'?5.4:s.kind==='dmg'?3.6:3.2+(s.px?(s.px-12)*.12:0); gfx.strokeText(s.text,0,0); gfx.fillStyle=s.kind==='dmg'?'#FFE3EA':'#FFF6D6'; gfx.fillText(s.text,0,0); gfx.restore(); keep.push(s); }
  B3SD.labels=keep;
}
function b3sdDrawFront(t) { b3sdDrawStacks(t); b3sdDrawHat(t); b3sdDrawFalling(t); b3sdDrawFx(t); b3sdDrawLabels(t); }
// what a test reads: the stacks as they stand, the camera, and the log of what happened
function b3sdState() { const st={}; for(const k of Object.keys(B3SD.stacks)) st[k]=B3SD.stacks[k].scoops.map(s=>s.flavor); const c=b3sdCam(B3P.t); return {stacks:st,zoom:c?c.z:1,step:B3SD.step?b3sdStepDx(B3SD.step.key,B3P.t):0,falling:B3SD.fall.length,hat:B3SD.hat?{key:B3SD.hat.key,landed:B3SD.hat.landed!=null}:null,shadows:B3SD.shadows.filter(s=>s.end==null).map(s=>s.key),labels:B3SD.labels.map(l=>l.text),log:B3SD.log.slice()}; }

// ---------- the held scoops: a colour for each of the five white scoops in Rose's own videos ----------
// paintedCanvas (engine/painted.js) calls this on the offscreen copy of one clip picture, once, before it is cached. T (data/clips/rose-ic-tint.js) has, per picture, the stack's foot on
// the cone, its top and its half width; the seams between the scoops; and the five colours. Only bright, unsaturated (cream) pixels inside that strip are multiplied by their scoop's
// colour, so the ink lines, the pencil shading and the sprinkles keep their own, and nothing of Rose or the cone is touched.
function b3sdTint(aid,f,g,R) {
  const T=typeof B3SD_TINT!=='undefined'?B3SD_TINT:null; if(!T||!T.enableHeldScoopTint||aid.slice(0,5)!=='clip_') return;
  const C=T.clips[aid.slice(5)],F=C&&C[f]; if(!F) return;
  const ox=R[4]||0,oy=R[5]||0,bx=F[0]+ox,by=F[1]+oy,tx=F[2]+ox,ty=F[3]+oy,hw=F[4],wt=F[5]==null?1:F[5],L=Math.hypot(tx-bx,ty-by); if(!(L>4)||!(wt>0)) return;
  const ux=(tx-bx)/L,uy=(ty-by)/L,x0=Math.max(0,Math.floor(Math.min(bx,tx)-hw-2)),y0=Math.max(0,Math.floor(Math.min(by,ty)-hw-2)),x1=Math.min(g.canvas.width,Math.ceil(Math.max(bx,tx)+hw+2)),y1=Math.min(g.canvas.height,Math.ceil(Math.max(by,ty)+hw+2));
  if(x1<=x0||y1<=y0) return; let im; try { im=g.getImageData(x0,y0,x1-x0,y1-y0); } catch(e) { return; }
  const d=im.data,W=x1-x0,E=[0].concat(T.seams,[1.0001]),FE=.022,col=T.colors;
  for(let y=0;y<y1-y0;y++) for(let x=0;x<W;x++) { const i=(y*W+x)*4; if(!d[i+3]) continue;
    const px=x+x0-bx,py=y+y0-by,al0=(px*ux+py*uy)/L,sd=Math.abs(-px*uy+py*ux); if(al0<-.04||al0>1.05||sd>=hw) continue;
    const r=d[i],gg=d[i+1],b=d[i+2],mx=Math.max(r,gg,b),mn=Math.min(r,gg,b),w=Math.max(0,Math.min(1,(mn-95)/45))*Math.max(0,Math.min(1,(85-(mx-mn))/30))*wt; if(w<=0) continue;
    const al=al0+.03*Math.min(1,sd/hw)*Math.min(1,sd/hw); let cr=0,cg=0,cb=0,tw=0;   // a scoop's skirt sags over the one below at its sides, so a seam bows toward the cone away from the middle
    for(let k=0;k<5;k++) { const wb=(k?Math.max(0,Math.min(1,(al-E[k])/FE+.5)):1)*(k<4?Math.max(0,Math.min(1,(E[k+1]-al)/FE+.5)):1); if(wb>0) { cr+=wb*col[k][0]; cg+=wb*col[k][1]; cb+=wb*col[k][2]; tw+=wb; } }
    if(!tw) continue; d[i]=r+(r*cr/tw/255-r)*w; d[i+1]=gg+(gg*cg/tw/255-gg)*w; d[i+2]=b+(b*cb/tw/255-b)*w; }
  g.putImageData(im,x0,y0);
}
