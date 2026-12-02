'use strict';
// engine/b3-hug.js (lambyhug1, Tom's work order of 2026-12-01): the show of Rose's Lamby Group Hug, a 6.8 s three-act finisher.
// Every prop and effect is a PICTURE from the Art Library (stage objects rose/lambylunge, rose/backuplunge, rose/fleeceburst, rose/quiltbadge and the cut-in bust
// rose/proud, baked to art/stage/): nothing here draws confetti, hearts, glows or a white flash in code. The only shapes drawn in code are the cut-in ribbon Tom
// asked for (warm dark-parchment band with a gold trim) and the dark-ink contact shadow under each Lamby. A picture that is not baked yet shows as the pink
// NOT FINAL box in the Battle Lab and the Workbench, like every stage object. Rose's videos and voice line are played as they are, at 1.0x.
// The move file (data/moves/move-kingdom-of-ten-thousand-blankets.json) calls it through stage steps {do:'hug', beat} that engine/b3-stage.js hands over (b3gDo):
//   cutin    {asset, text, who, dur}   the diagonal portrait ribbon slides across (Rose's bust on the left, her name and the move's name on the right)
//   widen    {}                        the solo dim lets the family back into the light, and the allies do the cozy squeeze (scale .93 x 1.05 over 140 ms, elastic settle)
//   care     {each}                    the held heal, cleanse and shield beats land one family member at a time (`each` s apart, Rose first): a quilt-heart badge
//                                      pops beside each and floats up, and one storybook pill per member says what they got (each pill at its own slot offset)
//   lambs    {}                        Lamby (left flank, facing right) and Backup Lamby (right flank, facing left) hop onto the ground beside the monsters, at
//                                      about 1.15 times the tallest monster, with an ink contact shadow and warm fleece wisps at their feet
//   callout  {text, ms}                one storybook pill high above the monsters' lane
//   brace    {}                        coyote time: both Lambies spring to the peak of their lunge and hang dead still; the monsters gulp (scaleX .96, scaleY 1.04 at their feet)
//   smash    {stop}                    both Lambies slam inward on the monsters; the fleece burst pops behind and around them; a hit stop of `stop` frames (24 a second);
//                                      the monsters squeeze then pancake at their feet; a 12 px side to side shake; the resting family leans away (skewX -3deg)
//   exit     {dur}                     both Lambies arc up and out off the screen and fade
// The damage itself is the move's hit (timing.hits) and is shown by the stage player (staggered by timing.stagger, the damage burst at timing.pop size).
const B3HG={on:false,src:null,cut:null,lambs:null,burst:null,puffs:[],badges:[],mtf:{},noSpark:false};
const B3HG_PIC={lamby:'rose/lambylunge',backup:'rose/backuplunge',burst:'rose/fleeceburst',badge:'rose/quiltbadge'};
const B3HG_FLIP={lamby:false,backup:false};   // set true if a picture comes back facing the other way (Lamby must face right, Backup Lamby left)
const B3HG_INK='rgba(43,33,26,.38)';
function b3hgReset() { Object.assign(B3HG,{on:false,src:null,cut:null,lambs:null,burst:null,puffs:[],badges:[],mtf:{},noSpark:false}); if(typeof BF!=='undefined') BF.big=1; }
const b3hgEase=q=>{ q=Math.max(0,Math.min(1,q)); return q*q*(3-2*q); };
const b3hgOut=q=>{ q=Math.max(0,Math.min(1,q)); return 1-(1-q)*(1-q); };
const b3hgIn=q=>{ q=Math.max(0,Math.min(1,q)); return q*q; };
const b3hgClamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function b3hgAspect(key,dflt) { const A=B3G.A[key]; return A&&A.D&&A.D.w&&A.D.h?A.D.w/A.D.h:dflt; }   // width over height
// one picture, its feet (bottom middle) at x,y, h tall; o: sx, sy (about the feet), alpha, flip
function b3hgPicFeet(key,x,y,h,o) {
  o=o||{}; const w=h*b3hgAspect(key,.85),al=o.alpha==null?1:o.alpha; if(al<=.002) return;
  gfx.save(); gfx.translate(x,y); gfx.scale(o.sx||1,o.sy||1);
  if(!b3gDraw1(key,0,-h/2,{w,h},0,{alpha:al,flip:!!o.flip})&&b3gPink()&&!B3G.A[key]) b3gDrawPink({name:key.split('/')[1],size:{w,h}},0,-h/2,0,1,al);
  gfx.restore();
}
// one picture, its middle at x,y, w wide
function b3hgPicMid(key,x,y,w,o) {
  o=o||{}; const h=w/b3hgAspect(key,1),al=o.alpha==null?1:o.alpha; if(al<=.002) return;
  if(!b3gDraw1(key,x,y,{w,h},0,{alpha:al,rot:o.rot||0})&&b3gPink()&&!B3G.A[key]) b3gDrawPink({name:key.split('/')[1],size:{w,h}},x,y,o.rot||0,1,al);
}
const b3hgFamily=src=>{ try { return B3.F.party.filter(u=>B3.view.u[u.key]&&!B3.view.u[u.key].ko).sort((a,b)=>(a.key===src?-1:b.key===src?1:a.slot-b.slot)).map(u=>u.key); } catch(e) { return []; } };
const b3hgFoes=()=>{ try { return B3.F.foes.filter(f=>B3P.foe[f.key]&&B3.view.u[f.key]&&!B3.view.u[f.key].ko).map(f=>f.key); } catch(e) { return []; } };

// ---------- the transforms the stage asks of family members and monsters ----------
// b3DrawMember (engine/b3-play.js) asks this once a frame for each family member: null, or {sx, sy, k} about the feet (k = tan of the skew).
function b3hgMemberTf(key,t) {
  const L=B3HG.mtf[key]; if(!L||!L.length) return null; let sx=1,sy=1,k=0;
  for(const m of L) { const e=t-m.t0; if(e<0) continue;
    if(m.kind==='squeeze') { let a; if(e<.14) a=b3hgEase(e/.14); else { const q=(e-.14)/.55; a=q>=1?0:(1-q)*(1-q)*Math.cos(q*7.5); } sx*=1+(.93-1)*a; sy*=1+(1.05-1)*a; }
    else if(m.kind==='lean') { const a=e<.09?b3hgOut(e/.09):1-b3hgEase((e-.09)/.5); k+=Math.tan(-3*Math.PI/180)*Math.max(0,a); } }
  B3HG.mtf[key]=L.filter(m=>t-m.t0<1.2);
  return sx===1&&sy===1&&!k?null:{sx,sy,k};
}
// A monster's shape over time as keys [t, sx, sy] (t from the start, eased between keys); engine/b3-stage.js b3gFoeOffset reads it, anchored at the feet.
function b3hgFoeKeys(key,keys,now) { const A=B3P.fa[key]; if(!A) return; A.stage={t0:now,dur:keys[keys.length-1][0]+.001,kind:'keys',keys}; }
function b3hgKeysAt(keys,e) {
  if(e<=keys[0][0]) return {sx:keys[0][1],sy:keys[0][2],dy:keys[0][3]||0};   // whoopee1: an optional 4th value is a lift in px (negative is up)
  for(let i=1;i<keys.length;i++) if(e<=keys[i][0]) { const a=keys[i-1],b=keys[i],q=b3hgEase((e-a[0])/Math.max(.001,b[0]-a[0])); return {sx:a[1]+(b[1]-a[1])*q,sy:a[2]+(b[2]-a[2])*q,dy:(a[3]||0)+((b[3]||0)-(a[3]||0))*q}; }
  const z=keys[keys.length-1]; return {sx:z[1],sy:z[2],dy:z[3]||0};
}
// While the hug's hit shows, the monster gets no code-drawn burst, shake or white flash: the squash and the fleece burst are the hit (engine/b3-play.js b3Show).
function b3hgNoSpark() { return !!(B3HG.on&&B3HG.noSpark); }

// ---------- where the two Lambies stand ----------
function b3hgGeo() {
  const ks=b3hgFoes(); if(!ks.length) return null;
  let L=1e9,Rr=-1e9,H=0,gy=0;
  for(const k of ks) { const b=b3FoeBox(k); L=Math.min(L,b.x-b.w/2); Rr=Math.max(Rr,b.x+b.w/2); H=Math.max(H,b.h); gy=Math.max(gy,b.y); }
  const bl=gy,br=gy;   // both stand on the front ground line (the front-most monster's feet): dry land, never the water behind a back-row monster
  const h=b3hgClamp(H*1.15,70,194),wl=h*b3hgAspect(B3HG_PIC.lamby,.85),wr=h*b3hgAspect(B3HG_PIC.backup,.85);
  let px=576; try { for(const u of B3.F.party) px=Math.min(px,b3PartyHome0(u).cx); } catch(e) {}
  const lx=b3hgClamp(L-wl*.42,wl/2+2,576-wl/2),rx=b3hgClamp(Rr+wr*.42,wr/2+2,Math.max(wr/2+2,px-wr*.55));
  return {h,wl,wr,lx,rx,ly:Math.min(318,bl+2),ry:Math.min(318,br+2),pl:Math.min(lx+wl*.55,L-wl*.2),pr:Math.max(rx-wr*.55,Rr+wr*.2),cx:(L+Rr)/2,mid:Math.min(bl,br)-H*.5,span:Rr-L,H,keys:ks};
}

// ---------- the steps (engine/b3-stage.js b3gDo hands these over) ----------
function b3hgDo(a,ctx,now) {
  if(a.do!=='hug') return false;
  const src=ctx.src; B3HG.on=true; B3HG.src=src;
  switch(a.beat) {
    case 'cutin': b3Sfx('banner'); B3HG.cut={t0:now,dur:a.dur||.65,asset:a.asset||'rose/proud',text:a.text||'',who:a.who||''}; break;
    case 'widen': {
      if(B3G.dim) B3G.dim.solo=null;   // the allies come back into the warm light (the battlefield stays dark)
      for(const k of b3hgFamily(src)) if(k!==src) (B3HG.mtf[k]=B3HG.mtf[k]||[]).push({kind:'squeeze',t0:now});
      break; }
    case 'care': {
      const each=a.each!=null?a.each:.25,fam=b3hgFamily(src),held=B3G.held.splice(0);
      fam.forEach((k,i)=>b3After(i*each,()=>b3hgCare(k,i,held.filter(b=>b.tgt===k))));
      const rest=held.filter(b=>!fam.includes(b.tgt)); if(rest.length) b3After(fam.length*each,()=>{ for(const b of rest) b3Show(b); });
      break; }
    case 'lambs': { const G=b3hgGeo(); if(!G) break; B3HG.lambs=Object.assign(G,{t0:now,brace:null,smash:null,exit:null}); b3After(.35,()=>b3Sfx('thud')); break; }
    case 'callout': b3hgCallout(a.text||'Group Hug!',a.ms||800); break;
    case 'brace': { const Lb=B3HG.lambs; if(Lb) Lb.brace=now; b3Sfx('whoosh');
      for(const k of b3hgFoes()) b3hgFoeKeys(k,[[0,1,1],[.12,.96,1.04],[.4,.96,1.04]],now); break; }
    case 'smash': {
      const Lb=B3HG.lambs,stop=(a.stop!=null?a.stop:2.8)/24; B3HG.noSpark=true; if(typeof BF!=='undefined') BF.big=a.pop||1.5;
      if(Lb) { Lb.smash=now; Lb.stop=stop;
        B3HG.burst={t0:now,x:Lb.cx,y:Lb.mid,w:b3hgClamp(Math.max(Lb.span*1.35,Lb.H*1.4),120,430)};
        B3HG.puffs=[{t0:now,x:Lb.pl+Lb.wl*.3,y:Lb.ly-Lb.h*.45,w:Lb.h*.55},{t0:now+.03,x:Lb.pr-Lb.wr*.3,y:Lb.ry-Lb.h*.45,w:Lb.h*.55}]; }
      b3Sfx('thud');
      try { if(ctx.head&&typeof b3vHold==='function') b3vHold(Object.assign({},ctx.head,{tgts:b3hgFoes()}),now,{hitStop:a.stop!=null?a.stop:2.8}); } catch(e) {}
      for(const k of b3hgFoes()) b3hgFoeKeys(k,[[0,.68,1.28],[stop,.68,1.28],[stop+.17,1.30,.66],[stop+.42,.95,1.05],[stop+.66,1,1]],now);
      B3G.shake={t0:now,dur:.28,amp:12,axis:'x',wave:true};
      for(const k of b3hgFamily(src)) if(k!==src) (B3HG.mtf[k]=B3HG.mtf[k]||[]).push({kind:'lean',t0:now});
      if(B3G.guest) B3G.hops.push({key:'guest',t0:now,dur:.3,px:5});   // a guest standing on the field gets the small delighted hop (5 px), nothing more
      break; }
    case 'exit': { const Lb=B3HG.lambs; if(Lb) Lb.exit={t0:now,dur:a.dur||.28}; b3Sfx('whoosh'); break; }
  }
  return true;
}
// One family member's share of the hug: their held beats land (heal and shield quietly, anything else as usual), the badge pops, and one pill says it.
function b3hgCare(key,i,beats) {
  if(!B3.active) return;
  let heal=0,shield=0;
  for(const b of beats) { const vu=B3.view.u[b.tgt]; if(!vu) continue;
    if(b.t==='heal') { vu.hp=b.hp; heal+=b.n||0; } else if(b.t==='shield') { vu.sh=b.sh; shield+=b.n||0; } else b3Show(b); }
  const s=b3Spot(key),H=s.base-s.top;
  B3HG.badges.push({key,t0:B3P.t,x:s.x-H*.36,y:s.top+H*.34,w:b3hgClamp(H*.28,16,30)});
  b3Sfx('heal');
  const parts=[]; if(heal>0) parts.push('+'+heal+' HP'); if(shield>0) parts.push('Shield +'+shield);
  if(parts.length) b3hgPill(key,parts.join(' · '),i);
  try { if(typeof b3RenderCards==='function') b3RenderCards(); } catch(e) {}
}
// A storybook pill over a family member, at its own slot offset so two never sit on each other.
// Each member's pill has a row of its own (22 px apart, under one common line above the family's heads) and sits on the side of its member that faces the field.
function b3hgPill(key,text,i) {
  try { const u=coUnit(key); if(!u) return; let top=1e9; for(const k of b3hgFamily(B3HG.src)) { const v=coUnit(k); if(v) top=Math.min(top,v.top); }
    const y=Math.max(B3SB.g.y0+B3SB.g.TB+20,top-12)+i*22,e=coNode('pill buff hugpill','<i></i><b>'+btEsc(text)+'</b>',0,y,1150); if(!e) return;
    e.style.left=coClampX(u.cx-e.offsetWidth/2+14,e.offsetWidth/2)+'px'; } catch(e) {}
}
// The one callout high above the monsters' lane.
function b3hgCallout(text,ms) {
  try { const Lb=B3HG.lambs,g=B3SB.g,c=B3SB.cv; if(!g||!c) return; const x=Lb?Lb.cx:200,p=typeof coCam==='function'?coCam(x,40):{x,y:40};
    const e=coNode('pill info hugcall','<b>'+btEsc(text)+'</b>',0,g.y0+g.TB+34,ms); if(!e) return; e.style.left=coClampX((c.left+p.x*c.k)/g.z,e.offsetWidth/2)+'px'; } catch(e) {}
}
// The move is over (engine/b3-stage.js b3gPlay's end): nothing of the hug stays on the field.
function b3hgEnd() { b3hgReset(); }

// ---------- drawing ----------
// Behind the monsters: the fleece burst of the smash and the warm wisps at the Lambies' feet.
function b3hgDrawBack(t) {
  if(!B3HG.on) return;
  const Lb=B3HG.lambs;
  if(Lb&&!Lb.smash&&t-Lb.t0>.35) { const e=t-Lb.t0-.35,end=Lb.brace!=null?Math.max(0,1-(t-Lb.brace)/.2):1,al=.5*Math.min(1,e/.25)*end;
    if(al>.01) for(const s of [[Lb.lx,Lb.ly,Lb.wl],[Lb.rx,Lb.ry,Lb.wr]]) { const w=s[2]*(.7+.05*Math.sin(t*7+s[0]));   // flattened onto the ground: warm wisps round the feet, not a ring standing up
      gfx.save(); gfx.translate(s[0],s[1]-2); gfx.scale(1,.32); b3hgPicMid(B3HG_PIC.burst,0,0,w,{alpha:al*.8}); gfx.restore(); } }
  const B=B3HG.burst; if(B) { const e=t-B.t0; if(e>1.05) B3HG.burst=null; else if(e>=0) {
    const k=e<.2?.35+.65*b3hgOut(e/.2):1+.12*b3hgOut((e-.2)/.8),al=e<.55?1:Math.max(0,1-(e-.55)/.5);
    b3hgPicMid(B3HG_PIC.burst,B.x,B.y,B.w*k,{alpha:al}); } }
}
// In front of everyone: the Lambies, the small puffs at the squeeze, the badges, and the cut-in ribbon on top.
function b3hgDrawFront(t) {
  if(!B3HG.on) return;
  const Lb=B3HG.lambs;
  if(Lb) b3hgDrawLambs(Lb,t);
  B3HG.puffs=B3HG.puffs.filter(p=>t-p.t0<.55);
  for(const p of B3HG.puffs) { const e=t-p.t0; if(e<0) continue; b3hgPicMid(B3HG_PIC.burst,p.x,p.y-e*14,p.w*(.5+.6*b3hgOut(e/.3)),{alpha:e<.3?1:Math.max(0,1-(e-.3)/.25)}); }
  B3HG.badges=B3HG.badges.filter(b=>t-b.t0<1);
  for(const b of B3HG.badges) { const e=t-b.t0; if(e<0) continue; const k=e<.14?.4+.6*b3hgOut(e/.14):1,al=e<.1?e/.1:e>.75?Math.max(0,(1-e)/.25):1;
    b3hgPicMid(B3HG_PIC.badge,b.x,b.y-18*b3hgOut(e/1),b.w*k,{alpha:al}); }
  if(B3HG.cut) b3hgDrawCut(B3HG.cut,t);
}
function b3hgDrawLambs(Lb,t) {
  const e=t-Lb.t0; if(e<0) return;
  const side=(which)=>{
    const L=which==='lamby',x0=L?Lb.lx:Lb.rx,y0=L?Lb.ly:Lb.ry,w=L?Lb.wl:Lb.wr,dir=L?1:-1,pin=L?Lb.pl:Lb.pr,key=L?B3HG_PIC.lamby:B3HG_PIC.backup;
    let x=x0,y=y0,lift=0,sx=1,sy=1,al=1,shadow=1;
    // the hop in: an arc from outside the flank onto the ground, a little squash on landing
    if(e<.35) { const q=e/.35; x=x0-dir*70*(1-b3hgOut(q)); lift=Math.sin(Math.PI*q)*Lb.h*.55+(1-q)*Lb.h*.5; al=Math.min(1,q*3); shadow=q; }
    else if(e<.47) { const q=(e-.35)/.12; sy=1-.1*Math.sin(Math.PI*q); sx=1+.06*Math.sin(Math.PI*q); }
    else if(Lb.brace==null||t<Lb.brace) { lift=Math.abs(Math.sin((t-Lb.t0)*4.2+(L?0:1.1)))*2; }   // a small ready bob while they wait
    // coyote time: a quick spring to the top of the lunge, then dead still until the smash
    if(Lb.brace!=null&&t>=Lb.brace&&(Lb.smash==null||t<Lb.smash)) { const q=Math.min(1,(t-Lb.brace)/.09),pk=b3hgOut(q); lift=Lb.h*.24*pk; x=x0+dir*w*.12*pk; sx=1+.05*pk; sy=1+.04*pk; shadow=1-.45*pk; }
    // the smash: slam in to the pincer spot, held through the hit stop, then pressing in until they leave
    if(Lb.smash!=null&&t>=Lb.smash) { const tt=Math.min(t,Math.max(Lb.smash,t-0)),es=tt-Lb.smash,stop=Lb.stop||.117,xs=x0+dir*w*.12,q=Math.min(1,es/.07);
      if(es<.07) { x=xs+(pin-xs)*b3hgIn(q); lift=Lb.h*.24*(1-b3hgIn(q)); sx=1.05; sy=1.04; shadow=.55+.45*q; }
      else if(es<.07+stop) { x=pin; sx=.9; sy=1.08; }
      else { const p=Math.min(1,(es-.07-stop)/.3); x=pin+(dir*-4)*Math.sin(es*16)*(1-p); sx=.9+.05*b3hgEase(p); sy=1.08-.04*b3hgEase(p); }
      if(Lb.exit&&t>=Lb.exit.t0) { const q=Math.min(1,(t-Lb.exit.t0)/Lb.exit.dur); x=pin-dir*150*b3hgOut(q); lift=Math.sin(Math.PI*q*.5)*Lb.h*1.6; al=1-q; shadow=1-q; sx=1; sy=1; } }
    if(al<=.01) return;
    gfx.save(); gfx.globalAlpha=Math.max(0,Math.min(1,shadow))*al; ellipse(x,y-1,w*.34,Math.max(3,Lb.h*.035),B3HG_INK); gfx.restore();
    b3hgPicFeet(key,x,y-lift,Lb.h,{sx,sy,alpha:al,flip:B3HG_FLIP[which]});
  };
  side('lamby'); side('backup');
}
// The cut-in: a slanted warm dark-parchment band (never flat black) with a crisp gold trim slides in from the left; Rose's bust sits inside it on the left and her name and the move's
// name on the right, with room to spare on the right so nothing is cut off.
function b3hgDrawCut(c,t) {
  const e=t-c.t0; if(e<0) return; if(e>c.dur+.02) { B3HG.cut=null; return; }
  const inq=b3hgOut(Math.min(1,e/.18)),outq=c.dur-e<.15?Math.max(0,(c.dur-e)/.15):1,al=Math.min(1,inq*1.5)*outq,sk=22,y0=104,y1=220;
  gfx.save(); gfx.globalAlpha=al; gfx.translate((1-inq)*-620,0);
  gfx.beginPath(); gfx.moveTo(-10,y0+sk); gfx.lineTo(586,y0-sk); gfx.lineTo(586,y1-sk); gfx.lineTo(-10,y1+sk); gfx.closePath();
  gfx.fillStyle='#2B211A'; gfx.fill();
  gfx.save(); gfx.clip();
  const A=B3G.A[c.asset],bw=118,bh=A&&A.D&&A.D.w?bw*A.D.h/A.D.w:bw*1.2,bx=126,by=y0+sk*.4+bh*.5-6;
  if(!b3gDraw1(c.asset,bx,by,{w:bw,h:bh},0,{alpha:al})&&b3gPink()&&!A) b3gDrawPink({name:'Rose',size:{w:bw,h:bh}},bx,by,0,1,al);
  gfx.restore();
  gfx.strokeStyle='#E8C35A'; gfx.lineWidth=3; gfx.beginPath(); gfx.moveTo(-10,y0+sk); gfx.lineTo(586,y0-sk); gfx.moveTo(-10,y1+sk); gfx.lineTo(586,y1-sk); gfx.stroke();
  gfx.strokeStyle='rgba(232,195,90,.45)'; gfx.lineWidth=1; gfx.beginPath(); gfx.moveTo(-10,y0+sk+5); gfx.lineTo(586,y0-sk+5); gfx.moveTo(-10,y1+sk-5); gfx.lineTo(586,y1-sk-5); gfx.stroke();
  // the words, fitted between the bust and a generous right margin
  const x0=212,x1=576-46,cx=(x0+x1)/2,room=x1-x0;
  gfx.save(); gfx.translate(cx-(1-inq)*24,150); gfx.rotate(-.075); gfx.textAlign='center'; gfx.textBaseline='middle'; gfx.lineJoin='round';
  let fs=32; gfx.font='italic 900 '+fs+'px Fraunces, Georgia, serif'; const tw=gfx.measureText(c.text).width; if(tw>room) { fs=Math.max(16,Math.floor(fs*room/tw)); gfx.font='italic 900 '+fs+'px Fraunces, Georgia, serif'; }
  gfx.strokeStyle='#1A120C'; gfx.lineWidth=6; gfx.strokeText(c.text,0,6); gfx.fillStyle='#FFF1CB'; gfx.fillText(c.text,0,6);
  if(c.who) { gfx.font='800 13px Fraunces, Georgia, serif'; gfx.fillStyle='#E8C35A'; gfx.fillText(c.who.toUpperCase(),0,-fs*.62-2); }
  gfx.restore();
  gfx.restore();
}
window.addEventListener('DOMContentLoaded',()=>{ if(window.__LE) Object.assign(window.__LE,{B3HG,b3hgGeo}); });
