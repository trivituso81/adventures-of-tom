'use strict';
// engine/vfx-paint.js (vfxpaint2, 2026-11-29): draws the painted battle-effect pictures (Art Library group Battle effects, baked by tools/sprite-bake/bake_vfx_paint.py into art/vfx/, listed in data/vfx-paint.js).
// Tom (2026-11-28): "why do the sfx on moves look so bad". The library effects in engine/vfx-library.js used to draw flat shapes in code; the ones converted now draw these pictures, and the code only keeps timing, placement and size.
// A sheet is 8 frames (4 columns by 2 rows of square cells) of light on transparency. vpDraw picks the frame from u (0..1 through the effect, cross-fading the two nearest frames) and draws it centred on (cx,cy), side px wide.
// An object (the car) is one picture, drawn with vpObject. Nothing is drawn until the picture has loaded (a cue asks for its pictures when it is armed, vpPreload); a missing picture draws nothing and never throws.
// Blend: `add` pictures glow (drawn with lighter), `normal` ones (water, solid objects) are drawn as they are. A tint (a hex colour) is made once per picture and colour (the picture's own light keeps its shape, the hue changes).
const VP_IMG={}, VP_TINT={};
function vpLoad(id){ const D=typeof VFXPAINT_DATA!=='undefined'&&VFXPAINT_DATA[id]; if(!D) return null; let r=VP_IMG[id];
  if(!r){ r=VP_IMG[id]={img:new Image(),ready:false,fail:false,tints:[]};
    // polishloop6b: the sheet is decoded (and its tinted copies made) before it counts as ready, so the first frame that draws it never stalls the page (a first burst showed 0.1 to 0.25 s late in a real fight)
    r.img.onload=()=>{ const done=()=>{ r.ready=true; for(const hex of r.tints) try { vpTinted(id,hex); } catch(e) {} }; if(r.img.decode) r.img.decode().then(done,done); else done(); };
    r.img.onerror=()=>{ r.fail=true; }; r.img.src=D.src+'?v='+VFXPAINT_V; }
  return r.ready?r.img:null; }
// ids: the effects a move will draw; tints: [{id, hex}], the tinted copies it will draw, made as soon as the sheet is ready instead of on the frame of the burst
function vpPreload(ids,tints){ for(const id of ids||[]) vpLoad(id); for(const t of tints||[]) { if(!t||!t.hex||!vpLoad(t.id)&&!VP_IMG[t.id]) continue; const r=VP_IMG[t.id]; if(!r.tints.includes(t.hex)) r.tints.push(t.hex); if(r.ready) try { vpTinted(t.id,t.hex); } catch(e) {} } }
// which painted pictures each library effect needs (so a cue loads them when it is armed). vfxpaint3: every library effect but the three projectile engines and Michael's sprint has one.
const VP_NEEDS={vfx_core_clobber_impact:['clobber-impact'],vfx_core_sizzle_wave:['sizzle-wave','clobber-impact'],vfx_core_drench_splash:['drench-splash'],vfx_core_razzle_beam_arc:['razzle-arc'],vfx_core_racket_rings:['racket-rings'],
  vfx_core_detonation_pops:['detonation-pops'],vfx_core_composure_break:['composure-break'],vfx_core_heal_cleanse:['heal-cleanse'],vfx_core_shield_ward:['shield-ward'],vfx_core_timeline_chevrons:['timeline-chevrons','status-badges'],
  vfx_core_status_debuff_badges:['status-badges'],proj_ground_hazard_mat:['hazard-mat'],
  setpiece_black_porsche_suv:['porsche-car','porsche-light'],setpiece_delta_one_pod_doors:['pod-doors'],setpiece_giant_sky_controller:['sky-controller'],setpiece_3tier_sparkler_cake:['cake-cart'],
  setpiece_diamond_gold_dumpling:['dumpling'],setpiece_giant_easel_portrait:['easel'],setpiece_broadway_spotlights:['spotlight-rig','spotlight-beams','status-badges'],setpiece_sofa_cushion_fort:['cushion-fort'],
  setpiece_blanket_kingdom_castle:['blanket-castle','sizzle-wave'],setpiece_mega_whoopee_cushion:['whoopee-cushion','racket-rings'],setpiece_8seat_sunday_table:['dinner-table'],
  setpiece_rising_full_moon:['full-moon','moon-glow','spotlight-beams','sizzle-wave'],setpiece_50yr_dust_tsunami:['tsunami-water'],setpiece_rikers_iron_gates:['iron-gates','clobber-impact','porsche-light'],
  setpiece_cattail_pier_leviathan:['pier-leviathan','drench-splash'],setpiece_sentient_ghost_pepper:['ghost-pepper','pepper-flame'],setpiece_leaning_grand_amphora:['amphora','clobber-impact'],
  setpiece_waymo_and_la_metro:['driverless-suv','metro-train'],setpiece_eighth_dining_chair:['dining-chair'],setpiece_stadium_jumbotron:['jumbotron','racket-rings'],
  setpiece_michael_sprint_and_chopper:['news-chopper','spotlight-beams'],setpiece_gym_bleachers_and_ruckus_crest:['gym-bleachers','gym-pyro']};
const vpNeeds=fx=>[].concat(...(fx||[]).map(f=>VP_NEEDS[f]||[]));
function vpTinted(id,hex){ const k=id+'|'+hex; if(VP_TINT[k]) return VP_TINT[k]; const img=vpLoad(id); if(!img) return null;
  const c=document.createElement('canvas'); c.width=img.width; c.height=img.height; const x=c.getContext('2d'); x.drawImage(img,0,0); x.globalCompositeOperation='color'; x.fillStyle=hex; x.fillRect(0,0,c.width,c.height);
  x.globalCompositeOperation='destination-in'; x.drawImage(img,0,0); return VP_TINT[k]=c; }
// Draw frame(s) of a sheet. o: tint (hex), alpha, sy (vertical squash, 1), rot (radians), w/h (a stretched box instead of a square side), f0/f1 (use only frames f0..f1 for u, 0 to 7), flip (mirror left to right), hold (u is a frame number, no cross-fade).
function vpDraw(g,id,cx,cy,side,u,o){ o=o||{}; const D=VFXPAINT_DATA[id]; if(!D) return false; const img=o.tint?vpTinted(id,o.tint):vpLoad(id); if(!img) return false;
  const f0=o.f0==null?0:o.f0, f1=o.f1==null?D.n-1:o.f1, pos=f0+Math.max(0,Math.min(1,u))*(f1-f0), i0=Math.floor(pos), i1=Math.min(f1,i0+1), t=pos-i0, cw=img.width/D.cols, ch=img.height/D.rows;
  const bw=o.w||side, bh=o.h||side; g.save(); g.translate(cx,cy); if(o.rot) g.rotate(o.rot); g.scale((o.flip?-1:1),(o.sy||1)); if(D.blend==='add') g.globalCompositeOperation='lighter';
  const A=o.alpha==null?1:o.alpha, one=(i,a)=>{ if(a<=0) return; g.globalAlpha=A*a; g.drawImage(img,(i%D.cols)*cw,Math.floor(i/D.cols)*ch,cw,ch,-bw/2,-bh/2,bw,bh); };
  if(o.hold||i1===i0||t<.02) one(i0,1); else { one(i0,1-t); one(i1,t); }
  g.restore(); return true; }
// An object: drawn with its feet on (cx,cy) (bottom centre), width px wide. o: h (a height instead: width is then worked out from the picture), flip (mirror),
// alpha, sx/sy (squash and stretch about the feet, 1), rot (radians, about the feet), shadow (a soft ground shadow under it, its width a share of the object's).
function vpObject(g,id,cx,cy,width,o){ o=o||{}; const D=VFXPAINT_DATA[id], img=vpLoad(id); if(!D||!img) return false; if(o.h) width=o.h*D.w/D.h; const h=width*D.h/D.w;
  g.save(); g.translate(cx,cy); const A=o.alpha==null?1:o.alpha;
  if(o.shadow){ g.globalAlpha=A*.32; g.fillStyle='#000'; g.beginPath(); g.ellipse(0,0,Math.max(1,width*o.shadow*.5*(o.sx||1)),Math.max(1,h*.05+2),0,0,Math.PI*2); g.fill(); }
  if(o.rot) g.rotate(o.rot); g.scale((o.flip?-1:1)*(o.sx||1),o.sy||1); g.globalAlpha=A; g.drawImage(img,-width/2,-h,width,h); g.restore(); return true; }
// The size a picture is drawn at for a width (or, with o.h, a height): {w,h}. Used to place things on an object (the jumbotron's screen).
function vpSize(id,width,o){ const D=typeof VFXPAINT_DATA!=='undefined'&&VFXPAINT_DATA[id]; if(!D) return {w:width||0,h:0}; o=o||{}; if(o.h) width=o.h*D.w/D.h; return {w:width,h:width*D.h/D.w}; }
