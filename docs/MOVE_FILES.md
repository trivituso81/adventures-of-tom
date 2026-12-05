# Move files: a move made of parts (movefile1, 2026-11-30)

Tom (2026-11-30): "A move is a timeline of parts, not one video." This is the format of that timeline. It is one more section of the move's spec file, not a second format and not a new page: `data/moves/move-<slug>.json`, `live.assembly`, checked by `tools/movebench/schema.py` (`check_assembly`), bundled into `data/move-specs.js`, played by the stage layer (`engine/b3-stage.js`, `b3gPlan` and `b3gPlay`), read by `engine/b3-spec.js` (`msAssemblyRow`). Tom's four rules for it:

1. Body clips are ONE action each, 1.5 to 3 seconds, starting and ending on the character's start picture. Never play two body clips back to back in view: join at the standing pose or hide the join behind a dash, a flash or a cut-in.
2. Every named move gets its own signature single-action clips that visibly show that move. No generic "strike_light" clips for a named move.
3. Thrown, shared and bouncing things, effects, damage and freezes are drawn by the engine from the move file, never by a video (the "A thing that leaves the hand is drawn by the game" rule of CLAUDE.md).
4. No studio page: the editor is the Build tab of the Battle Guide's Move Workbench (docs/BATTLE_GUIDE.md "The Build tab: one flow"): Plan, Pictures, Videos and Assemble write this section. Every other animation (a standard pose, a monster's attack, a move with no plan) is the same tab as a plan of one part, and its file stays as it is until a plan with more parts is approved for it.

## The section

```
"assembly": {
  "assembling": true,            // stand-ins in the Workbench and the Battle Lab for what is not made yet
  "budget": 2.4,                 // seconds the move is meant to run (the stand-ins' total)
  "parts": [ {id, clip, budget, at, plays, start, marks, cut, reverse, action, first, last, make, reuse, edited} ... ],
  "plan": {approved, by, drafted, note, engine},   // partsflow1: the Build tab's plan step (never read by the game)
  "pictures": [ {id, who, holds, hand, other_hand, file} ... ],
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
| Flavour and size (nerdstoss1) | a `pop` or `fly` step may carry `tint` (a colour like `#a56bff`: the picture's own light and dark are kept and its colour is replaced, so one grey Nerd is a purple, pink and yellow one) and `scale` (a share of the object's size); `if_target_has` / `unless_target_has` (status ids) run a step only when the monster of its `for_hit` has one of them, or none (Nerds Toss: a bigger gold pop on a Toasty or Dazzled monster) |
| Speech (nerdstoss1) | stage step `say` with `kind`: the mover says that line of `data/lines.js` (baked clip if its text is the same, else speech synthesis) |
| Points on the body (nerdstoss1) | `stage.anchors`: up to 8 names, each `[rows left of the middle, rows above the feet]` like `body.hand`; a step names one in `on` (the box in Rose's hands, the pocket) |
| A guest (candystagea) | `stage.guests`: another person who stands beside the mover for part of a move (Ms. Cathy), `{name, dx, dy, rows, hand, sparkle, sparkle_scale, tint}` (`dx` and `dy` are pixels from the mover's feet, `rows` the height her baked clips were cut at, `hand` where her clip holds the thing she throws, `[rows right of her middle, rows above her feet]`). Step `guest` with `op`: `arrive` (a warm sparkle, then she stands in the back layer, behind the party), `play` (one of her baked clips, with `cut`, `speed` and `face`: an anchor she turns toward, her clips face right), `sparkle` (hides a join between two videos that do not end and start on the same pose) and `leave`. She is not a party member: the rules never see her. Anchors `guest` and `guest_hand` name her middle and her hand. The move plays only when her clips are baked |
| A step that needs the buff to land (candystagea) | step `status`: the rules beat that shows a status landing (the up arrow and name on the member who got it) is held back and shown at this step instead of at the start of the move; `carrier` (anchor, `foe` and `glow` target) is who got it; a step with `if_carrier: true` runs only when someone did. `say` may carry `who` (another speaker of `data/lines.js`) |
| A thing cut from Tom's own video (candystagea) | an object with `video` (a note of the file and frame) instead of an Art Library `entry`: baked with `tools/clip-bake/bake_stage.py` from a frame of his video (`art/raw/stage/`), so nothing is generated |
| Capstone screen (candystageb) | stage step `spot` (a warm spotlight on the mover: `amount` 0 to .95, `in`; `amount: 0` puts it out), `sprinkles` (`n` up to 120 rainbow bars falling across the whole screen over `dur` s) and `music` (`track`: a Music Library id, played like a jingle for its length; a track with no mp3 yet plays nothing; `stop: true` ends it). The set piece's `dur` (3 to 10) sets how long the move runs |
| The sundae show (icfinisher1, `engine/b3-sundae.js`; it draws PICTURES only: stage objects `rose/icfvanilla`, `icfstrawberry`, `icfchocolate`, `icfmint`, `icfbday`, `icfcone`, `icfsplat`) | steps `cam` (`zoom` 1 to 1.5 about the mover, or about the monsters with `on: targets`, over `in` s; `tug` up to 48 px over `dur`; the zoom about the monsters is held back so the top of every stack stays on screen), `stepout` (`px`: the mover slides out of the line; 0 slides home), `wash` (`rgb`, `amount`: a colour wash over the sky), `launch` (`from` an anchor: the five scoop pictures streak off the top), `shadow` (`grow`; `for_hit` and `big: true` for the one under the cone), `scoop` (`flavor`, `for_hit`, `dur` of the fall, `shout` the count: it lands on its monster's stack and stays), `conehat` (`for_hit`, `dur`) and `detonate` (`shout`). `foe` with `react: squash` may name `sy`, `sx`, `dy` and `dur` (how flat, how wide, how far down, how long the spring back takes); `shake` an `axis`; `cutin` `story: true` (storybook lettering, a bust inside the band); `dim` `solo: true`; `spot` an `rgb`. `timing.spark: false` turns off the orange damage burst and the monster's white flash for the move's hits; `timing.popScale` is the size of each hit's number (first and last, or one per hit). An object may be painted on a flat colour other than magenta (`bg: flat`, the corners say which), at its own `px`, in its own Library `group` |
| Effects | stage steps `pop` (a still picture), `sfx`, `words`, `foe`, `glow`, the library effects of the move's `effects` section |
| Hit and freeze markers | `timing.hits`: the moment of each hit (seconds, a part's mark such as `whack.hit` and `whack.hit#2` for the second play, or `{step, plus}`); step `freeze` (`ms`, `for_hit`) holds the picture for that long at 24 frames a second |

A moment (`at`) is a number of seconds, a name (`<part id>.<mark>`, `<part id>.<mark>#<n>` for the nth play, a step `id`), or `{step|mark, plus}`.

`reverse: true` (ownclips1) plays the part's clip backward, last picture to first, each held as long as it was held going forward: Just One Lick puts the lollipop away by playing the pocket clip in reverse. A part at `home` may come after the parts at the monster: it plays after the run home. Several parts may name the same clip.

## The plan fields and the length limits (partsflow1, 2026-12-01)

The Build tab of the Move Workbench keeps its plan in the same `assembly` section; the game never reads these fields (the schema checks them, `check_plan` and `check_pictures` in `tools/movebench/schema.py`):

| Field | Meaning |
|---|---|
| `assembly.plan` | `{approved: <ISO time or null>, by: "tom", drafted, note, engine}`. Approve plan writes `approved`. An edit to a part clears it and marks that part `edited`; approving again clears the marks. `engine` lists up to 6 lines of what the game draws by itself; `note` is the plan writer's note. |
| `assembly.pictures[]` | `{id, who, holds, hand: near or far or none, other_hand, file}`. `hero` is the character's standard picture and always exists. A hand is named by position (near is the one closest to the viewer), never left or right. |
| `parts[].action` | The one action of the part in plain words, as approved. |
| `parts[].first`, `last` | Picture ids the part starts and ends on (same size and place, rule 6 of "Clip pictures"). |
| `parts[].make` | `{seconds, model}`: what to ask the video model for (later phases). |
| `parts[].reuse` | The id of an earlier part whose video this part plays again (the put-away is the take-out played backward: `reuse` plus `reverse`). |
| `parts[].edited` | ISO time of a change after approval. |
| `assembly.settings` | partsflow2: `{picture: {...}, video: {...}}`, this move's own picture and video settings, only the values that differ from the character's and the defaults (`data/guide-defaults.json`). Looked up part, move, character, defaults. |
| `parts[].settings` | partsflow2: this part's own video settings (phase 3 reads them). |
| `parts[].join` | partsflow3: `{to_next: stand|hidden|jump, px, checked}`, written when a take of the part is used. `stand` the part ends on the picture the next one starts on, `hidden` the next part is somewhere else so a run is drawn between them, `jump` neither (px is the distance). Phase 4 reads it. |
| `parts[].speed` | partsflow4: how fast the part plays, 0.25 to 13 (reservecard1: was 4; a part played faster than 4x is baked with enough pictures to keep 8 a second after the speed), 1 (no field) is the clip as it was baked. The engine holds every picture 1/speed as long (`b3cSpeed` in `engine/b3-clips.js`; same pictures, no video, no rebake). A clip already in the game keeps the speed it was baked at, so a speed here multiplies it. Replaces a per-move speed. |
| `parts[].smooth` | partsflow4: true when Tom tapped Smoother (free) on a part slowed until its pictures look choppy (under 12 a second). When Finished reaches the game the move-apply Action cuts that clip again at every picture from the video it came from (`tools/guidegen/recut.py`); no new video, about twice the phone memory. A clip it cannot cut the same way again is left alone. |
| `parts[].pad` | reservecard1: seconds the part holds on its last picture before the next part starts (0 to 0.5; no field means 0.12). Reserve Card Flex sets 0 so its seven states meet exactly. |
| `parts[].lipsync` | reservecard1: `{line:"<voice>\|<text>", sec, hold, toggle}`. The part is two still pictures (closed, open) that the engine alternates while the line plays, ending closed (`b3cLip` in `engine/b3-clips.js`). A baked line is read once at bake by `tools/clip-bake/lipsync_env.py` into `data/lipsync.js` (an amplitude envelope, 50 ms steps); with speech synthesis or no entry the mouth toggles every `toggle` seconds. The part lasts `max(hold, sec of the line)`. No video, no cost. |
| `parts[].lipsync.windows` | zoneone1: `[[start, end], ...]` seconds from the part's start: the open picture shows in each window and the closed one everywhere else, ending closed. Used when no baked line's envelope exists (an envelope takes over once a line is baked). Zone One Blockade has four. |
| `parts[].lipsync.skip` | studiowire1: seconds (0 to 4) of the line already spoken when this part starts: the mouth timeline begins `skip` seconds into the line (`b3cLipFrom`). Overhead-Bin Bag Bash says its line from 0.15 s, the hold starts at 0.98 s, so `skip` is 0.83. |
| `parts[].talk` | studiowire1: `{clip, line, at, sec, toggle}`. A moving part that shares a line with a later hold: `clip` is a copy of the part baked from a mouth-open video (same frames, same size), `line` the voice line, `at` the second of the move the line starts, `sec` and `toggle` as in `lipsync`. While the line's envelope is open the engine draws each picture from `clip` instead (`b3cTalk`); a picture with no open copy stays closed. No video, no cost beyond making the mouth-open copy. |
| stage step `roll`, more fields | studiowire1: `front: true` draws the object in front of the people (the front layer, `b3gDrawFront`) instead of behind them; `pivot: "front"` turns it about its front bottom corner (the one nearest the monsters) instead of its foot, `rot` is then the tumble toward the monsters; `to: <anchor>` (with `target_near`, the edge of the monster nearest the family) makes a key's `x` a percent string (`"74%"`) of the distance from the resting place to that anchor, worked out when the step runs; keys may also carry `sx` and `sy` (0.2 to 3, a squash). The one new field of the Bag Bash wiring is `pivot`. |
| stage object `bg: "alpha"` | studiowire1: a prop picture that is already transparent (`bake_stage.py --bg alpha`); no keying. |
| `timing.forward` | zoneone1: with `approach: "run"`, pixels (4 to 120) the member stops in front of her own home spot; the strike slot is then "forward of home", not the monster. `timing.tailSec` (0 to 0.5) holds the last picture after the run home, `timing.settle` (0 to 0.15) is the wait after the last step (no field: 0.1 or 0.15). |
| stage step `roll` | zoneone1: `{at, do:"roll", asset, rest:[x,y] (rows from the mover's feet), keys:[{t,x,y,rot,a,ease}]}`: a stage object that rolls on the ground line behind the people, with keys in pixels, degrees and alpha around its resting place, rotating about its foot (`b3gDrawRolls`). A `lasting` entry's `enter.delay` (0 to 4 s) holds back its entrance. |
| `assembly.pictures[].height` | partsflow2: where the held thing sits, in plain words (default "at chest height, in front of the body"); fills the prop picture prompt's `{HEIGHT}`. |

Lengths (Tom 2026-12-01, extended to four Core Skills by battle spec v12.1 on 12-03): **Basic 4 s; Skill 1 and Skill 2 5 s; Skill 3 and Skill 4 7 s; Capstone the 1 s banner, then 10 s.** They are targets as well as limits (Tom 12-01 11:17; the one table is `claude/animation-studio.md` section 4). The planner below still holds the 12-01 table (first skill 5, second skill 7, no third or fourth) until card c-studiolen1 ships. The Workbench's length bar and the Build tab's bar turn yellow over it; nothing is cut or blocked. `plan_length` in `tools/guidegen/plan.py` is the planned length: every part's seconds times its plays, plus 0.4 s when any part is at the monster. The old 2 to 3, 3 to 4, 4 to 5 and 6 to 8 s ladder is gone.

## What plays when

- The real game plays the assembly only when every clip and every still of it is baked. Until then it plays the move's own `body` section exactly as before (`msStageRow` returns the plain row), so a move whose clips are not made yet never shows a hole.
- The Move Workbench and the Battle Lab ("See it in a fight") play the assembly with stand-ins for what is not made: a part is a pause of its `budget` (the member keeps her idle video), a still is a pink box, and the page says PINK BOXES ARE NOT FINAL.
- Take the `assembly` section out of the file and the move is the move it was (the test checks it).

## Making the parts

Each clip is a Wan 3.0 job in `tools/art-library/wangen-jobs.json` named like the clip with dashes (`rose_jol_lick` is `rose-jol-lick`), with `bake` (the speed it plays at) and `wire: {"stage": {"move": "<skill id>"}}` (`wanstage.wire_stage` accepts a clip named by `assembly.parts`). Each still is a `stage-<owner>-<name>` image job with a `stage` key. The Move Workbench lists the parts of the move with their prompts (`data/guide-anims.json` `parts` and `stills`, built by `node tools/guidegen/build_map.js`). Tom makes them from the board card with Generate all N videos. Prompts follow the approved Boop pattern in CLAUDE.md (a clip's prompt says its one action once, in words that can be drawn, and ends in the held starting stance; a thing thrown is not in the video).

## The two first moves

| Move | Parts | Timeline | Hits |
|---|---|---|---|
| Overhead-Bin Bag Bash (Tom, Skill 2, exactly 5.00 s; studiowire1) | `brace`, `shove` (release mark picture 16 at 0.92 s), `hold` (two mouth stills), `settle`; all home, from lossless studio clips, no run in or home | brace 0.00 to 0.50 (pad to 0.60), shove 0.60 to 0.98, hold to 4.35, settle to 5.00; the bag drops 0.15 to 0.50, stands to 0.92, slides to the monster and hits at 1.30, tumbles and fades by 2.10 | 1, at 1.30 s: freeze 80 ms, knock 18 px, thud, shake |
| Just One Lick (Rose, Basic, 2.4 s of stand-ins, about 2.7 s in the Workbench) | `lick` (home), `whack` (at the monster, played twice) | pocket and lick, run in .2 s, whack, whack, run home .2 s | 2, at the two whack marks; each with a freeze, a sugar burst and a knock; the words with the second |
| Ice Cream Fling (Rose, Capstone, about 7.55 s: Tom's work order of 12-01 plus a banner that stays 1.5 s; icfinisher1, icfbanner1) | `take`, `announce` (two cuts of the take-out video), `fling`, `coneto` (two cuts of the fling video); all home, from Tom's own videos, speeds unchanged; the held scoops are coloured by the game | a diagonal cut-in (proud Rose, ICE CREAM FLING), dusk over the others, a pink spotlight, a step out and a 1.35 camera, "Ice cream for EVERYBODY!", at the release a 40 px whip, a cream flash and five scoop pictures off the top, the enemy cam with a pink sky wash and shadows, five scoop pictures that squash the monster and stack on its head, a 450 ms pause, the giant upside-down cone jams over the stack, "...and the cone!", everything bursts, lights and camera fade and Rose slides home | 6: five scoops 250 ms apart (50 ms freeze, squash, splat, a count that steps up, a number on the front shoulder growing 1.0 to 1.3), then the cone (white flash, 130 ms freeze, big squash, 16 px shake, 1.5 number) |

Stills they need: `rose/sugarburst`, and for Ice Cream Fling `rose/cone` (cut from Tom's fling video by `tools/clip-bake/cut_icecream.py`), `rose/proud` (the cut-in bust, cut from his proud video) and the seven `rose/icf*` pictures from the Art Library (group Battle VFX - Rose Ice Cream Fling). The held scoops' colours: `tools/clip-bake/tint_scoops.py` writes `data/clips/rose-ic-tint.js`. Clips: `rose_jol_lick`, `rose_jol_whack`, `rose_jol_pull`, `rose_ic_take`, `rose_ic_fling`, `rose_ic_proud`.

## Tests

`python3 -I tools/movebench/assembly_test.py` (both moves play, the order and number of hits, the freezes, the cut-in, the fallback, the Workbench's parts section, pictures in both orientations in `tools/shots/movebench/`), `python3 -I tools/movebench/spec_test.py` (the schema), `python3 -I tools/movebench/golden_test.py` (every other move plays as before).

`python3 -I tools/movebench/bagbash_test.py` and `bagbash_pinhole_test.py` (Overhead-Bin Bag Bash: part seconds, 5.00 s total, release, hit and line times, the talk views, the bag's keys, picture counts, packed sizes, joins at 0.95, no pinholes; frames written to `tools/shots/bagbash/`, not kept by git).

## `assembly.later` and the `heart` step (cozyrosie2)

A move with a `later` op (its second half plays at the start of the mover's next turn) can give that half its own timeline: `assembly.later` has the same shape as `assembly` (`parts`, `timing`, `stage`). The game plays it when every clip of it is baked (`msLaterRow`); the hits of that group are the `timing.hits`. One level only: no `later` inside a `later`. Steps may use the anchor `most_hurt` (the family member with the lowest HP share, the heal's pick) and the step `heart` (`from`, `to`, `dur`, `arc`, `h`: a heart the game draws, no picture). Examples: `data/moves/move-pocket-pretzel-and-pat.json`, `move-tattered-lamby-boomerang.json`.

## `family`, `grow`, `all` (cozyrosie3)

`family` is an anchor word like `each_ally`, but it includes the mover: `glow`, `heart` (`to: family`), `rain` (`on: allies`) and `words` (`over:family`) use it. A `fly` or `pop` step may carry `grow: [from, to]` (the share of the picture's size at the start and end of its stay) and `dx`, `dy` (pixels off its point). A `status` step with `all: true` also holds the move's shields, heals and cleanses until that step. Worked examples: Fort Lamby and Lamby Group Hug (`data/moves/`).
