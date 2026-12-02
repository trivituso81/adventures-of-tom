# sfxclips1 (2026-12-02): ElevenLabs sound effects, built and what is open

Card c-sfx1. Facts, design and how to add a sound: docs/SFX_CLIPS.md. Tests: `python3 tools/sfx_test.py`.

## Built (shipped as sfx1)
- Registry `data/sfx-clips.js`, engine `engine/sfx-clips.js`, voice cues `data/voice-cues.js`, generator `tools/sfx/sfxgen.py`, Action `sfx-gen`.
- A registered id is a name of the `sfx` table in `engine/audio.js` (the synthesized fallback). A stage step `{do:'sfx', sfx:'<id>'}`, `b3Sfx` and `sfx.<id>()` play the file when loaded.
- `engine/music.js` wraps `playClip` (ducks the music under a clip) and now passes the `cues` argument through. Any new wrapper of `playClip` or `say` must pass every argument on (the test E10 caught this one).
- `whoopeeFart` plays at the blast of the Mega Whoopee-Cushion Trap (`engine/b3-whoopee.js`). `rose|Pbbbbbt!` is a mute cue for `raspberry` (the line has no baked clip; speech synthesis said it).

## Open (card c-sfx2)
1. The files are not made: no `sfx/*.mp3` exists, so the game plays the synthesized fallbacks. The first paid run is Tom's tap. A session never runs `sfx-gen` for real.
2. Tom has no tap for it yet: add a board button like `vgen` (card field `sfx: {ids}`, commit `board: sgen <card id>`), workflow trigger on that message, result written on the card. Pattern: `board.html` voiceboard1 block, `tools/voice-learn/voiceboard.py`, `tools/voiceboard_test.py`, `tools/board_sync.py` (a paid-run card is never started at night: add `sgen` next to `vgen`).
3. After the files exist: a Tom play card (ask play) "Hear the whoopee fart and the raspberry" with `jump` to Rose's moves in a fight; Tom judges how they sound. Tune by changing the entry's `text` and raising `v` (one change per try, the smallest-change rule), never by a new method.
4. Not covered on purpose: the Voice Library and Script Editor do not show cues; Tom's own recorded or generated clip of `Pbbbbbt!` would keep the cue (set `mute` false there if the voice should play too).
