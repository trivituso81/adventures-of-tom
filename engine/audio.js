'use strict';
// engine/audio.js — Layout mode, synthesized sound effects.
// ---------- Sound: synthesized effects plus spoken lines ----------
const sound={ctx:null,master:null,enabled:true,voices:[],unlocked:false};
try { sound.enabled=localStorage.getItem('le-sound')!=='off'; } catch(e) {}
// Volume levels 1 to 10 (10 = full). Music and voices (battle shouts, story dialogue) each have their own bus; sound effects use sound.master.
// Voices used to share the effects level, so a voice level never saved starts at the saved effects level.
sound.vol={music:10,fx:10,voice:10};
try { for(const k of ['music','fx','voice']) { const n=+localStorage.getItem('le-vol-'+(k==='voice'&&localStorage.getItem('le-vol-voice')==null?'fx':k)); if(n>=1&&n<=10) sound.vol[k]=Math.round(n); } } catch(e) {}
// Ears hear loudness on a curve, so each step sounds about as big as the last: 10 is 1, 5 is about .3, 1 is about .02.
const MUSIC_TRIM=.315; // music bus base gain: .45 reduced by 30% (2026-10-27)
const volGain=n=>Math.pow(Math.max(1,Math.min(10,n))/10,1.7);
function setVolume(kind,n) {
  if(!(kind in sound.vol)) return;
  sound.vol[kind]=Math.max(1,Math.min(10,Math.round(n)));
  try { localStorage.setItem('le-vol-'+kind,String(sound.vol[kind])); } catch(e) {}
  const bus=kind==='music'?sound.musicBus:kind==='voice'?sound.voiceBus:sound.master;
  if(bus&&sound.ctx) { const t=sound.ctx.currentTime; bus.gain.cancelScheduledValues(t); bus.gain.setTargetAtTime((kind==='music'?MUSIC_TRIM:.45)*volGain(sound.vol[kind]),t,.03); }
}
// Portrait / landscape: 'auto' follows the device; a forced mode rotates the whole stage when the device disagrees.
const layout={mode:'auto',landscape:false,rotated:false};
try { layout.mode=localStorage.getItem('le-layout')||'auto'; } catch(e) {}
// iPad mode (Tom, 2026-11-02): on an iPad (or any big touch screen) the stage fills the whole screen with no frame, follows the
// device orientation (no rotate toggle), and the landscape HUD, controls, dialog and battle menu are scaled up by --ts (see the
// html.tablet block at the end of index.html). ?tablet=1 or ?tablet=0 in the address, or le-tablet 'on' or 'off' in localStorage, forces it.
function detectTablet() {
  try {
    const q=new URLSearchParams(location.search).get('tablet');
    if(q==='1'||q==='0') return q==='1';
    const s=localStorage.getItem('le-tablet');
    if(s==='on'||s==='off') return s==='on';
  } catch(e) {}
  const touch=navigator.maxTouchPoints||0;
  const ipad=/iPad/.test(navigator.userAgent||'')||(navigator.platform==='MacIntel'&&touch>1);   // iPadOS Safari reports itself as a Mac
  const coarse=!!(window.matchMedia&&matchMedia('(pointer:coarse)').matches);
  return (ipad||coarse)&&Math.min(window.innerWidth,window.innerHeight)>=700;
}
const tabletMode={on:false,ts:1};
// iPhone Duo mode (Tom, 2026-11-11, build duo1; docs/DUO.md). The Duo is a folding iPhone. Folded it is a normal phone and gets the phone
// layouts. Unfolded, the inner screen gives a home-screen app about 951 x 648 CSS px held sideways (867 x 669 on some iOS builds) and
// about 669 x 869 held upright: as wide as a phone in landscape but half again as tall. Safari cannot tell a page that the phone is
// folded or where the crease is, so the pose is read from the page size alone and checked again on every resize (unfolding fires one).
// An unfolded Duo sets html.duo and reuses iPad mode (html.tablet: full screen, follows how it is held, no rotate button) with its own
// --ts. ?duo=1 or ?duo=0 in the address, or le-duo 'on' or 'off' in localStorage, forces it (for testing on a computer).
const DUO_OPEN_MIN=560;   // short side of the page in CSS px: no flat iPhone reaches 560 (the largest is 440), an unfolded Duo is 589 to 669
const duoMode={device:false,open:false};
function detectDuo() {
  try {
    const q=new URLSearchParams(location.search).get('duo');
    if(q==='1'||q==='0') return q==='1';
    const s=localStorage.getItem('le-duo');
    if(s==='on'||s==='off') return s==='on';
  } catch(e) {}
  if(!/iPhone/.test(navigator.userAgent||'')) return false;
  const a=Math.min(screen.width,screen.height),b=Math.max(screen.width,screen.height);
  return (a===466&&b===678)||Math.min(window.innerWidth,window.innerHeight)>=DUO_OPEN_MIN;   // the Duo reports its folded screen (466 x 678) in every pose
}
// iPhone home-screen app: after a rotate, a resume or the keyboard, iOS can report a stale window size or leave the page scrolled a few
// pixels, which shows as a dark bar along the top until the app is force closed. Size the stage from the real visible area (the larger of
// the window and the visual viewport), put the page back at 0,0, and look again shortly after, because iOS reports the new size late.
function fitViewport() {
  const vv=window.visualViewport,root=document.documentElement;
  const w=Math.round(Math.max(window.innerWidth||0,vv?vv.width+vv.offsetLeft:0)),h=Math.round(Math.max(window.innerHeight||0,vv?vv.height+vv.offsetTop:0));
  if(w>0&&h>0) { root.style.setProperty('--app-w',w+'px'); root.style.setProperty('--app-h',h+'px'); }
  if(window.scrollX||window.scrollY) window.scrollTo(0,0);
}
function fitViewportSoon() { fitViewport(); for(const ms of [60,250,700]) setTimeout(()=>{ fitViewport(); if(typeof applyLayout==='function') applyLayout(); },ms); }
function applyLayout() {
  fitViewport();
  const deviceLandscape=window.innerWidth>window.innerHeight;
  const root=document.documentElement;
  duoMode.device=detectDuo();
  duoMode.open=duoMode.device&&Math.min(window.innerWidth,window.innerHeight)>=DUO_OPEN_MIN;
  tabletMode.on=duoMode.open||detectTablet();
  tabletMode.ts=duoMode.open?Math.max(1.1,Math.min(1.3,window.innerHeight/520))   // Duo sideways: 648 px tall gives 1.25, 669 gives 1.29, 589 (inside Safari) gives 1.13
    :Math.max(1.25,Math.min(1.6,window.innerHeight/620));   // 834 px tall (iPad Pro 11) gives 1.34, 1032 (iPad Pro 13) gives 1.6
  root.classList.toggle('tablet',tabletMode.on);
  root.classList.toggle('duo',duoMode.open);
  root.classList.toggle('duofold',duoMode.device&&!duoMode.open);   // folded Duo: a phone, but short and wide (466 x 657), so the title logo is sized by height
  root.style.setProperty('--ts',tabletMode.on?tabletMode.ts.toFixed(3):'1');
  // A page opened with ?duo= is a test frame (the Admin Dashboard's screen sizes): it follows how it is held too, whatever the rotate
  // button saved on this browser (le-layout), so an upright folded Duo can never come up sideways.
  let duoQ=false; try { const q=new URLSearchParams(location.search).get('duo'); duoQ=q==='1'||q==='0'; } catch(e) {}
  const mode=tabletMode.on||duoQ?'auto':layout.mode;   // a tablet always follows how it is held
  layout.landscape=mode==='auto'?deviceLandscape:mode==='landscape';
  layout.rotated=layout.landscape!==deviceLandscape;
  document.documentElement.classList.toggle('landscape',layout.landscape);
  document.documentElement.classList.toggle('rotated',layout.rotated);
  for(const id of ['rotate-hud','rotate-menu']) { const b=document.getElementById(id); if(b) b.setAttribute('aria-label',layout.landscape?'Switch to portrait':'Switch to landscape'); }
  if(typeof resize==='function') resize();
  if(typeof menuZoom==='function') { menuZoom(); }
}
function toggleLayout() {
  if(tabletMode.on) return;   // iPad mode follows the device, there is nothing to toggle
  layout.mode=layout.landscape?'portrait':'landscape';
  try { localStorage.setItem('le-layout',layout.mode); } catch(e) {}
  applyLayout();
  if(typeof sfx!=='undefined') sfx.select();
}

function buildAudio() {
  sound.ctx=new (window.AudioContext||window.webkitAudioContext)();
  sound.master=sound.ctx.createGain();
  sound.master.gain.value=.45*volGain(sound.vol.fx);
  sound.master.connect(sound.ctx.destination);
  sound.musicBus=sound.ctx.createGain();
  sound.musicBus.gain.value=MUSIC_TRIM*volGain(sound.vol.music);
  sound.musicBus.connect(sound.ctx.destination);
  sound.voiceBus=sound.ctx.createGain();
  sound.voiceBus.gain.value=.45*volGain(sound.vol.voice);
  sound.voiceBus.connect(sound.ctx.destination);
}

function audio() {
  if(!sound.ctx) { try { buildAudio(); } catch(e) { return null; } }
  // iPhone Safari sets the state to 'interrupted' (not 'suspended') after switching apps, so wake it from any state but running.
  if(sound.ctx.state!=='running') wakeAudio();
  return sound.ctx;
}

// Wake the audio engine after an app switch, a call, or Siri. iOS only lets a stopped context restart from a touch.
function wakeAudio() {
  const c=sound.ctx; if(!c) return;
  if(typeof brp!=='undefined'&&brp.frozen) return;   // REPORT has the game frozen (engine/report.js): stay silent until it closes
  try {
    const p=c.resume(); if(p&&p.catch) p.catch(()=>{});
    const b=c.createBuffer(1,1,22050),s=c.createBufferSource(); s.buffer=b; s.connect(c.destination); s.start(0);
  } catch(e) {}
}

// After an app switch iPhone Safari can leave the sound engine dead even though it reports 'running'. Waking it does not
// help, so on return we mark it stale and, on the very next tap (iOS only opens new audio from a tap), throw it away and
// build a fresh one. Decoded sound buffers belong to no engine, so the cached clips and tracks carry over; only the
// connections (buses, music voices) are rebuilt, and the music restarts by itself on the next tick.
sound.hiddenAt=0; sound.stale=false;
function rebuildAudio() {
  const old=sound.ctx; if(!old) return;
  sound.stale=false; sound.bad=0; sound.lastT=null; sound.wasRunning=false;
  try { if(typeof music!=='undefined') { music.eng=null; music.cur=null; music.ducked=false; music.duckUntil=0; music.session=null; } } catch(e) {}
  try { if(typeof MC!=='undefined') { MC.out=null; MC.duck=null; MC.cur=null; MC.old=[]; MC.ducked=false; MC.lastWant=undefined; MC.lvSrc=null; MC.lvEnd=0; MC.loading.clear(); } } catch(e) {}
  try { if(typeof DV!=='undefined') { DV.src=null; DV.playing=false; DV.token=(DV.token||0)+1; } } catch(e) {}
  sound.ctx=null;
  try { buildAudio(); } catch(e) { sound.ctx=null; return; }
  wakeAudio();
  try { old.close(); } catch(e) {}
}
function onAppHidden() { sound.hiddenAt=performance.now(); }
function onAppBack() {
  const wasAway=sound.hiddenAt>0; sound.hiddenAt=0;
  if(!sound.ctx) return;
  wakeAudio();
  // Any return from the background: iOS may have killed the output even for a short switch, so rebuild on the next tap.
  if(wasAway) sound.stale=true;
}
// Watchdog: an engine that says 'running' but whose clock stands still is dead, and so is one that ran before and now
// stays stopped while the app is in front. Either way, rebuild on the next tap.
sound.lastT=null; sound.bad=0; sound.wasRunning=false;
setInterval(()=>{
  const c=sound.ctx; if(!c||document.hidden||sound.stale) { sound.lastT=null; return; }
  const running=c.state==='running';
  if(running&&sound.lastT!==null&&c.currentTime===sound.lastT) sound.bad++;
  else if(!running&&sound.wasRunning) sound.bad++;
  else sound.bad=0;
  if(running&&c.currentTime!==sound.lastT) sound.wasRunning=true;
  sound.lastT=c.currentTime;
  if(sound.bad>=2) { sound.stale=true; sound.bad=0; sound.lastT=null; }
},500);
document.addEventListener('visibilitychange',()=>{ if(document.hidden) onAppHidden(); else onAppBack(); });
window.addEventListener('pagehide',onAppHidden);
document.addEventListener('freeze',onAppHidden);
document.addEventListener('resume',()=>{ if(!document.hidden) onAppBack(); });
window.addEventListener('pageshow',()=>{ if(!document.hidden) onAppBack(); });

function unlockAudio() {
  if(sound.stale) rebuildAudio();
  audio();
  if(sound.ctx&&sound.ctx.state!=='running') wakeAudio();
  if(!sound.unlocked&&'speechSynthesis'in window) {
    sound.unlocked=true;
    try {
      sound.voices=speechSynthesis.getVoices();
      speechSynthesis.onvoiceschanged=()=>{ sound.voices=speechSynthesis.getVoices(); };
      const u=new SpeechSynthesisUtterance(' ');
      u.volume=0;
      speechSynthesis.speak(u);
    } catch(e) {}
  }
}
for(const ev of ['touchstart','touchend','mousedown','keydown']) window.addEventListener(ev,unlockAudio,{passive:true,capture:true});

function tone(o) {
  const c=sound.enabled&&audio();
  if(!c) return;
  const {type='square',f0=440,f1=f0,dur=.15,vol=.25,delay=0,attack=.005,filter=null,q=1,sweep='exp'}=o;
  const t=c.currentTime+delay;
  const osc=c.createOscillator(),g=c.createGain();
  osc.type=type;
  osc.frequency.setValueAtTime(f0,t);
  if(f1!==f0) {
    if(sweep==='exp') osc.frequency.exponentialRampToValueAtTime(Math.max(20,f1),t+dur);
    else osc.frequency.linearRampToValueAtTime(f1,t+dur);
  }
  g.gain.setValueAtTime(0,t);
  g.gain.linearRampToValueAtTime(vol,t+attack);
  g.gain.exponentialRampToValueAtTime(.001,t+dur);
  let node=osc;
  if(filter) {
    const f=c.createBiquadFilter();
    f.type='lowpass'; f.frequency.value=filter; f.Q.value=q;
    osc.connect(f); node=f;
  }
  node.connect(g); g.connect(sound.master);
  osc.start(t); osc.stop(t+dur+.05);
}

function noise(o) {
  const c=sound.enabled&&audio();
  if(!c) return;
  const {dur=.1,vol=.2,delay=0,f0=1200,f1=f0,type='bandpass',q=.8}=o;
  const t=c.currentTime+delay;
  const len=Math.ceil(c.sampleRate*dur);
  const buf=c.createBuffer(1,len,c.sampleRate),d=buf.getChannelData(0);
  for(let i=0;i<len;i++) d[i]=Math.random()*2-1;
  const src=c.createBufferSource(); src.buffer=buf;
  const f=c.createBiquadFilter(); f.type=type; f.Q.value=q;
  f.frequency.setValueAtTime(f0,t);
  if(f1!==f0) f.frequency.exponentialRampToValueAtTime(Math.max(40,f1),t+dur);
  const g=c.createGain();
  g.gain.setValueAtTime(vol,t);
  g.gain.exponentialRampToValueAtTime(.001,t+dur);
  src.connect(f); f.connect(g); g.connect(sound.master);
  src.start(t); src.stop(t+dur+.05);
}

const sfx={
  ding(){ if(typeof B3_SFX_NOTES!=='undefined') B3_SFX_NOTES.ding.forEach(n=>tone(n)); },
  select(){ tone({type:'square',f0:880,f1:1100,dur:.06,vol:.12}); },
  move(){ tone({type:'square',f0:600,dur:.04,vol:.08}); },
  intro(){ tone({type:'square',f0:330,dur:.12,vol:.2}); tone({type:'square',f0:330,dur:.12,vol:.2,delay:.14}); tone({type:'square',f0:494,f1:660,dur:.35,vol:.2,delay:.3}); noise({dur:.4,vol:.08,delay:.3,f0:300,f1:3000}); },
  slash(){ noise({dur:.18,vol:.22,f0:3000,f1:600,type:'bandpass',q:1.2}); },
  hitEnemy(){ noise({dur:.09,vol:.3,f0:900,f1:200,type:'lowpass'}); tone({type:'square',f0:200,f1:60,dur:.14,vol:.28}); },
  hitParty(){ noise({dur:.08,vol:.25,f0:700,f1:150,type:'lowpass'}); tone({type:'triangle',f0:140,f1:45,dur:.2,vol:.32}); },
  guard(){ tone({type:'triangle',f0:520,f1:780,dur:.12,vol:.18}); tone({type:'triangle',f0:780,dur:.16,vol:.14,delay:.1}); },
  heal(){ [523,659,784,1047].forEach((f,i)=>tone({type:'sine',f0:f,dur:.22,vol:.18,delay:i*.07})); },
  dance(){ [523,659,784,659,523,659,784,1047].forEach((f,i)=>tone({type:'square',f0:f,dur:.11,vol:.13,delay:i*.11})); [0,.22,.44,.66].forEach(d=>noise({dur:.06,vol:.08,delay:d,f0:5000,f1:7000})); },
  charge(){ tone({type:'sawtooth',f0:120,f1:900,dur:.9,vol:.14,filter:1800,sweep:'exp'}); tone({type:'sine',f0:240,f1:1800,dur:.9,vol:.1,delay:.05}); noise({dur:.9,vol:.05,f0:600,f1:5000,type:'bandpass',q:.6}); },
  laser(){ tone({type:'square',f0:2400,f1:300,dur:.25,vol:.22}); noise({dur:.3,vol:.3,f0:4000,f1:400,type:'bandpass',q:.5}); tone({type:'sawtooth',f0:90,f1:40,dur:.5,vol:.3,delay:.2,filter:500}); noise({dur:.5,vol:.25,delay:.2,f0:1200,f1:120,type:'lowpass'}); },
  whoosh(){ [0,.22,.44].forEach(d=>noise({dur:.2,vol:.16,delay:d,f0:600,f1:2600,type:'bandpass',q:1})); },
  boop(){ tone({type:'sine',f0:520,f1:980,dur:.08,vol:.22}); tone({type:'sine',f0:980,f1:720,dur:.16,vol:.18,delay:.08}); tone({type:'triangle',f0:1400,dur:.06,vol:.08,delay:.05}); },
  combo(){ [660,660,440,440,520,780,300,900].forEach((f,i)=>tone({type:'square',f0:f,dur:.07,vol:.12,delay:i*.13})); },
  fireball(){ noise({dur:.5,vol:.22,f0:300,f1:3000,type:'bandpass',q:.8}); tone({type:'sawtooth',f0:120,f1:60,dur:.5,vol:.18,filter:900}); tone({type:'square',f0:900,f1:200,dur:.2,vol:.14,delay:.45}); },
  tetris(){ [880,784,698,659,587,523,494,440].forEach((f,i)=>tone({type:'square',f0:f,dur:.08,vol:.1,delay:.3+i*.07})); },
  lineClear(){ tone({type:'triangle',f0:140,f1:50,dur:.25,vol:.3}); noise({dur:.15,vol:.2,f0:800,f1:150,type:'lowpass'}); [1047,1319,1568,2093].forEach((f,i)=>tone({type:'square',f0:f,dur:.1,vol:.12,delay:.2+i*.06})); },
  jumpWhistle(){ tone({type:'sine',f0:500,f1:1900,dur:.6,vol:.14,sweep:'linear'}); },
  // icfbanner1: the Capstone banner (every cut-in, engine/b3-stage.js): a rising rush, a low hit as the band lands, a bright three-note stab and a high ring
  banner(){ noise({dur:.26,vol:.2,f0:500,f1:6000,type:'bandpass',q:.9}); tone({type:'triangle',f0:110,f1:55,dur:.32,vol:.34,delay:.2}); noise({dur:.12,vol:.22,delay:.2,f0:1800,f1:300,type:'lowpass'}); [784,1175,1568].forEach((f,i)=>tone({type:'square',f0:f,dur:.16,vol:.12,delay:.22+i*.05})); tone({type:'sine',f0:2349,dur:.5,vol:.09,delay:.38}); },
  thud(){ tone({type:'triangle',f0:120,f1:40,dur:.3,vol:.34}); noise({dur:.2,vol:.25,f0:600,f1:120,type:'lowpass'}); },
  fanfare(){ [784,988,1175,1568].forEach((f,i)=>tone({type:'square',f0:f,dur:.12,vol:.14,delay:i*.1})); tone({type:'square',f0:1568,dur:.4,vol:.12,delay:.4}); },
  bonk(){ tone({type:'sine',f0:700,f1:180,dur:.14,vol:.26}); tone({type:'triangle',f0:260,dur:.2,vol:.14,delay:.06}); },
  splat(){ noise({dur:.35,vol:.3,f0:2500,f1:300,type:'bandpass',q:.5}); tone({type:'sine',f0:220,f1:70,dur:.3,vol:.2}); },
  levelChime(){ [1047,1319,1568,2093].forEach((f,i)=>tone({type:'triangle',f0:f,dur:.18,vol:.16,delay:i*.09})); [1568,2093].forEach((f,i)=>tone({type:'square',f0:f,dur:.35,vol:.1,delay:.4+i*.12})); tone({type:'sine',f0:2637,dur:.6,vol:.1,delay:.55}); noise({dur:.6,vol:.05,delay:.4,f0:5000,f1:7000}); },
  slideWhistle(){ tone({type:'sine',f0:400,f1:1600,dur:.45,vol:.14,sweep:'linear'}); tone({type:'sine',f0:1600,f1:300,dur:.5,vol:.14,delay:.5,sweep:'linear'}); },
  boing(){ tone({type:'triangle',f0:180,f1:520,dur:.09,vol:.2}); tone({type:'triangle',f0:520,f1:240,dur:.22,vol:.16,delay:.09}); tone({type:'sine',f0:240,f1:300,dur:.12,vol:.1,delay:.3}); },
  raspberry(){ tone({type:'sawtooth',f0:95,f1:70,dur:.55,vol:.22,filter:700,q:2}); noise({dur:.55,vol:.16,f0:400,f1:250,type:'bandpass',q:.7}); [0,.08,.16,.24,.32,.4].forEach(d=>tone({type:'square',f0:60,f1:50,dur:.05,vol:.1,delay:d})); },
  // whoopee1: Mega Whoopee-Cushion Trap's blast: a deep, punchy low brass note (two detuned saws through a low filter) with a rubber raspberry flutter and a soft thump
  tubaBlast(){ tone({type:'sawtooth',f0:62,f1:52,dur:.7,vol:.32,filter:520,q:3,attack:.02}); tone({type:'sawtooth',f0:93,f1:78,dur:.6,vol:.18,filter:700,q:2,attack:.02}); tone({type:'triangle',f0:120,f1:40,dur:.28,vol:.34}); noise({dur:.6,vol:.14,f0:380,f1:220,type:'bandpass',q:.8}); [0,.06,.12,.18,.24,.3,.36,.42].forEach(d=>tone({type:'square',f0:58,f1:46,dur:.045,vol:.1,delay:.05+d,filter:900})); },
  // sfxclips1: the file sfx/whoopeeFart.mp3 (data/sfx-clips.js) plays under this name; until it is made, or if it cannot load, the tuba blast is what plays
  whoopeeFart(){ sfx.tubaBlast(); },
  // gracefix1: sounds whose real file is made by ElevenLabs (data/sfx-clips.js); until the file exists these synthesized ones play
  violinScreech(){ [0,.35,.7,1.05,1.4].forEach((d,i)=>{ tone({type:'sawtooth',f0:640+i*90,f1:980+i*40,dur:.34,vol:.12,filter:3200,q:4,delay:d,attack:.03}); tone({type:'square',f0:660+i*95,f1:1010+i*40,dur:.3,vol:.05,delay:d+.02}); }); },
  glueSquirt(){ noise({dur:.5,vol:.14,f0:900,f1:300,type:'bandpass',q:.8}); tone({type:'sine',f0:260,f1:120,dur:.4,vol:.1}); [0,.09,.18].forEach(d=>tone({type:'triangle',f0:300,f1:150,dur:.07,vol:.08,delay:d})); },
  danceClap(){ noise({dur:.07,vol:.26,f0:1800,f1:900,type:'bandpass',q:.9}); noise({dur:.03,vol:.18,f0:3500,f1:2500,type:'highpass',q:.7}); },
  kickWhoosh(){ noise({dur:.28,vol:.16,f0:500,f1:3200,type:'bandpass',q:1}); noise({dur:.06,vol:.2,f0:1500,f1:800,type:'bandpass',q:.8,delay:.3}); },
  hipHit(){ tone({type:'sine',f0:150,f1:50,dur:.22,vol:.3}); noise({dur:.14,vol:.2,f0:2400,f1:1400,type:'bandpass',q:.8,delay:.02}); },
  hipBeat(){ [0,.67,1.33].forEach(d=>tone({type:'sine',f0:140,f1:50,dur:.2,vol:.26,delay:d})); [.33,1.0,1.67].forEach(d=>noise({dur:.12,vol:.18,f0:2400,f1:1400,type:'bandpass',q:.8,delay:d})); },
  scrunchieShimmer(){ [0,.09,.18,.27,.36,.45,.54].forEach((d,i)=>tone({type:'sine',f0:1200+i*170,f1:1500+i*170,dur:.35,vol:.07,delay:d})); tone({type:'sine',f0:2093,f1:2093,dur:.9,vol:.08,delay:.6}); },
  giggle(){ [0,.09,.18,.27,.36].forEach((d,i)=>tone({type:'square',f0:900+i*120,f1:1300+i*120,dur:.07,vol:.1,delay:d})); },
  stun(){ tone({type:'sine',f0:300,f1:220,dur:.35,vol:.18,sweep:'linear'}); tone({type:'sine',f0:450,f1:330,dur:.35,vol:.12,delay:.05,sweep:'linear'}); },
  sulk(){ tone({type:'sawtooth',f0:160,f1:90,dur:.45,vol:.12,filter:500}); },
  run(){ [700,600,500,400].forEach((f,i)=>tone({type:'square',f0:f,dur:.07,vol:.1,delay:i*.07})); },
  blocked(){ tone({type:'square',f0:220,f1:160,dur:.2,vol:.18}); },
  vapor(){ noise({dur:1.3,vol:.18,f0:800,f1:4000,type:'bandpass',q:.5}); tone({type:'sine',f0:260,f1:900,dur:1.2,vol:.1}); },
  win(){ [392,523,659,784].forEach((f,i)=>tone({type:'square',f0:f,dur:.15,vol:.16,delay:i*.12})); tone({type:'square',f0:1047,dur:.55,vol:.16,delay:.5}); tone({type:'triangle',f0:523,dur:.55,vol:.1,delay:.5}); },
  lose(){ [330,311,294,277].forEach((f,i)=>tone({type:'triangle',f0:f,dur:.4,vol:.16,delay:i*.3})); tone({type:'triangle',f0:262,f1:196,dur:1,vol:.14,delay:1.2}); },
  levelUp(){ [523,659,784,1047,1319].forEach((f,i)=>tone({type:'square',f0:f,dur:.12,vol:.14,delay:i*.08})); },
  grumpAttack(){ tone({type:'sawtooth',f0:70,f1:140,dur:.35,vol:.3,filter:400,q:4}); noise({dur:.3,vol:.14,f0:200,f1:900,type:'lowpass'}); tone({type:'sawtooth',f0:110,f1:60,dur:.25,vol:.2,delay:.3,filter:350}); },
  grumpHurt(){ tone({type:'sine',f0:330,f1:110,dur:.22,vol:.28}); noise({dur:.15,vol:.15,f0:1500,f1:300,type:'lowpass'}); tone({type:'sine',f0:180,f1:260,dur:.12,vol:.15,delay:.2}); },
  grumpTaunt(){ [90,120,90,150].forEach((f,i)=>tone({type:'sawtooth',f0:f,f1:f*1.3,dur:.14,vol:.16,delay:i*.13,filter:450,q:3})); },
  // Overworld and menu
  menuOpen(){ tone({type:'square',f0:660,f1:880,dur:.08,vol:.12}); tone({type:'square',f0:880,f1:1320,dur:.1,vol:.1,delay:.07}); },
  menuClose(){ tone({type:'square',f0:880,f1:660,dur:.08,vol:.12}); tone({type:'square',f0:660,f1:440,dur:.1,vol:.1,delay:.07}); },
  tab(){ tone({type:'square',f0:740,dur:.05,vol:.09}); },
  equip(){ tone({type:'square',f0:520,dur:.06,vol:.12}); tone({type:'triangle',f0:1040,f1:1560,dur:.18,vol:.14,delay:.06}); },
  unequip(){ tone({type:'square',f0:520,dur:.06,vol:.12}); tone({type:'triangle',f0:780,f1:520,dur:.16,vol:.12,delay:.06}); },
  nope(){ tone({type:'square',f0:200,f1:180,dur:.12,vol:.14}); tone({type:'square',f0:200,f1:160,dur:.14,vol:.14,delay:.13}); },
  coin(){ tone({type:'square',f0:988,dur:.07,vol:.12}); tone({type:'square',f0:1319,dur:.22,vol:.12,delay:.07}); tone({type:'triangle',f0:2637,dur:.12,vol:.05,delay:.07}); },
  sell(){ tone({type:'square',f0:1319,dur:.06,vol:.11}); tone({type:'square',f0:988,dur:.06,vol:.11,delay:.07}); tone({type:'square',f0:1319,dur:.18,vol:.11,delay:.14}); },
  pickup(){ [784,988,1319].forEach((f,i)=>tone({type:'square',f0:f,dur:.1,vol:.14,delay:i*.08})); tone({type:'triangle',f0:1568,dur:.3,vol:.12,delay:.26}); },
  talk(seed){ const f=380+(seed%7)*55; tone({type:'square',f0:f,f1:f*1.25,dur:.07,vol:.1}); tone({type:'square',f0:f*1.25,f1:f,dur:.07,vol:.08,delay:.08}); },
  text(seed){ const f=900+(seed%5)*120; tone({type:'square',f0:f,dur:.025,vol:.04}); },
  advance(){ tone({type:'square',f0:1000,f1:1300,dur:.05,vol:.08}); },
  look(){ tone({type:'triangle',f0:600,f1:900,dur:.09,vol:.1}); },
  travel(){ tone({type:'triangle',f0:440,f1:660,dur:.12,vol:.1}); tone({type:'triangle',f0:660,f1:880,dur:.16,vol:.08,delay:.1}); noise({dur:.25,vol:.05,f0:500,f1:1500,type:'bandpass',q:.8}); },
  doorIn(){ noise({dur:.18,vol:.12,f0:900,f1:300,type:'lowpass'}); tone({type:'triangle',f0:220,f1:110,dur:.2,vol:.18,delay:.05}); tone({type:'square',f0:330,f1:660,dur:.18,vol:.08,delay:.18}); },
  doorOut(){ tone({type:'square',f0:660,f1:330,dur:.16,vol:.08}); noise({dur:.2,vol:.12,f0:300,f1:1200,type:'lowpass',delay:.1}); tone({type:'triangle',f0:110,f1:180,dur:.18,vol:.14,delay:.14}); },
  fountain(){ [0,.09,.18,.27].forEach((d,i)=>noise({dur:.25,vol:.08,delay:d,f0:2500+i*600,f1:4000,type:'bandpass',q:2})); [659,784,988,1319,1568].forEach((f,i)=>tone({type:'sine',f0:f,dur:.3,vol:.14,delay:.2+i*.09})); },
  step(){ noise({dur:.04,vol:.035,f0:500,f1:250,type:'lowpass'}); },
  kiss(){ tone({type:'sine',f0:880,f1:1320,dur:.12,vol:.16}); tone({type:'sine',f0:1320,f1:1760,dur:.22,vol:.12,delay:.12}); [1568,1976,2349].forEach((f,i)=>tone({type:'triangle',f0:f,dur:.18,vol:.07,delay:.3+i*.07})); },
  bump(){ tone({type:'triangle',f0:140,f1:80,dur:.1,vol:.14}); noise({dur:.05,vol:.06,f0:400,f1:200,type:'lowpass'}); },
  allDoors(){ [523,659,784,1047,784,1047,1319].forEach((f,i)=>tone({type:'square',f0:f,dur:.14,vol:.14,delay:i*.11})); tone({type:'triangle',f0:1568,dur:.7,vol:.12,delay:.8}); },
  grumpDie(){ tone({type:'sawtooth',f0:200,f1:40,dur:1.2,vol:.22,filter:600}); [400,330,250,180].forEach((f,i)=>tone({type:'sine',f0:f,f1:f*.6,dur:.25,vol:.12,delay:i*.25})); }
};


// Justin's sound effects (engine/justin-moves.js)
Object.assign(sfx,{
  zap(){ noise({dur:.22,vol:.14,f0:3000,f1:900,type:'bandpass',q:1.5}); tone({type:'sawtooth',f0:1400,f1:200,dur:.18,vol:.1}); tone({type:'square',f0:90,f1:60,dur:.2,vol:.08,delay:.04}); },
  drill(){ for(let k=0;k<6;k++) tone({type:'sawtooth',f0:300+k*14,f1:520+k*14,dur:.07,vol:.07,delay:k*.075}); noise({dur:.5,vol:.05,f0:2000,f1:3200,type:'bandpass',q:2}); },
  sneeze(){ tone({type:'sawtooth',f0:300,f1:900,dur:.18,vol:.1}); noise({dur:.5,vol:.34,f0:1800,f1:300,type:'lowpass',delay:.2}); tone({type:'sawtooth',f0:700,f1:80,dur:.55,vol:.3,delay:.2,filter:1800}); tone({type:'square',f0:120,f1:40,dur:.6,vol:.28,delay:.22}); }
});
