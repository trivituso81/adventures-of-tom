'use strict';
// engine/music-clips.js — Baked music (ElevenLabs tracks in music/<id>.mp3). Plays a looping track per area, a battle
// track (boss track when a boss is in the fight), and a victory or defeat jingle. Tracks crossfade; loops crossfade
// into themselves (the tracks are not seamless). Ducks under speech. engine/music.js calls clipTick() every 40 ms from
// musicTick(): it returns undefined when no clip covers this moment (the synth song then plays), anything else when
// clips are in charge (including silence). A track that fails to load is skipped and the synth covers for it.
// MC_TRACKS: id -> [kind (l loop, j jingle), seconds]. node tools/music-library/make-index.js keeps it in step with music/manifest.json.
// A take picked in the Music Library on this phone replaces the built-in mp3 for its track (engine/local-music.js, see mcFetch).
const MC_TRACKS={"title":["l",30.1],"battle":["l",71.6],"boss":["l",71.6],"epicboss":["l",86.4],"victory":["j",6.1],"defeat":["j",8.1],"levelup":["j",4.1],"town":["l",108.5],"row":["l",54],"hollow":["l",60.1],"pier":["l",57.6],"reeds":["l",57.1],"sundial":["l",56],"schoolyard":["l",60.1],"school":["l",58],"cafetorium":["l",60.1],"stacks":["l",53.3],"readroom":["l",57.4],"moonclub":["l",57.8],"dome":["l",58.3],"terminal":["l",57.3],"gatezero":["l",71.3],"blvd":["l",53],"jpark":["l",60.1],"griffith":["l",60.1],"studio":["l",56],"backlot":["l",60.1],"stage7":["l",60.1],"stageset":["l",58.4],"oakpark":["l",57.6],"oak":["l",57.6],"crown":["l",60.1],"carbarn":["l",60.1],"boiler":["l",60.1],"ns_party":["l",60.1],"ns_hunt":["l",60.1],"ns_frozen":["l",60.1],"ns_boss":["l",90.1],"ns_win":["j",10.1],"admin":["l",87]};
const MC={bufs:new Map(),loading:new Map(),failed:new Set(),cur:null,old:[],jingle:null,jingleDone:false,inBattle:false,
  duck:null,out:null,ducked:false,XF:2.5,MAXLOOPS:3,lastWant:undefined,log:[]};
const MC_IN=Float32Array.from({length:64},(_,i)=>Math.sin(i/63*Math.PI/2)),MC_OUT=Float32Array.from({length:64},(_,i)=>Math.cos(i/63*Math.PI/2));
// Level each track plays at (1 = as made). The admin track is half as loud (Tom 2026-11-14).
const MC_LEVEL={admin:.5};
// The admin track's volume and off switch are set from the top bar of the admin pages (engine/admin-music.js): volume 0 to 1 (default .5 = MC_LEVEL.admin as is).
function mcAdminOff() { try { return localStorage.getItem('aot-admin-music-off')==='1'; } catch(e) { return false; } }
function mcLevel(id) {
  if(id!=='admin') return MC_LEVEL[id]||1;
  try { const v=parseFloat(localStorage.getItem('aot-admin-music-vol')); if(v>=0&&v<=1) return MC_LEVEL.admin*v/.5; } catch(e) {}
  return MC_LEVEL.admin;
}
const mcOk=id=>!!MC_TRACKS[id]&&!MC.failed.has(id);

function mcChain() {
  if(MC.out) return MC.out;
  const c=sound.ctx; if(!c) return null;
  MC.duck=c.createGain(); MC.out=c.createGain(); MC.out.gain.value=.8;
  MC.duck.connect(MC.out); MC.out.connect(sound.musicBus||sound.master);
  return MC.duck;
}

// ---------- Loading: fetch, decode, keep a few decoded loops (a 60 s stereo track is about 21 MB decoded) ----------
function mcFetchNet(id) {
  const ac=typeof AbortController==='function'?new AbortController():null,tm=ac?setTimeout(()=>ac.abort(),12000):0;
  return fetch('music/'+id+'.mp3',ac?{signal:ac.signal}:undefined).then(r=>{ if(!r.ok) throw new Error('HTTP '+r.status); return r.arrayBuffer(); })
    .finally(()=>clearTimeout(tm));
}
// A take Tom picked in the Music Library (engine/local-music.js, this phone only) wins over the built-in mp3; any problem with it falls back to the mp3.
function mcFetch(id) {
  if(typeof lmTake!=='function') return mcFetchNet(id);
  return lmTake(id).then(ab=>ab||mcFetchNet(id),()=>mcFetchNet(id));
}
// A request that never answers is cut off after 12 s and retried (mcLoad), so one stuck request cannot silence a track.
MC.tries={}; MC.retryAt={};
function mcLoad(id) {
  if(MC.bufs.has(id)||MC.loading.has(id)||MC.failed.has(id)||!MC_TRACKS[id]||!sound.ctx) return;
  if(MC.retryAt[id]&&performance.now()<MC.retryAt[id]) return;
  // iPhone Safari can leave decodeAudioData hanging forever on a context that has not been unlocked by a tap yet, so
  // decoding waits until sound is running.
  if(sound.ctx.state!=='running') return;
  const c=sound.ctx;
  const p=mcFetch(id)
    .then(ab=>new Promise((res,rej)=>{ const o=c.decodeAudioData(ab,res,rej); if(o&&o.catch) o.catch(rej); }))
    .then(buf=>{ MC.bufs.set(id,{buf,t:performance.now()}); mcEvict(); })
    .catch(e=>{ const n=MC.tries[id]=(MC.tries[id]||0)+1; MC.log.push('load '+id+' try '+n+': '+(e&&e.message||e));
      if(n>=4) MC.failed.add(id); else MC.retryAt[id]=performance.now()+1500*n; })
    .then(()=>{ if(MC.loading.get(id)===p) MC.loading.delete(id); });
  p.t0=performance.now(); MC.loading.set(id,p);
}
function mcBuf(id) { const e=MC.bufs.get(id); if(e) e.t=performance.now(); return e&&e.buf; }
function mcEvict() {
  const inUse=new Set([MC.cur&&MC.cur.id,...MC.old.map(v=>v.id)]);
  const loops=[...MC.bufs].filter(([id])=>MC_TRACKS[id][0]==='l');
  loops.sort((a,b)=>a[1].t-b[1].t);
  while(loops.length>MC.MAXLOOPS) {
    const i=loops.findIndex(([id])=>!inUse.has(id)); if(i<0) break;
    MC.bufs.delete(loops[i][0]); loops.splice(i,1);
  }
}

// ---------- Voices ----------
function mcCopy(v,t) {
  const c=sound.ctx,src=c.createBufferSource(),g=c.createGain();
  src.buffer=v.buf; src.connect(g); g.connect(v.gain);
  const first=!v.copies.length;
  if(first) g.gain.setValueAtTime(1,t);
  else { g.gain.setValueAtTime(0,t); g.gain.setValueCurveAtTime(MC_IN,t,MC.XF); }
  if(v.copies.length) { const p=v.copies[v.copies.length-1]; p.g.gain.setValueAtTime(1,t); p.g.gain.setValueCurveAtTime(MC_OUT,t,MC.XF); try { p.src.stop(t+MC.XF+.05); } catch(e) {} }
  src.start(t);
  const cp={src,g,t};
  v.copies.push(cp);
  src.onended=()=>{ try { g.disconnect(); } catch(e) {} const i=v.copies.indexOf(cp); if(i>=0) v.copies.splice(i,1); };
  v.nextAt=t+v.buf.duration-MC.XF;
}
function mcStart(id,fade) {
  const c=sound.ctx,dest=mcChain(),buf=mcBuf(id); if(!dest||!buf) return null;
  const v={id,buf,loop:MC_TRACKS[id][0]==='l',gain:c.createGain(),copies:[],nextAt:0,dead:false},t=c.currentTime+.03;
  v.gain.connect(dest);
  v.gain.gain.setValueAtTime(0,t); v.gain.gain.linearRampToValueAtTime(mcLevel(id),t+Math.max(.02,fade));
  mcCopy(v,t);
  if(!v.loop) v.end=t+buf.duration;
  return v;
}
function mcFadeOut(v,fade) {
  if(!v||v.dead) return;
  v.dead=true;
  const c=sound.ctx,t=c.currentTime;
  v.gain.gain.cancelScheduledValues(t); v.gain.gain.setValueAtTime(v.gain.gain.value,t); v.gain.gain.linearRampToValueAtTime(0,t+fade);
  MC.old.push(v);
  setTimeout(()=>{ for(const cp of v.copies.slice()) { try { cp.src.stop(); } catch(e) {} } try { v.gain.disconnect(); } catch(e) {} const i=MC.old.indexOf(v); if(i>=0) MC.old.splice(i,1); },fade*1000+150);
}

// ---------- What should play ----------
function mcAreaTrack(m) {
  if(!m) return undefined;
  if(mcBonus()) { const t=mcNsArea(m); if(mcOk(t)) return t; }
  if(MC_TRACKS[m.id]&&m.id!=='battle'&&m.id!=='boss'&&m.id!=='epicboss') return m.id;
  const h=typeof houseById!=='undefined'?houseById[m.id]:null;
  if(h&&h.area&&MC_TRACKS[h.area]) return h.area;
  return undefined;
}
// Nine Scoops (chapter 21, the bonus): its own tracks. The party track plays at home and in the square before the hunt, the hunt
// track outside once the goal is set, the frozen track in the frozen creamery. Brain Freeze has his own boss track and win jingle.
const mcBonus=()=>{ try { return STORY.mode==='full'&&STORY.chapter===21; } catch(e) { return false; } };
function mcNsArea(m) {
  if(flag('ns-clear')) return 'ns_party';
  if(m.id==='bakery') return 'ns_frozen';
  if(m.id==='hollow'||(m.id==='town'&&flag('ns-goal'))) return 'ns_hunt';
  return 'ns_party';
}
// musicswap1 (Tom 12-06): three fight tracks. battle = every regular fight (easy-going), boss = every boss fight, epicboss = the final boss only
// (MC_EPIC_BOSS, foe ids). Battle 3 fights never set B2.active, so the boss checks look at B3.F.foes (role 'boss') as well as Battle 2's B2.foes.
const MC_EPIC_BOSS=['leviathan'];   // The Collector, chapter 20; add a foe id here to give another boss the epic track
const mcFoes=()=>{ try { if(typeof B3!=='undefined'&&B3.active&&B3.F) return B3.F.foes.map(f=>({id:f.id,boss:!!(f.D&&f.D.role==='boss')})); if(B2.active) return B2.foes.map(f=>({id:f.id,boss:f.boss})); } catch(e) {} return []; };
function mcNsBoss() { return mcFoes().some(f=>f.id==='brainfreeze'||f.boss==='brainfreeze'); }
function mcBossFight() { return mcFoes().some(f=>f.boss); }
function mcEpicBoss() { return mcFoes().some(f=>f.boss&&MC_EPIC_BOSS.includes(f.id)); }

// Admin screens (Tom 2026-11-14): the ADMIN list, the Battle Lab list and its difficulty and solo pages under it, and the Welcome
// layout editor play the calm 'admin' track instead of the title theme. The separate admin pages (Voice, Art and Music Libraries,
// Area Builder, Portrait Crops, Head Sizes) play the same track through engine/admin-music.js. A Battle Lab fight is a battle and keeps battle music.
function mcAdminScreen() {
  try {
    if(typeof splash==='undefined'||!splash.active) return false;
    if(splash.edit) return true;
    let m=splash.mode;
    for(let i=0;i<6&&m;i++) { if(m==='admin') return true; m=typeof SPLASH_PARENT!=='undefined'?SPLASH_PARENT[m]:null; }
  } catch(e) {}
  return false;
}

function clipWanted() {
  if(!sound.enabled||!music.on||document.hidden) return null;
  if(typeof intro!=='undefined'&&intro.active&&intro.flight) return null;
  const now=sound.ctx.currentTime;
  if(MC.jingle&&now<MC.jingle.end) return MC.jingle.id;
  if(battle.active) {
    if(MC.jingleDone) return null;                 // the fight is won or lost: stay quiet through the reward card
    const id=mcBonus()&&mcNsBoss()&&mcOk('ns_boss')?'ns_boss':mcEpicBoss()&&mcOk('epicboss')?'epicboss':mcBossFight()&&mcOk('boss')?'boss':'battle';
    return mcOk(id)?id:undefined;
  }
  // Title theme: the whole title screen (every menu) and the prompts it opens over the town (new game warning, load list,
  // chapter jump), until a game actually begins (intro.phase leaves 'title').
  const onTitle=(typeof splash!=='undefined'&&splash.active)||(typeof intro!=='undefined'&&intro.active&&intro.phase==='title');
  if(mcAdminScreen()&&mcOk('admin')) return mcAdminOff()?null:'admin';
  if(onTitle&&mcOk('title')) return 'title';
  const a=mcAreaTrack(currentMap);
  return a&&mcOk(a)?a:undefined;
}

// Victory and defeat: play the baked jingle in place of the synth sting (returns false to let the sting play).
function mcJingle(id) {
  const c=sound.ctx;
  if(!c||!music.on||!sound.enabled||document.hidden||!mcOk(id)||!mcBuf(id)) return false;
  MC.jingle={id,end:c.currentTime+MC_TRACKS[id][1]+.25}; MC.jingleDone=true;
  return true;
}
// candystageb: a move's own music (the stage step `music`, Ice Cream Fling's truck jingle). It plays like a jingle for its length and the battle track comes back after it, but the fight is not over, so (unlike mcJingle) nothing stays quiet.
// Returns true when it started (or was stopped), false when it cannot play yet: not loaded (it is asked for), no sound, or no mp3 yet (a track not in MC_TRACKS), so the move plays silent until the track exists.
function mcMoveMusic(id,on) {
  const c=sound.ctx; if(!c) return false;
  if(!on) { if(MC.jingle&&MC.jingle.move) { MC.jingle.end=0; MC.jingle=null; } return true; }
  if(!music.on||!sound.enabled||document.hidden||!mcOk(id)) return false;
  if(!mcBuf(id)) { mcLoad(id); return false; }
  MC.jingle={id,end:c.currentTime+MC_TRACKS[id][1]+.25,move:true}; return true;
}
{ const w=sfx.win,l=sfx.lose;
  sfx.win=function() { if(MC.lastWant==='ns_boss'&&mcJingle('ns_win')) return; if(mcJingle('victory')) return; return w.apply(this,arguments); };
  sfx.lose=function() { if(mcJingle('defeat')) return; return l.apply(this,arguments); }; }
// Level-up on the victory card (levelup1, Tom 2026-12-05 22:39): the baked jingle plays once for each person who levelled (the card calls this at the start of that person's turn in its level-up sequence,
// engine/feel.js b7ShowCard), in place of the synth chime. A jingle still playing is stopped first, so two never overlap. mcLevelLeft is how many seconds the baked jingle has left (0: none is playing, the synth chime
// played or sound is off); mcLevelStop cuts it (a tap skips the sequence). A victory jingle still playing is waited for (levelup2: the card's first turn waits for it, so the wait here is normally 0).
{ const lc=sfx.levelChime; MC.lvSrc=null; MC.lvEnd=0;
  sfx.levelChime=function() {
    const c=sound.ctx; mcLevelStop();
    if(c&&battle.active&&MC.jingleDone&&music.on&&sound.enabled&&!document.hidden&&mcOk('levelup')) {
      const buf=mcBuf('levelup'),dest=mcChain();
      if(buf&&dest) {
        const wait=MC.jingle?Math.max(0,MC.jingle.end-c.currentTime):0,t=c.currentTime+wait+.1;
        const src=c.createBufferSource(),g=c.createGain(); src.buffer=buf; src.connect(g); g.connect(dest); src.start(t);
        src.onended=()=>{ try { g.disconnect(); } catch(e) {} if(MC.lvSrc===src) { MC.lvSrc=null; MC.lvEnd=0; } };
        MC.lvSrc=src; MC.lvEnd=t+buf.duration;
        return;
      }
      mcLoad('levelup');
    }
    return lc.apply(this,arguments);
  }; }
function mcLevelLeft() { const c=sound.ctx; return c&&MC.lvSrc&&MC.lvEnd?Math.max(0,MC.lvEnd-c.currentTime):0; }
function mcLevelStop() { const s=MC.lvSrc; MC.lvSrc=null; MC.lvEnd=0; if(s) { try { s.stop(); } catch(e) {} } }
// levelup1: seconds the victory jingle (or Brain Freeze's win jingle) has left, 0 when none plays: no jingle loaded, sound or music off, the page hidden. levelup2 (Tom 12-06 01:18): the victory card does not wait for it; the first level-up turn does (engine/feel.js b7ShowCard).
function mcJingleLeft() {
  const c=sound.ctx,J=MC.jingle; if(!c||!J||J.move||!music.on||!sound.enabled||document.hidden) return 0;
  return Math.max(0,J.end-c.currentTime);
}

// ---------- Tick ----------
function clipTick() {
  const c=sound.ctx; if(!c) return undefined;
  if(battle.active!==MC.inBattle) { MC.inBattle=battle.active; if(battle.active) { MC.jingle=null; MC.jingleDone=false; } }
  const want=clipWanted();
  MC.lastWant=want;
  const cur=MC.cur;
  if(want===undefined) { if(cur) { mcFadeOut(cur,.8); MC.cur=null; } return undefined; }
  if(want===null) { if(cur) { mcFadeOut(cur,.8); MC.cur=null; } return true; }
  // A decode that never finishes (seen on iPhone) must not block the track forever: drop it and try again.
  { const L=MC.loading.get(want); if(L&&performance.now()-L.t0>20000) { MC.loading.delete(want); MC.log.push('load '+want+': timed out'); } }
  if(!cur||cur.id!==want||cur.dead) {
    if(!mcBuf(want)) {
      mcLoad(want);
      // musicfight1: a fight never plays the welcome, admin or area track while its own track is still loading: the old track fades out at once (the battle track fades in when it is ready).
      if(battle.active&&cur&&!cur.dead&&cur.id!=='battle'&&cur.id!=='boss'&&cur.id!=='epicboss'&&cur.id!=='ns_boss') { mcFadeOut(cur,.45); MC.cur=null; }
      if(!MC.loading.has(want)&&MC.failed.has(want)) return undefined; return true;
    }
    const jingle=MC_TRACKS[want][0]==='j',fast=jingle||want==='battle'||want==='boss'||want==='epicboss'||(cur&&(cur.id==='battle'||cur.id==='boss'||cur.id==='epicboss'));
    const fade=jingle?.05:fast?.45:1.3;
    // Into or out of the admin track the old track leaves quickly, so the admin track is the only music heard.
    const adm=want==='admin'||(cur&&cur.id==='admin');
    if(cur) mcFadeOut(cur,adm?.4:jingle?.3:fast?.45:1.3);
    MC.cur=mcStart(want,fade);
  }
  const v=MC.cur;
  if(v) {
    if(v.loop) { while(c.currentTime>v.nextAt-.35) mcCopy(v,Math.max(v.nextAt,c.currentTime+.02)); }
    else if(c.currentTime>v.end+.1) {
      MC.cur=null; mcFadeOut(v,.05);
      // A jingle that has finished must not restart while its window (set in mcJingle, a little longer than the track) is still open.
      if(MC.jingle&&MC.jingle.id===v.id) MC.jingle.end=0;
    }
  }
  // Warm the cache while idle: the battle track first (a fight must not wait for it, musicfight1), then the jingles.
  if(!battle.active&&!MC.loading.size) for(const id of (mcBonus()?['battle','victory','defeat','levelup','ns_win']:['battle','victory','defeat','levelup'])) if(!MC.bufs.has(id)&&mcOk(id)) { mcLoad(id); break; }
  // Duck under spoken lines, same as the synth.
  const talking=c.currentTime<music.duckUntil||(typeof DV!=='undefined'&&DV.playing)||('speechSynthesis'in window&&speechSynthesis.speaking);
  if(MC.duck&&talking!==MC.ducked) { MC.ducked=talking; MC.duck.gain.setTargetAtTime(talking?.4:1,c.currentTime,talking?.05:.25); }
  return true;
}

if(window.__LE) Object.assign(window.__LE,{MC,MC_TRACKS,clipTick,clipWanted,mcMoveMusic,mcLevelLeft,mcLevelStop,mcJingleLeft});
