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
  "whoopeeFart":{"v": 1, "text": "A single loud, comical whoopee cushion fart: a long, wet, rubbery squeal that rises, wobbles and fades out. Cartoon sound effect, dry recording, no speech, no music.", "secs": 2, "influence": 0.6, "gain": 1},
  "raspberry":{"v": 2, "text": "A person blowing a loud, wet raspberry with lips and tongue: a short, comical, sputtering buzz that trails off. Cartoon sound effect, dry recording, no words, no music.", "secs": 1.2, "influence": 0.6, "gain": 1},
  "violinScreech":{"v": 1, "text": "An amateur beginner violinist drawing a bow across an open string: a scratchy, squeaky, out-of-tune screech that wobbles, cracks and squeals, like a child with six lessons. Solo violin, dry recording, comedic, no melody, no speech, no other instruments.", "secs": 3.5, "influence": 0.55, "gain": 1},
  "glueSquirt":{"v": 1, "text": "A hot glue gun squirting a long, wet, sticky stream: a soft hissing squirt with a gooey wet squelch, short and cartoonish. Dry recording, no speech, no music.", "secs": 1.2, "influence": 0.6, "gain": 1},
  "danceClap":{"v": 1, "text": "A single crisp, sharp, dry hand clap in a dance studio. One clap only, tight, no echo, no speech, no music.", "secs": 0.6, "influence": 0.7, "gain": 1},
  "kickWhoosh":{"v": 1, "text": "A fast high dance kick: a quick whoosh of air followed by a short leather shoe sole slap. Dry sound effect, no speech, no music.", "secs": 0.9, "influence": 0.6, "gain": 1},
  "hipHit":{"v": 1, "text": "A hip hop beat hit: a punchy kick drum and a crisp snare together with a tiny vinyl scratch, one short beat. Dry sound effect, no speech.", "secs": 0.8, "influence": 0.6, "gain": 1},
  "hipBeat":{"v": 1, "text": "A two second boom bap hip hop drum groove at 90 beats per minute: kick, snare, hi-hat, dry, no melody, no speech, no vocals.", "secs": 2.0, "influence": 0.6, "gain": 0.8},
  "scrunchieShimmer":{"v": 1, "text": "A gentle magical shimmer: a soft rising glissando of tiny glass bells and sparkles that fades gracefully, bright and sweet, finishing with one soft chime. No speech, no music melody.", "secs": 2.0, "influence": 0.55, "gain": 1}
};
