'use strict';
// data/voice-cues.js (sfxclips1, 2026-12-02): a sound effect that belongs to a spoken line. The key is the voice and the exact words, the same key the clip is baked under:
// "<voice id>|<line>" (a battle shout of data/lines.js, or a dialogue line with its speaker's voice). The value is
//   cues  [{sfx, at, gain}]  sfx is an id of data/sfx-clips.js; at is seconds after the voice starts (0 or more), a negative number counts back from the end of the clip
//         (-0.3 is 0.3 s before it ends), or "end" (when the clip ends); gain is a share of the sound's own gain (default 1)
//   mute  true: the sound takes the place of the spoken clip. It applies only once every sound of the cue has loaded; until then (no file made yet, no signal) the spoken
//         clip plays as before, so a line is never silent. Leave mute out to play the sound together with the voice.
// A clip that is baked stays as it is; the cue is added when it plays, so changing a cue never needs a re-bake and never changes a baked line.
const VOICE_CUES={
  "rose|Pbbbbbt!":{"mute":true,"cues":[{"sfx":"raspberry","at":0}]}
};
