'use strict';
// engine/vfx-library.js (vfxlib1, 2026-11-26): the first 8 effects of the Stage 2C shared VFX library (art-factory/aot-stage2c-vfx-library-v11.json),
// in the library's order: clobber_impact, sizzle_wave, drench_splash, razzle_beam_arc, racket_rings, detonation_pops, composure_break, heal_cleanse.
// Each one is drawn in code on a Canvas (no painted frames), takes the params its library entry lists, and has defaults so a move that names no
// params still draws. Signature (g,x,y,u,z,p): g the canvas, x,y the middle of the unit it lands on, u 0..1 through the effect's own length
// (P1_VFX_MS), z the phone scale, p the params or null. engine/b3-vfx.js draws them from the moment a move's first hit lands, on the foe (the heal on
// the member playing the move: P1_VFX_SELF). They add themselves to P1_VFX, so a move's libraryAssets in data/guide-manifest.json pick them up.
// The party stands on the right of the screen and the foe on the left, so every swing, spray, bolt and beam comes in from the right.
// Effects 9 to 15 (shield, chevrons, badges, the four projectiles) are further down (vfxlib2).
// vfxpaint2 and vfxpaint3 (2026-11-29, 11-30): every effect now draws Tom's approved painted pictures (engine/vfx-paint.js, art/vfx/) for what it shows; code keeps the timing, the
// motion and the small screen-rule marks (pips, chips, letters, status icons, tethers). The three projectile engines and Michael's sprint have no picture. Sound (sfxHook names only) is played by a move's spec (an effect's `sfx`).
const VL_TAU=Math.PI*2, VL_INK='#3b2a1a';
const vlRnd=n=>{ const s=Math.sin(n*127.1+311.7)*43758.5453; return s-Math.floor(s); };   // the same n gives the same number, so every frame redraws the same particles
const vlClamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const vlEase=u=>1-Math.pow(1-u,3);
const vlBack=u=>{ const c=1.70158; return 1+(c+1)*Math.pow(u-1,3)+c*Math.pow(u-1,2); };   // overshoots, then settles: the pop of a lettered callout
const vlFade=(u,a)=>u<1-a?1:Math.max(0,(1-u)/a);   // opaque, then fades over the last fraction a of the effect
const vlP=(p,d)=>Object.assign({},d,p||{});
const vlLerp=(a,b,t)=>a+(b-a)*t;
const vlSm=u=>u*u*(3-2*u);   // smoothstep: eases in and out, so a vehicle spends its time crossing the screen
function vlStar(g,x,y,R,r,spikes,rot){ g.beginPath(); for(let i=0;i<spikes*2;i++){ const a=rot+i*Math.PI/spikes, q=i%2?r:R; i?g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q):g.moveTo(x+Math.cos(a)*q,y+Math.sin(a)*q); } g.closePath(); }
function vlDrop(g,x,y,r,col){ g.fillStyle=col; g.beginPath(); g.arc(x,y,r,0,VL_TAU); g.fill(); g.fillStyle='#fff'; g.globalAlpha*=.7; g.beginPath(); g.arc(x-r*.3,y-r*.3,r*.3,0,VL_TAU); g.fill(); g.globalAlpha/=.7; }
function vlBolt(g,x0,y0,x1,y1,seed,jag){ const n=9, dx=x1-x0, dy=y1-y0, L=Math.hypot(dx,dy)||1; g.beginPath(); g.moveTo(x0,y0);
  for(let i=1;i<n;i++){ const t=i/n, o=(vlRnd(seed+i*3.1)-.5)*2*jag; g.lineTo(x0+dx*t-dy/L*o,y0+dy*t+dx/L*o); } g.lineTo(x1,y1); }

// 1. Clobber Kinetic Impact Burst: { hits: 1..7, intervalMs: 110, scale: 0.8..1.8, pierceShield: bool, color }
const VL_CLOBBER_HIT_MS=450;
function vlClobber(g,x,y,u,z,p){ p=vlP(p,{hits:1,intervalMs:110,scale:1,pierceShield:false,color:'#d97706'});
  const n=vlClamp(Math.round(p.hits)||1,1,7), total=VL_CLOBBER_HIT_MS+(n-1)*p.intervalMs, t=u*total, s=vlClamp(p.scale,.8,1.8)*z, tint=p.color&&String(p.color).toLowerCase()!=='#d97706'?p.color:null;
  for(let k=0;k<n;k++){ const lu=(t-k*p.intervalMs)/VL_CLOBBER_HIT_MS; if(lu<0||lu>1) continue;
    const cx=x+(n>1?(vlRnd(k+1)-.5)*30*s:0), cy=y+(n>1?(vlRnd(k+9)-.5)*26*s:0);
    vpDraw(g,'clobber-impact',cx,cy,96*s,lu,{tint,rot:k*.4}); }   // the painted impact (art/vfx/clobber-impact.webp, vfxpaint3), its 8 frames played again at each hit
  if(p.pierceShield&&u<.7){ const a=1-u/.7; g.save(); g.globalAlpha=a; g.strokeStyle='#fff'; g.lineWidth=3*z; g.shadowColor=VL_INK; g.shadowBlur=3*z;   // the crack that goes through a shield (a status marker, kept as a small drawn line)
    for(let k=0;k<3;k++){ vlBolt(g,x,y,x+Math.cos(k*2.1+.5)*46*z,y+Math.sin(k*2.1+.5)*46*z,k*7,7*z); g.stroke(); } g.restore(); } }

// 2. Sizzle Heat Wave & Burn Embers: { scope: 'single'|'aoe'|'dual', applyToasty, fiveAlarm, triggerTicks: 0..2 }
function vlSizzle(g,x,y,u,z,p){ p=vlP(p,{scope:'single',applyToasty:false,fiveAlarm:false,triggerTicks:0});
  const H=vlH(p,z), wide=p.scope==='aoe'?1.7:p.scope==='dual'?1.3:1, W=70*z*wide, a=vlFade(u,.35), bx=x+W*.5-u*W; g.save();
  vpDraw(g,'sizzle-wave',bx,y+H*.18,0,u,{w:W*2.2,h:W*1.5,alpha:a});   // the painted heat wave and its rising embers (art/vfx/sizzle-wave.webp), rolling across the target from the party side
  if(p.fiveAlarm) vpDraw(g,'sizzle-wave',x,y+H*.08,0,vlClamp(.2+u*.6,0,1),{w:W*1.6,h:W*1.9,f0:1,f1:4,alpha:a});   // Five-Alarm: a second, taller wall of flame on the target
  if(p.applyToasty) vpDraw(g,'sizzle-wave',x,y-H*.55,46*z,vlClamp(u,0,1),{f0:4,f1:7,sy:.6,alpha:a});   // Toasty: embers over the head
  for(let k=0;k<Math.min(2,p.triggerTicks|0);k++){ const lu=(u-(.42+k*.2))/.18; if(lu<0||lu>1) continue; vpDraw(g,'clobber-impact',x,y-20*z,70*z,lu,{f0:1,f1:7}); }   // burn-tick pops
  g.restore(); }

// 3. Drench Splash, Mist & Droplet Spray: { mode: 'spray'|'row_wave'|'aoe_cloud'|'shake_360', tintHex, applyDrenched }
function vlDrench(g,x,y,u,z,p){ p=vlP(p,{mode:'spray',tintHex:'#0284c7',applyDrenched:true}); const H=vlH(p,z), a=vlFade(u,.3), col=p.tintHex, tint=col&&String(col).toLowerCase()!=='#0284c7'?col:null; g.save();
  const sp=(cx,cy,side,uu)=>vpDraw(g,'drench-splash',cx,cy,side,vlClamp(uu,0,1),{tint,alpha:a});   // the painted splash (art/vfx/drench-splash.webp, vfxpaint2); the water is pale so a tintHex can change its hue
  if(p.mode==='row_wave'){ for(let i=0;i<4;i++) sp(x+(i-1.5)*58*z-u*60*z,y+H*.12,H*1.5,u*1.25-i*.1); }
  else if(p.mode==='aoe_cloud'){ for(let i=0;i<3;i++) sp(x+(i-1)*46*z,y+H*.05+(i%2)*8*z,H*1.8,u*1.2-i*.08); }
  else if(p.mode==='shake_360') sp(x,y+H*.08,H*2.1,u);
  else sp(x,y+H*.1,H*1.7,u);
  if(p.applyDrenched&&u>.55){ const k=vlClamp((u-.55)/.2,0,1), hy=y-58*z; g.globalAlpha=a*k; g.fillStyle=col; g.strokeStyle='#fff'; g.lineWidth=1.5*z;   // the Drenched drip over the head (a status marker, kept as a small drawn icon)
    g.beginPath(); g.moveTo(x,hy-9*z); g.quadraticCurveTo(x+9*z,hy+2*z,x,hy+8*z); g.quadraticCurveTo(x-9*z,hy+2*z,x,hy-9*z); g.fill(); g.stroke(); }
  g.restore(); }

// 4. Razzle Voltage Arc, Beam & Glitter: { style: 'beam'|'chain_arc'|'glitter_flick'|'blackout_flash', chainTargets: [{dx,dy}], splashPct: 0.25..0.75 }
function vlRazzle(g,x,y,u,z,p){ p=vlP(p,{style:'chain_arc',chainTargets:[],splashPct:.5}); const H=vlH(p,z), a=vlFade(u,.4), ox=x+104*z, oy=y-34*z; g.save();
  const bolt=(x0,y0,x1,y1,uu,al)=>{ const d=Math.hypot(x1-x0,y1-y0)||1; vpDraw(g,'razzle-arc',(x0+x1)/2,(y0+y1)/2,0,uu,{w:d*1.5,h:Math.max(70*z,d*.8),rot:Math.atan2(y1-y0,x1-x0),alpha:al}); };   // the painted bolt (art/vfx/razzle-arc.webp), stretched from one point to the other
  if(p.style==='glitter_flick') vpDraw(g,'razzle-arc',x,y,130*z,u,{f0:4,f1:7,alpha:a});
  else if(p.style==='blackout_flash'){ { const vg=g.createRadialGradient(x,y,20*z,x,y,210*z); vg.addColorStop(0,'rgba(0,0,0,.5)'); vg.addColorStop(1,'rgba(0,0,0,0)'); g.globalAlpha=a; g.fillStyle=vg; g.beginPath(); g.arc(x,y,210*z,0,VL_TAU); g.fill(); }   // the lights go out around the target
    vpDraw(g,'razzle-arc',x,y,220*z,vlClamp(u*1.6,0,1),{f0:1,f1:3,alpha:1-vlClamp(u*1.6,0,1)}); }
  else { bolt(ox,oy,x,y,u,a); (p.chainTargets||[]).slice(0,4).forEach((c,i)=>bolt(x,y,x+(c.dx||0)*z,y+(c.dy||0)*z,u,a*vlClamp(p.splashPct,.25,.75))); }   // beam and chain_arc: one painted bolt, plus the splash to the next targets
  if(u>.5){ const k=vlClamp((u-.5)/.2,0,1); g.globalAlpha=a*k; g.fillStyle='#f0abfc'; g.strokeStyle=VL_INK; g.lineWidth=1.2*z; vlStar(g,x,y-56*z,8*z,2*z,4,u*3); g.fill(); g.stroke(); }   // the Dazzled sparkle over the head (a status marker)
  g.restore(); }

// 5. Racket Sonic Rings & Callout Waves: { shape: 'rings'|'jagged_screech'|'cone_blast'|'story_loops', count: 3..5, targetScope: 'single'|'aoe' }
function vlRacket(g,x,y,u,z,p){ p=vlP(p,{shape:'rings',count:3,targetScope:'single'}); const n=vlClamp(Math.round(p.count)||3,3,5), S=p.targetScope==='aoe'?1.7:1; g.save();
  if(p.shape==='story_loops'){ for(let i=0;i<n;i++){ const ru=vlClamp(u*1.3-i*.14,0,1); if(ru<=0||ru>=1) continue; vpDraw(g,'racket-rings',x+(i-(n-1)/2)*24*z,y-8*z-ru*18*z,64*z,ru,{sy:.7}); } }
  else if(p.shape==='cone_blast') vpDraw(g,'racket-rings',x+100*z,y-6*z,140*z*S,vlClamp(u*1.3,0,1),{sy:.9,alpha:vlFade(u,.2)});
  else for(let i=0;i<n-2;i++){ const ru=vlClamp(u*1.3-i*.14,0,1); if(ru<=0||ru>=1) continue; vpDraw(g,'racket-rings',x,y,180*z*S,ru,{sy:p.shape==='jagged_screech'?.8:.62}); }   // the painted rings (art/vfx/racket-rings.webp): one picture holds three, a bigger count plays it again, a little later
  g.restore(); }

// 6. All 6 v11 Prime -> Detonation Bursts: { recipe: 'steam'|'panic_boil'|'hydro_slip'|'short_circuit'|'shatter_glitz'|'sensory_overload' }
const VL_DET={steam:{t:'Steam Cloud!',c:'#e2e8f0',d:'#475569'},panic_boil:{t:'Panic Boil!',c:'#fb923c',d:'#7c2d12'},hydro_slip:{t:'Hydro-Slip!',c:'#38bdf8',d:'#0c4a6e'},
  short_circuit:{t:'Short Circuit!',c:'#facc15',d:'#713f12'},shatter_glitz:{t:'Shatter Glitz!',c:'#f0abfc',d:'#701a75'},sensory_overload:{t:'Sensory Overload!',c:'#fb7185',d:'#881337'}};
function vlDetonation(g,x,y,u,z,p){ p=vlP(p,{recipe:'steam'}); const R=VL_DET[p.recipe]||VL_DET.steam; g.save();
  vpDraw(g,'detonation-pops',x,y,190*z,vlClamp(u*1.6,0,1),{tint:R.c,alpha:vlFade(u,.35)});   // the painted burst (art/vfx/detonation-pops.webp), its colour changed to the recipe's
  const s=u<.22?vlBack(u/.22):1, a=vlFade(u,.25); g.globalAlpha=a; g.translate(x,y-62*z); g.rotate(-.12); g.scale(s,s);   // the lettered callout pops in with a little overshoot
  g.font='italic 900 '+Math.round(17*z)+'px Georgia,"Times New Roman",serif'; g.textAlign='center'; g.textBaseline='middle'; g.lineJoin='round';
  g.lineWidth=6*z; g.strokeStyle=R.d; g.strokeText(R.t,0,0); g.fillStyle=R.c; g.fillText(R.t,0,0); g.restore(); }

// 7. Composure Pip Shatter & Flustered Banner: { pipsShaved: 1..4, triggeredBreak: bool }
function vlComposure(g,x,y,u,z,p){ p=vlP(p,{pipsShaved:1,triggeredBreak:false}); const N=4, shaved=p.triggeredBreak?N:vlClamp(Math.round(p.pipsShaved)||1,1,N), py=y-50*z, a=vlFade(u,.25); g.save();
  for(let i=0;i<N;i++){ const px=x+(i-(N-1)/2)*20*z, order=N-1-i, broken=order<shaved, bt=.14+(broken?order:0)*.08, lu=(u-bt)/.45;   // the pips shatter from the right, one after another
    if(!broken||lu<0){ g.globalAlpha=a; const sh=broken&&u>bt-.1?Math.sin(u*90)*1.6*z:0; g.fillStyle='#f8fafc'; g.strokeStyle=VL_INK; g.lineWidth=2*z; g.beginPath(); g.arc(px+sh,py,7.4*z,0,VL_TAU); g.fill(); g.stroke();
      g.fillStyle='rgba(220,38,38,.35)'; g.beginPath(); g.arc(px+sh-1.6*z,py-1.6*z,2.6*z,0,VL_TAU); g.fill(); if(broken&&u>bt-.1){ g.strokeStyle='#dc2626'; g.lineWidth=1.4*z; g.beginPath(); g.moveTo(px-4*z,py-5*z); g.lineTo(px,py); g.lineTo(px+3*z,py+5*z); g.stroke(); } continue; }
    if(lu>1) continue; vpDraw(g,'composure-break',px,py,58*z,lu,{f0:2,f1:7,alpha:a}); }   // a painted shatter where each pip breaks (art/vfx/composure-break.webp)
  if(p.triggeredBreak){ const ru=vlClamp((u-.3)*2.4,0,1);
    if(ru>0&&ru<1) vpDraw(g,'composure-break',x,y,230*z,ru,{f0:2,f1:7,alpha:a});   // the full shatter
    if(u>.38){ const k=vlBack(vlClamp((u-.38)/.2,0,1)); g.globalAlpha=a; g.save(); g.translate(x,py-24*z); g.scale(k,k); g.fillStyle='#fef2f2'; g.strokeStyle='#dc2626'; g.lineWidth=2.4*z;   // the Flustered banner
      g.beginPath(); g.rect(-44*z,-10*z,88*z,20*z); g.fill(); g.stroke(); g.fillStyle='#991b1b'; g.font='italic 900 '+Math.round(12*z)+'px Georgia,serif'; g.textAlign='center'; g.textBaseline='middle'; g.fillText('Flustered!',0,1*z); g.restore();
      for(let s=0;s<3;s++){ const an=u*11+s*VL_TAU/3; g.globalAlpha=a; g.fillStyle='#fde047'; g.strokeStyle=VL_INK; g.lineWidth=1.2*z; vlStar(g,x+Math.cos(an)*26*z,y-34*z+Math.sin(an)*8*z,5*z,2.2*z,5,an); g.fill(); g.stroke(); } } }   // dizzy stars
  g.restore(); }

// 8. Emerald Heal, Regen, Cleanse & Revive: { healPct: 5..100, cleanse, isRevive, overhealShield }. Draws on the member (P1_VFX_SELF); p._h is the member's height.
function vlHeal(g,x,y,u,z,p){ p=vlP(p,{healPct:25,cleanse:false,isRevive:false,overhealShield:false}); const H=p._h||90*z, base=y+H*.5, a=vlFade(u,.3), side=H*(p.isRevive?2.7:1.9)*(.85+vlClamp(p.healPct,5,100)/100*.3); g.save();
  vpDraw(g,'heal-cleanse',x,base-side*.28,side,u,{alpha:a});   // the painted column of healing light (art/vfx/heal-cleanse.webp); a revive draws it taller
  if(p.overhealShield&&u>.3){ const k=vlClamp((u-.3)/.25,0,1); g.globalAlpha=a*k*(.75+.25*Math.sin(u*20)); g.fillStyle='rgba(52,211,153,.2)'; g.strokeStyle='#34d399'; g.lineWidth=3*z; g.beginPath(); g.ellipse(x,y,H*.36,H*.62,0,0,VL_TAU); g.fill(); g.stroke(); }   // overheal turns into a Clean Bill shield glow
  g.restore(); }

Object.assign(P1_VFX,{vfx_core_clobber_impact:vlClobber,vfx_core_sizzle_wave:vlSizzle,vfx_core_drench_splash:vlDrench,vfx_core_razzle_beam_arc:vlRazzle,
  vfx_core_racket_rings:vlRacket,vfx_core_detonation_pops:vlDetonation,vfx_core_composure_break:vlComposure,vfx_core_heal_cleanse:vlHeal});
Object.assign(P1_VFX_MS,{vfx_core_clobber_impact:p=>VL_CLOBBER_HIT_MS+(vlClamp(Math.round((p&&p.hits)||1),1,7)-1)*((p&&p.intervalMs)||110),vfx_core_sizzle_wave:900,vfx_core_drench_splash:850,
  vfx_core_razzle_beam_arc:700,vfx_core_racket_rings:800,vfx_core_detonation_pops:1100,vfx_core_composure_break:p=>p&&p.triggeredBreak?1300:900,vfx_core_heal_cleanse:1100});
P1_VFX_SELF.vfx_core_heal_cleanse=true;

// ---- vfxlib2 (2026-11-26): library effects 9 to 15, in the library's order: shield_ward, timeline_chevrons, status_debuff_badges, then the four projectiles. ----
// p._h is the height of the unit the effect draws on (the member for the shield, the foe for the rest) and p._from is where the member playing the clip
// stands ({x,y}, fight coordinates); engine/b3-vfx.js fills both. Projectiles fly from the member to the foe, so from the right to the left, and arrive
// at the clip's contact moment: P1_VFX_LEAD says how long before the contact each one starts (the other effects start at the contact).
const vlH=(p,z)=>p&&p._h>0?p._h:90*z;
const vlFrom=(p,x,y,z)=>p&&p._from&&isFinite(p._from.x)&&isFinite(p._from.y)?p._from:{x:x+240*z,y:y-8*z};   // no caster known: start off to the right of the target
// A small painted-in-code prop for a projectile (spriteId picks it; an id it does not know is a round ball). Drawn at x,y, about r wide, turned by rot.
function vlProp(g,id,x,y,r,rot,col){ id=String(id||'').toLowerCase(); g.save(); g.translate(x,y); g.rotate(rot||0); g.lineWidth=Math.max(1,r*.16); g.strokeStyle=VL_INK; g.lineJoin='round';
  const el=(rx,ry,f,dx,dy)=>{ g.fillStyle=f; g.beginPath(); g.ellipse(dx||0,dy||0,rx,ry,0,0,VL_TAU); g.fill(); g.stroke(); }, rc=(w,h,f,dx,dy)=>{ g.fillStyle=f; g.beginPath(); g.rect((dx||0)-w/2,(dy||0)-h/2,w,h); g.fill(); g.stroke(); };
  if(/clay/.test(id)){ el(r*.9,r*.62,'#8b8478'); g.fillStyle='rgba(255,255,255,.35)'; g.beginPath(); g.ellipse(-r*.25,-r*.2,r*.32,r*.16,0,0,VL_TAU); g.fill(); }
  else if(/chili|seed/.test(id)){ for(let k=0;k<3;k++) el(r*.3,r*.16,k%2?'#ef4444':'#f97316',(k-1)*r*.55,((k*37)%5-2)*r*.14); }
  else if(/jar|mason/.test(id)){ rc(r*1.1,r*1.4,'#bfe3ee'); rc(r*1.2,r*.3,'#9ca3af',0,-r*.78); g.fillStyle='rgba(255,255,255,.6)'; g.fillRect(-r*.34,-r*.5,r*.16,r*.8); }
  else if(/flag|penalty/.test(id)){ rc(r*.14,r*1.7,'#78716c'); g.fillStyle='#facc15'; g.beginPath(); g.moveTo(r*.07,-r*.8); g.lineTo(r*1.1,-r*.55); g.lineTo(r*.07,-r*.2); g.closePath(); g.fill(); g.stroke(); }
  else if(/popcorn/.test(id)){ for(let k=0;k<4;k++) el(r*.36,r*.34,k%2?'#fff7d6':'#fde68a',((k%2)-.5)*r*.8,(k>1?.35:-.3)*r); }
  else if(/tool/.test(id)){ rc(r*1.6,r*.9,'#dc2626',0,r*.12); g.lineWidth=r*.16; g.beginPath(); g.moveTo(-r*.5,-r*.32); g.lineTo(-r*.5,-r*.62); g.lineTo(r*.5,-r*.62); g.lineTo(r*.5,-r*.32); g.stroke(); }
  else if(/dumpling|soup/.test(id)){ el(r*.8,r*.6,'#fafafa'); g.lineWidth=r*.1; for(let k=-1;k<=1;k++){ g.beginPath(); g.moveTo(k*r*.26,-r*.5); g.lineTo(k*r*.12,-r*.12); g.stroke(); } }
  else if(/controller|strap/.test(id)){ rc(r*1.5,r*.8,'#334155'); g.fillStyle='#e2e8f0'; g.beginPath(); g.arc(-r*.4,0,r*.12,0,VL_TAU); g.arc(r*.4,0,r*.12,0,VL_TAU); g.fill(); }
  else if(/lamb/.test(id)){ el(r*.7,r*.6,'#f5efe2'); el(r*.2,r*.3,'#e7d9c3',-r*.5,-r*.5); el(r*.2,r*.3,'#e7d9c3',r*.5,-r*.5); g.fillStyle=VL_INK; g.beginPath(); g.arc(-r*.2,0,r*.07,0,VL_TAU); g.arc(r*.2,0,r*.07,0,VL_TAU); g.fill(); }
  else if(/lure|fish/.test(id)){ el(r*.8,r*.3,'#cbd5e1'); g.fillStyle='#ef4444'; g.beginPath(); g.arc(r*.5,0,r*.16,0,VL_TAU); g.fill(); g.beginPath(); g.arc(-r*.9,r*.15,r*.28,-.3,Math.PI*.9); g.stroke(); }
  else if(/doh|ball/.test(id)){ el(r*.7,r*.7,'#84cc16'); g.fillStyle='#d9f99d'; g.beginPath(); g.arc(-r*.2,-r*.2,r*.2,0,VL_TAU); g.fill(); }
  else if(/cinnamon|roll/.test(id)){ el(r*.8,r*.8,'#d6a063'); g.strokeStyle='#92400e'; g.lineWidth=r*.12; g.beginPath(); g.arc(0,0,r*.4,0,Math.PI*1.7); g.arc(0,0,r*.2,0,Math.PI*1.5); g.stroke(); g.fillStyle='rgba(255,255,255,.7)'; g.beginPath(); g.arc(r*.1,-r*.3,r*.2,0,VL_TAU); g.fill(); }
  else if(/muffin/.test(id)){ g.fillStyle='#e5e7eb'; g.beginPath(); g.moveTo(-r*.5,r*.1); g.lineTo(r*.5,r*.1); g.lineTo(r*.38,r*.7); g.lineTo(-r*.38,r*.7); g.closePath(); g.fill(); g.stroke(); el(r*.62,r*.46,'#b4763a',0,-r*.12); }
  else if(/snack|diaper|pack|bag/.test(id)){ rc(r*1.1,r*1.2,'#fbbf24'); g.fillStyle='#fff'; g.fillRect(-r*.3,-r*.2,r*.6,r*.4); }
  else if(/bike|chirp/.test(id)){ g.fillStyle='rgba(0,0,0,0)'; g.beginPath(); g.arc(-r*.5,r*.2,r*.4,0,VL_TAU); g.arc(r*.5,r*.2,r*.4,0,VL_TAU); g.stroke(); g.beginPath(); g.moveTo(-r*.5,r*.2); g.lineTo(0,-r*.4); g.lineTo(r*.5,r*.2); g.stroke(); }
  else el(r*.7,r*.7,col||'#b45309');
  g.restore(); }

// 9. Ally Shield, Carapace, Drywall & Ward Shell: { targetIds, skin: 'clay'|'glaze'|'drywall'|'jacket'|'crust'|'seatbelt'|'velvet'|'plush', shieldPct }
// Draws on the member playing the clip (P1_VFX_SELF); targetIds are not read, the shell goes on that member. p._h is the member's height.
const VL_SHIELD={clay:['#c2764a','#7c3f1d'],glaze:['#2dd4bf','#0f766e'],drywall:['#f1f5f9','#94a3b8'],jacket:['#fb923c','#9a3412'],crust:['#f6c453','#92400e'],seatbelt:['#64748b','#1e293b'],velvet:['#be123c','#fbbf24'],plush:['#f9a8d4','#be185d']};
function vlShield(g,x,y,u,z,p){ p=vlP(p,{targetIds:[],skin:'glaze',shieldPct:30}); const S=VL_SHIELD[p.skin]||VL_SHIELD.glaze, H=vlH(p,z), a=vlFade(u,.3), k=vlBack(vlClamp(u/.28,0,1));
  const rx=Math.max(1,H*.38*k), ry=Math.max(1,H*.62*k), sk=VL_SHIELD[p.skin]?p.skin:'glaze', side=H*1.45*(.9+vlClamp(p.shieldPct,5,100)/100*.25)*k; g.save();
  if(side>1) vpDraw(g,'shield-ward',x,y,0,u,{w:side*.78,h:side*1.12,tint:S[0],alpha:a});   // the painted ward bubble (art/vfx/shield-ward.webp) in the skin's colour, a little taller than wide to fit the member
  g.globalAlpha=a; g.lineWidth=1.6*z; g.fillStyle=S[1];   // the skin's own small marks on the shell (what it is made of)
  if(sk==='clay'){ g.strokeStyle=S[1]; for(let i=-1;i<=1;i++){ g.beginPath(); g.ellipse(x,y+i*ry*.4,rx*Math.sqrt(1-i*i*.16),rx*.2,0,0,VL_TAU); g.stroke(); } }   // throwing-wheel rings
  else if(sk==='drywall'){ g.strokeStyle=S[1]; g.beginPath(); g.moveTo(x,y-ry); g.lineTo(x,y+ry); g.moveTo(x-rx,y); g.lineTo(x+rx,y); g.stroke(); for(const [sx,sy] of [[-.55,-.6],[.55,-.6],[-.55,.6],[.55,.6]]){ g.beginPath(); g.arc(x+sx*rx,y+sy*ry,2*z,0,VL_TAU); g.fill(); } }   // panel seams and screws
  else if(sk==='jacket'){ g.strokeStyle=S[1]; g.setLineDash([4*z,3*z]); g.beginPath(); g.ellipse(x,y,rx*.82,ry*.82,0,0,VL_TAU); g.stroke(); g.setLineDash([]); g.beginPath(); g.moveTo(x,y-ry*.8); g.lineTo(x,y+ry*.8); g.stroke(); }   // knit stitching and a zip
  else if(sk==='crust'){ g.strokeStyle=S[1]; g.lineWidth=2.4*z; for(let i=-1;i<=1;i++){ g.beginPath(); g.moveTo(x+i*rx*.4-rx*.12,y-ry*.35); g.lineTo(x+i*rx*.4+rx*.12,y+ry*.35); g.stroke(); } }   // a scored loaf
  else if(sk==='seatbelt'){ g.strokeStyle=S[1]; g.lineWidth=7*z; g.beginPath(); g.moveTo(x-rx*.8,y-ry*.78); g.lineTo(x+rx*.8,y+ry*.78); g.stroke(); g.fillStyle='#e2e8f0'; g.fillRect(x+rx*.5-4*z,y+ry*.5-4*z,8*z,8*z); }   // the mom-arm bar across
  else if(sk==='velvet'){ g.fillStyle=S[1]; for(const sx of [-1,1]){ g.fillRect(x+sx*rx-1.6*z,y-ry*.3,3.2*z,ry*.9); g.beginPath(); g.arc(x+sx*rx,y-ry*.34,3.4*z,0,VL_TAU); g.fill(); } g.strokeStyle=S[0]; g.lineWidth=4*z; g.beginPath(); g.moveTo(x-rx,y-ry*.3); g.quadraticCurveTo(x,y+ry*.2,x+rx,y-ry*.3); g.stroke(); }   // two brass posts and the rope
  else if(sk==='plush'){ g.strokeStyle=S[1]; g.setLineDash([3*z,3*z]); g.beginPath(); g.ellipse(x,y,rx*.8,ry*.8,0,0,VL_TAU); g.stroke(); g.setLineDash([]); g.beginPath(); g.arc(x-rx*.18,y-ry*.1,2.2*z,0,VL_TAU); g.arc(x+rx*.18,y-ry*.1,2.2*z,0,VL_TAU); g.fill(); }   // plush stitching and two button eyes
  g.restore(); }

// 10. Timeline Push, Pull, Swap & Pep/Ruckus Pop: { targetIds, dir: 'pull'|'push'|'swap'|'bonus_turn', pct: 10..35, pepDelta: 0..2 }
// The same arrows as the turn bar: teal left-pointing for a pull forward, red right-pointing for a push back. Draws on the unit it lands on.
function vlChev(g,cx,cy,s,col,left){ g.strokeStyle=col; g.lineWidth=Math.max(1,s*.42); g.lineCap='round'; g.lineJoin='round'; g.beginPath(); if(left){ g.moveTo(cx+s*.5,cy-s); g.lineTo(cx-s*.5,cy); g.lineTo(cx+s*.5,cy+s); } else { g.moveTo(cx-s*.5,cy-s); g.lineTo(cx+s*.5,cy); g.lineTo(cx-s*.5,cy+s); } g.stroke(); }
function vlChevrons(g,x,y,u,z,p){ p=vlP(p,{targetIds:[],dir:'push',pct:20,pepDelta:0}); const H=vlH(p,z), a=vlFade(u,.3), dir=p.dir, RED='#ef4444', len=(62+vlClamp(p.pct,10,35)*1.6)*z; g.save();
  const lane=(ly,left)=>vpDraw(g,'timeline-chevrons',x,ly,0,u,{w:len,h:len*.5,flip:left,tint:left?null:RED,alpha:a});   // the painted chevrons (art/vfx/timeline-chevrons.webp): teal pointing left for a pull forward, tinted red pointing right for a push back, as on the turn bar
  if(dir==='swap'){ lane(y-H*.16,true); lane(y+H*.16,false); }
  else if(dir==='bonus_turn') vpDraw(g,'status-badges',x,y-H*.5-14*z,58*z,u,{rot:-Math.PI/2,alpha:a});   // the bonus turn: a painted badge with its arrow pointing up
  else { const pull=dir==='pull'; lane(y,pull); g.globalAlpha=a; g.font='900 '+Math.round(11*z)+'px Georgia,serif'; g.textAlign='center'; g.textBaseline='middle'; g.lineWidth=3.4*z; g.lineJoin='round'; g.strokeStyle=VL_INK; g.fillStyle=pull?'#99f6e4':'#fecaca'; const t=(pull?'-':'+')+Math.round(vlClamp(p.pct,10,35))+'%'; g.strokeText(t,x,y-H*.5-12*z); g.fillText(t,x,y-H*.5-12*z); }
  const pep=vlClamp(Math.round(p.pepDelta)||0,0,2); for(let i=0;i<pep;i++){ const k=vlBack(vlClamp((u-.3-i*.12)/.2,0,1)); if(k<=0) continue; g.globalAlpha=a; g.fillStyle='#fde047'; g.strokeStyle=VL_INK; g.lineWidth=1.4*z; vlStar(g,x+(i-(pep-1)/2)*22*z,y-H*.5-34*z-u*8*z,9*z*k,3.6*z*k,5,-.2); g.fill(); g.stroke(); }   // gold Pep stars rise over the head (a screen-rule marker)
  g.restore(); }

// 11. Stat Buff/Debuff, Strip, Invert & Taunt Tether: { mode: 'buff_up'|'debuff_down'|'strip'|'steal'|'invert'|'taunt_tether'|'mix_mark'|'perm_def_crack' }
// Three screen-rule badges sit on the foe's head (just above it: p._h is the foe's height); the stolen badges and the tether run to the member (p._from).
// One badge: up and down are the painted badge (art/vfx/status-badges.webp, frame 4, vfxpaint3) in the badge's colour, its arrow turned to point up or down; shield and tab are small screen-rule glyphs drawn in code.
function vlBadge(g,x,y,r,col,glyph){
  if(glyph==='up'||glyph==='down'){ vpDraw(g,'status-badges',x,y,r*4.6,0,{f0:3,f1:3,hold:true,tint:col,rot:glyph==='up'?-Math.PI/2:Math.PI/2,alpha:g.globalAlpha}); return; }
  g.save(); g.fillStyle=col; g.strokeStyle='#fff'; g.lineWidth=Math.max(1,r*.2); g.beginPath(); g.arc(x,y,r,0,VL_TAU); g.fill(); g.stroke(); g.fillStyle='#fff';
  if(glyph==='shield'){ g.beginPath(); g.moveTo(x-r*.5,y-r*.5); g.lineTo(x+r*.5,y-r*.5); g.lineTo(x+r*.5,y+r*.05); g.quadraticCurveTo(x+r*.4,y+r*.5,x,y+r*.65); g.quadraticCurveTo(x-r*.4,y+r*.5,x-r*.5,y+r*.05); g.closePath(); g.fill(); }
  else if(glyph==='tab'){ g.beginPath(); g.rect(x-r*.5,y-r*.3,r,r*.7); g.fill(); g.beginPath(); g.rect(x-r*.5,y-r*.55,r*.5,r*.3); g.fill(); }
  g.restore(); }
function vlBadges(g,x,y,u,z,p){ p=vlP(p,{mode:'debuff_down'}); const H=vlH(p,z), hy=y-H*.5-13*z, r=8*z, a=vlFade(u,.25), m=p.mode, fr=vlFrom(p,x,y,z); g.save();
  const slot=i=>x+(i-1)*22*z, pop=i=>vlBack(vlClamp((u-i*.08)/.2,0,1));
  if(m==='buff_up'||m==='debuff_down'){ const up=m==='buff_up'; for(let i=0;i<3;i++){ const k=pop(i); if(k<=0) continue; g.globalAlpha=a; vlBadge(g,slot(i),hy+(up?-u*8:u*6)*z,r*k,up?['#14b8a6','#22c55e','#f59e0b'][i]:['#64748b','#ef4444','#6366f1'][i],up?'up':'down'); } }
  else if(m==='strip'){ for(let i=0;i<3;i++){ const k=pop(i), bu=vlClamp((u-.4-i*.07)/.3,0,1); if(bu<=0){ if(k>0){ g.globalAlpha=a; vlBadge(g,slot(i),hy,r*k,'#14b8a6','up'); } continue; }
      if(bu>=1) continue; g.globalAlpha=(1-bu)*a; for(let j=0;j<6;j++){ const an=j*VL_TAU/6+vlRnd(i*6+j)*.5, d=vlEase(bu)*(14+vlRnd(j+i*9)*10)*z; g.fillStyle=j%2?'#fef08a':'#99f6e4'; g.beginPath(); g.arc(slot(i)+Math.cos(an)*d,hy+Math.sin(an)*d,(3-bu*2)*z,0,VL_TAU); g.fill(); } } }   // each badge pops into shards
  else if(m==='steal'){ for(let i=0;i<3;i++){ const t=vlClamp((u-.2-i*.08)/.55,0,1), k=pop(i); if(t>=1) continue; const px=vlLerp(slot(i),fr.x,vlEase(t)), py=vlLerp(hy,fr.y-20*z,vlEase(t))-Math.sin(t*Math.PI)*34*z; g.globalAlpha=a*(1-t*.3); vlBadge(g,px,py,r*Math.max(k,0)*(1-t*.3),'#22c55e','up'); } }   // the buffs fly off in an arc to the thief
  else if(m==='invert'){ for(let i=0;i<3;i++){ const t=vlClamp((u-.2-i*.07)/.35,0,1), s=Math.cos(t*Math.PI), k=pop(i); if(k<=0) continue; g.globalAlpha=a; g.save(); g.translate(slot(i),hy); g.scale(1,Math.abs(s)<.06?.06:s); const flipped=t>.5; vlBadge(g,0,0,r*k,flipped?'#ef4444':'#14b8a6',flipped?'down':'up'); g.restore(); } }
  else if(m==='taunt_tether'){ const k=vlBack(vlClamp(u/.2,0,1)); g.globalAlpha=a; g.strokeStyle='#f59e0b'; g.lineWidth=2.2*z; g.setLineDash([6*z,5*z]); g.lineDashOffset=-u*160*z; g.beginPath(); g.moveTo(x,hy); g.quadraticCurveTo((x+fr.x)/2,Math.min(hy,fr.y)-26*z,fr.x,fr.y-H*.3); g.stroke(); g.setLineDash([]);   // the aggro tether to the one it is locked on
    g.strokeStyle='#ef4444'; g.lineWidth=2*z; g.beginPath(); g.arc(x,hy,11*z*k,u*5,u*5+Math.PI*1.5); g.stroke(); g.beginPath(); g.moveTo(x-16*z*k,hy); g.lineTo(x-7*z*k,hy); g.moveTo(x+16*z*k,hy); g.lineTo(x+7*z*k,hy); g.stroke(); }
  else if(m==='mix_mark'){ for(let i=0;i<4;i++){ const k=pop(i); if(k<=0) continue; const tx=x+(i-1.5)*19*z; g.globalAlpha=a; g.fillStyle=i%2?'#818cf8':'#6366f1'; g.strokeStyle='#fff'; g.lineWidth=1.6*z; g.beginPath(); g.moveTo(tx-8*z*k,hy+6*z*k); g.lineTo(tx-8*z*k,hy-4*z*k); g.quadraticCurveTo(tx-8*z*k,hy-9*z*k,tx-3*z*k,hy-9*z*k); g.lineTo(tx+3*z*k,hy-9*z*k); g.quadraticCurveTo(tx+8*z*k,hy-9*z*k,tx+8*z*k,hy-4*z*k); g.lineTo(tx+8*z*k,hy+6*z*k); g.closePath(); g.fill(); g.stroke(); } }   // four browser-tab marks
  else if(m==='perm_def_crack'){ const k=pop(0); g.globalAlpha=a; if(k>0) vlBadge(g,x,hy,r*1.2*k,'#64748b','shield'); const c=vlClamp((u-.25)/.2,0,1);
    g.strokeStyle='#fff'; g.lineWidth=1.8*z; g.shadowColor=VL_INK; g.shadowBlur=2*z; g.beginPath(); g.moveTo(x+1*z,hy-9*z*c); g.lineTo(x-3*z,hy-2*z*c); g.lineTo(x+2*z,hy+2*z*c); g.lineTo(x-1*z,hy+9*z*c); g.stroke();   // the shield badge splits
    for(let i=0;i<3;i++){ const f=vlClamp((u-.4-i*.08)/.3,0,1); if(f<=0) continue; g.lineWidth=2.2*z; vlBolt(g,x+(i-1)*H*.16,y-H*.3,x+(i-1)*H*.2,y-H*.3+f*H*.6,i*13,5*z); g.stroke(); } }   // permanent fissures down the foe
  g.restore(); }

// 12. Lobbed Projectile Arc Engine: { spriteId, startPos, endPos, arcHeightPx: 45..110, spinSpeed, impactVfxId }
// Flies from the member (or startPos) to the foe (or endPos) in VL_ARC_FLY ms, right to left, with spin, a ground shadow and a fading trail, and lands at the
// contact moment. spinSpeed is turns per flight. impactVfxId is not drawn here: the move's own impact effect (the clobber, the splash) is its own library asset.
const VL_ARC_FLY=560, VL_ARC_TAIL=140, VL_ARC_MS=VL_ARC_FLY+VL_ARC_TAIL;
function vlArc(g,x,y,u,z,p){ p=vlP(p,{spriteId:'',startPos:null,endPos:null,arcHeightPx:70,spinSpeed:2,impactVfxId:''}); const e=p.endPos||{x,y}, s=p.startPos||vlFrom(p,x,y,z), f=VL_ARC_FLY/VL_ARC_MS, t=vlClamp(u/f,0,1), ah=vlClamp(p.arcHeightPx,45,110)*z*.8;
  const at=q=>({x:vlLerp(s.x,e.x,q),y:vlLerp(s.y,e.y,q)-ah*4*q*(1-q)}); g.save();
  if(u<f){ const P=at(t), hh=4*t*(1-t); g.globalAlpha=.3; g.fillStyle='#000'; g.beginPath(); g.ellipse(P.x,vlLerp(s.y,e.y,t)+34*z,(11-hh*4)*z,(3.4-hh)*z,0,0,VL_TAU); g.fill();   // the shadow on the ground under the flight
    for(let k=3;k>=1;k--){ const T=at(Math.max(0,t-k*.05)); g.globalAlpha=.16*(4-k)/3; g.fillStyle='#fff'; g.beginPath(); g.arc(T.x,T.y,5*z,0,VL_TAU); g.fill(); }
    g.globalAlpha=1; vlProp(g,p.spriteId,P.x,P.y,15*z,t*p.spinSpeed*VL_TAU,'#b45309'); }
  else { const k=(u-f)/(1-f); g.globalAlpha=(1-k)*.7; g.fillStyle='#e7dcc5'; for(let j=0;j<4;j++){ g.beginPath(); g.arc(e.x+(j-1.5)*9*z*(.6+k),e.y+24*z-k*8*z-(j%2)*5*z,(4+k*8)*z,0,VL_TAU); g.fill(); } }   // a puff where it lands
  g.restore(); }

// 13. Boomerang & Fishing-Line Pull Engine: { spriteId, hasLine, pullTargetToFront, apexTimeFrac: 0.5 }
// Out to the foe (a bonk at the apex, which is the clip's contact moment) and back to the member on a different curve. hasLine draws the taut line from the
// member; pullTargetToFront draws the tug chevrons that drag the foe toward the party on the way back.
const VL_BOOM_MS=900;
function vlBoom(g,x,y,u,z,p){ p=vlP(p,{spriteId:'',hasLine:false,pullTargetToFront:false,apexTimeFrac:.5}); const ap=vlClamp(p.apexTimeFrac,.3,.7), s=vlFrom(p,x,y,z), out=u<ap, w=out?vlEase(u/ap):vlClamp((u-ap)/(1-ap),0,1), ew=out?w:w*w*(3-2*w); g.save();
  const px=out?vlLerp(s.x,x,ew):vlLerp(x,s.x,ew), py=(out?vlLerp(s.y,y,ew)-Math.sin(ew*Math.PI)*38*z:vlLerp(y,s.y,ew)+Math.sin(ew*Math.PI)*34*z);   // out on the high curve, back on the low one
  if(p.hasLine){ g.strokeStyle='#f1f5f9'; g.lineWidth=1.6*z; g.shadowColor=VL_INK; g.shadowBlur=1.5*z; g.beginPath(); g.moveTo(s.x,s.y); const sag=p.pullTargetToFront&&!out?0:(out?6:10)*z; g.quadraticCurveTo((s.x+px)/2,(s.y+py)/2+sag,px,py); g.stroke(); g.shadowBlur=0; }   // the taut line
  const ru=u/ap; if(u<.985){ g.globalAlpha=1; vlProp(g,p.spriteId,px,py,14*z,p.hasLine?Math.atan2(s.y-py,s.x-px)+Math.PI:u*7*VL_TAU,'#0284c7'); }
  if(out&&ru>.9||!out&&u-ap<.14){ const bk=out?0:(u-ap)/.14; g.globalAlpha=1-bk; g.fillStyle='#fff3c4'; g.strokeStyle=VL_INK; g.lineWidth=1.6*z; vlStar(g,x,y,(10+bk*14)*z,(4+bk*5)*z,7,bk); g.fill(); g.stroke(); }   // the bonk at the apex
  if(p.pullTargetToFront&&!out){ const k=vlClamp((u-ap)/(1-ap),0,1); g.globalAlpha=Math.sin(k*Math.PI); for(let i=0;i<3;i++) vlChev(g,x+(14+i*11+k*30)*z,y,6*z,'#ef4444',false); }   // the foe is dragged toward the party
  g.restore(); }

// 14. Ally Toss & Party Snack Distribution Engine: { spriteId, targetAllyIds: [], arcHeightPx: 30..55, onCatchVfxId }
// The one projectile that flies to the party's side (rightward): a gentle arc from the member to one ally or all four (one item each, a beat apart).
// onCatchVfxId names a library effect that plays, squeezed into the end of the effect, where each item is caught.
const VL_HAND_MS=800, VL_HAND_AT=[[40,-4],[62,-28],[24,-32],[68,10]];
function vlHandoff(g,x,y,u,z,p){ p=vlP(p,{spriteId:'',targetAllyIds:[],arcHeightPx:42,onCatchVfxId:''}); const n=vlClamp((Array.isArray(p.targetAllyIds)?p.targetAllyIds.length:0)||1,1,4), s=vlFrom(p,x,y,z), ah=vlClamp(p.arcHeightPx,30,55)*z*.8, fly=.56; g.save();
  for(let k=0;k<n;k++){ const t0=(u-k*.07)/fly, e={x:s.x+VL_HAND_AT[n===1?0:k][0]*z,y:s.y+VL_HAND_AT[n===1?0:k][1]*z}; if(t0<0) continue;
    if(t0<1){ const t=vlEase(t0); g.globalAlpha=1; vlProp(g,p.spriteId,vlLerp(s.x,e.x,t),vlLerp(s.y,e.y,t)-ah*4*t0*(1-t0),12*z,t0*3,'#059669'); continue; }
    const cu=vlClamp((u-k*.07-fly)/Math.max(.05,1-fly-k*.07),0,1); g.globalAlpha=(1-cu)*.9; g.strokeStyle='#34d399'; g.lineWidth=(3-2*cu)*z; g.beginPath(); g.arc(e.x,e.y,(6+vlEase(cu)*20)*z,0,VL_TAU); g.stroke();   // the catch pop
    g.fillStyle='#fde68a'; for(let j=0;j<4;j++){ const an=j*VL_TAU/4+cu*2; vlStar(g,e.x+Math.cos(an)*(10+cu*14)*z,e.y+Math.sin(an)*(10+cu*14)*z,4*z*(1-cu),1*z,4,0); g.fill(); }
    const fn=p.onCatchVfxId&&p.onCatchVfxId!=='proj_ally_handoff_party'&&!/^proj_/.test(p.onCatchVfxId)?P1_VFX[p.onCatchVfxId]:null; if(fn&&cu<1) fn(g,e.x,e.y,cu,z,{_h:56*z}); }
  g.restore(); }

// 15. Persistent Ground Hazard & Lava Floor Engine: { hazardType: 'wet_floor'|'hot_glue'|'molten_lava'|'skateboard_debris', durationRounds: 1..2 }
// A flattened floor decal under the foe's feet (p._h is the foe's height): it spreads in, stays for the rest of the effect, then fades. Round pips mark 1 or 2 rounds.
const VL_HAZ_MS=1800;
function vlHazard(g,x,y,u,z,p){ p=vlP(p,{hazardType:'wet_floor',durationRounds:1}); const H=vlH(p,z), fy=y+H*.5, rd=vlClamp(Math.round(p.durationRounds)||1,1,2), grow=vlEase(vlClamp(u/.16,0,1)), rx=Math.max(1,(52+(rd-1)*10)*z*grow), ry=rx*.28, a=vlFade(u,.2), T=p.hazardType, tm=u*VL_HAZ_MS/1000; g.save(); g.globalAlpha=a;
  const fr=u<.16?u/.16*.28:.28+((tm*1.6)%1)*.72;   // spreads in over frames 1 to 3, then pulses through frames 3 to 8
  const base=tint=>{ g.save(); vpDraw(g,'hazard-mat',x,fy,0,fr,{w:rx*2.5,h:rx*1.25,tint,alpha:a}); g.restore(); g.globalAlpha=a; };   // the painted glowing floor patch (art/vfx/hazard-mat.webp, vfxpaint3), tinted for each kind of floor
  if(T==='hot_glue'){ base('#ec4899'); for(let i=0;i<14;i++){ const an=vlRnd(i)*VL_TAU, d=Math.sqrt(vlRnd(i+9))*.85, sx=x+Math.cos(an)*rx*d, sy=fy+Math.sin(an)*ry*d, tw=.5+.5*Math.sin(tm*9+i*1.7); g.fillStyle=i%3?'#f0abfc':'#fff'; vlStar(g,sx,sy,(2.4+tw*2.4)*z,.8*z,4,0); g.fill(); } }   // rhinestones twinkling in a glue mat
  else if(T==='molten_lava'){ base(null);
    g.globalAlpha=a; for(let i=0;i<3;i++){ const cx=x+(i-1)*rx*.55, cy=fy+Math.sin(tm*3+i*2)*1.5*z-ry*.1; g.fillStyle=['#cbd5c0','#99c9c4','#e6d3b3'][i]; g.strokeStyle=VL_INK; g.lineWidth=1.6*z; g.beginPath(); g.rect(cx-9*z,cy-4*z,18*z,8*z); g.fill(); g.stroke(); } }   // sofa cushions floating on it
  else if(T==='skateboard_debris'){ base('#64748b'); for(let i=0;i<3;i++){ const k=((tm*.8+i/3)%1), wx=x+rx*(1-2*k)*.8, wy=fy+(i-1)*ry*.4; g.strokeStyle='#1e293b'; g.fillStyle='#e2e8f0'; g.lineWidth=1.8*z; g.beginPath(); g.arc(wx,wy,4.4*z,0,VL_TAU); g.fill(); g.stroke(); g.beginPath(); g.moveTo(wx,wy); g.lineTo(wx+Math.cos(k*30)*4*z,wy+Math.sin(k*30)*4*z); g.stroke(); }   // wheels rolling out from the party side
    g.fillStyle='#a16207'; for(let i=0;i<3;i++){ g.save(); g.translate(x+(i-1)*rx*.5,fy+ry*.2*(i%2?-1:1)); g.rotate(i*1.3); g.fillRect(-6*z,-1.6*z,12*z,3.2*z); g.restore(); } }   // splinters of deck
  else { base('#0ea5e9');
    for(let i=0;i<9;i++){ const bt=(tm*.6+vlRnd(i))%1, bx=x+(vlRnd(i+4)-.5)*rx*1.6, by=fy-bt*18*z+(vlRnd(i+8)-.5)*ry; g.globalAlpha=a*Math.sin(bt*Math.PI)*.9; g.strokeStyle='#fff'; g.fillStyle='rgba(255,255,255,.35)'; g.lineWidth=1.2*z; g.beginPath(); g.arc(bx,by,(2.6+vlRnd(i)*3)*z,0,VL_TAU); g.fill(); g.stroke(); }   // soap suds drifting up
    g.globalAlpha=a; g.fillStyle='#facc15'; g.strokeStyle=VL_INK; g.lineWidth=1.6*z; g.beginPath(); g.moveTo(x+rx*.72,fy-ry*.2); g.lineTo(x+rx*.72-8*z,fy+ry*.5); g.lineTo(x+rx*.72+8*z,fy+ry*.5); g.closePath(); g.fill(); g.stroke(); g.fillStyle=VL_INK; g.fillRect(x+rx*.72-3*z,fy+ry*.1,6*z,1.6*z); }   // a wet-floor cone
  g.globalAlpha=a; for(let i=0;i<rd;i++){ g.fillStyle='#fff'; g.strokeStyle=VL_INK; g.lineWidth=1.4*z; g.beginPath(); g.arc(x-rx*.9+i*10*z,fy+ry*1.35,3.4*z,0,VL_TAU); g.fill(); g.stroke(); }   // one pip a round
  g.restore(); }

Object.assign(P1_VFX,{vfx_core_shield_ward:vlShield,vfx_core_timeline_chevrons:vlChevrons,vfx_core_status_debuff_badges:vlBadges,proj_arc_single:vlArc,proj_boomerang_return:vlBoom,
  proj_ally_handoff_party:vlHandoff,proj_ground_hazard_mat:vlHazard});
Object.assign(P1_VFX_MS,{vfx_core_shield_ward:1000,vfx_core_timeline_chevrons:900,vfx_core_status_debuff_badges:1000,proj_arc_single:VL_ARC_MS,proj_boomerang_return:VL_BOOM_MS,
  proj_ally_handoff_party:VL_HAND_MS,proj_ground_hazard_mat:VL_HAZ_MS});
Object.assign(P1_VFX_LEAD,{proj_arc_single:VL_ARC_FLY,proj_boomerang_return:p=>Math.round(VL_BOOM_MS*vlClamp((p&&p.apexTimeFrac)||.5,.3,.7)),proj_ally_handoff_party:0});
P1_VFX_SELF.vfx_core_shield_ward=true;

// ---- vfxlib3 (2026-11-26): library effects 16 to 37, the 22 custom set-pieces, in the library's order. ----
// A set-piece is bigger than a unit: it spans the enemy half, the party side or the whole screen, so it is drawn in fight coordinates (576 x 324, VL_W x VL_HT)
// around the anchor engine/b3-vfx.js gives it. An effect that draws on the foe (P1_VFX_SELF unset) gets the foe in x,y and the member in p._from; an effect
// that draws on the member (P1_VFX_SELF set) gets the member in x,y, its height in p._h and the foe in p._foe {x,y,h}. The library's `layer` (behind_units,
// unit_overlay ...) is in P1_VFX_LAYER at the end of this file: a real fight (engine/b3-vfx.js) draws each effect at its layer's point.
const VL_W=576, VL_HT=324;
function vlRR(g,x,y,w,h,r){ r=Math.max(0,Math.min(r,w/2,h/2)); g.beginPath(); g.moveTo(x+r,y); g.lineTo(x+w-r,y); g.quadraticCurveTo(x+w,y,x+w,y+r); g.lineTo(x+w,y+h-r); g.quadraticCurveTo(x+w,y+h,x+w-r,y+h); g.lineTo(x+r,y+h); g.quadraticCurveTo(x,y+h,x,y+h-r); g.lineTo(x,y+r); g.quadraticCurveTo(x,y,x+r,y); g.closePath(); }
function vlBox(g,x,y,w,h,f,s,r){ vlRR(g,x,y,w,h,r||0); g.fillStyle=f; g.fill(); if(s){ g.strokeStyle=s; g.stroke(); } }
function vlPoly(g,pts,f,s){ g.beginPath(); pts.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1])); g.closePath(); if(f){ g.fillStyle=f; g.fill(); } if(s){ g.strokeStyle=s; g.stroke(); } }
function vlDisc(g,x,y,r,f,s){ g.beginPath(); g.arc(x,y,Math.max(.1,r),0,VL_TAU); if(f){ g.fillStyle=f; g.fill(); } if(s){ g.strokeStyle=s; g.stroke(); } }
function vlText(g,t,x,y,px,f,s,w){ g.save(); g.font='900 '+Math.round(px)+'px Georgia,serif'; g.textAlign='center'; g.textBaseline='middle'; g.lineJoin='round'; g.lineWidth=w||px*.28; g.strokeStyle=s||VL_INK; g.strokeText(t,x,y); g.fillStyle=f||'#fff'; g.fillText(t,x,y); g.restore(); }
function vlDim(g,a,col,hole){ if(a<=0) return; g.save(); g.globalAlpha=a; g.fillStyle=col||'#0b1020'; g.beginPath(); g.rect(-60,-60,VL_W+120,VL_HT+120); if(hole) g.ellipse(hole.x,hole.y,hole.rx,hole.ry,0,0,VL_TAU); g.fill('evenodd'); g.restore(); }   // the screen darkens; a hole keeps one spot lit
const vlFoeOf=(p,x,y,z)=>p&&p._foe&&isFinite(p._foe.x)&&isFinite(p._foe.y)?p._foe:{x:x-240*z,y:y,h:90*z};   // no foe known: off to the left of the member
const vlPipRow=(g,x,y,n,z)=>{ for(let i=0;i<n;i++){ vlDisc(g,x+i*10*z,y,3.4*z,'#fff',VL_INK); } };

// 16. Delta 360 Black Tarmac Porsche SUV: { speedPxSec: 1150, highBeamAlpha: .85, dustTrail: true }
// Screeches right to left across the enemy half on the foe's floor with blinding high beams and a trail of jet-wash rings. It draws on the foe, so the whole pass takes (screen + two car lengths) / speed.
const VL_PORSCHE_LEN=88, vlPorscheMs=p=>Math.max(600,Math.round((VL_W+VL_PORSCHE_LEN*1.8*2)/vlClamp(+(p&&p.speedPxSec)||1150,600,1600)*1000));
function vlPorsche(g,x,y,u,z,p){ p=vlP(p,{speedPxSec:1150,highBeamAlpha:.85,dustTrail:true}); const L=VL_PORSCHE_LEN*z, fy=y+vlH(p,z)*.5+6*z, cx=VL_W+L*.8-(VL_W+L*2)*u, ba=vlClamp(+p.highBeamAlpha,0,1), tm=u*vlPorscheMs(p)/1000, CW=L*1.7, CH=vpSize('porsche-car',CW).h||CW*.32, lx=cx-CW*.46, ly=fy-CH*.5; g.save();
  if(p.dustTrail){ for(let k=0;k<6;k++){ const px=cx+CW*.5+k*L*.75, uu=vlClamp((px-cx)/(L*5.2),0,1); vpDraw(g,'porsche-light',px,fy-L*.18,L*1.3,uu,{f0:4,f1:7,sy:.6,alpha:.6*(1-uu*.5)}); } }   // the painted dust and air wash behind the car (art/vfx/porsche-light.webp, cells 5 to 8)
  const BW=L*3.6; vpDraw(g,'porsche-light',lx-BW*.46,ly,0,.5+.5*Math.sin(tm*30),{w:BW,h:BW*.4,f0:0,f1:2,flip:true,alpha:ba*.6});   // the high beams: cells 1 to 3 (the third has the lens flare), narrow end at the lamps
  vpObject(g,'porsche-car',cx,fy+CH*.02,CW,{shadow:.92});   // the painted car (art/vfx/porsche-car.webp), nose to the left, with its shadow on the ground
  g.restore(); }

// 17. Delta One Privacy-Pod Sliding Doors: { allyIds: [], closeDurationMs: 420, amberLedPulse: true }
// Draws on the member playing the clip (P1_VFX_SELF): a pod forms around each adjacent ally, above and below it (allyIds counted, 2 when none are named, up to 3), the two doors glide shut, the cabin lock light
// pulses amber, and a dotted tether runs from each ally's pod back to the member.
const VL_POD_MS=1500;
function vlPod(g,x,y,u,z,p){ p=vlP(p,{allyIds:[],closeDurationMs:420,amberLedPulse:true}); const H=vlH(p,z), n=vlClamp((Array.isArray(p.allyIds)?p.allyIds.length:0)||2,1,3), a=vlFade(u,.22), cl=vlClamp(+p.closeDurationMs||420,200,900)/VL_POD_MS, tm=u*VL_POD_MS/1000, w=H*.74, h=H*1.02; g.save(); g.globalAlpha=a;
  const pods=[]; for(let i=0;i<n;i++) pods.push([-8*z*(i+1),(i%2?1:-1)*(1+(i>>1))*H*1.05]);   // a pod round each adjacent ally, above and below the member
  pods.forEach((q,i)=>{ const cx=x+q[0], cy=y+q[1]+H*.05, k=vlEase(vlClamp((u-.08-i*.06)/cl,0,1)), pop=vlBack(vlClamp((u-i*.06)/.12,0,1));
    if(pop>0) vpObject(g,'pod-doors',cx,cy+h*.5*pop,0,{h:h*pop,sx:.92+.08*k,alpha:a});   // the painted pod doors (art/vfx/pod-doors.webp, vfxpaint3) pop up round the ally and settle as they close
    if(k>.95&&p.amberLedPulse){ const lit=.55+.45*Math.sin(tm*14+i); g.save(); g.globalAlpha=a*lit*.45; vlDisc(g,cx,cy-h*.47,8*z,'#fbbf24'); g.restore(); }   // the cabin lock light pulses
    if(k>.2){ g.save(); g.globalAlpha=a*.8*k; g.strokeStyle='#5eead4'; g.lineWidth=2.4*z; g.setLineDash([5*z,4*z]); g.lineDashOffset=-tm*30; g.beginPath(); g.moveTo(cx+w*.5,cy); g.quadraticCurveTo(x+q[0]*.3+w*.5,(cy+y)/2,x-w*.5,y); g.stroke(); g.restore(); } });   // a tether back to the member
  g.restore(); }

// 18. Giant Sky-Dropped Floor Controller (Konami Code): { buttonSeq: ['U','U','D','D','L','R','L','R','B','A'], meteorCount: 14 }
// Draws on the member (P1_VFX_SELF). A giant pad drops flat under the member's feet and squashes, lights its buttons in the order of buttonSeq, then fires a rainbow of starbeams and meteorCount retro meteors left, at the foes.
const VL_PAD_MS=2600, VL_RAINBOW=['#ef4444','#f97316','#facc15','#22c55e','#38bdf8','#6366f1','#c026d3'];
function vlSkyPad(g,x,y,u,z,p){ p=vlP(p,{buttonSeq:['U','U','D','D','L','R','L','R','B','A'],meteorCount:14}); const H=vlH(p,z), fy=y+H*.5+5*z, seq=Array.isArray(p.buttonSeq)&&p.buttonSeq.length?p.buttonSeq.map(String):['U','D'], n=seq.length, mc=vlClamp(Math.round(+p.meteorCount)||14,4,30), a=vlFade(u,.12), dr=vlClamp(u/.14,0,1), land=dr>=1, sq=land?Math.max(0,.25*Math.exp(-(u-.14)*30)*Math.cos((u-.14)*90)):0, step=vlClamp(Math.floor(vlClamp((u-.16)/.44,0,.999)*n),0,n-1), lit=u>.16&&u<.62?seq[step]:'', tm=u*VL_PAD_MS/1000; g.save(); g.globalAlpha=a;
  const foe=vlFoeOf(p,x,y,z);
  if(u>.6){ const bu=vlClamp((u-.6)/.25,0,1), ay=y-H*.2; VL_RAINBOW.forEach((c,i)=>{ const ty=foe.y+(i-3)*17*z; g.globalAlpha=a*(1-Math.max(0,(u-.85)/.15))*.9; g.strokeStyle=c; g.lineWidth=5.5*z; g.lineCap='round'; g.beginPath(); g.moveTo(x-30*z,ay); g.lineTo(x-30*z+(foe.x-x+30*z)*vlEase(bu),ay+(ty-ay)*vlEase(bu)); g.stroke(); });   // starbeams
    for(let i=0;i<mc;i++){ const t=vlClamp((u-.56)*2.4-vlRnd(i)*.55,0,1); if(t<=0||t>=1) continue; const mx=foe.x-(vlRnd(i+30)-.35)*150*z-t*70*z, my=-30*z+t*(foe.y+40*z)+vlRnd(i+60)*20*z; g.globalAlpha=a*(1-t*.3); g.strokeStyle='#fde68a'; g.lineWidth=3*z; g.beginPath(); g.moveTo(mx+34*z,my-34*z); g.lineTo(mx,my); g.stroke(); g.fillStyle=i%2?'#fff':'#f9a8d4'; vlStar(g,mx,my,6*z,2*z,4,t*6); g.fill(); } }   // retro meteors
  const PW=114*z*(1+sq), sz=vpSize('sky-controller',PW), ph=sz.h*.7*(1-sq*.9), py=fy-(1-vlEase(dr))*(fy+90*z), top=py-ph*.5;
  g.globalAlpha=a; vpObject(g,'sky-controller',x,py+ph*.5,PW,{sy:.7*(1-sq*.9),alpha:a});   // the painted giant pad (art/vfx/sky-controller.webp, vfxpaint3) drops flat under the member and squashes
  const BT={L:[.12,.5],R:[.24,.5],U:[.18,.3],D:[.18,.7],B:[.75,.5],A:[.87,.5]}, b=BT[lit];
  if(b) vpDraw(g,'status-badges',x-PW/2+b[0]*PW,top+b[1]*ph,34*z,0,{f0:2,f1:2,hold:true,alpha:a});   // the button of the code lights up
  if(u>.14&&u<.66){ vlText(g,seq.slice(0,step+1).join(' '),x,fy-H*1.05,12*z,'#fde047','#1e1b4b'); }   // the code so far, over the pad
  g.restore(); }

// 19. Three-Tier Showstopper Cake Cart: { sparklerCount: 9, partyInfusionTint: '#ef4444' }
// Draws on the member (P1_VFX_SELF): a cart rolls in behind the party carrying a three-tier cake, sparklers fizz gold on the tiers, and embers in partyInfusionTint rise over the allies (the infused next attack).
const VL_CAKE_MS=2300;
function vlCake(g,x,y,u,z,p){ z*=.8; p=vlP(p,{sparklerCount:9,partyInfusionTint:'#ef4444'}); const H=vlH(p,z), fy=y+H*.5+4*z, a=vlFade(u,.2), roll=vlEase(vlClamp(u/.3,0,1)), cx=x+50*z+(1-roll)*220*z, tint=/^#[0-9a-f]{6}$/i.test(p.partyInfusionTint)?p.partyInfusionTint:'#ef4444'; g.save(); g.globalAlpha=a;
  vpObject(g,'cake-cart',cx,fy,0,{h:H*1.25,shadow:.8,alpha:a});   // the painted cart and its three-tier cake with lit sparklers (art/vfx/cake-cart.webp, vfxpaint3) rolls in behind the party
  if(u>.3){ for(let i=0;i<16;i++){ const t=vlClamp(((u-.3)*1.5+vlRnd(i)*.5)%1,0,1), ex=x+(vlRnd(i+5)-.5)*90*z-t*30*z, ey=fy-H*.1-t*H*1.15; g.globalAlpha=a*Math.sin(t*Math.PI)*.9; vlDisc(g,ex,ey,(2.4+vlRnd(i+9)*2)*z,tint); } }   // embers carried to the allies
  g.restore(); }

// 20. Colossal Sky-Steamer & Diamond-Gold Dumpling: { targetAllyId, squashBounceFactor: .18, sparkleDensity: 28 }
// Draws on the member (P1_VFX_SELF), the ally who gets the free skill: a bamboo steamer unlatches overhead, a house-sized diamond-gold dumpling drops on the ally, squashes by squashBounceFactor and bounces softly, and sparkleDensity gold Pep sparkles burst out.
const VL_DUMP_MS=2400;
function vlDumpling(g,x,y,u,z,p){ p=vlP(p,{targetAllyId:'',squashBounceFactor:.18,sparkleDensity:28}); const H=vlH(p,z), fy=y+H*.5, R=H*.85, bf=vlClamp(+p.squashBounceFactor||.18,.05,.4), nsp=vlClamp(Math.round(+p.sparkleDensity)||28,6,50), a=vlFade(u,.2); g.save(); g.globalAlpha=a;
  const fall=vlClamp((u-.06)/.26,0,1), tb=Math.max(0,u-.32), sq=fall>=1?bf*Math.exp(-tb*9)*Math.cos(tb*26):0, DW=R*2.3, DH=vpSize('dumpling',DW).h, by=fy+8*z-(1-fall*fall)*(fy+DH+40*z), cy=fy-DH*.45;   // the steamer falls on the ally, squashes and settles
  vpObject(g,'dumpling',x,by,DW,{sx:1+sq,sy:1-sq*1.1,shadow:fall>=1?.8:0,alpha:a});   // the painted bamboo steamer with its diamond-gold dumpling (art/vfx/dumpling.webp, vfxpaint3)
  if(u>.34){ for(let i=0;i<nsp;i++){ const t=vlClamp((u-.34)*1.7-vlRnd(i)*.3,0,1); if(t<=0||t>=1) continue; const an=vlRnd(i+40)*VL_TAU, d=(R*.9+t*R*1.1); g.globalAlpha=a*(1-t); g.fillStyle=i%3?'#fde047':'#fff'; vlStar(g,x+Math.cos(an)*d,cy+Math.sin(an)*d*.7,(3+vlRnd(i+7)*3)*z,1.1*z,4,t*5+i); g.fill(); } }   // Pep sparkles
  g.restore(); }

// 21. Giant Wooden Easel & Neon Portrait Reveal: { targetEnemyId, gemCount: 24, forcePeeve: 'Razzle' }
// Draws on the member (P1_VFX_SELF): an easel flips open beside it, a velvet drape falls off a neon portrait, neon watercolour waves blast left at the foe and gemCount craft gems fly with them; a chip names the forced pet peeve.
const VL_EASEL_MS=2300;
function vlEasel(g,x,y,u,z,p){ p=vlP(p,{targetEnemyId:'',gemCount:24,forcePeeve:'Razzle'}); const H=vlH(p,z), fy=y+H*.5, gc=vlClamp(Math.round(+p.gemCount)||24,6,40), a=vlFade(u,.2), ex=x-64*z, fl=vlBack(vlClamp(u/.18,0,1)), foe=vlFoeOf(p,x,y,z), tm=u*VL_EASEL_MS/1000; g.save(); g.globalAlpha=a; g.lineCap='round';
  if(fl>0) vpObject(g,'easel',ex,fy,0,{h:H*1.3*fl,alpha:a});   // the painted easel and its neon portrait (art/vfx/easel.webp, vfxpaint3) flips open beside the member
  if(u>.34){ const bu=vlClamp((u-.34)/.4,0,1); for(let k=0;k<5;k++){ g.globalAlpha=a*(1-vlClamp((u-.78)/.22,0,1))*.8; g.strokeStyle=['#38bdf8','#f472b6','#a3e635','#facc15','#c084fc'][k]; g.lineWidth=6*z; g.beginPath(); const L=(ex-14*z-foe.x)*vlEase(bu); for(let s=0;s<=14;s++){ const px=ex-20*z-L*s/14, py=fy-H*.8+(foe.y-fy+H*.8)*(s/14)*vlEase(bu)+Math.sin(s*1.2-tm*10+k)*7*z+(k-2)*6*z; s?g.lineTo(px,py):g.moveTo(px,py); } g.stroke(); }   // watercolour waves
    g.lineWidth=1.2*z; for(let i=0;i<gc;i++){ const t=vlClamp((u-.36)*1.9-vlRnd(i)*.35,0,1); if(t<=0||t>=1) continue; const gx=ex-20*z-(ex-foe.x)*t, gy=fy-H*.8+(foe.y-fy+H*.8)*t-Math.sin(t*Math.PI)*34*z+(vlRnd(i+9)-.5)*26*z; g.globalAlpha=a; vlPoly(g,[[gx,gy-5*z],[gx+4*z,gy],[gx,gy+5*z],[gx-4*z,gy]],['#f472b6','#38bdf8','#fde047','#a3e635'][i%4],'#fff'); } }   // craft gems
  if(u>.74){ g.globalAlpha=a*vlClamp((u-.74)/.1,0,1); vlText(g,String(p.forcePeeve)+' Pet Peeve',foe.x,foe.y-(foe.h||90*z)*.6-18*z,12*z,'#e9d5ff','#4c1d95'); }
  g.restore(); }

// 22. Broadway Spotlights & Flashbulb Rig: { dimAlpha: .42, flashCount: 12, trackCaster: true }
// Draws on the member (P1_VFX_SELF): the clearing dims, three golden theatre spotlights swing in from above onto the member (they follow it when trackCaster is true, else they sit on its starting spot), and flashCount flashbulbs pop in the dark from the contact.
const VL_SPOT_MS=2200;
function vlSpot(g,x,y,u,z,p){ p=vlP(p,{dimAlpha:.42,flashCount:12,trackCaster:true}); const H=vlH(p,z), da=vlClamp(+p.dimAlpha||.42,.1,.7), fc=vlClamp(Math.round(+p.flashCount)||12,3,24), a=vlFade(u,.2), k=vlEase(vlClamp(u/.2,0,1)), lx=p.trackCaster?x:x+Math.sin(u*9)*10*z, ly=y; g.save();
  vlDim(g,da*a*k,'#0b0618',{x:lx,y:ly+H*.1,rx:H*.7,ry:H*.62});   // the screen darkens, the caster's spot stays lit
  const RH=H*1.55, fl=y+H*.5;
  for(const sd of [-1,1]){ const rx=lx+sd*H*1.35, up=(1-k)*RH*.4; vpObject(g,'spotlight-rig',rx,fl+up,0,{h:RH,flip:sd>0,alpha:a*k});   // a painted lighting stand (art/vfx/spotlight-rig.webp, vfxpaint3) on each side of the member
    const sx=rx, sy=fl+up-RH*.9, tx=lx, ty=ly+H*.3, d=Math.hypot(sx-tx,sy-ty);
    if(k>.3) vpDraw(g,'spotlight-beams',(sx+tx)/2,(sy+ty)/2,0,.35+.25*Math.sin(u*14+sd),{w:d*1.1,h:d*.55,f0:1,f1:3,rot:Math.atan2(sy-ty,sx-tx),alpha:a*k*.85}); }   // its painted beam falls on the member (art/vfx/spotlight-beams.webp)
  for(let i=0;i<fc;i++){ const t=vlClamp((u-.34)*3-vlRnd(i)*1.4,0,1); if(t<=0||t>=1) continue; const fx=(vlRnd(i+3)*.9+.05)*VL_W, fy=ly-H*.9+vlRnd(i+11)*H*1.9; vpDraw(g,'status-badges',fx,fy,(26+30*(1-t))*z,t,{f0:2,f1:6,alpha:a}); }   // flashbulbs pop in the dark
  g.restore(); }

// 23. Sofa-Cushion Citadel & Twin-Lamby Lookouts: { partyShieldPct: .25, antiPushAnchor: true }
// Draws on the member (P1_VFX_SELF): sofa cushions pop up one by one into a pillow-fort wall across the party side, two Lambies sit on top as lookouts, and with antiPushAnchor a small anchor marks the fort as fixed on the timeline.
const VL_FORT_MS=1900;
function vlFort(g,x,y,u,z,p){ p=vlP(p,{partyShieldPct:.25,antiPushAnchor:true}); const H=vlH(p,z), fy=y+H*.5+3*z, a=vlFade(u,.22), cols=6, cw=17*z, FW=cols*cw*1.7, FH=vpSize('cushion-fort',FW).h, t=vlBack(vlClamp(u/.3,0,1)); g.save(); g.globalAlpha=a;
  if(t>0) vpObject(g,'cushion-fort',x,fy,FW,{sx:t,sy:t,shadow:.9,alpha:a});   // the painted sofa-cushion fort with its two Lamby lookouts (art/vfx/cushion-fort.webp, vfxpaint3) pops up across the party side
  if(p.antiPushAnchor&&u>.55){ const ap=vlClamp((u-.55)/.14,0,1); g.globalAlpha=a*ap; const ax=x+FW*.5+8*z, ay=fy-FH*.35; g.strokeStyle='#0f766e'; g.lineWidth=3.2*z; g.beginPath(); g.arc(ax,ay-8*z,3.4*z,0,VL_TAU); g.moveTo(ax,ay-4*z); g.lineTo(ax,ay+12*z); g.moveTo(ax-6*z,ay); g.lineTo(ax+6*z,ay); g.moveTo(ax-10*z,ay+6*z); g.quadraticCurveTo(ax,ay+18*z,ax+10*z,ay+6*z); g.stroke(); }   // an anchor
  if(u>.3){ g.globalAlpha=a*vlClamp((u-.3)/.12,0,1); vlText(g,'+'+Math.round(vlClamp(+p.partyShieldPct||.25,0,1)*100)+'% shield',x,fy-FH-14*z,10*z,'#d1fae5','#064e3b'); }
  g.restore(); }

// 24. Star-Lit Kingdom of Ten-Thousand Blankets: { targetAllyId, warmWaveDelayTurns: 1, twinkleStars: 30 }
// Draws on the member (P1_VFX_SELF): a castle of quilted blankets rises behind the party under warm string lights (twinkleStars of them), the heal glow lifts off it, and a warm Sizzle wave rolls left at the foes; the wave lands warmWaveDelayTurns turns later, marked by pips.
const VL_CASTLE_MS=2700;
function vlCastle(g,x,y,u,z,p){ p=vlP(p,{targetAllyId:'',warmWaveDelayTurns:1,twinkleStars:30}); const H=vlH(p,z), fy=y+H*.5+4*z, a=vlFade(u,.2), rise=vlEase(vlClamp(u/.3,0,1)), tm=u*VL_CASTLE_MS/1000, cx=x+8*z, cw=104*z; g.save(); g.globalAlpha=a;
  if(rise>0) vpObject(g,'blanket-castle',cx,fy,cw*1.35,{sy:rise,shadow:.85,alpha:a});   // the painted castle of quilted blankets with its lit windows and stars (art/vfx/blanket-castle.webp, vfxpaint3) rises behind the party
  if(u>.5){ const wu=vlClamp((u-.5)/.4,0,1), foe=vlFoeOf(p,x,y,z), wx=cx-cw*.5-(cx-cw*.5-foe.x)*vlEase(wu)*.9; vpDraw(g,'sizzle-wave',wx,fy-H*.25,0,wu,{w:90*z,h:70*z,alpha:a*(1-wu*.6)}); }   // the warm wave rolls left: the painted heat wave (art/vfx/sizzle-wave.webp)
  g.globalAlpha=a; vlPipRow(g,cx-cw*.2,fy+11*z,vlClamp(Math.round(+p.warmWaveDelayTurns)||1,1,3),z);
  g.restore(); }

// 25. Trampoline-Sized Pink Whoopee Cushion: { inflateMs: 650, blastScale: 2.1, breakStances: true }
// Draws on the foe (flat on its floor): the cushion slides in from the right under the enemy line, inflates over inflateMs, then goes off in a PFFFFRT! shockwave of blastScale and, when breakStances is true, cracks break the foes' stances.
const VL_WHOOPEE_MS=2000;
function vlWhoopee(g,x,y,u,z,p){ p=vlP(p,{inflateMs:650,blastScale:2.1,breakStances:true}); const H=vlH(p,z), fy=y+H*.5, inf=vlClamp(+p.inflateMs||650,300,1200)/VL_WHOOPEE_MS, bs=vlClamp(+p.blastScale||2.1,1,3), sl=vlEase(vlClamp(u/.2,0,1)), pu=vlClamp((u-.2)/inf,0,1), bu=vlClamp((u-.2-inf)/.45,0,1), a=vlFade(u,.18), cx=x+(1-sl)*260*z, rx=(40+pu*20)*z*(bu>0?1-bu*.4:1), ry=(10+pu*16)*z*(bu>0?1-bu*.6:1); g.save(); g.globalAlpha=a;
  vpObject(g,'whoopee-cushion',cx,fy+4*z,rx*2.1,{sy:(ry+4*z)*2/(rx*2.1*vpSize('whoopee-cushion',1).h),shadow:.95,alpha:a});   // the painted cushion (art/vfx/whoopee-cushion.webp, vfxpaint3) slides in flat and inflates
  if(bu>0){ for(let k=0;k<2;k++){ const ru=vlClamp(bu*1.2-k*.2,0,1); if(ru<=0||ru>=1) continue; const R=rx*2*(1+ru*bs*.9); vpDraw(g,'racket-rings',cx,fy,0,ru,{w:R,h:R*.4,alpha:a}); }   // the shockwave: the painted pink rings (art/vfx/racket-rings.webp) flat on the floor
    g.globalAlpha=a; vlText(g,'PFFFFRT!',cx,fy-H*.75-bu*14*z,Math.round((16+bs*5)*z/1.8),'#fbcfe8','#831843');
    if(p.breakStances&&bu>.2){ g.globalAlpha=a*vlClamp((bu-.2)/.2,0,1)*(1-Math.max(0,(u-.85)/.15)); g.strokeStyle='#fde047'; g.lineWidth=3*z; g.beginPath(); g.moveTo(x-16*z,fy-H*.7); g.lineTo(x-4*z,fy-H*.5); g.lineTo(x-14*z,fy-H*.34); g.lineTo(x,fy-H*.16); g.moveTo(x+14*z,fy-H*.72); g.lineTo(x+4*z,fy-H*.52); g.lineTo(x+12*z,fy-H*.36); g.stroke(); } }   // cracks: the stance breaks
  g.restore(); }

// 26. Full-House 8-Seat Sunday Dinner Table: { durationRounds: 2, candleFlicker: true }
// Draws on the member (P1_VFX_SELF): a long table with eight chairs glides across the party side and settles, candlelight warms every ally (flickering when candleFlicker is true), and pips mark the rounds it stays.
const VL_TABLE_MS=3000;
function vlTable(g,x,y,u,z,p){ p=vlP(p,{durationRounds:2,candleFlicker:true}); const H=vlH(p,z), fy=y+H*.5+6*z, a=vlFade(u,.18), rd=vlClamp(Math.round(+p.durationRounds)||2,1,3), gl=vlEase(vlClamp(u/.28,0,1)), cx=x+8*z+(1-gl)*260*z, tw=112*z, tm=u*VL_TABLE_MS/1000; g.save(); g.globalAlpha=a;
  const fl=p.candleFlicker?.7+.3*Math.sin(tm*17)*Math.sin(tm*5.3):.85; g.globalAlpha=a*fl*.4*gl; const lg=g.createRadialGradient(cx,fy-H*.5,4*z,cx,fy-H*.5,H*1.3); lg.addColorStop(0,'rgba(253,186,116,.85)'); lg.addColorStop(1,'rgba(253,186,116,0)'); g.fillStyle=lg; g.beginPath(); g.arc(cx,fy-H*.5,H*1.3,0,VL_TAU); g.fill(); g.globalAlpha=a;   // candlelight over the party
  vpObject(g,'dinner-table',cx,fy+4*z,tw*1.5,{shadow:.9,alpha:a});   // the painted Sunday table with its eight chairs, food and candles (art/vfx/dinner-table.webp, vfxpaint3) glides in and settles
  if(u>.35){ for(let i=0;i<7;i++){ const t=vlClamp(((u-.35)*1.3+vlRnd(i)*.6)%1,0,1); g.globalAlpha=a*Math.sin(t*Math.PI)*.85; g.fillStyle=i%2?'#fde68a':'#fb923c'; vlStar(g,cx+(vlRnd(i+8)-.5)*tw*.9,fy-H*.2-t*H*.7,3.2*z,1*z,4,t*4); g.fill(); } }   // little heal and boost sparks
  g.globalAlpha=a; vlPipRow(g,cx-5*z*(rd-1),fy+13*z,rd,z);
  g.restore(); }

// 27. Rising Full Moon & Moonlight Embrace: { targetAllyId, moonRiseMs: 1800, sizzleShave: 2 }
// Draws on the member (P1_VFX_SELF): the screen cools to night blue, a radiant full moon rises over the party side (moonRiseMs), a column of moonlight falls on the target ally, and a warm Sizzle shockwave rolls left; sizzleShave pips show the Composure it takes.
const vlMoonMs=p=>Math.round(vlClamp(+(p&&p.moonRiseMs)||1800,800,3000)+900);
function vlMoon(g,x,y,u,z,p){ p=vlP(p,{targetAllyId:'',moonRiseMs:1800,sizzleShave:2}); const H=vlH(p,z), fy=y+H*.5, tot=vlMoonMs(p), rms=vlClamp(+p.moonRiseMs||1800,800,3000), rise=vlEase(vlClamp(u*tot/rms,0,1)), a=vlFade(u,.18), mx=x+34*z, my=VL_HT*.62-rise*VL_HT*.46, R=34*z, tm=u*tot/1000, sh=vlClamp(Math.round(+p.sizzleShave)||2,0,4); g.save();
  vlDim(g,.34*a*rise,'#0a1033'); g.globalAlpha=a*rise;
  vpDraw(g,'moon-glow',mx,my,R*5,.5+.2*Math.sin(tm*3),{f0:3,f1:5,alpha:a*rise*.8});   // the painted moonlight halo (art/vfx/moon-glow.webp)
  vpObject(g,'full-moon',mx,my+R,R*2,{alpha:a*rise});   // the painted full moon (art/vfx/full-moon.webp, vfxpaint3) rises over the party side
  if(rise>.7){ const ca=vlClamp((rise-.7)/.3,0,1), tx=x, ty=fy-H*.3, d=Math.hypot(mx-tx,my-ty); vpDraw(g,'spotlight-beams',(mx+tx)/2,(my+ty)/2,0,.5,{w:d*1.15,h:d*.5,f0:1,f1:1,hold:true,tint:'#fef3c7',rot:Math.atan2(my-ty,mx-tx),alpha:a*ca*.7}); }   // moonlight falls on the ally: a painted beam (art/vfx/spotlight-beams.webp)
  if(u*tot>rms*.8){ const wu=vlClamp((u*tot-rms*.8)/(tot*.25),0,1), wx=x-wu*(x+40*z)*.95; vpDraw(g,'sizzle-wave',wx,fy-H*.25,0,wu,{w:96*z,h:76*z,alpha:a*(1-wu*.5)}); if(sh&&wu>.1){ g.globalAlpha=a*(1-wu); vlPipRow(g,wx-5*z*(sh-1),fy-H*.45-60*z,sh,z); } }   // the warm shockwave: the painted heat wave (art/vfx/sizzle-wave.webp)
  for(let i=0;i<14;i++){ const sx=vlRnd(i)*VL_W, sy=vlRnd(i+9)*VL_HT*.5, tw=.5+.5*Math.sin(tm*5+i*3); g.globalAlpha=a*rise*tw*.9; g.fillStyle='#fff'; vlStar(g,sx,sy,2.6*z,.6*z,4,0); g.fill(); }
  g.restore(); }

// 28. Fifty-Year Sparkling Soapy Tsunami: { sweepMs: 1650, wipeHazards: true, wipeBuffs: true }
// Draws on the foe: a wall of soapy water surges right to left across the whole enemy clearing over sweepMs, bubbles riding its crest; behind it the foes gleam (sparkles) and drip. wipeHazards and wipeBuffs add small struck-through chips (hazard, buff) that the wave scrubs away.
const vlTideMs=p=>Math.round(vlClamp(+(p&&p.sweepMs)||1650,800,3000)+450);
function vlTsunami(g,x,y,u,z,p){ p=vlP(p,{sweepMs:1650,wipeHazards:true,wipeBuffs:true}); const H=vlH(p,z), fy=y+H*.5+8*z, tot=vlTideMs(p), su=vlClamp(u*tot/vlClamp(+p.sweepMs||1650,800,3000),0,1), wx=VL_W+110*z-(VL_W+260*z)*su, a=vlFade(u,.2), wh=H*2.1; g.save(); g.globalAlpha=a;
  if(su>0&&su<1){ const WS=wh*1.5; vpDraw(g,'tsunami-water',wx+30*z,fy-WS*.36,WS,vlClamp(.15+su*.85,0,1),{flip:true,alpha:a}); vpDraw(g,'tsunami-water',wx+WS*.62,fy-WS*.3,WS*.8,vlClamp(su*.9+.25,0,1),{flip:true,alpha:a*.85});   // the painted soapy wave (art/vfx/tsunami-water.webp, vfxpaint3) curling toward the foes, with a second swell behind it
    if(p.wipeHazards||p.wipeBuffs){ const chips=[]; if(p.wipeHazards) chips.push(['hazard','#facc15']); if(p.wipeBuffs) chips.push(['buff','#4ade80']); chips.forEach((c,i)=>{ const cx=x-30*z+i*54*z, gone=wx<cx+40*z; g.globalAlpha=a*(gone?.25:1); vlBox(g,cx-22*z,y-H*.95-i*2*z,44*z,13*z,c[1],'#111827',5*z); vlText(g,c[0],cx,y-H*.95+6.5*z-i*2*z,8*z,'#111','#fff',2*z); if(gone){ g.strokeStyle='#dc2626'; g.lineWidth=2.4*z; g.beginPath(); g.moveTo(cx-24*z,y-H*.95+6*z-i*2*z); g.lineTo(cx+24*z,y-H*.95+6*z-i*2*z); g.stroke(); } }); } }   // the chips it scrubs away
  if(su>.55){ const gu=vlClamp((su-.55)/.45,0,1); for(let i=0;i<10;i++){ const t=vlClamp(gu*1.1-vlRnd(i)*.35,0,1); if(t<=0||t>=1) continue; g.globalAlpha=a*Math.sin(t*Math.PI); g.fillStyle=i%2?'#fff':'#bae6fd'; vlStar(g,x+(vlRnd(i+5)-.5)*90*z,y+(vlRnd(i+13)-.5)*H*1.2,(4+vlRnd(i)*4)*z,1.2*z,4,t*4); g.fill(); } }   // the foes gleam
  g.restore(); }

// 29. Gleaming Brass-and-Iron Rikers Warden Gates: { dropMs: 480, screenShakePx: 6, durationRounds: 2 }
// Draws on the member (P1_VFX_SELF): a tall brass-and-iron gate thunders down in front of the party (the foe side of the member) in dropMs, the gate and the ground shake by screenShakePx as it lands, the keys ring clangs, and one pip per round shows how long it stands.
const VL_GATES_MS=2200;
function vlGates(g,x,y,u,z,p){ p=vlP(p,{dropMs:480,screenShakePx:6,durationRounds:2}); const H=vlH(p,z), fy=y+H*.5+4*z, dm=vlClamp(+p.dropMs||480,200,900)/VL_GATES_MS, sk=vlClamp(+p.screenShakePx||6,0,14), rd=vlClamp(Math.round(+p.durationRounds)||2,1,3), a=vlFade(u,.2), dd=vlClamp(u/dm,0,1), land=u>=dm, since=Math.max(0,u-dm), shake=land?Math.round(Math.sin(since*VL_GATES_MS*.06)*sk*Math.max(0,1-since*VL_GATES_MS/360))*z/1.8:0, gx=x-42*z, gh=H*1.5, bot=fy-(1-dd*dd)*(fy+40*z); g.save(); g.globalAlpha=a; g.translate(shake,0);
  vpObject(g,'iron-gates',gx,bot,0,{h:gh,shadow:land?.9:0,alpha:a});   // the painted brass-and-iron gates (art/vfx/iron-gates.webp, vfxpaint3) thunder down in front of the party
  if(land){ const t=since*VL_GATES_MS/500; if(t<1){ const GW=vpSize('iron-gates',0,{h:gh}).w; for(const s of [-1,1]) vpDraw(g,'porsche-light',gx+s*GW*.35,fy-6*z,GW*.6,t,{f0:4,f1:7,sy:.55,alpha:a*(1-t)}); }   // dust thrown up where it lands (the painted dust, art/vfx/porsche-light.webp)
    if(since*VL_GATES_MS<300) vpDraw(g,'clobber-impact',gx,fy-8*z,90*z,since*VL_GATES_MS/300,{f0:1,f1:7}); }   // the clang flash
  g.restore(); g.save(); g.globalAlpha=a; if(land){ const ka=vlClamp(since*2.4,0,1); g.translate(x+6*z,y-H*.05); g.rotate(Math.sin(since*VL_GATES_MS*.02)*.18*(1-ka)); g.strokeStyle='#92400e'; g.lineWidth=2.4*z; g.beginPath(); g.arc(0,0,7*z,0,VL_TAU); g.stroke(); for(let k=0;k<3;k++){ g.fillStyle='#fbbf24'; g.fillRect(8*z+k*5*z,-2*z,3*z,9*z); } }   // the ring of brass keys
  g.restore(); g.save(); g.globalAlpha=a; vlPipRow(g,gx-5*z*(rd-1),fy+13*z,rd,z); g.restore(); }

// 30. Cattail Pier Pilings, Swells & Breaching Catch (NO BOAT): { fishTier: 'striper'|'leviathan', tallySpent: 0..4, showFoldingChair: true }
// Draws on the foe: Long Island Sound swells surge on the left, weathered pier pilings stand on the member's edge with a shore folding chair (showFoldingChair), and the catch breaches: a trophy striper leaps and arcs, or a whale-sized leviathan breaches behind the foe. Canon lock: there is no boat anywhere in it. tallySpent pips show the tally.
const VL_PIER_MS=2600;
function vlPier(g,x,y,u,z,p){ p=vlP(p,{fishTier:'striper',tallySpent:0,showFoldingChair:true}); const H=vlH(p,z), fy=y+H*.5+8*z, lev=p.fishTier==='leviathan', ts=vlClamp(Math.round(+p.tallySpent)||0,0,4), a=vlFade(u,.18), fr=vlFrom(p,x,y,z), tm=u*VL_PIER_MS/1000, sw=vlEase(vlClamp(u/.25,0,1)); g.save(); g.globalAlpha=a; g.lineWidth=2.2*z; g.lineJoin='round';
  const bx=lev?x-30*z:x; if(u>.25){ const bu=vlClamp((u-.25)/.55,0,1), rise=Math.sin(Math.min(1,bu*1.6)*Math.PI*.5), OH=H*(lev?2.3:1.45);   // the catch breaches: the painted pilings and leaping fish (art/vfx/pier-leviathan.webp, vfxpaint3), a whale-sized one for the leviathan
    vpObject(g,'pier-leviathan',bx,fy-14*z+(1-rise)*OH*.7,0,{h:OH,alpha:a*vlClamp(bu*3,0,1)});
    if(bu<.6) vpDraw(g,'drench-splash',bx,fy-6*z,OH*.9,vlClamp(bu/.6,0,1),{alpha:a*.9}); }   // the splash as it breaks the surface (art/vfx/drench-splash.webp)
  for(let k=0;k<3;k++){ g.globalAlpha=a*(.55+k*.15)*sw; g.fillStyle=['#0c4a6e','#0369a1','#38bdf8'][k]; g.beginPath(); g.moveTo(-20*z,fy+10*z); for(let s=0;s<=16;s++){ const px=-20*z+s*(x+120*z+20*z)/16; g.lineTo(px,fy-(18+k*10)*z*sw-Math.sin(s*.9+tm*3.2+k*1.5)*(8+k*2)*z); } g.lineTo(x+120*z,fy+10*z); g.closePath(); g.fill(); }   // the swells surging on the left, over the foot of the catch
  g.globalAlpha=a;
  if(p.showFoldingChair){ const cx=fr.x+54*z, cy=fy; g.strokeStyle='#334155'; g.lineWidth=2.4*z; g.beginPath(); g.moveTo(cx-10*z,cy); g.lineTo(cx+8*z,cy-22*z); g.moveTo(cx+10*z,cy); g.lineTo(cx-8*z,cy-22*z); g.moveTo(cx-10*z,cy-22*z); g.lineTo(cx-12*z,cy-44*z); g.stroke(); vlBox(g,cx-12*z,cy-26*z,24*z,5*z,'#2563eb','#1e293b',2*z); vlBox(g,cx-14*z,cy-50*z,8*z,24*z,'#2563eb','#1e293b',2*z); }   // the shore folding chair
  if(lev||ts>0){ vlPipRow(g,x-5*z*(Math.max(ts,1)-1),fy+14*z,Math.max(ts,lev?1:0),z); }
  g.restore(); }

// 31. Sentient Back-Garden Ghost Pepper: { coneWidthDeg: 42, instantBurnTicks: 2 }
// Draws on the member (P1_VFX_SELF): a ghost pepper with a face floats forward off the member's open palm, swells, and roars a cone of Sizzle fire left across the foes, coneWidthDeg wide; instantBurnTicks flame pips show the burn ticks it triggers.
const VL_PEPPER_MS=2300;
function vlPepper(g,x,y,u,z,p){ p=vlP(p,{coneWidthDeg:42,instantBurnTicks:2}); const H=vlH(p,z), a=vlFade(u,.18), fl=vlEase(vlClamp(u/.3,0,1)), px=x-14*z-fl*44*z, py=y-H*.15-fl*H*.22, sw=1+.25*vlClamp((u-.25)/.12,0,1), cw=vlClamp(+p.coneWidthDeg||42,15,80)*Math.PI/180, nt=vlClamp(Math.round(+p.instantBurnTicks)||2,0,4), foe=vlFoeOf(p,x,y,z); g.save(); g.globalAlpha=a; g.lineJoin='round'; g.lineWidth=2.2*z;
  vlBox(g,x-24*z,y+H*.1,30*z,7*z,'#fcd9b0','#92400e',3*z);   // the open palm
  if(u>.3){ const ru=vlClamp((u-.3)/.5,0,1), ang=Math.atan2(foe.y-py,foe.x-px), L=Math.hypot(foe.x-px,foe.y-py)+40*z, mx=px-12*z; const len=L*vlEase(ru); vpDraw(g,'pepper-flame',mx+Math.cos(ang)*len*.48,py+Math.sin(ang)*len*.48,0,ru,{w:len*1.12,h:len*.78*(cw/.73),rot:ang-Math.PI,alpha:a*(1-Math.max(0,(u-.82)/.18))});   // the roaring cone is the painted flame (art/vfx/pepper-flame.webp), its embers painted in
    for(let i=0;i<nt;i++){ const t=vlClamp((ru-.5)*2-i*.25,0,1); if(t<=0) continue; vpDraw(g,'pepper-flame',foe.x+i*16*z,foe.y-(foe.h||90*z)*.7-6*z,30*z,.3+.2*Math.sin(u*40+i),{f0:1,f1:3,rot:Math.PI/2,alpha:a*t*(1-Math.max(0,(u-.86)/.14))}); } }   // burn tick flames over the foe, small painted flames pointing up
  vpObject(g,'ghost-pepper',px,py+24*z*sw,0,{h:48*z*sw,rot:-.25,alpha:a});   // the painted ghost pepper with its face (art/vfx/ghost-pepper.webp, vfxpaint3) floats off the palm and swells
  g.restore(); }

// 32. Leaning Museum-Sized Grand Terracotta Amphora: { hitsToAbsorb: 2, shardCount: 36, dualFlavor: ['Clobber','Razzle'] }
// Draws on the foe, in the gap between the formations: a giant amphora rises calmly and leans, absorbs hitsToAbsorb hits (a crack flash for each), then shatters outward across the foes in shardCount shards, half in each flavour of dualFlavor (orange Clobber, purple Razzle).
const VL_AMPH_MS=2900;
function vlAmphora(g,x,y,u,z,p){ p=vlP(p,{hitsToAbsorb:2,shardCount:36,dualFlavor:['Clobber','Razzle']}); const H=vlH(p,z), fy=y+H*.5+4*z, fr=vlFrom(p,x,y,z), mx=vlClamp((x+fr.x)/2,60*z,VL_W-60*z), hits=vlClamp(Math.round(+p.hitsToAbsorb)||2,1,4), ns=vlClamp(Math.round(+p.shardCount)||36,8,60), rise=vlEase(vlClamp(u/.24,0,1)), sh=u>=.62, su=vlClamp((u-.62)/.38,0,1), a=vlFade(u,.14), AH=H*1.9, fl=Array.isArray(p.dualFlavor)&&p.dualFlavor.length?p.dualFlavor:['Clobber','Razzle']; g.save(); g.lineWidth=2.4*z; g.lineJoin='round';
  if(!sh){ g.globalAlpha=a; vpObject(g,'amphora',mx,fy+(1-rise)*AH*.6,0,{h:AH,rot:-.1,shadow:rise>.9?.7:0,alpha:a});   // the painted terracotta amphora (art/vfx/amphora.webp, vfxpaint3) rises and leans
    for(let h=0;h<hits;h++){ const ht=vlClamp((u-.3-h*.13)/.1,0,1); if(ht<=0||ht>=1) continue; vpDraw(g,'clobber-impact',mx,fy-AH*.5-h*14*z,70*z,ht,{f0:1,f1:6}); } }   // a painted impact flash for each absorbed hit
  else { const FC={Clobber:'#ea580c',Razzle:'#a855f7',Sizzle:'#dc2626',Drench:'#0284c7'}, c0=FC[fl[0]]||'#ea580c', c1=FC[fl[1]||fl[0]]||'#a855f7'; for(let i=0;i<ns;i++){ const r1=vlRnd(i), t=vlClamp(su*1.25-r1*.2,0,1); if(t<=0) continue; const dir=Math.PI+(vlRnd(i+5)-.5)*1.2, d=(60+vlRnd(i+9)*260)*z*vlEase(t), sx=mx+Math.cos(dir)*d, sy=fy-AH*.45+Math.sin(dir)*d*.35+t*t*60*z, col=i%2?c1:c0, sz=(5+vlRnd(i+13)*9)*z; g.globalAlpha=a*(1-t*t); g.save(); g.translate(sx,sy); g.rotate(t*9+i); vlPoly(g,[[-sz,sz*.6],[sz*.2,-sz],[sz,sz*.5]],col,'#431407'); g.restore(); }   // shards fly left over the foes, in the two flavours' colours
    if(su<.5) vpDraw(g,'clobber-impact',mx,fy-AH*.45,170*z,su*2,{f0:1,f1:7,alpha:a}); }   // the shatter flash
  g.restore(); }

// 33. Autonomous Waymo SUV & LA Metro Express Train: { vehicle: 'waymo_rescue'|'la_metro_express', lidarFlash: bool, ruckusGain: 20 }
// Draws on the foe, over its floor, right to left. waymo_rescue: a white SUV with a spinning lidar puck rolls in, a white lidar flash blinds the foes (lidarFlash), its door swings open and a green revive pillar rises at the ally's spot; a chip shows the Ruckus gain.
// la_metro_express: a gleaming LA Metro train rushes across on a rail that climbs steeply (Baxter Street), with speed lines. There is no motion on rails other than the train's own; both are car-free of any boat or other vehicle.
const vlTransitMs=p=>p&&p.vehicle==='la_metro_express'?1900:2300;
function vlTransit(g,x,y,u,z,p){ p=vlP(p,{vehicle:'waymo_rescue',lidarFlash:true,ruckusGain:20}); const H=vlH(p,z), fy=y+H*.5+8*z, a=vlFade(u,.15), tot=vlTransitMs(p), tm=u*tot/1000, metro=p.vehicle==='la_metro_express', fr=vlFrom(p,x,y,z); g.save(); g.globalAlpha=a; g.lineWidth=2.2*z; g.lineJoin='round';
  if(metro){ const su=vlSm(vlClamp(u/.9,0,1)), L=200*z, tx=VL_W+L*.6-(VL_W+L*1.3)*su, slope=.13, ty=fy-6*z-(tx-x)*slope*0; g.strokeStyle='#475569'; g.lineWidth=3*z; g.beginPath(); g.moveTo(-30*z,fy+8*z+slope*(-30*z)); g.lineTo(VL_W+30*z,fy+8*z-slope*30*z); g.stroke();   // the rail climbs a steep Baxter Street line
    for(let i=0;i<16;i++){ g.globalAlpha=a*.35*(1-su*.5); g.strokeStyle='#e2e8f0'; g.lineWidth=2*z; const ly=fy-vlRnd(i)*H*.9, lx=tx+L*.5+vlRnd(i+4)*180*z; g.beginPath(); g.moveTo(lx,ly); g.lineTo(lx+(50+vlRnd(i+9)*60)*z,ly); g.stroke(); }
    g.globalAlpha=a; vpObject(g,'metro-train',tx,ty+4*z,L*1.25,{rot:-slope*.5,alpha:a}); }   // the painted train (art/vfx/metro-train.webp, vfxpaint3), nose to the left
  else { const su=vlEase(vlClamp(u/.5,0,1)), L=118*z, cx=VL_W+L*.7-(VL_W+L*.7-(x+10*z))*su, s=L/110, ch=vpSize('driverless-suv',L*1.12).h||L*.45;
    vpObject(g,'driverless-suv',cx,fy+2*z,L*1.12,{shadow:.9,alpha:a});   // the painted white driverless SUV with its roof sensor (art/vfx/driverless-suv.webp, vfxpaint3), nose to the left
    const sp=tm*7, cr=Math.cos(sp), sr=Math.sin(sp); if(p.lidarFlash&&su>=1){ const fu=vlClamp((u-.5)/.3,0,1); g.globalAlpha=a*(1-fu)*.8; const fg=g.createLinearGradient(cx,0,x-90*z,0); fg.addColorStop(0,'rgba(255,255,255,.9)'); fg.addColorStop(1,'rgba(255,255,255,0)'); g.fillStyle=fg; g.beginPath(); g.moveTo(cx-60*s,fy-40*s); g.lineTo(x-90*z,fy-H*1.1); g.lineTo(x-90*z,fy+10*z); g.closePath(); g.fill(); }   // the lidar flash
    g.globalAlpha=a; g.strokeStyle='rgba(74,222,128,.8)'; g.lineWidth=1.6*z; g.beginPath(); g.arc(cx-2*s,fy+2*z-ch*.96,(10+8*Math.abs(sr))*s,0,VL_TAU); g.stroke();   // the roof sensor's lidar sweep
    if(u>.55){ const ru=vlClamp((u-.55)/.4,0,1), bx=Math.max(20*z,Math.min(VL_W-20*z,fr.x)), by=fy; g.globalAlpha=a*(1-Math.max(0,(ru-.7)/.3))*.75; const rg=g.createLinearGradient(0,by,0,by-H*1.6*ru); rg.addColorStop(0,'rgba(16,185,129,.8)'); rg.addColorStop(1,'rgba(52,211,153,0)'); g.fillStyle=rg; g.fillRect(bx-16*z,by-H*1.6*ru,32*z,H*1.6*ru); }   // the revive pillar
    if(u>.7){ g.globalAlpha=a*vlClamp((u-.7)/.12,0,1); vlText(g,'+'+Math.round(vlClamp(+p.ruckusGain||20,0,100))+' Ruckus',cx-10*z,fy-H*1.0,10*z,'#fde68a','#312e81'); } }
  g.restore(); }

// 34. Ornate Eighth Wooden Dining Chair: { seatHeightPx: 28, decreeBarks: 3 }
// Draws on the member (P1_VFX_SELF, Nara): an ornate wooden chair slides in under her from the right, seatHeightPx tall, and decreeBarks barks pop out of her in speech bubbles; a party cleanse sparkle rises and a small pull chevron points left (+20% pull).
const VL_CHAIR_MS=2200;
function vlChair(g,x,y,u,z,p){ p=vlP(p,{seatHeightPx:28,decreeBarks:3}); const H=vlH(p,z), fy=y+H*.5+3*z, sh=vlClamp(+p.seatHeightPx||28,16,44)*z, nb=vlClamp(Math.round(+p.decreeBarks)||3,1,5), a=vlFade(u,.2), sl=vlEase(vlClamp(u/.25,0,1)), cx=x+(1-sl)*180*z; g.save(); g.globalAlpha=a; g.lineWidth=2.2*z; g.lineJoin='round';
  vpObject(g,'dining-chair',cx,fy+3*z,0,{h:sh+76*z,shadow:1.2,alpha:a});   // the painted ornate chair (art/vfx/dining-chair.webp, vfxpaint3) slides in under her; seatHeightPx sets how tall it stands
  for(let i=0;i<nb;i++){ const bt=vlClamp((u-.34-i*.14)/.1,0,1); if(bt<=0) continue; const k=vlBack(bt), fd=vlClamp((u-.34-i*.14-.12)/.14,0,1); g.globalAlpha=a*(1-fd); g.save(); g.translate(cx-24*z-i*20*z,fy-sh-H*.8-i*14*z); g.scale(k,k); vlBox(g,-17*z,-8*z,34*z,16*z,'#fff','#1e293b',7*z); vlPoly(g,[[4*z,7*z],[10*z,7*z],[12*z,14*z]],'#fff','#1e293b'); vlText(g,'WOOF!',0,0,8*z,'#7c2d12','#fff',2*z); g.restore(); }   // the decree barks
  if(u>.4){ g.globalAlpha=a; for(let i=0;i<6;i++){ const t=vlClamp(((u-.4)*1.2+vlRnd(i)*.5)%1,0,1); g.globalAlpha=a*Math.sin(t*Math.PI); g.fillStyle=i%2?'#fef08a':'#86efac'; vlStar(g,cx+(vlRnd(i+6)-.5)*70*z,fy-sh-t*H*1.2,3*z,1*z,4,t*5); g.fill(); } g.globalAlpha=a; vlChev(g,cx-44*z,fy-sh-24*z,5*z,'#14b8a6',true); vlChev(g,cx-54*z,fy-sh-24*z,5*z,'#14b8a6',true); }   // party cleanse sparkles and the pull chevrons
  g.restore(); }

// 35. Stadium Jumbotron Instant Replay Screen: { rewindAllyId, offenderEnemyId, rewindPct: .5 }
// Draws on the foe (the offender): a jumbotron lowers from above on cables and plays an instant replay of the last hit, its scrub bar rewinding rewindPct of the way back with a rewind glyph; a beam of racket rings runs from the screen to the foe, whose -25% Def penalty shows over it.
const VL_JUMBO_MS=2500;
function vlJumbo(g,x,y,u,z,p){ p=vlP(p,{rewindAllyId:'',offenderEnemyId:'',rewindPct:.5}); const H=vlH(p,z), a=vlFade(u,.18), dn=vlEase(vlClamp(u/.2,0,1)), rp=vlClamp(+p.rewindPct||.5,.1,1), JW=150*z, JS=vpSize('jumbotron',JW), JH=JS.h||JW*.88, sx=VL_W*.5, jt=-JH-10*z+dn*(JH+16*z), tm=u*VL_JUMBO_MS/1000; g.save(); g.globalAlpha=a; g.lineWidth=2.4*z; g.lineJoin='round';
  vlDim(g,.18*a*dn,'#0b1020'); g.strokeStyle='#64748b'; g.lineWidth=2*z; for(const s of [-1,1]){ g.beginPath(); g.moveTo(sx+s*JW*.36,-10*z); g.lineTo(sx+s*JW*.4,jt+JH*.04); g.stroke(); }   // cables
  vpObject(g,'jumbotron',sx,jt+JH,JW,{alpha:a});   // the painted stadium screen (art/vfx/jumbotron.webp, vfxpaint3) lowers from above
  const sw=JW*.86, shh=JH*.6, sy=jt+JH*.06+shh*.5;   // its screen, inside the frame
  const rw=u>.28&&u<.82, pr=rw?1-rp*vlEase(vlClamp((u-.28)/.45,0,1)):1;
  if(rw){ g.save(); g.beginPath(); g.rect(sx-sw/2,sy-shh/2,sw,shh); g.clip(); g.globalAlpha=a*.22; g.fillStyle='#fff'; for(let i=0;i<6;i++){ g.fillRect(sx-sw/2,sy-shh/2+((i*17+tm*160)%shh),sw,2*z); } g.restore(); g.globalAlpha=a; }   // VHS lines while rewinding
  vlBox(g,sx-sw/2+8*z,sy+shh/2-14*z,sw-16*z,5*z,'#334155','#000',2*z); vlBox(g,sx-sw/2+8*z,sy+shh/2-14*z,(sw-16*z)*pr,5*z,'#f43f5e',null,2*z);   // the scrub bar
  if(rw){ vlChev(g,sx-10*z,sy-shh/2+14*z,4*z,'#fff',true); vlChev(g,sx-2*z,sy-shh/2+14*z,4*z,'#fff',true); } vlText(g,rw?'REWIND':'REPLAY',sx+sw*.3,sy-shh/2+14*z,8*z,'#fde047','#1e1b4b',2*z);
  if(u>.55){ const bu=vlEase(vlClamp((u-.55)/.25,0,1)); for(let k=0;k<4;k++){ const q=(bu+k*.12)%1.2; if(q>1) continue; const bx=vlLerp(sx,x,q), by=vlLerp(sy+shh*.5,y,q); vpDraw(g,'racket-rings',bx,by,(30+q*26)*z,q,{f0:1,f1:4,rot:Math.atan2(y-sy,x-sx),sy:1.4,alpha:a*(1-q)}); }   // the racket beam: painted rings (art/vfx/racket-rings.webp) from the screen to the foe
    g.globalAlpha=a*vlClamp((u-.78)/.1,0,1); vlText(g,'-25% DEF',x,y-H*.62-14*z,10*z,'#fecdd3','#881337'); }
  g.restore(); }

// 36. 6'4" Michael Toddler Sprint & LivNews Chopper: { mode: 'michael_sprint'|'livnews_chopper', tickerText: 'BREAKING NEWS' }
// Draws on the foe, over the whole field. michael_sprint: a tall running man sprints right to left across the field (startle marks over the foes, -25% bar) while a covered dinner tray slides along the floor the other way to the party. livnews_chopper: a news helicopter sweeps across the top with twin searchlights that sweep the floor, and a ticker banner with tickerText scrolls along the bottom.
const VL_NEWS_MS=2600;
function vlNews(g,x,y,u,z,p){ p=vlP(p,{mode:'michael_sprint',tickerText:'BREAKING NEWS'}); const H=vlH(p,z), fy=y+H*.5+8*z, a=vlFade(u,.14), tm=u*VL_NEWS_MS/1000, chop=p.mode==='livnews_chopper', tt=String(p.tickerText||'BREAKING NEWS').slice(0,30); g.save(); g.globalAlpha=a; g.lineWidth=2.2*z; g.lineJoin='round'; g.lineCap='round';
  if(chop){ const hu=vlEase(vlClamp(u/.8,0,1)), hx=VL_W+60*z-(VL_W+160*z)*hu, hy=34*z+Math.sin(tm*4)*3*z, CW=96*z, CH=vpSize('news-chopper',CW).h||CW*.5;
    for(const o of [-1,1]){ const tx=vlLerp(x-120*z,x+100*z,.5+.5*Math.sin(tm*2.2+o*1.2)), ly=hy+CH*.35, d=Math.hypot(hx-tx,ly-fy); vpDraw(g,'spotlight-beams',(hx+tx)/2,(ly+fy)/2,0,.4+.2*Math.sin(tm*9+o),{w:d*1.1,h:d*.42,f0:1,f1:3,rot:Math.atan2(ly-fy,hx-tx),alpha:a*.8}); }   // twin searchlights: painted beams (art/vfx/spotlight-beams.webp) that sweep the floor
    vpObject(g,'news-chopper',hx,hy+CH*.5,CW,{alpha:a});   // the painted news helicopter (art/vfx/news-chopper.webp, vfxpaint3), nose to the left
    const bu=vlClamp((u-.14)/.14,0,1); g.globalAlpha=a*bu; vlBox(g,-10*z,VL_HT-34*z,VL_W+20*z,24*z,'#b91c1c','#450a0a',0); vlBox(g,-10*z,VL_HT-34*z,70*z,24*z,'#fff','#450a0a',0); vlText(g,'LIV',25*z,VL_HT-22*z,11*z,'#b91c1c','#fff',2*z);
    g.save(); g.beginPath(); g.rect(60*z,VL_HT-34*z,VL_W,24*z); g.clip(); const tw=tt.length*8.2*z+60*z; for(let k=0;k<3;k++){ vlText(g,tt,60*z+tw*k+tw*.5-((tm*140*z)%tw),VL_HT-22*z,11*z,'#fff','#450a0a',2*z); } g.restore(); }   // the ticker
  else { const mu=vlSm(vlClamp(u/.7,0,1)), mx=VL_W+50*z-(VL_W+120*z)*mu, ph=tm*13, s=z/1.8; g.save(); g.translate(mx,fy); g.scale(s,s); g.strokeStyle='#1e293b'; g.lineWidth=6; const sw1=Math.sin(ph)*28, sw2=Math.sin(ph+Math.PI)*28; g.beginPath(); g.moveTo(0,-62); g.lineTo(-6+sw1*.7,-30); g.lineTo(-14+sw1,0); g.moveTo(0,-62); g.lineTo(-6+sw2*.7,-30); g.lineTo(-14+sw2,0); g.stroke(); g.strokeStyle='#2563eb'; g.lineWidth=14; g.beginPath(); g.moveTo(0,-70); g.lineTo(-8,-120); g.stroke(); g.strokeStyle='#fcd9b0'; g.lineWidth=5; g.beginPath(); g.moveTo(-6,-112); g.lineTo(-26,-90+Math.sin(ph)*14); g.moveTo(-6,-112); g.lineTo(12,-92+Math.sin(ph+Math.PI)*14); g.stroke(); vlDisc(g,-10,-134,13,'#fcd9b0','#1e293b'); g.fillStyle='#1e293b'; g.beginPath(); g.arc(-10,-140,13,Math.PI,VL_TAU); g.fill(); g.restore();   // a very tall man at a full sprint
    for(let i=0;i<8;i++){ g.globalAlpha=a*.4*(1-mu); g.strokeStyle='#e2e8f0'; g.beginPath(); g.moveTo(mx+30*z+i*8*z,fy-vlRnd(i)*H*1.3); g.lineTo(mx+60*z+i*8*z,fy-vlRnd(i)*H*1.3); g.stroke(); }
    if(mu>.55){ const su=vlClamp((mu-.55)/.45,0,1); g.globalAlpha=a*Math.sin(su*Math.PI); vlText(g,'!',x,y-H*.75-su*8*z,18*z,'#fde047','#7f1d1d'); vlText(g,'-25%',x,y-H*.75-24*z,9*z,'#fecaca','#7f1d1d',2*z); }   // the foes startle
    if(u>.3){ const tu=vlClamp((u-.3)/.55,0,1), tx=vlLerp(x+10*z,VL_W-70*z,vlEase(tu)); g.globalAlpha=a*(1-Math.max(0,(u-.9)/.1)); g.fillStyle='#e5e7eb'; g.strokeStyle='#475569'; g.beginPath(); g.ellipse(tx,fy-8*z,16*z,10*z,0,Math.PI,VL_TAU); g.fill(); g.stroke(); vlBox(g,tx-18*z,fy-8*z,36*z,3*z,'#94a3b8','#475569',1*z); vlDisc(g,tx,fy-19*z,2.4*z,'#cbd5e1'); for(let i=0;i<3;i++){ g.strokeStyle='rgba(226,232,240,.8)'; g.beginPath(); g.moveTo(tx-6*z+i*6*z,fy-22*z); g.quadraticCurveTo(tx-9*z+i*6*z,fy-30*z-Math.sin(tm*6+i)*3*z,tx-6*z+i*6*z,fy-38*z); g.stroke(); } } }   // hot dinner on a tray slides to the party
  g.restore(); }

// 37. Neon Gym Bleachers Pyro & 100% Family Ruckus Crest: { mode: 'gym_pyro'|'ruckus_50_link'|'ruckus_100_crest', composureCap: 4 }
// Draws on the foe, over the whole screen. gym_pyro: neon championship gym bleachers rise at the back with a cheering crowd, neon strips and pyro fountains. ruckus_50_link: a white flash and a glowing link bar between two rings (the Double Team). ruckus_100_crest: a storybook crest, a shield with an open book, a heart and composureCap stars over rays (Full Family Ruckus).
const vlGymMs=p=>p&&p.mode==='ruckus_50_link'?1400:p&&p.mode==='ruckus_100_crest'?2400:2200;
function vlGym(g,x,y,u,z,p){ p=vlP(p,{mode:'gym_pyro',composureCap:4}); const H=vlH(p,z), a=vlFade(u,.2), tot=vlGymMs(p), tm=u*tot/1000, m=p.mode, fr=vlFrom(p,x,y,z), cap=vlClamp(Math.round(+p.composureCap)||4,1,6); g.save(); g.globalAlpha=a; g.lineWidth=2.2*z; g.lineJoin='round';
  if(m==='ruckus_50_link'){ const fl=Math.max(0,1-u*4), lu=vlEase(vlClamp((u-.1)/.25,0,1)); g.globalAlpha=a*fl*.8; g.fillStyle='#fff'; g.fillRect(-60,-60,VL_W+120,VL_HT+120); g.globalAlpha=a; const x1=fr.x, y1=fr.y, x2=Math.max(40*z,x1-130*z), y2=y1-10*z; vlDisc(g,x1,y1,H*.52,'rgba(99,102,241,.2)','#6366f1'); vlDisc(g,x2,y2,H*.52,'rgba(99,102,241,.2)','#6366f1');
    g.strokeStyle='#a5b4fc'; g.lineWidth=8*z; g.beginPath(); g.moveTo(x1,y1); g.lineTo(vlLerp(x1,x2,lu),vlLerp(y1,y2,lu)); g.stroke(); g.strokeStyle='#fff'; g.lineWidth=3*z; g.stroke(); g.fillStyle='#fde047'; vlStar(g,vlLerp(x1,x2,.5*lu),vlLerp(y1,y2,.5*lu),12*z,3*z,4,tm*5); g.fill(); vlText(g,'50%',(x1+x2)/2,y1-H*.7,12*z,'#e0e7ff','#312e81'); }   // the link flash
  else if(m==='ruckus_100_crest'){ const cu=vlBack(vlClamp(u/.3,0,1)), cx=VL_W*.5, cy=VL_HT*.42, s=cu*z/1.8; vlDim(g,.3*a*cu,'#1e1b4b'); g.save(); g.translate(cx,cy); for(let i=0;i<14;i++){ g.rotate(VL_TAU/14); g.globalAlpha=a*.35*cu; g.fillStyle=i%2?'#fde68a':'#fbbf24'; g.beginPath(); g.moveTo(0,0); g.lineTo(-12*s,-150*s); g.lineTo(12*s,-150*s); g.closePath(); g.fill(); } g.restore();   // the rays
    g.save(); g.translate(cx,cy); g.scale(s,s); g.globalAlpha=a; g.lineWidth=4; g.beginPath(); g.moveTo(-50,-60); g.lineTo(50,-60); g.lineTo(50,10); g.quadraticCurveTo(50,52,0,72); g.quadraticCurveTo(-50,52,-50,10); g.closePath(); g.fillStyle='#4338ca'; g.strokeStyle='#fbbf24'; g.fill(); g.stroke();
    g.fillStyle='#fefce8'; g.strokeStyle='#92400e'; g.lineWidth=2.4; g.beginPath(); g.moveTo(0,-20); g.quadraticCurveTo(-18,-30,-34,-22); g.lineTo(-34,16); g.quadraticCurveTo(-18,8,0,18); g.quadraticCurveTo(18,8,34,16); g.lineTo(34,-22); g.quadraticCurveTo(18,-30,0,-20); g.closePath(); g.fill(); g.stroke(); g.beginPath(); g.moveTo(0,-20); g.lineTo(0,18); g.stroke();   // the open storybook
    g.fillStyle='#ef4444'; g.strokeStyle='#7f1d1d'; g.beginPath(); g.moveTo(0,-4); g.bezierCurveTo(-14,-18,-26,-2,0,14); g.bezierCurveTo(26,-2,14,-18,0,-4); g.closePath(); g.fill(); g.stroke();   // a heart
    for(let i=0;i<cap;i++){ const o=i-(cap-1)/2; g.fillStyle='#fde047'; g.strokeStyle='#92400e'; g.lineWidth=2; vlStar(g,o*21,-86+Math.abs(o)*5,10,4.2,5,0); g.fill(); g.stroke(); } g.restore();   // composureCap stars
    vlText(g,'FAMILY RUCKUS',cx,cy+90*s,17*z/1.8,'#fef3c7','#312e81'); }
  else { const ru=vlEase(vlClamp(u/.3,0,1)), by=VL_HT*.58; vpObject(g,'gym-bleachers',VL_W*.5,by+20*z+(1-ru)*60*z,VL_W*.8,{alpha:a*ru});   // the painted neon gym bleachers with the crest (art/vfx/gym-bleachers.webp, vfxpaint3) rise at the back
    if(u>.22){ for(const fx of [VL_W*.16,VL_W*.84]) vpDraw(g,'gym-pyro',fx,by-40*z,190*z,vlClamp((u-.22)/.6,0,1),{alpha:a}); }   // pyro: painted firework bursts either side (art/vfx/gym-pyro.webp)
  }
  g.restore(); }

Object.assign(P1_VFX,{setpiece_black_porsche_suv:vlPorsche,setpiece_delta_one_pod_doors:vlPod,setpiece_giant_sky_controller:vlSkyPad,setpiece_3tier_sparkler_cake:vlCake,setpiece_diamond_gold_dumpling:vlDumpling,
  setpiece_giant_easel_portrait:vlEasel,setpiece_broadway_spotlights:vlSpot,setpiece_sofa_cushion_fort:vlFort,setpiece_blanket_kingdom_castle:vlCastle,setpiece_mega_whoopee_cushion:vlWhoopee,
  setpiece_8seat_sunday_table:vlTable,setpiece_rising_full_moon:vlMoon,setpiece_50yr_dust_tsunami:vlTsunami,setpiece_rikers_iron_gates:vlGates,setpiece_cattail_pier_leviathan:vlPier,
  setpiece_sentient_ghost_pepper:vlPepper,setpiece_leaning_grand_amphora:vlAmphora,setpiece_waymo_and_la_metro:vlTransit,setpiece_eighth_dining_chair:vlChair,setpiece_stadium_jumbotron:vlJumbo,
  setpiece_michael_sprint_and_chopper:vlNews,setpiece_gym_bleachers_and_ruckus_crest:vlGym});
Object.assign(P1_VFX_MS,{setpiece_black_porsche_suv:vlPorscheMs,setpiece_delta_one_pod_doors:VL_POD_MS,setpiece_giant_sky_controller:VL_PAD_MS,setpiece_3tier_sparkler_cake:VL_CAKE_MS,setpiece_diamond_gold_dumpling:VL_DUMP_MS,
  setpiece_giant_easel_portrait:VL_EASEL_MS,setpiece_broadway_spotlights:VL_SPOT_MS,setpiece_sofa_cushion_fort:VL_FORT_MS,setpiece_blanket_kingdom_castle:VL_CASTLE_MS,setpiece_mega_whoopee_cushion:VL_WHOOPEE_MS,
  setpiece_8seat_sunday_table:VL_TABLE_MS,setpiece_rising_full_moon:vlMoonMs,setpiece_50yr_dust_tsunami:vlTideMs,setpiece_rikers_iron_gates:VL_GATES_MS,setpiece_cattail_pier_leviathan:VL_PIER_MS,
  setpiece_sentient_ghost_pepper:VL_PEPPER_MS,setpiece_leaning_grand_amphora:VL_AMPH_MS,setpiece_waymo_and_la_metro:vlTransitMs,setpiece_eighth_dining_chair:VL_CHAIR_MS,setpiece_stadium_jumbotron:VL_JUMBO_MS,
  setpiece_michael_sprint_and_chopper:VL_NEWS_MS,setpiece_gym_bleachers_and_ruckus_crest:vlGymMs});
// The set-pieces that draw on the member playing the clip, not on the foe.
for(const id of ['setpiece_delta_one_pod_doors','setpiece_giant_sky_controller','setpiece_3tier_sparkler_cake','setpiece_diamond_gold_dumpling','setpiece_giant_easel_portrait','setpiece_broadway_spotlights','setpiece_sofa_cushion_fort','setpiece_blanket_kingdom_castle','setpiece_8seat_sunday_table','setpiece_rising_full_moon','setpiece_rikers_iron_gates','setpiece_sentient_ghost_pepper','setpiece_eighth_dining_chair']) P1_VFX_SELF[id]=true;

// vfxfight1 (2026-11-26): each effect's layer, the library's own `layer` field (art-factory/aot-stage2c-vfx-library-v11.json). A real Battle 3 fight draws an effect at its layer's point in the draw order
// (engine/b3-vfx.js: ground_decal and behind_units under the units, unit_overlay over them, foreground_sweep over the field, screen_lighting last).
// tools/movebench/timing_test.py checks this table against the library file, so a layer changed there and not here fails the test.
for(const id of ['vfx_core_clobber_impact','vfx_core_detonation_pops','vfx_core_composure_break','vfx_core_heal_cleanse','vfx_core_shield_ward','vfx_core_timeline_chevrons','vfx_core_status_debuff_badges','setpiece_delta_one_pod_doors','setpiece_sofa_cushion_fort','setpiece_rikers_iron_gates','setpiece_leaning_grand_amphora']) P1_VFX_LAYER[id]='unit_overlay';
for(const id of ['vfx_core_sizzle_wave','vfx_core_drench_splash','vfx_core_razzle_beam_arc','vfx_core_racket_rings','proj_arc_single','proj_boomerang_return','proj_ally_handoff_party','setpiece_black_porsche_suv','setpiece_diamond_gold_dumpling','setpiece_50yr_dust_tsunami','setpiece_cattail_pier_leviathan','setpiece_sentient_ghost_pepper','setpiece_waymo_and_la_metro','setpiece_michael_sprint_and_chopper']) P1_VFX_LAYER[id]='foreground_sweep';
for(const id of ['proj_ground_hazard_mat','setpiece_giant_sky_controller','setpiece_mega_whoopee_cushion']) P1_VFX_LAYER[id]='ground_decal';
for(const id of ['setpiece_3tier_sparkler_cake','setpiece_giant_easel_portrait','setpiece_blanket_kingdom_castle','setpiece_8seat_sunday_table','setpiece_eighth_dining_chair']) P1_VFX_LAYER[id]='behind_units';
for(const id of ['setpiece_broadway_spotlights','setpiece_rising_full_moon','setpiece_stadium_jumbotron','setpiece_gym_bleachers_and_ruckus_crest']) P1_VFX_LAYER[id]='screen_lighting';

// movebench4: each effect's default `on` (where it lands when a move's spec says `auto`), kept with the effect that has it. The unit-sized effects land once on each target the move names, the heal and the shield on each
// ally it names; every other effect lands once on the move's target (or, in P1_VFX_SELF, on the member playing the move).
for(const id of ['vfx_core_clobber_impact','vfx_core_detonation_pops','vfx_core_composure_break','vfx_core_timeline_chevrons','vfx_core_status_debuff_badges']) P1_VFX_ON[id]='each_target';
for(const id of ['vfx_core_heal_cleanse','vfx_core_shield_ward']) P1_VFX_ON[id]='each_ally';
