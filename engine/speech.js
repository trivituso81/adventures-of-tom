'use strict';
// engine/speech.js — Playing clips, speech synthesis fallback.
// Decoded voice audio is big (about 0.5 MB per line), and before mem1 every line ever played stayed in memory, so a long
// session on an older iPad kept growing until it ran hot and slow. Now only the most recently played lines are kept;
// an older one is decoded again from the baked clip the next time it plays (a few milliseconds).
// lruGet / lruSet: a Map used as a "most recent N" cache (a hit moves the entry to the newest end).
function lruGet(map,key) { const v=map.get(key); if(v!==undefined) { map.delete(key); map.set(key,v); } return v; }
function lruSet(map,key,val,max) { map.delete(key); map.set(key,val); while(map.size>max) map.delete(map.keys().next().value); }
const CLIP_KEEP=40;
const clipCache=new Map();
// polishloop3e (rule E43, Tom 12-05 16:37 on Flight Canceled: "i loudspeaker effect should be applied to his voice for this clip. "enjoy the terminal" should be louder and echo-ey"):
// a line said through a device is played through that device. `speaker`: a band-pass (an airport PA: no lows, no highs, a small grit) and an echo; from the longest pause in the take
// (the gap before "Enjoy the terminal.") the voice is louder and the echo stronger. The pause is found in the take itself, so a new take (Tom's, with a laugh) needs no change here.
const VOICE_FX={'tom|Your flight is canceled. Enjoy the terminal.':{speaker:true,loud:1.45,echo:[.18,.5]}};
function vfxPause(buf) {   // the start of the speech after the longest quiet stretch of 0.15 s or more in the middle of the take (seconds), or null
  if(buf._pause!==undefined) return buf._pause; const d=buf.getChannelData(0),sr=buf.sampleRate,w=Math.round(sr*.02),n=Math.floor(d.length/w),r=[];
  for(let i=0;i<n;i++) { let q=0; for(let k=i*w;k<(i+1)*w;k++) q+=d[k]*d[k]; r.push(Math.sqrt(q/w)); }
  const lo=Math.max(...r)*.06; let best=null,run=0;
  for(let i=0;i<n;i++) { if(r[i]<lo) run++; else { if(run*.02>=.15&&i-run>5&&(!best||run>best.run)) best={run,at:i*.02}; run=0; } }
  return buf._pause=best?best.at:null; }
function vfxChain(c,src,fx,buf,out) {
  const hp=c.createBiquadFilter(),lp=c.createBiquadFilter(),pk=c.createBiquadFilter(),sh=c.createWaveShaper(),g=c.createGain(),dl=c.createDelay(1),fb=c.createGain(),wet=c.createGain();
  hp.type='highpass'; hp.frequency.value=480; lp.type='lowpass'; lp.frequency.value=3300; pk.type='peaking'; pk.frequency.value=1700; pk.Q.value=1.1; pk.gain.value=6;
  const curve=new Float32Array(256); for(let i=0;i<256;i++) { const x=i/127.5-1; curve[i]=Math.tanh(2.2*x)/Math.tanh(2.2); } sh.curve=curve;
  dl.delayTime.value=fx.echo[0]; fb.gain.value=.32; const t0=c.currentTime,at=vfxPause(buf);
  g.gain.setValueAtTime(1,t0); wet.gain.setValueAtTime(fx.echo[1]*.4,t0);
  if(at!=null) { g.gain.setValueAtTime(1,t0+Math.max(0,at-.05)); g.gain.linearRampToValueAtTime(fx.loud,t0+at+.04); wet.gain.setValueAtTime(fx.echo[1]*.4,t0+Math.max(0,at-.05)); wet.gain.linearRampToValueAtTime(fx.echo[1],t0+at+.04); }
  src.connect(hp); hp.connect(pk); pk.connect(lp); lp.connect(sh); sh.connect(g); g.connect(out); g.connect(dl); dl.connect(fb); fb.connect(dl); dl.connect(wet); wet.connect(out);
}
function playClip(cl,part,cues,fxKey) {   // cues: data/voice-cues.js entry of this line (engine/sfx-clips.js); fxKey: 'speaker|line', a line played through a device (VOICE_FX)
  const c=audio();
  if(!c) return false;
  const fx=fxKey&&VOICE_FX[fxKey];
  const go=buf=>{
    const src=c.createBufferSource(); src.buffer=buf;
    if(fx&&fx.speaker&&!part) { vfxChain(c,src,fx,buf,sound.voiceBus||sound.master); src.start(); }
    else if(part) { const g=c.createGain(); g.gain.value=part.gain||1; src.connect(g); g.connect(sound.voiceBus||sound.master); src.start(0,part.from,part.to-part.from); }
    else { src.connect(sound.voiceBus||sound.master); src.start(); }
    if(cues&&typeof sfxcCues==='function') sfxcCues(cues,c.currentTime,part?part.to-part.from:buf.duration);   // sfxclips1: a sound effect that belongs to this line
  };
  if(clipCache.has(cl.mp3)) { go(lruGet(clipCache,cl.mp3)); return true; }
  const bin=atob(cl.mp3),u=new Uint8Array(bin.length);
  for(let i=0;i<bin.length;i++) u[i]=bin.charCodeAt(i);
  c.decodeAudioData(u.buffer).then(buf=>{ lruSet(clipCache,cl.mp3,buf,CLIP_KEEP); go(buf); }).catch(()=>{});
  return true;
}

// Decode a line's clip ahead of time so it starts on cue (a clip is otherwise decoded the first time it plays).
function warmLine(id,line) {
  const c=audio(); if(!c||!sound.enabled) return;
  const all=VOICE_CLIPS&&VOICE_CLIPS.clips&&VOICE_CLIPS.clips[id]; if(!all) return;
  const part=typeof CLIP_PARTS!=='undefined'&&CLIP_PARTS[id]&&CLIP_PARTS[id][line], want=part?part.text:line;
  for(const k in all) for(const cl of all[k]) if(cl&&cl.text===want) {
    if(clipCache.has(cl.mp3)) return;
    const bin=atob(cl.mp3),u=new Uint8Array(bin.length); for(let i=0;i<bin.length;i++) u[i]=bin.charCodeAt(i);
    c.decodeAudioData(u.buffer).then(buf=>lruSet(clipCache,cl.mp3,buf,CLIP_KEEP)).catch(()=>{}); return;
  }
}

function pickVoice(id) {
  const list=sound.voices.length?sound.voices:(('speechSynthesis'in window)?speechSynthesis.getVoices():[]);
  const en=list.filter(v=>/^en/i.test(v.lang));
  for(const name of VOICE[id].prefer) {
    const v=en.find(v=>v.name.includes(name));
    if(v) return v;
  }
  return en[0]||list[0]||null;
}

// Decode a baked clip ahead of time so its first play has no decode delay (call a second or so before it is needed).
function warmClip(id,text) {
  const c=audio(); const all=(VOICE_CLIPS&&VOICE_CLIPS.clips&&VOICE_CLIPS.clips[id])||{};
  if(!c) return;
  for(const k in all) for(const cl of all[k]) {
    if(!cl||cl.text!==text||clipCache.has(cl.mp3)) continue;
    const bin=atob(cl.mp3),u=new Uint8Array(bin.length); for(let i=0;i<bin.length;i++) u[i]=bin.charCodeAt(i);
    c.decodeAudioData(u.buffer).then(buf=>lruSet(clipCache,cl.mp3,buf,CLIP_KEEP)).catch(()=>{});
    return;
  }
}
// slice={text,len,from,to}: play only seconds from..to of the baked clip with that text. The slice applies only if the
// clip's length still equals len (a re-baked clip has different timing, so then the whole clip plays instead).
function say(id,kind,delay=0,only=null,slice=null) {
  if(!sound.enabled) return;
  const v=VOICE[id];
  if(!LINES[id]||!(LINES[id][kind]||LINES[id].attack||LINES[id].basic||LINES[id].hurt)) return;
  const fkind=LINES[id][kind]?kind:(LINES[id].attack?'attack':(LINES[id].basic?'basic':'hurt'));
  const baked=VOICE_CLIPS&&VOICE_CLIPS.clips&&VOICE_CLIPS.clips[id]&&VOICE_CLIPS.clips[id][fkind];
  // Pick the line first, then play its own clip if baked; an unbaked line is synthesized so every line gets heard.
  const line=only&&LINES[id][fkind].includes(only)?only:pick(LINES[id][fkind]);
  const allowed=new Set([line]); if(typeof CONTRACT_OLD!=='undefined'&&CONTRACT_OLD[line]) allowed.add(CONTRACT_OLD[line]);   // a contracted line plays its old baked clip
  let bakedClips=baked?baked.filter(c=>c&&allowed.has(c.text)):[];
  // Same words already baked under another kind (a shout reused from a hurt line, say) count too.
  if(!bakedClips.length&&VOICE_CLIPS&&VOICE_CLIPS.clips&&VOICE_CLIPS.clips[id])
    for(const k in VOICE_CLIPS.clips[id]) for(const c of VOICE_CLIPS.clips[id][k]) if(c&&allowed.has(c.text)) bakedClips.push(c);
  const go=()=>{
    // sfxclips1: a sound effect that belongs to this line (data/voice-cues.js). With mute the sound stands in for the spoken clip once it has loaded.
    const cu=typeof voiceCuesFor==='function'?voiceCuesFor(id+'|'+line):null;
    if(cu&&voiceCueMute(cu)) { sfxcCues(cu,audio().currentTime,0); return; }
    if(bakedClips.length) { const cl=pick(bakedClips), ok=slice&&cl.text===slice.text&&cl.mp3.length===slice.len;
      if(playClip(cl,ok?{from:slice.from,to:slice.to,gain:1}:undefined,cu,id+'|'+cl.text)) return; }
    // The same words baked as a dialogue line in this character's voice (data/voice/dialog-ch*.js) count too.
    const dl=typeof DIALOG_CLIPS!=='undefined'&&DIALOG_CLIPS.clips[id+'|'+line];
    if(dl&&playClip({mp3:dl},undefined,cu)) return;
    const part=typeof CLIP_PARTS!=='undefined'&&CLIP_PARTS[id]&&CLIP_PARTS[id][line];
    if(part) { const all=VOICE_CLIPS.clips[id]||{}; const pt=(typeof CONTRACT_OLD!=='undefined'&&CONTRACT_OLD[part.text])||part.text; for(const k in all) { const src=all[k].find(c=>c&&(c.text===part.text||c.text===pt)); if(src&&playClip(src,part,cu)) return; } }
    if('speechSynthesis'in window) {
      try {
        const u=new SpeechSynthesisUtterance(line);
        u.pitch=v.pitch; u.rate=v.rate; u.volume=volGain(sound.vol.voice);
        const voice=pickVoice(id);
        if(voice) u.voice=voice;
        speechSynthesis.speak(u);
        if(cu) sfxcCuesTimed(cu,line);
        return;
      } catch(e) {}
    }
    // Fallback: a little voice blip in the character's register.
    tone({type:'square',f0:v.blip[0],f1:v.blip[1],dur:.12,vol:.15});
    tone({type:'square',f0:v.blip[1],f1:v.blip[1]*.8,dur:.1,vol:.12,delay:.1});
    if(cu) sfxcCuesTimed(cu,line);
  };
  if(delay) setTimeout(go,delay*1000); else go();
}

function setSound(on) {
  sound.enabled=on;
  try { localStorage.setItem('le-sound',on?'on':'off'); } catch(e) {}
  if(!on&&'speechSynthesis'in window) { try { speechSynthesis.cancel(); } catch(e) {} }
  $('sound-toggle').textContent=on?'\u{1F50A}':'\u{1F507}';
  $('sound-toggle').setAttribute('aria-label',on?'Sound on. Tap to mute':'Sound off. Tap to unmute');
}

