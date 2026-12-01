# Move files: a move made of parts (movefile1, 2026-11-30)

Tom (2026-11-30): "A move is a timeline of parts, not one video." This is the format of that timeline. It is one more section of the move's spec file, not a second format and not a new page: `data/moves/move-<slug>.json`, `live.assembly`, checked by `tools/movebench/schema.py` (`check_assembly`), bundled into `data/move-specs.js`, played by the stage layer (`engine/b3-stage.js`, `b3gPlan` and `b3gPlay`), read by `engine/b3-spec.js` (`msAssemblyRow`). Tom's four rules for it:

1. Body clips are ONE action each, 1.5 to 3 seconds, starting and ending on the character's start picture. Never play two body clips back to back in view: join at the standing pose or hide the join behind a dash, a flash or a cut-in.
2. Every named move gets its own signature single-action clips that visibly show that move. No generic "strike_light" clips for a named move.
3. Thrown, shared and bouncing things, effects, damage and freezes are drawn by the engine from the move file, never by a video (the "A thing that leaves the hand is drawn by the game" rule of CLAUDE.md).
4. No studio page and no editor yet: the Battle Guide's Move Workbench plays it and lists its parts; the file is written by hand.

## The section

```
"assembly": {
  "assembling": true,            // stand-ins in the Workbench and the Battle Lab for what is not made yet
  "budget": 2.4,                 // seconds the move is meant to run (the stand-ins' total)
  "parts": [ {id, clip, budget, at, plays, start, marks, cut, reverse} ... ],
  "timing": {approach, approachSec, returnSec, gap, hits: [moment, ...]},
  "stage": {steps, setpiece, objects}   // exactly the move's own stage section (docs: claude/move-staging-plan.md)
}
```

| Track (Tom's words) | Where it is in the file |
|---|---|
| Body video clips | `parts`, in play order. `clip` is a baked clip name (`data/clips/<clip>.js`), `at` is `home` (where the member stands) or `target` (at the monster), `plays` repeats the part (2 for a whack that hits twice, at most 4), `start` is the earliest second the part may begin (a gap before it for a cut-in), `marks` name moments of the clip (`{"f": 0.45}` is 45 percent of the clip), `budget` is how long the stand-in lasts |
| Sprite movement | `timing.approach: "run"` with `approachSec` and `returnSec`: the member crosses to the monster before the first part that is `at: target`, and back after the last. Parts `at: home` never move her |
| Screen effects, cut-in | stage steps `dim`, `flash`, `shake`, `words`, and `cutin` (a banded still of the character with words, `asset`, `text`, `dur`, `color`) |
| Prop movement | stage step `fly` from `hand` (or `prev_target`: where the last hit landed) to `target`, with `for_hit` naming which hit it belongs to, so a thing that ricochets lands on the monster of THAT hit |
| Effects | stage steps `pop` (a still picture), `sfx`, `words`, `foe`, `glow`, the library effects of the move's `effects` section |
| Hit and freeze markers | `timing.hits`: the moment of each hit (seconds, a part's mark such as `whack.hit` and `whack.hit#2` for the second play, or `{step, plus}`); step `freeze` (`ms`, `for_hit`) holds the picture for that long at 24 frames a second |

A moment (`at`) is a number of seconds, a name (`<part id>.<mark>`, `<part id>.<mark>#<n>` for the nth play, a step `id`), or `{step|mark, plus}`.

`reverse: true` (ownclips1) plays the part's clip backward, last picture to first, each held as long as it was held going forward: Just One Lick puts the lollipop away by playing the pocket clip in reverse. A part at `home` may come after the parts at the monster: it plays after the run home. Several parts may name the same clip.

## What plays when

- The real game plays the assembly only when every clip and every still of it is baked. Until then it plays the move's own `body` section exactly as before (`msStageRow` returns the plain row), so a move whose clips are not made yet never shows a hole.
- The Move Workbench and the Battle Lab ("See it in a fight") play the assembly with stand-ins for what is not made: a part is a pause of its `budget` (the member keeps her idle video), a still is a pink box, and the page says PINK BOXES ARE NOT FINAL.
- Take the `assembly` section out of the file and the move is the move it was (the test checks it).

## Making the parts

Each clip is a Wan 3.0 job in `tools/art-library/wangen-jobs.json` named like the clip with dashes (`rose_jol_lick` is `rose-jol-lick`), with `bake` (the speed it plays at) and `wire: {"stage": {"move": "<skill id>"}}` (`wanstage.wire_stage` accepts a clip named by `assembly.parts`). Each still is a `stage-<owner>-<name>` image job with a `stage` key. The Move Workbench lists the parts of the move with their prompts (`data/guide-anims.json` `parts` and `stills`, built by `node tools/guidegen/build_map.js`). Tom makes them from the board card with Generate all N videos. Prompts follow the approved Boop pattern in CLAUDE.md (a clip's prompt says its one action once, in words that can be drawn, and ends in the held starting stance; a thing thrown is not in the video).

## The two first moves

| Move | Parts | Timeline | Hits |
|---|---|---|---|
| Just One Lick (Rose, Basic, 2.4 s of stand-ins, about 2.7 s in the Workbench) | `lick` (home), `whack` (at the monster, played twice) | pocket and lick, run in .2 s, whack, whack, run home .2 s | 2, at the two whack marks; each with a freeze, a sugar burst and a knock; the words with the second |
| Don't Tell Mom (Rose, Capstone, about 7.1 s) | `bite`, `fling`, `guilty` (all home) | five acts: the bite and a shiver (dim, charge sound), the cut-in banner, one fling, six ricochets of one sprinkle scoop from monster to monster, a bigger last hit with a flash and a rain, a guilty smile with SHHH | 6, one each time the scoop lands, a longer freeze on the sixth |

Stills they need: `rose/sugarburst`, `rose/scoop`, `rose/dtmcutin` (jobs `stage-rose-sugarburst`, `stage-rose-scoop`, `stage-rose-dtmcutin`). Clips: `rose_jol_lick`, `rose_jol_whack`, `rose_dtm_bite`, `rose_dtm_fling`, `rose_dtm_guilty`.

## Tests

`python3 -I tools/movebench/assembly_test.py` (both moves play, the order and number of hits, the freezes, the cut-in, the fallback, the Workbench's parts section, pictures in both orientations in `tools/shots/movebench/`), `python3 -I tools/movebench/spec_test.py` (the schema), `python3 -I tools/movebench/golden_test.py` (every other move plays as before).
