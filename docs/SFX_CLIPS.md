# Sound effects from ElevenLabs (sfxclips1, 2026-12-02)

Tom (2026-12-02, after Gemini explained the ElevenLabs sound-generation API): sound effects made by ElevenLabs must work **as a battle sound effect** and **as part of a voice clip**. First uses: the whoopee cushion fart of Rose's Mega Whoopee-Cushion Trap, and the raspberry of Supersonic Raspberry.

## Why not text to speech

The text-to-speech endpoint pronounces words, so "fart" or "raspberry" would be spoken by a voice. Sounds come from `POST /v1/sound-generation` (model `eleven_text_to_sound_v2`), which takes a description of the sound and returns audio. A physical description works better than the word ("a long, wet, rubbery squeal that rises and fades"), and the length must always be set (left blank, the API may add silence or repeats).

## The pieces

| Piece | File | What it does |
|---|---|---|
| Registry | `data/sfx-clips.js` (`SFX_CLIPS`) | One entry per sound: `v` (revision), `text` (the prompt), `secs`, `influence`, `gain`. Strict JSON after the `=`, because the generator reads it. |
| Files | `sfx/<id>.mp3`, `sfx/manifest.json` | Made by the generator, fetched by the game as `sfx/<id>.mp3?v=<rev>` after the first tap, decoded once, kept for the session. |
| Engine | `engine/sfx-clips.js` | Makes each registered id a sound of the `sfx` table (file when loaded, else the synthesized sound of that name), and plays voice cues. |
| Voice cues | `data/voice-cues.js` (`VOICE_CUES`) | Adds a registered sound to a spoken line. Key `"<voice id>|<exact line>"`. |
| Generator | `tools/sfx/sfxgen.py`, `.github/workflows/sfx-gen.yml` | Makes every sound whose file is missing or whose rev is higher than the made one; writes a CHANGES entry and a build; pushes to main. |
| Test | `python3 tools/sfx_test.py` | Registry, cues, generator against a stand-in, and the engine in a browser (404 fallback, file played, mute cue, cue times, `say`, `playClip`, `dvPlay`). |

## 1. As a battle sound effect

A registered id is also a name in the `sfx` table of `engine/audio.js` (a synthesized sound, the fallback; `tools/sfx_test.py` S1 fails if it is missing). So every existing way to play a sound plays the file:

- a move file's stage step `{do: "sfx", sfx: "<id>"}` (the Battle Guide's sound list shows it, `python3 tools/movebench/fxparams.py` rewrites that list),
- `b3Sfx('<id>')` in engine code, `sfx.<id>()` anywhere.

It plays on the effects bus (the FX volume setting, the sound on/off switch). Until the file is made, or if it cannot load, the synthesized sound of the same name plays, so nothing is ever silent. A file that fails to load is asked for again after 30 seconds.

Built in: `whoopeeFart` (blast beat of the Mega Whoopee-Cushion Trap, `engine/b3-whoopee.js`; the synthesized fallback is the old tuba blast) and `raspberry` (the old synthesized `raspberry` is the fallback).

## 2. As part of a voice clip

`data/voice-cues.js`: `"<voice>|<line>": {mute?, cues: [{sfx, at, gain?}]}`.

| Field | Meaning |
|---|---|
| `at` | Seconds after the voice starts (0 or more), a negative number counts back from the end of the clip (`-0.3` is 0.3 s before it ends), or `"end"`. |
| `gain` | Share of the sound's own `gain`, default 1. |
| `mute` | The sound takes the place of the spoken clip. It applies only once every sound of the cue has loaded; until then the spoken clip plays as before, so a line is never silent. Without `mute` the sound plays together with the voice. |

It works for battle shouts (`say` in `engine/speech.js`: baked clips, clip parts, dialogue clips, and speech synthesis when nothing is baked) and for dialogue pages and shop notes (`dvPlay` in `engine/dialog-voice.js`, keyed by the speaker's voice id and the page's exact text). A baked clip is never changed: the cue is added when it plays, so a cue never needs a re-bake and never silences a baked line. A line that Tom records or generates later keeps its cue.

Built in: `rose|Pbbbbbt!` (Supersonic Raspberry's line, no baked clip yet) is `mute` with the `raspberry` sound at 0. Speech synthesis said "pbbbbt" before; now the real sound plays once its file exists.

A sound that is only a voice-library clip (a line recorded as a sound effect, like Nara's barks) still works the old way: Voice Library takes of kind `sfx` (`tools/voice-library/voicetake.py`).

## Adding a sound

1. Add an entry to `data/sfx-clips.js` (id: letters, digits, `_`; start with a letter) and a synthesized sound of the same name to the `sfx` table of `engine/audio.js` (it can call another one, as `whoopeeFart` does).
2. Use it: a stage step, `b3Sfx`, or a cue in `data/voice-cues.js`.
3. `python3 tools/movebench/fxparams.py` (the Battle Guide list), `python3 tools/sfx_test.py`.
4. Make the file: the `sfx-gen` Action (below). Changing a sound's text means raising its `v`.

## Making the files (paid, about a few cents)

ElevenLabs lists sound effects at 20 to 40 credits per second when the length is set; `sfxgen.py` plans with 40. The two first sounds are about 3 seconds, so about 130 credits at most. The job needs the repo secret `ELEVENLABS_API_KEY` (already there for voices) and logs its spend to `data/costs.json` (costs2). It runs only by hand from the Actions tab (`sfx-gen`, `dry_run` true by default) or on a push whose message starts `sfx: generate` and that changes `data/sfx-clips.js`. Tom approved the first paid run on 2026-12-02 ("generate whatever you need to generate from 11 labs"), so a session made the first two sounds itself; later paid runs are Tom's tap unless he says otherwise. Tip: ElevenLabs refuses a prompt it reads as a terms violation (HTTP 403); reword by the smallest change (the raspberry's "A little kid" became "A person") and raise `v`. Dry run by hand: `python3 -I tools/sfx/sfxgen.py --dry-run`.
