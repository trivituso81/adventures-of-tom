# The parts flow: how a battle animation is made from now on (plan, 2026-12-01)

Owner of this plan: Claude (Tom, 12-01 08:44: "you are the one in charge of creating the architecture for this and writing the instructions"). Cards: c-partsflow1 to c-partsflow5. One phase per conversation. A phase session reads this file first and writes a "Built" note under its own phase when it ships.

## 1. What Tom asked for and what he decided

Tom (12-01 08:44), after making Rose's Just One Lick himself (one prop picture, then three short videos, all pictures right on the first try and two of three videos right on the first try): "I think we have a new paradigm that we can use to reinvent the ability creation flow in the battle guide animations tab."

| His words | What it means here |
|---|---|
| "when the user decides to start working on a new animation, whether it's an ability that doesn't have an animation yet, or they want to redo the animation, the user interface should bring them to a screen that first generates all of the images that are needed to create the videos" | Step 2, Pictures, comes before any video. |
| "Once the user generates the videos after the images are created, there should be a way for our battle guide to stitch the videos together, resize them as needed, do all the reconciliation" | Step 4, Assemble, with the sizing and the join check done by the tool. |
| "the user should have the ability to speed up or slow down the segments of the videos and re-stitch them together as needed" | A speed per part, replayed at once. |
| "the rest of the workflow that we've already built around like when the hit lands ... should still be in place" | Timing, Effects and sound, Save, Finished and Final are untouched. |
| "if there's anything in the current animation battle guide that is redundant because of this functionality, it should be removed" | Phase 5. |
| "ability one can take five seconds, ability two can take seven seconds, and that the final move can take 10 seconds"; (08:52) "I'm fine with the basic duration of four seconds" | The length rule, section 5. |
| (08:52) "I'm fine with you replacing the pipeline" | The art factory pipeline and its Pipeline Lock are retired, section 7. |

Six changes Claude proposed and Tom accepted with "Go ahead" (08:52):

1. Build on the parts system of movefile1, not a second system.
2. "Stitch" is a timeline of separate parts, not one merged video file.
3. A Plan step before the pictures: one line per part, approved before anything is paid for.
4. Sizing and joins are automatic, with a visible check.
5. The cost is shown before each Generate; one take per tap; no automatic re-rolls in this flow.
6. One flow only: a move with one body video is a move with one part.

## 2. What already exists (do not rebuild it)

| Thing | Where | State |
|---|---|---|
| A move as parts (`assembly`: parts, plays, marks, reverse, timing.hits, stage) | `data/moves/move-<slug>.json`, `docs/MOVE_FILES.md`, `engine/b3-stage.js`, `engine/b3-spec.js`, `tools/movebench/schema.py` | Built (movefile1, ownclips1). The file is written by hand today. |
| A part played backward, a part's pace | `reverse`, `b3cRev` in `engine/b3-clips.js`; bake `speed` and `pace` | Built (ownclips1 to ownclips3). Changing a speed is a rebake by a session today. |
| A start picture per move with one held thing | docs/BATTLE_GUIDE.md "A start picture for each move", queue lane `pic` | Built (movebench13, guideflow). One picture per move today. |
| The prop picture prompt and the six picture rules | `tools/art-library/prompts/hero-leftfacing-magenta-prop-v1.txt`, CLAUDE.md "Clip pictures: first and last frame, props and hands" | Built (ownclips1). The four fields are filled by a session today. |
| The queue of pictures, videos and uploads, the worker, the apply job | `tools/guidegen/` (store, worker, apply, use_take), branches `guideq`, `guidegen` | Built. One video per animation today. |
| Upload my own video | `guidevup1` | Built. |
| The Move Workbench: five tabs, the cut editor with speed, the whole-move preview, Save draft, Finished, Final | `battle-guide.html`, docs/BATTLE_GUIDE.md "Five tabs" | Built (deskedit2, cutdraft1). |
| The Workbench lists a move's parts and stills with their prompts | `data/guide-anims.json` `parts`, `stills` | Built (movefile1), read only. |

What is missing is the front end that ties these together, several pictures per move, a video per part made from the page, the automatic sizing and join check, and a speed per part that Tom changes himself.

## 3. The flow Tom sees

A new first tab in the Move Workbench, **Build**, with four steps shown as a row of numbered chips. It opens by itself on an animation that has no video, and from the button **Redo this animation** on one that has. While a build is in progress the game keeps playing what it played before (this is already the rule of movefile1: an assembly plays in the real game only when every part of it is baked).

| Step | What is on the screen | What Tom does | Cost |
|---|---|---|---|
| 1. Plan | The parts list: one row per part with its one action in plain words, where it happens (at home or at the monster), how many times it plays, the picture it starts on and the picture it ends on. Under it, the pictures the move needs (which prop, which hand) and the things the game draws (hits, thrown things, effects). A bar shows the planned length against the move's limit. The tool writes the first draft. | Reads it, edits a line or taps Rewrite with a note, then Approve plan. | $0 |
| 2. Pictures | One card per picture the plan needs. A picture that already exists for this character (the lollipop picture, say) is shown as Have it and is not made again. Each missing one has Make this picture with its price, and Upload my own. | Makes or uploads each, then Use this one. | per picture, shown |
| 3. Videos | One card per part, locked until its pictures exist. Each shows the prompt, the first and last picture side by side, the length to make, the price, Make this video and Upload my own. A take shows its automatic checks (section 6) as plain lines. | Makes or uploads each, then Use this one. | per video, shown |
| 4. Assemble | The whole move playing from its parts, with a strip under it: one block per part, in order, as wide as it is long. Each block has a speed control and Play backward; the joins between blocks show a green or yellow mark. The length bar updates as he changes anything. | Changes speeds until it reads right. Save draft keeps it. | $0 |

After step 4 the tabs that exist today carry on unchanged: Timing (when each hit lands), Effects and sound, Finished, Final.

Rules of the screen:

- Nothing is hidden or locked because something else is still being made (guidequeue1). Step 3's cards for parts whose pictures are not chosen yet say what they wait for.
- Every paid button says its price before the tap and makes ONE thing. There is no Generate all in this flow and no automatic second try. A take that fails its checks is shown with what failed; Tom decides whether to make another.
- The total spent on this build is shown at the top of the tab.

## 4. The data (additions to the move file; one format, not a second one)

All in `live.assembly` / `draft.assembly` of `data/moves/move-<slug>.json`, checked by `tools/movebench/schema.py`.

| Field | Meaning |
|---|---|
| `assembly.plan` | `{approved: <ISO time or null>, by: "tom"}`. Steps 2 to 4 need an approved plan. Editing a part's action or pictures after approval clears it for that part only. |
| `assembly.pictures[]` | `{id, who, holds, hand: "near"|"far"|"none", other_hand, file}`. `id` `hero` is the character's standard start picture and always exists. `file` is `art/clips/start/<who>-<id>.png`. A picture belongs to the character, not the move: another move of the same character that names the same `id` reuses it. |
| `parts[].action` | The one action, in plain words, as approved in the plan. The video prompt's MOTION is written from it. |
| `parts[].first`, `parts[].last` | Picture ids. Usually the same picture (stand, act, return). Different when the part changes what she holds: the pocket clip is `first: hero`, `last: lollipop`. |
| `parts[].make` | `{seconds, model}`: what to ask the video model for. Default 3 s on the Battle Guide's Wan route. |
| `parts[].speed` | How fast the part plays, 1 is as made. This replaces a per-move speed. |
| `parts[].join` | Written by the tool: `{to_next: "stand"|"hidden"|"jump", px, checked}` (section 6). |

Existing fields keep their meaning (`clip`, `at`, `plays`, `start`, `marks`, `cut`, `reverse`, `budget`). A move with no `assembly` and one `body` clip is shown in the Build tab as a plan of one part; its file is rewritten to an assembly only when Tom approves a plan for it (phase 5).

Queue rows (`tools/guidegen/store.py`): a picture row gains `picture: <id>` and a video row gains `part: <part id>`; the animation id stays `move:<id>`. `use_take.py` cuts a part's take to `data/clips/<who>_<move short>_<part>.js` exactly as ownclips1 did by hand.

## 5. Rules

**Lengths (Tom 12-01, replaces the ladder of 11-30 10:09).** The most a move may run on screen at normal speed, from the press to back in the stance:

| Slot | Limit |
|---|---|
| Basic | 4 s |
| First skill | 5 s |
| Second skill | 7 s |
| Capstone | 10 s |

A limit, not a target: shorter is fine. The length bar turns yellow over the limit; nothing is cut or blocked. Each move must still be visibly bigger than the one before it.

**One action per part.** A part's video shows one action, once. Two things to do is two parts. This is what made the first-try rate high, and it is why the plan step exists.

**Pictures first, hands decided first.** The six rules of CLAUDE.md "Clip pictures" apply to the plan step: the plan names the hand for every part before any picture is made, and a prop that comes out of a pocket is in the hand beside that pocket.

**Money.** One paid thing per tap, price shown first, no automatic re-roll, a running total on the tab. A take's checks are free. Resizing or rekeying a picture or a video is always done by the tool for free, never by a new generation (Tom 12-01: objected to paying for another generation just to resize a picture).

**Joins.** Never two parts back to back in view unless the join is at the same standing picture or hidden behind a dash, a flash or a cut-in (rule 1 of movefile1). The tool marks each join; a `jump` is yellow and says why.

## 6. What the tool does by itself when a take arrives (free)

Run by the worker on every video take and every upload, results shown on the take's card as plain lines. None of these blocks Use this one; they inform it.

| Check or fix | How |
|---|---|
| Size | The figure is scaled as one piece to the character's idle height (the `fig-rows` of the idle clip), feet on the same line. Nothing is redrawn. |
| Background | A key pass that tolerates the colour drift Wan shows mid-motion (Tom's lesson of 12-01), then the existing edge clean-up. |
| First and last picture | The take's first and last pictures are compared with the pictures the part named (`first`, `last`): position and size within a few pixels, the right hand holding the prop. A miss is named ("ends 14 px left of the picture"). |
| Join to the next part | The last picture of this part against the first picture of the next: `stand` when both are the same picture and within tolerance, `hidden` when the plan puts a dash, flash or cut-in between them, else `jump` with the distance in pixels. |
| Length | The made length and, at the part's speed, the played length. |
| Phone memory | The pictures a move loads at once, in megabytes, against a limit set in phase 3 from a measurement on the current moves (a clip is about 10 MB today; a 10 s capstone must not be allowed to triple that unseen). |

Changing a part's speed in step 4 changes how long each picture is held, so it replays at once. When a speed needs pictures the cut did not keep (much slower than made), the tool recuts from the kept source video with an Action, for free; it never asks for a new video.

## 7. What is removed or merged

| Thing | What happens | Phase |
|---|---|---|
| The art factory pipeline (`scripts/`, `art-factory/` except `refs/`, the workflows `art-factory.yml`, `qa-videos.yml`, `reroll-pass1-drafts.yml`, `sandbox-justin-canon.yml`, `sandbox-justin-test.yml`, `tools/clip-bake/bake_factory.py`) and the "Battle Animation Pipeline Lock" section of CLAUDE.md | Retired by Tom (12-01 08:52). It matted every video before checking it and cost about $130 for 3 usable of 126. Purged completely; `art-factory/refs/` (the approved Hero pictures) is kept or moved if anything else reads it. Until purged, never run it. Two of its paragraphs are Tom's own rules and stay in force, moved under CLAUDE.md "Clip pictures": One held prop (WO-01H), and the head and face of a start picture are never redrawn from text (WO-01E). | 1 |
| Automatic re-rolls of family move videos (`_bulk.auto` in `wangen-jobs.json`, wanauto1) | Off for family moves: `tries` 1, no stop card that starts a paid try by itself. Standard poses and monsters are not changed by this plan. | 1 |
| The ladder numbers 2 to 3, 3 to 4, 4 to 5, 6 to 8 s (claude/move-staging-plan.md section 3, the Guide's words, test limits such as `assembly_test.py`) | Replaced by section 5's limits everywhere they are written. | 1 |
| Rule 4 of movefile1 ("No studio page and no editor yet") | Replaced: the editor is the Build tab of the Move Workbench. Still no separate studio page. | 1 |
| Video tab > New video settings (prompt, start picture, Holds, Wears, Room for a reaching arm) for a move | Folded into Plan, Pictures and Videos. The Takes view becomes the takes of the selected part. | 5 |
| The move-level start picture (movebench13) | Becomes `assembly.pictures`. | 2 |
| The per-move play speed (bake `speed` on a job, 1.5x and 2x) | Becomes `parts[].speed`. | 4 |
| Board bulk cards for a move's clips (Generate all N on a `wan` card) for family moves | Not used for moves once phase 3 ships; the Build tab is where a move is made. | 5 |

Not touched: Timing, Effects and sound, Stage and objects, Save draft, Finished, Final, saved versions, notes to Claude, Upload my own, monsters' videos, the standard poses (idle, guard, hit, dodge, knocked out, victory), which stay one-video animations and use the same tab as a plan of one part.

## 8. Phases

Each phase is one conversation, ships one build, and ends with at most one card for Tom that asks for a judgement of looks or feel, never a yes or no fact (nightqa1). Battle Guide pushes skip the full game test unless the push touches a file the game loads (CLAUDE.md); phases 3 and 4 touch `engine/` and run it.

### Phase 1, c-partsflow1: the rules, the purge, and the Plan step

| | |
|---|---|
| Builds | Section 5's limits written everywhere (section 7 rows 3 and 4), the art factory purge (row 1), automatic re-rolls off for family moves (row 2). Schema: `assembly.plan`, `assembly.pictures`, `parts[].action`, `first`, `last`, `make`. The Build tab with step 1 working and steps 2 to 4 shown as locked chips that say what they will do. The plan writer: an Action in the style of `guide-draft` that drafts the parts list from the move's rules text, its hits and the character's pictures, following section 5 (one action per part, hands named, the game draws what leaves the hand), with Rewrite taking Tom's note. |
| Proof | Just One Lick's existing file shows as an approved plan with no edits (pocket, lick, whack twice, pocket backward). A draft plan for Three Nerds and for One For You, One For Me is written by the tool and read by the session against section 5 before Tom sees it. |
| Tests | `schema.py` and `spec_test.py`, a new `tools/movebench/build_test.py` (the tab, the chips, approve, edit clears approval), `assembly_test.py` with the new limits, `purge` greps at zero, `workflow_check.py`. |
| Tom judges | Whether the two drafted plans read like the moves he wants (card: read two plans in the Build tab). |

### Phase 2, c-partsflow2: Pictures

| | |
|---|---|
| Builds | Step 2. Several pictures per move, shared per character (`art/clips/start/<who>-<id>.png`). The prop picture prompt's four fields filled from the plan by the tool. Queue rows with `picture`. Free resize of an upload or a made picture to the hero's size and position as one piece. The move-level start picture migrated (section 7 row 6). |
| Proof | The lollipop picture Tom made shows as Have it on Just One Lick. The pictures Three Nerds needs are listed with prices; nothing is generated by the session. |
| Tests | `store_test.py`, `worker_test.py`, `apply_test.py` with picture rows, `build_test.py` step 2, `battle_guide_test.py`. |
| Tom judges | Makes the pictures for one move from the tab and says whether they are right on the first try. |

### Phase 3, c-partsflow3: Videos per part, and the automatic checks

| | |
|---|---|
| Builds | Step 3. A video row per part with `first` and `last` pictures sent as the first and last frame. Section 6 in the worker (size, background, first and last picture, join, length, memory), shown on each take. `use_take.py` cuts a part's take to its clip. The real game plays the assembly once every part is used (already built). The memory limit set from a measurement. |
| Proof | Tom's three Just One Lick videos, run through the checks as uploads, pass size and join as `stand` or `hidden` and match what ownclips1 baked by hand. |
| Tests | `worker_test.py`, `take_test.py`, a new `join_test.py` on stored takes, `assembly_test.py`, `video_only_test.py`, the full game test (this phase touches what the game loads). |
| Tom judges | Makes the videos for one new move (Three Nerds) part by part and plays it in the Battle Lab. |

### Phase 4, c-partsflow4: Assemble, speed and backward per part

| | |
|---|---|
| Builds | Step 4: the strip of parts, a speed per part that replays at once, Play backward, reorder, the join marks, the length bar against the limit. `parts[].speed` read by the engine; the free recut Action for a speed the kept pictures cannot give. The per-move speed migrated (section 7 row 7). |
| Proof | Just One Lick's speeds as Tom set them in ownclips2 and ownclips3 (lick 0.94 s, pocket 0.6 s) are reproduced from the strip with no session rebake, and the move still runs 4.2 s. |
| Tests | `build_test.py` step 4, `cut_test.py`, `assembly_test.py`, `golden_test.py` (every other move plays as before), the full game test. |
| Tom judges | Retimes one move himself from the strip (card: phone, since it is about feel). |

### Phase 5, c-partsflow5: one flow, and what is left over removed

| | |
|---|---|
| Builds | Section 7 rows 5 and 8. Every one-video animation shown as a plan of one part. Stale cards of the old way retired. docs/BATTLE_GUIDE.md and docs/MOVE_FILES.md rewritten to describe one flow; the old sections deleted, not kept beside the new. |
| Proof | Grep for the removed names at zero; every animation in the list opens on a working Build tab. |
| Tests | `battle_guide_test.py`, `page_test.py`, `edit_test.py`, `final_test.py`, `build_test.py`, `dashboard_test.py`. |
| Tom judges | Nothing new to judge; the card is an FYI of what was removed. |

## 9. What each phase session must check before trusting this plan

This plan was written from the docs and the change log, not from running the pages. A phase session confirms each of these before building on it, and corrects the plan in the same push if one is wrong:

1. How a clip's speed is stored today (bake `speed`, `pace`, the cut's own speed) and whether a play-time speed per part needs an engine change or only a field (phase 4).
2. Whether the Guide's video route can send two different pictures as first and last frame (phase 3; the job's `frame_fields` suggest yes).
3. The shortest and longest video the Wan route accepts, for `make.seconds` (phase 3).
4. What else reads `art-factory/refs/` and `scripts/` before the purge (phase 1).
5. The open cards of the old way: `t-movefile1-make`, `t-candycrusher-anims`, the `c-wanstop-rose-dtm-*` cards, `c-candycrusher-stage` (phase 1 decides for each: carried into the new flow or retired, and says so).

## 10. Built notes

(Each phase adds its own, dated, here.)
