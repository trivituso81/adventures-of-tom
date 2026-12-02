'use strict';
// engine/b3-sundae.js (sundaestack1, Tom's work order of 2026-12-01): the drawn show of Rose's Ice Cream Fling, "Slapstick Sundae Stack".
// Everything here is drawn on the fight canvas by code (no picture, no video, no paid call). The move file (data/moves/move-double-lamby-return-cart-blitz.json)
// calls it through stage steps that engine/b3-stage.js hands over (b3gDo): `cam`, `streak`, `shadow`, `scoop`, `conehat`, `detonate`.
//   cam      {zoom, in}            the whole field eases to that zoom about the mover (1 = the full field); {tug: px, dur} a short pull up and back
//   streak   {from: anchor, dur}   a cream and rainbow-sprinkle streak straight up past the top edge
//   shadow   {grow}                a dark wobbling shadow grows on the ground under every monster a hit of this move lands on, until the stacks burst
//   scoop    {flavor, for_hit, dur, shout}  one drawn scoop drops on a steep diagonal onto the top of its monster's stack, splats in its own flavor and stays there
//   conehat  {for_hit, dur, shout} the giant upside-down waffle cone with a cherry drops straight down onto that monster's stack
//   detonate {}                    every stack on every monster bursts at once into cream and sprinkles; the shadows go
// The stack of each monster is B3SD.stacks[key] (the `sundaeStack` of the work order): it lives only while the move plays.
const B3SD={cam:{from:1,to:1,t0:0,dur:0,key:null},tug:null,streaks:[],shadows:[],fall:[],stacks:{},bits:[],shouts:[],hat:null,log:[]};
const B3SD_INK='#3A2618';
const B3SD_FLAVORS={
  vanilla:{fill:'#FFF6D6',shade:'#EBD9A6',name:'Vanilla Bean'},
  strawberry:{fill:'#FFB3C6',shade:'#F08CA6',name:'Strawberry Swirl'},
  chocolate:{fill:'#7B4B3A',shade:'#5E3528',name:'Dutch Chocolate'},
  mint:{fill:'#B8F2D0',shade:'#8FD9B0',name:'Mint Chip'},
  birthday:{fill:'#FFF0F5',shade:'#F3CFDD',name:'Birthday Cake'}};
const B3SD_RAINBOW=['#FF5E7E','#FFA63D','#FFE04A','#5FD38A','#55B8FF','#B58CFF'];
const B3SD_R=14;   // a scoop's radius, in field pixels (the field is 576 by 324)
function b3sdReset() { Object.assign(B3SD,{cam:{from:1,to:1,t0:0,dur:0,key:null},tug:null,streaks:[],shadows:[],fall:[],stacks:{},bits:[],shouts:[],hat:null,log:[]}); }
const b3sdEase=q=>{ q=Math.max(0,Math.min(1,q)); return q*q*(3-2*q); };
// a fixed "random" number from two whole numbers, so a scoop's chips and drips are the same every frame
const b3sdRnd=(a,b)=>{ const x=Math.sin(a*127.1+b*311.7)*43758.5453; return x-Math.floor(x); };

// ---------- the camera ----------
function b3sdZoomAt(t) { const c=B3SD.cam; if(!c.dur) return c.to; return c.from+(c.to-c.from)*b3sdEase((t-c.t0)/c.dur); }
// b3Draw asks this once a frame: null, or how to move the field ({z, fx, fy, dy})
function b3sdCam(t) {
  const z=b3sdZoomAt(t); let dy=0;
  if(B3SD.tug) { const q=(t-B3SD.tug.t0)/B3SD.tug.dur; if(q>=1) B3SD.tug=null; else if(q>=0) dy=B3SD.tug.px*Math.sin(Math.PI*q); }
  if(Math.abs(z-1)<.0005&&!dy) return null;
  let fx=288,fy=200; try { if(B3SD.cam.key) { const s=b3Spot(B3SD.cam.key); fx=s.x; fy=s.y; } } catch(e) {}
  return {z,fx,fy,dy};
}
// ---------- where a monster's stack stands ----------
function b3sdCrown(key,t) {
  const s=b3Spot(key); let dx=0; try { const A=B3P.fa[key],S=A&&A.stage; if(S&&S.kind!=='squash') { const q=(t-S.t0)/S.dur; if(q>=0&&q<1) dx=-S.px*Math.sin(Math.PI*Math.min(1,q)*.5)*(q<.5?1:2*(1-q)); } } catch(e) {}
  // Five scoops and the cone's tip with its cherry need about 8.6 scoop radii above the crown. A monster whose head is near the top of the screen gets a smaller sundae (down to .72),
  // and what still does not fit sinks the stack's foot into the top of its head, so the cherry is never cut off by the screen edge.
  const need=B3SD_R*8.6,room=s.top-6,k=Math.max(.8,Math.min(1,room/need)),r=B3SD_R*k,sink=Math.max(0,need*k-room);
  return {x:s.x+dx,y:s.top+3+sink,step:r*1.2,r,base:s.base};
}
function b3sdStack(key) { return B3SD.stacks[key]||(B3SD.stacks[key]={scoops:[],last:0}); }
// the middle of the n-th scoop (0 is the lowest) of a monster's stack, with the tower's sway
function b3sdSeat(key,n,t) {
  const c=b3sdCrown(key,t),S=B3SD.stacks[key],amp=S?.45+1.9*Math.exp(-Math.max(0,t-S.last)*3.2):0;
  return {x:c.x+Math.sin(t*8+n*.7)*amp*(n+1)*.45,y:c.y-c.r*.75-n*c.step,r:c.r};
}

// ---------- drawing one scoop, storybook style: fine dark-brown ink line, pastel fill, a warm highlight on the upper left ----------
function b3sdScoopPath(r) {
  gfx.beginPath(); gfx.arc(0,-r*.12,r,Math.PI*1.02,Math.PI*1.98,false);
  const n=5,w=2*r/n; for(let i=0;i<n;i++) { const x0=r-i*w; gfx.quadraticCurveTo(x0-w*.5,r*.62+(i%2?r*.1:r*.2),x0-w,r*.2); }   // the ruffled skirt along the bottom
  gfx.closePath();
}
function b3sdDrawScoop(fl,x,y,r,o) {
  const F=B3SD_FLAVORS[fl]||B3SD_FLAVORS.vanilla,seed=(o&&o.seed)||1;
  gfx.save(); gfx.translate(x,y); if(o&&o.rot) gfx.rotate(o.rot); gfx.scale((o&&o.sx)||1,(o&&o.sy)||1); if(o&&o.alpha!=null) gfx.globalAlpha=o.alpha;
  b3sdScoopPath(r); gfx.fillStyle=F.fill; gfx.fill();
  gfx.save(); gfx.clip();
  // soft shade on the lower right, warm light on the upper left
  let g=gfx.createRadialGradient(r*.5,r*.45,r*.1,r*.2,r*.1,r*1.5); g.addColorStop(0,F.shade); g.addColorStop(1,'rgba(0,0,0,0)'); gfx.globalAlpha*=.75; gfx.fillStyle=g; gfx.fillRect(-r*1.3,-r*1.3,r*2.6,r*2.6); gfx.globalAlpha/=.75;
  if(fl==='strawberry') { gfx.strokeStyle='#F27FA0'; gfx.lineWidth=r*.16; gfx.lineCap='round'; gfx.beginPath(); gfx.moveTo(-r*.8,r*.05); gfx.bezierCurveTo(-r*.3,-r*.75,r*.25,r*.35,r*.8,-r*.3); gfx.stroke(); gfx.strokeStyle='#FFE1EA'; gfx.lineWidth=r*.08; gfx.beginPath(); gfx.moveTo(-r*.55,-r*.5); gfx.bezierCurveTo(-r*.1,-r*.95,r*.3,-r*.2,r*.7,-r*.65); gfx.stroke(); }
  else if(fl==='vanilla') { gfx.fillStyle='#6B4A2E'; for(let i=0;i<7;i++) gfx.fillRect((b3sdRnd(seed,i)-.5)*r*1.5,(b3sdRnd(i,seed+3)-.6)*r*1.2,.9,.9); }
  else if(fl==='mint') { gfx.fillStyle=B3SD_INK; for(let i=0;i<7;i++) { gfx.save(); gfx.translate((b3sdRnd(seed,i)-.5)*r*1.5,(b3sdRnd(i,seed+5)-.62)*r*1.25); gfx.rotate(b3sdRnd(i,seed)*3); gfx.fillRect(-r*.13,-r*.08,r*.26,r*.16); gfx.restore(); } }
  else if(fl==='birthday') { for(let i=0;i<10;i++) { gfx.save(); gfx.translate((b3sdRnd(seed,i)-.5)*r*1.55,(b3sdRnd(i,seed+7)-.62)*r*1.25); gfx.rotate(b3sdRnd(i,seed+1)*3); gfx.fillStyle=B3SD_RAINBOW[i%6]; gfx.fillRect(-r*.14,-r*.05,r*.28,r*.1); gfx.restore(); } }
  g=gfx.createRadialGradient(-r*.42,-r*.52,0,-r*.42,-r*.52,r*.75); g.addColorStop(0,'rgba(255,250,232,.85)'); g.addColorStop(1,'rgba(255,250,232,0)'); gfx.fillStyle=g; gfx.fillRect(-r*1.3,-r*1.3,r*2.6,r*2.6);
  gfx.restore();
  b3sdScoopPath(r); gfx.strokeStyle=B3SD_INK; gfx.lineWidth=1.1; gfx.lineJoin='round'; gfx.stroke();
  gfx.restore();
}
// small syrup drips under a scoop that sits on a stack: they grow for a moment, then hang
function b3sdDrawDrips(fl,x,y,r,age,seed) {
  const F=B3SD_FLAVORS[fl]||B3SD_FLAVORS.vanilla; gfx.save(); gfx.translate(x,y);
  for(let i=0;i<2;i++) { const dx=(b3sdRnd(seed,i+11)-.5)*r*1.3,len=(2.5+b3sdRnd(seed,i+13)*4.5)*Math.min(1,age/.6),y0=r*.42;
    gfx.beginPath(); gfx.moveTo(dx-1.3,y0); gfx.lineTo(dx-1.1,y0+len); gfx.arc(dx,y0+len,1.3,Math.PI,0,true); gfx.lineTo(dx+1.3,y0); gfx.closePath(); gfx.fillStyle=F.fill; gfx.fill(); gfx.strokeStyle=B3SD_INK; gfx.lineWidth=.7; gfx.stroke(); }
  gfx.restore();
}
// the giant upside-down waffle cone: golden, crosshatched, its tip up, a red cherry on the tip
function b3sdDrawCone(x,y,h,o) {
  const w=h*.62; gfx.save(); gfx.translate(x,y); gfx.scale((o&&o.sx)||1,(o&&o.sy)||1); if(o&&o.alpha!=null) gfx.globalAlpha=o.alpha;
  const path=()=>{ gfx.beginPath(); gfx.moveTo(0,-h); gfx.lineTo(w*.5,0); gfx.quadraticCurveTo(0,h*.09,-w*.5,0); gfx.closePath(); };
  path(); const g=gfx.createLinearGradient(-w*.5,-h,w*.5,0); g.addColorStop(0,'#FFDF8E'); g.addColorStop(.55,'#F0B24A'); g.addColorStop(1,'#C98328'); gfx.fillStyle=g; gfx.fill();
  gfx.save(); gfx.clip(); gfx.strokeStyle='rgba(122,74,24,.8)'; gfx.lineWidth=.9;
  for(let i=-8;i<=8;i++) { gfx.beginPath(); gfx.moveTo(i*h*.13-h,-h); gfx.lineTo(i*h*.13,0+h*.1); gfx.stroke(); gfx.beginPath(); gfx.moveTo(i*h*.13+h,-h); gfx.lineTo(i*h*.13,0+h*.1); gfx.stroke(); }
  gfx.restore();
  // the rim
  gfx.beginPath(); gfx.ellipse(0,0,w*.5,h*.06,0,0,Math.PI*2); gfx.fillStyle='#E8A640'; gfx.fill(); gfx.strokeStyle=B3SD_INK; gfx.lineWidth=1.1; gfx.stroke();
  path(); gfx.strokeStyle=B3SD_INK; gfx.lineWidth=1.2; gfx.lineJoin='round'; gfx.stroke();
  // the cherry, bouncing on the tip
  const b=(o&&o.bounce)||0,cy=-h-h*.1-b,cr=h*.115;
  gfx.strokeStyle='#4E7A2E'; gfx.lineWidth=1; gfx.beginPath(); gfx.moveTo(0,cy-cr*.7); gfx.quadraticCurveTo(cr*.3,cy-cr*2.2,cr*1.5,cy-cr*2.4); gfx.stroke();
  gfx.beginPath(); gfx.arc(0,cy,cr,0,Math.PI*2); gfx.fillStyle='#D8232F'; gfx.fill(); gfx.strokeStyle=B3SD_INK; gfx.lineWidth=1; gfx.stroke();
  gfx.beginPath(); gfx.arc(-cr*.35,cy-cr*.35,cr*.3,0,Math.PI*2); gfx.fillStyle='rgba(255,236,230,.9)'; gfx.fill();
  gfx.restore();
}

// ---------- bits that fly: cream droplets and rainbow jimmies ----------
function b3sdBurst(x,y,fl,n,power,t0) {
  const F=B3SD_FLAVORS[fl]||B3SD_FLAVORS.vanilla;
  for(let i=0;i<n;i++) { const a=(i/n)*Math.PI*2+Math.random()*.5,v=power*(.55+Math.random()*.6);
    B3SD.bits.push({kind:'drop',x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v-power*.35,g:power*2.2,r:1.6+Math.random()*2,color:F.fill,t0,dur:.45+Math.random()*.2}); }
  for(let i=0;i<n;i++) { const a=(i/n)*Math.PI*2+Math.random()*.8,v=power*(.7+Math.random()*.7);
    B3SD.bits.push({kind:'jimmy',x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v-power*.4,g:power*1.8,w:2.2+Math.random()*1.6,rot:Math.random()*3,vr:(Math.random()-.5)*14,color:B3SD_RAINBOW[i%6],t0,dur:.5+Math.random()*.25}); }
}
function b3sdDrawBits(t) {
  if(!B3SD.bits.length) return; const keep=[];
  for(const p of B3SD.bits) { const e=t-p.t0; if(e<0) { keep.push(p); continue; } if(e>p.dur) continue; const q=e/p.dur,x=p.x+p.vx*e,y=p.y+p.vy*e+.5*p.g*e*e;
    gfx.save(); gfx.globalAlpha=q>.75?(1-q)/.25:1; gfx.translate(x,y);
    if(p.kind==='drop') { gfx.beginPath(); gfx.arc(0,0,p.r,0,Math.PI*2); gfx.fillStyle=p.color; gfx.fill(); gfx.strokeStyle=B3SD_INK; gfx.lineWidth=.7; gfx.stroke(); }
    else { gfx.rotate(p.rot+p.vr*e); gfx.fillStyle=p.color; gfx.fillRect(-p.w,-.9,p.w*2,1.8); }
    gfx.restore(); keep.push(p); }
  B3SD.bits=keep;
}

// ---------- the steps (engine/b3-stage.js b3gDo hands these over) ----------
// keys of the monsters the hits of this move land on, each once
function b3sdFoesOf(ctx) { const out=[]; for(const H of ctx.hitTgts||[]) for(const k of H||[]) if(k&&k[0]==='f'&&!out.includes(k)) out.push(k); if(!out.length) for(const k of ctx.tgts||[]) if(k&&k[0]==='f'&&!out.includes(k)) out.push(k); return out; }
function b3sdDo(a,ctx,now) {
  switch(a.do) {
    case 'cam':
      if(a.tug) { B3SD.tug={t0:now,dur:a.dur||.22,px:a.tug}; B3SD.log.push({do:'tug',t:now,px:a.tug}); }
      if(a.zoom) { const cur=b3sdZoomAt(now); B3SD.cam={from:cur,to:Math.max(1,Math.min(1.5,a.zoom)),t0:now,dur:Math.max(.01,a.in||.3),key:ctx.src}; B3SD.log.push({do:'cam',t:now,zoom:B3SD.cam.to,in:B3SD.cam.dur}); }
      return true;
    case 'streak': { const p=b3gPt(a.from||'above_self',ctx); B3SD.streaks.push({x:p.x,y:p.y,t0:now,dur:a.dur||.38}); B3SD.log.push({do:'streak',t:now,x:p.x,y:p.y}); return true; }
    case 'shadow': { for(const k of b3sdFoesOf(ctx)) if(!B3SD.shadows.some(s=>s.key===k)) B3SD.shadows.push({key:k,t0:now,grow:a.grow||.3,end:null}); B3SD.log.push({do:'shadow',t:now,keys:b3sdFoesOf(ctx)}); return true; }
    case 'scoop': {
      const key=(ctx.tgts||[])[0]; if(!key) return true;
      const S=b3sdStack(key),n=S.scoops.length+B3SD.fall.filter(f=>f.key===key).length;
      const f={key,n,flavor:a.flavor||'vanilla',t0:now,dur:a.dur||.26,shout:a.shout||null,seed:(a.for_hit||1)*7+n,hit:a.for_hit||0,run:B3G.run};
      B3SD.fall.push(f); b3After(f.dur,()=>{ if(B3SD.fall.includes(f)) { B3SD.fall=B3SD.fall.filter(x=>x!==f); b3sdLand(f,B3P.t); } });   // it lands on the fight's clock, so a slow frame cannot land it after the burst
      return true; }
    case 'conehat': { const key=(ctx.tgts||[])[0]; if(!key) return true; const h=B3SD.hat={key,t0:now,dur:a.dur||.3,shout:a.shout||null,landed:false,gone:null}; b3After(h.dur-.001,()=>{ if(B3SD.hat===h) b3sdHatLand(h,B3P.t); }); return true; }
    case 'detonate': b3sdDetonate(now); return true;
  }
  return false;
}
function b3sdShout(text,x,y,t0,big,key) { if(!text) return;
  for(const o of B3SD.shouts) if(!o.big&&!o.dmg&&o.key===key&&o.t0+o.dur>t0+.07) o.dur=Math.max(.01,t0+.07-o.t0);   // the count before this one steps aside at once, so two never sit on each other
  B3SD.shouts.push({text,key,x:Math.max(big?110:46,Math.min(big?466:530,x)),y:Math.max(big?22:14,y),t0,dur:big?1.6:.62,big:!!big,tilt:(Math.random()-.5)*.24}); }
// sundaestack1: the damage number of a hit of this move (engine/b3-play.js b3Show asks for it): the same inked letters, to the left of the monster, bigger hit by hit (`scale`)
function b3sdDamage(key,text,scale,k) { let x=200,y=120; try { const s=b3Spot(key),b=b3FoeBox(key); x=s.x-Math.min(b.w*.5,70)-6; y=s.y-18-(k%3)*13; } catch(e) {}
  B3SD.shouts.push({text,key,dmg:true,scale:scale||1,x:Math.max(26,x),y:Math.max(16,y),t0:B3P.t,dur:.8,big:false,tilt:(Math.random()-.5)*.16}); B3SD.log.push({do:'damage',t:B3P.t,key,text,scale}); }
function b3sdHatLand(h,t) { if(h.landed) return; h.landed=true; let c; try { c=b3sdCrown(h.key,t); } catch(e) { return; }
  const S=B3SD.stacks[h.key],n=S?S.scoops.length:0,top=n?b3sdSeat(h.key,n-1,t):{x:c.x,y:c.y};
  b3sdShout(h.shout,250,132,t,true,h.key); /* mid-field: clear of the ribbon the callout layer hangs under the turn bar */ B3SD.log.push({do:'cone',t,key:h.key,x:top.x,y:top.y,over:n}); }
function b3sdLand(f,t) {
  const S=b3sdStack(f.key); S.scoops.push({flavor:f.flavor,t0:t,seed:f.seed}); S.last=t;
  const p=b3sdSeat(f.key,S.scoops.length-1,t); b3sdBurst(p.x,p.y+p.r*.3,f.flavor,9,95,t);
  b3sdShout(f.shout,p.x+56,p.y-2,t,false,f.key);
  B3SD.log.push({do:'land',t,key:f.key,hit:f.hit,flavor:f.flavor,height:S.scoops.length,x:p.x,y:p.y});
}
function b3sdDetonate(t) {
  if(B3SD.hat&&!B3SD.hat.landed) b3sdHatLand(B3SD.hat,t);   // the cone and the burst share a moment: the cone lands first
  const keys=Object.keys(B3SD.stacks); let n=0;
  for(const k of keys) { const S=B3SD.stacks[k]; S.scoops.forEach((s,i)=>{ const p=b3sdSeat(k,i,t); b3sdBurst(p.x,p.y,s.flavor,13,170,t); n++; }); }
  if(B3SD.hat) B3SD.hat.gone=t;
  B3SD.log.push({do:'detonate',t,keys,scoops:n});
  B3SD.stacks={}; for(const s of B3SD.shadows) if(s.end==null) s.end=t;
}
// the move is over (or was cut short): nothing of it stays on screen
function b3sdEnd() { const t=B3P.t; B3SD.stacks={}; B3SD.fall=[]; B3SD.hat=null; for(const s of B3SD.shadows) if(s.end==null) s.end=t; if(Math.abs(b3sdZoomAt(t)-1)>.001) B3SD.cam={from:b3sdZoomAt(t),to:1,t0:t,dur:.2,key:B3SD.cam.key}; }

// ---------- drawing ----------
// under the monsters: the shadows of what is coming down
function b3sdDrawBack(t) {
  if(!B3SD.shadows.length) return; const keep=[];
  for(const s of B3SD.shadows) { const e=t-s.t0; if(e<0) { keep.push(s); continue; } let a=.5; if(s.end!=null) { const q=(t-s.end)/.18; if(q>=1) continue; a*=1-q; }
    let c; try { c=b3sdCrown(s.key,t); } catch(err) { continue; }
    let w=30; try { w=Math.max(22,Math.min(70,b3FoeBox(s.key).w*.42)); } catch(err) {}
    const k=b3sdEase(e/s.grow)*(1+.07*Math.sin(t*15+s.t0*9));
    gfx.save(); gfx.globalAlpha=a; gfx.beginPath(); gfx.ellipse(c.x,c.base+1,Math.max(1,w*k),Math.max(.6,w*.24*k),0,0,Math.PI*2); gfx.fillStyle='#070403'; gfx.fill(); gfx.restore(); keep.push(s); }
  B3SD.shadows=keep;
}
function b3sdDrawStreaks(t) {
  if(!B3SD.streaks.length) return; const keep=[];
  for(const s of B3SD.streaks) { const e=t-s.t0; if(e<0) { keep.push(s); continue; } if(e>s.dur) continue; const q=e/s.dur,span=s.y+50;
    const head=s.y-span*Math.min(1,q/.45),tail=s.y-span*Math.max(0,(q-.35)/.65);   // the head is past the top edge before half the time; the tail follows it out
    gfx.save(); gfx.globalCompositeOperation='lighter';
    const g=gfx.createLinearGradient(0,tail,0,head); g.addColorStop(0,'rgba(255,246,214,0)'); g.addColorStop(.4,'rgba(255,246,214,.7)'); g.addColorStop(1,'rgba(255,255,246,.95)');
    gfx.fillStyle=g; gfx.beginPath(); gfx.moveTo(s.x-9,tail); gfx.lineTo(s.x-4,head); gfx.lineTo(s.x+4,head); gfx.lineTo(s.x+9,tail); gfx.closePath(); gfx.fill();
    gfx.restore();
    for(let i=0;i<14;i++) { const u=b3sdRnd(i,3),yy=tail+(head-tail)*u,xx=s.x+(b3sdRnd(i,5)-.5)*22; if(yy>s.y) continue; gfx.fillStyle=B3SD_RAINBOW[i%6]; gfx.globalAlpha=(1-q)*.95; gfx.fillRect(xx-.9,yy,1.8,7+b3sdRnd(i,9)*9); }
    gfx.globalAlpha=1; keep.push(s); }
  B3SD.streaks=keep;
}
function b3sdDrawStacks(t) {
  for(const k of Object.keys(B3SD.stacks)) { const S=B3SD.stacks[k]; let ok=true; try { b3Spot(k); } catch(e) { ok=false; } if(!ok) continue;
    S.scoops.forEach((s,i)=>{ const p=b3sdSeat(k,i,t),age=t-s.t0; let sx=1;
      if(age<.12) sx=1.25; else if(age<.24) sx=1.25+(.92-1.25)*((age-.12)/.12); else if(age<.38) sx=.92+(1-.92)*((age-.24)/.14);   // squash and stretch on landing: 1.25, .92, 1
      b3sdDrawDrips(s.flavor,p.x,p.y,p.r,age,s.seed); b3sdDrawScoop(s.flavor,p.x,p.y,p.r,{sx,sy:1/sx,seed:s.seed}); }); }
}
function b3sdDrawFalling(t) {
  const keep=[];
  for(const f of B3SD.fall) { const e=t-f.t0; if(e<0) { keep.push(f); continue; }
    if(e>=f.dur+.2) continue;   // its landing was lost (the fight ended under it)
    let to; try { to=b3sdSeat(f.key,f.n,t); } catch(err) { continue; }
    const q=Math.min(1,e/f.dur),R=to.r,x0=to.x+118,y0=-26,x=x0+(to.x-x0)*q,y=y0+(to.y-y0)*q*q;   // a steep diagonal from the sky on the family's side: across at a steady pace, down faster and faster
    for(let k=3;k>=1;k--) { const qq=Math.max(0,q-.07*k); b3sdDrawScoop(f.flavor,x0+(to.x-x0)*qq,y0+(to.y-y0)*qq*qq,R*(1-.08*k),{alpha:.16,seed:f.seed}); }
    b3sdDrawScoop(f.flavor,x,y,R,{rot:q*5,sx:.9,sy:1.14,seed:f.seed}); keep.push(f); }
  B3SD.fall=keep;
}
function b3sdDrawHat(t) {
  const h=B3SD.hat; if(!h) return; let c; try { c=b3sdCrown(h.key,t); } catch(e) { B3SD.hat=null; return; }
  const e=t-h.t0,S=B3SD.stacks[h.key],n=S?S.scoops.length:0,H=c.r*5.2;   // giant: as tall as four scoops
  if(h.gone!=null) {   // after the burst: the cone hops up, tips and fades
    const q=(t-h.gone)/.55; if(q>=1) { B3SD.hat=null; return; }
    gfx.save(); gfx.translate(h.restX+q*26,h.restY-Math.sin(Math.PI*q)*46); gfx.rotate(q*1.1); b3sdDrawCone(0,0,H,{alpha:1-q*q,bounce:0}); gfx.restore(); return; }
  // a party hat: the cone is hollow, so it comes down over the top of the stack; its tip stands 1.3 radii above the top scoop
  const seat=n?b3sdSeat(h.key,n-1,t):null,restX=seat?seat.x:c.x,restY=(seat?seat.y-c.r*2.3:c.y-c.r*2.3)+H;
  h.restX=restX; h.restY=restY;
  if(e<h.dur) { const q=e/h.dur; b3sdDrawCone(restX,-H*.2+(restY+H*.2)*q*q,H,{sx:.92,sy:1.1,bounce:0}); return; }
  const age=e-h.dur,sx=age<.1?1.22:age<.22?1.22+(.94-1.22)*((age-.1)/.12):age<.34?.94+.06*((age-.22)/.12):1;
  b3sdDrawCone(restX,restY,H,{sx,sy:1/sx,bounce:Math.abs(Math.sin(age*13))*7*Math.exp(-age*3.2)});
}
// the counter by each landing: bouncy letters with the ink outline
function b3sdDrawShouts(t) {
  if(!B3SD.shouts.length) return; const keep=[];
  for(const s of B3SD.shouts) { const e=t-s.t0; if(e<0) { keep.push(s); continue; } if(e>s.dur) continue; const q=e/s.dur;
    const pop=e<.09?.3+1.05*(e/.09):e<.2?1.35-.35*((e-.09)/.11):1+.04*Math.sin((e-.2)*18)*Math.exp(-(e-.2)*5),px=s.big?26:s.dmg?17*s.scale:13;
    gfx.save(); gfx.translate(s.x,s.y-(s.big?0:q*(s.dmg?14:8))); gfx.rotate(s.tilt*(s.big?.5:1)); gfx.scale(pop,pop); gfx.globalAlpha=q>.8?(1-q)/.2:1;
    gfx.font='900 '+px+'px Fraunces, Georgia, serif'; gfx.textAlign='center'; gfx.textBaseline='middle'; gfx.lineJoin='round';
    gfx.strokeStyle=B3SD_INK; gfx.lineWidth=s.big?5:3.4; gfx.strokeText(s.text,0,0);
    if(s.big) { const g=gfx.createLinearGradient(-90,0,90,0); B3SD_RAINBOW.forEach((c,i)=>g.addColorStop(i/5,c)); gfx.fillStyle=g; } else gfx.fillStyle=s.dmg?'#FFD9E2':'#FFF6D6';
    gfx.fillText(s.text,0,0); gfx.restore(); keep.push(s); }
  B3SD.shouts=keep;
}
function b3sdDrawFront(t) { b3sdDrawStreaks(t); b3sdDrawStacks(t); b3sdDrawHat(t); b3sdDrawFalling(t); b3sdDrawBits(t); b3sdDrawShouts(t); }
// what a test reads: the stacks as they stand, the camera, and the log of what happened
function b3sdState() { const st={}; for(const k of Object.keys(B3SD.stacks)) st[k]=B3SD.stacks[k].scoops.map(s=>s.flavor); return {stacks:st,zoom:b3sdZoomAt(B3P.t),falling:B3SD.fall.length,hat:B3SD.hat?{key:B3SD.hat.key,landed:B3SD.hat.landed}:null,shadows:B3SD.shadows.filter(s=>s.end==null).map(s=>s.key),log:B3SD.log.slice()}; }
