'use strict';
// engine/sfx-clips.js (sfxclips1, 2026-12-02): sound effects made by ElevenLabs (sfx/<id>.mp3, registry data/sfx-clips.js), played two ways. Docs: docs/SFX_CLIPS.md.
//  1. As a battle (or any) sound effect: each id of SFX_CLIPS replaces the same-named entry of the `sfx` table (engine/audio.js), so a stage step {do:'sfx', sfx:'<id>'},
//     b3Sfx('<id>') and sfx.<id>() all play the file on the effects bus, and fall back to the synthesized sound of that name until the file has loaded (or if it cannot).
//  2. As part of a voice clip: data/voice-cues.js adds a sound to a spoken line (battle shouts in say(), dialogue lines in dvPlay()), at a time after the voice starts, before
//     its end, or at its end; or it takes the place of the spoken clip once the sound is loaded (mute).
// Files are small (a second or two); they are fetched and decoded once, after the first tap unlocks sound, and kept for the session.
const SFXC={bufs:new Map(),loading:new Map(),failed:new Map(),warmed:false,log:[]};
const SFXC_RETRY_MS=30000;   // a file that failed to load is asked for again after this long (a missing one is a 404 and stays on the synthesized sound)
const sfxcHas=id=>typeof SFX_CLIPS!=='undefined'&&!!SFX_CLIPS[id];
function sfxcLoad(id) {
  if(!sfxcHas(id)||SFXC.bufs.has(id)||SFXC.loading.has(id)||!sound.ctx||sound.ctx.state!=='running') return null;
  const f=SFXC.failed.get(id); if(f&&performance.now()-f<SFXC_RETRY_MS) return null;
  const c=sound.ctx,e=SFX_CLIPS[id];
  const p=fetch('sfx/'+id+'.mp3?v='+(e.v||1)).then(r=>{ if(!r.ok) throw new Error('HTTP '+r.status); return r.arrayBuffer(); })
    .then(ab=>new Promise((res,rej)=>{ const o=c.decodeAudioData(ab,res,rej); if(o&&o.catch) o.catch(rej); }))
    .then(buf=>{ SFXC.bufs.set(id,buf); SFXC.failed.delete(id); })
    .catch(err=>{ SFXC.failed.set(id,performance.now()); SFXC.log.push(id+': '+(err&&err.message||err)); })
    .then(()=>{ SFXC.loading.delete(id); });
  SFXC.loading.set(id,p); return p;
}
function sfxcWarmAll() { if(typeof SFX_CLIPS==='undefined') return; for(const id of Object.keys(SFX_CLIPS)) sfxcLoad(id); }
const sfxcReady=id=>SFXC.bufs.has(id);
// Play a loaded sound at audio-clock time `when` (0 or past: now). Returns false when it is not loaded (and asks for it), so the caller can fall back.
function sfxcPlayAt(id,when,gain) {
  const c=sound.ctx; if(!c||!sfxcHas(id)) return false;
  const buf=SFXC.bufs.get(id);
  if(!buf) { sfxcLoad(id); return false; }
  const src=c.createBufferSource(); src.buffer=buf;
  const g=c.createGain(); g.gain.value=(SFX_CLIPS[id].gain||1)*(gain==null?1:gain);
  src.connect(g); g.connect(sound.master);
  src.start(Math.max(when||0,c.currentTime));
  return true;
}
// Each registered id becomes a sound of the `sfx` table: the file when loaded, else the synthesized sound that had the same name.
if(typeof SFX_CLIPS!=='undefined') for(const id of Object.keys(SFX_CLIPS)) {
  const synth=typeof sfx[id]==='function'?sfx[id]:null;
  sfx[id]=function(...a) { if(!sound.enabled) return; if(sfxcPlayAt(id,0)) return; if(synth) synth.apply(sfx,a); };
}
setInterval(()=>{ if(!SFXC.warmed&&sound.ctx&&sound.ctx.state==='running') { SFXC.warmed=true; sfxcWarmAll(); } },1000);

// ---------- Voice cues (data/voice-cues.js) ----------
const voiceCuesFor=key=>(typeof VOICE_CUES!=='undefined'&&key&&VOICE_CUES[key])||null;
// True when the spoken clip should stay silent because its sound has taken its place (every sound of the cue is loaded).
function voiceCueMute(cu) {
  if(!cu||!cu.mute||!sound.enabled) return false;
  cu.cues.forEach(q=>sfxcLoad(q.sfx));
  return cu.cues.every(q=>sfxcReady(q.sfx));
}
// Schedule the cues of a line whose voice starts at audio-clock time t0 and lasts dur seconds.
function sfxcCues(cu,t0,dur) {
  if(!cu||!sound.enabled) return;
  for(const q of cu.cues) { const at=q.at==='end'?dur:q.at<0?Math.max(0,dur+q.at):(q.at||0); sfxcPlayAt(q.sfx,t0+at,q.gain); }
}
// A line spoken by speech synthesis (no baked clip) has no known length: guess it from the words, and use timers.
function sfxcCuesTimed(cu,line) {
  if(!cu) return;
  const dur=.42*String(line).split(/\s+/).filter(Boolean).length+.2;
  for(const q of cu.cues) { const at=q.at==='end'?dur:q.at<0?Math.max(0,dur+q.at):(q.at||0); setTimeout(()=>sfxcPlayAt(q.sfx,0,q.gain),at*1000); }
}
