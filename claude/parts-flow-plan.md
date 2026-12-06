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
| The prop picture prompt and the six picture rules | `tools/art-library/prompts/hero-leftfacing-magenta-prop-v2.txt`, CLAUDE.md "Clip pictures: first and last frame, props and hands" | Built (ownclips1). The four fields are filled by a session today. |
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
| `assembly.plan` | `{approved: <ISO time or null>, by: "tom", drafted, note, engine}`. Steps 2 to 4 need an approved plan. (Corrected in phase 1: an edit to a part's action, place or plays after approval clears the approval of the whole plan and marks that part `edited`; approving again clears the marks. One approval, not one per part, because a plan is read as a whole.) `engine` is up to 6 lines of what the game draws by itself; `note` is the plan writer's one line. |
| `assembly.pictures[]` | `{id, who, holds, hand: "near"|"far"|"none", other_hand, file}`. `id` `hero` is the character's standard start picture and always exists. `file` is `art/clips/start/<who>-<id>.png`. A picture belongs to the character, not the move: another move of the same character that names the same `id` reuses it. |
| `parts[].action` | The one action, in plain words, as approved in the plan. The video prompt's MOTION is written from it. |
| `parts[].first`, `parts[].last` | Picture ids. Usually the same picture (stand, act, return). Different when the part changes what she holds: the pocket clip is `first: hero`, `last: lollipop`. |
| `parts[].reuse` | (Added in phase 1.) The id of an EARLIER part whose video this part plays again. The put-away is `reuse` of the take-out plus `reverse`, so it costs no new video. |
| `parts[].edited` | (Added in phase 1.) ISO time of a change after approval; the page marks the part "changed, not approved yet". |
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

(2026-12-06, studiolen1: this table is replaced by the locked one in `claude/animation-studio.md` section 4: Basic 4, Skill 1 and 2 5, Skill 3 and 4 7, Capstone 1 s banner then 10; targets as well as limits.) A limit, not a target: shorter is fine. The length bar turns yellow over the limit; nothing is cut or blocked. Each move must still be visibly bigger than the one before it.

**One action per part.** A part's video shows one action, once. Two things to do is two parts. This is what made the first-try rate high, and it is why the plan step exists.

**Pictures first, hands decided first.** The six rules of CLAUDE.md "Clip pictures" apply to the plan step: the plan names the hand for every part before any picture is made, and a prop that comes out of a pocket is in the hand beside that pocket.

**Money.** One paid thing per tap, price shown first, no automatic re-roll, a running total on the tab. A take's checks are free. Resizing or rekeying a picture or a video is always done by the tool for free, never by a new generation (Tom 12-01: objected to paying for another generation just to resize a picture).

**Joins.** Never two parts back to back in view unless the join is at the same standing picture or hidden behind a dash, a flash or a cut-in (rule 1 of movefile1). The tool marks each join; a `jump` is yellow and says why.

## 5a. Default settings for pictures and videos (from Tom's own run of 12-01; every one can be changed in the admin screen)

Tom (12-01 09:04): the settings that worked become "the default input that our application would use to generate the images or video. However, they should be overrideable and configurable by the user in our admin interface." Source: the fal assistant's record of his run (request ids below), which he pasted on 12-01 09:59.

**Where they live.** One file, `data/guide-defaults.json` on main, read by the Build tab and the worker. A setting is looked up in this order and the first one found wins: the part, the move, the character, the file's defaults. The Battle Guide gets a Settings screen (ADMIN > BATTLE GUIDE > Settings) that edits the file's defaults and the per-character values, and each step of the Build tab has a small "Settings for this one" panel for the move or part. Every field shows its default beside it and a Reset. The screen offers only values the model accepts (the limits below).

**Every take records its own request.** The worker saves, on the take's row, the endpoint, every setting sent, the seed, the prompt exactly as sent, the request id and the price charged. Tom's run cannot be reproduced exactly because none of that was kept; this closes that gap.

### Pictures (a character holding a prop)

| Setting | Default | Note |
|---|---|---|
| Endpoint | `google/nano-banana-2.1/edit` | An edit of the character's start picture, never a new picture |
| Input | the character's start picture, sent unchanged | |
| resolution | `2K` | The model's own default is 1K |
| aspect_ratio | `auto` | |
| output_format | `png` | |
| num_images | 1 | |
| safety_tolerance | `4` | The model's default |
| thinking_level | `medium` | The model's default |
| Prompt | The pattern of his run: keep everything identical, flat magenta #FF00FF, "Add only one thing", only the holding arm moves. The hand is named by the plan (near or far), which his run did not do and which caused the pocket clip's hand swap | `tools/art-library/prompts/hero-leftfacing-magenta-prop-v2.txt` is this wording (checked in phase 2 against his run: v1 had the four fields but said "she" and "her" for everyone and asked the session to fill them; v2 uses the "Add only one thing" wording of his run, takes he or she from the character, and the tool fills the four fields from the plan) |
| After it is made (free, by the tool) | Scale to the start picture's size as one piece, feet on the same row, background replaced with exact #FF00FF | His picture came back at 1536x2752 with a near-magenta background (#FD10FA) |

### Videos (one part)

| Setting | Default | Allowed | Note |
|---|---|---|---|
| Endpoint | `alibaba/wan-3.0-prime/image-to-video` | | His run used Prime. The Battle Guide's route today is plain `alibaba/wan-3.0`: phase 3 changes the default to Prime and keeps plain Wan as a choice |
| start_image_url | the part's `first` picture | | |
| end_image_url | the part's `last` picture | | The same picture for an action that returns to the stance; a different one for a transition (pocket: hero to lollipop) |
| duration | 5 | 2 to 30, whole seconds | What his run used and what passed. The clips were then cut and sped up (lick 0.94 s, pocket 0.6 s on screen). 2 or 3 s is cheaper and untested: a setting to try, not the default |
| resolution | `720p` | 480p, 720p, 1080p | |
| aspect_ratio | `9:16` | adaptive, 16:9, 4:3, 1:1, 3:4, 9:16 | |
| audio | false | | The model's default is true |
| enable_thinking | false | | |
| enable_prompt_expansion | true | | The model rewrites the prompt and does not return the rewrite |
| enable_safety_checker | true | | |
| seed | a new random number per take, made by the tool and recorded | 0 to 2147483647 | His run set none and none was kept. "Make it again with this seed" is a button on a take |
| Prompt head | The three-part pattern of his run: IMAGE TO VIDEO REQUEST with the length in it, WHAT THIS IS, CAMERA AND BACKGROUND, then MOTION with the part's one action | | The length in the head is written from `duration`, never typed, so the two cannot disagree |
| Before it is sent (free, by the tool) | Each frame picture set on a 720x1280 canvas of exact #FF00FF, feet on the same row in every picture of the move | | His pictures were 0.558 wide to 1 tall against 9:16's 0.5625, so the model cropped or scaled them unseen |
| After it is made (free, by the tool) | Section 6: size held to the start height at the feet, background keyed to flat #FF00FF on every frame | | Both were needed on his clips (background drift on all, a 4 percent shrink on the pocket clip) |

The endpoint has no negative prompt, steps, guidance, frame rate or camera setting; his clips came out at 30 frames a second.

**Prices at the published rates** (shown before each tap; the charge recorded on the take is what the tool trusts afterwards): Wan 3.0 Prime $0.068 a second at 480p, $0.14 at 720p, $0.28 at 1080p, so a 5 s part at 720p is $0.70 and a 3 s part $0.42. The picture edit is priced by tokens; the exact charge of his was not recorded.

**What his run actually produced** (the fal assistant's verdicts, stricter than Tom's): the lollipop picture passed first try; lick passed first try; whack was marked a fail (feet stepped, body turned, a stray blob at the edge) and Tom used frames 28 to 66 of it with the blob painted out (ownclips1); the pocket clip swapped hands on try 1, and try 2 was accepted by Tom though the hand still passed the lollipop across. Request ids: picture 01a230a2-a4f7-7a51-b963-51f906b54673, lick 01a230a4-722c-7fc2-9b6a-c111ec1e2886, whack 01a230a5-97ef-7712-a02c-c976c47c2fa6, pocket 01a230aa-7eac-7fa3-82e3-f9d8134ef1ba and 01a230b2-b2d5-7b80-9d67-29af57448d8a.

**Not known, and not to be guessed:** the seeds of his run, what his account was charged, the text the model's prompt expansion produced, and how Wan cropped his pictures to 9:16.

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
| Automatic re-rolls of family move videos (`_bulk.auto` in `wangen-jobs.json`, wanauto1) | Off for family moves (corrected in phase 1 to what was built): `is_family_move` and `family_jobs` in `tools/art-library/wanbulk.py` single out a job that makes a video or picture of a family member's move; the Action makes it once (`rounds` 1), a miss adds ONE Tom fyi card `t-wanpause-<job>-r<rev>` (no Claude card, nothing starts, nothing is spent). Standard poses and monsters keep wanauto1. | 1 |
| The ladder numbers 2 to 3, 3 to 4, 4 to 5, 6 to 8 s (claude/move-staging-plan.md section 3, the Guide's words, test limits such as `assembly_test.py`) | Replaced by section 5's limits everywhere they are written. | 1 |
| Rule 4 of movefile1 ("No studio page and no editor yet") | Replaced: the editor is the Build tab of the Move Workbench. Still no separate studio page. | 1 |
| Video tab > New video settings (prompt, start picture, Holds, Wears, Room for a reaching arm) for a move | Done in phase 5: the Video rail tab is gone. Its two views are the small tabs Videos (the takes, Make another, Upload my own) and Pictures and settings (the new-video settings) of the Build tab, for every animation; a move with parts makes its parts' videos in step 3. | 5 |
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
| Builds | `data/guide-defaults.json` with section 5a's values and the Settings screen that edits it (ADMIN > BATTLE GUIDE > Settings), checked by the schema (moved here from phase 1, which had started before section 5a was written). Step 2, using section 5a's picture defaults and its free steps after a picture is made, with the per-move Settings panel. Several pictures per move, shared per character (`art/clips/start/<who>-<id>.png`). The prop picture prompt's four fields filled from the plan by the tool. Queue rows with `picture`. Free resize of an upload or a made picture to the hero's size and position as one piece. The move-level start picture migrated (section 7 row 6). |
| Proof | The pictures Pelt ’Em With Nerds needs are listed with prices and nothing is generated by the session. (The first version of this row said the lollipop picture Tom made shows as Have it on Just One Lick. That picture is not in the repo: Tom made it on fal and only the three videos were installed, so Just One Lick shows the lollipop as still to make or upload. The Have it state is proven in `build_test.py` B8 with a stand-in file.) |
| Tests | `store_test.py`, `worker_test.py`, `apply_test.py` with picture rows, `build_test.py` step 2, `battle_guide_test.py`. |
| Tom judges | Makes the pictures for one move from the tab and says whether they are right on the first try. |

### Phase 3, c-partsflow3: Videos per part, and the automatic checks

| | |
|---|---|
| Builds | Step 3, using section 5a's video defaults (Prime as the default endpoint, the frame pictures set on a 720x1280 magenta canvas, a recorded seed, the full request saved on the take) with the per-part Settings panel. A video row per part with `first` and `last` pictures sent as the first and last frame. Section 6 in the worker (size, background, first and last picture, join, length, memory), shown on each take. `use_take.py` cuts a part's take to its clip. The real game plays the assembly once every part is used (already built). The memory limit set from a measurement. |
| Proof | Tom's three Just One Lick videos, run through the checks as uploads, pass size and join as `stand` or `hidden` and match what ownclips1 baked by hand. (Phase 3 note: the lollipop picture is not in the repo, so the proof uses the first picture of the lick video, set on the standard picture's size, in its place; `tools/guidegen/join_test.py`. Pull to lick is `stand`; lick to whack and whack to unpull are `hidden`, because the plan puts the whack at the target.) |
| Tests | `worker_test.py`, `take_test.py`, a new `join_test.py` on stored takes, `assembly_test.py`, `video_only_test.py`, the full game test (this phase touches what the game loads). |
| Tom judges | Makes the videos for one new move (Three Nerds) part by part and plays it in the Battle Lab. (Phase 3 note: `nerdstoss1` built that move by hand from Tom's own videos while this phase was built, so the card asks for Chocolate Sharesies, `move:giddyup_tata_launch`, instead: chocolate bar picture, then four videos.) |

### Phase 4, c-partsflow4: Assemble, speed and backward per part

| | |
|---|---|
| Builds | Step 4: the strip of parts, a speed per part that replays at once, Play backward, reorder, the join marks, the length bar against the limit. `parts[].speed` read by the engine; the free recut for a speed the kept pictures cannot give (corrected in phase 4: it rides the move-apply Action, see section 10). The per-move speed migrated (section 7 row 7: for a move of parts the speed lives in `parts[].speed`; a clip already cut keeps the speed it was baked at, which is speed 1 on the strip, so nothing is rebaked). |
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

Corrected in phase 5 to what was built: "Every one-video animation shown as a plan of one part" is a view made on the page (`bldEntry`), not a file change: nothing is written to a file until a plan with more parts is approved for it. The Video rail tab became two small tabs of Build instead of being spread over the three steps, because a one-part animation has no plan to approve and its takes and settings are the same screens.

## 9. What each phase session must check before trusting this plan

This plan was written from the docs and the change log, not from running the pages. A phase session confirms each of these before building on it, and corrects the plan in the same push if one is wrong:

1. How a clip's speed is stored today (bake `speed`, `pace`, the cut's own speed) and whether a play-time speed per part needs an engine change or only a field (phase 4).
2. Whether the Guide's video route can send two different pictures as first and last frame (phase 3; the job's `frame_fields` suggest yes).
3. That the repo's fal key can call `alibaba/wan-3.0-prime/image-to-video` and `google/nano-banana-2.1/edit` with section 5a's settings, by a dry request that costs nothing (phases 2 and 3). The limits themselves are in section 5a.
4. What else reads `art-factory/refs/` and `scripts/` before the purge (phase 1).
5. The open cards of the old way: `t-movefile1-make`, `t-candycrusher-anims`, the `c-wanstop-rose-dtm-*` cards, `c-candycrusher-stage` (phase 1 decides for each: carried into the new flow or retired, and says so).

### What phase 5 found (section 9, answered)

1. **The open cards of the old way.** The only open card with a `wan` block is `t-idlereplay` (Tom's own idle, a standard pose, not a move), so no bulk card for a family move was open. Nothing creates one for a move: `is_family_move` (phase 1) already stops the Action's re-roll and the Build tab makes a move's videos one per tap. `t-cutdraftplay` named the Video tab and was reworded to the Build tab's Videos.
2. **How many animations have a plan.** Three (`data/guide-plans.json`), out of 686 in `data/guide-anims.json` (459 monster attacks, 120 moves, 90 body states, 10 wind-ups, 7 answers); the rest get a plan of one part from `bldEntry`.
3. **The Video tab's sections are shared by every animation**, so folding them was a change of the rail and of `WB_GROUP`, not of the sections (`#s-takes`, `#s-video` keep their ids and their painters).

### What phase 4 found (section 9, answered)

1. **How a clip's speed is stored today, and whether a play-time speed per part needs an engine change: yes, a small one.** A clip's speed is baked into its pictures' timings: `bake_clip.py --speed` divides every picture's hold (`ms`, `dur` in `data/clips/<id>.js`), and `--pace` does the same for a stretch ("played at 2.2x" and "Pace changes" in the file's header). The game plays `ms` as they are. The Cut tab's `body.cut.parts[].speed` is something else: it picks pictures (a speed of 2 skips every other picture, a speed under 1 repeats pictures), it never changes how long a picture is held. So a field alone does nothing. `engine/b3-clips.js` has a new `b3cSpeed(clip, speed)`: a view of the clip with every hold divided by the speed (same pictures, cached, a speed of 1 or outside 0.25 to 4 or a stand-in gives the clip itself), `msAssemblyRow` reads `parts[].speed`, and `b3gPlan` applies it after the cut and after Play backward. A part clip is cut at the `part` recipe (every 2nd picture of a 30 a second video, speed 1) so it holds 15 pictures a second at speed 1; slowed to half that is 7.5 a second, which looks choppy, so the step offers a free recut at every picture. Just One Lick's clips were cut by hand with their speed baked in (pocket 8.6x over 0.6 s with a pace change, lick 2.2x over 0.94 s, whack 3.02x), so they play at speed 1 on the strip exactly as before: nothing was rebaked, and a speed typed on the strip multiplies the speed they were baked at.
2. **The free recut is not a new Action.** The move-apply Action (workflow `move-apply`, `tools/movebench/apply.py`) already puts a finished move in the game as one build, so it does the recut too: a finished part with `smooth: true` has its clip cut again at every picture from the video named on the clip's "Baked from" line (`tools/guidegen/recut.py`; `recut_parts` in `apply.py` runs it before the script is built, one build for the pictures and the script). Before it changes anything it cuts the clip again at its OWN settings in a scratch copy of the baker and compares the result with the file; a clip that does not come back the same (it was cut by hand with settings the header does not record) is left alone and the reason is printed. The three Just One Lick clips do come back the same, so they can be recut. Nothing is paid and no video is made.
3. **The length bar.** The Build step's length is the preview's own (the number the header shows as Runs X s) once the preview has played the draft; before that it is the sum of the blocks. Just One Lick runs 4.217 s in the bench at speed 1 (the plan's "4.2 s"), and the lick at speed 2 shortens it by its own saving (0.47 s, test: `assembly_test.py`).

### What phase 3 found (section 9, answered)

1. Speed per part (phase 4): not checked in phase 3; unchanged. A part's clip is cut at its recipe's speed (`part`: every 2nd picture, played as made) and the `partcheck` length line reads a `speed` from the row (1 today).
2. **Two different pictures as first and last frame: yes, now.** `wangen.build` takes a job's `last_frame` and writes the two pictures to `frame_fields` (start and end image). Its new `fit_frames` frames BOTH with one decision from the union of the figures, so the scale and the shift are the same; a pair of different sizes is refused with the reason. `worker.run_part_video` reads `first` and `last` from the row.
3. **Whether the repo's fal key can call the Prime endpoint with section 5a's settings, by a free request: still not confirmed.** The shell cannot reach fal and fal has no free call. The request the worker sends uses the schema's own names (`start_image_url`, `end_image_url`, `resolution`, `aspect_ratio`, `duration`, `audio`, `enable_thinking`, `enable_prompt_expansion`, `enable_safety_checker`, `seed`) and the published prices in `data/guide-defaults.json`; the first paid video (Tom's tap) is the first real call, and a refused value comes back as a failed row with fal's words.
4. **Shortest and longest Wan video:** 2 to 30 seconds, from the schema (`allowed.video.duration`); not confirmed by a call.
5. **Memory limit:** `limits.move_memory_mb` is 40, from a measurement on the 34 moves that have clips (decoded atlas width x height x 4 bytes of the move's clips): median 10.8 MB, most 23.5 MB (Just One Lick, three clips). 40 leaves room for a four-part move and fails a move that would not run on the phone. Measured, not a phone test; Tom's play of the first move is the check.
6. **What else reads a move's takes by animation id:** `qVid`, `qCur`, `nextTake` and `apply.requests_of`. A part's rows and takes use the key `<animation id>#<part id>` (`store.akey`), the page's `qVid` skips rows with a `part`, and `requests_of` groups by that key, so a part take never shows among the move's own takes and a Use this one of a part never becomes the move's `body` clip.

### What phase 2 found (section 9, answered)

1. Speed per part (phase 4): not checked in phase 2; unchanged.
2. **Two different pictures as first and last frame (phase 3): partly.** `wangen.frame_fields` accepts a first and a last picture, but the Guide's video route (`worker.run_video`, `start_picture`) hands ONE picture to the job as both. Per-part pictures need `run_video` to read a `first` and a `last` from the row; that is phase 3's first change. Phase 2 stores the pictures where phase 3 will read them (`art/clips/start/<who>-<id>.png`, a prop row on branch guidegen until Use this one).
3. **Whether the repo's fal key can call both models with section 5a's settings, by a free request: not confirmed.** `FAL_KEY` lives only in GitHub secrets and the shell cannot call fal, and fal's endpoints have no free dry-run call. What was confirmed instead, from fal's published schema pages for `google/nano-banana-2.1/edit` and `alibaba/wan-3.0-prime/image-to-video`: the settings and the values `data/guide-defaults.json` allows are the schema's own (resolution 1K/2K/4K, `thinking_level` minimal/medium/high, `safety_tolerance` 1 to 6, `aspect_ratio` incl. auto; Wan prime resolution 480p/720p/1080p, duration 2 to 30, `audio`, `enable_prompt_expansion`). The prices in the file are fal's published rates (a 2K picture $0.0613, 1K $0.0415, 4K $0.1354; thinking high is more); the charge fal makes is recorded on every row and is what counts. The first real call is Tom's tap, and a refusal comes back as a plain line on the row (`BAD_SETTINGS`, X5, X22), never as a second paid try.
4. **What else reads the picture lane.** `qPics(who)`, `qStartReady`, `qPicSrc` and `apply.copy_pictures` all treat a picture row as the person's standard start picture (`<who>-hero.png`). A prop picture sharing that lane would have replaced a person's standard picture. So a prop picture is its own kind (`prop`) in the same lane, with its own file (`startpics/<who>-<id>.png`, then `art/clips/start/<who>-<id>.png`), its own copy step (`apply.copy_props`) and its own `Use this one` (`use: wanted`, like a video). No picture-lane reader sees it.
5. Open cards of the old way: none new in phase 2.

### What phase 1 found (section 9, answered)

1. Speed per part (phase 4): not checked in phase 1; unchanged.
2. Two different pictures as first and last frame (phase 3): not checked in phase 1; unchanged.
3. Shortest and longest Wan video (phase 3): not checked in phase 1; unchanged.
4. **What else read `art-factory/` and `scripts/`.** `tools/movebench/ownstart.py` imported `lock_hero_pixels` and `gate1_measured` from `scripts/benchmark_run.py`; they moved, unchanged, to `tools/movebench/herolock.py` (the Direct-Hero start frame rule keeps working and `ownstart_test.py` passes). The Stage 2 manifests, the VFX library and the held-prop packets were read by `engine/vfx-library.js`, `engine/b3-vfx.js`, `tools/guidegen/manifest_crosswalk.py`, `tools/movebench/fxparams.py` and `tools/pass1_preview_test.py`; they moved to `data/stage2/` (the plan's list said everything but `refs/` goes; these five files were read by live code, so they were kept at a new path). `tools/clip-bake/bake_factory.py` and the stage lab page had no reader and went. Baked clips in `data/clips/pf-*.js` name their old source in a comment; they are generated data and were not edited.
5. **The open cards of the old way:** `t-movefile1-make` (retired: it asked for Generate all 8 of a pipeline job), the `c-wanstop-rose-dtm-*` cards and the two `t-wanpause-*` cards (retired: they belong to the automatic re-roll flow and Don't Tell Mom is remade by the parts flow), `t-candycrusher-anims` (retired: replaced by the Build tab plans for the three Candy Crusher moves), `c-candycrusher-stage` (kept, now waits on the card of phase 3).

## 10. Built notes

### Phase 1, c-partsflow1 (2026-12-01, build `partsflow1`)

Built: section 5's limits everywhere, the art factory purge, family moves made one video per tap, the schema fields, the Build tab with step 1 working and steps 2 to 4 as locked chips, the plan writer, and three plans (Just One Lick from its file, shown approved with no edits; Pelt ’Em With Nerds and Candy Share & Smack drafted). No paid run was started. What Tom sees: card t-partsflow1-read.

- **Where the code is.** Page: `battle-guide.html` (`bldHas`, `bldWork`, `bldSet`, `bldPaint`, `bldMergePlan`, `bldRewrite`, `bldPoll`; the plan is one field, `plan`, of `wbDiff`, `wbMerge`, `wbRebase`, `wbWhat`). Words: `build.*` in `data/movebench-words.json`. Plans: `data/guide-plans.json` (written by `plan.py --draft`, never by hand; `plan_test.py` P6 fails if the file is not what the drafter writes today). Rewrite: `data/guide-plan-requests.json`, `.github/workflows/guide-plan.yml`, `tools/guidegen/plan.py --requests`, answers on branch `guidegen` as `plan/<slug>.json`.
- **Decisions made, one line each.** (1) A first draft is written by rules, not by the model: the plan step costs nothing, and the model is used only when Tom taps Rewrite (under a cent, capped at $0.05 a request). (2) Just One Lick's plan is derived from its file entry (`file_plan`), not by editing its live data, because changing `live` would mark a finished move "Changed since you finished it" and need the full game test. (3) The approval is one flag for the whole plan, cleared by any edit (the plan's own row said per part; section 4 is corrected). (4) A move with a video opens on Video as before; only a move with no video opens on Build, and Redo this animation is the first button of the Video tab. (5) Family moves: one try, one Tom card on a miss (section 7 row 2 corrected). (6) The Stage 2 files that live code reads went to `data/stage2/` instead of being deleted.
- **What the plans show (read against section 5 before Tom saw them).** Pelt ’Em With Nerds: take the box out of the pocket (near hand), shake one candy (3 plays), hop once (3 plays), put the box back (the take-out played backward), 4.6 s of a 5 s limit. One video plays the same height each time, so the move's rising hops are one hop three times; the plan's own note says so and Tom decides. Candy Share & Smack: take the bar out of the pocket, snap off a piece and toss it (the part ends as it leaves the hand, the game draws the flight), eat the rest, crouch and leap as one jump, 2.3 s of a 7 s limit. Hands are named near and far, one action to a part, nothing in flight, no left or right.
- **Not done on purpose.** Steps 2 to 4 are chips only. No picture or video is made, no queue row exists for a `picture` or a `part`, `parts[].speed` and `parts[].join` are not added (phases 3 and 4).
- **Tests.** New: `tools/movebench/build_test.py` (phone, Duo and desktop sizes), `tools/guidegen/plan_test.py`, `tools/partsflow_purge_test.py`; changed: `spec_test.py` (plan field cases), `assembly_test.py` (limits), `wanbulk_test.py` (B21), `workflow_check.py`. Failures that were already there before this build and are the same after it (checked line by line against a clean checkout): `wangen_test`, `board_wan_test`, `build_map_test`, `golden_test`, `cut_test`, `objects_test`, `page_test`, `start_test`, `stage_test`, `timing_test`, `realfight_test`, `spec_test`, `preview_test` (two lines), `lasting_test`. A few tests (`battle_guide_test`, `guidevup_test`, `lasting_test`, `preview_test`) fail only when four run at once and pass alone.

### Phase 2, c-partsflow2 (2026-12-01, build `partsflow2`)

Built: `data/guide-defaults.json` and the Settings tab, Step 2 Pictures of the Build tab, a new kind of queue row (`prop`) with its worker, its free fit and its copy to main, and the per-move Settings panel. No paid run was started and nothing was generated. What Tom sees: card `t-partsflow2-pictures`.

- **Where the code is.** Defaults: `data/guide-defaults.json` (the values `allowed`, the defaults, one block per character, the published prices), `tools/guidegen/defaults.py` (`resolve` is the lookup: part, move, character, defaults), `schema.py` (`assembly.settings`, `parts[].settings`, `pictures[].height`). Prompt: `tools/art-library/prompts/hero-leftfacing-magenta-prop-v2.txt`, filled by `tools/guidegen/propfit.py` `fill_prompt` (the page fills the same template, `bldPicPrompt`; `build_test.py` B9 checks the sent text). Free fit: `propfit.fit` (one scale for the whole picture, feet row and column, exact magenta; never a new generation). Queue: kind `prop` in `store.py` (`begin_props`), `worker.py` (`run_prop`, `run_prop_upload`, `finish_prop`), `apply.py` (`copy_props`). Page: `battle-guide.html` (`bldPicsPaint`, `bldPicCard`, `bldMakePic`, `bldUsePic`, `bldUpChosen`, `bldSetSetting`, and `setsHtml`, `gsSave` for the Settings tab). Words: `build.p_*`, `build.set_*`, `settings.*` in `data/movebench-words.json`.
- **Decisions made, one line each.** (1) A prop picture is its own queue kind, not a `picture` row with a field, because the picture lane's readers all mean the standard start picture (section 9 item 4 above). (2) One picture per tap, and a failed row offers Try again with its price; nothing is re-rolled by itself (section 5). (3) The settings stored on a row are the resolved ones at the moment of the tap, and the record of what was sent (`request`) is saved on the row. (4) The Settings tab edits the file on main one value per change, checked against `allowed` before it is sent; a character block holds only the values that differ from the defaults. (5) The move's own settings are stored only when they differ from what the character and the defaults give, so a move never pins a value by accident. (6) The lollipop picture is not in the repo, so Just One Lick shows it as still to make or upload (plan row corrected above); `ownstart` move-level start pictures: no move has one today, the page shows a move's `start.picture: own` as one of its pictures if it ever does (section 7 row 6, nothing to migrate).
- **Not done on purpose.** Videos still use the single start picture (phase 3 reads first and last per part). The video block of the defaults file is read by nothing yet. No picture was made, so the first paid picture is Tom's tap.
- **Tests.** New: `tools/guidegen/defaults_test.py`, `propfit_test.py`; added cases: `store_test.py` S14, `worker_test.py` T13, `apply_test.py` A10, `spec_test.py` (settings and height), `build_test.py` B8 to B13 (phone, Duo and desktop sizes).

### Phase 3, c-partsflow3 (2026-12-01, build `partsflow3`)

Built: step 3 Videos of the Build tab, the part video row and its worker, the free checks, Use this one for a part, `parts[].join`, the limits block. No paid run was started and no video was made. What Tom sees: card `t-partsflow3-videos`.

- **Where the code is.** Row: `store.add` (kind `video` with `part`, `first`, `last`; route `wan`, or `own` with `replay`), `store.akey`. Worker: `worker.run_part_video`, `wan_attempts` (the old two attempts, shared with the move's own video), `part_checks`, `finish_video` (the take gets `part`, `first`, `last`, `checks`, `join`, `request`; a part's take makes no xAI look check, only the measured clip gate). Frames: `wangen.fit_frames`, `wangen.build` (`last_frame`). Checks: `tools/guidegen/partcheck.py` (`run`; tolerance 12 thousandths of the frame's height, size 4 percent, background 90, memory from `limits.move_memory_mb`). Use: `use_take._use_part`, `specwrite.set_part_clip` (the part of the draft, else the live file; sets `clip`, drops `edited`, writes `join`, bumps `rev`), `recipe.part_entry`, `recipe.part_clip_key` (a part keeps its clip name, else `<owner>_<move tail>_<part>`). Page: `bldVidsPaint` and the functions above it in `battle-guide.html`; prompt: `tools/art-library/prompts/wan-part-v1.txt`; words: `build.step3_*`, `build.v_*`.
- **Decisions made, one line each.** (1) Part videos are keyed `<animation id>#<part id>` everywhere (rows, takes, requests), so nothing of the move's own video flow changed. (2) Make this video needs the plan SAVED (Save draft), because the worker and the use step read the move file on main. (3) The checks never block Use this one: they are lines on the take, Tom decides. (4) A part's own settings are written straight onto the part and do not clear the plan's approval. (5) A take's join is measured against the next part's first picture and written on the part when the take is used; `hidden` means the next part is at another place (the game draws a run) and costs nothing. (6) Use this one on a part writes no Wan job, prompt file or Art Library entry: the request the video was made with is on the take. (7) Prime is the default endpoint; plain Wan stays one setting away.
- **Not done on purpose.** No paid call (price and call shape rest on fal's published pages, section 9 item 3). The Assemble step (phase 4) does not exist, so a part's `join` is stored but nothing reads it yet. `bake_clip`'s key pass was not changed; part clips use the `part` recipe.
- **Known gaps.** The lollipop picture is not in the repo, so the join proof for pull to lick compares against a stand-in (see the proof row). `wangen_test.py` W1 and W7 fail with and without this phase (a video dry run without a start picture; they failed before phase 3 began). `spec_test.py` keeps its eight known lines.
- **Tests.** New: `tools/guidegen/partcheck_test.py`, `tools/guidegen/join_test.py`; added cases: `worker_test.py` T14, `take_test.py` T8, `store_test.py` S15, `tools/movebench/build_test.py` B14 to B20.

(Each phase adds its own, dated, here.)

### Phase 5, c-partsflow5 (2026-12-01, build `partsflow5`)

Built: the Build tab is the first tab of every animation but the Family Ruckus. An animation with no written plan shows a plan of one part (nothing to approve; chips 2 and 3 open the two small tabs, chip 4 says Not needed). The Video rail tab is gone: Build has the small tabs Plan, Videos and Pictures and settings. `docs/BATTLE_GUIDE.md` and `docs/MOVE_FILES.md` describe one flow (the four partsflow sections became one). No paid run was started. What Tom sees: card `t-partsflow5-fyi`.

- **Where the code is.** `bldHas`, `bldOne`, `bldEntry`, `bldOneHtml`, `bldPaint` (the one-part branch), `WB_GROUP.build`, `wbGo` (a small tab named for its own section opens that section) in `battle-guide.html`; words `nav.sub_*` and `build.one_*` in `data/movebench-words.json`, with `nav.video`, `nav.takes` and `nav.tab_video` removed.
- **Decisions made, one line each.** (1) A one-part plan is a page view, never written to a file, so no file of a monster, pose or move changes. (2) No Approve for it, because there is nothing to choose between. (3) The two sections of the old tab stay as they were (same ids and code) and become the small tabs, so Upload my own, Use this one and Redo keep working for every animation. (4) A move with parts keeps the whole-move takes under Videos as history; its parts' videos are made in step 3.
- **Not done on purpose.** No part-level takes inside a one-part plan (its takes are the animation's own), and no change to Timing, Effects and sound, Stage and objects, Finished, Final, saved versions, notes to Claude, Upload my own, monsters' videos or standard poses.
- **Tests.** `build_test.py` B1 (changed), B28 to B31 (new); `page_test.py`, `final_test.py`, `edit_test.py` changed for the five-tab rail (`page_test.py` still fails the 7 checks it failed on main before, and stops at `wbTrimOf`).

### Phase 4, c-partsflow4 (2026-12-01, build `partsflow4`)

Built: step 4 Assemble of the Build tab (the strip, a speed for each part, Play backward, Move earlier and later, the join dots, the length bar), `parts[].speed` read by the engine, `parts[].smooth` and the free recut. No paid run was started and no video was made. What Tom sees: card `t-partsflow4-assemble`.

- **Where the code is.** Page: `battle-guide.html` (`asmRows`, `asmSet`, `asmSpeed`, `asmBack`, `asmMove`, `asmSmooth`, `asmLenHtml`, `bldAsmPaint`; `asmSig` makes a change of speed, direction or order replay the preview). Words: `build.a_*` in `data/movebench-words.json`. Engine: `b3cSpeed` (`engine/b3-clips.js`), `msAssemblyRow` (`engine/b3-spec.js`), `b3gPlan` and `b3gStandInFor` (`engine/b3-stage.js`). Schema: `parts[].speed` (0.25 to 4) and `parts[].smooth` (true or false) in `tools/movebench/schema.py`. Recut: `tools/guidegen/recut.py`, `recut_parts` in `tools/movebench/apply.py`, `ffmpeg` added to the `move-apply` workflow.
- **Decisions made, one line each.** (1) Speed is a play-time view of the clip, not a rebake, so a change replays at once and costs nothing. (2) A speed on the strip multiplies the speed a clip was baked at, so every clip already in the game keeps its timing at speed 1. (3) A speed edit does not clear the plan's approval (it is not a plan change); reorder does not either. (4) A part cannot be moved before the part whose video it plays again (the schema's rule), and the page says so. (5) The recut waits for Finished and rides the existing move-apply build, so no new workflow, secret or push loop exists. (6) The dots between blocks read the checks step 3 wrote (`parts[].join`); a part with no used video yet shows a grey dot.
- **Not done on purpose.** Timing marks are not scaled by the page's own arithmetic (the engine scales them: a mark is a picture number or a share of the clip). A part with its own `cut` is drawn with the clip's uncut length in the strip (no part of a move has one today). The per-move `bake.speed` of an old job is untouched: old clips keep what they were baked at. Nothing is saved to the game until Finished.
- **Tests.** New: `tools/guidegen/recut_test.py`, `build_test.py` B21 to B27 (phone, Duo and desktop sizes), `assembly_test.py` speed checks, `apply_test.py` M15. Changed: `build_test.py` now shows Nerds Toss as the unapproved proposal it was before `nerdstoss1` built it by hand (B1 to B7 were failing on main because of that). Full game test (`tools/smoke.py`, engine files touched): every check passed except the two it named, the build tags (the stamp of `ship.py` bumps them) and three guidegen tests missing from `tools/night/tests.json` (`join_test`, `partcheck_test` from phase 3, `recut_test`; added). Failures that were already there and are the same after this build (checked against a clean checkout): `assembly_test` (Nerds Toss 5.05 s against the 5 s target), `cut_test` C3, `golden_test` (four moves).
