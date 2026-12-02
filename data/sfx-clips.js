'use strict';
// data/sfx-clips.js (sfxclips1, 2026-12-02): the sound effects made by the ElevenLabs sound-generation API (sfx/<id>.mp3). Tom asked for these to work both as a battle
// sound effect and as part of a voice clip (docs/SFX_CLIPS.md). The id is also the name of a synthesized sound in the `sfx` table of engine/audio.js: until the file is
// made (or when it cannot load) that synthesized sound plays, so nothing is ever silent. A battle step plays one with {do:'sfx', sfx:'<id>'}; a spoken line gets one added
// with an entry in data/voice-cues.js.
//   v          revision of the sound; raise it when the prompt changes (it is the ?v= of the file and the generator makes any id whose sfx/manifest.json rev is lower)
//   text       what ElevenLabs is asked for (physical description of the sound works better than the word for it; say "no speech" and "no music")
//   secs       length asked for, 0.5 to 22 (always set it: left blank the API may add silence or repeats)
//   influence  prompt influence 0 to 1 (higher follows the text more strictly)
//   gain       loudness of the file in the game, 1 as made
// Keep this file strict JSON after the "=" (tools/sfx/sfxgen.py reads it).
const SFX_CLIPS={
  "whoopeeFart":{"v":1,"text":"A single loud, comical whoopee cushion fart: a long, wet, rubbery squeal that rises, wobbles and fades out. Cartoon sound effect, dry recording, no speech, no music.","secs":2,"influence":0.6,"gain":1},
  "raspberry":{"v":1,"text":"A little kid blowing a loud, wet raspberry with lips and tongue: a short, comical, sputtering buzz that trails off. Cartoon sound effect, dry recording, no words, no music.","secs":1.2,"influence":0.6,"gain":1}
};
