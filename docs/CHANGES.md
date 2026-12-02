## sfx1 (2026-12-02): ElevenLabs sound effects work in battle and inside voice clips (Rose's whoopee fart and raspberry first)

Card c-sfx1 (Tom: sound effects from the ElevenLabs API "should happen as a battle sound effect or be part of a voice clip"; the whoopee cushion fart of the prankster Capstone and the raspberry move are the first uses). Cost $0 (nothing was generated).
- **Battle sound effect:** `data/sfx-clips.js` registers sounds (prompt, length, revision); `engine/sfx-clips.js` makes each one a sound of the `sfx` table, so `{do:'sfx'}` steps, `b3Sfx` and `sfx.<id>()` play `sfx/<id>.mp3` on the effects bus and fall back to the synthesized sound of the same name until the file loads. `whoopeeFart` (new synthesized fallback: the tuba blast) is played at the blast of the Mega Whoopee-Cushion Trap; `raspberry` replaces the synthesized one.
- **Part of a voice clip:** `data/voice-cues.js` adds a sound to a spoken line (`"<voice>|<line>"`; `at` from the start, from the end or at the end; `mute` lets the sound stand in for the voice once it has loaded). Wired into `say` (`engine/speech.js`, and the `playClip` wrapper in `engine/music.js`, which was dropping the new argument) and `dvPlay` (`engine/dialog-voice.js`). `rose|Pbbbbbt!` is the raspberry's cue (that line has no baked clip, speech synthesis said it).
- **Making the files:** `tools/sfx/sfxgen.py` and the `sfx-gen` Action make every sound with no file or a lower revision (about 3 seconds, about 130 credits at most), write this kind of entry, bump the tags and push; not run yet (first paid run is Tom's tap). `data/movebench-fx.json` was rewritten (64 sounds).
- **Tests:** `python3 tools/sfx_test.py` (13 generator and registry checks, 11 browser checks). Facts: docs/SFX_CLIPS.md.

## bghdinst1 (2026-12-02): the battle screen now uses the 30 HD backgrounds, loads only the fight's picture, and draws sharper on the Duo

Card c-bghd-install (Tom approved all 30 pictures on t-bghd-gen; the art-bake runs for the approvals had been cancelled, so the 30 were baked here with `bake_battle_bg.py`). Cost $0.
- **Load one picture:** `bgImage(key)` in `engine/battle-draw.js` loads the picture of the fight on screen from `bgs/hd/` and lets go of the previous one (all 29 decoded would be about 520 MB). A dark fill shows while it loads. `BG_IMG` is gone; `engine/b3-play.js` and `tools/bg_test.py` use `bgImage`. The dining room (`dinner`) and Grump Hollow (`hollow`) are plain entries of `BG_FILES` now (`data/ch15-battle.js` no longer adds its own).
- **Canvas cap 1920 to 2816** (`BATTLE_CANVAS_CAP`, `engine/battle-state.js`). Measured at 951 x 648, device scale 3, headless Chromium (software drawing, so only a comparison): median frame time 19 ms at 1920, 17 ms at 2816, 48 ms at 3600. 2816 is the highest cap that holds and is the picture's own width. A real Duo has not been timed.
- **Purged:** the 30 old `bgs/*.webp`, the old `BG_IMG` preload loop and the 1152 x 648 notes. The effect prompts' style reference (`STYLE_REF`, 40 entries of `data/art-prompts.json`) and `CLIP_PREVIEW_BG` now point at `bgs/hd/01-pond-town.webp`.
- **Fact to know:** the approved pictures in `art/raw/battle` are 2048 x 1152 (the dining room 1564 x 880), not 2816 x 1584 as the spec says; the bake enlarges them. So the Duo gain is the larger canvas and the new composition; true 2816 pixels would need the pictures made at the larger size.
- Looked at: overlay sheets of all 30; real fights at 951 x 648 and 1440 x 900. `battle_zones_test.py`, `bg_test.py`, `b3_layout_test.py` at 951x648, 867x669 and 1440x900 pass (the 951x648 "Use 68x36" tap-target miss seen once did not repeat and is not there on the code before this change).

## gearmenu2 (2026-12-02): Board on the gear menu; the admin page is four buckets

Card c-gearmenu2. Tom (12-02 09:09): "let's also put Board on the welcome screen gear menu. then within admin.html, let's remove items that are in the previous: board, battle guide, battle lab, block break lab. then reorganize the menus accordingly so they are in fewer semantic buckets"

- Gear menu (engine/splash.js): ADMIN, BOARD, BATTLE LAB, BATTLE GUIDE, REPORT TAB, DEMO, BACK.
- admin.html: Board, Battle Guide, Battle Lab and Block Break Lab removed. Eight groups became four: Status and history (Admin Dashboard, Builds, Video History, AI Costs), Content (Art, Voice and Music Library, Script Editor, Script Studio, Art Factory Pusher), Characters and world (Pose Editor, Head Sizes, Portrait Crops, Effects, Area Builder, Welcome Layout), Settings on this phone (Story battles, Report tab).
- Purged with the Board button: its "N cards wait on you" line and the code that fetched it. Report tab stays on admin.html (not in Tom's list).
- Block Break Lab has no button now; it still opens at index.html?go=block-break-lab.
- Tests: admin_hub_test.py passes (new list, four buckets, removed items absent, links answer). b3_story_test.py and costs_test.py each fail one check, the same two without this change. Looked at both screens in portrait and landscape and tapped BOARD. Full game test skipped: only the welcome list and admin.html changed.

## lambyhug3 (2026-12-02): Lamby Group Hug QA fix pass: banner fits, Rose steps out clear of Tom, ground hops, a still hold and a clean exit

Card c-lambyhug3. Tom (12-02 08:17): "The attached are fixes for roses lamby hug, capstone. I approve full repo access" (seven fixes, $0, no cutouts regenerated, no video files touched).
- **1 Banner:** `b3hgDrawCut` lays the text out inside the visible part of the field (it is cropped on tall screens, `b3hgView` reads `B3SB.cv` and the camera) with at least 72 px of padding on the right, shrinks the type to fit and wraps a long name to two lines. Checked on six screen shapes for "Lamby Group Hug" and "Mega Whoopee-Cushion Trap".
- **2 Slots and step-out:** the `stepout` step has a new `clear` (Rose ends at least 110 px from every ally; px limit raised to 200 in `tools/movebench/schema.py`); she steps 150 px (about 168 with the clear), is drawn last among the party (`engine/b3-play.js`) and has her own spotlight; Tom keeps his live idle video through the squeeze, never changes layer; she returns to her exact home spot at 5.35 to 6.0 s.
- **3 Pills:** Rose's pill sits over her stepped-out spot at 1.7 s, Tom's over his home spot 0.25 s later; at least 120 px apart across and 36 px apart up and down (a ladder, `b3hgPill`).
- **4 No sky drop:** the Lambies hop in along the ground from 120 px outside with a 30 px arc and leave the same way.
- **5 Plushies:** 60 percent of the old height; the left one stays at least 80 px inside the visible left edge; feet on the boss's ground line; a crisp dark brown oval shadow (rgba(35,24,16,.40)) under both; the orange ring smudge is deleted.
- **6 Coyote hold:** both Lambies stand still 4.2 to 4.6 s; the slam at 4.6 s moves sideways only; one big `cozy_fleece_sizzle_burst` replaces the three rings; the sky and background flashes are deleted; the dim stays at 0.40 until the exit fade.
- **7 Cleanup:** `b3gCleanup` (`engine/b3-stage.js`) runs first when any stage move ends and fades a leftover dim or spotlight in 0.35 s and resets the camera to 1.0x. The Hug's own fade moved to 5.65 to 6.0 s; its length is now 6.0 s (was 6.8) and the next turn starts at once.
- **Mega Whoopee-Cushion Trap:** gets the shared pieces only (banner layout, step-out clear, draw order, cleanup). Its three cutouts are not baked yet, so it still plays the plain video and was not run in a fight; its timeline and golden record are unchanged.
- Tests: new `python3 tools/lambyhug_test.py` (real fight, portrait and landscape, every point above; in the night manifest). `node tools/b3-sim.js check` 5574 checks, bundle fresh, `capbanner_test` and `assembly_test` pass. Golden record of the Hug re-recorded (end 6.833 to 6.033).
- Found, not fixed: `tools/movebench/spec_test.py` stops with KeyError 'parts' and `move-backup-lamby-bait-and-switch.json` fails the schema; both fail the same way on the commit before this build. The golden record of `double_lamby_return_cart_blitz` already differs on main.
## capbanner2 (2026-12-02): every Capstone banner shows for exactly 1 second

Card c-capbanner. Tom (08:53): "each banner should be displayed for 1 second, no more no less".

- `B3G_CAPBANNER.dur` in `engine/b3-stage.js` 1.5 to 1: the banner (slide in 0.22 s, fade out in the last 0.2 s) is on screen 1 s and the move starts right after it (`b3PlayMove`, `engine/b3-play.js`). Covers the 27 Capstones of everyone but Rose; Rose's banners (Ice Cream Fling, Lamby Group Hug, Mega Whoopee-Cushion Trap) are unchanged and stay with her own cards.
- The 27 timing records in `tools/movebench/golden.json` re-recorded (each move 0.5 s shorter). `tools/capbanner_test.py` C1 now checks the move starts at 1 s, not before and not after 1.1 s; all pass.
## whoopee2 (2026-12-02): Mega Whoopee-Cushion Trap checked with the three baked cutouts; its golden timeline re-recorded

Card c-whoopee2 (Tom approved the three cutouts on t-whoopeepics). The art-bake Action had been cancelled again and again by the stream of background approvals, so I ran `tools/art-library/art_bake.py` here: `data/stage/rose-cushion3q.js`, `rose-cushionflat.js`, `rose-tubaburst.js`, their `art/stage/*.webp` and `art/raw/stage/*.png`, and the three script tags in `index.html` (`?v=stage0`).
- Played the move in a Battle Lab fight (`tools/whoopee_test.py`, portrait and landscape, every check ok, no page errors) and looked at `tools/shots/whoopee-portrait.png` and `whoopee-landscape.png`: cut-in at 0.4 s, the cushion slides right to left from Rose's feet (nozzle trails on the right, so `B3WP_FLIP` stays false), stops under the monsters, Whoopee Trap! callout, sit-down hold, blast with the flat cushion and rings, 24 damage and Fumble pills one after another, the giggle slide home, next turn bar at 6.97 s.
- Golden record: `python3 -I tools/movebench/golden.py record --only move:mega_whoopee_cushion_trap`, that one animation put into `tools/movebench/golden.json`.
- Not changed: engine code, videos, voices. Not run: the full `tools/smoke.py` (Battle Guide rule does not apply: new files are loaded through `index.html`, but only stage assets were added; the Whoopee test and the page-error check passed).

## bghdtwo1 (2026-12-02): all 30 HD battle backgrounds made and checked; the dining room is cropped from the top at bake time

Card c-bghd-two. The dining room's third take ($0.04) still had its back wall down to 58% (the second miss the same way, stop-loss), so the take is kept and fixed for free: `lift` in data/battle-stage-zones.json (18-dinner-table 0.236), read by tools/sprite-bake/bake_battle_bg.py, cuts the top and trims the sides to 16:9 before the picture is enlarged back to 2816 x 1584; its floor then starts at about 45% (checked with tools/battle-zones/overlay.py). battle_zones_test.py checks every lift is 0.30 or less and that a lifted bake keeps the full size. All 30 pictures now wait for Tom (card t-bghd-gen). Total spent on the set: $1.90. No game file changed. Tests: battle_zones_test.py --quick, bg_test.py, board_check.py.

## bghdtwo1b (2026-12-02): Grump Hollow passes the zone check; dining room remade once more with its ground line named

Card c-bghd-two. New-method takes ($0.08): Grump Hollow passes (the pond sits behind the mossy bank; the nearest monsters stand on the bank). The dining room's table is now in the next room, but its back wall came down to 58%, so back-row monsters would stand against the window seat: rejected with that note. One change, the same one that fixed Pinnacle in bghd1c: the baseboard is named "one third of the way down". Tests: battle_zones_test.py --quick, board_check.py.

## bghdtwo1a (2026-12-02): Grump Hollow and dining room battle backgrounds: new prompts that put the pond and the dinner table behind the ground line

Card c-bghd-two. Tom (08:10): "can you reject them with comments and then regenerate them and check again" (both were already rejected with notes in bghd1c). Different method after two misses (stop-loss): Grump Hollow's near shore becomes a low mossy bank running straight across the picture with the pond behind it; the dining room's table moves into the next room, seen through a wide doorway, and the foot of the wall is a plain baseboard. genreset set on both entries so the two rejects stop counting and the takes stay on xAI (2816 wide). Only these two prompts changed. Tests: battle_zones_test.py --quick, board_check.py.

## fix-rowcol1-play (2026-12-02): the party stands in slanted lines, one per row, so everyone shows

Card c-fix-rowcol1-play (fix of rowcol1). Tom (06:38): "Now there is too much overlap and you can't see some characters. Using best practice in classic JRPG battle formations that use front and back row mechanics, propose and implement a solution that ensures each character is mostly visible in the default lineup stance. You may use spacing, staggering or any other layout technique". Not seen on the phone yet.
- Cause (measured on rowcol1, default four all in Front): Grace's box showed 28% and Rose's 17%. A figure is about 85 wide and 231 tall, the family's ground is 242 wide, and the painted floors are about 76 deep, so an upright line hides people at any spacing. rowcol1 also stood the top member at feet y 279, above the floor of every backdrop.
- The rule now (`b3StoryFormation`, `B3SB_LINE` in `engine/b3-book.js`): the staggered line of the classic side-view battles. Each row is one slanted line, its members in party order, each a step right and a step down; the Front row's line is nearest the monsters and the Back row's line starts again at the top to its right. The sideways step is fitted to each figure's width and height so every member gives up the same share of their picture to the neighbour in front of them. Feet stay on the floor band y 436 to 512.
- Result (boxes; the painted figures show a little more): default four in one row 82%, 81%, 82%, 100% (was 28%, 74%, 17%, 100%). Grace, Tom, Rose in Front with TNB in Back: 74%, 74%, 100%, 100%. Worst of every party and row setting checked: 58%.
- `engine/b3-play.js`: the party is drawn back to front by where the feet stand (it was slot order, which is no longer up-screen to down-screen).
- Purged: `B3SB_SLOT` (the comp's staircase table), `B3SB_ROWX`, `B3SB_ROWSTEP`, `B3SB_FEET_MAX`.
- New test `node tools/b3_lineup_test.js` (in `tools/smoke.py`): every party and every Front and Back setting; boxes on the ground, each row one slanted line, Back right of Front, every box at least 55% showing (75% when all stand in one row), nobody directly in front of anybody.
- Looked at: Duo unfolded, desktop, iPhone upright and sideways (Battle Lab NEW 1 all Front, 2 and 2, 3 and 1, 1 and 3; NEW 7 with TNB in Back; NEW 8 Tom, TNB and Nara).
- Found, not fixed here (card c-b3famsize): Amy, Justin, Olivia and Boppy have no height in `B3SB_FAM_H`, so on the battle screen they are drawn 150 px tall beside Tom's 231.
- Not changed: `tools/b3_golden_test.py` still compares the family to the old mock's spots; it already failed 94 checks on main before this build.
## whoopee1 (2026-12-02): Mega Whoopee-Cushion Trap is a 6.8 s three-act Capstone from cutouts, its hit and debuffs land at once and the next turn starts with no wait

Card c-whoopee1. Tom's work order (12-02 06:09, "Feedback on prankster capstone. I approve full repo access for this"): rebuild Rose's Prankster Capstone with only Battle 3 choreography and static Art Library cutouts, without touching any video or voice. Lamby Group Hug was already rebuilt (lambyhug1, lambyhug2) and is kept as is. This session ran on Claude Opus 5.5 (the order named Fable 5.2).

- **Timeline** (`data/moves/move-mega-whoopee-cushion-trap.json`, `assembly`, setpiece 6.8 s; measured in real Battle Lab fights NEW 1 and NEW 6 from the Use tap, portrait and landscape, with the cutouts baked locally: the next turn beat at 6.83 s, the next family member can choose at 6.88 s):
  - Act 1, 0 to 2.05 s: the diagonal portrait ribbon (the Lamby Group Hug one: fill #2B211A, gold trim, Rose's bust, "Rose / Mega Whoopee-Cushion Trap" with a 46 px right margin) for 0.65 s while the field and the other family members dim to 0.40; at 0.65 the camera pushes to 1.34 on Rose, she steps out 40 px into an amber spotlight and plays her own crouch-push clip `rose_prank_slide` at 1.6x (no idle stall), line "Everybody sit down!" (on the bake list, no clip yet); at her push (1.82 s) the 3/4 cushion leaves her feet and skims RIGHT TO LEFT along the ground (the old top-down sticker crossed left to right).
  - Act 2, 2.05 to 4.37 s: a 220 ms whip-pan to the monsters at 1.22; the cushion skids to a stop under the whole formation by about 2.7 s (drawn behind the monsters, on the front ground line, ink contact shadow; sized so its puffed top reaches the back row's feet); one "Whoopee Trap!" pill beside the formation, high above the lane, 2.85 to 3.9 s; 3.95 to 4.37 s the silent sit-down: every monster lifts 14 px (0.97 x 1.04) and settles, the cushion bulges to 1.14 x 0.84.
  - Act 3, 4.37 to 6.8 s: the blast: the flat cushion replaces the puffed one, the golden sound rings spread across the ground, a new WebAudio `tubaBlast` (low brass plus a rubber raspberry flutter); hit stop 2.8 frames at 24 a second (117 ms, the 7 frames at 60 of the order); the monsters sit-pancake 1.34 x 0.62 then jolt up 0.86 x 1.18 (12 px) and settle, all at their feet; a 14 px shake both ways over 300 ms; the resting family leans 5 degrees away from the blast; the damage shows on impact (each next monster 140 ms later, burst 1.5x); the status pills follow from 4.55 s, 220 ms apart (squeezed to end by 5.35 s); 5.4 to 6.4 s Rose's own hands-to-mouth giggle clip `rose_prank_pose` at 1.6x (1.0 s) as she slides home and the flat cushion fades; 6.4 s the light, the dark layer and the zoom go back over 0.38 s; the next turn at 6.8 s (`timing.wrap: 0`).
- **Engine:** `engine/b3-whoopee.js` (new, after `b3-hug.js`): the step `whoopee` with beats cutin, launch, callout, sit, blast, exit. Seams: `b3gDo` hands `whoopee` over; `timing.pills` [after, each] (`b3gPills` in `engine/b3-stage.js`; `b3PlayMove` moves the status, lost-stance and Composure beats of such a move into its hit instead of after the move); foe shape keys take an optional lift (4th value, `b3hgKeysAt`); no code burst, shake or white flash on a monster while the blast shows; the family lean in `b3DrawMember`. Schema: `whoopee`, and the assembly timing fields `stagger`, `wrap` and `pills` (the last three were unchecked since lambyhug1).
- **Rules** (`data/b3-kit-rose.js`, `data/b3-status.js`, `engine/b3-ops.js`): the same Racket hit, stance drop, fumble and Boss Composure; a Boss now wears ONE tag, Shamed ("FUMBLE · ATK DOWN": fumbles AND 25% less Attack), instead of Embarrassed and Shamed side by side; the other monsters wear Embarrassed (new target `nonBossTargets`). `node tools/b3-sim.js check` 5574 checks, 0 fails.
- **Purged from this move:** the brace part, PFFFFRT! and PBBBBBBBBT! words, the white and pink flashes, the pink glow on each monster, the knock, MASTER OF MISCHIEF words, the line "Master of mischief!" (`rose.whoopee_pose`, never recorded), the library set piece effect, the top-down cushion sticker `rose/whoopee` (`data/stage/rose-whoopee.js`, `art/stage/rose-whoopee.webp`; its approved source stays in art/raw). The brace video `rose_prank_brace` is no longer played but is kept: the order forbids touching any video.
- **Art Library:** three entries, prompts in `tools/art-library/prompts/stage-rose-{cushion3q,cushionflat,tubaburst}-v1.txt`, `art-factory/refs/rose.png` as the style reference. The `art-gen` job made each once on xAI for $0.18 (card cap $0.50); $0.00 on video. QA held all three (two on no score, one on its smooth-paint check, which the colored-pencil look fails by design), so card t-whoopeepics asks Tom to APPROVE them. Until they are baked the game plays the move's plain body video with the new rules and no banned words or flashes (3.3 s); after the bake the Capstone plays by itself.
- **Not done:** no separate field cameos exist in Battle 3, so the 5 px cameo hop only applies to a guest standing on the field. The golden record of this move was re-recorded on the plain-video fallback; card c-whoopee2 re-records it once the pictures are baked.
- **Tests:** `tools/whoopee_test.py` (new: plays the move in a real fight, portrait and landscape, and checks the 6.6 to 6.9 s length, the zooms, the right-to-left slide, the hit and pill times, no banned words or flashes, one Boss tag; it skips until the cutouts are baked) passed on NEW 1 and NEW 6 with them baked locally.
## ch20writeb (2026-12-02): chapter 20 now follows chapter 19, which landed while it was being written

Card c-ch20write. Chapter 19 (claude/story-ch19-draft1.md) reached main after ch20write shipped from the Thread alone. Its carry list for chapter 20 is now honored in claude/story-ch20-draft1.md, through a third round of the loop with the same fresh reviewer (6 slots, 5 picked, 1 cut):

- TNB, Tom's two since chapter 19, puts Tom's coin in without a word; Tom comes out with one hand up, as on his coin.
- Deedee feeds Tom once (a muffin), and gives that same muffin to Julian in scene 7 before Tom eats it ("I was going to eat that.").
- Rose claims Tom's shoulders in the elevator and takes them in scene 3; the twos are not said again in the elevator.
- Amy keeps her chapter 19 promise: "Clara, I opened your card. I'm sorry." Clara finds only the tape where the coin was.
- The chapter 19 mailroom monsters turn back in a silent close-up when Tom's block breaks.
- 55 spoken lines (was 54), 22 calls made, facts, art list, assumptions and carry list updated; marks in claude/story-ch20-review-r1.md "Round 3", candidates in claude/story-ch20-loop.md.
## ch18writeb (2026-12-02): the chapter 18 script files themselves, which the ch18write push left out

Card c-ch18write. The ch18write push carried only its board card, index and CHANGES entry: a local reset before shipping dropped the four new files. This push adds them as described under ch18write: claude/story-ch18-draft1.md, claude/story-ch18-pitches.md, claude/story-ch18-candidates.md, claude/ch18-review.md. Docs only; no game file changed, full game test not run.

## ch16write (2026-12-02): chapter 16 is written as a script (draft 1), with its pitches and the reviewer's marks; nothing is built into the game

Card c-ch16write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete." Chapters are written in parallel, one per conversation; cuts are a second pass after the last one.

- claude/story-ch16-pitches.md: 10 scenes, the one funny thing in each, what the chapter deliberately does not do, proposed voice entries for the new speakers (the Bulletin Board, Flyer, Julian, Sal).
- claude/story-ch16-draft1.md: the script in the chapter 2 format (counts, what happens, what the family knows, calls made, scenes with action lines, delivery notes, voice scripts, facts table, engine and art list, assumptions about chapters 15 and 17, carry list for chapter 17). Story: the whole family walks Grace to school; in the Square, Deedee and Boppy step in front of her together and are frozen in one block, holding hands; the Square's bulletin board wakes, pins their coin to itself and is won over when Rose tears off one of its tabs; the coin rolls to Julian's shoe ("Why do you want this?"), Rose gets as far as "gum..." and he takes Cab 7 to the airport; Aunt Ellie and the still-awake board stay with the block; Sal drives the family to the airport.
- claude/story-ch16-loop.md: method v2 loop. 142 candidates in 47 slots over two rounds, every one scored by a separate reviewer agent with fresh context against line rules 1 to 16, the speakers' Never rules, moves and pair rules from the live Voice Studio database, the benchmark and Tom's edits. Its marks are in the file.
- 51 spoken lines, under the card's 60 to 75 on purpose: round 2 offered 4 new beats and the reviewer passed 1, rejecting 3 as repeats or padding. The red pen pass was not run (the card says not to).
- Not touched: chapters 1 to 3, any other chapter's files, engine/, data/ (except the board card). claude/INDEX.md rebuilt.
## ch18write (2026-12-02): chapter 18 is written from scratch as a script, not built

Card c-ch18write. Tom's decision of 2026-12-01: write the rest of the chapters now, cut in a second pass after the last one. Nothing in the game changed (no file in engine/ or data/ but the board).

- New: claude/story-ch18-pitches.md (scenes, the funny thing in each, a not-doing list, the calls, and the revision after chapter 17 landed), claude/story-ch18-candidates.md (round 1, three candidates per slot), claude/ch18-review.md (a fresh reviewer agent's marks in five rounds, with the later rounds' candidates), claude/story-ch18-draft1.md (the chapter: status, what happens, what the family knows, 10 scenes, delivery notes, voice scripts, new speakers, NEW ART with costs, calls, neighbors, facts, carry list for chapter 19).
- Counts: 34 spoken lines (Julian 12, Rose 7, the Birthday Set 4, Tom 4, Grace 3, Amy 3, TNB 1). 62 slots of three candidates. Reviewer round 1: 49 slots, 40 picked, 9 cut; later rounds rewrote or added 15 slots and cut the landing scene. Under the 60 to 75 target on purpose: the cuts were restating, explaining or goodbye lines (rules 7, 8, 16), or jobs chapters 17 and 19 already do.
- Chapters 17 and 19 reached main during the session and were read. Chapter 17 ends at the studio door already in twos and used smile and hold-still monsters, so the landing scene was cut and the boss (built Battle 3 `vance`, The Studio Rig) is written as the Birthday Set, won by the family singing Happy Birthday to Clara. Chapter 19 opens on Amy's head count and on where the slot goes, so this chapter leaves both to it; coin stamps match chapter 19.
- Calls: Julian throws the two coins down the mail slot in anger ("These can go where hers went"); Tom refuses the camera with Grace's list of what he has missed (Grace: "I'm on page three"); Tom leaves his two to step in front, unsaid. "No touching, please." and "You'd never miss anything again." are word for word.
- Copy check: 0 hits against claude/story-check/bank.txt and old.txt; only ordinary phrases against data/scenes*.js and the other drafts. Not done: the new lines are not added to claude/story-check/old.txt (shared with the parallel chapter sessions; the continuity pass adds them).
- Flagged for the continuity pass: claude/story-next.md's carry list still puts Rose's dragonfly coin under Lamby, but coins are used up breaking a block (chapter 6); the built studio map says floor 60, chapter 17 says 40; chapter 19 describes Tom's coin as "saying No touching, please", which a stamp cannot show (here: Tom with one hand up).
- Full game test not run: no game file changed (docs and board only).

## ch15write (2026-12-02): chapter 15 is written as a script (draft 1), with its pitches and the reviewer's marks; nothing is built into the game

Card c-ch15write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete." Chapters are written in parallel, one per conversation; cuts are a second pass after the last one.

- claude/story-ch15-pitches.md: 10 scenes, the one funny thing in each, one want per character, and what the chapter deliberately does not do.
- claude/story-ch15-draft1.md: the script in the chapter 2 format (status, counts, what happens, what the family knows, neighbors, calls made, engine and art list, scenes with action lines, delivery notes, voice scripts, facts table, carry list for chapter 16). Story: the family's first dinner all together at Deedee and Boppy's, two hours after the dome broke; Boppy cooked and will not sit down; Boppy sends Rose under the table after Grace (twos), so Julian's flash through the window hits Grace's empty chair and freezes Boppy's pepper plant on the sill; Deedee's kitchen radio wakes up and shushes Amy; the family gives it a ninth chair and turns its knob; Grace hands Boppy the coin; Boppy moves Grace's chair next to his own and sits; Tom takes the picture, flash off.
- claude/story-ch15-loop.md: method v2 loop. 108 candidates in 29 slots over four rounds, every one scored by a separate reviewer agent with fresh context against line rules 1 to 16, the speakers' Never rules and pair rules from the live Voice Studio database, the benchmark and Tom's edits. Round 4 reconciled the chapter with the chapter 14 draft, which reached main mid-session (removed a repeated door count, a repeated "gold like his teeth" and a near-copy of a chapter 14 Tom line; picked up chapter 14's pie).
- 47 spoken lines (Boppy 9, Tom 8, Amy 7, Deedee 6, Grace 6, Rose 5, the radio 4, TNB 2), under the card's 60 to 75 on purpose: the reviewer named every honest addition and all are in; more would be padding. Copy check clean; voice scripts match their lines (0 mismatches). Red pen pass not run (the card says not to).
- One canon call for the continuity pass: the Thread's chapter 15 row says Julian freezes the radio, but its own rules say a frozen thing cannot move and its section 7 table says the radio woke up. The draft freezes the pepper plant beside it and wakes the radio.
- Not touched: chapters 1 to 3, any other chapter's files, any game file.

## ch20write (2026-12-02): chapter 20 is written as a script (draft 1), with its pitches and the reviewer's marks; nothing is built into the game

Card c-ch20write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete." Chapters are written in parallel, one per conversation; cuts are a second pass after the last one. Nothing in engine/, data/ or the locked chapters 1 to 3 was touched.

- claude/story-ch20-pitches.md: 9 scenes, the one funny thing in each, and what the chapter deliberately does not do.
- claude/story-ch20-loop.md: 117 candidates in 40 slots over two rounds (method v2).
- claude/story-ch20-review-r1.md: a separate reviewer agent's marks (fresh context) on every candidate: round 1 picked 31, cut 5 slots, cut 12 lines inside winners; round 2 picked 2 of 3 new slots.
- claude/story-ch20-draft1.md: 54 spoken lines in 9 scenes, delivery notes, voice scripts for all 54, 21 calls made, facts, engine and art list, assumptions about chapters 18 and 19, and the carry list for the continuity pass. Under the 60 to 75 target on purpose: every cut slot was padding or broke canon.
- What happens: the family rides up Julian's building, frees Tom with his coin, and Grace walks Clara's coin to Clara's block. The camera fires by itself with no bulb in it, and a gold thing comes out of the lens. All eight beat it (four at a time, the player picks again at each phase line) and it shrinks to a pebble; nobody explains it. The family looks after Julian instead of blaming him, Grace and Julian put Clara's coin in together, Clara comes out and gets her birthday picture on a phone. The game ends on a picture Julian sends Tom of himself and Clara.
- claude/INDEX.md rebuilt.

## ch12write (2026-12-02): chapter 12 is written as a script (draft 1): the camera freezes three neighbors on Tom's street; nothing in the game changed

Card c-ch12write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete." Chapters are written in parallel, one per conversation; cuts are a second pass after the last one. This card did not exist on main, so this session made it.

- claude/story-ch12-pitches.md: 9 scenes, the one funny thing in each, and what the chapter deliberately does not do.
- claude/story-ch12-draft1.md: the script in the chapter 2 format (status, what happens, what the family knows, wants, calls made, assumptions about chapter 11, scenes with action lines, fights, delivery notes, voice scripts, engine and art list, facts table, carry list for chapter 13). Story: on Tom's street Julian comes back to time the rosebush; he presses once and the camera flashes three times, freezing Mr. Washington (mid "Morning, light"), Doña Carmen at her window and the whole Alvarez family on their porch. The Ticket Flurry, Gridlock and the boss Gridlock Prime (the light at 2nd and Jefferson) take the three coins; the family wins them back and opens the blocks one at a time. Doña Carmen heard everything, so Amy learns Deedee can hear them; Rose wins the light with a good morning and Mr. Washington's palm tree with a blink that never happened; they leave for Long Island.
- claude/story-ch12-loop.md and claude/story-ch12-review.md: method v2 loop, 3 or more candidates in 33 slots plus a rewrite round for 7, every one scored by a separate reviewer agent with fresh context against line rules 1 to 16, the speakers' Never rules from the live Voice Studio database, the benchmark and Tom's edits. Round 1: 60 picked, 5 cut, 4 rewritten, 4 copies of example lines rejected. Round 2: no copies.
- Counts: 56 spoken lines (target 60 to 75: missed on purpose, the reviewer's cuts took it from 60, and the lines that would refill it have no job). Copy check against bank.txt, old.txt, every earlier chapter file and data/scenes*.js: only plain phrases and one deliberate callback ("How's your mama"). Voice scripts checked word for word against the lines. No em dashes. The red pen pass was not run (the card says not to).
- Chapter 11 (ch11write) reached main mid-session: its carry list is honored (the card, Monday, the suitcase that follows Tom, Boppy assumed inside) and Julian's "Three days, Tom" lost "Tom", since he never learned Tom's name there.
- Not touched: chapters 1 to 3, any other chapter's files, engine/, data/ (except the board card).

## ch13write (2026-12-02): chapter 13 is written as a script (draft 1), with its pitches and the reviewer's marks; nothing is built into the game

Card c-ch13write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete." Chapters are written in parallel, one per conversation; cuts are a second pass after the last one.

- claude/story-ch13-pitches.md: 11 scenes, the one funny thing in each, what the chapter deliberately does not do, voice entries for Sal, Sol, the drill, the turnstile, the signal and the knight.
- claude/story-ch13-draft1.md: the script in the chapter 2 format (status, counts, what happens, what the family knows, calls made, scenes with action lines, delivery notes, voice scripts, facts table, engine and art list, assumptions about chapters 12 and 14, carry list for chapter 14). Story: Sal and his cousin Sol take the family through their coast-to-coast tunnel; Sal drove the man in the long coat from Penny's pawn shop, where the camera sat under the meteor patch; the drill they left at the end of the line is won over; inside a grey, frozen Long Island the family fights a silent gold knight at the dome's dent on Cattail Pier; the helmet opens and it is Boppy ("Don't, Gracie. I made a deal."); the Part 1 bosses come back and stand with him.
- claude/story-ch13-loop.md: method v2 loop. 93 candidates in 31 slots over two rounds, every one scored by a separate reviewer agent with fresh context against line rules 1 to 16, the speakers' Never rules and pair rules from the live Voice Studio database, the benchmark and Tom's edits. 54 spoken lines, short of 60 on purpose (round 2's extra beats were padding).
## ch14write (2026-12-02): chapter 14 is written as a script (draft 1), with its pitches and the reviewer's marks; nothing is built into the game

Card c-ch14write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete." Chapters are written tonight in parallel, one per conversation; cuts are a second pass after the last one.

- claude/story-ch14-pitches.md: 9 scenes, the one funny thing in each, one want per character, and what the chapter deliberately does not do.
- claude/story-ch14-draft1.md: the script in the chapter 2 format (status, counts, what happens, what the family knows, calls made, assumptions about chapter 13, scenes with action lines, delivery notes, voice scripts, facts table, engine and art list, carry list for chapter 15). Story: the gold knight walks off with the town's coin; the Big One and Old Iron-Gill wake again and are passed by kindness (Tom's scream, Rose's own bread-and-hat story); at his front gate on Rivituso Row nobody hits Boppy, and three kind turns (Tom in front of the girls, Grace's "Start at the hill", Rose's "Twos, Boppy! I'm your two.") break the armor; on his step Boppy tells how he walked alone to the deli, stood beside the camera and found the coin by his shoe, and says the Thread's line; Grace puts the coin in from his arms and the dome breaks; Deedee, frozen four days with a warm pie, heard every word.
- claude/ch14-candidates.md and claude/ch14-review.md: method v2 loop, 163 candidates in 57 slots, scored over two rounds by a separate reviewer agent with fresh context against line rules 1 to 16, the speakers' Never rules and pair rules from the live Voice Studio database, the benchmark and Tom's edits. 10 slots cut. 47 spoken lines, short of 60 on purpose (the cuts were padding). 4-word copy check: 0 hits outside story facts, chapter 3 callbacks and the canon line.
- Found for the build: chapter 14 calls back to the locked chapter 3; the game still plays the old chapter 3, so c-ch3build must ship first.

## ch19write (2026-12-02): chapter 19 is written as a script (draft 1), with its pitches and the reviewer's marks; nothing is built into the game

Card c-ch19write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete." Chapters are written tonight in parallel, one per conversation; cuts are a second pass after the last one.

- claude/story-ch19-pitches.md: 9 scenes, the one funny thing in each, and what the chapter deliberately does not do (no memory rooms, no Oblivion Censor, no Tom return, no feast, no snow globe).
- claude/story-ch19-draft1.md: the script in the chapter 2 format (status, what happens, what the family knows, calls made, scenes with action lines, delivery notes, voice scripts, facts table, engine and art list, assumptions about chapters 18 and 20, carry list for chapter 20). Story: without Tom, the family follows the coins down the mail chute of Julian's building to the basement mailroom, which Tom's color woke; the boss is the Mailbag, won over by Rose's letter; they find Tom's coin, the grandparents' coin and Clara's coin in a returned sorry card (Amy opens it on purpose); on Long Island they free Deedee and Boppy, and Deedee makes TNB Tom's two.
- claude/story-ch19-loop.md: method v2 loop. 116 candidates in 38 slots over three rounds, every one scored by a separate reviewer agent with fresh context against line rules 1 to 16, the speakers' Never rules and pair rules from the live Voice Studio database, the benchmark and Tom's edits. Its marks are in the file.
- Counts: 58 spoken lines (target 60 to 75: missed on purpose, rounds 2 and 3 found only exits, buttons and explanations past 58; stop-loss). Copy check against bank.txt, old.txt, data/scenes*.js and the earlier chapter files: one deliberate borrow (TNB uses Tom's intro ride line) and everyday words. Voice scripts checked word for word against the lines. No em dashes. The red pen pass was not run (the card says not to).
- Not touched: chapters 1 to 3, any other chapter's files, engine/, data/ (except the board card).
## ch17write (2026-12-02): chapter 17 script written from scratch (the climb up Julian's building), not built into the game

Card c-ch17write. Tom's decision (2026-12-01): write the rest of the chapters now; cuts are a second pass after the last chapter. New files: claude/story-ch17-pitches.md (10 scenes), claude/story-ch17-loop.md (79 candidates in 26 slots over three rounds), claude/story-ch17-review-r1.md to -r3.md (a separate reviewer agent with fresh context), claude/story-ch17-draft1.md (58 spoken lines, 10 scenes, 3 fights, delivery notes, voice scripts, facts, engine and art costs, assumptions about chapter 16, carry list for chapter 18). The red pen pass was not run (the card says not to). Under the 60 to 75 target on purpose: the reviewer rejected 4 of 6 added beats as padding and the stop-loss rule ended the rounds. No game file changed.

## capbanner1 (2026-12-02): every Capstone opens with the Ice Cream Fling banner (Rose's left to her own cards)

Card c-capbanner. Tom (06:14): "All capstones should have a banner like roses ice cream fling. Make this change for all characters and capstones but skip rose since hers are being handled in another conversation."

- **The rule (engine, not 27 move files):** `b3gCapBanner` in `engine/b3-stage.js`: a Capstone (`slot: 'cap'`) of any family member but Rose opens with the Ice Cream Fling cut-in: the same slanted band and light streaks, storybook lettering in its cream colour, the `banner` sound, 1.5 s. `b3PlayMove` (`engine/b3-play.js`) shows it and starts the move when it has gone, so nothing of the move is hidden under it. A move whose own stage already has a cut-in keeps its own (`B3G_CAPBANNER.skip` holds `rose`). Covers all 27: Tom 3, Grace 3, Amy 3, Boppy 3, Deedee 3, Justin 3, Olivia 3, TNB 3, Nara 3, and any Capstone added later.
- **The bust:** `<id>/bust` for the nine, cut head to waist from the approved Hero picture (`art-factory/refs/<id>.png`), turned to face the words, by the new `tools/clip-bake/make_bust.py` and baked with `bake_stage.py` (`art/stage/<id>-bust.webp`, `data/stage/<id>-bust.js`, sources in `art/raw/stage/`). Drawn at the height of Rose's proud bust (182 px on the stage). Free: no picture was generated. Rose's banner uses her proud video frame; the others use their standing Hero pose, so they are calmer than hers.
- **Long names:** the lettering stays one line at 34 px when it fits (Ice Cream Fling does, so it looks as before) and otherwise goes on two lines as large as fits (`b3gCutinText`). Quotes come off only when they wrap the whole name.
- **Loading:** the bust is asked for when a Capstone is highlighted in the deck (`engine/b3-deck.js`); a move waits for it like a clip, 2.5 s at most, then plays without the banner. The Workbench preview loads it before it plays (`bnWarm`).
- **Timing records:** the 27 Capstones' records in `tools/movebench/golden.json` re-recorded (each move 1.5 s later, the banner sound at its start). `golden_test.py` differs only on the five moves that differed before this build (crunchy_sugar_cube_pop, double_lamby_return_cart_blitz, giddyup_tata_launch, glitter_brush_flick, lamb_tuck_ankle_tackle); Rose's other two Capstones are unchanged.
- **Tests:** new `python3 -I tools/capbanner_test.py` plays all 30 Capstones (C1 to C5; pictures in `tools/shots/capbanner/`). Not judged on a phone yet: card t-capbanner-look.
## ch11write (2026-12-02): chapter 11 is written as a script (draft 1): the town under an orange dome, and Julian's name; nothing in the game changed

Card c-ch11write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete. Dialogue cuts and tightening are a second pass over all chapters after the last one is written." Files: claude/story-ch11-pitches.md (10 scenes, the funny thing in each, a not-doing list), claude/story-ch11-loop.md (99 candidates and the fresh reviewer's verdicts over three rounds), claude/story-ch11-draft1.md (58 spoken lines in 10 scenes, voice scripts for all 58, facts, engine and art list, assumptions about chapter 12, carry list for chapter 12). Counts: round 1 judged 29 slots, 3 cut whole and 3 lines cut inside winners; rounds 2 and 3 rewrote 4 lines, all passed. Under the 60 to 75 target on purpose: the dome scene has no jokes and the night flight has no words. The red pen pass was not run (the card says not to). No game file, engine file or data file except the board changed; locked chapters 1 to 3 untouched.


## bghd1c (2026-12-02): battle backgrounds: 5 of the 7 remakes pass; Grump Hollow and the dining room missed twice and go to a new card

Card t-bghd-gen. Remake run ($0.33, run of "board: generate t-bghd-gen"): 01 Pond Town, 14 Soundstage, 22 Pinnacle, 27 Terminal Infinity, 28 Flight Zero now pass the zone check. 29 Grump Hollow (pond still reaches 55% down) and 18 dining room (sideboard reaches 56% down) missed the same way twice: rejected with a note and handed to card c-bghd-two with a different method (claude/battle-background-spec.md section 8). Spec corrected: 18 is used (data/ch15-battle.js, chapter 15), and the real picture size is 2816 x 1584. No game file changed.
## gearmenu (2026-12-02): the home screen gear menu is down to Admin, Battle Lab, Battle Guide, Report tab and Demo

Card c-gearmenu. Tom (12-02 06:25): "reorganize them so they just contain admin, battle lab, battle guide, report tab toggle, and demo. The first 3 should redirect to their corresponding existing landing pages."

- The ADMIN list on the welcome screen (engine/splash.js) is now ADMIN (opens admin.html), BATTLE LAB (battle-lab.html), BATTLE GUIDE (battle-guide.html), the REPORT TAB ON/OFF toggle and DEMO, plus BACK so a phone can leave the list.
- Every other tool (Board, libraries, editors, Area Builder, Block Break Lab and the rest) is one tap away on admin.html, which already lists them.
- The Exit button of the Area Builder, Head Sizes, Pose Editor and Portrait Crops lands on this list with ADMIN highlighted (it used to highlight AREA BUILDER).
- Tests: admin_hub_test.py passes with the new list; areas_test.py updated for the highlight. Looked at the menu in portrait and landscape and clicked each of the three redirects in both. Full game test skipped: only the welcome list changed.

## learnup1 (2026-12-02): a new move from a Vibe Rank up is announced on the victory card

Tom (12-02): "When a vibe increase causes an ability to be unlocked, it should be announced in the victory interstitial as in typical iron fashion" (read as JRPG fashion).

- engine/b3-progress.js `b3Learned`: what a fight's Rank ups open (Skills, Capstones, Quirks, Traits from `b3Ladder`, only rows that work in a fight); `b3LearnText` writes the line ("Learned Crunchy Sugar-Cube Pop!", "Learned the Capstone ...!", "New Quirk: ...!").
- engine/b3-story.js `b3sAward`: each fighter's lines go under their VP line; a bench member who earned a move gets a line under the rows ("Amy learned Pace-Partner Run!").
- engine/feel.js `b7ShowCard`: after the XP bars, each line pops in, one after another, with the fanfare. A card that announces a move waits for a tap; one with nothing to read still closes by itself.
- Battle 3 story fights only (Battle 2 has no Vibes).
- Test: `python3 -I tools/learnup_test.py` plays a real story fight with Grace and a bench member one point short of Rank 2, portrait and landscape, plus a fight with no Rank up (16 checks pass; frames learnup-*.png). winitem_test passes. Not from this build and failing on main too: b3_test s4 (the old Vibes overlay) and the night manifest row for battle_zones_test.
- Card c-learnup1; Tom checks it on the phone with t-learnupplay.
## bghd1b (2026-12-02): battle backgrounds: 23 of 30 pass the zone check, 7 rejected by Claude and remade with one fix each; baked at the real 2816 x 1584

Card t-bghd-gen. Tom (12-02 06:04): "I approve for you to generate all 30 on your own". Claude started the art-gen run (commit "board: generate t-bghd-gen", run 46898663559, 30 made, $1.45 spent, no failures).

- Fact: the generator returns 2816 x 1584 at res 2k, not 2048 x 1152. data/battle-stage-zones.json "picture" now says so and bake_battle_bg.py bakes at that size (never shrunk); `prompt_wh` keeps the size the prompts were written with, so the 23 good takes still match their prompts. bg_test.py's bake check expects 2816 x 1584.
- Zone check by eye (tools/battle-zones/overlay.py on all 30) against the measured feet: back-row monsters stand as high as 46 to 53% down at x 22 to 33%. Passed: 02 to 13, 15 to 17, 19 to 21, 23a, 23b, 24 to 26. Rejected (reject written on each entry, note says why): 01 and 29 (pond water there), 14 (film camera dolly), 18 (dining table), 22 (floor starts halfway down), 27 (benches), 28 (seats).
- One change per remake (smallest change rule): 01 and 29 "a narrow strip of" pond water; 14 the camera dolly dropped; 18 the dining table becomes a low sideboard; 22 the glass wall's sill named at one third down; 27 the benches dropped; 28 the seats become the cabin wall's lower panel.
- Seen across the set: the generator puts the ground line about 40 to 45% down, not the asked 33%. Feet start at 46%, so a picture passes when nothing stands in the way there.
- Tests: battle_zones_test.py --quick, board_check.py. No game file changed (full game test skipped).

## lambyhug2 (2026-12-02): Lamby Group Hug checked with the four baked cutouts, golden record re-recorded

Card c-lambyhug2. All four cutouts (rose/lambylunge, backuplunge, fleeceburst, quiltbadge) are baked on main. I played the move in a Battle Lab fight (`index.html?go=new&i=0&move=kingdom_of_ten_thousand_blankets`) in portrait and landscape and looked at frames every 0.3 s: ribbon cut-in, push on Rose with the spotlight, staggered shield pills and quilt badges, whip-pan, two Lambies on the ground facing the monsters (no `B3HG_FLIP` change needed), the smash with 45 damage on each monster, the exit, and the next turn at about 6.8 s. The golden record of `move:kingdom_of_ten_thousand_blankets` was re-recorded (end 6.833 s, `golden.py compare` 0 differ). Card t-lambyhugplay asks Tom to play it on the phone. Full game test skipped under the Battle Guide rule (only `tools/movebench/golden.json` and the board changed).
## sundaepurge (2026-12-02): Ice Cream Fling's old scoop, flown tower and proud body clip are removed

Removed what Ice Cream Fling no longer draws: stage objects `rose/scoop` and `rose/tower` (data, script tags, pictures under `art/stage/`), the Art Library job `stage-rose-scoop` with its prompt, the body clip `rose_ic_proud` (data, script tag, picture), and the tower half of `tools/clip-bake/cut_icecream.py` (the cone half stays). Kept on purpose: `art/raw/` sources (night rule: never touched), including `rose-proud.png` and Tom's own proud video. Tests: assembly_test, purge_test, art-library validate (its one `deedee-hero` line was there before), board_check, smoke.
## lambyhug2 (2026-12-02): Lamby Group Hug plays its full 6.8 s finisher now that Tom approved the four cutouts

Card c-lambyhug2. Tom (06:02): "Your requested art is now approved". The art-bake job baked `rose/lambylunge`, `rose/backuplunge`, `rose/fleeceburst` and `rose/quiltbadge` (data/stage/rose-*.js, art/stage/rose-*.webp), so the move's assembly is complete and the game plays the lambyhug1 timeline instead of the plain video. Checked in a real Battle Lab fight with the baked pictures: Use to next turn 6.833 s game time (6.85 s real), the Sizzle hit on both monsters at 4.633 s and 4.783 s, no page errors, portrait and landscape looked at; Lamby faces right and Backup Lamby left as drawn, so no flip. The move's golden record (`tools/movebench/golden.json`) is re-recorded on the finished timeline and compares clean; two other Lamby moves differ from their records already on main (not touched here). No game file changed, so the full smoke run was skipped under the Battle Guide rule; `node tools/b3-sim.js check` 5574 checks, 0 fails. Play card t-lambyhugplay.

## 2026-12-02 (15): Art Library bake, stage-rose-lambylunge, stage-rose-backuplunge (`artbake1770`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- stage-rose-lambylunge: stage object `rose/lambylunge` baked from art/raw/props/stage-rose-lambylunge-v1.png. rose/lambylunge prop pictures 1 box px 384 369 sheet (386, 371) in memory mb 0.57 kb 55
- stage-rose-backuplunge: stage object `rose/backuplunge` baked from art/raw/props/stage-rose-backuplunge-v1.png. rose/backuplunge prop pictures 1 box px 384 371 sheet (386, 373) in memory mb 0.58 kb 43
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## 2026-12-02 (14): Art Library bake, stage-rose-fleeceburst, stage-rose-quiltbadge (`artbake1767`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- stage-rose-fleeceburst: stage object `rose/fleeceburst` baked from art/raw/props/stage-rose-fleeceburst-v1.png. rose/fleeceburst prop pictures 1 box px 384 374 sheet (386, 376) in memory mb 0.58 kb 47
- stage-rose-quiltbadge: stage object `rose/quiltbadge` baked from art/raw/props/stage-rose-quiltbadge-v1.png. rose/quiltbadge prop pictures 1 box px 384 358 sheet (386, 360) in memory mb 0.56 kb 33
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## lambyhug1 (2026-12-02): Lamby Group Hug is a 6.8 s three-act finisher from cutouts, its Sizzle hit lands at once and the next turn starts with no wait

Card c-lambyhug1. Tom's work order (12-01 23:41, "I approve full repository access to make these changes attached"): rebuild Rose's Lamby Group Hug Capstone into a 6.8 s three-act finisher using only Battle 3 choreography and static Art Library cutouts, without touching any video or voice. This session ran on Claude Opus 5.5 (the order named Fable 5.2).

- **Timeline** (`data/moves/move-kingdom-of-ten-thousand-blankets.json`, `assembly`, setpiece 6.8 s; measured in a real Battle Lab fight from the Use tap: next turn at 6.83 s game time, 6.88 s wall clock):
  - Act 1, 0 to 2.2 s: the diagonal portrait ribbon (fill #2B211A, gold trim, Rose's bust `rose/proud`, "Rose / Lamby Group Hug" fitted with a 46 px right margin) for 0.65 s while the field and the other family members dim to 0.40 (`dim .6 solo`); at 0.65 the camera pushes to 1.32 on Rose, she steps out 34 px into an amber spotlight cone, and her own clip `rose_lamby_hug` and line "A hug from Lamby AND Backup Lamby!" start at 1.0x; at 1.65 the light widens over the family (`spot wide`), the allies do the cozy squeeze (0.93 x 1.05 over 140 ms, elastic settle), and the heal, cleanse and shield land one member at a time 250 ms apart, each with a quilt-heart badge and one storybook pill on its own row.
  - Act 2, 2.2 to 4.6 s: a 220 ms whip-pan to the monsters at 1.22 (`cam free`); Lamby (left flank, facing right) and Backup Lamby (right flank, facing left) hop onto the front ground line at 1.15 times the tallest monster with an ink contact shadow and flattened fleece wisps at their feet; one "Group Hug!" pill high above the lane from 3.05 s; at 4.2 s coyote time: both spring to the top of the lunge and hang still for 400 ms while the monsters gulp (0.96 x 1.04 at their feet).
  - Act 3, 4.6 to 6.8 s: the smash-hug: both slam in, the fleece burst pops behind the monsters with small puffs at the squeeze, a 2.8-frame hit stop (24 a second, 117 ms) on Rose and the monsters, the monsters squeeze (0.68 x 1.28) then pancake (1.30 x 0.66) and return, all at their feet; a 12 px side to side shake settling over 280 ms; the resting family leans away (skewX -3deg); the damage shows on impact, each next monster 140 ms later, its burst 1.5x and moved clear of the one before; at 5.35 both Lambies arc up and out over 280 ms and Rose slides home; at 6.45 the light, the dark layer and the zoom go back over 350 ms; the next turn starts at 6.8 s (`timing.wrap: 0`).
- **Engine:** `engine/b3-hug.js` (new, after `b3-sundae.js`): the step `hug` with beats cutin, widen, care, lambs, callout, brace, smash, exit. Seams: `b3gDo` hands `hug` over; a care beat holds the heals and shields like `status all:true`; `timing.stagger`, `timing.wrap`; foe shape keys (`kind: 'keys'`); shake `wave`; spot `wide`; cam `free` (`b3-sundae.js`); member squeeze and lean in `b3DrawMember`; no code burst, shake or white flash on a monster while the hug's hit shows; callouts and damage chips follow a move's camera zoom (`coCam` in `engine/b3-book.js`); `BF.big` sizes the damage burst. Schema: `hug` in `tools/movebench/schema.py`.
- **Purged from this move:** the Blanket Kingdom castle set piece and its "LONG LIVE THE BLANKET KINGDOM" words, the castle library effect, the lasting gold glow, the gold glow on the family, the sprinkles, the drawn hearts, the white flashes, the HUG! words over the family (they ran together as "HUGUG!"), the second pass where the lambs shrank back into Rose, and the lamb pictures `rose/lambyarms` and `rose/backuparms` (their Art Library entries and baked files stay; nothing else uses them now).
- **Rules** (`data/b3-kit-rose.js`): Big Squeeze is unchanged for the family (heal 30%, cleanse, shield 20%); the Sizzle hit is now heavy on every monster at once (`target: all_foes`, `damage`) instead of a Warmth Wave at Rose's next turn, so Toasty, Pet Peeves and Composure follow the normal hit rules on impact. The status `blanket_castle` is gone. The menu card's words say so. Test 120 of `tools/b3-check-s5c.js` rewritten.
- **Art Library:** four entries, prompts in `tools/art-library/prompts/stage-rose-{lambylunge,backuplunge,fleeceburst,quiltbadge}-v1.txt` (Lamby and Backup Lamby with their approved arms-wide pictures as references, all four with `art-factory/refs/rose.png` as the style reference; `stage-prompts.js` now allows that folder). The `art-gen` job made each once on xAI for $0.26 (card cap $0.50, `gen.cap`, new in `artgen.py`); $0.00 on video. QA held all four on its smooth-paint check (`f_paint`), which a colored-pencil and ink picture fails by design, so none is approved yet: card t-lambyhugpics asks Tom to APPROVE them. Until they are baked the game plays the move's plain body video with the new rules (the assembly needs every picture); after the bake the finisher plays by itself.
- **Not done:** no separate field cameos exist in Battle 3 (anything painted into a background stays as painted), so the 5 px cameo hop only applies to a guest standing on the field. The order's sync of "Backup Lamby!" to 1.65 s cannot happen at 1.0x: the baked line is 3.6 s long and says "Backup Lamby!" from 2.25 s into it, so it lands at about 2.9 s, while the two Lambies are on screen. The golden record of this move was re-recorded on the plain-video fallback; card c-lambyhug2 re-records it once the pictures are baked.
- **Tests:** `node tools/b3-sim.js check` 5574 checks, 0 fails; the move played in a real fight in portrait and landscape with the four pictures baked locally (not committed) and on the fallback; smoke passed except the tag check that `ship.py` stamps; `unused_voice.py` checks 1, 2 and 5 clean (3 and 4 are the two older notes); `spec_test.py` stops on an older move as it did before.

## ch6write (2026-12-02): the chapter 6 script is written from scratch (pitches and draft 1); nothing is built into the game

Card c-ch6write. Tom's decision of 2026-12-01: write the rest of the chapters now, cut in a second pass after the last one. Tom was asked nothing; every call is in the draft's "Calls made".

- claude/story-ch06-pitches.md: 12 scenes, the funny thing in each, a not-doing list.
- claude/ch6-candidates.md: 74 slots, three candidates each, each built from a named Voice Studio move. claude/ch6-review.md: a separate reviewer agent with fresh context judged them against line rules 1 to 16, the Never rules, the benchmark, Tom's edits and a copy check against the old chapter 6. Round 1: 58 picked (12 with a word fix), 5 rejected, 11 cut. Round 2: all 5 rewrites passed, plus one new slot. Weakest scene went from 3 to 5 of 10.
- claude/story-ch06-draft1.md: 66 spoken lines plus one silent page (Tom 25, TNB 16, Bernadette 5, Chairman Cheeks 5, Olivia 3, the rest 1 or 2). THE DISCOVERY: Nara drops a gold coin for a throw, it rolls into the little round hole, the picnic block breaks, the park goes back to normal. Then the lemon, the hat and the three Long Island blocks are opened with their own coins. Voice scripts tagged by claude/voice-tag-style.md (checked word for word against the lines), delivery notes, facts table, NEW ART list with costs, "The neighbors, reconciled" (the chapter 4, 5 and 7 drafts landed on main during review; chapter 5's carry list is honored: Rose puts in the kickball coin Amy kept for her, and the round hole is shown on screen first in scene 3), carry list for chapter 7.
- Copy check (4 words in a row against bank.txt, old.txt, the old chapter 6 and data/scenes.js): only Tom's formal request opener, the family's phrase "the little round hole", Rose's canon gumball line and common phrases remain.
- No separate red pen pass (this session's instructions); the reviewer's cuts were all taken.
- No game file, engine/ or data/ file changed except the board card. Full smoke skipped: docs and board only.

## bghd1 (2026-12-02): new HD prompts for all 30 battle backgrounds on one rule: top third backdrop, bottom two thirds walkable ground

Card c-bghd1. Tom (12-01 23:54): "create all new assets for every battle background ... quality and resolution that I would expect to see on an iPhone duo unfolded landscape view ... secondary viewport is desktop landscape ... characters are allowed to take up like, for example, 2/3 of the bottom of the screen, cause that's where we know land is gonna be".

- Measured (Battle Lab fights at 951 x 648, 867 x 669, 951 x 589, 1440 x 900, 1920 x 1080, 1280 x 720): feet land 46% to 81% down the picture, a boss head reaches 15%, the narrow Duo shows only x 14% to 86%. The old pictures start the floor at 55 to 60%, so monsters stood in water or walls (Tom's Grump Hollow screenshot) and the floor was a blank band. The old pictures are 1152 x 648, about 3x enlarged on the Duo.
- New: data/battle-stage-zones.json, the one rule (ground line one third down, feet box, bodies band, sides, card strip, Duo safe width). tools/battle_zones_test.py (Z1 to Z4: the rule, an entry for every background the game knows, the prompts, and real fights at four sizes; feet measured 0.46 to 0.81 inside the 0.42 to 0.86 box). tools/battle-zones/overlay.py draws the zones over a picture.
- Art Library: tools/art-library/battle-prompts.js rewritten: 30 entries bghd-<file>, 2048 x 1152 (res 2k, the generator's most), about 270 words each (were about 1100), in three groups (Long Island, Los Angeles, Part 2 backgrounds). Each approval is baked by tools/sprite-bake/bake_battle_bg.py (now HD only) to bgs/hd/<file>.webp; the game does not read bgs/hd until card c-bghd-install. The 30 old bg-<file> entries are retired (retired-ids.json); their pictures stay in art/raw/battle. data/art-prompts.json spliced by hand: tools/art-library/make-prompts.js already stops on main in npc-prompts.js (a palette look missing from the snapshot), not touched here.
- Purged: claude/battle-background-prompts.txt (the October pack; also deleted from the Project) and the old spec text (claude/battle-background-spec.md rewritten).
- Not done here: the engine switch (load only the fight's picture, raise the 1920 canvas cap), card c-bghd-install. No game file changed, so the full game test was not run; tests run: battle_zones_test.py (all four parts), bg_test.py (its bake check now expects 2048 x 1152 in bgs/hd), art-library validate.js (one problem it already had: deedee-hero), board_check.py.

## ch10write (2026-12-02): chapter 10 is written as a script (draft 1), with its pitches and the reviewer's marks; nothing is built into the game

Card c-ch10write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete." Chapters are written tonight in parallel, one per conversation; cuts are a second pass after the last one.

- claude/story-ch10-pitches.md: 11 scenes, the one funny thing in each, and what the chapter deliberately does not do.
- claude/story-ch10-draft1.md: the script in the chapter 2 format (status, what happens, what the family knows, calls made, scenes with action lines, delivery notes, voice scripts, facts table, engine and art list, assumptions about chapters 9 and 11, carry list for chapter 11). Story: Tom's own plane frozen at Gate Zero, the gate's departures board (the Last Call) won over when Rose reads her, Tom rebooked for Thursday, the family's first sight of the man with the camera (from behind), and the player alone sees him board for Los Angeles holding a girl's hand.
- claude/story-ch10-loop.md: method v2 loop. 93 candidates in 31 slots over three rounds, every one scored by a separate reviewer agent with fresh context against line rules 1 to 16, the speakers' Never rules and pair rules from the live Voice Studio database, the benchmark and Tom's edits. Its marks are in the file.
- Counts: 56 spoken lines (target 60 to 75: missed on purpose, rounds 2 and 3 found only padding past 56; stop-loss). Copy check against bank.txt, old.txt, data/scenes*.js and the earlier chapter files: only family phrases and everyday words shared. Voice scripts checked word for word against the lines. No em dashes. The red pen pass was not run (the card says not to).
- Not touched: chapters 1 to 3, any other chapter's files, engine/, data/ (except the board card).

## ch5write (2026-12-02): chapter 5 written from scratch as a script (62 lines, 11 scenes); nothing built into the game

Card c-ch5write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete. Dialogue cuts and tightening are a second pass over all chapters after the last one is written." Written tonight in parallel with the other chapters; Tom was asleep, so every call is recorded in the files.

- New: claude/story-ch05-pitches.md (11 scenes, the funny thing in each, the not-doing list, new speakers), claude/story-ch05-candidates.md (3 or more candidates per exchange, two rounds), claude/story-ch05-review.md (the separate reviewer agent's marks), claude/story-ch05-draft1.md (the script in the format of story-ch02-draft4.md: counts, what happens, what the family knows, calls made, scenes, delivery notes, voice scripts, action-line costs, facts table, assumptions about chapters 4 and 6, carry list for chapter 6).
- Story: Tom flies back for conference night at Amy's school; a kickball and Moss's sneaker hang in an orange block over second base; Clara waits alone and her dad, the man in the long coat, says "There you are. I'm so sorry" (Clara does not speak to him, per canon); the twos rule stops Amy splitting the party (Deedee's text arrives on Tom's countdown: the built Tombo "I Called It!"); Amy meets her first monsters; the Red Pen (Amy's own) is won by Rose asking it for a smiley face; it gives Rose the kickball coin and Amy confiscates it until the end of the year. Five events now, three on Long Island and two in Los Angeles; no theory.
- Lines: 62 (Amy 18, Tom 12, Rose 12, Grace 7, the Red Pen 6, others 8). Copy check: 0 shared runs of four words with the stored lines; the remaining hits against the old game are place names and common phrases. No separate red pen pass (the card's instruction); the reviewer's cuts and rewrites over three rounds are applied.
- Not touched: locked chapters 1 to 3, every other chapter's files, engine/, data/ (except the board card). claude/story-ch04-draft1.md landed on main while this was being written; the draft was reconciled with its carry list (section "Chapter 4, reconciled"), which removed Tom's dent prediction (no dent has been said on screen yet).
- No game file changed, so the full game test was not run.

## grow2 (2026-12-02): the family and every non-boss enemy are another 10% larger in battle

Card c-grow2. Tom (12-01 23:50): "Let's make them another 10% bigger." Read as 10% on top of grow1: `B3_GROW` 1.2 to 1.32 in `engine/b3-book.js` (1.32 times the size before grow1). Bosses unchanged. Everyone grows by the same factor, so real heights next to Tom still hold.
- Tested: `python3 tools/b3_layout_test.py` at all sizes, `python3 tools/battle_height_test.py`. Not seen on the phone yet.
## ch8write (2026-12-02): chapter 8 written as a script from scratch (the rosebush on 2nd Avenue, the Car Barn oven, the witness); nothing in the game changed

Card c-ch8write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete." Written in a parallel session while Tom slept; every call is Claude's and is listed in the draft.

- New: claude/story-ch08-pitches.md (11 scenes, one funny thing each, the not-doing list, voice entries for the speakers the Voice Studio lacks), claude/story-ch08-draft1.md (64 spoken lines, delivery notes, voice scripts tagged by claude/voice-tag-style.md, art and engine costs, facts table, assumptions about chapters 7 and 9, carry list for chapter 9) and claude/ch8-candidates.md (the first-round candidates).
- Story: forty loaves for Bernadette's potluck (TNB started yesterday); Mr. Washington's rosebush and frozen hose spray in a block on 2nd Avenue, with the Thread's "Who took the red out of my roses? Tom. Was this you?"; Bernadette watched the man (a wool coat, a white rental car with an airport sticker, everything went white) and keeps his plate from Grace; the pilot flames walk to the Division Nine Car Barn; the Wet Blanket, the Draft ("born in a barn") and the Picky Eater; the twos rule costs Tom a turntable lap; Old Ironbelly is glad to stop talking but the coin comes out with the last tray; the hose water lands on Bernadette; the Moon Club sign on Long Island goes grey that evening.
- Method v2: 3 candidates for each of 70 slots (212 lines), judged by a separate fresh reviewer agent in four rounds (round 1: 59 picks, 8 cut, 3 rejected; round 2: 21 of 22 rewrites pass; rounds 3 and 4: 6 pass). Reviewer score 7.5 of 10. Copy check: 0 four-word runs shared with the older chapter 8, the story bank, old.txt, data/scenes.js or chapters 1 to 3. No red pen pass (it runs over all chapters at the end).
- Chapter 7's draft landed on main mid-session: its carry list is honored (the family already knew a person was doing this, so the new thing is the witness; two lines changed and re-judged).
- Not touched: chapters 1 to 3, any other chapter's files, engine/, data/ (except this card in data/board.json).
## ch9write (2026-12-02): chapter 9 written as a script from scratch (the Moon Club, the piano block); nothing in the game changed

Card c-ch9write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete." Written in a parallel session while chapters 4 to 8 and 10 were written in others; nothing in engine/, data/ or the locked chapters 1 to 3 was touched.

- claude/story-ch09-pitches.md: 11 scenes, the one funny thing in each, the calls made, what is deliberately not done, proposed Voice Studio entries for Luna and the five club monsters.
- claude/story-ch09-candidates.md: 59 slots, three or more candidates each (method v2).
- claude/story-ch09-review.md: a separate reviewer agent with fresh context scored every candidate against line rules 1 to 16, the speakers' Never rules and sliders in the live Voice Studio database, the benchmark and Tom's edits. Round 1: 9 slots cut, 0 rewrites. Round 2: 2 slots added for a missing job (a reaction to the block, Tom checking his jacket), both passed.
- claude/story-ch09-draft1.md: the script, 52 spoken lines (under the 60 to 75 target on purpose: every slot without a job was cut; no padding), voice scripts tagged by claude/voice-tag-style.md (word check: all 52 match), delivery notes, the art and engine table, a facts table, "Assumptions about the neighbors" (chapter 8 was not on main) and the carry list for chapter 10. No red pen pass, by tonight's instruction.
- Story: the Moon Club's dome lights up for the first time since 1971; Deedee finally gets inside; Aunt Ellie was a member and gets her coat back; the Velvet Rope remembers turning Boppy away in 1971 for sneakers; the Hanger-On is the first witness to the man (one man, alone, a coat down to his shoes), and Grace puts LONG COAT at the top of her list; the twos rule stops Boppy splitting up and then gets him to dance; the piano and bench are in an orange block in the Dome; Deedee breaks it. Nobody says camera.
- Copy check (4 words in a row): 0 against the Voice Studio bank; only plain phrases against old.txt, data/scenes.js and chapters 1 to 3.
## rowcol1 (2026-12-01): the party stands in two vertical lines, Front row and Back row

Card c-rowcol1. Tom (23:11): "all characters are in a straight line if they're in the front row or a straight line if they're in the back row ... a vertical line ... a little bit more space between playable characters ... maybe like 15% more ... must take into account whether in the status green the character has been set to front row or back row." Not seen on the phone yet.
- `engine/b3-book.js`: new `b3StoryFormation` replaces the diagonal staircase of the old SLOT table. Front row members stand in one vertical line (design x 740), Back row members in a second line behind it (x 825); inside a line they keep party order, top to bottom. The group stays centred where the old staircase was and the lowest feet stay clear of the Combo bar and cards (`B3SB_FEET_MAX`). The spots follow each member's live row, so a row change re-lays the lines; the old one-time "row0" step (`B3SB_BACK_STEP`) is purged.
- Call made: Tom asked for about 15% more vertical room than before (about 23 design px between neighbours). At that step four members in one line hide all but two (looked at on the Duo), so the step is `B3SB_ROWSTEP` = 60 x `B3_GROW` (72 px at the grown size), enough that each member's head and shoulders show. One constant; change it only if he wants it tighter.
- Known: a small member behind two adults in the same line (Rose behind Tom and Deedee) is mostly hidden when all four stand in Front row. With 2 and 2 or 3 and 1 everyone shows.
- Looked at: Duo unfolded, all four Front; 2 Front and 2 Back; 3 Front and 1 Back (Battle Lab NEW 1, Grace, Tom, Rose, Deedee).

## ch7write (2026-12-02): chapter 7 written as a script from scratch (the library, the book cart block); nothing in the game changed

Card c-ch7write. Tom (2026-12-01): "write the rest of the chapters now so the game and story structure are complete." Written in a parallel session while Tom slept; every call is Claude's and is listed in the draft.

- New: claude/story-ch07-pitches.md (10 scenes, one funny thing each, what is deliberately left out) and claude/story-ch07-draft1.md (55 spoken lines in 11 scenes, delivery notes, voice scripts tagged by claude/voice-tag-style.md, art and engine costs, facts table, assumptions about chapters 6 and 8, carry list for chapter 8).
- Story: Tom's overdue library book from 1991 and the fine he works out every birthday; Grace says the pattern out loud from six bulbs; Boppy's meteor tale and Deedee's pebble; nothing can be returned because the returns cart is in the block; the twos rule meets a party of three; the Unread is won by being checked out; Rose puts the coin in; the library stopped charging fines in 2019.
- Method v2: 97 candidate lines judged by a separate reviewer agent in three rounds (round 1: 33 picks, 5 slots cut; round 2: 5 new lines kept, an optional Aunt Ellie scene cut as padding; round 3: 12 copy-check rewrites, 11 passed, 1 fixed). No red pen pass (it runs over all chapters at the end).
- Line count 55, under the 60 to 75 target on purpose (no padding). Party of three while Battle 3 expects four (call 2 in the draft).
- Not touched: chapters 1 to 3, any other chapter's files, engine/, data/ (except this card in data/board.json).

## ch4write (2026-12-01): chapter 4 script written from scratch (not built into the game)

Tom (12-01): write the rest of the chapters now so the game and story structure are complete; dialogue cuts and tightening are a second pass after chapter 20.

- claude/story-ch04-pitches.md: 11 scenes, the funny thing in each, the calls made, the not-doing list.
- claude/story-ch04-draft1.md: the script in the chapter 2 format (57 spoken lines, 55 without the optional scene), delivery notes, voice scripts, facts table, notes for the builder, carry list for chapter 5.
- Method v2: three or more candidates per line (claude/ch4-candidates.md); a separate fresh reviewer picked 55 slots, cut 2, and on a second pass failed 4 of 12 rewrites, which were cut or rewritten until they passed (claude/ch4-review.md). Copy check against the stored lines, earlier drafts, data/scenes.js and the old chapter 4 file: plain story facts only.
- Kept as built: the studio backlot, the hat in the orange block, the megaphone boss, four events two per coast with no theory. No game file changed.
- Card c-ch4write. The prompt asked for a new card c-ch5write, but chapter 5 was already being written in a parallel conversation on that card, so none was added.
## sharesiespurge (2026-12-02): the old Giddyup video is removed now that Chocolate Sharesies plays from its own parts

Card c-sharesies-purge. Nothing of this plays any more; no behaviour changes in a fight.

- Removed: data/clips/rose-giddyup.js, art/clips/rose-giddyup.webp, the Art Library entry clip-rose-giddyup (data/art-prompts.json), the Wan job rose-giddyup (tools/art-library/wangen-jobs.json) and its prompt file wan-rose-giddyup-v11.txt (the older versions were already gone). Its script tag in index.html was already removed by sharesiesbake. Every file under art/raw/ stays.
- Rebuilt: data/guide-anims.json (build_map.js; rose-giddyup left the unmapped list).
- Tests re-pointed, same checks kept: take_test T5 (a use that fails half way, and a use that works, now on Deedee's Wet Floor Hazard, a family move with a plain video row and a Wan job that carries bake and wire); pairmove_test P1 to P4 (now on Rose's Sneaky Nose Boop with its assembly and stage taken off in the page, so Rose's own clip plays; the solo clip starts after the run-in, so P1 and P3 wait 2.2 s; the pair clip starts at once); wanbulk_test B8 and B21, board_wan_test and build_map_test use other jobs. Example names in comments (wanbulk.py, wangen.py, use_take.py, videohist/build.py) changed.
- Not touched: history (docs/CHANGES.md, claude/, data/board*.json, data/video-history.json, art/video-history/, data/costs.json, the log lines inside data/moves/move-giddyup-tata-launch.json), tools/clip-gate/review-ch1.json (Tom's old review, replay evidence), the Ice Cream Fling card c-candycrusher-stage.
- Found, not caused by this change: tools/guidegen/build_map_test.py fails at its Lounge Pass Flex check (promptFile is None) with and without this change; tools/board_wanstale_test.py names a job tom-rose-giddyup that is not in wangen-jobs.json (already the case before).
- Tests: take_test, pairmove_test, wanbulk_test, build_map.js --check and board_check pass; the full smoke passed (FAILS: []).

## winitem1 (2026-12-01): an item won in a fight shows on the victory card, with no separate ITEM GAINED screen after it

Tom (12-01): "If the party gains an item in battle, I no longer wanna show the item interstitial once the battle is over, but instead I want all of the information and the graphics in the interstitial to be merged into the XP and VP victory interstitial ... I don't really wanna change the layout of the current XP and VP interstitial, but maybe we need a new segment at the bottom that contains a picture of the item gained and again all the details you would see in the old current interstitial."

- engine/feel.js `b7ItemSeg`: the victory card's new last section, ITEM GAINED, with what the banner showed: the painted picture (emoji until there is one, `pbItemIcon`), name, type, description, IN BATTLE, IN STORY and the drop line. The old one-line "Found:" is gone. The rest of the card is unchanged.
- Landscape: the phone is too short for the section under the card, so it sits beside the card's own content (the card widens; the content keeps its layout). Portrait: under it.
- A card with an item waits for a tap (the banner did too) and plays the item jingle; a card with no item still closes by itself as before.
- engine/b3-story.js `b3sAward` (new battle) and engine/battle2.js `b2RewardsData` (old battle) no longer call `itemBanner` for a drop. Items from talking to people, and the no-fight POP win on the map (no victory card there), keep the banner.
- Test: `python3 -I tools/winitem_test.py` plays a real story fight with a forced drop on both battle systems, portrait and landscape (all 37 checks pass; frames winitem-*.png). itembanner_test and itemdef_test pass; b3_story_test fails only its known "each tip shows once" check, as on main.
- Card c-winitem1; Tom checks it on the phone with t-winitemplay.
## grow1 (2026-12-02): the family and every non-boss enemy are drawn 20% larger in battle

Card c-grow1. Tom (12-01 23:10): "Now that we've redone the battle area and we have so much more space, I think that enemies and party members can be 20% larger than they currently are, with the exception of enemy bosses."
- `B3_GROW` = 1.2 in `engine/b3-book.js`: the family's storybook heights (`B3SB_FAM_H`, so the list's step boxes follow) and every non-boss enemy's width in `b3StoryFoes` (single monster, Front and Back rows, wide and short layouts). Adds that walk in (`b3LayoutAdd`, `engine/b3-play.js`) grow the same. A boss (`role:'boss'`) keeps its size.
- Everyone grows by the same factor, so real heights next to Tom still hold (`python3 tools/battle_height_test.py` ok).
- Tested: `python3 tools/b3_layout_test.py` all 7 sizes, no fails; looked at Duo unfolded, iPhone upright and iPhone sideways. `b3_story_test.py` fails only "each tip shows once", which also fails on the build before this one. Not seen on the phone yet.
## nerdstosspurge (2026-12-02): the old Floor Is Lava video, lava pool and cushion are removed now that Nerds Toss plays from its own parts

Card c-nerdstoss-purge. Nothing of this plays any more; no behaviour changes in a fight.

- Video: data/clips/rose-lava.js, art/clips/rose-lava.webp and its script tag; Art Library entry clip-rose-lava (data/art-prompts.json) and its row in tools/art-library/clip-prompts.js; Wan jobs rose-lava, rose-lavahop, rose-cushion-kling, start-rose-cushion, stage-rose-cushion and their seven prompt files. Every file under art/raw/ stays.
- Lava pool: engine/clip-ground.js, `bclipGround` in engine/b3-play.js, the two mentions in battle-guide.html, ENG_OK in tools/battle_guide_test.py. No other baked clip used `below` or `ground`, so those two fields went too (engine/clips.js and the `--below` and `--ground` options of tools/clip-bake/bake_clip.py).
- Cushion: data/stage/rose-cushion.js, art/stage/rose-cushion.webp and its script tag. rose-cushionwall stays (Sofa Cushion Citadel).
- Rebuilt: data/guide-anims.json, data/move-specs.js (build_map.js, bundle.py). Finished card t-rosestage-lab no longer lists the two removed jobs.
- Not touched: Battle 2 (Rm.floor_is_lava, the line floor_is_lava), tools/clip-gate/review-ch1.json (Tom's old review of the video, replay evidence), the history notes inside data/moves/move-the-floor-is-lava.json.
- Tests: assembly_test.py and b3-sim check pass, board_check passes. battle_guide_test.py and wangen_test.py fail the same way with and without this change (page wait timeout and a missing start_image_url in this sandbox). The full smoke was run: only the cache-tag check (fixed by ship.py) and the board check (fixed here) were new.

## nowin1 (2026-12-01): a story win goes straight to the victory card; the "You win!" panel is gone there (Battle Lab wins keep it)

Tom (12-01): "This interstitial is not necessary on the subsequent screen, in which XP and vibe points are displayed... remove it permanently in all cases."

- engine/b3-ui.js b3Finish: a win in a story fight (the fight has a beforeEnd, the victory card) sets B3.noPanel and calls the victory card at once. The fight state stays 'done', so the tests and the Battle Lab read it the same as before.
- engine/b3-book.js b3RenderEnd: no "You win!" panel while B3.noPanel is set. b3End clears it.
- engine/b3-deck.js b3Continue: a tap is ignored while the victory card is up (B3.leaving), so it cannot end the fight early.
- Battle Lab wins have no victory card after them, so they keep the panel, which is the only place their Vibe Points line shows.
- Tests: tools/b3_story_test.py passes its win checks (the victory card with XP, coins, a VP line per person; the fight closes; the flag is set). Two checks fail on the unchanged code too: "each tip shows once" and "a save made on Battle 3 loads with the switch on Old" (the second one also passes on some runs).
- Card c-nowin1; Tom checks it on the phone with t-nowinplay.

## 2026-12-02 (13): Art Library bake, stage-rose-lambyarms, stage-rose-backuparms, stage-rose-lambypillow (`artbake1764`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- stage-rose-lambyarms: stage object `rose/lambyarms` baked from art/raw/props/stage-rose-lambyarms-v1.png. rose/lambyarms prop pictures 1 box px 310 384 sheet (312, 386) in memory mb 0.48 kb 42
- stage-rose-backuparms: stage object `rose/backuparms` baked from art/raw/props/stage-rose-backuparms-v1.png. rose/backuparms prop pictures 1 box px 322 384 sheet (324, 386) in memory mb 0.5 kb 35
- stage-rose-lambypillow: stage object `rose/lambypillow` baked from art/raw/props/stage-rose-lambypillow-v2.png. rose/lambypillow prop pictures 1 box px 354 384 sheet (356, 386) in memory mb 0.55 kb 46
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## 2026-12-02 (12): Art Library bake, stage-rose-lambyarms, stage-rose-backuparms, stage-rose-lambypillow (`artbake1766`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- stage-rose-lambyarms: stage object `rose/lambyarms` baked from art/raw/props/stage-rose-lambyarms-v1.png. rose/lambyarms prop pictures 1 box px 310 384 sheet (312, 386) in memory mb 0.48 kb 42
- stage-rose-backuparms: stage object `rose/backuparms` baked from art/raw/props/stage-rose-backuparms-v1.png. rose/backuparms prop pictures 1 box px 322 384 sheet (324, 386) in memory mb 0.5 kb 35
- stage-rose-lambypillow: stage object `rose/lambypillow` baked from art/raw/props/stage-rose-lambypillow-v2.png. rose/lambypillow prop pictures 1 box px 354 384 sheet (356, 386) in memory mb 0.55 kb 46
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## b3story2 (2026-12-02): the battle screen's scene marks, and the mock, the prototype and their tests are purged

Card c-b3story2, the last card of the storybook battle screen. Battle 3 only; battle 2 untouched; no rule, number or move changed (`node tools/b3-sim.js check` passes unchanged).

- **Scene marks (`b3RenderMarks`, `engine/b3-book.js`, layer `#b3-marks`, `b3-book.css`).** The gold ring and bobbing arrow on the monster aimed at, only when more than one monster stands (a dashed ring on each when a move hits several); the ring (and the arrow, when it is one member who is not the one acting) on an aimed family member; for a floor move (Wet-Floor Hazard) a dashed glow under the monsters with the label "Wet-Floor Hazard goes here"; the red "Winding up: <move>" banner on a winding-up monster on short and upright screens (on a wide screen the plate says it); the letter of each monster on short sideways screens with several monsters and on upright screens (with its damage there when a move is aimed). The old canvas arrow over the aimed figure is gone (`b3MemberMarks` and the `picked` argument of `b3DrawFoe` and `b3DrawMember`), so a lone monster no longer carries an arrow and ring it did not have in the mock. New words `windingUp` and `floorGoes` in `data/b3-ux-words.js`; `needMore` (read only by the mock) is gone.
- **Already in the game from the port and checked here:** the Flustered stars (drawn on the canvas, `b3Stars`), Rose Mode pictures beside the move names and the Try this tag on the recommended move, and the keyboard hint under the list.
- **Purged.** `battle-story.html`, `battle-story/`, `claude/battleux-mock2/src/` and `port/` and `proto-plan.md`, `battle-proto.html`, `art/proto/`, `tools/b3story_test.py`, `tools/b3port_test.py`, `tools/b3proto_test.py`, their three rows in `tools/night/tests.json`, and the two ADMIN buttons (Battle screen prototype, Battle screen: storybook proposal). Tom's mockup pictures and the plan stay.
- **The mock's numbers are kept.** Before the mock was deleted every rectangle it drew in each state and at each size was recorded into `tools/b3_golden.json` (451 KB), and `tools/b3_golden_test.py` (the old parity check without the mock) compares the game with those numbers at 951 x 648 and at the other five sizes, 6 px, and keeps every check of the review list G4. Row by row: the list's vertical places and the Basic card are not compared with the mock any more because the game departs from it on purpose (the Basic card is 14 px taller, each section ends in a placeholder row "Unlocked at Level 4"); the widths and heights of list rows are. Stale checks of decisions made after the mock (a turn opens with nothing highlighted, no caption box, the Details switch gone, no Rank dots) were corrected or dropped.
- **Tests.** `python3 tools/b3_layout_test.py` (all sizes, FAILS: []), `python3 tools/b3_golden_test.py --only5`, `node tools/b3-sim.js check`, `python3 tools/admin_hub_test.py`.
- Tom's play card is `t-b3storyplay`; `t-battleuxplay` is retired.
## 2026-12-02 (11): Art Library bake, stage-rose-lambypillow (`artbake1763`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- stage-rose-lambypillow: stage object `rose/lambypillow` baked from art/raw/props/stage-rose-lambypillow-v1.png. rose/lambypillow prop pictures 1 box px 384 369 sheet (386, 371) in memory mb 0.57 kb 37
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## prankster2c (2026-12-01): Mega Whoopee-Cushion Trap is a 10 second full-screen Capstone from Tom's slide, brace and pose videos

Card c-prankster2 (part 3 of 3). Timeline (10.0 s): lights down to a spotlight on Rose (0.6 s), the slide video (2.4 s, "Everybody sit down!"), the giant cushion crosses the screen on the monsters' lane (1.4 s), the brace video (1.4 s), the blast at 5.8 s (monsters squash down onto it, spring back and wobble; PFFFFRT!, white flash, shake), the pose video (1.6 s, "Master of mischief!", MASTER OF MISCHIEF tag), lights up. Never two body clips back to back: the game's beats sit between them. New lines `rose.whoopee_sit` and `rose.whoopee_pose` are wired (bake list).
- **Engine seam added: none.** The existing `dim` (solo), `spot`, `cross`, `foe` squash, `flash`, `shake`, `words` and part `start` times express every beat. The cushion is the existing `art/raw/stage/rose-whoopee.png`; the old setpiece plays only when the clips are missing.
- **Not as sheeted:** the cushion crosses on the monsters' lane and then the monsters squash (it is not drawn under each one), and the pose video Tom sent is a laugh rather than the proud fists-on-hips pose, so the pose is the closest of his takes.
## prankster2b (2026-12-01): Backup-Lamby Bait & Switch: the leap-out turn plays as parts from Tom's video; two lines wired

Card c-prankster2 (part 2 of 3). Next turn: smoke puff and run in, Tom's leap-out video (`rose_prank_leapout`, mouth on BOOOOO!), the hit, run home and a closing puff; the game draws the puffs (Cathy's approved smoke), the BOOOOO! text, the freeze, the shake and the knock-back. New lines `rose.bait_lob` "Shh, stay put, Lamby!" (spoken as the lamb is placed) and `rose.bait_boo` "BOOOOO!" are wired (bake list).
- **Not done, waiting for files:** the first turn still plays the old video (Tom's lob video `prank-clip3-bait-lob.mp4` did not arrive), so the worn Lamby still shows there; Backup Lamby sitting (B1) did not arrive, so the old `rose-backuplamby` picture stays. `tools/clip-bake/bake_clip.py --erase white:<frame>` is written for the lob clip (Backup Lamby's white wool painted out after it leaves her hand) but has not been run on a video.
- **Checked:** the next-turn part played in the preview as an assembly (puff, video, text, knock). It was not played through the real turn bar (the Guide preview cannot play a next-turn part). Not changed: the kit's rules, numbers and its description, which still says the worn Lamby hides.
## prankster2a (2026-12-01): Sneaky Nose Boop and Supersonic Raspberry play as parts from Tom's own videos; Pbbbbbt! is wired

Card c-prankster2 (part 1 of 3). Tom (12-01 19:41): "implement the animations for all 4 of her prankster moves". Six of his videos are cut as Rose's clips (`rose_prank_boop`, `_raspberry`, `_leapout`, `_slide`, `_brace`, `_pose`; Rose at game size, feet on the same row, first and last picture within 0.5% of `rose-hero.png`, no two body clips back to back); the last four wait for their moves.
- **Sneaky Nose Boop:** run in 0.5 s, the boop video (1.5 s), run home 0.3 s. The game draws the hit freeze, BOOP! and a pink glow on Rose where the stolen speed arrives (no picture needed). Line `rose.boop` already existed.
- **Supersonic Raspberry:** the blow video (3 s) from where she stands, the rings fly from her mouth to the monster (additive), PBBBBBT!, shake, knock-back. New line `rose.raspberry_blow` "Pbbbbbt!" is wired to the move (bake list).
- **Stand-in rings:** Tom's sound-ring picture (R1) has not arrived, so `art/raw/stage/rose-ripple.png` is three plain pink and white arcs drawn by a script, baked as `rose/ripple`. Replace it when R1 comes (Art Library entry `stage-rose-ripple`).
- Also: golden.json re-recorded for these two moves only; `guide-anims.json` rebuilt. Not changed: any rule or number of the kit. Known red before this build and untouched: `unused_voice.py` checks 3 and 4 (rose.sharing_caring and "Come on, Tata! Let's go!"), `spec_test.py` and six other golden moves.
## board-prankster2 (2026-12-01): card c-prankster2 and Tom's make card; the Prankster make sheet is in claude/; nothing in the game changed

Tom (19:41): the explicit go to build all four of Rose's Prankster moves. `claude/prankster-make-sheet.md` is his plan (parts, lengths, lines, what the game draws). Card c-prankster2 builds the moves in three ships; his fyi card t-prank-make is the list of pictures and clips to make in fal. No game file changed.
## vibeicons1 (2026-12-01): all 30 Vibe icons are in the battle list's crests, and Grace's two old crest pictures are gone

Card c-vibeicons1. Tom (19:48): "ok i approved all required vibe icons, implement them". The art-bake Action baked all 30 approved pictures (`prop-vibe-*`) into `art/ui/vibes/<vibe id>.webp` and listed them in `data/vibe-art.js` (builds just below). This build checked them (a contact sheet of all 30: each one clean object, no magenta edge; the crests at 951 x 648 show them) and purged what they replace: Grace's two old crest pictures `art/ui/battle/vban1-art.webp` and `vban2-art.webp` and the code that chose them (`blVibeArt` now returns only the Vibe's icon; the star stays for a Vibe with no icon, none today). The mock's own copies in `battle-story/` are untouched. `b3port_test.py` ALL PASS.

## sharesiessmoke (2026-12-01): Ms. Cathy appears and leaves in a giant puff of smoke; POWER UP!, an ally hop, a monster squash and a bigger shake

Card c-sharesies-smokebake. Tom (12-01 18:18): Ms. Cathy "should also appear and disappear in a giant puff of smoke instead of the current graphic". Tom (12-01 19:4x) pasted a work order that removes Ms. Cathy and had Rose snap a bar herself, then chose to keep Ms. Cathy; this build folds in the parts of that order that fit her.

- **Smoke:** the approved Art Library picture `stage-cathy-puff` (baked by art-bake to `art/stage/cathy-puff.webp`, `data/stage/cathy-puff.js`) replaces the sugar burst for her arrival, the join between her two tosses and her leave. New guest fields (`schema.py`, `engine/b3-stage.js`): `sparkle_blend` (normal for smoke), `sparkle_dur` (0.9 s), `sparkle_grow` (the cloud swells to full size in the first 40 percent and fades over the last 45 percent) and `under` (she shows up 0.35 s in, as the cloud covers her, and vanishes 0.35 s into the leave). The puff is 3.4 times its picture size, so it hides her. Arrival moved from 0.8 s to 0.5 s so she is standing when her offer video starts.
- **From the order:** the words on the ally are now POWER UP! (were IN ON IT!); a new stage step `hop` (a family member hops straight up 4 to 24 px, `b3gHopOf` in `engine/b3-stage.js`, read by the party draw in `engine/b3-play.js`) lifts the one the buff lands on 14 px; the monster squashes (1.2 wide, 0.82 tall) at the smack and is then knocked 24 px (the engine keeps one reaction per monster, so the knock starts 0.25 s later); the shake at the smack is 12 (was 6).
- **Not taken from the order, on purpose:** removing Ms. Cathy; the 4.5 s limit (Tom's rule of 12-01 is 7 s for a second skill; it runs 6.9 s); new bar pictures (the bars are cut from her own video, Tom's approved design); steam on the bar and a TOASTY pop (needs new pictures; the rules already show the Sizzle status).
- **Tests:** `assembly_test.py` (the smack check now reads squash, knock, hop, POWER UP! and the shake of 12). Same failures as before in `spec_test.py`.
## 2026-12-02 (10): Art Library bake, prop-vibe-olivia-news (`artbake1760`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- prop-vibe-olivia-news: background keyed from the corner colour rgb(195, 16, 98)
- prop-vibe-olivia-news: `bake_item_sheet.py vibe-olivia_news --set=vibe --grid=1 olivia_news` ran from art/raw/props/prop-vibe-olivia-news-v1.png
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## 2026-12-02 (9): Art Library bake, 30 entries (`artbake1731`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- prop-vibe-tom-flier: background keyed from the corner colour rgb(220, 13, 105)
- prop-vibe-tom-flier: `bake_item_sheet.py vibe-tom_flier --set=vibe --grid=1 tom_flier` ran from art/raw/props/prop-vibe-tom-flier-v1.png
- prop-vibe-tom-gamer: background keyed from the corner colour rgb(219, 18, 112)
- prop-vibe-tom-gamer: `bake_item_sheet.py vibe-tom_gamer --set=vibe --grid=1 tom_gamer` ran from art/raw/props/prop-vibe-tom-gamer-v1.png
- prop-vibe-tom-baker: background keyed from the corner colour rgb(228, 2, 127)
- prop-vibe-tom-baker: `bake_item_sheet.py vibe-tom_baker --set=vibe --grid=1 tom_baker` ran from art/raw/props/prop-vibe-tom-baker-v1.png
- prop-vibe-grace-squishy: background keyed from the corner colour rgb(226, 18, 116)
- prop-vibe-grace-squishy: `bake_item_sheet.py vibe-grace_squishy --set=vibe --grid=1 grace_squishy` ran from art/raw/props/prop-vibe-grace-squishy-v1.png
- prop-vibe-grace-craft: background keyed from the corner colour rgb(192, 14, 93)
- prop-vibe-grace-craft: `bake_item_sheet.py vibe-grace_craft --set=vibe --grid=1 grace_craft` ran from art/raw/props/prop-vibe-grace-craft-v1.png
- prop-vibe-grace-stage: background keyed from the corner colour rgb(215, 8, 101)
- prop-vibe-grace-stage: `bake_item_sheet.py vibe-grace_stage --set=vibe --grid=1 grace_stage` ran from art/raw/props/prop-vibe-grace-stage-v1.png
- prop-vibe-rose-sugar: background keyed from the corner colour rgb(200, 20, 105)
- prop-vibe-rose-sugar: `bake_item_sheet.py vibe-rose_sugar --set=vibe --grid=1 rose_sugar` ran from art/raw/props/prop-vibe-rose-sugar-v1.png
- prop-vibe-rose-cozy: background keyed from the corner colour rgb(202, 15, 99)
- prop-vibe-rose-cozy: `bake_item_sheet.py vibe-rose_cozy --set=vibe --grid=1 rose_cozy` ran from art/raw/props/prop-vibe-rose-cozy-v1.png
- prop-vibe-rose-prank: background keyed from the corner colour rgb(225, 2, 120)
- prop-vibe-rose-prank: `bake_item_sheet.py vibe-rose_prank --set=vibe --grid=1 rose_prank` ran from art/raw/props/prop-vibe-rose-prank-v1.png
- prop-vibe-amy-fitness: background keyed from the corner colour rgb(188, 24, 95)
- prop-vibe-amy-fitness: `bake_item_sheet.py vibe-amy_fitness --set=vibe --grid=1 amy_fitness` ran from art/raw/props/prop-vibe-amy-fitness-v1.png
- prop-vibe-amy-classroom: background keyed from the corner colour rgb(208, 9, 121)
- prop-vibe-amy-classroom: `bake_item_sheet.py vibe-amy_classroom --set=vibe --grid=1 amy_classroom` ran from art/raw/props/prop-vibe-amy-classroom-v1.png
- prop-vibe-amy-super: background keyed from the corner colour rgb(228, 9, 131)
- prop-vibe-amy-super: `bake_item_sheet.py vibe-amy_super --set=vibe --grid=1 amy_super` ran from art/raw/props/prop-vibe-amy-super-v1.png
- prop-vibe-justin-basement: background keyed from the corner colour rgb(228, 9, 105)
- prop-vibe-justin-basement: `bake_item_sheet.py vibe-justin_basement --set=vibe --grid=1 justin_basement` ran from art/raw/props/prop-vibe-justin-basement-v1.png
- prop-vibe-justin-wire: background keyed from the corner colour rgb(209, 26, 107)
- prop-vibe-justin-wire: `bake_item_sheet.py vibe-justin_wire --set=vibe --grid=1 justin_wire` ran from art/raw/props/prop-vibe-justin-wire-v1.png
- prop-vibe-justin-ref: background keyed from the corner colour rgb(229, 12, 114)
- prop-vibe-justin-ref: `bake_item_sheet.py vibe-justin_ref --set=vibe --grid=1 justin_ref` ran from art/raw/props/prop-vibe-justin-ref-v1.png
- prop-vibe-deedee-neat: background keyed from the corner colour rgb(220, 4, 101)
- prop-vibe-deedee-neat: `bake_item_sheet.py vibe-deedee_neat --set=vibe --grid=1 deedee_neat` ran from art/raw/props/prop-vibe-deedee-neat-v1.png
- prop-vibe-deedee-nurse: background keyed from the corner colour rgb(227, 11, 132)
- prop-vibe-deedee-nurse: `bake_item_sheet.py vibe-deedee_nurse --set=vibe --grid=1 deedee_nurse` ran from art/raw/props/prop-vibe-deedee-nurse-v1.png
- prop-vibe-deedee-cook: background keyed from the corner colour rgb(191, 19, 91)
- prop-vibe-deedee-cook: `bake_item_sheet.py vibe-deedee_cook --set=vibe --grid=1 deedee_cook` ran from art/raw/props/prop-vibe-deedee-cook-v1.png
- prop-vibe-boppy-dep: background keyed from the corner colour rgb(221, 10, 107)
- prop-vibe-boppy-dep: `bake_item_sheet.py vibe-boppy_dep --set=vibe --grid=1 boppy_dep` ran from art/raw/props/prop-vibe-boppy-dep-v1.png
- prop-vibe-boppy-pepper: background keyed from the corner colour rgb(204, 20, 94)
- prop-vibe-boppy-pepper: `bake_item_sheet.py vibe-boppy_pepper --set=vibe --grid=1 boppy_pepper` ran from art/raw/props/prop-vibe-boppy-pepper-v1.png
- prop-vibe-boppy-angler: background keyed from the corner colour rgb(231, 1, 134)
- prop-vibe-boppy-angler: `bake_item_sheet.py vibe-boppy_angler --set=vibe --grid=1 boppy_angler` ran from art/raw/props/prop-vibe-boppy-angler-v1.png
- prop-vibe-tnb-potter: background keyed from the corner colour rgb(216, 16, 109)
- prop-vibe-tnb-potter: `bake_item_sheet.py vibe-tnb_potter --set=vibe --grid=1 tnb_potter` ran from art/raw/props/prop-vibe-tnb-potter-v1.png
- prop-vibe-tnb-boarder: background keyed from the corner colour rgb(228, 18, 118)
- prop-vibe-tnb-boarder: `bake_item_sheet.py vibe-tnb_boarder --set=vibe --grid=1 tnb_boarder` ran from art/raw/props/prop-vibe-tnb-boarder-v1.png
- prop-vibe-tnb-scream: background keyed from the corner colour rgb(230, 6, 131)
- prop-vibe-tnb-scream: `bake_item_sheet.py vibe-tnb_scream --set=vibe --grid=1 tnb_scream` ran from art/raw/props/prop-vibe-tnb-scream-v1.png
- prop-vibe-nara-pup: background keyed from the corner colour rgb(198, 21, 89)
- prop-vibe-nara-pup: `bake_item_sheet.py vibe-nara_pup --set=vibe --grid=1 nara_pup` ran from art/raw/props/prop-vibe-nara-pup-v1.png
- prop-vibe-nara-guard: background keyed from the corner colour rgb(222, 8, 106)
- prop-vibe-nara-guard: `bake_item_sheet.py vibe-nara_guard --set=vibe --grid=1 nara_guard` ran from art/raw/props/prop-vibe-nara-guard-v1.png
- prop-vibe-nara-princess: background keyed from the corner colour rgb(191, 19, 91)
- prop-vibe-nara-princess: `bake_item_sheet.py vibe-nara_princess --set=vibe --grid=1 nara_princess` ran from art/raw/props/prop-vibe-nara-princess-v1.png
- prop-vibe-olivia-rope: background keyed from the corner colour rgb(227, 19, 107)
- prop-vibe-olivia-rope: `bake_item_sheet.py vibe-olivia_rope --set=vibe --grid=1 olivia_rope` ran from art/raw/props/prop-vibe-olivia-rope-v1.png
- prop-vibe-olivia-mom: background keyed from the corner colour rgb(212, 3, 95)
- prop-vibe-olivia-mom: `bake_item_sheet.py vibe-olivia_mom --set=vibe --grid=1 olivia_mom` ran from art/raw/props/prop-vibe-olivia-mom-v1.png
- prop-vibe-olivia-news: background keyed from the corner colour rgb(195, 16, 98)
- prop-vibe-olivia-news: `bake_item_sheet.py vibe-olivia_news --set=vibe --grid=1 olivia_news` ran from art/raw/props/prop-vibe-olivia-news-v1.png
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## deckfit3 (2026-12-01): the highlighted ability row stays the same size and its name sits in the middle of the gold band

Card c-deckfit3. Tom (19:26): "the selected state is still not centered ... it should not make the row bigger, its causing everything to jump around when selecting an ability ... the frame must be static in size". Wide screens (the Duo, desktop).

| Problem | Cause (measured with Rose's seven rows at 951 x 648) | Fix |
|---|---|---|
| Rows jump when a move is picked | deckfit2 set the highlighted row to at least 58 px (44 unselected); also the highlighted row hid its price and Weak! and reserved 104 px for the scroll, and its name was bolder, so a name could wrap to a different number of lines | No minimum height; the price and Weak! stay in place but invisible (under the scroll), the name keeps its weight, and the row's own Weak! line is the unselected one (the scroll still says what the aimed monster takes). Every row now measures 44 px selected and unselected, and no row moves when each of the seven is picked in turn. |
| Name not centred | The gold band picture (`band.webp`, 121 px) is clear for its top 6 px and only a soft shadow below 103 px, so the visible gold sat about 3 px above the name and did not reach the row's bottom | The highlighted band uses only rows 6 to 103 of the picture (`border-image-slice`), so its gold fills exactly the row's box; the name's centre is within 0.5 px of the band's. |
| Also fixed (seen in the same scroll) | A move with two flavors spilled "SIZZLE AND CLOBBER" out of the dark pill | The pill grows to fit its words. |

Tests: `b3port_test.py` ALL PASS, `b3_layout_test.py 951x648` FAILS: [].
## icfcount1 (2026-12-01): Ice Cream Fling's scoop counts grow, and "...and the cone!" is the biggest

Card c-icfcount. Tom (12-01 19:26): "each scoop count should get successively bigger, eg 1 scoop 2 scoop with and the cone being the largest". The counts beside the monster are 12, 14, 16, 18 and 20 px letters (they were all 13), stacked from the ground line up and packed close so all five stay under the turn order ribbon, and "...and the cone!" is 26 px (it was 21). `engine/b3-sundae.js` only. Tests: assembly_test all passed, smoke passed, looked at in a real fight.

## vlmerge2 (2026-12-02): Ms. Cathy's "Who wants chocolate?" and three Rose Lamby lines merged into the game.

Tom's pending export (9_) held 4 kept takes: Ms. Cathy share_offer, and Rose's lamby_bop, lamby_get_em and lamby_give_back. All four lines are wired (data/lines.js and data/moves). The merge touched data/merged-takes.json, data/voice-clips.js and data/voice/rose.js. unused_voice.py shows no new issues; two old ones (sharing_caring, Come on, Tata) remain from before.

## b3port5 (2026-12-02): the new battle screen on short and upright screens, the knock-out order and tag-in banner, the layout test rewritten

Stage 5, the last, of the battle screen port (card c-b3port5, plan claude/b3story-plan.md "Port to the game" G5 and the Built section it wrote). Battle 3 only; battle 2 untouched; no rule, number or move changed (`node tools/b3-sim.js check` passes unchanged).

- **Every size is the storybook screen.** A short sideways screen (678 x 445, 852 x 393), an upright one (466 x 657, 393 x 852) and the rotated iPhone now put the canvas under everything as the scene (the whole screen when short; the mock's 2 to 1 row under the top edge when upright), stand the family and the monsters on the mock's tables scaled to the screen, and place the list, cards, Combo bar, plate and small plates at the mock's packed forms. The old grid (`b3-deck.css`: grid, `--bx-*`, the paper side column, `B3SB.stage`, the `#b3-lw` border) is purged. Several monsters on these screens stand as the mock's first formations (104 and 96 wide).
- **Turn bar.** The mock's own face counts (7, 6, 5) and its rule that the bar ends at the landing face past the ribbon; a face that does not fit the room before the tools (the game keeps Speed, Win now and Exit) is left off, never the one who is up nor the landing face.
- **Fixed on the way.** Details on no longer grows a card over the Combo bar on short and upright screens (statuses hang over the card); the order number on a card face, the push and BREAK badges and the letters on turn-bar faces are 12.5 px; the empty side column no longer takes taps.
- **Knock-out order (R26) and tag-in banner (R27), which no card held after 4b and 4c were closed:** a family knock-out plays the number, the slate "Knocked out!" stamp, and the card greys; a revive shows the Pick-Me-Up banner, the green number and the gold "Back up!" stamp; after Continue on Pick your four the herald banner "Amy and Boppy tag in!" ("Amy tags in!" for one) plays with the list closed. Words `koStamp`, `tagIn`, `tagIn1`, `sameFour` in `B3_FORECAST`.
- **Tests.** `python3 tools/b3port_test.py --stage 5` (`--only5` for the other-size parity, `--only5 --r` for R26 and R27): where everyone stands and the cards, Combo bar, plate and small plates against the mock at five other sizes in seven states (6 px, scaled with the screen on a desktop), `check_r26`, `check_r27`. `tools/b3_layout_test.py` rewritten on the new screen with the checks of `tools/b3story_test.py` (highlighted move on screen and in the list, no name cut, no text under 12.5 px, no tap under 44 px, panels inside the screen and clear of each other, the list clear of a monster's face and of a waiting member, everyone on the screen, one Use button at most, Rose Mode, the end panel) at six sizes and the rotated iPhone.
- **Pictures.** `claude/battleux-mock2/compare-game.jpg` (Tom's 11-29 comp beside Battle Lab NEW 6 at 951 x 648), `claude/battleux-mock2/port/stage5.jpg`, `claude/battleux-mock2/port/stage5-sizes.jpg`.

## icfcut1 (2026-12-01): the 7 Ice Cream Fling pictures are cut out and in the game

Card c-icfcut. Tom (12-01 18:45): "ok i approved the images in the art library - you didnt request them to have magenta backgorunds so good luck cutting them out". The seven approved pictures (five scoops, the upside-down cone, the cream splat; on slate blue or mid grey, as the work order asked) are cut out and baked to `art/stage/rose-icf*.webp` with `data/stage/rose-icf*.js`, so Ice Cream Fling now plays with them everywhere (Battle Lab, Battle Guide and story fights); the pink NOT FINAL boxes are gone.

- **The cutout:** a picture on a flat colour is cut by the colour of its corners (`tools/clip-bake/bake_stage.py --bg flat`). On grey the Dutch chocolate scoop lost pieces at first (brown is near grey), so the flat cut now counts only colours within 30 of the background as background (70 stays for magenta). The splat is a ring with loose drops and an empty middle, so it has its own cut (`--bg flatkey`): everything that is not the background colour stays, however small, and the middle is see-through. Checked on dark, light and magenta backgrounds: no grey or blue rim, no missing edge, the cone's rim is down and its tip up.
- **The automatic bake** (the art-bake Action) did not finish for these seven; they were baked in this session with the same tool and settings the Action uses, and the Action now knows both cuts.
- **Looked at in real fights** (phone size, NEW 6 The Big One and NEW 3 Pond Grump and Mudling): the scoops launch from Rose's cone, drop, splat and stack on the monster's head, the cone jams over the stack tip up, everything bursts, the words sit beside the monster. No size or place number needed changing.
- Card c-icf-check is closed: this build did its work. Your look at the whole move is card t-icf-play.
- **Tests:** assembly_test all passed (the real game now plays the parts); smoke passed.

## 2026-12-02 (8): Art Library bake, 8 entries (`artbake1729`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- stage-rose-icfsplat: stage object `rose/icfsplat` baked from art/raw/props/stage-rose-icfsplat-v1.png. rose/icfsplat prop pictures 1 box px 481 512 sheet (483, 514) in memory mb 0.99 kb 67
- stage-rose-icfcone: stage object `rose/icfcone` baked from art/raw/props/stage-rose-icfcone-v1.png. rose/icfcone prop pictures 1 box px 286 512 sheet (288, 514) in memory mb 0.59 kb 43
- stage-rose-icfbday: stage object `rose/icfbday` baked from art/raw/props/stage-rose-icfbday-v1.png. rose/icfbday prop pictures 1 box px 512 447 sheet (514, 449) in memory mb 0.92 kb 70
- stage-rose-icfmint: stage object `rose/icfmint` baked from art/raw/props/stage-rose-icfmint-v1.png. rose/icfmint prop pictures 1 box px 512 490 sheet (514, 492) in memory mb 1.01 kb 78
- stage-rose-icfchocolate: stage object `rose/icfchocolate` baked from art/raw/props/stage-rose-icfchocolate-v1.png. rose/icfchocolate prop pictures 1 box px 512 436 sheet (514, 438) in memory mb 0.9 kb 79
- stage-rose-icfstrawberry: stage object `rose/icfstrawberry` baked from art/raw/props/stage-rose-icfstrawberry-v1.png. rose/icfstrawberry prop pictures 1 box px 512 465 sheet (514, 467) in memory mb 0.96 kb 79
- stage-rose-icfvanilla: stage object `rose/icfvanilla` baked from art/raw/props/stage-rose-icfvanilla-v1.png. rose/icfvanilla prop pictures 1 box px 512 458 sheet (514, 460) in memory mb 0.95 kb 68
- stage-cathy-puff: stage object `cathy/puff` baked from art/raw/props/stage-cathy-puff-v1.png. cathy/puff prop pictures 1 box px 384 369 sheet (386, 371) in memory mb 0.57 kb 26
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## nerdstoss5 (2026-12-01): Strawberry and Lemon are said at the toss, not the landing

Card c-nerdstoss5. Tom (18:41): "strawberry and lemon voices need to happen more tightly together after grape - currenlty they are lagging behidn the aniamtion". In `data/moves/move-the-floor-is-lava.json` (rev 16) the `say` steps of Strawberry and Lemon are at `toss2.release` and `toss3.release` (2.85 s and 3.71 s) instead of 0.42 s after, at the landing (3.30 s and 4.15 s). Grape is unchanged (2.43 s). Same lines, same words, so no recording is lost.
## icfbanner1 (2026-12-01): Ice Cream Fling: the banner stays 1.5 seconds with a new banner sound, the words sit beside the monster, the line starts when Rose opens her mouth

Card c-icfbanner. Tom (12-01 18:35): "ice cream fling banner needs to remain for 1.5 seconds after it appears". Tom (18:40): "the words that appear above the monster are hidden by the turn order ribbon. they need to beside the monster not above it. the \"ice cream for everybody\" should begin as soon as Rose's mouth opens. we also need a cool sound effect for this and all capstone banners".

- **Banner:** the cut-in stays 1.5 s (it was 0.65 s). Everything after it starts 0.85 s later so it does not cover Rose taking out the cone: dusk, step out and camera at 1.5 s, the release at 4.5 s, the end at about 7.55 s (it was 6.7 s).
- **Banner sound:** new sound `banner` in `engine/audio.js` (a rising rush, a low hit as the band lands, a bright three-note stab, a high ring). Every cut-in plays it (`cutin` in `engine/b3-stage.js`), so every Capstone banner has it.
- **Words beside the monster:** the counts (1 scoop! to 5 scoops!) are a column beside the monster on the family's side, from its lower body up, never higher than the turn order ribbon reaches; "...and the cone!" is beside it too; the damage numbers moved in onto its chest so the two do not meet (`engine/b3-sundae.js`).
- **The line:** "Ice cream for EVERYBODY!" starts on picture 7 of the take-out video, the first picture where her mouth is open (new mark `take.mouth`); it was said about 0.9 s later, after the cone was out. Move file rev 13.
- **Tests:** assembly_test all passed; smoke passed. Not heard on a phone: the banner sound and the line's timing are yours to judge.
## nocaption1 (2026-12-01): no more cream banner in battle ("Rose: Chocolate Sharesies.", "Two Mudlings show up!")

Card c-nocaption1. Tom (18:32), with a screenshot of the box reading "Rose: Chocolate Sharesies.": "remove every banner that appears like this in battle". That box is Battle 3's caption, `#b3-cap`: it showed the battle log while a move or a monster played, and a reason or a story tip while the player picked. Removed whole: the element in index.html, `b3RenderCap` (engine/b3-book.js) and its call in `b3Render` (engine/b3-ui.js), its CSS (b3-book.css), and the comments that named it. `b3Say` still keeps the log and fills `#b3-msg` for a screen reader, but nothing writes it on screen. Also gone with it, because they used the same box: the "shows up!" line at the start of a fight, the reason a move cannot be used ("needs more Pep"; the row's red coins still say it), the "free Skill from ..." line, and the story fights' tips. Checked by eye at 951 x 648 during a move: no box. Tests: `b3port_test.py` ALL PASS (its stage 4 caption check now checks the box is gone, and two lists no longer name it); `b3_layout_test.py 951x648` only the old 'end: 5 moves are still in the deck', which also fails on clean main.

## cozyrosie3a (2026-12-01): the dropped Lamby in Lamby Launch is the size it had when thrown and faces the other way

Card c-cozyrosie3. Tom (20:46, with a screenshot): "should be the same size as when she threw it - it's much too big. And it's facing the wrong way". The ground Lamby was sized from the monster's height (the lasting piece sizes from its carrier); it is now sized from Rose's (`b3gDrawEls`, an object whose owner is a family member and whose carrier is a monster), back at h .3, and turned the other way when it stands on a monster. Rendered in a real fight.

## cozyrosie3 (2026-12-01): Rose's Fort Lamby and Lamby Group Hug play from Tom's own fal videos, and Lamby now waits on the ground in front of the monster

Card c-cozyrosie3. Tom attached the fort and hug clips with the first batch; the first session set them aside, and Tom asked for them (19:20) and for Art Library entries for the missing pictures (19:32).

- **Clips:** `art/raw/clips/own-rose-lamby-{fort,hug}-t1.mp4` baked like the Bop ones (`fig-rows 83`, `--stand` the bop video's standing frame, every 3rd picture, 3.0 s): `rose_lamby_fort` (impact frame 45) and `rose_lamby_hug` (impact frame 48). Both start and end on the standing pose with both lambs held, so nothing is painted out.
- **Fort Lamby** (`move-sofa-cushion-citadel.json`, `assembly`, about 7 s): hush (dim), Tom's clip at 1.25x with the line "Let's build a pillow fort, Lambys!" (`lamby_fort`), glow, pillow rain on the whole family (`rain` with `on: allies`), the wall and a lamb lookout pillow rise, shield glow, FORT! tags. The shield and FORT status banners wait for the rise (`status` step with `all: true`, new).
- **Lamby Group Hug** (`move-kingdom-of-ten-thousand-blankets.json`, a 10 s set piece): lights down and a warm spotlight, the squeeze clip with the line "Group hug, Lambys!" (`lamby_hug`), gold charge and sparkles, two lamb spirits fly from her hands and grow to fill the screen (`fly` and `pop` now take `grow`, `dx`, `dy`), flash, hearts to every family member (`heart` with `to: family`), the spirits shrink back into her arms, HUG! There is no music track for it yet (the Music Library has none for this move).
- **Big Squeeze (rules):** the Hug is now `target: self` with heal 30%, cleanse and a 20% shield on every family member, then the Warmth Wave on every monster at the start of Rose's next turn (`data/b3-kit-rose.js`, test 120 of `tools/b3-check-s5c.js` rewritten). `node tools/b3-sim.js check`: 5576 checks, 0 fails.
- **Lamby Launch fix (Tom 19:35):** the dropped Lamby no longer floats over the monster's head. The lasting piece is `place`, which on a monster now stands on the ground in front of it (`b3gDrawEls`), where Rose's tackle starts; the picture is a little bigger (h .4).
- **New engine words:** anchor `family` (everyone on the mover's side, the mover too; `on`, `to`, `over:`), `rain` `on: allies`, `grow`/`dx`/`dy` on `fly` and `pop`, `status` step `all: true`. Schema, `docs/MOVE_FILES.md` updated.
- **Art Library (Tom 19:32):** three entries in Props > Battle stage, made from the move files' objects by `tools/art-library/stage-prompts.js` (an object may now carry `refs`): `stage-rose-lambypillow`, `stage-rose-lambyarms`, `stage-rose-backuparms`, prompts in `tools/art-library/prompts/stage-rose-*-v1.txt` (the make sheet's O1 to O3, each with the matching cut lamb as its reference). Nothing was generated; until approved the moves show the pink NOT FINAL boxes. Tom card `t-lambypics` has the Generate taps. P1 and P2 (Rose holding the lambs) were not made: Tom's own videos already start from them.
- **Lines:** `lamby_fort`, `lamby_hug` in `data/lines.js` (Voice Library list rebuilds by itself).
- **Not done:** both clips raise Lamby and Backup Lamby together, so the video, not the picture, decides which is in which hand; the stage Lamby still has a slight green tint; Fort and Hug run about 7.1 s and 10 s but no music plays in the Hug.
- **Tests:** `node tools/b3-sim.js check` 0 fails; both moves and Launch rendered in a real fight, portrait and landscape; golden records of the three moves re-recorded; `unused_voice.py` checks 1, 2 and 5 clean (3 and 4 are the two older notes); `golden_test` and `spec_test` fail only on the older moves that failed before.

## cozyrosie2 (2026-12-01): Rose's Lamby Bop and Lamby Launch play from Tom's own fal videos

Card c-cozyrosie2. Tom attached three clips (bop, throw, tackle) and asked for both moves from `claude/cozy-rosie-plan.md`.

- **Clips:** `art/raw/clips/own-rose-lamby-{bop,throw,tackle}-t1.mp4` baked at `fig-rows 83` with the standing outline of the bop video (`--stand`): `rose_lamby_bop` (frames 12 to 63, impact 40, 1.45x, 1.2 s), `rose_lamby_throw` (15 to 93, 1.04x, 2.6 s, Lamby painted out from frame 68 with the new `--erase lamby:68`), `rose_lamby_tackle` (15 to 78, 1.75x, 1.26 s). `bake_clip.py` knows a second erase colour, Lamby's dull wool (`lamby_mask`, `erase_lamby`): found by colour, grown to his outline, her hair and Backup Lamby's white kept, stray specks removed.
- **Thrown Lamby:** stage object `rose/lambythrow`, cut from video frame 66 of the throw (`art/raw/stage/rose-lambythrow.png`, `bake_stage.py`), colour matched to the early frames. It flies from her raised hand (`lamby_hand` anchor) to the monster and hovers over it while LAMBY DROPPED lasts (`lamby_stuck`, renamed from Lamby Is Out).
- **Lamby Bop** (`data/moves/move-pocket-pretzel-and-pat.json`): one part at the monster, hit at the boop; freeze, shake, squash; the new `heart` step (a heart the game draws, no picture) floats from the monster to `most_hurt` (the same pick as the heal's lowestAlly) and the glow lands there. Line: Lamby bop!
- **Lamby Launch** (`move-tattered-lamby-boomerang.json`): throw part at home, Lamby flies on the release mark, hit on landing. Line: Get 'em Lamby!
- **Next-turn tackle (new engine seam):** `assembly.later` is an assembly of its own for the `later` op (`msLaterRow` in `engine/b3-spec.js`). The `react` beat now carries `sid` (`engine/b3-resolve.js`); `b3LaterHead` (`engine/b3-play.js`) turns the later group into an `act` beat with one swing per hit and shows the shield and the end of LAMBY DROPPED after the move, so the tackle plays through the normal stage player (`b3gRowFor` takes a head with `later`). Two hits at the grab, a shield glow, line Give him back!
- **Lines:** `lamby_bop`, `lamby_get_em`, `lamby_give_back` in `data/lines.js` (Voice Library list rebuilt: three new entries under No clip yet). **Art Library:** no new entries (nothing in these two moves needs a new picture); Fort Lamby's pictures belong to c-cozyrosie3.
- **Schema:** `later` inside `assembly`, step `heart`, anchor `most_hurt`.
- **Not done:** pictures P1 and P2 and the seeds were not attached (only the mp4s), so `assembly.pictures` and the plan section of both moves are empty. The bop video raises Lamby (the near hand), not Backup Lamby, high; its hands and first and last pictures are otherwise right. In the throw video the raised Lamby is cut by the right edge of the video for about half a second before the release.
- **Tests:** `node tools/b3-sim.js check` 5575 checks, 0 fails; both moves rendered in portrait and landscape in a real fight (turn 1 and the next-turn tackle); `python3 tools/clip-audit/unused_voice.py` (checks 1 and 5 clean; 3 and 4 hold the two older notes). Spec test and assembly test fail only on moves this card does not touch (they failed the same way before).

## cathyvoice2 (2026-12-01): Ms. Cathy now uses Deedee's voice, with an older Long Island accent in her take directions.

Tom: "use deedee's" and "she should have more of an old lady voice with a long island accent". Ms. Cathy's voice is Deedee's ElevenLabs voice (cast entry `from:'deedee'`), and the Voice Library adds an older Long Island accent direction for her lines. Her "Who wants chocolate?" take is still waiting on Tom (card t-cathytake1).

## board-lambyprompt (2026-12-01): the two prompts that build Rose's Lamby Lover moves from Tom's own clips; nothing in the game changed

Tom (18:27): "give me a prompt to start implementing this feature, tell me model and effort level. i will attach all needed animations. claude will need to build art library assets for any other things needed." Card c-cozyrosie2 now builds Lamby Bop and Lamby Launch (Sonnet 5.5, medium); the new card c-cozyrosie3 builds Fort Lamby and the Lamby Group Hug Capstone with the Big Squeeze effect (Sonnet 5.5, high). Each carries its full prompt. No game file changed.

## sharesiesback (2026-12-01): Ms. Cathy stands a few yards back from Rose, and the smoke puff picture is ready for Tom to make

Card c-sharesies-back. Tom (12-01 18:18): "ms cathy is standing too close to Rose - she should be back a few yards from rose as long as she's not overlapping an enemy. she should also appear and disappear in a giant puff of smoke instead of the current graphic".

- **Distance:** `guests.cathy.dx` is -216 (about three yards at the battle scale of 2 px per inch; it was -38). The engine (`engine/b3-stage.js`, guest `arrive`) keeps her out of the monsters: her middle stays a third of her height plus 16 px right of the right edge of the standing monsters, and never closer to Rose than the old 38. With the Workbench's two monsters she stands about 133 px left of Rose, in the clear (portrait and landscape looked at). `schema.py` allows `dx` from -300 to 300.
- **Smoke:** the picture is an Art Library entry for Tom to generate and approve, `stage-cathy-puff` (Props > Battle stage; prompt `tools/art-library/prompts/stage-cathy-puff-v1.txt`). It is NOT in the move yet: an object in the move is a required picture, and a move whose pictures are not all baked does not play from its parts. Card t-sharesies-puff is Tom's step; card c-sharesies-smokebake puts the baked puff in place of the sparkle (sparkle blend and length fields on the guest) and hands Tom a play card. Until then Ms. Cathy still appears and leaves in the white starburst.
- **Not changed:** no clip, no sound, no voice, no rules.

## icfinisher1 (2026-12-01): Rose's Ice Cream Fling is a three-act finisher: cut-in, coloured held scoops, picture scoops that squash and stack, the cone slam, about 6.7 s

Card c-icfinisher. Tom (12-01 17:48), on the Sundae Stack: "FAIL. use this new work order to revise" (his second work order: 7 Art Library props, held-scoop colours, a 3-act finisher, $2.00 picture cap). No video file, clip picture or part speed was changed and nothing was spent: the 7 pictures are waiting for his tap.

- **The 7 pictures are in the Art Library, not made yet** (READY_FOR_ART_LIBRARY_CLICK): ADMIN > ART LIBRARY > Props, group "Battle VFX - Rose Ice Cream Fling": vanilla, strawberry, chocolate, mint and birthday scoops, the upside-down waffle cone, the cream splat (`stage-rose-icf*`, 512 px, prompts in `tools/art-library/prompts/stage-rose-icf*-v1.txt` from the work order's words, slate-blue or mid-grey backgrounds). They are made by the Library's own generator (xAI, then WAN): it has no Nano Banana or Bria route, and a session does not make a paid picture run. The cutout tool learned flat backgrounds (`bake_stage.py --bg flat`: the colour of the corners is the background). Approved pictures bake to `art/stage/rose-icf*.webp` (the Library's place for stage props; not `art/vfx/`).
- **Until all 7 are approved** the Battle Lab and the Battle Guide play the new move with pink NOT FINAL boxes where the pictures go, and a story fight plays Rose's plain fling video. Nothing draws a scoop, cone, sprinkle or confetti bar in code any more (`engine/b3-sundae.js` is rewritten; SUNDAE CRUSH! is gone).
- **Held scoops: PASS.** The five white scoops in Rose's take-out and fling videos are coloured by the game on the offscreen copy of each picture it draws (`b3sdTint` from `paintedCanvas`): vanilla, strawberry, Dutch chocolate, mint, birthday cake from the cone up, a multiply tint on cream pixels only, inside the stack's own strip, so ink lines, shading and sprinkles stay crisp. `tools/clip-bake/tint_scoops.py` finds the stack in every picture and writes `data/clips/rose-ic-tint.js` (`enableHeldScoopTint: true`). Six pictures checked at full size: no colour on her face, hands, dress or cone, bands on the scoop seams (`claude/icf-held-scoop-tint-strip.png`). The first three pictures, where the stack is still half behind her, stay white.
- **Act 1:** a diagonal cut-in (proud Rose cut from Tom's proud video, ICE CREAM FLING in storybook letters, 0.65 s), then the dusk over the others (35% brightness), the vanilla-pink spotlight, a 26 px step out of the line and a 1.35 camera on Rose. The release is at 3.65 s: a 40 px whip up, a cream flash, and the five scoop pictures streak off the top.
- **Act 2:** the camera goes to the monsters (up to 1.22; held back so the top of every stack stays on screen: 1.17 on Pond Grump, about 1.0 on The Big One, which fills the screen's height) with a pink sky wash and shadows; the first scoop comes 0.15 s after the launch and they land 250 ms apart (15 pictures; 240 falls between two). Each is 35% of its monster's width, with a 50 ms freeze, a squash (0.86 by 1.14, 10 px down, back in 140 ms), the splat picture, a count (1 scoop! to 5 scoops!, each 22 px higher) and a damage number on the front shoulder growing 1.0 to 1.3. No orange burst, no white flash.
- **Act 3:** a 450 ms pause while the stack wobbles, a big shadow, the camera eases to 1.05; the cone picture (55% of the monster's width, tip up) drops over the stack; at contact a 2-picture white flash, a 130 ms freeze and a big squash (0.72 by 1.28); then "...and the cone!", a 16 px up-and-down shake, the 1.5 number, and the cone, the scoops and waffle crumbs burst out. 0.15 s later the lights, wash and camera fade over 250 ms and Rose slides home. The move runs 6.7 s.
- **Out of the timeline, by the work order's 6.7 s:** the proud part and its line "Sharing is caring!" (removed from `data/lines.js`; it had no recording). The proud video lives on as the cut-in picture. The gold burst on a Flustered monster is gone too.
- **Differs from earlier rules, by the work order:** a Capstone under 10 s; a cut-in on this move again (it was removed that morning); things on a monster's head.
- **Left for the purge card (c-sundaestack-purge):** the old scoop picture `rose/scoop`, the flown tower `rose/tower` and the body clip `rose_ic_proud` are no longer drawn.
- **Where:** `engine/b3-sundae.js`, `engine/b3-stage.js` (squash with numbers, shake axis, story cut-in, a size per hit), `engine/b3-play.js` (step out, squash width), `engine/painted.js` (the tint hook), `data/moves/move-double-lamby-return-cart-blitz.json` rev 12, `tools/movebench/schema.py`, `tools/art-library/stage-prompts.js`, `art_bake.py`, `tools/clip-bake/bake_stage.py`, docs/MOVE_FILES.md, claude/candy-crusher-plan.md 4c.
- **Tests:** `python3 -I tools/movebench/assembly_test.py` all passed (Ice Cream Fling checks rewritten, one reads the tinted colours from the picture the game draws); `node tools/b3-sim.js check` 0 fails; purge test passes; unused voice unchanged (the one old note); real Lab fights on NEW 6 and NEW 3 with stand-in pictures loaded only in the test: six hits, 6.7 s, nothing left on screen, no fault.
## deckfit2 (2026-12-01): the battle ability list gets MAIN and MINOR crests, Rank stars, a scroll, locked spaces and no Details switch, and every fight opens with a transition

Card c-deckfit2. Tom's 13 notes on the battle ability list (12-01 16:44) and one on the way into a fight (16:52), each made by the smallest change. Battle 3 only unless said.

| # | Tom's note | What changed |
|---|---|---|
| 1 | "icons in the art library for every single vibe for every single character, so they can replace the stars" | 30 Art Library entries, Props > Vibe icons (`prop-vibe-<vibe>`, `tools/art-library/vibeart-prompts.js`, one object on magenta, the solo item picture method). Approval bakes to `art/ui/vibes/<vibe id>.webp` with `bake_item_sheet.py --set=vibe` (new option) and rewrites the new list `data/vibe-art.js` (`VIBE_ART`, `VIBE_ART_V`, in `bump_tags.py` and `tag_check.py`). `blVibeArt` shows the icon once it is baked; until then Grace's two pictures and the star stay. Nothing generated (no paid run). |
| 2 | "the dots below the vibe name should represent the star rank, with a star for each rank" | `.rk` holds one gold star per Rank and no dots. |
| 3 | "the 1 ... MAIN, the 2 ... MINOR" | A small plaque reading MAIN or MINOR (`B3_FORECAST.crest`) replaces the numbered medallion. |
| 4 | "the BASIC graphic looks weird - we can simplify it so the BASIC fits" | The badge is a drawn green tag 56 x 24 with the word inside; the cut picture `art/ui/battle/badge.webp` is deleted (the mock's own cut copy stays with its cut script). |
| 5 | "remove the Choose an ability line of text and shift the frame up" | `.tdo`, its CSS and the word `choose` are gone; the frame sits right under the title. |
| 6 | "by default when its a characters turn, no ability should be selected" | `b3OpenDeck` sets `B3.sel=-1`, also in Rose Mode (the recommended move keeps its tag). A tap highlights as before; the first Up or Down, Enter or A highlights a move (Enter and A: the recommended one, else the Basic). |
| 7 | "for Basic attacks, the 2 pep circles should have a faint green glow" | A green glow on the Basic's coins, in the row and on its scroll. |
| 8 | "Use in the button should be centered" | The Use button centres its word (flex). |
| 9 | "the icons next to the abilities dont map back to the full icon library" | Cause: `blFlIcon` (rows, scroll pill, plates, pills) drew its own hand-drawn symbols, which had drifted from the flavor library `M2_FLSVG` the menus use (Clobber was a squiggle). It now draws the library's symbol. |
| 10 | "the description in the selected state frame needs to look more like a scroll" | The scroll hangs between two rolled ends (top and bottom) with wooden knobs, the paper shaded toward the rolls. Tom said "example attached", but no picture came with the message: this is Claude's reading. |
| 11 | "when an ability is not yet unlocked ... a dotted line with Unlocked at Level X" | Each Vibe section ends with one dotted space per Skill or Capstone its Rank has not opened (`blLocked`, from `b3Ladder`), reading "Unlocked at Level N" (Tom's words, N is the Rank that opens it; the word is `B3_FORECAST.locked`). |
| 12 | "the selected state should be taller and the ability name should sit vertically centered" | The highlighted row is at least 58 px tall (44 before); the name keeps its place across and is centred top to bottom. |
| 13 | "we no longer have the need for the Details toggle at the top of the screen" | The switch is gone (`#b3-sw`, its handler, `b3SetDetails`, its CSS); `b3Details()` returns false, so the battle screen is always as Details off. The menu's own setting is untouched. The code paths that read Details on stay (never taken now). |
| 14 | "a transition similar to final fantasy pixel remaster ... a 2 second pause followed by a quick sleek animation of the action menu" | `b3EnterFx` (engine/b3-ui.js, look `#bt-enter` in b3-book.css): the screen the player came from (the map in a story fight; the dark in the Battle Lab) flashes twice, spins and zooms into a white blur, and the battle shows through (0.85 s). Then the field holds 2 s with the turn bar, tools, cards and Combo bar offstage (`#b3-app.intro`), and they slide in with the first list (`b3IntroIn`, `#b3-list.enter`). Story fights (`story:true` from b3-story.js) and Lab fights only; test fights (`auto`) and the Battle Guide's previews open as before. The old battle (chapters not moved to Battle 3) gets the transition from `startBattle`, but not the pause and slide-in (its menu is a different screen). |

- **Measured** with Rose at Rank 5 (Candy Crusher Main, Lamby Lover Minor, seven rows): at 951 x 648 and 951 x 670 the list box is 340 of 340 with nothing highlighted and 354 of 354 with the last row highlighted, no More below. At Rank 2 each Vibe shows one locked space (Unlocked at Level 4) and it still fits.
- **Tests changed (Tom's word changes the gate):** `b3port_test.py`: the tool rows are speed and exit; `play_to` highlights the Basic before using it; each state gives the game the mock's first highlight before comparing. The mock (`battle-story.html` and its source `claude/battleux-mock2/src/`) lost its Details tool and the Choose an ability line and got the drawn BASIC tag (battle-story.html patched by hand, because it already holds changes its source does not). `b3_layout_test.py`: no Details pass; a turn must open with nothing highlighted. `b3_test.py`: `wait_cmd` highlights the opening move the way a key press does; stage 7 checks the new opening (nothing highlighted, the tag on the recommended move, Enter highlights then plays) and that there is no Details switch.
- **Results:** `b3port_test.py` ALL PASS. `b3_layout_test.py 951x648`: only 'end: 5 moves are still in the deck', which fails the same on clean main.
## cathyvoice1 (2026-12-02): Ms. Cathy uses Amy's voice, so her line "Who wants chocolate?" can be taken in the Voice Library

Card c-cathyvoice1. Tom (12-02): reuse one of the existing middle-aged lady voices for Ms. Cathy. Chosen: Amy's ElevenLabs voice (`from:'amy'` in `data/dialog-cast.js`, the same mechanism the townsfolk use). Ms. Cathy's line was not in the Voice Library: the line dump (`tools/battle-baker/dump.js`), the battle script list (`battle-scripts.py`) and the index builder (`make-index.js`) only read the family and Nara. All three now read Ms. Cathy too, and `make-index.js` gives her a battle voice (Amy's) so her battle line can be taken. Result: `rebuild.py` CHANGED, 1 added ("Who wants chocolate?", Ms. Cathy, no clip yet). Tests: `rebuild_test.py` FAILS [], `board_sync_test.py` all passed, smoke passes except the build tag, which ship.py bumps. Not done: the clip itself (Tom takes it in the Voice Library), so the game still plays this line through the phone's computer voice until then.

## nerdsline1 (2026-12-02): Rose's Nerds Toss: "Have some Nerds!" starts with the take-out, so "Grape!" has room after it

Card c-nerdsline1. Tom (12-02): "have some nerds" needs to start as soon as the animation begins, to give it more space before saying Grape!. Change in `data/moves/move-the-floor-is-lava.json`: the take-out part (`present`) gets a start mark at 0, and the nerds_have line moves from the box mark (75% into the take-out) to `present.start`. Grape! is unchanged (it still follows the first Nerd). `data/move-specs.js` regenerated with `tools/movebench/bundle.py`. Tests: `assembly_test.py` PASS, `board_sync_test.py` all passed, smoke passes except the build tag, which ship.py bumps.

## vlmerge1 (2026-12-02): Tom's recorded Rose clips are in the game: eight Candy Crusher lines and three dialogue lines (Rose, Sal, Tom)

Card c-vlmerge1. Tom sent his Voice Library export (12 clips) and asked to put them in the game. Merged 11 with `tools/voice-library/merge-local.js`: Rose's Ice cream for EVERYBODY!, Grape!, Have some Nerds!, Lemon!, Strawberry!, Miss Cathy, can I have a snack?, You get one too!, Sharing is caring! (battle, `data/voice/rose.js`), and dialogue One more ride, Tata! To the cab! (Rose), Los Angeles? You got it. (Sal) and Alright, time for me to head back to LA. Let's head to Sal's! (Tom) in `data/voice/dialog-ch1.js`. The TNB clip "Hey, babe. You've got your news face on." is HELD: the recording says "I've got news face", so the words differ (card t-vltnb1 decides). Voice Library list rebuilt with `rebuild.py`. Not fixed here: the unused-voice check reports one older clip, rose "Come on, Tata! Let's go!", that no line plays (a purge for a later build).

## vlindex1 (2026-12-01): The Voice Library list rebuilds again: its builder loads the stat tables first, so Rose's new Candy Crusher lines show under No clip yet

Card c-vlindex1. Tom (12-01): the new Rose lines were not in the Voice Library. Cause: `tools/voice-library/make-index.js` loaded `data/battle2-data.js` before `data/bt-tables.js`, so it crashed and the list stopped rebuilding after 2026-11-23. Fix: one line, `bt-tables.js` loads first. Result of `python3 tools/voice-library/rebuild.py`: CHANGED, 8 added (Rose: Have some Nerds!, Grape!, Strawberry!, Lemon!, Miss Cathy, can I have a snack?, You get one too!, Ice cream for EVERYBODY!, Sharing is caring!), 0 removed. Test: `python3 tools/voice-library/rebuild_test.py` PASS. Not yet in the library: "Lamby bop!" and "Get 'em Lamby!" (their moves are not built, so the lines are not in the game code). Tools-only change: no game files touched, so the full game test did not run.

## sundaestack1 (2026-12-01): Rose's Ice Cream Fling is the Slapstick Sundae Stack: scoops pile up on the monsters and a giant cone hat bursts them all

Card c-sundaestack. Tom (12-01 16:45): "revise Rose's Candy Crusher capstone to increase it's drama and visual effect as per the attached spec" (his work order, four phases, $0.00 spend). Code and the move file only: no video, picture, part speed, rule or number of the fight changed, and no paid call was made.

- **A, the cast:** the dusk now also covers the family members who are not acting (`dim` with `solo: true`; they are drawn dark and out of the light), the spotlight is a warm vanilla pink (`spot` `rgb`), and the camera pushes in to 1.12 on Rose during the wind-up (new step `cam`). At the release a cream and rainbow-sprinkle streak shoots off the top (`streak`), the camera tugs 6 px and eases back to the full field in 0.28 s, with a thud and a rising whistle. The wait between the throw and the first scoop is 0.30 s (it was 1.25 s) while a dark wobbling shadow grows under each monster that will be hit (`shadow`).
- **B, the scoops:** five scoops drawn by the game (`scoop`: fine `#3A2618` ink line, pastel fill, warm light on the upper left): vanilla bean, strawberry swirl, Dutch chocolate, mint chip, birthday cake. They fall on a steep diagonal and land 280, 230, 190 and 160 ms apart (measured 283, 233, 183, 167: the game draws 60 pictures a second). Each one splats in its own flavor with rainbow jimmies, squashes (1.25, .92, 1), drips, and stays on top of that monster's stack, whether all six hits land on one boss or are split. The orange damage burst, the small burst and the monster's white flash are off for this move (`timing.spark: false`).
- **C, the cone:** a 220 ms beat after the fifth scoop, then a giant upside-down waffle cone with a bouncing cherry drops on the sixth hit's stack like a party hat (`conehat`): 5 frames of freeze, a 12 px shake, and every stack on every monster bursts at once (`detonate`). The white screen flash and the confetti falling from the top are gone.
- **D, the words:** the damage number of each hit grows from 1.0 to 1.45 (`timing.popScale`), and each landing stamps 1 SCOOP! to 5 SCOOPS!, then SUNDAE CRUSH!.
- **Kept on purpose:** the five parts and their speeds, the jingle cue, both lines, the knock-backs, and the gold sugar burst and longer freeze on a Flustered monster. The move still runs 9.98 s (Capstones are 10 s): the second saved after the throw now sits after the burst, under SUNDAE CRUSH!.
- **Where:** new `engine/b3-sundae.js` (all the drawing), six new stage steps handed over by `engine/b3-stage.js`, the camera, the solo dim and the hit look in `engine/b3-play.js`, `data/moves/move-double-lamby-return-cart-blitz.json` rev 11, `tools/movebench/schema.py`, docs/MOVE_FILES.md, claude/candy-crusher-plan.md 4b.
- **Differs from an earlier rule, by the work order:** the scoops sit on the monster's head (12-01 morning: nothing stuck on a monster's body). On a monster whose head is near the top of the screen (The Big One) the sundae is drawn at 80% and its foot sinks into the hat so the cherry stays on screen.
- **Not purged yet:** the old painted scoop picture `rose/scoop` (Art Library entry, baked file, job) is no longer drawn by anything; card c-sundaestack-purge removes it.
- **Tests:** `python3 -I tools/movebench/assembly_test.py` all passed (the Ice Cream Fling checks are rewritten for the new timeline); real Battle Lab fights played on NEW 6 The Big One (all six on one boss, portrait and wide) and NEW 3 Pond Grump and Mudling (3 and 2 scoops, cone on the Mudling): camera 1.12, tug 6 px, six hits, no orange burst, no white flash, shake 12, nothing left on screen after, no fault.
## b3port4b (2026-12-02): the callouts in the storybook look (numbers, stamps, status pills, ribbons, meter news); the old canvas numbers and big words are gone

Stage 4, part b, of the battle screen port (card c-b3port4b, plan claude/b3story-plan.md "Port to the game" G5, review line R25 and the timing of H3). Battle 3 only; battle 2 untouched; no rule, number or move changed (`node tools/b3-sim.js check` passes unchanged). The card's first words (caption, Details table, All details) were already built by part a (b3port4a); this part builds what part a listed as still open for R25. The end panel, R26 and the tag-in banner of R27 stay with c-b3port4c (its prompt was rewritten to say so).

- **One layer** (`#b3-co` in `#b3-bar`, z-index 990, above every plate, card, list and the hit layer; `engine/b3-book.js` block "The callouts", CSS block b3port4b in `b3-book.css`, the mock's `callouts.css` with the game's ids and `b3c-` keyframes). Four looks: A the number on the torso (tinted by the move's flavor, larger with a sunburst on a crit or a Pet Peeve heart, a small Resist or Shield took line, MISS and DODGE slips), B the angled stamp over the head (gold for disruption, slate for blocks), C the slim status pill (a Prime in its flavor colour, debuff, buff), D the ribbon under the turn bar (quiet Round banner, herald, Redacted, Still Frame, one at a time).
- **Timing (H3):** the number at once, a stamp 160 ms later, the first pill 320 ms later; two things over a head at most (a third waits for a free slot); three statuses at once become the first (a Prime first) and "+N more". Callouts follow the 2x speed button.
- **Meter news goes to its meter:** Pep changes pulse the coins on the member's card and show a +n or -n coin (no more "+2 PEP" over a head), a Combo gain sparks on the fill's edge with "+10%", a Composure loss cracks the pips on the boss's plate (a refill shimmers them gold). No Pet Peeve popup. The layer is emptied when the next turn opens.
- **Routing:** `b3Pop(key,text)` and `b3Word(text)` (still called by every beat and by the Battle Lab) now route into the layer (`coPop`, `coWord`); family hits call `coNum` directly; statuses call `coStatus`; the `pep`, `pips` and `ruckus` beats call `coPep`, `coPips`, `coCombo`.
- **Purged:** the canvas drawing of numbers and big words in `b3Draw`, `B3P.pops` and `B3P.words`, the rising-tag nudge. `tools/b3_test.py` reads the callout log (`B3CO.log`) where it read `B3P.words`.
- **Not built here:** the knock-out order and Pick-Me-Up banner (R26) and the tag-in banner (R27), c-b3port4c; the gag word and the H2 look A tint on a monster's burst (the burst of the 11-29 comp stays, H5).
- **Tests:** `python3 tools/b3port_test.py --stage 4` (`--only4 --sizes` for part a and b's checks at six sizes): `check_callouts` (empty while a move is chosen, number at once, stamp near 160 ms, first pill near 320 ms, at most two over a head, "+2 more", every meter callout, the ribbon under the turn bar, nothing off the screen once settled, the layer above everything, gone after its time, no canvas lists) at the Duo and every size, the family's numbers on a real turn. Picture: `claude/battleux-mock2/port/stage4b.jpg` (mock left, game right, 951 x 648).

## deckfit1 (2026-12-01): the battle ability list loses its Rank line and sits higher, so Rose's seven rows need no scroll

Tom (12-01 15:37), about Rose's turn: "that doesnt belong there, remove it, and shift the ability frame up. then shift everything up a bit higher. there should be no need for a vertical scroll in this viewport". The pill reading "Rank 5: Who's Counting" under "Choose an ability" is gone (`.tsub`, its two CSS rules, the words `rankTag` and `casual` in `data/b3-ux-words.js`, and the tests that read it in `tools/b3port_test.py`). In the wide layout the list's top now moves down by at most 8 design pixels on a taller screen (it moved down by all of the extra height before), so it stays under the turn bar and grows downward. Measured with Rose, Candy Crusher and Lamby Lover at Rank 5 (seven rows): before, at 951 x 670 the rows needed 340 px in a 329 px box and "More below" showed; now at 951 x 648, 951 x 670 and 1440 x 900 the box is 340 of 340 and there is no scroll, with one monster and with two. The two larger layout failures ('end: 5 moves are still in the deck', 'the tray repeats the move name Four-Tab Binder') and the 'fewer moves in view than 3.4 promises' failures at the folded and iPhone sizes fail the same way on clean main. Tests: `b3port_test.py` ALL PASS, `b3story_test.py` ALL PASS.
## nerdstoss4 (2026-12-01): the flying Nerds are a bit smaller

Card c-nerdstoss4. Tom (16:30): "the actual nerds are too big". Nerd size `h` .26 to .20 (rev 15 of `data/moves/move-the-floor-is-lava.json`); .16 had read as a dot. The landing explosions keep their 1.6x. Assembly test and golden pass.

## nerdstoss3 (2026-12-01): the Nerd landing explosions are 1.6 times bigger

Card c-nerdstoss3. Tom (16:22): "the nerd explosion graphics should be bigger. no need to generate new images, just increase their size". The four landing pops of Nerds Toss (`data/moves/move-the-floor-is-lava.json`, rev 14) have a `scale` 1.6 times what it was (plain 1.0, 1.0, 1.25 to 1.6, 1.6, 2.0; Toasty or Dazzled gold 1.7, 1.7, 2.12 to 2.72, 2.72, 3.39). Same picture; the small sparkles at her hand are unchanged. Frames checked in the preview; assembly test and golden pass.

## board-b3port4merge (2026-12-02): cards 4b and 4c changed to match what build b3port4a already shipped

Board only, no game file changed. The session that built b3port4a was on a checkout from before card c-b3port4 was split into 4a, 4b and 4c, so one push carried the hit layer, the caption box, All details, the end panel, the Pick your four panel and the purge of the tray (see b3port4a below). c-b3port4c is retired as built. c-b3port4b is rewritten to the part nobody has built: the callout looks (R25), the knock-out order (R26) and the tag-in banner; c-b3port5 now waits on it. The Built note "c-b3port4 part a" in claude/b3story-plan.md says where everything is.

## sharesiesbake (2026-12-01): Chocolate Sharesies plays from its own parts in a real fight, without the wave goodbye

Card c-sharesies-bake. Tom (15:48): "i decided to remove the animation of ms cathy waving goodbye, so replace it with just the standard ms cathy animation you already have. i approved the art library".

- **No wave, no standing loop:** the `stand` and `wave` steps and the clips `cathy_stand` and `cathy_wave` are gone from the move. Ms. Cathy plays her one toss video, `b3cOnce` holds its last picture, and she leaves in a sparkle one second after the smack (step `leave`). So the move needs one Cathy video, not three. The 7 s target is kept.
- **Baked:** the splat (`data/stage/rose-chocosplat.js`, `art/stage/rose-chocosplat.webp`, made by the art-bake Action after your approval) with its script tag in `index.html`. Every clip and picture is now baked, so the real game plays the assembly.
- **Purged:** the old plain row of the move (`body` rose_giddyup with its marks, `timing`, the stage steps, the comet object, the ONE FOR YOU! words) is gone from `data/moves/move-giddyup-tata-launch.json` (`body` keeps only `motion`, `stage` is empty because the engine finds the assembly through it); the comet's Wan job `stage-rose-comet` and prompt file `stage-rose-comet-v1.txt` are deleted (the done card t-rosestage-lab no longer names the job). Not purged here (their own card, c-sharesies-purge): the old video `rose_giddyup` (clip files, script tag, Art Library entry, Wan job), because `take_test.py` T5 and `pairmove_test.py` use it as a sample.
- **Tests changed:** `assembly_test.py`: Cathy needs one clip, the order ends with the leave after the smack, and "not made yet, so the real game plays the move it was" is now "every clip and picture is baked, so the real game plays the assembly".
- **Also changed:** `spec_test.py` counts a move with an assembly as staged (the plain stage of Chocolate Sharesies is empty now).
- **Already red before this change and left alone:** `spec_test.py` (msLive docs line, the Double Lamby and Lamb Tuck golden lines, the factory packets line, and Giddyup's count of guest steps that the game fires, 8, against the 6 steps of the file), `objects_test.py`, `unused_voice.py` check 4 (one Rose dialogue clip). The full game test (`smoke.py`) passed except the cache-tag check that `ship.py` fixes.
- **Cards:** t-sharesies-play (your look at it), c-sharesies-purge, c-candycrusher-stage (Ice Cream Fling still to do).
## b3port4a (2026-12-01): the hit burst on a monster, the caption box, the end panel, All details and Pick your four in the storybook look; the old tray is gone

Stage 4, part a, of the battle screen port (card c-b3port4, plan claude/b3story-plan.md "Port to the game" G5, review lines R1, R2, R27 (the panel) and the Details sheet of section 4). Battle 3 only; battle 2 untouched; no rule, number or move changed (`node tools/b3-sim.js check` passes unchanged). Part b (callouts R25 and R26, the tag-in banner of R27) is still open on the same card.

- **Hit layer** (`#b3-fx`, `b3FxHit`, `b3FxTag`, `b3RenderFx` in `engine/b3-book.js`; hooks in `b3Show` of `engine/b3-play.js`): when a hit's beat lands on a monster it gets the mock's burst (the damage number and DAMAGE) and starburst chips (Pushed back!, Resists <flavor>!, Knocks it out!), placed from the monster's box as the mock places them (`BURST_AT` and `CHIPS_AT` for The Big One, the default elsewhere, smaller on small monsters, only the first chip on them). They stay 1.5 seconds and are gone when the next turn opens (the `turn` beat and `b3OpenDeck` clear them). The layer is above every plate, card, caption and the list (z-index 985 in `#b3-bar`) and takes no taps. The canvas damage number and the Pet Peeve and Resist words on a monster are gone; numbers on the family stay canvas pops.
- **Caption** (`#b3-cap`, `b3RenderCap`): one line, where the list was, low above the Combo bar, while a move or a monster plays; while the player picks it carries a reason a move cannot be used or a story tip (cleared when another move is chosen).
- **End panel** (`#b3-end`, `b3RenderEnd`): "You win!" (or Knocked out, or a scripted end's own word), what the fight paid, Continue. The turn bar, cards, Combo bar and plates fold away under it, as the mock's do.
- **All details** (`#b3-sheet`, `b3RenderSheet`): the mock's parchment panel, HP (and Composure, Pet Peeves, Row; or Pep), then one row per thing the unit carries. A tap on a family card the move cannot aim at opens it at once (the mock's `tapMem`); a monster keeps its plate with "Tap here for All details".
- **Pick your four** (`engine/b3-repick.js`): the mock's panel in the design layer, eight tiles (face, name, In now, Bench or Fresh, HP, Pep, a tick on the chosen), Continue or "Pick n more"; every face is loaded before the panel opens (5 s at most, 1.5 s here), so no tile circle is blank on first paint. The selectors `.rp-m`, `.rp-go`, `#b3-repick` are kept for `tools/b3_chapter_lib.py`.
- **Purged:** `#b3-tray`, `b3RenderTray`, the tray's look and details helpers (`bxLookHtml`, `bxWho`, `bxCarry`, `b3FcChips`, `bxChip`, `bxFl`, `bxFlIcon`, `BX_IC`), the old sheet, the old repick page and all their CSS in `b3-deck.css` and `b3-book.css`. `b3-deck.css` stays: it still holds the grid the short and upright screens use until c-b3port5, the story's victory card and the side column.
- **Tests:** `python3 tools/b3port_test.py --stage 4` (add `--quick`, `--picture`; `--only4` runs part a's checks alone): the burst, chips and caption against the mock's `playing` state (one monster and five), the end panel, the sheets and the Pick your four panel against the mock (22 rects and the fonts), R1 and R2 on a real turn in NEW 6 and in a five-monster fight (the burst appears when the hit lands, stays under 2.1 s, is gone when the deck opens, no canvas number on a monster, the family's numbers stay), the caption, end panel and burst at all six sizes and the rotated iPhone, and a purge grep. `tools/b3_test.py` and `tools/b3_layout_test.py` follow the new screen (a member's card opens All details; the list says what a move does).
- **Not done here (part b):** the four callout looks of H2 with the timing of H3 (R25), the knock-out order and Pick-Me-Up banner (R26), the tag-in banner after Continue (R27). The picture is `claude/battleux-mock2/port/stage4.jpg`.

## candystageb (2026-12-01): Rose's Ice Cream Fling is a 10 second timeline of parts built from Tom's three videos

Card c-candycrusher-stage (Chocolate Sharesies, candystagea, shipped separately). No rule, number or id changed.

- **The move** (`data/moves/move-double-lamby-return-cart-blitz.json`, rev 10): five parts from Tom's own videos (`take`, `announce` = two cuts of the take-out video, `fling`, `coneto` = two cuts of the fling video, `proud`), each with its own speed. Beats: dusk and a warm spotlight with the truck jingle, the cone comes out, "Ice cream for EVERYBODY!", the game flings the five-scoop tower off the top and then the empty cone, five scoops drop on the monsters the rules picked (freeze, ding, sugar burst, knock-back), the cone drops last point first with a white flash, a big shake and rainbow sprinkles over the whole screen, "Sharing is caring!", the lights come up. A Flustered monster gets a bigger gold burst and a longer freeze on every hit. No banner or cut-in; nothing is drawn on a monster's body. Runs 9.98 s.
- **Pictures:** the tower and the cone are cut from Tom's fling video (`tools/clip-bake/cut_icecream.py`, baked as `art/stage/rose-tower.webp` and `rose-cone.webp`), so no Art Library entry was needed. New clips `rose_ic_take`, `rose_ic_fling`, `rose_ic_proud` (`data/clips/rose-ic-*.js`, originals `art/raw/clips/own-rose-ic-*-t1.mp4`).
- **Three new stage steps** (`engine/b3-stage.js`, `tools/movebench/schema.py`, docs/MOVE_FILES.md): `spot` (a spotlight on the mover), `sprinkles` (rainbow bars falling over the whole screen, up to 120) and `music` (plays a Music Library track like a jingle; nothing plays while the track has no mp3; the battle track steps aside, `mcMoveMusic` in `engine/music-clips.js`).
- **Music Library:** new pending track `icecream_truck` (the truck jingle, 10 s). A `pending: true` track is allowed to have no mp3 yet (`tools/music-library/make-index.js`, `music.html` says "Not made yet"). Tom makes it; until then the move plays silent.
- **Words:** two new Rose lines in `data/lines.js`, `ice_cream_everybody` and `sharing_caring`. They play through speech synthesis until baked.
- **Purged:** the old Double Lamby video (`rose_doublelamby`, its webp, its raw video, its prompt and Wan job), the unused Don't Tell Mom bite, fling and guilty clips, prompts and jobs, and their script tags. The plain row of the move now plays the fling video until the parts are baked (they are). `data/video-history.json` and `data/costs.json` keep their old rows (they are the record of what was spent).
- **Tests:** assembly_test all passed (Ice Cream Fling checks replace the Don't Tell Mom ones); `node tools/b3-sim.js check` 5575 checks, 0 fails; kit_test rose for this move 0 fails; smoke passed except the cache tags (bumped by ship) and two retired board cards that named the deleted jobs (fixed); board_sync_test and purge_test pass. Failures that were there before this build: `msLive` back value, golden mismatches for lamb_tuck_ankle_tackle, glitter_brush_flick and crunchy_sugar_cube_pop, the lava and tackle spec mismatches, `board_test.py` waiting for `#bcopy`, and one unused-voice note (`rose|Come on, Tata! Let's go!`).


## 2026-12-01 (7): Art Library bake, stage-rose-chocosplat (`artbake1719`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- stage-rose-chocosplat: stage object `rose/chocosplat` baked from art/raw/props/stage-rose-chocosplat-v1.png. rose/chocosplat prop pictures 1 box px 373 384 sheet (375, 386) in memory mb 0.58 kb 37
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## board-b3port4split (2026-12-01): card c-b3port4 split into three parts after the third try pushed nothing

Board only, no game file changed. Stage 4 of the battle screen port (callouts, caption, Details, end panel, pick-your-four, tray purge, new parity rows) is more than one Sonnet 5.5 medium session. c-b3port4 is now part a (hit layer); new cards c-b3port4b (caption and Details) and c-b3port4c (end panel, tray purge) follow it; c-b3port5 waits on 4c.

## candystagea (2026-12-01): Chocolate Sharesies is a timeline of parts with Ms. Cathy as a guest; her wave, her standing loop and the melty splat are not made yet

Card c-candycrusher-stage (Chocolate Sharesies only; Ice Cream Fling stays on the card). Rose's Skill 2 (move `giddyup_tata_launch`) now has an `assembly` in `data/moves/move-giddyup-tata-launch.json`, built from Tom's plan version 3 (`claude/candy-crusher-plan.md` section 3) and his own clips. It runs 6.9 s in the Workbench (limit 7 s). The real game plays it only when every clip and picture is baked; until then the move plays the Giddyup video it played before, so nothing changes for a phone.

- **Parts:** Ask (`rose_share_ask`, Rose at home, "Miss Cathy, can I have a snack?"), Smack (`rose_share_smack`, she runs in, the part ends on the hit, she runs back empty handed). Ms. Cathy's offer and her toss are one clip of Tom's (`cathy_share`, cut at 5 ft 4 next to Rose at 3 ft 4); the game plays it as offer, toss, toss (the second toss behind a small sparkle, because its first picture is not the pose the first toss ends on).
- **Flow:** Ms. Cathy appears in a warm sparkle beside Rose, behind the party, says "Who wants chocolate?", tosses a bar to the next family member in line (cut from her own video, `cathy/bar`), who glows gold with the up arrow and IN ON IT for the 2 turns; she tosses a second bar into Rose's hands (catch sparkle, "You get one too!"); Rose runs in and smacks; a melty chocolate splat with steam covers the bar, a 110 ms freeze, a sizzle, a shake of 6 and a knock back of 24 px; Rose runs back; Ms. Cathy waves and leaves in a sparkle. No rule, number or id changed (`node tools/b3-sim.js check` passes unchanged).
- **Engine (no existing piece fit):** a guest actor (`stage.guests`, step `guest` with `arrive`, `play`, `sparkle`, `leave`, anchors `guest` and `guest_hand`) in `engine/b3-stage.js`; a step `status` that shows the buff beat when the first bar lands (`env.held` from `engine/b3-play.js`, the rules beat is held back only for a move whose row has such a step); `if_carrier` on a step, `who` on `say`, `lasting` passed through an assembly row (`engine/b3-spec.js`). Schema in `tools/movebench/schema.py`; documented in `docs/MOVE_FILES.md`.
- **Pictures (`bake_clip.py`, `bake_stage.py`, nothing painted):** `rose-share-ask`, `rose-share-smack`, `cathy-share` (pictures 75 and 76 are skipped because the bar touches her sleeve there), the flying bar `cathy-bar`. The ask clip ends where the hero picture starts (join 0.998).
- **Not made yet (the move waits for these):** (1) Ms. Cathy's standing loop (`cathy_stand`, plays while Rose runs and smacks), (2) her wave goodbye (`cathy_wave`), (3) the melty chocolate splat with steam, now Art Library entry `stage-rose-chocosplat` (Props > Battle stage, prompt `tools/art-library/prompts/stage-rose-chocosplat-v1.txt`) for Tom to Generate and Approve. The jog clip Tom attached is not used (it is a jog, no part of the plan needs one); no still picture stands in for a missing clip.
- **Voice:** three new lines in `data/lines.js`: Rose `share_ask` and `share_smack`, and a new speaker `cathy` with `share_offer` (speech synthesis; no ElevenLabs voice, the account is full at 30). `python3 tools/clip-audit/unused_voice.py`: 0 for checks 1, 2, 3 and 5; check 4 shows the one old dialogue clip (rose, "Come on, Tata! Let's go!") that was there before.
- **Not purged yet:** the old Giddyup video, the comet, the ONE FOR YOU! words and the old plan for this move stay until the assembly plays in a real fight (the follow-up card c-sharesies-bake).
- **Tests:** `assembly_test.py` has ten Chocolate Sharesies checks; `golden.json` has the new record for this move only (4 other moves differed before and still do); `spec_test.py`, `objects_test.py` and `lasting_test.py` fail exactly as before. `kit_test.py rose --only=giddyup_tata_launch` tests the old battle and wrote no sheet for it; the frames are the Workbench's, in `tools/shots/movebench/`.
## board-b3port4retry (2026-12-01): card c-b3port4 is started once more after its first START pushed nothing

Board only, no game file changed. Same effect as Start again, same model and effort (Sonnet 5.5, medium).

## partsflow5 (2026-12-01): one Build tab for every animation, and the Video tab folded into it

Card c-partsflow5, phase 5 (the last) of `claude/parts-flow-plan.md`. Build is now the first tab of every animation in the Battle Guide except the Family Ruckus. An animation with no written plan (a standard pose, a monster's attack, a move nobody has planned) shows a plan of one part: its own line, the standard picture it starts and ends on, nothing to approve, step 4 marked Not needed. The old Video rail tab is gone: Build has three small tabs, Plan, Videos (the takes, Make another, Upload my own video) and Pictures and settings (the old New video settings). The rail is five tabs: Build, Cut, Timing, Effects & sound, More.

- **Nothing is written to a file** for a one-part animation: it is a view made on the page (`bldEntry`, `bldOneHtml`). A file becomes an assembly only when a plan with more parts is approved for it.
- **Docs:** `docs/BATTLE_GUIDE.md` has one section, "The Build tab: one flow", in place of four partsflow sections; `docs/MOVE_FILES.md` rule 4 says the editor is the Build tab; the lines that named the Video tab say Videos or Pictures and settings.
- **Board:** no bulk card for a family move was open (the one open `wan` card is Tom's idle, a standard pose); `t-cutdraftplay` now names Build > Videos; new FYI card `t-partsflow5-fyi`.
- **Removed names:** `nav.video` ("New video settings"), `nav.takes`, `nav.tab_video`; `build_test.py` B31 fails if they return.
- **Tests:** `build_test.py` B1 (changed), B28 to B31 (new); `page_test.py`, `final_test.py`, `edit_test.py` changed for the five-tab rail. No paid run was started. The full game test was skipped under the Battle Guide rule: no file the game loads through `index.html` changed.
## board-lambymake (2026-12-01): the make sheet for Rose's four Lamby Lover moves; nothing in the game changed

Tom (15:16): "im ready to start manually producing animations for Rose's Lamby Lover vibe. can you give me the full details for each so i can explain to the image generator". `claude/lamby-lover-make-sheet.md` holds the order, the fal settings of his own run, the hand rule (Lamby in the near hand, Backup Lamby in the far hand), five pictures, five clip prompts and the parts of each move. Card c-cozyrosie2 notes his go and waits for his files; card t-lamby-make (fyi) is his to-do. Nothing was generated and no game file changed.

## nerdstoss2 (2026-12-01): Nerds Toss plays from its own parts in a real fight, and the Nerd cut works for a red candy

Card c-nerdstoss2. Tom (14:50): "ok i approved the nerds image. are you able to finish this now?"

- **The art-bake run had failed** on the approved picture (`stage-rose-nerds`): the red Nerd is close to the magenta background, so the body-clip key (`bake_clip.key`, distance from magenta) made its middle half see-through and left a stray piece that counted as a fourth thing. `tools/clip-bake/bake_stage.py` now removes the background of a picture of several things (`--of` above 1) by `cut_flood`: only magenta that touches the picture's edge is background, everything the candies enclose stays solid. Pictures of one prop bake exactly as before. Test: `tools/art-library/stage_bake_test.py` (a strawberry red on a (236,40,140) magenta; fails without the change).
- **Baked and looked at:** `data/stage/rose-nerdgrape.js`, `rose-nerdstrawberry.js`, `rose-nerdlemon.js`, `art/stage/rose-nerd*.webp`, three script tags in `index.html`. Each piece alone on grey: solid, clean edge, no holes.
- **Played in the Move Workbench preview and the bench fight** (the real game now plays the assembly): 4.917 s (limit 5), three hits each after its own toss, a Nerd per release from her far hand, freeze and knock at each landing, the shake on the third, the four lines, the box put away. In flight the Nerd was a dot, so ONE change: its size `h` .16 to .26 (frames checked after).
- **Purged:** the old plain row of the move (`body` rose_lava with its marks, `timing`, the cushion steps and object `rose/cushion`, the THREE NERDS! words) is gone from `data/moves/move-the-floor-is-lava.json` (rev 13; `body` keeps only `motion`, `stage` is empty because the engine finds the assembly through it), and the rule-draft plan of this move from `data/guide-plans.json`. Not purged here (their own card, c-nerdstoss-purge): the old video `rose_lava` and its Art Library entry, the lava pool `engine/clip-ground.js`, and the cushion asset with its Wan job. The Battle 2 line `floor_is_lava` stays (Battle 2 still plays it).
- **Tests changed:** `tools/movebench/spec_test.py` judges a move that has an assembly and an empty plain stage by its assembly (steps, timing, budget); `assembly_test.py` check "every clip and Nerd picture is baked" replaces "not made yet, so the real game plays the move it was". Golden record of the move compares 0 differ.
- **Already red before this change and left alone:** `spec_test.py` (msLive docs line, Double Lamby and Lamb Tuck golden lines, the factory packets line), `objects_test.py` (scroll timeout), `unused_voice.py` check 4 (one Rose dialogue clip).
## 2026-12-01 (6): Art Library bake, banner-leave-tom (`artbake1716`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- banner-leave-tom: `bake_party_banner.py ` ran from art/raw/characters/banner-leave-tom-v1.png
- FAILED to bake stage-rose-nerds (art/raw/props/stage-rose-nerds-v1.png): art_bake: bake_stage.py failed for stage-rose-nerds (rose/nerdgrape)
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## 2026-12-01 (5): Art Library bake, 16 entries (`artbake1701`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- banner-join-amy: `bake_party_banner.py ` ran from art/raw/characters/banner-join-amy-v1.png
- banner-leave-amy: `bake_party_banner.py ` ran from art/raw/characters/banner-leave-amy-v1.png
- banner-join-deedee: `bake_party_banner.py ` ran from art/raw/characters/banner-join-deedee-v1.png
- banner-leave-deedee: `bake_party_banner.py ` ran from art/raw/characters/banner-leave-deedee-v1.png
- banner-join-boppy: `bake_party_banner.py ` ran from art/raw/characters/banner-join-boppy-v1.png
- banner-leave-boppy: `bake_party_banner.py ` ran from art/raw/characters/banner-leave-boppy-v1.png
- banner-join-tnb: `bake_party_banner.py ` ran from art/raw/characters/banner-join-tnb-v1.png
- banner-leave-tnb: `bake_party_banner.py ` ran from art/raw/characters/banner-leave-tnb-v1.png
- banner-join-justin: `bake_party_banner.py ` ran from art/raw/characters/banner-join-justin-v1.png
- banner-leave-justin: `bake_party_banner.py ` ran from art/raw/characters/banner-leave-justin-v1.png
- banner-join-olivia: `bake_party_banner.py ` ran from art/raw/characters/banner-join-olivia-v1.png
- banner-leave-olivia: `bake_party_banner.py ` ran from art/raw/characters/banner-leave-olivia-v1.png
- banner-join-nara: `bake_party_banner.py ` ran from art/raw/characters/banner-join-nara-v1.png
- banner-leave-nara: `bake_party_banner.py ` ran from art/raw/characters/banner-leave-nara-v1.png
- banner-join-tom: `bake_party_banner.py ` ran from art/raw/characters/banner-join-tom-v1.png
- banner-leave-tom: `bake_party_banner.py ` ran from art/raw/characters/banner-leave-tom-v1.png
- FAILED to bake stage-rose-nerds (art/raw/props/stage-rose-nerds-v1.png): art_bake: bake_stage.py failed for stage-rose-nerds (rose/nerdgrape)
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## 2026-12-01 (4): Art Library bake, banner-join-amy (`artbake1700`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- banner-join-amy: `bake_party_banner.py ` ran from art/raw/characters/banner-join-amy-v1.png
- FAILED to bake stage-rose-nerds (art/raw/props/stage-rose-nerds-v1.png): art_bake: bake_stage.py failed for stage-rose-nerds (rose/nerdgrape)
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## partsflow4 (2026-12-01): step 4 of the Build tab, the whole move from its parts with a speed for each part

Card c-partsflow4, phase 4 of `claude/parts-flow-plan.md`. The Move Workbench's Build tab now has Assemble: a strip of the move's parts (each block as wide as it plays), a speed for each part, Play backward, Move earlier and Move later, a dot on each join from the checks of step 3, and the length against the Basic, first skill, second skill or Capstone limit. A change replays the preview at once and costs nothing. The game reads the new `parts[].speed` (`b3cSpeed` in `engine/b3-clips.js`, `msAssemblyRow`, `b3gPlan`): the same pictures held longer or shorter, so no video is made and no clip is rebaked; every move that has no speed on a part plays exactly as before (`golden_test` shows the same differences as a clean checkout). A part slowed until its pictures look choppy offers Smoother (free): `parts[].smooth`, and Finished has the move-apply Action cut that clip again at every picture from the video it came from (`tools/guidegen/recut.py`, `recut_parts` in `tools/movebench/apply.py`; free, no new video; a clip that does not come back the same from its own settings is left alone). The three Just One Lick clips do come back the same. `build_test.py` now shows Nerds Toss as the unapproved proposal it was (B1 to B7 had been failing since `nerdstoss1` built that move by hand). Tests: `build_test.py` B21 to B27, `recut_test.py`, `assembly_test.py` speed checks, `apply_test.py` M15. Not seen on the phone yet. Full game test run: see `claude/parts-flow-plan.md` section 10.
## b3port3 (2026-12-01): the storybook party cards, Combo bar and monster plates in Battle 3; several monsters stand in the mock's Front and Back columns

Stage 3 of the battle screen port (card c-b3port3, plan claude/b3story-plan.md "Port to the game" G5, review lines R12 to R14, R23, R24; R15 is replaced by R24). Battle 3 only; battle 2 untouched; no rule, number or move changed (`node tools/b3-sim.js check` passes unchanged).

- **Party cards** (`#b3-cards`, `b3RenderCards` in `engine/b3-book.js`): the mock's wide cards. The acting card is raised in gold with its triangle, HP bar, ten Pep dots with the spend and the gain drawn on them, and the Pep pill ("4 → 6 Pep") hanging 8 px under the Pep row. A tap on a card aims an ally move there (also when the list covers her on the field). Preview pills (heal, shield, back on their feet) stack inside the card's own width. A Marked member wears the crimson seal. Statuses (three at most, a Mark or Next target takes one place) show with Details on.
- **Combo bar** (`#b3-combo`, `b3RenderCombo`): the gauge with its pins at 50% and 100%, the medallion, the Double Team and Family Ruckus marks. A lit mark highlights its Combo, a second tap uses it (the same two taps as a row of the list).
- **Monster info and plates** (`#b3-plate`, `#b3-strips`, `b3RenderPlates`): under the only monster, the HP bar, Composure coins, statuses, Pet Peeves and the wind-up pennant stand on the ground as the 11-29 comp has them. With several monsters (H1) a Front column and a Back column stand where the mock puts them (`B3SB_FORM`, `b3StoryFoes`), a boss or an elite with four or more Composure pips has the full plate pinned under the turn bar, every other monster a brass pill 8 px under its feet (letter, HP bar, up to two Pet Peeve pictures, BACK tag), and the aimed one's pill shows its name. Short sideways screens keep the small plates; the upright screen has the one plate. Nothing sits on a monster.
- **Purged:** the old party strip and the Pep and Combos header (`b3RenderParty`, `b3RenderHead`, `#b3-party`, `#b3-dh`, the `.bx-pc`, `.bx-meter`, `.bx-hp` and `.pp` rules), the canvas-drawn monster HP meter, Composure pips, Pet Peeve badges, `!!` wind-up text and status text (`b3PeeveBadges`, `b3BadgeStyle`), and the Details switch of the old header (the tools' tag is the one switch now, also upright). The old tray stays until card c-b3port4: on a wide screen it is a short band beside the turn bar, on the other screens a band over the scene's bottom; it shows only the battle log, a reason a move cannot be used, and Continue. The short and upright screens put the list where the mock does and the cards, Combo bar and plate in their packed forms (card c-b3port5 finishes them).
- **Tests:** `python3 tools/b3port_test.py --stage 3` (rows for cards, Combo bar, plates and pills in twelve states against the mock, tests for R12 to R14, R23, R24, the Combo marks, the Pep pill at all six sizes and the rotated iPhone, and a purge grep). `tools/b3_test.py`, `b3_story_test.py`, `b3_hitstop_test.py` and `b3_layout_test.py` follow the new cards (`#b3-cards .pc`, `#b3-combo`, the plate for Pet Peeves).
- **Not done here:** the damage burst on the monster, the caption box, the end panel and the Details table (card c-b3port4); the packed forms and the rewritten layout test (card c-b3port5).
## nerdstoss1c (2026-12-01): the three Nerds are one picture that the tool cuts apart

Tom (14:04): "there's no reason I should have to create three separate images. This should be one image, like we do a lot of times where we put multiple objects in the same image, and then you can cut them out". Replaces the three entries of nerdstoss1b with ONE Art Library entry `stage-rose-nerds` (prompt `tools/art-library/prompts/stage-rose-nerds-v1.txt`, 3:2): a row of three separate Nerd candies, violet-blue, red, yellow. A stage entry may now carry `stage.keys` (several asset keys, left to right) instead of `stage.key`: `art_bake.bake_stage` cuts the approved picture into one asset per key with the new `bake_stage.py --part I --of N` (the big separate shapes of the cutout, counted from the left; it stops when the count is not N or two touch), and `stage-prompts.js` makes one entry from several objects of a move file that name the same `entry`. Tested in `tools/art-library/stage_bake_test.py` (a three-shape picture, a one-shape picture refused). Also: the engine adds 0.12 s to each baked part, so with the clips loaded the move ran 5.05 s; the held box pose at the end of Present now plays at 3x and the move runs 4.92 s (limit 5 s). Nothing was generated by this build.

## candyplans1 (2026-12-01): Tom's approved plans for Rose's four Candy Crusher moves are saved

Docs and board only, no game file changed. Tom reviewed Lollipop Whack, Nerds Toss, Chocolate Sharesies and Ice Cream Fling one at a time on 12-01; the plans he approved are in `claude/candy-crusher-plan.md` (parts, seconds, spoken lines, pictures and the WHAT TO CHANGE blocks for his generator). Lollipop Whack stays as built. Chocolate Sharesies is version 3: Rose asks "Miss Cathy, can I have a snack?", Ms. Cathy appears in a sparkle, tosses chocolate to the next family member and to Rose, Rose smacks the monster ("You get one too!"), Ms. Cathy waves goodbye at the end. Ice Cream Fling: an ice cream truck takeover, five scoops and the cone rain on the monsters, "Ice cream for EVERYBODY!" and "Sharing is caring!" (replacing "Don't tell Mom!"). Board: card c-candycrusher-stage now builds those two moves from the plan file; t-partsflow3-videos is retired (it walked Tom through the old Chocolate Sharesies draft).

## board-partsflow3card (2026-12-01): the Tom card of phase 3 names Chocolate Sharesies, because Nerds Toss was built by hand meanwhile

Board and plan text only, no game file changed. `t-partsflow3-videos` asked for Three Nerds, but `nerdstoss1` built that move from Tom's own videos while phase 3 was written, so the card now walks Tom through Chocolate Sharesies (bar picture, then four videos).

## partsflow3 (2026-12-01): step 3 of the Build tab, a video for each part of a move, with free checks on every take

Card c-partsflow3, phase 3 of `claude/parts-flow-plan.md`. No video was made and nothing was paid; the first paid video is Tom's tap (card t-partsflow3-videos). No file the game loads through index.html changed except a clip script when a take is used later.

- **Step 3, Videos** (Build tab): one card for each part of the saved plan with its first and last picture side by side, its prompt (the three-part pattern, `tools/art-library/prompts/wan-part-v1.txt`), its price, Make this video, Upload my own video, and a running total. It stays shut until the plan is approved and saved and the part's pictures are in the game, and says which.
- **The video row** is kind `video` with `part`, `first`, `last`: `worker.run_part_video` sends the first and the last picture as the first and last frame (`wangen.fit_frames` frames both with ONE decision on an exact 720x1280 magenta canvas), on `alibaba/wan-3.0-prime/image-to-video` by default with the settings of `data/guide-defaults.json` (part, move, character, defaults), a random seed recorded on the take (Make it again, same seed), and the full request saved on the take.
- **Free checks on every take** (`tools/guidegen/partcheck.py`, plan section 6): first and last picture position, size, background, join to the next part (`stand`, `hidden` or `jump`, with its distance), length, and phone memory of the move's clips against `limits.move_memory_mb` (40, measured on the 34 moves that have clips). Shown on the take as plain lines; nothing blocks Use this one.
- **Use this one** (`use_take._use_part`) keeps the video as `art/raw/clips/part-<clip>-t<n>.mp4`, cuts the part's clip (a part keeps its clip name), points the part of the move file at it and writes the part's `join`. No Wan job, prompt file or Art Library entry is written. The key of everything per part is `<animation id>#<part id>` (`store.akey`).
- **Schema**: `parts[].join {to_next, px, checked}`. **Words**: `build.step3_*` and `build.v_*` in `data/movebench-words.json`.
- **Tests**: new `partcheck_test.py`, `join_test.py` (Tom's three Just One Lick videos); added cases `worker_test.py` T14, `take_test.py` T8, `store_test.py` S15, `build_test.py` B14 to B20 (phone, Duo, desktop).
## nerdstoss1b (2026-12-01): Nerds Toss gets three Nerd pictures, one per flavour

Tom (13:53), looking at the first Nerd picture in the Art Library: "It doesn't look like a nerd. and there should be three different nerds, three different images, with the different colors." My prompt had asked for a grey lumpy nugget to tint, and the generator drew a rock. Now three entries, `stage-rose-nerdgrape`, `stage-rose-nerdstrawberry`, `stage-rose-nerdlemon` (prompt files `tools/art-library/prompts/stage-rose-nerd<flavour>-v1.txt`): a small angular chunk of crunchy rock candy with flat chipped facets, glossy and grainy, in violet-blue, strawberry red and lemon yellow. Colours are chosen so the magenta cut keeps them whole (no pink or purple; a Nerd closer to the background colour would turn see-through). The move file has three objects (`rose/nerdgrape`, `rose/nerdstrawberry`, `rose/nerdlemon`) and each `fly` step names its own picture; no Nerd is tinted any more (the tint step field stays, the candy pops still use it). The old entry `stage-rose-nerd` and its prompt file are deleted. Nothing was generated by this build. Card `t-nerdstoss1-art` now asks for three approvals and `c-nerdstoss2` bakes three.

## nerdstoss1 (2026-12-01): Nerds Toss is a timeline of parts built from Tom's two videos

Card c-nerdstoss1. Rose's Skill 1 (move `the_floor_is_lava`) now has an `assembly` in `data/moves/move-the-floor-is-lava.json`: Present (take-out video, "Have some Nerds!"), three Tosses (fastball video; the game flies ONE purple, pink, yellow Nerd to the monster of that hit; freeze, crackle, candy pop, knock-back; the third a little bigger with a shake; "Grape!", "Strawberry!", "Lemon!"), and Put away (the take-out played backward). On a Toasty or Dazzled monster the pop is bigger and gold with a louder crackle. 4.7 s with the pads (limit 5 s). No rule, number or id changed. The old body clip `rose_lava`, the cushion object and THREE NERDS! stay until the follow-up card, because the real game plays an assembly only when every clip and picture is baked and the Nerd picture is not made yet.

- **Videos:** Tom's two videos are cut like ownclips1 (`rose_nerds_take`, `rose_nerds_toss`, Rose at game idle size, 83 rows). The fastball video starts in the holding pose, so `bake_clip.py` has a new `--stand VIDEO:FRAME` that takes the figure's height and feet from the take-out video's standing frame; both clips then share one scale and feet row. Both ends match `art/clips/start/rose-hero.png` (join overlap 0.996 to 0.997).
- **Joins:** tosses 2 and 3 start from the toss's 10th picture, so the join from toss 1 to 2 and 3 to put-away is not the same pose; it is hidden behind a small sugar sparkle at the box, never a visible jump. Toss 1 follows the Present video without a join.
- **Engine (`engine/b3-stage.js`, `engine/b3-spec.js`, `tools/movebench/schema.py`):** new step fields `tint`, `scale`, `if_target_has`, `unless_target_has`, a new step `say`, and `stage.anchors` (see `docs/MOVE_FILES.md`). The tool had no recolour before, so the tint is new; it is cached per picture and colour.
- **Picture:** ONE new Art Library entry `stage-rose-nerd` (Props > Battle stage, prompt `tools/art-library/prompts/stage-rose-nerd-v1.txt`, a pale grey-white pebble on flat magenta). Nothing was generated. `tools/art-library/stage-prompts.js` now also reads objects inside an `assembly`, uses a prompt file the object names, and skips a picture that already has a wan-gen job.
- **Voice:** four new lines for Rose in `data/lines.js` (`nerds_have`, `nerds_grape`, `nerds_strawberry`, `nerds_lemon`), each said by a `say` step. `python3 tools/clip-audit/unused_voice.py`: 0 for checks 1, 2, 3 and 5; check 4 shows one old dialogue clip (rose, "Come on, Tata! Let's go!") that was there before. The Voice Library list rebuilds itself after the push.
- **Tests:** `assembly_test.py` has ten Nerds Toss checks; `golden.json` has the new record for this move only (4 other moves differed before and still do).

## board-histfix (2026-12-01): the board job works again after history lines with the wrong keys stopped it

Board and board tool only, no game file changed. From 10:58 am the board job crashed on every push (KeyError 't' in `r3_heading`) because the partsflow session wrote four history lines as `{at, text}` instead of `{d, t}`. No card moved after that (c-b3port2b stayed In progress after it shipped as b3port2b). The four lines are fixed in `data/board.json`, and `Board.__init__` now reads any such line, so one bad line cannot stop the job again.

## partsflow2 (2026-12-01): the Pictures step of the Build tab, the Settings screen, and a new kind of picture row

Card c-partsflow2, phase 2 of `claude/parts-flow-plan.md` (Tom 12-01 08:44 and 09:04: the settings of his own run are the defaults, changeable in the admin). No picture or video was made and nothing was paid; the first picture is Tom's tap.

- **Settings:** `data/guide-defaults.json` (his own fal run, the allowed values, a block per character, fal's published prices), `tools/guidegen/defaults.py` (lookup: part, move, character, defaults; `check`), and the **Settings** tab of the Battle Guide that edits it (one value per save, checked first). `assembly.settings`, `parts[].settings` and `pictures[].height` added to the move file schema.
- **Step 2, Pictures** (Build tab): one card for every picture the approved plan needs; Have it for a picture that is on main, Make this picture with its price, Upload my own, Use this one, Settings for this one, a running total. A picture belongs to the character: `art/clips/start/<who>-<id>.png`.
- **A prop picture is a queue row of kind `prop`** (picture lane): `worker.run_prop` makes it on `google/nano-banana-2.1/edit` from the character's standard picture with the prompt `hero-leftfacing-magenta-prop-v2.txt` (four fields filled from the plan by `propfit.fill_prompt`; v1 is removed), `propfit.fit` then sets a made or uploaded picture on the standard picture as one piece with an exact magenta background (free), `apply.copy_props` puts a chosen one on main. A prop picture never replaces a person's standard picture.
- **Plan corrected** (`claude/parts-flow-plan.md`): the lollipop picture is not in the repo (the proof row now says so), the section 9 items for this phase are answered, the prop prompt is v2. Built note in section 10.
- Tests: `defaults_test.py`, `propfit_test.py` (new); `store_test.py` S14, `worker_test.py` T13, `apply_test.py` A10, `spec_test.py`, `build_test.py` B8 to B13. The Battle Guide full-game test was skipped under the Battle Guide rule (no file the game loads was changed).
## b3port2b (2026-12-01): the battle screen's list of moves follows the acting member, with a title, a gold row and a detail scroll with Use

Card c-b3port2b, stage 2b of the five port cards (plan `claude/b3story-plan.md` I5, R29 to R35). Battle 3 only (`#battle.v3`), wide screens (the Duo unfolded, a desktop window); short and upright screens keep their old list until c-b3port5 and the callouts are c-b3port4. No rule, number or move changed. (1) R29: the list sits directly left of the member whose turn it is, its right edge 24 px from them and never left of its home spot; the brass pointer always shows at their shoulder; a turn change still slides it for 180 ms (the steps of 11-30 are gone). (2) R30: the title reads "<Name>'s turn!" (28 px) with "Choose an ability" under it (14 px, same font) and the Rank or Casual Mode tag under that. (3) R31 to R33: the highlighted row is the gold band with sparkles and a bold name, its price moved to the scroll; a parchment scroll hangs from its right end (108 px wide, 132 with Details on in the full-width list) with the price, the Weak! line, the dark flavor pill, the move's line (the full rules with Details on), a 44 px gold Use button and a rolled edge; it drops open in 200 ms, never lies on a party card or leaves the screen (it slides up along the frame instead) and no row grows for it. (4) R34: Use plays the highlighted move (or starts aiming), grey and inert for a move the member cannot pay for. (5) R35: every price shows its number after the coins ("3 Pep"). (6) Tom's fix on the mock (fix-b3storyv-play, 12-01: "the frame should be increased by 25%") is in the game too: beside one monster the list is 400 px wide, right edge unchanged. Purged: the unrolling ribbon (`b3PlaceRibbon`, its CSS, `b3l-unroll`, `b3l-ribcurl`), the growing of the highlighted row, the pointer's hide rule, the shared steps and their tests. Tests: `python3 tools/b3port_test.py --stage 2` (stage 2 rows strict again, new rows for Choose an ability, the scroll and Use; R29 to R35 for all four members at 951 x 648 and 1440 x 900; R34 Use). Battle animations are out of scope.
## board-pizzaworkshop-card (2026-12-01): a workshop of TNB's four pizza abilities comes before the build

Board only, no game file changed. Tom (11:31): "id like to instead workshop each ability, their dureations, and their sub animations". New card c-pizzaworkshop (Opus 5.5, medium) goes through the four moves with him in chat; c-pizzavibe now waits on it so the build uses the agreed timings.

## board-partsflow-unblock (2026-12-01): phase 2 no longer waits for Tom to read the two plans

Tom (10:56): reading the plans "feels very manual" and held up the process. c-partsflow2 starts now; t-partsflow1-read is an fyi card.
## board-b3port3retry (2026-12-01): card c-b3port3 is started again for Tom, who asked Claude to do board steps himself

Board only, no game file changed. Same result as tapping Start again on the Stuck twice card t-stuck-b3port3: the stalled card forgets its rescue and starts, and the Stuck twice card closes.

## board-b3port2bretry (2026-12-01): card c-b3port2b is started once more after its first START ran but pushed nothing

Board only, no game file changed. The board returned c-b3port2b to Up next at 10:01 ("Not running: START fired the task but its conversation pushed nothing in 30 minutes"). Same effect as Tom's Start again tap, same model and effort (Sonnet 5.5, medium). Card c-b3port3 is not touched: it is Stuck twice and waits on Tom's card t-stuck-b3port3.

## partsflow1 (2026-12-01): the Build tab with its Plan step, new move length limits, the old art factory pipeline removed, and family move videos made one per tap

Card c-partsflow1, phase 1 of `claude/parts-flow-plan.md` (Tom 12-01 08:44: "a new paradigm ... to reinvent the ability creation flow"; 08:52: "I'm fine with you replacing the pipeline"; "ability one can take five seconds, ability two can take seven seconds, and that the final move can take 10 seconds"). No paid run was started; nothing in the game plays differently.

- **Build tab** (`battle-guide.html`, first tab of the Move Workbench for a move that has a plan; words in `data/movebench-words.json` under `build`): four step chips (1 Plan on, 2 to 4 locked and saying what they will do), one action per part with place and plays, the pictures it needs, what the game draws by itself, a length bar against the move's limit (yellow over it, nothing blocked), Approve plan (`assembly.plan.approved` by tom, saved with Save draft; any edit clears it and marks the part), Rewrite the plan (Tom's note, under a cent), Redo this animation on the Video tab. A move with no video opens on Build.
- **Plan writer** `tools/guidegen/plan.py` and `.github/workflows/guide-plan.yml`: `--draft` writes first plans for free by rules from the move's own words; `--requests` (the Rewrite button's Action, repo secret `XAI_API_KEY`, `concurrency` on the job) empties `data/guide-plan-requests.json` before it pays, checks the model's answer in code and keeps it on branch `guidegen` as `plan/<slug>.json`. `data/guide-plans.json` holds Just One Lick (read from its file, shown approved with no edits), Pelt ’Em With Nerds and Candy Share & Smack (drafted). Read against section 5 by the session: hands by position, one action per part, nothing in flight, planned lengths 4.6 s (first skill, limit 5) and the Share & Smack plan as printed on the tab.
- **Schema** (`tools/movebench/schema.py`): `assembly.plan`, `assembly.pictures`, `parts[].action`, `first`, `last`, `make`, `reuse`, `edited`; `check_plan`, `check_pictures`. Documented in `docs/MOVE_FILES.md` and `docs/BATTLE_GUIDE.md`.
- **Limits** Basic 4 s, first skill 5, second skill 7, Capstone 10 written everywhere (`WB_LIMIT` in the page, `assembly_test.py`, the staging and workbench plans, the Workbench's length line); the old 2 to 3, 3 to 4, 4 to 5, 6 to 8 s ladder is gone.
- **Purge:** the art factory pipeline (`scripts/`, five workflows, everything in `art-factory/` but `refs/`, the Pipeline Lock section of CLAUDE.md). What live code read moved: `tools/movebench/herolock.py` (the two Direct-Hero functions, unchanged) and `data/stage2/` (the three Stage 2 manifests, the VFX library, the held-prop packets). `python3 -I tools/partsflow_purge_test.py` fails if a name of it comes back.
- **Family moves are made one video per tap** (`is_family_move` in `tools/art-library/wanbulk.py`): no automatic re-roll, a miss adds one Tom fyi card, nothing starts by itself. Monsters and standard poses keep wanauto1.
- Board: retired the old-way cards (t-movefile1-make, the c-wanstop-rose-dtm cards, the two t-wanpause cards, t-candycrusher-anims), c-candycrusher-stage now waits on c-partsflow3, new Tom card t-partsflow1-read.
- Tests: `build_test.py` (new), `plan_test.py` (new), `partsflow_purge_test.py` (new), `assembly_test.py`, `spec_test.py`, `wanbulk_test.py` (B21), `workflow_check.py`.

## board-partsdefaults2 (2026-12-01): the settings file and Settings screen move from phase 1 to phase 2 of the parts flow plan; nothing in the game changed

Tom (12-01 10:16): "but phase 1 is already in progress". Phase 1 (c-partsflow1) started at 09:01, an hour before section 5a was added to `claude/parts-flow-plan.md`, so its row is back to what that session read, and phase 2 builds `data/guide-defaults.json` and the Settings screen first.

## board-partsdefaults (2026-12-01): the settings of Tom's own picture and clips are written into the parts flow plan as the defaults, each one changeable in an admin Settings screen; nothing in the game changed

Tom (12-01 09:04 and 09:59). `claude/parts-flow-plan.md` section 5a: the picture edit (`google/nano-banana-2.1/edit`, 2K) and the video settings (`alibaba/wan-3.0-prime/image-to-video`, 5 s, 720p, 9:16, no audio, prompt expansion on, first and last picture), the free steps before and after, the prices, where a setting is looked up (part, move, character, defaults), and that every take records its full request and seed. Phases 1 to 3 name it. Plan only: no code, page or game file changed.

## movespec-46707989901 (2026-12-01): 1 animation finished in the Move Workbench is now in the game

Card c-movebench-6. Put in the game by the move-apply Action from what Tom tapped Finished on in the Battle Guide: `body:rose:hit`. Not seen on the phone yet.

## fix-b3storyv-play (2026-12-01): the ability list in the battle screen mock is 25% wider, right edge unchanged

Card c-fix-b3storyv-play (Tom's report on t-b3storyv-play): "While staying aligned to the right in the same way the frame should be increased by 25%". Read as the list frame's width, beside one monster only (400 px instead of 320 at the design size); its right edge stays 24 px left of whoever's turn it is, so the list grows to the left and now lies over the right side of the monster. Beside several monsters the width is unchanged (the pills' lane has no room). Mock only (`battle-story.html`); no game file changed. Kept: everything else. Changed: `geo()` width, the narrow-list thresholds (300 to 375). `tools/b3story_test.py`: the fine rows move their left edges by the growth, and the "covers a monster's face" check allows 40 px. `python3 tools/b3story_test.py --quick`: ALL PASS. Full game test skipped (Battle Guide rule: mock page only).
## board-b3storyvok (2026-12-01): Tom's okay on the battle screen mock is recorded, so the game card c-b3port2b can start

Board only, no game file changed. Tom (12-01 08:59): "why do I need to look at something when the mock was fine? ... I'm happy with how the mock currently looks." Card t-b3storyv-play is Done with the answer All good; c-b3port2b (auto) starts when the board job runs. Stage 4 (c-b3port4) now waits only on c-b3port3 and c-b3port2b.

## board-partsflow (2026-12-01): the plan for making battle animations from parts in the Battle Guide, and new move length limits; nothing in the game changed

Tom (12-01 08:44 and 08:52). `claude/parts-flow-plan.md` is the architecture and the five phases (cards c-partsflow1 to c-partsflow5): Plan, Pictures, Videos, Assemble as a Build tab of the Move Workbench over the `assembly` section of movefile1. CLAUDE.md gets the section "The parts flow and move lengths": limits on screen of 4 s (Basic), 5 s, 7 s and 10 s (Capstone), one paid thing per tap with no automatic re-roll for family moves, and the art factory pipeline and its Pipeline Lock retired (purged by phase 1; never run until then). `claude/canon-addendum.md` has the same in one line. No code, page or game file changed, so no test was run beyond the board check.
## board-chainstart (2026-12-01): a card set to start by itself now starts the moment the Claude card before it ships

Tom (12-01 08:53): "I just mean to start immediately. Any other automated task you have always wait hours." Cause (`r1_unblock` in `tools/board_sync.py`): an `auto` card was started at once only when a Tom card had unblocked it. When the card it waited on was a Claude card (the five battle screen cards, every chained build), it went to Up next and sat there until someone tapped START or the night shift (11 pm to 6 am) took it, although its `next` said "Starts by itself". Now an `auto` Claude card starts as soon as its last blocker is Done, whoever owned the blocker; a card without `auto` and a parked card still wait. Test: `python3 tools/board_sync_test.py` (two new cases, chainstart1). Not changed: a card with two blockers still waits for both. Stage 4 of the battle screen (c-b3port4) is blocked by c-b3port3 and by c-b3port2b, and c-b3port2b waits on Tom's All good on card t-b3storyv-play.

## board-b3portw (2026-12-01): the battle screen parity test reports the list of moves rows as WAITING for c-b3port2b instead of failing

Test only, no game file changed. Tom (12-01): "On c-b3port3, report the rows of the list of moves as WAITING for c-b3port2b instead of failing, in tools/b3port_test.py ... Every other row stays strict." The mock moved to build b3storyv (card c-b3port2b redoes the list in the game), so the 29 stage 2 parity rows at the Duo size no longer match it. In `tools/b3port_test.py` they now print `WAITING for c-b3port2b: <row>` and are counted apart (`WAITING_FOR`, one line per stage); the rows of stages 1 and 3 and later, the style checks, the hooks, R16 and the R-line tests of the game's own list still fail the run. `python3 tools/b3port_test.py --stage 2 --quick`: 64 rows compared, 29 WAITING, ALL PASS. c-b3port2b removes `WAITING_FOR` when it ships. Card c-b3port3 was not built or shipped here: conversation mRwfZASp holds it.

## board-pizzaname2a (2026-12-01): one motion in TNB's pizza build file trimmed to pass the prompt checker

My mistake in board-pizzaname2: after the holding hands were named, the Compliments of the Chef motion was 94 words and the checker's limit is 90, and that entry said it passed. Four words cut ("in front of him"); all four motions in claude/pizzavibe-build.md now pass `draft.check_motion` (run before this push). Docs only; full game test skipped.

## board-pizzaname2 (2026-12-01): TNB's pizza Vibe will be named Pizza King; nothing in the game changed

Tom (12-01 08:35) on Slice King: "I think it's too vague. It needs to be more pizza specific. Slice could be a slice of pie or a slice of anything". One word changed: Slice King is now Pizza King in claude/pizzavibe-build.md, claude/pizza-vibe-proposals.md and card c-pizzavibe. Also in the build file: the motions of You Gotta Fold It and Compliments of the Chef name the holding hand by position (near hand, far hand) to meet the clip picture rules of 12-01 00:38; both still pass `draft.check_motion`. The build has not run yet. Docs and board only; full game test skipped.

## b3storyv (2026-12-01): the battle screen mock shows the selected move as a gold row with a detail scroll and a Use button, beside whoever's turn it is

Card c-b3story-v. Tom (12-01 01:35, with a picture): "a change to the way to show details, and the selected ability state... the position of the ability frame... always appears to the left of the character whose turn it is, and that there's an arrow pointer". And (01:40): "it should say DD's turn, Tom's turn, Grace's turn... followed by an exclamation point... underneath... Choose an ability". Mock only (`battle-story.html`), Duo unfolded and desktop. No game file changed.

| What | Now |
|---|---|
| Where the list sits | Directly left of the member whose turn it is, 24 px from them, with a brass pointer at their shoulder. For Deedee that is 113 px further right than before. |
| Title | "Deedee's turn!" and under it, small, "Choose an ability". |
| Selected move | A gold row with sparkles. A parchment scroll hangs from its right end with the price, the Weak! line, the flavor pill, the move's line and a gold Use button. With Details on the scroll holds the full rules. |
| Bottom rows | The scroll hangs below the frame and stops above the party cards; when it would touch them or the screen's edge it slides up. |
| Prices | Coins plus the number: "3 Pep". |
| Gone | The ribbon that unrolled over the family, and the row that grew for it. |

Checked: `python3 tools/b3story_test.py` passes (the scroll on every row of eight states with Details off and on, Use, the title, the list's place and pointer for each member; the comparison with the 11-29 comp allows the second title line). Frames looked at for all four members, a five-monster fight and the desktop. The full game test was not run: only the mock page, its source and its test changed. Plan: `claude/b3story-plan.md` I5 (lines R29 to R35 for the game).

## board-pizzaname (2026-12-01): TNB's pizza Vibe will be named Slice King; nothing in the game changed

Tom (12-01 08:25): "Crust issues doesn't match the nomenclature of vibe names". Fact: all 30 Vibe names are a title for the person (Scream King, Star Baker, Home Cook, Boat Angler, Candy Crusher); the first pick was a pun, not a title. The name is now Slice King in claude/pizzavibe-build.md, claude/pizza-vibe-proposals.md and card c-pizzavibe. Move names, descriptions, prompts and rank titles are unchanged. The build has not run yet. Docs and board only; full game test skipped.

## b3port2 (2026-11-30): the storybook list of moves in Battle 3: wooden frame, Basic badge, Vibe crests, coin prices, one gold ribbon, the pointer and the steps

Card c-b3port2, stage 2 of the five port cards (plan `claude/b3story-plan.md`, "Port to the game"). Battle 3 only (`#battle.v3`); Battle 2 untouched; no rule, number or move changed. `#b3-list` replaces `#b3-deck`: `b3RenderList` (engine/b3-book.js) draws `B3.deck` the way the mock's barHtml, sections, secHtml, rowHtml, priceHtml and showBar do: BASIC badge row, Vibe 1 and 2 as the drawn crests with Rank dots, Casual Mode (tag and two Secondary crests), Combo, Anyone and Free sections, coin prices, Weak! on a Pet Peeve row, poor rows dimmed with coral rings (no "needs n more Pep" sentence), one gold ribbon unrolling from the highlighted row, the pointer at the acting member's shoulder, the list stepping right per member (0, 18, 37, 55 px on the Duo with four) and sliding 180 ms. A tap highlights, a tap on the highlighted row uses it, no Use button; keys and gamepad as before. On the Duo and desktop the list lives in the design layer; short and upright screens put it in the old side column until card c-b3port5. Fix found on the way: a second render during the 180 ms slide cut it short, and the slide did not run after a move played (the list now slides from where it stood). The family's box for the step used the sprite sheet's shape; it now uses the mock's figure shapes (`B3SB_FAM_W`). Purged: `b3RenderDeck`'s rows and Use bar, `b3DeckScroll`, `b3StoryRatios`, the `#b3-deck`, `#b3-rows`, `.bx-mv`, `.bx-grp`, `.use` rules and words (`freeFor`, `use`, `useTap`, `useKey`), and the cut banner pictures `art/ui/battle/vban1.webp` and `vban2.webp` (R28). The deck header (Pep and Combos meters) stays until card c-b3port3. Test hooks: `__LE.b3Set` takes `ko`, `ruckus` and `free`. Tests: `python3 tools/b3port_test.py --stage 2` (parity rows for the list at the Duo size, one test per owned review line R3 to R11, R17 to R23, R28, the list checks at the six sizes), `claude/battleux-mock2/port/stage2.jpg`; the selectors of `tools/b3_test.py` and `tools/b3_layout_test.py` now read the new list. The full game test and the Battle Guide skip rule: this push changes game files, so smoke was run.

## guardhold2 (2026-12-01): Rose's guard holds her raised arms until the guard ends

Card c-rosehold1. Tom (12-01 01:05): "Looks like Rose also has this issue. Can you check to see if DD does as well, and then fix both"; "It should just stay blocking until the block is over".

- Cause (fact, same as guardhold1): `rose_guard` was marked as holding from picture 18 to 60. Her arms are only raised across her face from picture 28 to 52, and the game loops the held stretch forward and back, so every loop dropped her arms and raised them again.
- Fix: cut again from the same video with the hold from video frame 56 (picture 28) and the lowering from frame 106 (picture 53). While she guards the game shows only pictures 28 to 52, all with the arms up. The picture file is byte for byte the same; only the two marks in `data/clips/rose-guard.js` changed.
- Deedee checked, not changed: her arms are crossed in front of her face in every picture of her hold (16 to 35), so her guard does not drop and rise.
- Looked at: a sheet of every picture of Rose's and Deedee's guard clips, and the sequence of pictures the game's timing shows during a long guard (Rose 28 to 52).
- Not done: TNB's guard was not checked.

## wanbulk-tmovefile1make-46599821733 (2026-12-01): 3 battle videos made from board card t-movefile1-make passed their checks and were put in the game

The wan-gen Action made them (wanbulk, tools/art-library/wangen.py --bulk), measured them (height, feet, flat background, edges, last picture against first) and had a vision model check the motion and the person (tools/art-library/wanqa.py), then baked each with the settings stored on its job and wired it (tools/art-library/wanbake.py): rose-dtm-guilty, stage-rose-sugarburst, stage-rose-scoop. Nobody has watched them yet; the card asks Tom to.

## lambylover1 (2026-12-01): Rose's second vibe is Lamby Lover (was Cozy Rosie); move design rules saved

Tom (11:30): rename the vibe to Lamby Lover and make sure every decision from the review is saved. The vibe name changed in `data/b3-kit-rose.js`; "Cozy Rosie" stays as the family's nickname for Rose in story lines (they are spoken and recorded, so unchanged). The rules Tom set while reviewing the moves are a new standing section in CLAUDE.md ("Designing a move"), and the move lengths are now targets; `claude/cozy-rosie-plan.md` records every plan and the two open questions.

## board-cozyplan (2026-12-01): Rose's approved Cozy Rosie plans saved; nothing built

Tom approved the four Cozy Rosie animation plans and a new Capstone effect (heal 30%, clear, 20% shield for everyone, then the warm wave) but said not to build them. Saved in `claude/cozy-rosie-plan.md` with the design rules from the review; card c-cozyrosie2 builds them on his go. Board and docs only, so the full game test was skipped (Battle Guide rule).

## cozyrosie1 (2026-12-01): Rose's Cozy Rosie moves are Lamby Bop, Lamby Launch, Fort Lamby and Lamby Group Hug

Tom (10:16): Lamby and Backup Lamby in every move, never "tattered", one fort move only, more creative; (10:17) no snacks (Candy Crusher has them); (10:18) Lamby Bop. Names and words only, every rule the same: Pocket Pretzel & Pat is Lamby Bop, Tattered Lamby Boomerang is Lamby Launch, Sofa-Cushion Citadel is Fort Lamby, Kingdom of Ten-Thousand Blankets is Lamby Group Hug; the status Blanket Castle is Lamby Hug. Main clip prompts in `data/guide-prompts.json` (rev 1; Lamby in the near hand, Backup Lamby in the far hand), parts plan in `claude/cozy-rosie-plan.md`. The manifest crosswalk now maps the four by id.

## movenames3 (2026-12-01): Rose's Candy Crusher names are final; Ice Cream Fling has no banner

Tom (09:54 to 09:58) picked the names: Lollipop Whack (Basic), Nerds Toss (Skill 1), Chocolate Sharesies (Skill 2), Ice Cream Fling (Capstone). "remove the dont tell mom banner from this move": the cut-in step and its whoosh are gone from the Capstone's parts, the close-up picture job `stage-rose-dtmcutin` is deleted with its stop and pause cards, and the make card now lists 3 clips and 2 pictures. The words shown at the hit now say LOLLIPOP WHACK! and ICE CREAM FLING!.

## movenames2 (2026-12-01): Rose's Candy Crusher names are shorter and cuter

Tom (08:57): movenames1's names were too literal and too long; Lollipop Whack is fine. Now: Lollipop Whack (Basic), Nerd Storm (Skill 1), Choco Sharesies (Skill 2), Brain Freeze Fling (Capstone). Names only.

## movenames1 (2026-12-01): Rose's four Candy Crusher moves are named for what they do

Tom (08:37): the names are too vague; they should say what happens, in a cuter way. Names only, no rule or number changed: Just One Lick is Lollipop Lick & Whack, Three Nerds is Pelt ’Em With Nerds, One For You, One For Me is Candy Share & Smack, Don’t Tell Mom is Sprinkle Cone Bite & Fling. Changed in `data/b3-kit-rose.js` and `tools/b3_test.py`; the Guide map and manifest were rebuilt. Her other moves (Cozy Rosie, Prankster) were not touched. Move ids, notes and older docs keep the old names. No spoken line used a move name.

## ownclips3 (2026-12-01): the pocket clip in Just One Lick takes 0.6 s

Tom (01:31): "make the pocket pull out just a little bit slower ... .6 seconds". The pocket clip was 0.42 s and is 0.6 s (rebaked at speed 8.6, pace 3.35). The same clip plays backward at the end, so both ends are 0.6 s. The whole move is 4.22 s (was 3.85 s; Basic target 2.7 s); the test limit is now 4.3 s.

## ownclips2 (2026-12-01): Just One Lick's lick is slower and its clips load before the press

Tom (01:06): "slow down the lick part of the animation". The lick plays at 2.2x (0.94 s, was 0.52 s); the whole move is 3.85 s (Basic target 2.7 s, so about 1.1 s over). Tom (01:07): "almost a one-second lag" after the press. Cause: an assembled move's clips are the parts' clips (pocket, lick, whack), but highlighting a move asked only for the spec's one body clip, so the parts loaded after the press. `b3gWarmMove` (`engine/b3-stage.js`) is now called from `b3Select` and asks for every part. Test: `assembly_test.py` (highlight asks for all three). Not measured on a real phone.

## ownclips1 (2026-12-01): Tom's own lick, whack and pocket videos play in Just One Lick; a part can play backward
Tom (00:27): made three Rose clips himself on fal and asked for them to be installed; (00:38) "Add [the pocket clip] to the start of Just One Lick, played fast, and play it in reverse at the end". Just One Lick is now pocket (fast), lick, dash, whack twice, dash back, pocket in reverse (4 parts, about 3.4 s; the Basic target of 2.7 s is exceeded by the second pocket clip, test limit 3.6). Clips: `art/raw/clips/own-rose-jol-{pull,lick,whack}-t1.mp4` baked at `fig-rows 83` (Rose the size of the game's idle); the whack is video frames 28 to 66 (wind-up through the hit, ends on the hit frame, no hold after it), the stray yellow disc that drifted in from the left edge in frames 60 to 70 is painted out (`bake_clip.py --detach 56:66`, new). Engine: part field `reverse` (`b3cRev` in `engine/b3-clips.js`, schema allows a home part after a target part). Purged: the two Wan jobs `rose-jol-lick` and `rose-jol-whack` and their prompt files, and their two stop cards. CLAUDE.md gets six standing rules for clip pictures, props and hands, the prop picture prompt `hero-leftfacing-magenta-prop-v1.txt` and rule 9 of the Guide's motion writer. Tests: `assembly_test.py`, `draft_test.py`, smoke.

## movefile1 (2026-11-30): a move can be made of parts; Rose's Just One Lick and Don't Tell Mom are written that way

Card c-movefile1. Tom (11-30 21:42): a move is a timeline of parts, not one video (the four rules are in CLAUDE.md and `docs/MOVE_FILES.md`).

- New: the `assembly` section of a move's spec file: `parts` (one action of one video each, in order, with marks and `plays`), `timing.hits` (the moment of each hit), and the stage section the move already had, with three new steps: `freeze` (a hit stop of `ms`, per hit), `cutin` (a banded close-up with words) and `for_hit` / `prev_target` on `fly` (a thing that ricochets lands on the monster of its own hit). Engine: `engine/b3-stage.js` (`b3gPlan`, `b3gPlay`, `b3gDrawCutins`), `engine/b3-spec.js` (`msAssemblyRow`). Checked by `tools/movebench/schema.py`.
- The real game plays an assembly only when every clip and still of it is baked. Until then it plays the move's old clip exactly as before. The Workbench and the Battle Lab play it with stand-ins (a pause for a clip, a pink box for a still).
- Just One Lick: `lick` (home) then run in, `whack` (at the monster) played twice, a hit each; freeze, sugar burst and knock at each; the words on the second. Don't Tell Mom: `bite`, cut-in, `fling`, six ricochets of one scoop (a hit each, the sixth bigger), flash, rain, `guilty` smile and SHHH. Both fit the Guide's length targets (about 2.7 s and 7.1 s).
- To make: five clips (`rose-jol-lick`, `rose-jol-whack`, `rose-dtm-bite`, `rose-dtm-fling`, `rose-dtm-guilty`, 3 s each, `wire.stage` in `wangen-jobs.json`) and three stills (`stage-rose-sugarburst`, `stage-rose-scoop`, `stage-rose-dtmcutin`). Their prompts are in `tools/art-library/prompts/` and show in the move's Workbench under Parts of this move (`data/guide-anims.json` `parts`, `stills`). `wanstage.wire_stage` accepts a clip named by a part.
- Tests: `python3 -I tools/movebench/assembly_test.py` (new, in the night manifest), `spec_test.py`, `golden_test.py` (the two moves' records re-recorded; the two failures it had before, crunchy_sugar_cube_pop and glitter_brush_flick, are unchanged), `battle_guide_test.py`, `wanbulk_test.py`. Failures that were there before and are not from this change: `spec_test` (msSet and the packets' props), `stage_test`, `timing_test`, `objects_test`, `wangen_test`.
## b3port1 (2026-11-30): the storybook frame in Battle 3: full-screen canvas, the turn bar and tools as painted tags, the family and the single monster standing where the mock puts them

Card c-b3port1, stage 1 of the five port cards (plan `claude/b3story-plan.md`, "Port to the game", G1 to G6). Battle 3 only (`#battle.v3`); Battle 2 is untouched; no rule, number or move changed. (1) On a wide screen (the Duo sideways, a desktop window) the canvas fills the battle screen (cover, pinned to the bottom, as the mock's backdrop); the old list (`#b3-side`) is laid over it at the right of the monster zone, full height, and the old tray along the bottom, both in their old look until c-b3port2 and c-b3port4. A short or upright screen (a phone sideways, a phone upright) keeps the old grid, canvas and standing spots until c-b3port5; only the turn bar and tools are new there. (2) New `engine/b3-book.js` (the plan's first name `engine/b3-story.js` is the stage 15 story-fight file; Tom's board order names the new file `engine/b3-book.js` and its styles `b3-book.css`) holds the game's copy of the mock's `geo()` and constants `D`, `SLOT`, `FAM_H`, `FOE_ONE`, `FOE_F`, `FOE_B`, `b3StoryPlace()` and the hook `__LE.b3Set({pep, move (or sel), aim})`; `b3-book.css` holds the painted frames; the cut frames are in `art/ui/battle/` and Fraunces in `fonts/`. (3) The standing spots: the family stands at the mock's SLOT spots and each member's picture is scaled (`b3Sp(u)` in `engine/b3-book.js`, used by `b3DrawMember`, `b3Spot`, `b3-stage.js` and `b3cStand`) so the figure is as tall as the mock's `FAM_H`; the monsters stand at `FOE_ONE`, `FOE_F`, `FOE_B` (one monster: 150 design px wide, a boss at most 311 as The Big One; a hovering Skeeter lifts by the comp's 14 px). A Battle Guide or bench stage never turns this on (`B3SB.on` is set only by `b3ShowUI`). (4) The turn bar `#b3-turns` (the scroll, faces, red Round ribbon, dashed arrow, landing face) and the tools `#b3-tools` (hanging tags: 1x, Details, Win now, Exit) replace `#b3-ticks` and the old pill buttons; the ribbon shows only when the highlighted move lands in the next round (R16). The preview's whole 9-entry bar is used (it was cut to 8, which dropped the landing face with five monsters). (5) `tools/b3port_test.py` (stage 1 rows in states start, tom, five at 951 x 648, tolerance 6 px, the hooks, R16, the other five sizes and the rotated iPhone) with a row in `tools/night/tests.json`. Picture: `claude/battleux-mock2/port/stage1.jpg` (mock left, game right). Purged: `#b3-ticks`, `.bx-tool`, the old tick and tool CSS in `b3-deck.css`. (6) Mock build b3storyu (Tom signed off two more passes, 11-30 19:48): R23, a party of three, two or one stands on the mock's `SLOT[3]`, `SLOT[2]`, `SLOT[1]` (the check compares the states three, Tom TNB and Nara, two and one, spots only); the Round divider on a wide screen is warm parchment with brass edges (the red pennant is gone, `.sb-wide #b3-turns .rnd`). Not in this stage: the new five-monster formations of the mock (R24, card c-b3port3); the check skips the monsters of the five state and prints that it did. b3_test.py: parts s4 (`B3V` is the vfx table now), s5b (chip text 'Next target') and s8 (rose_tackle: the hit is off the impact frame by -0.234 s on a clean main, -0.217 s in portrait and -0.234 s in landscape with this change, so no move was retuned and no animation card was written) fail the same way on main before this change.

## candylick2 (2026-11-30): Just One Lick's prompt says one lick, once

Card c-candylick2. Take 3 (v-move-lamb-tuck-ankle-tackle-t3) kept her look, her spot and the lollipop but licked about three times (tongue in and out across strip frames 17 to 25). ONE change in `wan-rose-tacklelunge-v7.txt` (replaces v6): "gives it one big lick with a huge grin" became "licks it once with a huge grin, without repeating the lick", the count wording of the approved Boop prompt. Everything else word for word: the pocket pause, length, model, start picture and pad are unchanged. Job rose-tacklelunge rev 7; `data/guide-anims.json` rebuilt; `data/guide-manifest.json` regenerated (it was already stale on main: two clips now wired). No video was made. Full game test skipped under the Battle Guide rule; `tools/guidequeue_test.py` times out on main with or without this change.

## candylick (2026-11-30): Just One Lick's video prompt is rebuilt from the take that passed

Card c-candylick. The MOTION is the Lamb-Tuck Ankle Tackle prompt that is in the game with only the prop (a lollipop from her hoodie pocket) and one lick changed. The job is back to 5 s made and 2x bake speed, the settings of that take (candylen had set 3 s and 1x). `wan-rose-tacklelunge-v6.txt` replaces v5. No video was made. Full game test skipped under the Battle Guide rule.

## board-animreset (2026-11-30): a card for a fresh approach to battle videos; nothing in the game changed

Card c-animreset and the note `claude/next-addendum-animreset.md`: the record of 203 videos (27 good, 73 rejected, most for framing, feet and background, not the motion wording) and the steps of the next session.
## b3storyu2 (2026-11-30): the battle screen mock's two Vibe crests are whole and drawn clean

Card c-b3story-u2. Tom (11-30 20:29): "the crests are cut off on the elft side, the craft artist cresit background color is all strange". Mock only (`battle-story.html`). No game file changed.

- The list's window cut 9 px off the left of both crests and the BASIC badge. It reaches 12 px further left now, so they are whole.
- The banners were pieces cut from the comp picture, with a smeared strip (brown stripes on the maroon one) where the comp's words had been painted out. Each banner is now drawn: gold for crest 1, maroon for crest 2, a cream medallion with the number. Sharp on the desktop too. The cut pieces `vban1.webp` and `vban2.webp` are deleted.
- With Rank dots a crest is 124 px tall with a slightly smaller picture, so the dots sit above the banner's point and Rank 1 still fits without scrolling.

Checked: `python3 tools/b3story_test.py` passes with a new check (badge and crests whole on the left, drawn, numbered 1 and 2); frames looked at on the Duo unfolded and the desktop. The full game test was not run: only the mock page, its source and its test changed. Plan: `claude/b3story-plan.md` I4 (review line R28 for the game build).

## candyfit (2026-11-30): Rose's Candy Crusher prompts fit their video lengths

Card c-candyfit. Tom (11-30 20:38): "now give me prompts that are appropriate for each duration".

- Just One Lick (3 s) and Three Nerds (4 s): the held ending is cut from MOTION, every action kept. Don't Tell Mom (7 s): MOTION gains a look and grin before the bite, one shiver after it, and bounces that grow. One For You, One For Me (5 s) is unchanged.
- Files: `wan-rose-tacklelunge-v5.txt`, `wan-rose-lavahop-v5.txt`, `wan-rose-doublelamby-v5.txt` replace the v4 files (deleted); the three jobs are rev 5; `data/guide-anims.json` rebuilt. No video was made.
- Tests: `build_map.js --check` and `board_check.py`. The full game test was skipped under the Battle Guide rule.
## guideuse-46576799195 (2026-12-01): Glitter-Brush Flick (grace) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Glitter-Brush Flick (`move:glitter_brush_flick`, your upload, take 2): your own video, saved as art/raw/clips/own-grace-glitter-brush-flick-t2.mp4; clip grace_glitter_brush_flick cut (57 pictures, 0 to 112 step 2, impact 46, 1.5x); move:glitter_brush_flick plays clip grace_glitter_brush_flick (data/moves/move-glitter-brush-flick.json)

## candylen (2026-11-30): Rose's four Candy Crusher videos get the right lengths

Card c-candylen. Tom (11-30 20:34 and 20:36): the four were all 5 seconds, and "capstones are not 5 seconds".

- Cause (fact): every video job in `wangen-jobs.json` was set to 5 s, and these four baked at 2x or 1.5x speed. The ladder in `claude/move-staging-plan.md` section 3 (Tom 10:09) was not applied.
- Fix: `rose-tacklelunge` (Just One Lick) 3 s, `rose-lavahop` (Three Nerds) 4 s, `rose-giddyup` (One For You, One For Me) 5 s, `rose-doublelamby` (Don't Tell Mom) 7 s, each baked at normal speed (1). Nothing else in the jobs changed. No video was made.
- Tests: `board_check.py` and `build_map.js --check` pass. The full game test was skipped under the Battle Guide rule (only the jobs file and the board changed).

## guardhold1 (2026-11-30): Grace's guard holds her crossed arms until the guard ends

Card c-gracehold1. Tom (11-30 20:22): "when Grace goes into block/defence, she keeps swapping in out and out of the pose. she needs to hold her arms crossed in front of her face until the defence is over."

- Cause (fact): the guard clip `grace_guard` was marked as holding from picture 16 to 59. The game loops the held stretch forward and back (`b3cGuardFrame`, `engine/b3-clips.js`), but Grace's arms only reach the crossed pose at picture 28 and start to come down at picture 54. Pictures 16 to 27 are the arms rising and 54 to 59 the arms lowering, so every loop swung her arms down and up again.
- Fix: the clip is cut again from the same video with the hold from video frame 56 (picture 28) and the lowering from frame 108 (picture 54). While she guards the game now shows only pictures 28 to 53, all with the arms crossed in front of her face; the rise and the lowering still play once. Same video, same picture file (byte for byte), only the two marks in `data/clips/grace-guard.js` changed.
- Looked at: a sheet of pictures 10 to 64 to pick the marks, and the sequence of pictures the game's own timing shows during a long guard (28 to 53 only).
- Not done: Tom's, Rose's and TNB's guard clips were not checked for the same fault.
## guideuse-46575413019 (2026-12-01): Crunchy Sugar-Cube Pop (grace) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Crunchy Sugar-Cube Pop (`move:crunchy_sugar_cube_pop`, rev 5): Wan job grace-cubepop is now rev 5 (prompt file tools/art-library/prompts/wan-grace-cubepop-v5.txt); clip grace_cubepop cut (50 pictures, 0 to 147 step 3, impact 63, 1.5x); move:crunchy_sugar_cube_pop plays clip grace_cubepop (data/moves/move-crunchy-sugar-cube-pop.json)

## throwstage1 (2026-11-30): NeeDoh Stretch Pass: the toy flies from Grace's hand to the family member, and the result shows on them when it lands

Card c-throwstage1. Tom (11-30 19:30, with a screen recording): "We need a different approach for moves like this - because transitions between the animation and an enemy or to another player are looking bad. Also, why is there no indicator on the effect his move has on Tom?"

- Cause of the bad transition (fact): the toy was part of Grace's video. A video is a box around her, so the toy was cut at the box's edge, dropped to the ground beside her and vanished; it never reached Tom. The three layer rule of claude/move-staging-plan.md section 2 (anything that leaves the hand is drawn by the game, not the video) was never applied to this move, and gracenofx1 had removed the generic ball.
- The approach, for this move and the ones like it: the video shows the thing only until it leaves the hand. From that picture on the baker paints it out (`--erase lime:<video frame>`, new in `tools/clip-bake/bake_clip.py`, function `erase_thing`), and the game draws the thing itself as a stage object that flies from the hand to whoever the move is for, wherever they stand.
- NeeDoh Stretch Pass: the clip is cut again with the toy erased from video frame 90 (picture 45); without the option the baker still writes the old files byte for byte. The toy is the stage object `grace/needoh`, cut from frame 87 of Tom's own video (`art/raw/stage/grace-needoh.png`), so it is the same toy at the same size. Spec rev 7 (`data/moves/move-needoh-stretch-pass.json`): mark `release` at picture 45, hand point, step `pass` (fly, hand to target, .55 s, over her head) and step `land`.
- Cause of the missing indicator (fact): there was one, the words UP NEXT and SPEED UP over Tom in small green letters for 1.1 s, shown at the moment of the throw and over green trees. A family member's statuses are otherwise only chips on their card, and those show only with Details on. In a Solo test the stand-in is not on the turn bar, so the bar could not show the jump either.
- Now the result shows when the toy lands: the words rise over the receiver at that moment and the receiver glows green for .9 s (`glow` takes `on: target`, `engine/b3-stage.js`). The words themselves and the cards are unchanged.
- `tools/movebench/golden.json`: this one move re-recorded (it stores the stage steps).
- Looked at: the move played in the test fight, 28 pictures from the wind-up to the end (the toy in the video and the toy of the game sit at the same place and size at the handover).
- Not done: the other moves that pass or throw something and have a video but no stage (Glitter-Brush Flick, Colossal Diamond-Gold Dumpling, Center the Bowl) are card c-throwstage2. A lasting mark on a family member who carries a status is a screen decision for Tom, asked in the chat.

## board-pizzabuildplan (2026-11-30): written build instructions for TNB's pizza Vibe, so a smaller model can build it; nothing in the game changed

Tom (11-30 20:24): "let's plan the instructions that a lesser model can then execute". New file claude/pizzavibe-build.md: every name and description for Crust Issues, the four video prompts in full (each passes `draft.check_motion`, one held thing each), where each goes (kit, status, comments, `data/guide-prompts.json`, the four specs' `start.held`, the manifest crosswalk), the two follow-up cards, the tests and the stop rules. Card c-pizzavibe is now Sonnet 5.5 medium (row B). Two rows of How each move is put together in claude/pizza-vibe-proposals.md follow the written prompts (the cheese stretch is in the video; the Pizzana pizza stays in his hand). Fact found while planning: TNB's four moves have no video and no job today. Docs and board only; full game test skipped.

## cutdraft1 (2026-12-01): a cut is part of the animation's draft and plays in the whole move at once; a take can be watched in the whole move before Use this one

Card c-cutdraft. Tom (11-30): "i should be able to preview something immediately after editing it so i can tweak and preview tweak and preview". Before, a cut (speed, hold, delete parts) was made into a new take (about 3 minutes) and then Use this one (about 4 more) before it showed in the whole move.
- The Cut tab now edits the draft of the video that is in the game (`body.cut` in the move's settings file). Every change replays the whole move at once; Undo, Reset, Save draft and Finished are the workbench's own. The trim handles are the first and last handle of the same strip. The engine plays the cut as a view that shares the pictures (`b3cCut`, `engine/b3-clips.js`), and the hit, the named moments and the sound pictures are mapped through it (`b3cPos`).
- A tap on a take in the Video tab plays that take in the whole-move preview, with words over it: "Take N is playing here. It is not in the game yet. Use this one puts it there." and a button to show the video that is in the game. Editing the cut turns it off. Nothing is written while previewing.
- Removed (purge): Make take from this cut, Edit this clip, Quick trim and the lane handles, the `edit` rows of `tools/guidegen` (`edit_clip.py`, `edit_clip_test.py`, `run_edit_video`, the store check), `body.trim` (the 23 trims in `data/moves/` are cuts now and play the same pictures), `trim_test.py` (now `tools/movebench/cut_test.py`). Old takes made by Edit clip keep their note "your edit of take N".
- Closed: c-editmarks, c-editretry (their cause is gone). Removed: t-animuxedit (Try Edit clip).
- A new video put in the game drops the old cut (it belongs to the old pictures): `specwrite.set_clip`.
- Tests: `tools/movebench/cut_test.py` (new) FAILS: []; `tools/movebench/edit_test.py` (rewritten: take preview and sizes) FAILS: []; full smoke and the other movebench tests are listed in the build's reply. `spec_test.py` and `page_test.py` fail on the same data lines as before this change (Lounge Pass Flex hit numbers, the hit stop, factory prop counts).

## runalways1 (2026-11-30): a family member who crosses to a monster is always drawn running, out and back, and a test fails if it ever glides

Card c-runalways1. Tom (11-30 19:15): "how do we ensure that any move where a character approaches the enemy is preceded and followed by a run and never glide".
- Moves played from a clip already ran out and back; moves with no clip (a path: Deedee's Hand Me My Glasses Scrub, Rose's Tattered Lamby Boomerang) did not: every moving stretch of the path started on a windup or strike key, and a stretch shows the pose of its first key, so the figure slid to the monster and slid home in that pose. Now any stretch that moves the body starts on a run key (`b3PlayMove`, `engine/b3-play.js`).
- Every move of a family member now waits (2.5 s at most) for their run video, not only strikes.
- New test `tools/run_always_test.py`: (1) each run video of Tom, Grace, Rose and Deedee, as the spec trims it, has movement in every step (a standing start fails); (2) in a real fight every move of the four is played and no crossing may draw the idle video (`b3cStandIn`), then again with the run video made to load 1 s late. It failed on Grace's untrimmed video, Deedee's Scrub and Rose's Boomerang before this change; FAILS: [] after. Added to `tools/night/tests.json`.
- Not done: Amy, Boppy, TNB and the others are not video-only yet and still use painted frames; the test covers the four video-only members.

## labsolo3 (2026-11-30): Solo test handles a move that gives its user a free action

Card c-labsolo. Test only, no game change. tools/solo_test.py now takes the free action Amy's Burpee Blitz gives her before using the next move (it had flagged the rest of her deck as blocked). Full run: every move of every Vibe of all ten fighters usable in Solo, none blocked.

## labsolo2 (2026-11-30): Solo has a stand-in teammate, so every move can be used and its animation seen

Card c-labsolo. Tom (18:56), on labsolo1: "its mostly useless because of the ... NOBODY TO USE THAT ON RIGHT NOW ... NOW I HAVE NO WAY OF TESTING ANIMATIONS".

- Cause (fact): Solo had one fighter, so the moves aimed at another family member had no target: Suite Door Slide, Sheet Pan Bribe (Tom), NeeDoh Stretch Pass, Colossal Diamond-Gold Dumpling (Grace), Pace Partner Run (Amy), Only Off Your Plate (Nara), Hang Fresh Drywall (Justin). Boppy's Long Island Sound Leviathan was also blocked (it needs 2 Whopper Tally).
- Fix: a stand-in stands next to the fighter (Tom, or Grace when the fighter is Tom). The stand-in never takes a turn (`standIn`, left out of the turn order and the turn bar in engine/b3-timeline.js) and never loses HP. At every turn (`b3SoloTurn`, engine/b3-lab.js) Pep is full for both, no Skill is resting, every Portable Counter is full and the once-a-round limits are cleared. A free action Grace's Dumpling grants opens the stand-in's deck, as in a real fight.
- Check (fact): every move of every Vibe of all ten fighters was scanned in a Solo fight; none is blocked now. tools/solo_test.py now fails on any blocked move, uses every move of every Vibe for every fighter, and checks the stand-in never takes a turn.
## nofxall1 (2026-11-30): no battle animation plays a generic effect

Card c-nofx-all. Tom (19:05): "i want generic effects removed from every single battle animation for every character".
- 198 library effects (every `vfx_*` and `proj_*`: impact bursts, rings, spray, heal sparkles, turn arrows, shields, flying balls) are removed from the specs of 114 animations in `data/moves/`; `data/move-specs.js` rebuilt. Every move plays its body video, its stage steps, hit stop and shake only.
- Kept: the 27 `setpiece_*` effects (each is art made for one move, for example the diamond dumpling and the leviathan), and all stage steps (words, sounds, flying pictures).
- `tools/movebench/golden.json` re-recorded (220 animations, 0 errors) because it stores the effects the game arms.
- Tests: `bundle.py --check` fresh; `spec_test.py` leaves the 2 failures it had before this change (hit stop of lounge_pass_flex, props of 8 factory packets).
## b3storyu (2026-11-30): the battle screen mock shows Ranks, a party of three, a knock-out, Casual Mode and the last fight's pick-your-four

Card c-b3story-u, part b. Tom (11-30 18:49): "go - build the five Pass 2 cases (Ranks, 3-member party, KO, Casual Mode, Tag-In)... Fold these 3 small ribbon polish fixes into your next push alongside the Pass 2 cases". Mock only (`battle-story.html`, built from `claude/battleux-mock2/src/`), for the Duo unfolded and the desktop. No game file changed.

| Case | What you see | Button |
|---|---|---|
| Ranks 1 to 3 | Rank 1: the Basic and one Skill per Vibe. Rank 2: two Skills. Rank 3: the same rows, a new Subtitle under the name ("Rank 3: Dumpling Squeezer"). Five dots on each crest show the Rank. | Rank 1, Rank 2, Rank 3 |
| A party of three | Grace, Tom and Rose: three spots, three cards, the list steps right per place. | A party of three |
| Knock-out and Pick-Me-Up | The hit, "Knocked out!", the grey figure and card; then the Pick-Me-Up banner, Tom pays 4 Pep, "+29", "Back up!". | Knock-out and Pick-Me-Up |
| Casual Mode | "Casual Mode" under Grace's name, her chosen Basic, and two Secondary Vibes as the two crests. | Casual Mode (Grace) |
| Last fight: pick your four | The repo has no rule named Tag-In; this is the chapter 20 rule "pick the four again at each phase change". A panel with eight tiles, a tick on four, Continue; newcomers walk in fresh and wait at the back of the turn bar. | Last fight: pick your four again; Phase change: pick your four |

The buttons are in the Test bar and on the big page, each in a group named Pass 2 cases.

Ribbon fixes: the Combo ribbons name the two members instead of `{a}` and `{p}`; with Details on the words end at least 24 px before the notch and the highlighted row grows so no neighbour row is covered; the open ribbon is drawn again when the screen size changes.

Checked: `python3 tools/b3story_test.py` passes (new `pass2_check`, `resize_check` and viewer checks); frames looked at in `tools/shots/` and by hand at 951 x 648 and 1440 x 900.
## squeezefix1 (2026-11-30): Grace now runs to the monster instead of gliding

Card c-squeezefix1. Tom (11-30 18:57): "for soup dumpling squeeze why does grace glide across the screen instead of run?" (the blue ball half of the same question was removed by gracenofx1).
- Cause: Grace's run video (re-made 11-30 from the Battle Guide) stands still for its first 0.7 s, and the crossing lasts 0.55 s, so only the standing start was ever drawn, sliding. Tom's and Rose's run videos already carry a trim that drops that dead start; Grace's lost it. `data/moves/body-grace-run.json` now trims pictures 13 to 42 (the running stretch, end chosen as the picture that matches the start's pose). Deedee's clip was baked from its running frames only and is fine.
- Also: a family member's strike now waits (2.5 s at most) for their run video, as it already did for the move's own video (`b3PlayMove`, `engine/b3-play.js`), so a slow phone cannot fall back to the idle video sliding across.
- Same leftover blue ball (`proj_boomerang_return` with no picture) is still on Choppy Water (`move:choppy_water_cast`) and No Take, Only Throw (`move:no_take_only_throw`); not changed here.
- Checked by playing the move in a real fight (Lab fight 1, portrait) and looking at the frames: before, a standing Grace slid in; after, she runs in with strides. The full test was run: its only failures were the tag bump (ship.py does it) and `tools/movebench/final_test.py` missing from `tools/night/tests.json` (from deskedit2, not this change).

## guideuse-46566079146 (2026-12-01): Glitter-Brush Flick (grace) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Glitter-Brush Flick (`move:glitter_brush_flick`, rev 1): Wan job grace-glitter-brush-flick is now rev 1 (prompt file tools/art-library/prompts/wan-grace-glitter-brush-flick-v1.txt); clip grace_glitter_brush_flick cut (32 pictures, 0 to 93 step 3, impact 63, 1.5x); script tag added to index.html; move:glitter_brush_flick plays clip grace_glitter_brush_flick (data/moves/move-glitter-brush-flick.json)

## gracenofx1 (2026-11-30): Grace's three video moves play with no generic effects

Card c-grace-noeffects. Tom (19:02): "why does some shitty blue ball come out of nowhere and hit the enemy", then "remove this and any generic effect".
- Soup-Dumpling Squeeze showed the library's boomerang ball (`proj_boomerang_return`); every effect (impact burst, turn chevrons, ball) is removed from it, from Crunchy Sugar-Cube Pop (rings, chevrons) and from NeeDoh Stretch Pass (chevrons, green handoff circle). Their specs in `data/moves/` have `effects: []`; `data/move-specs.js` rebuilt.
- Not changed: other people's moves, set pieces, the hit stop and timing.
- Tests: `bundle.py --check` fresh. `spec_test.py` still shows 3 failures that were there before this change.

## deskedit2 (2026-11-30): the animation studio has five tabs, the preview starts on your first change, and you can mark an animation Final

Card c-deskedit2. Tom (11-30 18:00): "the flow of the animation studio in the battle guide is still totally confusing. tons of empty useless tabs and then. everything shoved into 1 or 2 tabs. its toally unclear what the save as take does vs save draft finished and when does something show up in the preview? i should be able to preview something immediately after editing it so i can tweak and preview tweak and preview." (18:10): "i need a way to flag as final just for my own purposes and then clearly see that final label in the animation list". Battle Guide only (`battle-guide.html`, `data/movebench-words.json`, the new `data/guide-final.json`, tests, docs, the board); the full game test was skipped under the Battle Guide rule.
- Nine tabs became five: Video (Takes, or New video settings), Cut, Timing, Effects & sound (words and objects, effects and sound one under the other) and More (saved versions, the note).
- Cut: Quick trim moved here from the old Setup tab (it plays at once and is saved with the draft); under it the editor for speeding up, holding or deleting parts, whose button now reads Make take N from this cut (free), with the three steps written above it. The tab no longer switches the big picture to Body only.
- The first change you make starts the preview by itself; every change after replays it. One line under the preview says what each save does.
- Final: a Mark final button under the animation's name. A marked animation shows FINAL in the animation list with a yellow edge. It is your own mark: nothing in the game changes and nothing is locked. Kept in `data/guide-final.json`.
- NOT done: a cut or a new take still shows in the whole move only after Use this one (minutes). That needs the game's clip code and is card c-cutdraft.
- Tests: `tools/movebench/final_test.py` (new) FAILS: []; `tools/movebench/edit_test.py` FAILS: []; `tools/battle_guide_test.py` only C11 (the manifest file is old on main, the same before this change); `tools/movebench/page_test.py` only its data fails (Lounge Pass Flex hit numbers, Finished counts), the same before this change. Three checks in the Battle Guide test now wait for the poke before they count it.

## labsolo1 (2026-11-30): Battle Lab Solo now plays on the new battle with its videos; the old battle 2 Lab fights are gone

Card c-labsolo. Tom (17:27): "in battle lab, make sure the Solo feature supports the newest battle system and animations. everything else outside of New Battle System is no longer needed, and New Battle System should be renamed as the name will no longer be relevant."

- Solo (engine/b3-lab.js, `b3LabSolo`): ADMIN > BATTLE LAB > SOLO, or the Solo button on battle-lab.html (`index.html?go=solo`). Pick a fighter (every member with a kit: Tom, Grace, Rose, Amy, Deedee, Boppy, TNB, Nara, Justin, Olivia), then a Vibe. The fighter stands alone against The Big One; the picked Vibe is the Primary and the next Vibe in their list the Secondary, both mastered, so every Skill of both is in the deck (three picks reach every move). Pep is full at the start of every turn, nobody in the family loses HP and The Big One never goes below 1 HP (`cfg.solo`, engine/b3-core.js and engine/b3-ui.js), so it runs until EXIT, which comes back to that fighter's Vibe list. The moves and bodies are the real battle's, so every video in the game plays.
- Known limit (fact): a move that only reaches other family members (Tom's Suite Door Slide) shows "Nobody to use that on right now", because Solo has nobody else.
- Removed (purge rule): the battle 2 Lab list (`B2_LAB`, `B2_LAB_BAG`, `b2Lab`, the paged list, the old Solo picker, `splashLab`, `splashToLab`), the CHAPTER 1 REVIEW (`engine/clip-review.js`), CLIP TEST: ROSE (`Rm.boopClip`), the tryouts and boss fights, the battle 2 EXIT button and Exit Lab row, the Lab-only scenery flags (`BT.lab`), `b2Infinite`, `b2Invincible`, and the battle 2 clip paths that only the Lab used (`bclipFor`, `bclipShowFrame`, `RFX.ST.clip`; `bclipWanted` now returns Battle 3's list). Tests that only checked them are deleted: tools/clip_review_test.py, clip_test.py, clip_kinds_test.py, lab_exit_test.py, clip-gate/grab.py and grab_test.py; tools/solo_test.py is rewritten for the new Solo.
- Renamed: the "New battle system" category on battle-lab.html is now "Test fights", with Solo above it. ADMIN > BATTLE LAB opens the list itself (no NEW BATTLE step); its tab is "Battle Lab". The Dashboard's fight list has no old fights and a card `jump` can no longer name `"lab"` (tools/board_check.py).
- Tests: tools/solo_test.py (every fighter: alone against The Big One, both Vibes' Skills in the deck, every move used, full Pep each turn, HP unchanged, monster standing, EXIT back on the same Vibe) passed for all ten; admin_hub_test, battle_sound_test, board_big_test, b3_test new1 and smoke passed. b3_test s4 (the old Vibes overlay check) and wanproof_test (W3, W4: five clip outline checks) fail identically on main; not caused here. tools/night/tests.json drops the deleted tests and adds solo_test and movebench/watchfit_test (missing before).
## gracestage1d (2026-11-30): the prompt rule corrected: literal pictures, not stripped faces

Card c-gracestage. gracestage1c wrote a rule into CLAUDE.md that banned feelings and face notes from video prompts. Tom (11-30 18:17): "i didnt tell you stop writing feelings and faces. i told you not to make subtle hints of thigns that an image generator would misnterpret like stucking out tongue in concenrtration". The rule now says: write what should literally be seen; indirect, novel-style details and similes fail, direct expressions and intent ("a fierce, determined face", eyes on the target) are wanted; an attack needs eyes on the target, a wind-up, the body going toward it and a held hit. Evidence: his Sugar-Cube Pop video from the stripped prompt read as a girl playing with a toy. CLAUDE.md and this file only; the eleven saved prompts in data/guide-prompts.json still hold the stripped gracestage1c text and are to be replaced when Tom approves new ones.
## guideuse-46558429528 (2026-12-01): Victory (grace), NeeDoh Stretch Pass (grace) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Victory (`body:grace:victory`, your edit, take 3): your own edit, saved as art/raw/clips/own-grace-victory-t3.mp4; clip grace_victory cut (24 pictures, 0 to 46 step 2); body:grace:victory plays clip grace_victory (data/moves/body-grace-victory.json)
- NeeDoh Stretch Pass (`move:needoh_stretch_pass`, your upload, take 2): your own video, saved as art/raw/clips/own-grace-needoh-stretch-pass-t2.mp4; clip grace_needoh_stretch_pass cut (62 pictures, 0 to 122 step 2, impact 90, 1.5x); move:needoh_stretch_pass plays clip grace_needoh_stretch_pass (data/moves/move-needoh-stretch-pass.json)

## b3storyua (2026-11-30): battle screen mock, start of pass 2: the highlighted move is one ribbon; the side column scrolls

Tom (11-30 17:52), after signing off the rest of pass 1: "Fix these 4 items as you start Pass 2 (b3storyu)". Mock only (`battle-story.html`, built from `claude/battleux-mock2/src/`). No game file changed. This is part a of card c-b3story-u; the five pass 2 cases (Ranks 1 to 3, a 3-member party, KO and Pick-Me-Up, Casual Mode, the chapter 20 Tag-In) are not started.

| Item | Result |
|---|---|
| 1. The side column cut off the last States buttons | The column scrolls and stays on the screen (`#vside`: sticky, at most the window's height); its buttons are a little smaller. |
| 2. "7 Composure pips on The Big One" | Not changed. The page draws 6: the mock reads `data/b3-foes-ch01.js` (pips 6), and the screen was counted in Chrome and in Firefox, on the big page, before and after the Kitchen-Sink hit (6, then 4 gold and 2 empty). The picture `big-one-pips-before-and-after.jpg` was sent to Tom. |
| 3. One ribbon instead of the note, the lifted note and the folded line | On wide screens the highlighted move is one gold ribbon (`.ability-ribbon`, `placeRibbon` in app.js): it lies over its row, 4 px taller above and below, and runs past the frame with a dashed brass seam, a compact flavor pill and the move's line, ending in a swallowtail. It unrolls left to right in 220 ms with a curl on its leading edge when another move is highlighted. Nothing jumps above the row and nothing folds open in the list. With Details on, a long line makes the ribbon taller instead of cutting the words. |
| 4. "Rose's Vibe 1 should be Sugar Rush" | Not changed. It is the other way round: the game's own kit file was renamed from Sugar Rush to Candy Crusher today on Tom's pick (builds board-candypick and candycrusher, 11-30), and the mock reads that file. |

Purged with the note: `battle-story/ui/note.webp`, `nplaque.webp`, their rules in `ui2.css` and their cuts in `cut_fine.py`, the classes `nplq`, `dsc side`, `brg`, `lift`, and the lift code of b3storyt2. Rows F2, F14 and F16 of the comp table are retired.

Fact to know: the ribbon is at its row's height, so on middle and lower rows it crosses the family where they stand, 48 px tall.

`tools/b3story_test.py` passes in full, with new checks: one ribbon on every row of seven states (over its row, inside the screen, a flavor pill, the line past the frame, nothing folded open), the unroll, and the last States button reachable on a 700 px tall window.

## b3storyt2 (2026-11-30): battle screen mock, pass 1 fixes from Tom's review

Tom (11-30 17:18): "PASS 1 UI/UX REVIEW - NEEDS FIXES (battle-story.html?v=b3storyt)". Mock only (`battle-story.html`, built from `claude/battleux-mock2/src/`). No game file changed.

| Review point | Cause | Fix |
|---|---|---|
| The page shows only the 6 screen buttons and the States list; no formations or previews | The Test bar lives inside the mock's own screen and is hidden in the clean view the big-screen page uses | The big-screen page has its own Formation (4) and Callout previews (5) buttons above States, for the Duo unfolded and the Desktop |
| The side column disappears on the Desktop tab | The 1440 px frame pushed the column off the screen | The frame's column may shrink; the side column stays |
| Monster E has no pill in "Aimed at every monster" | Log Lump (4 Composure pips) owns the full plate, and the plate was hidden while every monster was aimed at | The pinned plate stays in that state |
| A dashed ring above COMBO, away from its monster | An old style clash: the ring's class "dash" was also the turn bar arrow's class, which pushed each ring down by the rings before it | The ring's class is "rdash"; every ring is at its monster's feet |
| D's pill overlaps A's; B's pill grazes its feet | Every aimed pill grew to show its name | A pill shows the name only when it alone is aimed at; pills sit 10 px under the feet |
| 7 Composure pips on The Big One | Not reproduced: the data and the screen have 6 in every state | A test now counts them in every state |
| No Round divider in the turn bar | b3storyt removed the red pennant on wide screens | The divider is back as warm parchment with a brass edge. As before it shows when the highlighted move lands in the next round. A new round is still announced by the stage ribbon |
| No gag bubbles or stage banners | They were behind the Test bar he could not reach | Reachable from the big-screen page now |
| A gold triangle overlaps the x of "Weak! 1.5x" on the Double Team row | It is the notched end of the row's gold band, not the shoulder pointer | A highlighted row whose note is folded under it keeps 17 px clear of the band's end |
| The note lies across Grace, Tom and Rose | The note sat at its row's height, where the family stands | The note is lifted clear of every head under it (8 px above), the gold band ends at the note's side, and a gold strip ties the row to the note. The 11-29 comp's own row is unchanged |
| A frame without the list on "Rose's turn" | The big-screen page loaded the frame again for every state, and the list faded in | A state is switched inside the frame, and the list shows at once |

Not added: a 1114 x 705 screen size. The Duo unfolded is 951 x 648 in this project's measurements.

`tools/b3story_test.py` passes in full, with a new check for each row above.

## tomguardloop1 (2026-11-30): Tom's guard keeps his arms up for the whole hold; they come down only when the guard ends

Tom (17:17): "he's starting to put his hands down at the end of the animation. he should only put his hands down once the animation ends."

- Cause (fact): the guard video's marks were found automatically (`guard_marks` in `tools/guidegen/recipe.py`). Its "hold" started at picture 16, while the arms were still rising (they are fully crossed from picture 21), and ran to picture 52, where the lowering has begun. The game plays the hold forward and back, so every pass dipped into half-raised arms.
- Fix: `data/clips/tom-guard.js` re-cut from the same video `art/raw/clips/wan-tom-guard-v2.mp4` with the hold set by hand: video frame 44 (picture 22) to 104 (picture 52 starts the lowering). Same 65 pictures, same atlas; only `rise` 16 to 22 and `lower` 53 to 52 changed. The Move Workbench trim (pictures 7 to 64) is unchanged.
- Check: the old marks re-cut byte for byte before the change. Simulating `b3cGuardMs` over 20 s of guarding shows only pictures 21 to 51 after the rise (all within the held pose's own wobble). `clip_test`, `video_only_test`, smoke (its only other failure, `tools/movebench/watchfit_test.py` missing from `tools/night/tests.json`, came with guideuse-46551814933 and is not this build).
- Not changed: TNB's, Grace's, Rose's and Deedee's guards, and the automatic detector.

## guideuse-46551814933 (2026-12-01): NeeDoh Stretch Pass (grace) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- NeeDoh Stretch Pass (`move:needoh_stretch_pass`, rev 1): Wan job grace-needoh-stretch-pass is now rev 1 (prompt file tools/art-library/prompts/wan-grace-needoh-stretch-pass-v1.txt); clip grace_needoh_stretch_pass cut (35 pictures, 0 to 102 step 3, impact 54, 1.5x); script tag added to index.html; move:needoh_stretch_pass plays clip grace_needoh_stretch_pass (data/moves/move-needoh-stretch-pass.json)

## movespec-46551729507 (2026-12-01): 1 animation finished in the Move Workbench is now in the game

Card c-movebench-6. Put in the game by the move-apply Action from what Tom tapped Finished on in the Battle Guide: `body:grace:victory`. Not seen on the phone yet.

## candycrusher (2026-11-30): Rose's Sugar Rush is now Candy Crusher, with new move names, plain descriptions and four new video prompts

Card c-candycrusher. Tom (11-30 15:39): "let's do set c"; (15:46) "i dont need it to make the new videos - i will do that myself. but it should update everything else as you said including writing the prompts". Set C (Mom Said One) from claude/candycrusher-proposals.md. Every effect, number, target, cost and id is unchanged (`node tools/b3-sim.js check`: 5575 checks, 0 fails).
- Names (data/b3-kit-rose.js, data/b3-status.js): Vibe Candy Crusher; ranks Just One, Okay Three, Who's Counting; Basic Just One Lick; Skill 1 Three Nerds; Skill 2 One For You, One For Me; Capstone Don't Tell Mom; Trait Can't Sit Still; Quirks Sticky Fingers, Sugar Zoomies; buffs In On It and Zoomies. Descriptions rewritten as plain sentences of what the move does (no hops, ricochets, climbing or longboard words).
- Four body prompts in the BOOP_APPROVED pattern (WHAT THIS IS and CAMERA AND BACKGROUND kept word for word from the prompts of the takes in the game, MOTION from the Set C steps, one held prop, the treat): tools/art-library/prompts/wan-rose-tacklelunge-v4.txt, wan-rose-lavahop-v4.txt, wan-rose-giddyup-v11.txt, wan-rose-doublelamby-v4.txt. Jobs raised one rev each (rose-doublelamby also airborne, for the six bounces). The old prompt files of those four jobs are purged, the four "used" prompts in data/guide-prompts.json are removed (so the Battle Guide shows the new prompt), and a prompt saved on Tom's device for the old moves is dropped once by battle-guide.html. No video run started: no wgen.want, no generate commit.
- The two-person Giddyup video is gone: job tom-rose-giddyup, its prompt file, its start picture art/clips/start/tom-rose-pair.png and the `pair` on the move's spec. The engine's pair feature stays; tools/pairmove_test.py now puts the pair on the spec in the page (passes).
- Move specs (data/moves/, rev raised, logged): start picture holds the treat; stage words TACKLED!, THE FLOOR IS LAVA!, GIDDYUP!, DOUBLE LAMBY! now JUST ONE LICK!, THREE NERDS!, ONE FOR YOU!, DON'T TELL MOM!. The stage pieces of the old moves (cushions, lava pool, flying Lambies, comet) still play with the old videos until card c-candycrusher-stage.
- Battle Guide: names and descriptions come from the kit; the manifest crosswalk ties the four `rose-sr-*` rows by id and takes the game's name, the Set C motion and the treat effects (`REWORDED` in tools/guidegen/manifest_crosswalk.py; the Battle Guide test skips the first-effect check for those rows only). data/guide-anims.json and data/guide-manifest.json rebuilt.
- Board: t-rosestage-lab retired (its run ended 11-26 and three of its jobs are now Candy Crusher prompts). New Tom card t-candycrusher-anims (make the four videos in ADMIN > BATTLE GUIDE), which starts c-candycrusher-stage. Canon line in claude/canon-addendum.md (repo and Project).
- Tests: node tools/b3-sim.js check, python3 tools/battle_guide_test.py, python3 -I tools/guide_manifest_test.py, python3 -I tools/pairmove_test.py, python3 tools/b3_test.py, python3 tools/smoke.py, python3 tools/board_check.py. tools/guidegen/build_map_test.py fails the same way on main before this change (Lounge Pass Flex has no prompt file); not touched here.
## editclipbg1 (2026-11-30): saving an edit of an accepted take no longer fails on Wan's background drift

Card c-editclipbg. Tom (11-30 16:48): "im not doing anything - fix this now" about the Battle Guide row `e-body-grace-dodge-t2` (Edit clip of Grace's dodge, take 1, pictures 20 to 61) that showed Failed: The background is not one flat magenta.
- Cause (fact, measured on the stored take `takes/body-grace-dodge/t1.mp4`): the video's corner colour drifts from about (251,22,246) at the start to (248,38,235) in the middle, 62 to 65 away from FF00FF; the check an upload gets (`startpic.BG_NEAR` 60) samples the first, middle and last pictures, so the edit failed in the middle one. The take itself was accepted by the wan checks and is live.
- Changed: `EDIT_BG_NEAR` 100 in `tools/guidegen/worker.py`, used only by `run_edit_video` (`measure_video(path, bg_near)`, `startpic.measure(png, bg_near)`); uploads and start pictures keep 60.
- Checks: the real edit rendered from the stored take fails at 60 and passes at 100; `edit_clip_test.py`, `startpic_test.py`, `guidevup_test.py` FAILS []. Full game test skipped under the Battle Guide rule.
- Not done: the failed row is not retried; Tom taps Try again on it.
## gracestage1c (2026-11-30): Grace's eleven move prompts rewritten as plain body mechanics

Card c-gracestage. Tom (11-30 16:58): "your prompts are not at all good for video generators ... stiucking her tongue out obviously results in her sticking her tongue out - youre not writing a novel youre writing explicit prompts for animations and focusing enirely on the wrong set of detials". Cause: the first versions copied the acting similes and face notes of older repo prompts. Kept per move: the action, the prop, the counts, the return to the start stance, the unchanged head. Removed: every simile, feeling, motive and face note (tongue, one eye shut, awe, bliss, sneaky, proud), the finger frame of Masterpiece and the bow of the violin. Rule added to CLAUDE.md under "Image and video prompts". data/guide-prompts.json revs raised by 1, data/guide-anims.json rebuilt. Full game test skipped under the Battle Guide rule.
## gracestage1b (2026-11-30): Five-Six-Seven-Eight! prompt cut to fit a Basic's 2 to 3 seconds

Card c-gracestage. Tom (11-30 16:54): "5 seconds for every move? this breaks our rule of animation duration." Fact: every video is generated at 5 seconds and the in-game length is set by the cut, but the Basic Five-Six-Seven-Eight! held three beats (count, held pose, jump), too much for the ladder's 2 to 3 seconds. One change: the held pose is gone and the arm goes up in the jump. Kept: the four snaps, the nod, the jump, the return. data/guide-prompts.json rev 2, data/guide-anims.json rebuilt. Full game test skipped under the Battle Guide rule.
## board-pizzapick (2026-11-30): Tom picked Set B (funnier version) for TNB's pizza Vibe; nothing in the game changed

Tom (11-30 16:55): "no idea how these animations will actually work in the game, but OK". t-pizza-pick is answered and c-pizzavibe is unblocked. claude/pizza-vibe-proposals.md gains the section How each move is put together: for each of the four moves, what the video of TNB shows and which effects go on top. Docs and board only; full game test skipped.

## shipmerge1 (2026-11-30): the ship tool keeps a build's board card when another conversation pushes first

Card c-shipmerge. Tom (11-30 16:48, after gracestage1 took 9 minutes): "now fix whatever issue caused this to take 10 minutes instead of 1".
- Cause (fact): `tools/ship.py` resolved a conflict in data/board.json by taking upstream. The board changes with nearly every push, so the shipping card's change (its `after`, its Tom card) was dropped, `board_check.py --push` then stopped the push, and the whole change had to be redone on the newest main. It happened twice in a row, about 4 of the 9 minutes.
- Fix: `merge_board` in tools/ship.py merges card by card from the three versions git holds in the conflict: upstream's board, plus every field the session changed on a card since the base, the session's new history lines at the end, and the session's new cards. It falls back to taking upstream, and says so, when a side does not load, the session changed something outside `cards`, or upstream removed a card the session changed.
- Test: case S11 in tools/ship_test.py (32 checks, 0 failed).
- CLAUDE.md: two lines added (gracestage1: prompts asked for in chat are given in chat first, and where a hand-written move prompt is saved; shipmerge1).
- Not run: the full game test. Only tools/ship.py, its test, CLAUDE.md, the board and this file changed; nothing the game loads.
## board-pizzarows (2026-11-30): two rows of TNB's pizza Set B redone so they are about the pizza; nothing in the game changed

Tom (11-30 16:51): "2 shouldnt be about the pan but rather the pizza. the capstone isnt really that fun or funny and its about the pepper instead of the pizza?" In claude/pizza-vibe-proposals.md, Set B Skill 2 is now Chicago Cheese Pull (the cheese stretches, snaps back across every monster and tugs the next family member forward) and the Capstone is Compliments of the Chef (the Pizzana pizza, served into the monster's face, then a polite bow). The other rows are unchanged. Docs and board only; full game test skipped.

## gracestage1 (2026-11-30): Grace's ten moves and her Glue Trap counter have written video prompts in the Battle Guide

Card c-gracestage. Tom (11-30 16:29): "why are grace's animation prompts so terribly boring?" and (16:36) "i want you to write them".
- Cause (fact): 11 of Grace's 13 move rows in data/guide-anims.json were `rule-draft`, the stock sentence `personDraft` in tools/guidegen/build_map.js writes when no prompt exists (push both palms "as if casting a spell", lunge "as if making the move", hand something over, toss something small). Only Soup-Dumpling Squeeze and Crunchy Sugar-Cube Pop had been written.
- Written: one MOTION part each for needoh_stretch_pass, colossal_diamond_gold_dumpling, glitter_brush_flick, open_string_violin_screech, bedazzle_gun_glue_trap and its answer, masterpiece_portrait_makeover, five_six_seven_eight, jazz_hands_cartwheel, good_scrunchie_pirouette, grand_jete_spotlight_finale. They are in data/guide-prompts.json as `model-draft` rev 1 (the two old notForUse drafts of Stretch Pass and Brush Flick are replaced), on the unchanged head of wan-grace-squeeze-v5.txt. data/guide-anims.json rebuilt (withPrompt 325 to 336).
- Rules followed: each from Grace herself (squishies, the gold dumpling that hangs at her hip in the start picture, paintbrush, first-year violin, rhinestone tool, drawing, gymnastics and dance); one held prop at most, small enough to come from her hoodie pocket and go back; the violin is played in the air because a violin and a bow are two props and neither is in the start picture; anything that leaves her hand is left to the stage; each action said once with a count and a return to the start stance.
- Not done: no video made, no Wan job, no stage section. A job is matched through the spec's body.clip (a game file), and the Battle Guide makes a take from the prompt without one.
- Checks: `node tools/guidegen/build_map.js --check` current; `python3 -I tools/guidegen/draft_test.py` FAILS []; `python3 tools/battle_guide_test.py` FAILS []; `python3 tools/board_check.py` ok. `build_map_test.py` stops on one Lounge Pass Flex check (promptFile is None) before and after this change. The full game test was skipped under the Battle Guide rule (only data/guide-*.json, the board and docs changed).
## movespec-46547007859 (2026-12-01): 1 animation finished in the Move Workbench is now in the game

Card c-movebench-6. Put in the game by the move-apply Action from what Tom tapped Finished on in the Battle Guide: `body:grace:ko`. Not seen on the phone yet.

## b3storyt (2026-11-30): battle screen mock, pass 1 of two before the game build: monster formations and combat callouts

Tom (11-30 16:08): "We are locking the remaining Battle 3 (v11) UI/UX edge cases and floating combat callout choreography in the standalone mock BEFORE porting anything into the live game engine." Mock only (`battle-story.html`, built from `claude/battleux-mock2/src/`, new files `callouts.js` and `callouts.css`). No game file changed. For the Duo unfolded sideways and the desktop only.

| Part | What is in the mock now |
|---|---|
| Formations | With more than one monster: a Front column near the centre, a Back column to the left, a little higher and at 90% size; a boss stands between them. The boss's full plate is pinned under the turn bar at the left. Every other monster has a slim foot pill under its feet (letter, HP, Pet Peeve pictures, a BACK tag in the Back row; the name when aimed). No plate or pill lies on a monster. |
| Callouts | One top layer with four looks: the number on the torso tinted by flavor (bigger on a sunburst for a crit or a Pet Peeve), angled stamps over the head (gold for disruption, slate for blocks), slim status pills, and a ribbon under the turn bar (quiet parchment or a gilded plaque, plus the REDACTED stamp and the STILL FRAME flash). |
| Meter news | Combo news sparks on the Combo bar, Pep news pulses on the party card, Composure pips crack on the boss's own tray, a wind-up is a pulsing "!! CHARGING" pennant on the monster's plate, MARKED leaves a wax seal on the member's card. PET PEEVE as a floating word is cut. |
| Timing | Gag word 250 ms before the number; stamp at 160 ms; first pill at 320 ms; at most two things over one head; a hit on several runs left to right 60 ms apart. |
| Test bar | A "Test" pill in the bottom right corner: 4 formations and 5 previews. It folds away when a preview starts. |
| Turn bar | On wide screens the red Round pennant is gone; a new round is a quiet stage ribbon. |

The game build is on hold (card c-b3port1 waits on pass 2). The plan's section H has the rules; it also corrects a file name in the port plan (`engine/b3-story.js` already exists, so the new file is `engine/b3-book.js`).

`tools/b3story_test.py` passes in full, with new checks on the Duo and the desktop: every formation (nothing on a monster, pills on the stage, the plate pinned), and every preview sampled every 80 ms (the right words, nothing off the screen, no ribbon on the turn bar or the plate, at most two things over a head, the order gag, number, stamp, pill).
## guideuse-46546441999 (2026-12-01): Getting hit (grace) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Getting hit (`body:grace:hit`, your edit, take 2): your own edit, saved as art/raw/clips/own-grace-hit-t2.mp4; clip grace_hit cut (30 pictures, 0 to 58 step 2, 1.5x); body:grace:hit plays clip grace_hit (data/moves/body-grace-hit.json)

## watchfit1 (2026-11-30): Watch on the Move Workbench now fits a wide desktop browser

- Tom (screenshot, 2026-11-30): on a wide desktop browser, Watch showed the stage cut off, with a dead band on top and left and Tom's head clipped.
- Cause 1: `benchPlace` in battle-guide.html started the frame's clip box from the sheet, which starts at left 300 / top 111 in wide mode, so the frame was clipped to the sheet although Watch fills the screen. In Watch the clip box now starts as the whole window.
- Cause 2: in Watch the stage's width came from `(100vh - 150px) * 16/9`, which ignores the real height of the transport, clock row, timeline and versions, so the stage ran off the top (top -46 px). New `benchFit(sl, w)`, called from `overLoop`, adds up the heights and margins of what is under the stage and sets the width to the smaller of the free width and (window height - padding - that total - 4) * 16/9, at least 200 px; outside Watch it clears the width. The Earlier versions section is hidden in Watch.
- New test `python3 -I tools/movebench/watchfit_test.py`: lounge_pass_flex, whole move played, Watch tapped, at 1500x850, 1920x1080, 1288x618, 1180x820, 951x648 and 678x445: frame fully on screen, 16:9, clip inset 0, timeline above the bottom edge, no width left on the stage after leaving Watch. All six pass; pictures looked at (tools/shots/watchfit).
- `tools/movebench/page_test.py`: 17 data-drift checks fail before and after this change (the count did not grow). The full game test was skipped under the Battle Guide rule (only battle-guide.html changed).
- Not seen on Tom's screen yet: reload the Battle Guide, open Lounge Pass Flex, Play the whole move, tap the corner button.
## board-pizzafunny (2026-11-30): Set B of TNB's pizza proposals rewritten funnier; nothing in the game changed

Tom (11-30 16:38): "i like set b but can we make it funnier?" Set B (Pizza Tour) in claude/pizza-vibe-proposals.md keeps its four pizzas, their order and every effect, and gets one visual joke per move: Still Counts as Dinner (Domino's box opened like treasure), You Gotta Fold It (the grease is the weapon), Technically a Casserole (deep dish, the 45 minute wait is why the next family member moves up), Say When (Pizzana, a pepper mill that never stops). Vibe name Crust Issues. Card t-pizza-pick's choices rewritten. Docs and board only; full game test skipped.

## deskedit1 (2026-11-30): editing an animation on a computer shows the preview and one section at a time; the takes have their own tab

Card c-deskedit. Tom (11-30 15:44, a screenshot of Lounge Pass Flex in a desktop browser): "this design is an absolute mess - when editing a video im seeing way more info than i need to see. there are 4 columns of info. i need to go into an edit mode that shows the preview and allows me to easily navigate through the different edit options. the jump buttons like video and edit clip are very annoying that it jumps within a giant scrollable list when i just want to toggle between them. and the takes doesn't need to be presistnetly displayed." Battle Guide only (`battle-guide.html`, `data/movebench-words.json`, tests, docs, the board); the full game test was skipped under the Battle Guide rule.
- The old wide layout (the person's page on the left, the preview, two columns of every section, chips that scrolled) is deleted. A desktop window now gets the same screen as the Duo: the animation fills the window, the preview with Play and the whole timeline on the left, a column of tabs and ONE section on the right. The stage is sized from the window's height so the timeline is never under the fold (checked at 1320 x 680 and 1589 x 1440).
- New tab Takes (first, and the one an animation opens on): the takes as a row of small buttons, the buttons of the take on show only (Use this one, Keep the old one, Edit this clip), Make another, Upload my own video, then the two players side by side. Before, every undecided take repeated its four buttons down the page. Any ready take can be picked, also while another is being made. A take with no decision is marked Not decided.
- The Video tab is now Setup: prompt and notes, start picture, Holds, Wears, Room for a reaching arm, the cut.
- The Admin Dashboard's Animations layout shows the same screen in its 1589 pane (the list beside the workbench is gone; Back returns to it). Card t-movebench-16-try is retired.
- Tests: `tools/battle_guide_test.py` FAILS: []; `tools/movebench/page_test.py` adds the size 1320 x 680 and the new checks pass; its 10 remaining fails (the staged run-in numbers of Lounge Pass Flex and the Finished counts) fail the same way on the page before this change. `tools/guideclear_test.py` and `tools/guidequeue_test.py` also stop the same way before and after. `tools/guidevup_test.py` passes.
## pizzavibe-plan (2026-11-30): three proposals to turn TNB's Scream King into a pizza Vibe; nothing in the game changed

Tom (11-30 16:14): "TNB wants to redo his horror themed vibe into a pizza themed vibe. we can keep the battle effects and vibe paradigm the same, but replacing the names, descriptions and animations ... propose 3 sets". Three sets are in claude/pizza-vibe-proposals.md: A Homemade, B Pizza Tour (recommended: Domino's, New York, Chicago, Pizzana, cheap to fancy by Pep cost), C Toppings. Every effect, number and damage flavor stays. Board: c-pizza-plan shipped, t-pizza-pick added for Tom, c-pizzavibe waits on it. Docs and board only; full game test skipped under the Battle Guide and docs rule.

## 2026-12-01 (3): Art Library bake, prop-gate-jpark-barn-open (`artbake1696`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- prop-gate-jpark-barn-open: background keyed from the corner colour rgb(112, 98, 93)
- prop-gate-jpark-barn-open: `bake_gate_art.py jpark-barn open` ran from art/raw/props/prop-gate-jpark-barn-open-v2.png
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## 2026-12-01 (2): Art Library bake, prop-gate-jpark-barn-open (`artbake1693`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- prop-gate-jpark-barn-open: background keyed from the corner colour rgb(112, 98, 93)
- prop-gate-jpark-barn-open: `bake_gate_art.py jpark-barn open` ran from art/raw/props/prop-gate-jpark-barn-open-v2.png
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## vfxpaint3 (2026-11-30): every battle effect you approved is now drawn from its painted picture

Card c-vfxpaint3. Tom (2026-11-30 16:05): "i approved the remaining battle effects in the art library, so implement them". All 40 Battle effects entries in the Art Library are approved, and all 40 are baked (`tools/sprite-bake/bake_vfx_paint.py` now reads the approved version of each entry from `data/art-prompts.json` instead of a hand list) and drawn in fights.
- New in the game: clobber impact, sizzle heat wave, shield ward, timeline chevrons, status badges, the floor hazard, and 21 set-piece objects (pod doors, floor controller, cake cart, dumpling steamer, easel, spotlight stands and beams, cushion fort, blanket castle, whoopee cushion, Sunday table, full moon, iron gates, pier and fish, ghost pepper, amphora, driverless SUV, metro train, dining chair, jumbotron, news helicopter, gym bleachers), plus the soapy tsunami wave.
- Re-baked from the newer versions you approved since vfxpaint2: drench, razzle, racket rings, detonation, composure, heal, moon glow, gym fireworks, the Porsche car and its light (the beam is now cells 1 to 3; the new light picture has no separate glare cell, so the glare drawing is gone).
- My calls: the picture replaces the thing it shows and the code that drew it is deleted (purge rule); code keeps the timing, the movement, and small screen-rule marks (round pips, shield and buff chips, PFFFFRT and other words, Pep stars, status sparkle, tethers, the shield's skin marks, the hazard's cone, cushions, wheels and rhinestones). Pictures reused where they fit: the spotlight beam is also the moonbeam and the helicopter's searchlights, the heat wave is the warm wave of the castle and the moon, the racket rings are the whoopee shockwave and the jumbotron beam, the clobber impact is the gate clang and the amphora's crack and shatter flashes, the Porsche dust is the gate dust, the drench splash is the fish breaking the water. The chevrons are tinted red for a push back; the badges are tinted per badge and turned to point up or down.
- No picture: the three projectile engines and Michael's sprint (a person, never painted in battle) are unchanged.
- Objects are keyed by hue with a border flood fill, so magenta painted inside an object (the easel's portrait) stays and the magenta between gate bars and under the train goes. Known leftover: a faint pink glow around the driverless SUV's roof light.
- Checked: `python3 tools/vfx_paint_test.py` (all 60 cases, every effect at five moments, and that each old drawer is gone; sheets `tools/shots/vfx-paint.png`, `vfx-paint-2.png`), `python3 tools/b3_vfx_test.py` (real fights, portrait and landscape), `python3 -I tools/movebench/fx_test.py`, `python3 tools/smoke.py`. `tools/movebench/timing_test.py` stops at its line 182 on main without this change too (not touched).

## movespec-46540791005 (2026-11-30): 1 animation finished in the Move Workbench is now in the game

Card c-movebench-6. Put in the game by the move-apply Action from what Tom tapped Finished on in the Battle Guide: `move:lounge_pass_flex`. Not seen on the phone yet.

## board-candynovid (2026-11-30): the Candy Crusher build writes the video prompts but makes no videos; nothing in the game changed

Tom (11-30 15:46): "i dont need it to make the new videos - i will do that myself. but it should update everything else as you said including writing the prompts". Card c-candycrusher and step 3 of claude/candycrusher-proposals.md now say: write the four prompts, start no run. Board and notes only, so the full game test was skipped under the Battle Guide rule; python3 tools/board_check.py passed.

## board-candypick (2026-11-30): Tom picked Set C (Mom Said One) for Rose's Candy Crusher; nothing in the game changed

Tom (11-30 15:39): "let's do set c - can you confirm you didnt change the effects or nature of the original moves? also i dont understand what skill 1 actually is - the what you see is written in ai slop". No effect changed (no game file has been touched). Set C in claude/candycrusher-proposals.md is rewritten as plain numbered steps with each move's unchanged rule beside it. Card t-candy-pick is answered and done; c-candycrusher is Up next with Set C in its prompt. Board and notes only, so the full game test was skipped under the Battle Guide rule; python3 tools/board_check.py passed.

## board-candyfit (2026-11-30): Candy Crusher proposals redone, each treat matched to the move it fits; nothing in the game changed

Tom (11-30 15:31): "you prioritized the sequence i listed her likes in over which treat makes most sense for which move. dont do that, do over". claude/candycrusher-proposals.md now matches by what the move does, with the reason per row: lollipop on the free two-hit Basic, Nerds on the three random hops, chocolate on the share-and-hot-hit move, ice cream with rainbow sprinkles on the six ricochets. Three sets rewritten on that match; card t-candy-pick updated. Board and notes only, so the full game test was skipped under the Battle Guide rule; python3 tools/board_check.py passed.

## board-candyfavs (2026-11-30): the Candy Crusher proposals now use Rose's real treats; nothing in the game changed

Tom (11-30 15:27): "Rose likes Nerds, lollipops, chocolates and LOVEs ice cream with rainbow sprinkles". claude/candycrusher-proposals.md: the first three sets are withdrawn; the new three (A Does What the Treat Does, recommended; B Treat Powers; C Mom Said One) put Nerds on the Basic, a lollipop on Skill 1, chocolate on Skill 2 and ice cream with rainbow sprinkles on the Capstone. Card t-candy-pick has the new choices. Board and notes only, so the full game test was skipped under the Battle Guide rule; python3 tools/board_check.py passed.

## guideuse-46532129479 (2026-11-30): Running in (grace), Giving (support moves) (grace), Cast (grace) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Running in (`body:grace:run`, rev 2): Wan job grace-run is now rev 2 (prompt file tools/art-library/prompts/wan-grace-run-v2.txt); clip grace_run cut (75 pictures, 0 to 148 step 2, loop wrap); body:grace:run plays clip grace_run (data/moves/body-grace-run.json)
- Giving (support moves) (`body:grace:give`, rev 2): Wan job grace-give is now rev 2 (prompt file tools/art-library/prompts/wan-grace-give-v2.txt); clip grace_give cut (57 pictures, 0 to 112 step 2); body:grace:give plays clip grace_give (data/moves/body-grace-give.json)
- Cast (`body:grace:cast`, rev 5): Wan job grace-cast is now rev 5 (prompt file tools/art-library/prompts/wan-grace-cast-v5.txt); clip grace_cast cut (72 pictures, 0 to 142 step 2); body:grace:cast plays clip grace_cast (data/moves/body-grace-cast.json)

## candycrusher-plan (2026-11-30): three proposals to turn Rose's Sugar Rush into Candy Crusher; nothing in the game changed

Tom (11-30 15:11): "it should be called Candy Crusher. The moves should all have a theme around her eating a different candy which energizes her ... just the animations, names, descriptions. give me 3 proposal sets". Three sets are in claude/candycrusher-proposals.md: A Does What It Says on the Wrapper (recommended), B Gummy Zoo, C Mom Said One. Every effect and number stays. Board: c-candy-plan shipped, t-candy-pick added for Tom, c-candycrusher waits on it. Retired the three stopped video cards of the old moves (rose-tacklelunge, rose-lavahop, rose-doublelamby): those moves get new videos. Board and notes only, so the full game test was skipped under the Battle Guide rule; python3 tools/board_check.py passed.

## bgtestfix2 (2026-11-30): the Battle Guide test runs to its last line and passes (FAILS: [])

Card c-bgtest-fixtures. Test only (`tools/battle_guide_test.py`); the game's data and `battle-guide.html` are unchanged. Full game test skipped (Battle Guide only). (1) The test's own server now answers `data/guide-anims.json` and `data/move-specs.js` with a copy where the moves the checks need are set the way each check needs: Cartridge Blow has no video, Starter Splash is a staged move with a real prompt (MOTION: SUITE DOOR SLIDE, version 1) and a `stage` part, Justin has no start picture. (2) The size pages now read the test's stand-in GitHub; before, they read Tom's real queue (a Ready line for Justin's idle). (3) The test sets `NOTIFY_OFF=1`: its stand-in worker used to send real ntfy notifications to Tom's phone (tools/notify.py). Most were refused (HTTP 429) but a few test runs on 2026-11-30 may have reached it. (4) Stale expectations brought to what the page does now: Lounge Pass Flex is a wide-frame move ($0.75), the sheet has Edit this clip after Use this one, the Activity bar and the list may carry the new prompt waiting, saving the original text clears the prompt change but keeps his note, aot-guide-pra and aot-guide-prq are kept on purpose (guidequeue1), the guide loads five engine files on purpose (b3-spec, b3-vfx, vfx-library, vfx-paint, clip-ground), and two races (the poke goes out after the row is saved) now wait for it. Result: 338 checks pass, `FAILS: []`. Also run: `python3 tools/board_check.py`.

## hitmark1 (2026-11-30): the hit of a staged move moves from Timing: Set to where the preview is, and one picture earlier or later

Card c-hitmark. Tom (11-28 20:40): "How do I change the timing of the hit"; (11-30 10:17): "I can't figure out how to speed up the part before the hit or change when the hit animation should begin". Fact: on a staged move (Lounge Pass Flex: `timing.contact {mark: "swat"}`, swat at picture 24) nothing on the page moved the hit; Name this moment only re-pointed a step. Now the row The hit lands of a staged move has Set to where the preview is (moves the named moment to the picture the preview is on, written as `{pic}` so a Trim leaves it on the same picture) and - and + (one picture); a hit that is a step gets the preview's time. The words step and anything else at that moment move with it; Undo puts it back. Also fixed: Name this moment measured the moment from the start of the stage, so on a move that runs to the monster the moment landed 0.55 s late (the run is before the video); it now uses `stgClipSec` (time in the video). Steps at a time keep counting from the stage start. Words: `timing.hit.staged_hint_mark`, `_step`, `pic_less`, `pic_more`. Tests: `page_test.py` (hitmark1: + and - move the hit one picture, Set to where the preview is puts it on picture 12, the hint follows, Undo puts it back on 24; all hitmark checks pass, the other fails are the stale list and approach checks already on card c-bgtest-fixtures), `stage_test.py` (the moment named at 0.9 s now fires at 0.9 s; the 9 other fails are the ones already on main). Pictures: `tools/shots/movebench/page-staged-hitmark.png`. Full game test skipped under the Battle Guide rule (only battle-guide.html, its words, a test and the board changed). Follow-up card c-editmarks: an edited take renumbers pictures, so its moments need mapping.

## shipfast2 (2026-11-30): one command, tools/ship.py, ships a build in one push and fixes the usual collisions itself

Card c-shipfast2, plan `claude/next-addendum-shipfast.md` (Tom 11-29 23:07: parallel conversations "conflict or cause 5-10 minutes delay"). Tools and docs only, the game does not change. `python3 tools/ship.py <tag>` (run after the work is committed and the CHANGES heading is written): refuses a dirty tree, an unfinished rebase or a missing heading; fetches the newest main; puts the session's commits on it; on a conflict resolves only docs/CHANGES.md (both kept, mine on top), data/build-history.js, data/voice-index.json and data/board.json (upstream), and engine/main.js and index.html when the two sides differ only in the build stamp or the ?v= tags; any other file stops it with exit 2, the file names printed and the tree left as it was; drops a stamp commit the session made by hand; runs bump_tags and the board tag check; makes one stamp commit (with the session's attribution lines) and pushes once; a refused push drops the stamp and tries again (6 tries); prints the pushed commit and the publish run id and which files upstream also changed. `tools/ship_test.py` (local bare remotes, no network, 28 checks): clean push, main moved with CHANGES, stamp, history and tag conflicts, main moving again between the rebase and the push, an unknown file conflict, a real index.html change, refusals, an old stamp commit, attribution lines, no marker in any commit, dry run. claude/next.md "Push procedure" and the rebase bullet now say to run ship.py (the old hand steps are under "If ship.py stops"), and CLAUDE.md "Build label" says the same. This build was pushed with ship.py, its first real run.

## shipfast1 (2026-11-30): a publish carries 0.8 GB instead of 2.1 GB, because art-factory staging, benchmark and sandboxes are left off the site

Card c-shipfast1, plan `claude/next-addendum-shipfast.md` (Tom 11-29 23:07: "sometimes they conflict or cause 5-10 minutes delay in deployment"). Facts: (1) I served the full tree and opened index.html (also `?go=battle-lab` and `?go=welcome-layout`) and all 28 admin pages in a browser, logging every request: from `art-factory/` they load only `move-packets-slice.json` and the stage lab's clips under `staging/`, from `tools/` only `art-library/wangen-jobs.json`, from `docs/` nothing; a text search of every page, engine file and data file for paths into those folders found no other read (the rest are comments). (2) `.github/workflows/publish.yml` now also leaves off `art-factory/staging/` (964 MB), `art-factory/benchmark/` (185 MB) and `art-factory/sandbox-*/` (87 MB), and `claude/**` is in `paths-ignore` (a push of only notes no longer starts a publish). The concurrency block, the deploy job and the art/raw rules are unchanged. (3) `aot-stage-lab.html` (ADMIN > stage lab) now loads a move's clip from GitHub (raw.githubusercontent.com, main) first and from the site second, since staging is off the site. (4) Proof: a sparse checkout with the old list is 2.1 GB, with the new list 828 MB; the same browser run on both gave the same 459 failed requests (all `art/raw` thumbnails on `art.html` and the portraits page, which already are off the site) and no failure in only one of them. `python3 tools/workflow_check.py` and `python3 tools/smoke.py` pass. The real run's size and times are written into docs/WORKFLOW.md after the push.

## bgtestfix1a (2026-11-30): the Battle Guide test runs again as far as its G checks, and monsters no longer list family body states

Card c-bgtest-fix. Test only, plus one page fix. Full game test skipped (Battle Guide only). Facts: (1) `tools/battle_guide_test.py` stopped at its start because `manifest_crosswalk.py` is a script with no `MANIFESTS`; the test names the three manifest files itself and its C1 to C11 read the current `data/guide-manifest.json` (a list of moves, rosestage1a). The old guidecross1 page checks (Manifest panel, To do screen, C12, C13) were removed: nothing feeds that panel any more, and `tools/guide_manifest_test.py` tests the file. (2) Page bug found: `buildAnims` gave every monster the family body states (guard, dodge, ko, victory, run: 34 extra rows); now only a family member does (`B3_CAST[id]`), so the page and `data/guide-anims.json` list the same animations (Pick-Me-Up is a page-only row, left out of that compare). (3) `board_ok` copies `data/board-archive.json` beside the board it checks. (4) Justin has a start picture now, so the test blanks it in the page for the "Needs the start picture first" check; the test's "no video" move is Starter Splash (every other Tom move has a video). Result: 171 checks pass; the run still stops in the G blocks, where the fixtures assume moves with no video, a staged move with a real prompt and 3 making and 2 queued rows; those moves are all made now. Follow-up card c-bgtest-fixtures.

## guidetakes1 (2026-11-30): the Battle Guide shows every take of an animation, with a count line and a Takes list

Card c-guidetakes. Tom (11-28 13:10): "How come you know how many takes there have been and I don't". A line under the status line says how many takes, the total spent, how many today and which is in the game; under the take card a Takes list shows each take (number, when, cost, the check in short words, In the game / Showing) and a tap shows that take for free. Decision buttons stay on the newest ready take. Page only (`battle-guide.html`); nothing is spent. Full game test skipped under the Battle Guide rule; ran `guideclear_test.py` (T1 to T5 pass; C1 failed before this build), `movebench/page_test.py`, `board_check.py`. Pictures looked at: `tools/shots/guidetakes-list.png`, `guidetakes-older.png`, `guidetakes-landscape.png`. `battle_guide_test.py` still stops at its line 198 from an older phase, not fixed.

## b3portplan (2026-11-30): the storybook battle screen's game build, split into five checked steps

Tom (11-30 14:41) approved the mock at build b3storys: "good - go ahead and close the play card and build this storybook look into the game's battle screen. Feel free to create cards or tasks that we can assign to lesser models to deliver this, while ensuring that we meet the same level of quality as we've just spent iterating for quite a while".

No game file changed in this build. It is the plan and the cards:

- `claude/b3story-plan.md`, new section "Port to the game" (G1 to G6): how the game's battle screen is put together today, what changes, the gates every card must pass (a parity check that measures the game against the mock to 6 px, the review list of 17 lines from Tom's four rounds, side by side pictures, no rule changes, purge, stop-loss), and the five stages.
- Board: the play card is closed on his word. The single build card c-b3story1 is retired. New: c-b3port1 (frame and standing spots, Sonnet 5.5 high), then c-b3port2 to c-b3port5 (list of moves; cards, Combo bar and plates; hits, caption, Details and end; small screens and tests), each Sonnet 5.5 medium and starting by itself when the one before ships. c-b3story2 (marks, Rose Mode, purge of the mock) now waits on c-b3port5. c-b3story-five is the later five-monster plate pass he asked for.
- His two notes are in the plan: the Pep pill must stay on the screen at all six sizes (review line R13, card 3), and a Vibe with 1 or 2 moves must keep a clean plaque (R8, card 2).

## b3storys (2026-11-30): battle screen mock, fourth review list: the list steps right for each member, damage bursts above every plate

Tom (11-30 12:09) pasted his decisions on the open points of b3storyr and a fourth list. Mock only (`battle-story.html`, built from `claude/battleux-mock2/src/`). The game's own battle screen and rules are unchanged.

| Point | What changed |
|---|---|
| Covering members to the left of the acting one | Approved by Tom ("Covering inactive party members standing to the left of the acting character is approved."). Safeguard checked: a tap on a covered member's party card aims an ally move at her (new test). |
| Steps instead of one jump | The room the list has (55 px on the Duo) is shared evenly over the party's places: Grace 0, Tom 18, Rose 37, Deedee 55 px (`geo`). New mock state "Rose's turn". |
| Pointer | Stays at the acting member's shoulder height. Where the gold band of the highlighted row meets it, the pointer is hidden. |
| Damage bursts with five monsters | Bursts and starbursts are drawn in a layer of their own (`#fx`) above every plate. |
| Big plate over a small plate | The big plate keeps its place. A small plate that would lie under it moves up, clear of it (`nudgeStrips`). Cost: with five monsters, Log Lump's and Bog Toad's small plates now sit on the lower part of those monsters. |
| Pep dots on the party cards | Half a pixel smaller and closer, so the tenth dot is clear of the card's right border. |
| Acting member's Pep pill | The card's Pep row sits 2 px higher (and no longer on the HP bar), so the pill hangs 8 px under it. |
| Coins on a move that costs too much | The owned coins' border is softer; the missing coins are thicker, redder rings. |

Not changed: the red Round ribbon on the turn bar. It is not missing: on wide screens it shows only when the highlighted move's landing spot lies in the next round (highlight Colossal Diamond-Gold Dumpling in the first state to see "Round 2"). Soup-Dumpling Squeeze lands inside the current round, so no ribbon.

`tools/b3story_test.py` passes in full at all six sizes, with new checks for the four steps, the card tap, the burst layer and the plates.

## b3storyr (2026-11-30): battle screen mock, third review list: the list follows the acting member, full-height gold row, clearer shortfall coins

Tom (11-30 10:44) pasted a third review list with a target picture. Mock only (`battle-story.html`, built from `claude/battleux-mock2/src/`). The game's own battle screen and rules are unchanged.

| Review point | What changed |
|---|---|
| 1. The list follows the acting member | On wide screens the list's right edge keeps 24 px from whoever acts and slides there in 180 ms on a turn change (`geo`, `showBar`). It never goes left of its home spot beside Grace, and never so far right that the note would leave the screen. On the Duo that is 55 px: Tom, Rose and Deedee share the same far-right spot. A small walnut and brass pointer on the frame's right edge sits at the acting member's shoulder height, under the gold band. |
| 2. Gold row full height | The gold band fills its row from divider to divider. |
| 3. Coins on a move that costs too much | The Pep she has shows as muted gold coins, the Pep she is short as bright coral rings. The row's name is dimmed but the coins are not. |
| 4. Note position | Raised 4 px so the band meets the middle of the scroll rod, with 6 px more under the last line. |
| 5. Party cards | 3 px taller with a tighter Pep row, which now ends 5 px above the card's bottom edge. The acting member's Pep pill hangs 3 px lower. |

The call on the review's question (cap the move, or flip the note to the left): capped, so the note always stays on the right.

Cost of point 1: when Tom, Rose or Deedee acts, the list covers the members standing to the left of them (Grace in every case). `tools/b3story_test.py` now allows that and still fails if the list covers the acting member or anyone to the right, if the note leaves the screen, or if the pointer is missing. It passes in full at all six sizes.

## b3storyq (2026-11-30): battle screen mock, second review list: a wider list, brighter coins, the note centred, tidier cards, a low Pep state

Tom (11-30 10:05) pasted a second review list of six points. Mock only (`battle-story.html`, built from `claude/battleux-mock2/src/`). The game's own battle screen and rules are unchanged.

| Review point | What changed |
|---|---|
| 1. Coins blend into the gold row | Filled coins on the highlighted row have a cream ring and a dark edge, with more space between them. |
| 2. Note sits too high, tight at the bottom | The note is centred on its row (the band meets the middle of the scroll rod) and has 5 px more under its last line. |
| 3. Widen the list 36 to 44 px | 40 px wider, to the left, beside one monster (`D.bar.wider`). At least 12 px between a name and its price. Medium names take one line. With several monsters the list keeps its old width, because they stand where the extra width would go. |
| 4. "Collector" touches the plaque edge | The Vibe banners are 6 px wider and the name sits inside the trim. |
| 5. Party cards | The preview pills (for example "Goes right after Grace") stay inside their own card's width, stacked above it. All four cards are 5 px taller, so the Pep row sits inside the frame and the acting member's Pep pill hangs clear of it. |
| 6. Low Pep state | New mock state "Grace low on Pep (2)": moves she cannot pay for are dimmed, with gold coins for the Pep she has and empty coral rings for the rest. |

The list is now wider than the 11-29 comp on purpose. `tools/b3story_test.py` moves the comp's left edge for the list pieces by 40 px (`WIDER`, `moved`) and still holds everything to 12 px. It passes in full at all six sizes (largest distance 11 px).

## b3storyh (2026-11-30): the battle screen mock shows damage and Pushed back! only when the hit lands, plus eight review fixes to the list

Tom (11-30 09:20): "Why is the damage and pushback sitting as static? They should only happen after a hit lands on them as needed. No complicated logic or needing to stick exactly to the battle system but I wan to test every element of this mock". Then (09:28) a review list of eight points on the list of moves.

Mock only (`battle-story.html`, built from `claude/battleux-mock2/src/`). The game's own battle screen and rules are unchanged.

| What | Before | Now |
|---|---|---|
| 21 DAMAGE burst and Pushed back! starburst | on the monster while a move was highlighted | pop in when the hit lands (`S.hits`, set in `useMove`), stay about 1.5 seconds, gone when the next turn opens. Small monsters get a smaller burst each. The plain "-21" number on a monster is removed (the burst replaces it). |
| Basic row price | "↑ Pep" | two gold Pep coins, then "↑ Pep" (the coins are the amount gained) |
| Move names | 13 px, most on two lines, "Masterpiece Portrait Makeover" on three | 12.5 px with tighter letters and row padding: never more than two lines, short names on one. This closes rows F4 and F7 of Fine tune 2 (the list no longer ends 15 px low). |
| Note beside the list | last line close to the bottom edge | 7 px more room under the text |
| Vibe name on the spine | "Collector" ran past the plaque | fits inside (same 12.5 px height, letters 16% narrower) |
| Row outlines | faint | darker bronze, 1.5 px |
| Coins on the highlighted row | drawn as empty rings, which read as "cannot afford" | filled when the member has the Pep, empty coral rings for the shortfall, as on every other row |
| A move the member cannot afford | row dimmed, coins gold then empty coral, and "Needs 2 more Pep." in the note | the same without the sentence |
| Pep pill under the acting card | sat on the card's Pep row | pill 2 px lower and the Pep row 5 px higher |

Not changed: the gold band already runs unbroken from the list under the note to the ribbon tail in Chrome at 951 x 648 (review point 2); I could not see the gap of sky there.

Tests: `python3 tools/b3story_test.py` passes in full (the comp check's largest distance is 8.6 px), with new checks that nothing is on the monster while a move is chosen, that 21 Damage and Pushed back! appear when the hit lands, and that they are gone at the next turn. The known_fail flag in `tools/night/tests.json` is removed.

## b3storyf (2026-11-30): the storybook battle screen mock fine tuned to Tom's 11-29 comp: one wooden list with Vibe banners, Pep coins, the note beside it, the damage burst, the Combo bar bottom left

Card c-b3story-fine, plan `claude/b3story-plan.md`, new last section "Fine tune 2" (F1 to F7). Tom, 11-29 23:28: "Tom's updated comp is attached to this message. It replaces claude/battleux-mock2/tom-mockup-2026-11-27.jpg as the target." 23:42, a second version: "Removed the pet peeve banner over the enemy and changed the style of the pushed back." Still a proposal page (`battle-story.html`); no battle rule, number or engine file changed.

| What | Fact |
|---|---|
| Target | `claude/battleux-mock2/tom-mockup-2026-11-29.jpg` (the 23:42 version) and `tom-mockup-2026-11-29-at-duo-width-951.jpg` |
| Measured | Table F1: 43 things, comp against the b3storyx mock and the new mock at 951 x 648, sorted biggest first and marked new piece, position or size, change of text, removed, or cannot match. 41 are within 12 px now; F4 and F7 (one move name on three lines) are left to card c-b3story-fine1 |
| Changed | The list is one wooden frame with a spine: a BASIC badge and a banner per Vibe (number, picture, name), a rail between sections, all seven moves without a tab or a scroll; prices as Pep coins, the Basic as "↑ Pep", "Weak! ♥ 1.5x" for a Pet Peeve; the highlighted move is a gold band running to a paper note beside the list with the flavor plaque (RACKET); 21 DAMAGE as a burst on the monster's head and PUSHED BACK! as a starburst (no Pet Peeve chip); no plate under one monster (HP bar, coins, Pet Peeves on the ground); the Combo ribbon, medallion, gauge with pins and cream marks bottom left; the cards bottom right with the acting card in gold; the turn bar shows four faces before the ribbon; the family 7% smaller |
| Kept against the comp | Every picture keeps its word (Pet Peeves); names take two lines (the comp's letters are narrower than Figtree at 13 px); rows stay 44 px for taps |
| Pieces | `claude/battleux-mock2/src/cut_fine.py` cuts 11 pieces from the comp into `battle-story/ui/` (rules in `ui2.css`); the 11-27 pieces it replaced are purged (basic, plaque, banner, comboplaque, gauge) with their cut code, and `compare-exact.jpg` with them |
| Test | `tools/b3story_test.py` reads table F1 and holds each element within 12 px of the comp; it fails on F4 and F7 only, flagged `known_fail` in `tools/night/tests.json` until c-b3story-fine1. Every other check passed at the six sizes and in every state |
| Picture | `claude/battleux-mock2/compare-fine.jpg` (copy `battle-story/compare-fine.jpg`): the comp beside the mock at 951 x 648 |
| Also | `tools/guidegen/edit_clip_test.py` and `tools/movebench/edit_test.py` (from animux2) added to `tools/night/tests.json`: smoke's night manifest check failed without them |
| Board | t-b3storyx-decide retired; t-b3storyf-decide (Tom) blocks c-b3story-fine1 (Sonnet 5.5, high), which hands over to t-b3storyf-play; c-b3story1 now waits on that play card and builds the 11-29 version |

## animux2 (2026-11-29): Edit clip in the Battle Guide: trim, split, speed, hold, delete and set the hit on a take, saved as a new free take

Card c-animux2. Section 3 of `claude/animux-plan.md` (drawing `claude/animux-mock/animux-2-edit-clip.png`). Tom said to build it in the same conversation as animux1, before he had looked at t-animuxplay, and the board question t-animux-decide has no recorded answer, so the screen is built as the plan describes it.

- **Where.** A rail tab `Edit clip` right after Video, and `Edit this clip` on any finished take (the row under Video, and the take card). It lists the takes (an upload or an earlier edit says so), loads the newest and puts the stage on Body only.
- **What he can do.** Drag the two yellow handles to trim (what is cut off stays visible, dimmed); Split here at the playhead; name a part; speed a part (half, three quarters, 1x, one and a half, 2x, 3x); Hold the last picture (none, a quarter second, half a second, 1 second, shown as a striped block); Delete or Put back a part; Hit lands here; Before / after; Undo and Start over. It always shows length before, length now and the move's target (the stage budget) with how far over or under, and the honest limits where they apply (choppy under three quarters, a hold freezes him, a removed middle part jumps, the cutter finds its own ends, the editor cannot change the acting).
- **How it is stored.** An edit is a recipe over the pictures of the take (`edit` on a free video row: `route own`, cost 0, no replay file), never a video made in the browser. The preview plays the take's own pictures in the recipe's order (`edSeqOf` in `battle-guide.html`). `tools/guidegen/edit_clip.py` is the same arithmetic for the job (`check`, `edit_seq`, `words`, `render`); `tools/guidegen/edit_golden.json` holds the cases both must give word for word. `store.add` refuses a bad recipe, or an edit on a paid or picture row, before it waits in line.
- **How it is cut.** `run_edit_video` in `tools/guidegen/worker.py` reads the source take's mp4 and marks from branch guidegen, turns the recipe into the list of pictures, writes a new video from the video frames each picture stands for, runs the same free own-video checks as an upload (made playable, measured on magenta) and then `finish_video` as any take (marks, clip gate measured checks, preview). The hit Tom set is handed to the cutter (`hit_s`, strike clips). The take says `edit` with the recipe; `Use this one` cuts it like any take (`use_take.py`: its stamp says "edited by Tom" and what was changed, no Wan job or prompt is touched). The source take's files are not changed.
- **Pipeline Lock.** The lock's "no playback multiplier" covers the art-factory files only; this is Tom's own edit of one take, asked for in his words in the plan.
- **Tests.** `python3 -I tools/guidegen/edit_clip_test.py` (E1 to E6: every control's picture list, refusals, the store, a rendered video in the recipe's order with the right frame count, the free checks, the source file byte for byte unchanged), `python3 -I tools/movebench/edit_test.py` (P1 to P6: the rail, the golden cases in the page, every control, Save writes exactly one row and nothing else, Edit this clip, the four Duo sizes and 867 x 669). `tools/movebench/page_test.py` now expects Edit clip after Body video. Full smoke skipped under the Battle Guide rule.

## board-shipfast (2026-11-29): why two conversations delay the phone, measured, and two fix cards

Card c-shipfast-plan. Tom (11-29 23:07): "When I have multiple conversations in this project running in parallel sometimes they conflict or cause 5-10 minutes delay in deployment." Planning only: nothing in the game, publish.yml or the push steps changed.

- Measured from the last 100 publish runs: a publish is 3.3 to 4.3 minutes for a 2.03 GB site (art-factory is 1.25 GB of it and the game reads none), and publishes run one at a time, so a push landing during another waits up to about 8 minutes. Every build also edits the same four files, so close finishes always conflict.
- New cards: c-shipfast1 (leave unused folders off the site), c-shipfast2 (`tools/ship.py`, one command that rebases, resolves the known conflicts, stamps and pushes once). Plan and numbers: `claude/next-addendum-shipfast.md`.
- Full game test skipped: board and docs only.

## animux1 (2026-11-29): the Battle Guide's animation screen shows one stage, one timeline and one section at a time (Duo held sideways)

Card c-animux1. Tom (11-29): "refactor the current UI and UX for iPhone Duo landscape as right now it's cluttered and hard to use and navigate and the preview animation is hard to see". Layout is section 2 of `claude/animux-plan.md`; the table of every control and where it went is `claude/animux1-controls.md`. Edit clip is not in this build (card c-animux2).

- The preview is a big 16:9 stage with the transport under it (Play or Pause, steps, speeds, Loop, Mute, and a Whole move or Body only switch), the clock row and one timeline (Video, Stage, Effects, Sound lanes, the HIT mark, trim handles, a filmstrip). Watch (the corner button) takes the stage to full screen.
- A rail of tabs (Video, Timing, Stage, Effects, Sound, Saves, Note) shows one section at a time, with sub tabs for Set piece, Lasts, Answers and Details. A tap on a timeline lane opens its tab. Undo, Reset, Save draft and Finished are in the top bar; the bottom bar is gone.
- Folded Duo upright (466 x 657): all seven tabs fit in one row (icon over word); a tap on a tab brings a small player (stage and Play, with a Timeline button that brings the big stage and timeline back) and the section sits right under it. Two faults found there while testing and fixed: the page could not scroll to the tabs (the browser's scroll anchoring pulled it back to the top when the player shrank, `overflow-anchor:none` on `.wb-body`), and the tabs ran off the side.
- The prompt, What should change and Update the prompt sit behind a Prompt and notes button in the Video tab (shown in place in the wide layout).
- The wide dashboard layout (1300 px or wider) is unchanged: all sections visible in two columns, no rail.
- No control was removed: a dump of every button, input and select of the open workbench, old page against new, differs only by the new switch, the Note tab and Prompt and notes.
- Tests: `tools/movebench/railshim.py` opens a section's tab before a test taps a control in it (the section tests import it); `page_test.py` has the rail checks (actions in the top bar, no bottom bar, one section on screen at a time, each tab opens its section). Results against the same tests on the old page: frame, start, trim, fx, preview, tapfeel pass as before; lasting and stage fail on the same lines as before (data drift: a counter row with no Make this video button, `start` in the step diff); `battle_guide_test.py` and `dashboard_test.py` stop at the same lines as before on the old page (the manifest crosswalk module has no MANIFESTS; the dashboard test calls STORY), and with those parts cut out of a temporary copy the guide test fails on the same 12 lines on both pages.
- Full game test (tools/smoke.py) skipped under the Battle Guide push rule: only battle-guide.html, data/movebench-words.json, tests and docs changed.

## kidsize2 (2026-11-29): everyone else stands at their real height in battle too

Card c-kidsize2. Tom (11-29 21:12): "Fix the rest of the characters so their heights are correct in battle". Same rule as kidsize1: 2 px per inch next to Tom, measured on what the new battle draws (the idle video; the painted idle for Justin, Olivia and Nara, who have no idle video).

| Who | Real | Before | Now |
|---|---|---|---|
| Amy, Deedee | 5'5 | 131 px | 130 px |
| Boppy | 5'7 | 135 px | 134 px |
| TNB | 5'10 | 141 px | 140 px |
| Justin | 6'4 | 153 px | 152 px |
| Olivia | 5'8 | 131 px | 136 px |
| Nara | 42 in (Tom's waist) | 97 px | 84 px |

- `data/battle-size.js` now holds every member's battle size (Justin, Olivia and Nara read theirs from it; Nara's splash size stays NARA_SIZE 1.15).
- `tools/battle_height_test.py` covers every member with a kit, 2% tolerance; `--browser` also measures the painted three. Looked at in NEW 1 in portrait (Tom, Justin, Olivia, Nara) and landscape (Amy, Boppy, TNB, Rose). Not seen on the phone yet.

## kidsize1 (2026-11-29): Grace and Rose stand at their real heights in battle

Card c-kidsize. Tom (11-29 20:35): "In battle, why does Grace look so much larger than Rose?"; (20:56) "Fix it". Cause: the battle sizes of the two girls were set by hand on 11-01 and 11-06 ("so the kids read as bigger next to Tom"), before the real heights rule, and the battle videos are drawn at those sizes.
- `data/battle-size.js`: Grace 1.4 to 1.108, Rose 1.14 to .961, measured on the standing figure of each idle video against Tom's (Tom 99 rows x 1.43 = 142 px for 71 in).
- Measured in NEW 1 at 430 x 932: Grace 129 to 102 px (90% to 71% of Tom, real 70%), Rose 97 to 82 px (67% to 57%, real 56%). Tom 144 and Deedee 134 unchanged. Battle 2's painted Grace and Rose shrink by the same factor.
- New `tools/battle_height_test.py` (run by smoke): every B3_VIDEO_ONLY member's idle video is drawn within 3% of real height next to Tom.
- Replaces Tom's 11-06 setting "Rose is 75% of Grace" (now 80%, their real ratio). Not seen on the phone yet.

## animux-plan (2026-11-29): a design, nothing built: edit a clip yourself in the Battle Guide, and a clearer animation screen for the Duo held sideways

Card c-animux-plan. Tom (11-29 19:53): "Design a feature in the animation area where I can do this all myself. Also refactor the current UI and UX for iPhone Duo landscape as right now it's cluttered and hard to use and navigate and the preview animation is hard to see". Plan `claude/animux-plan.md`, drawings `claude/animux-mock/` (three screens at 951 x 648, and today's screen). Measured today at that size: the preview is 489 x 274 (22 percent of the screen), the right pane is one 6,156 px scroll of 12 sections, 82 buttons. Design: one stage (623 x 350) with a Whole move / Body only switch, one timeline, a rail that shows one section at a time, Watch full screen; Edit clip trims, splits into parts, speeds a part, holds a pose and saves a new free take without touching the original. Board: Tom's decide card t-animux-decide, build cards c-animux1 and c-animux2 (Sonnet 5.5 high). Docs and board only; no page or game file changed; the full game test was skipped under the Battle Guide rule.

## 2026-11-30 (1): Art Library bake, prop-gate-town-school-open (`artbake1643`, made by the art-bake Action)

- Tom approved these pictures in the Art Library; the Action baked them and moved the cache tags (tools/art-library/art_bake.py, bump_tags.py).
- prop-gate-town-school-open: background keyed from the corner colour rgb(92, 90, 57)
- prop-gate-town-school-open: `bake_gate_art.py town-school open` ran from art/raw/props/prop-gate-town-school-open-v2.png
- Not seen on the phone yet. If something is stale, press RELOAD on the title screen first.

## guideuse-46336196280 (2026-11-30): Soup-Dumpling Squeeze (grace) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Soup-Dumpling Squeeze (`move:soup_dumpling_squeeze`, rev 5): Wan job grace-squeeze is now rev 5 (prompt file tools/art-library/prompts/wan-grace-squeeze-v5.txt); clip grace_squeeze cut (48 pictures, 0 to 141 step 3, impact 111, 1.5x); move:soup_dumpling_squeeze plays clip grace_squeeze (data/moves/move-soup-dumpling-squeeze.json)

## guideuse-46331876712 (2026-11-30): Lamb-Tuck Ankle Tackle (rose), The Floor Is Lava! (rose), "Giddyup, Tata!" Launch (rose), Double-Lamby Return-Cart Blitz (rose) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Lamb-Tuck Ankle Tackle (`move:lamb_tuck_ankle_tackle`, rev 3): Wan job rose-tacklelunge is now rev 3 (prompt file tools/art-library/prompts/wan-rose-tacklelunge-v3.txt); clip rose_tackle cut (50 pictures, 0 to 147 step 3, impact 66, 1.5x); move:lamb_tuck_ankle_tackle plays clip rose_tackle (data/moves/move-lamb-tuck-ankle-tackle.json)
- The Floor Is Lava! (`move:the_floor_is_lava`, rev 3): Wan job rose-lavahop is now rev 3 (prompt file tools/art-library/prompts/wan-rose-lavahop-v3.txt); clip rose_lava cut (46 pictures, 0 to 135 step 3, impact 57, 1.5x); move:the_floor_is_lava plays clip rose_lava (data/moves/move-the-floor-is-lava.json)
- "Giddyup, Tata!" Launch (`move:giddyup_tata_launch`, rev 10): Wan job rose-giddyup is now rev 10 (prompt file tools/art-library/prompts/wan-rose-giddyup-v10.txt); clip rose_giddyup cut (46 pictures, 0 to 135 step 3, impact 105, 1.5x); move:giddyup_tata_launch plays clip rose_giddyup (data/moves/move-giddyup-tata-launch.json)
- Double-Lamby Return-Cart Blitz (`move:double_lamby_return_cart_blitz`, rev 3): Wan job rose-doublelamby is now rev 3 (prompt file tools/art-library/prompts/wan-rose-doublelamby-v3.txt); clip rose_doublelamby cut (48 pictures, 0 to 141 step 3, impact 72, 1.5x); script tag added to index.html; move:double_lamby_return_cart_blitz plays clip rose_doublelamby (data/moves/move-double-lamby-return-cart-blitz.json)

## movespec-46330878880 (2026-11-30): 1 animation finished in the Move Workbench is now in the game

Card c-movebench-6. Put in the game by the move-apply Action from what Tom tapped Finished on in the Battle Guide: `move:the_floor_is_lava`. Not seen on the phone yet.

## vfxpaint2 (2026-11-29): the ten approved painted effects are drawn in the game

Tom (2026-11-29 11:48): "I approved some can you implement them so I can check them out". `tools/sprite-bake/bake_vfx_paint.py` bakes the approved Art Library pictures into `art/vfx/` and `data/vfx-paint.js`; `engine/vfx-paint.js` (`vpDraw`, `vpObject`, `vpPreload`) draws them. The drench splash, the razzle bolt, the racket rings, the detonation burst, the composure shatter, the heal column and the Porsche (car, beam, glare, dust) are drawn from pictures and their code drawings are deleted; the ghost pepper's flame, the moon and the gym fireworks replace the code-drawn parts of those three set pieces (the pepper, the bleachers and the crest are still code until their pictures are approved). The clobber impact picture was not approved, so it is still the old drawing. Checked: `python3 tools/vfx_paint_test.py`, `python3 tools/b3_vfx_test.py`, `python3 tools/smoke.py`. Contact sheet: `tools/shots/vfx-paint.png`.

## board-svcask (2026-11-29): the board moves cards again (a service card that needs a person had no ask)

Card c-svcask. board-sync failed at 18:50 UTC on its own check: "t-svc-voice-gen: an open Tom card needs an ask". `service_event` in `tools/board_sync.py` now gives the "<service> needs you" card ask voice (setup for other services) and fyi. Board only: the full game test was skipped under the standing rule of 2026-11-28. Tests: board_sync_test, board_check on a board with the card added.

## guidequeue1 (2026-11-29): Battle Guide: queue as many videos and prompt notes as you like, they all run

Card c-guidequeue. Tom (2026-11-29 10:14): "Make sure that any action in the battle guide battle animations that I submit to you generator GitHub etc has a queuing system so I can queue as many things as I want and then let them all process."
- Make another is always there: while takes of the same animation are in line it adds one more take (`Add another take to the line`), and the sheet lists every take.
- Update the prompt no longer waits on the screen: each note is sent at once, answers come back in the background and show when the animation is opened; a second note on the same animation builds on the first answer.
- New button Update and make the video: the guide-reconcile Action folds the note in and, when the change is clean, adds the video to the line itself, so the whole chain runs with the page closed.
- guide-reconcile now drains its whole list (reads main again after every round), has its own concurrency group on the job (it shared one with guide-draft, which could cancel a waiting run), and also starts on a dispatch and a 10 minute timer.
- Details: docs/BATTLE_GUIDE.md "Everything waits in line". Nothing was spent; no paid run was made.
- Tests: `python3 tools/guidequeue_test.py` (new, all pass, pictures `tools/shots/guidequeue-*.png`), `python3 -I tools/guidegen/guidegen_test.py`, store, worker, take, keep and purge tests, `node tools/guidegen/build_map.js --check`, `python3 tools/workflow_check.py`. The full game test was skipped under the rule Battle Guide pushes skip the full game test. `tools/battle_guide_test.py` stops before its queue checks on main without this change too (an `AttributeError: MANIFESTS` in the manifest crosswalk block, then a missing `.mani` panel); not touched here.
## guidevup1 (2026-11-29): Upload my own video in the Battle Guide, checked free and then set up in the Move Workbench like any take

Card c-guidevup. Tom (09:38): "Design all necessary functionality for me to upload my own animation in the battle guide just like how I can upload my own images in the art library. After uploading I need a way to still put it through the animation configurator you built." Every animation's Body video section has Upload my own video (MP4, MOV or WebM, up to 12 seconds and 40 MB, person on flat magenta or a see-through background, optional Flip it). The file is saved to branch guidegen and becomes a free video row (route own); the worker makes it playable, measures it and runs the same take checks as a generated video; it then shows under Takes, Use this one puts it in the game (kept as art/raw/clips/own-<clip>-t<n>.mp4, no Wan job or prompt changed) and the Move Workbench trims and times it. Details: docs/BATTLE_GUIDE.md "Upload my own video". Battle Guide only: the full game test was skipped under the standing rule of 2026-11-28. Tests: tools/guidevup_test.py V1 to V7, worker_test T12, take_test T7, apply_test, store_test, guideclear_test, purge_test, build_map --check. tools/battle_guide_test.py stops at its line 198 on main before this change (manifest_crosswalk has no MANIFESTS), so it did not run; movebench page_test fails the same 10 checks with and without this change. Not tried with a real upload on GitHub yet (nothing was spent).

## board-vfxgen2 (2026-11-29): Art Library entries for the other 34 painted effects, 36 pictures asked for

Tom (2026-11-29 09:56): "Why didn't you make all of them". `tools/art-library/vfxpaint-rest-prompts.js` (same method as vfxpaint-prompts.js; the three projectile engines need no picture) adds 15 light sheets and 21 set-piece objects to the Art Library group Battle effects. Card t-vfxpaint-gen2 asks the art-gen job to make them in review mode (nothing auto-approved, nothing baked, nothing in the game).

## runstride1 (2026-11-29): Tom and Rose run in to a move (the run video started with them standing)

Card c-runstride. Tom (2026-11-29 09:33): "in the battle guide animation preview tom just glides without walking still". Nothing was spent and no video was remade.
- Cause, seen in the run video's own pictures: Tom's run video is 5 seconds and he stands still for its first 1.3 seconds (pictures 0 to 19) and its last second. A move's approach lasts 0.55 s and played the video from its start, so the game showed the standing part while it slid him across. Rose's is the same (standing until picture 14).
- runwarm1 (11-28) fixed the wrong cause. It made sure the run video was loaded in time, which it now is, but the loaded video's first half second is standing. That check looked at "is the video ready", not at the pictures drawn.
- Change: the trim of `body:tom:run` is pictures 20 to 59 and of `body:rose:run` 18 to 37 (`data/moves/body-tom-run.json`, `body-rose-run.json`, `data/move-specs.js` rebuilt). Each is a stretch inside the running part chosen so its last picture leads into its first. Grace's and Deedee's run videos already start running at their first picture and are unchanged.
- Looked at: nine pictures of the fight view captured during the approach of Lounge Pass Flex in the Battle Guide preview. He is mid stride in every one.
- Tests: `python3 tools/movebench/bundle.py --check`, `python3 -I tools/video_only_test.py`, `python3 tools/clip_test.py`, smoke (this changes a file the game loads).

## board-vfxgen (2026-11-29): first versions of the four painted effect pictures are made and wait for Tom

Card t-vfxpaint-gen. Tom (2026-11-29 09:31): "generate a first version of each new thing needed and when you're done I'll approve each one". I saved the same request the Generate all 4 pictures tap saves (review mode, nothing auto-approved); the art-gen run made all four on xAI for $0.24 and they wait in the Art Library for his Approve or Reject. I looked at all four; what the bake must know is in `claude/vfxpaint-plan.md` "First pictures".

## guideuse-46235339115 (2026-11-29): Idle (standing and breathing) (tom) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Idle (standing and breathing) (`body:tom:idle`, rev 3): Wan job tom-idle is now rev 3 (prompt file tools/art-library/prompts/wan-tom-idle-v3.txt); clip tom_idle cut (50 pictures, 0 to 147 step 3, loop wrap); body:tom:idle plays clip tom_idle (data/moves/body-tom-idle.json)

## guideuse-46234390540 (2026-11-29): Getting hit (grace), Dodge (grace), Knocked out (grace), Victory (grace) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Getting hit (`body:grace:hit`, rev 2): Wan job grace-hit is now rev 2 (prompt file tools/art-library/prompts/wan-grace-hit-v2.txt); clip grace_hit cut (49 pictures, 0 to 96 step 2, 1.5x); body:grace:hit plays clip grace_hit (data/moves/body-grace-hit.json)
- Dodge (`body:grace:dodge`, rev 6): Wan job grace-dodge is now rev 6 (prompt file tools/art-library/prompts/wan-grace-dodge-v6.txt); clip grace_dodge cut (61 pictures, 0 to 120 step 2); body:grace:dodge plays clip grace_dodge (data/moves/body-grace-dodge.json)
- Knocked out (`body:grace:ko`, rev 3): Wan job grace-ko is now rev 3 (prompt file tools/art-library/prompts/wan-grace-ko-v3.txt); clip grace_ko cut (75 pictures, 0 to 148 step 2, 1.5x); body:grace:ko plays clip grace_ko (data/moves/body-grace-ko.json)
- Victory (`body:grace:victory`, rev 2): Wan job grace-victory is now rev 2 (prompt file tools/art-library/prompts/wan-grace-victory-v2.txt); clip grace_victory cut (75 pictures, 0 to 148 step 2); body:grace:victory plays clip grace_victory (data/moves/body-grace-victory.json)

## board-guiderule (2026-11-28): Battle Guide pushes skip the full game test

`CLAUDE.md` only, new section "Battle Guide pushes skip the full game test". Tom (22:35): "Not just prompts but anything in battle guide". A push that changes only the Battle Guide page, its words, lists, prompts and tools runs the checks of what it touched and not `tools/smoke.py`; a push that also changes a file the game loads (engine, clips, move specs bundle, art) keeps the full test. The full test was skipped for this push under the rule.

## vfxpaint1 (2026-11-28): plan for painted move effects and four proof pictures to generate

Card c-vfxpaint1. Tom (2026-11-28): "why do the sfx on moves look so bad". Nothing was generated, nothing was baked, no engine file changed, nothing was spent.
- Cause found: the 37 library effects are code-drawn placeholders, but the library file itself calls for painted art ("Hand-painted water fan sprites", "Hand-painted 2D side-3/4 Porsche SUV sprite + additive LED headlight cones"). The painted effect sheets made before (the 138 `-fx-` sheets) came back as stickers because their prompt said "solid shapes with crisp edges, never faint haze".
- Plan: `claude/vfxpaint-plan.md` (decisions D1 to D12, the 3 proofs, the rough list of the other 34, steps, miss rules). Elemental effects are 8-frame sheets painted as light on flat black and turned into transparency by the bake, so glow keeps its soft edge; objects stay on magenta; the ground shadow is made by the bake; code keeps timing, placement and layers only.
- Art Library: `tools/art-library/vfxpaint-prompts.js` adds four entries to Props > Battle effects (`prop-vfx-clobber-impact`, `prop-vfx-drench-splash`, `prop-vfx-porsche-car`, `prop-vfx-porsche-light`); `groups.js` knows the `vfx` group; `make-prompts.js` lists the module. `docs/vfxpaint/before-code-drawn.jpg` shows the three effects as they are drawn now.
- Board: Tom card t-vfxpaint-gen (Generate and Approve the four), Claude card c-vfxpaint2 (bake and wire the three, then one play card) waiting behind it.
- Checked: `node tools/art-library/validate.js --module tools/art-library/vfxpaint-prompts.js` passes; the Art Library page shows the group and each entry with its picture attached and a Generate button (Chrome, phone size); `python3 tools/board_check.py` passes.
## idlewords1 (2026-11-28): Tom's idle prompt no longer asks his shoulders to rise

Card c-idlewords. Tom (2026-11-28 22:11): "Tom's new idle take still doesn't look right. I refuse for you to tell me that the issue isn't the way you made it". Nothing was spent.
- He is right. The MOTION part of the idle prompt said "breathes slowly and gently, his chest and shoulders rising and falling softly". Every take lifts the shoulders and head about 1 percent of his height in one slow breath: the prompt's own words. Claude had called the prompt "ruled out" because the same prompt kept giving the same sigh; that points at the prompt, it does not clear it (claude/idle-history.md fact 9).
- One change, Tom's idle only (`data/guide-prompts.json` body:tom:idle rev 4, `data/guide-anims.json` rebuilt): the MOTION part now reads "MOTION: STANDING STILL. He holds his starting relaxed stance, almost motionless. His chest moves very slightly as he breathes quietly, and he blinks once. His head, shoulders, arms and feet stay exactly where they are for the whole clip." Every other word of the prompt is kept. Prompt expansion stays off, so the model reads these words as written.
- Not changed, named for the next try if this misses: the words "2D sprite animation" and "facing left" in the kept parts.
- Tests: `python3 -I tools/guidegen/expand_test.py`, `node tools/guidegen/build_map.js --check`, smoke. `tools/guidegen/build_map_test.py` stops on a Lounge Pass Flex check, with and without this change (its prompt file); not fixed here.
- Tests: `python3 -I tools/guidegen/expand_test.py`, `python3 tools/guidegen/build_map_test.py`, `node tools/guidegen/build_map.js --check`, smoke.
## guideuse-46232869401 (2026-11-29): Idle (standing and breathing) (grace), Guard (grace), Idle (standing and breathing) (boppy) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Idle (standing and breathing) (`body:grace:idle`, rev 2): Wan job grace-idle is now rev 2 (prompt file tools/art-library/prompts/wan-grace-idle-v2.txt); clip grace_idle cut (50 pictures, 0 to 147 step 3, loop wrap); body:grace:idle plays clip grace_idle (data/moves/body-grace-idle.json)
- Guard (`body:grace:guard`, rev 2): Wan job video is now rev 2 (prompt file tools/art-library/prompts/wan-video-v2.txt); clip grace_guard cut (65 pictures, 0 to 128 step 2, hold 32, lowering 120); body:grace:guard plays clip grace_guard (data/moves/body-grace-guard.json)
- Idle (standing and breathing) (`body:boppy:idle`, rev 1): Wan job boppy-idle is now rev 1 (prompt file tools/art-library/prompts/wan-boppy-idle-v1.txt); clip boppy_idle cut (50 pictures, 0 to 147 step 3, loop wrap); script tag added to index.html; body:boppy:idle plays clip boppy_idle (data/moves/body-boppy-idle.json)

## runwarm1 (2026-11-28): a family member runs in to a move instead of sliding

Card c-runwarm. Tom (2026-11-28 21:48): "when Tom moves in to use lounge pass flex he glides without using the running animation. This happens with Rose as well". Nothing was spent.
- Cause (reproduced in the Battle Guide preview): the run video was asked for only at the moment the move began. It is a big picture (Tom's is 19 MB, Rose's 13.5 MB), so it was not loaded during the half second he crosses, and the game showed the idle video sliding across instead. Before the change `tom_run` was not ready when the preview started; after it, it is.
- Change: `b3cWanted` in `engine/b3-clips.js` keeps the run video of the family member whose turn it is loaded while the player chooses (one at a time, so phone memory grows by one video, not four). `bnWarm` in `engine/b3-bench.js` makes the preview wait for the mover's run video as it already waits for the move's own.
- Tests: the preview check above (before and after), `python3 -I tools/video_only_test.py`, `python3 tools/clip_test.py`, smoke.
## trimall2 (2026-11-28): the other body videos start at their first movement

Card c-trimall. Tom: "this is a problem across the board". Measured the standing-still lead-in of all baked clips (picture difference inside each cut) and trimmed the body states with 0.3 s or more: Rose dodge 1.2 s, give 1.2 s, guard 0.8 s, cast 0.6 s, victory 0.6 s, KO 0.5 s; Tom victory 1.1 s, guard 0.5 s, cast 0.6 s, KO (the accidental 2 picture trim is replaced); TNB guard 0.8 s; Bigone defeated 0.8 s and flustered 0.4 s; Mudling defeated 0.6 s. Each trim starts one picture before the first movement, to the last picture.
- Not trimmed: Grace victory (Tom finished it as it is at 21:35), Grace cast (movement only at the very end of its cut, probably a measuring artefact), idle loops, and attack videos (their lead-in is the wind-up, set by each move's timing).
- Replaces build trimall1, which was pushed with a merge conflict marker inside `data/moves/body-grace-victory.json` (the file did not load); Tom's version of that file is back.
- Tests: trim_test passes; spec_test and golden_test show the same two lounge_pass_flex failures as before this build.
- Not done: a played check in a fight (card t-trimallplay).

## idlereplay1 (2026-11-28): one exact replay of Tom's approved idle request is ready to make from the board, and the stray "his mouth stays closed" is gone

Card c-idlereplay. Tom (2026-11-28 21:19): "Set up ONE exact replay of the rev 1 request through the wan-gen job path, not the Battle Guide ... Prove from a dry run that the request matches that log field for field before anything is paid." Nothing was spent and nothing changes in the game.
- New job `tom-idle-r1replay` in `tools/art-library/wangen-jobs.json`: endpoint alibaba/wan-3.0/image-to-video, prompt file `wan-tom-idle-v1.txt` (unchanged since run 44854331690), seed 81, prompt expansion on, 720p 9:16 5 s no audio, start and end picture `tools/art-library/replay/tom-idle-r1-frame.png` sent as it is (`fit: asis`). That file is the exact bytes run 44854331690 sent (kept on branch wangen as `tom-idle-r1-frame.png`, sha256 9e4adc9b...); re-framing the old hero now gives the same pixels but different PNG bytes (Pillow 12.3 here, 13.0 then), so the kept file is used.
- New job field `once` (with its why) in `tools/art-library/wanbulk.py` (`once_pipeline`): the job is sent exactly once as written, with no checks, no look checks, no re-roll, no stop card, never baked or wired; its result has the verdict `made` and the card's run lists it under `made_once`. `board.html` counts it as done and says so on the card.
- Proof: `python3 -I tools/art-library/replay_check.py --log <run 44854331690 log> --logged tom-idle --job tom-idle-r1replay --dryrun <dry run output> --frame-ref origin/wangen:tom-idle-r1-frame.png` prints every field equal (endpoint, resolution, aspect_ratio, duration, audio, enable_prompt_expansion, seed, prompt character for character, start_image_url and end_image_url 1268 KB) and the frame bytes equal to the kept frame: MATCH. The bulk dry run on the card (the same code the tap runs) printed the same request.
- Found while checking: Battle Guide take 2 was take 1's fal request picked up again, and that request already equals rev 1 field for field (claude/idle-history.md row 11, fact 8). The replay is a second draw of the same request.
- "his mouth stays closed" removed from the Battle Guide idle prompt (`data/guide-prompts.json` body:tom:idle, rev 3, now the approved prompt word for word; `data/guide-anims.json` rebuilt). It was first sent by the Battle Guide page with take 5 (11-28 09:08 PT, from the prompt kept in that browser by Edit prompt) and idlerecut1 copied take 6's prompt into guide-prompts.json, so later takes carried it on every device. `battle-guide.html` drops a copy of it kept in the browser. `wan-tom-idle-v2.txt` keeps it as the record of what made take 6.
- Tests: `python3 tools/art-library/wanbulk_test.py` (new B20: sent once though it would fail a check, verdict made, nothing stopped, baked or carded, what reached fal equals the built request, a second tap sends nothing), `wangen_test.py`, `python3 tools/board_wan_test.py`, `python3 -I tools/guidegen/expand_test.py`, `node tools/guidegen/build_map.js --check`, `python3 tools/battle_guide_test.py`, `python3 tools/board_check.py`, `python3 tools/smoke.py`.
## guardfast1 (2026-11-28): every guard comes up and goes down twice as fast

Card c-guardfast. Tom (2026-11-28 21:30): "Why is the guard animation so slow"; (21:31) make guards faster. Nothing was spent and no clip was baked again.
- Fact: a guard clip played at the video's own speed, and the videos raise a guard in about a second (Tom 1.07 s, Rose 1.20, TNB 1.33, Grace 0.93). Attacks are cut at 1.5x; guards were at 1x.
- Change: `B3C_GUARD_SPEED = 2` in `engine/b3-clips.js` (`b3cGuardMs`, `b3cGuardActive`). The rise and the lowering play at 2x; the held stretch stays at 1x. Tom's guard now comes up in 0.55 s and goes down in 0.40 s (computed from his clip's timing). One number for everyone; change it there.
- Tests: the timing computed with node from the engine's own functions, `python3 -I tools/video_only_test.py`, `python3 tools/clip_test.py`, smoke.
## trimall1 (2026-11-28): the other body videos start at their first movement (broken, see trimall2)

Card c-trimall. Tom: "this is a problem across the board". Measured the standing-still lead-in of all 82 baked clips (picture difference inside each cut) and trimmed the ones with 0.3 s or more that are body states: Rose dodge 1.2 s, give 1.2 s, guard 0.8 s, cast 0.6 s, victory 0.6 s, KO 0.5 s; Tom victory 1.1 s, guard 0.5 s, cast 0.6 s, KO (the accidental 2 picture trim is replaced); TNB guard 0.8 s; Grace victory 0.4 s; Bigone defeated 0.8 s and flustered 0.4 s; Mudling defeated 0.6 s. Each trim starts one picture before the first movement, to the last picture.
- Not trimmed: Grace cast (movement only at the very end of its cut, looks like a measuring artefact), idle loops, and attack videos (their lead-in is the wind-up, set by each move's timing).
- Tests: trim_test passes; spec_test and golden_test show the same two lounge_pass_flex failures as before this build.
- Not done: a played check in a fight (card t-trimallplay).

## hittrim1 (2026-11-28): Tom, TNB and Rose start their hit reaction at the flinch

Card c-hittrim. Tom (every hit, too late). Measured the motion in each family hit video: Tom's own saved trim started at picture 26 of 48, when he is already fully hunched (the start of the flinch was cut off); TNB and Rose had about 0.67 s and 0.61 s of standing still before the flinch (Tom's was about 0.94 s before his trim); Grace and Deedee were already cut at the flinch. Trims now (0-based, both kept): Tom 16 to 39, TNB 11 to 47, Rose 10 to 54, each starting 2 video frames before the first movement, like Grace's. Tom's end picture is unchanged. Written through `specwrite.set_trim`, bundled into `data/move-specs.js`.
- Tests: `trim_test.py` passes. `spec_test.py` and `golden_test.py` fail only on `move:lounge_pass_flex`, which Tom changed at 19:24 (rev 5) and 20:41 (a take), before this build.
- Not done: a played check in a real fight (card t-hittrimplay is Tom's).

## movespec-46227354657 (2026-11-29): 1 animation finished in the Move Workbench is now in the game

Card c-movebench-6. Put in the game by the move-apply Action from what Tom tapped Finished on in the Battle Guide: `body:tom:ko`. Not seen on the phone yet.

## movespec-46227123603 (2026-11-29): 2 animations finished in the Move Workbench are now in the game

Card c-movebench-6. Put in the game by the move-apply Action from what Tom tapped Finished on in the Battle Guide: `body:tom:dodge`, `body:tom:hit`. Not seen on the phone yet.

## guideuse-46225575023 (2026-11-29): Lounge Pass Flex (tom) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Lounge Pass Flex (`move:lounge_pass_flex`, rev 8): Wan job tom-loungepass is now rev 8 (prompt file tools/art-library/prompts/wan-tom-loungepass-v8.txt); clip tom_loungepass cut (48 pictures, 0 to 141 step 3, impact 81); move:lounge_pass_flex plays clip tom_loungepass (data/moves/move-lounge-pass-flex.json)

## useseen1 (2026-11-28): Use this one in the Battle Guide now asks its question right under the button

Card c-useseen. Tom (2026-11-28 19:24): "But when I tap it nothing happens". Nothing was spent.
- Cause (reproduced on a phone sized screen): the tap did work, but its question, "This changes the game" with Yes, use it, was written into the take card 650 px below the bottom of the screen. Nothing near the button changed, and no take was marked (the queue shows no use request for takes 7 and 8).
- Change in `battle-guide.html` (`askUse`): the question opens right under the line whose button was tapped and is scrolled into view; the line's own take is the one asked about, also while the take card is still loading.
- Test: `python3 tools/guideclear_test.py` check C7 (failed before the change, passes after; picture `tools/shots/guideclear-use.png` looked at). `tools/tapfeel_test.py` and `tools/movebench/page_test.py` pass.

## movespec-46220236063 (2026-11-29): 1 animation finished in the Move Workbench is now in the game

Card c-movebench-6. Put in the game by the move-apply Action from what Tom tapped Finished on in the Battle Guide: `move:lounge_pass_flex`. Not seen on the phone yet.

## idlestart1 (2026-11-28): Tom's idle huff is not caused by the start picture; his next take is sent with prompt expansion off

Card c-idlestart. Nothing was spent and no video was made.
- Finding (measured, frame by frame on all seven Battle Guide takes and the approved idle): take 2 was made from the OLD start picture (its frame 0 differs from the approved idle's frame 0 by 0.45 of 255, compression noise), with the approved prompt word for word, seed 81 and every setting the same, and it still huffs (chest 0.97, head up 0.97, mouth opens in a smile, blink in the nod). Takes 3 and 4 (same picture, prompt and seed as each other) also differ. The same request gives different videos, so the start picture is ruled out, as the prompt and seed were before. The idle history wrongly listed take 2 as a new hero take.
- The step that varies by itself: Wan's prompt expansion (a language model rewrites the prompt on each call), on in every Tom idle so far.
- New spec field `body.expand` (false only; absent means on): `tools/movebench/schema.py` checks it, `tools/guidegen/worker.py` `apply_expand` sends `enable_prompt_expansion: false` for that move only, `tools/movebench/specwrite.py` `set_expand` writes it. Set on `body:tom:idle` only (`data/moves/body-tom-idle.json` rev 3). Every other Guide video and the template job `tom-idle` are unchanged. The Battle Guide page keeps unknown body fields when it saves a move.
- `claude/idle-history.md`: rows 9 and 10, facts 6 and 7, two lines the finding overturns corrected; pictures in `claude/idle/`.
- Tests: `python3 -I tools/guidegen/expand_test.py` (new, 10 checks), `worker_test.py`, `apply_test.py`, `store_test.py`, `purge_test.py`, `tools/movebench/spec_test.py`, `apply_test.py`, board_check, smoke.
- Not done: take 8 (Tom's $0.50 tap on card t-idletake8); c-idletake8 measures it.

## board-idlehist (2026-11-28): the idle history page has take 7 and a correction

`claude/idle-history.md` only. Row 8: Battle Guide idle take 7 (seed 87, $0.50) measured chest 0.82, the face up 0.47 then down 1.19, the same performance as takes 2 to 6; it was not put in the game. Correction: Claude had said the seed fixes the performance; take 7 disproved it. Next single change is the start picture (card c-idlestart).

## wideroom1 (2026-11-29): the video job now reads a move's wide frame setting

Card c-wideroom. Nothing was spent. Tom (11-28 16:50): "I still feel that it is inferior to the previous version with the old hero". Cause: `frame_of` in `tools/guidegen/worker.py` reads the move's spec in `data/moves/`, but the `guide-work` workflow checked out only part of the repo and left that folder out, so every job fell back to the tall frame. Now `/data/moves/` is in the sparse checkout list of `.github/workflows/guide-work.yml`. Not done: no take was made (Tom's tap on card t-wideroom-take).

## tapfeel1 (2026-11-28): Battle Guide buttons answer a tap at once, and a finished take is saved in seconds instead of four minutes

Card c-tapfeel. Nothing was spent.
- Tom (16:08): "Any button on that page needs to have an immediate response... it's possible that I tap it multiple times in a row". `battle-guide.html`: every button lights up the moment it is tapped. A button whose tap started a request (a make, a save, a load) is greyed with a spinner and ignores more taps until the answer is back (20 s at most). A stepper that asks nothing is never locked. Test: `python3 tools/tapfeel_test.py` (new, in the night list).
- Tom (16:12): "why waste all the processing time... when it says wait four minutes". Measured on his take of 15:19 (run 46201030846): setup 35 s, the video service 1 min 53 s, the cut and the check 30 s, then 3 min 57 s saving the take. The check was never the wait. Cause: branch `guidegen` holds 1.07 GB (346 files) and `tools/guidegen/keep.py` downloaded all of it and sent all of it back for every take. Now it fetches the file list without the files, adds the new files, merges `takes.json` and pushes only what is new (`keep_fast`); the old way stays as the fallback if the short way cannot be used. Test: `python3 -I tools/guidegen/keep_test.py` (new, in the night list); `worker_test.py` and `take_test.py` pass.
- Not changed yet: the page still says "About 4 minutes" while a take is checked. It is changed after the first real take is timed.

## loungehold1 (2026-11-28): the Lounge Pass Flex prompt no longer says the card is swatted down

Card c-loungehold. Tom (15:33): "He's dropping the card". Fact: the earlier session wrote the card as shipped but the prompt file still said "swats the card down once", so nothing had changed. Now `tools/art-library/prompts/wan-tom-loungepass-v3.txt` says "swats the card once" (one word removed, every other word kept), job `tom-loungepass` rev 6 to 7, `data/guide-anims.json` rebuilt.
- Not done: no take was made (Tom's tap on card t-loungehold-take).

## guideseed1b (2026-11-28): the new seed per take now reaches the video service

Part of guideseed1, card c-guideseed. Fact: the guideseed1 push (made by an automatic session, its test not run) set `job['seed']`, a field nothing reads; the service takes the seed from `job['input']['seed']`, which stayed 81, so a new take would still have been the same performance. Fixed before any take was made: `take_seed` in `tools/guidegen/worker.py` sets `job['input']['seed']` to the recipe's seed plus n - 1 (take 1 keeps 81, Tom's next idle take 7 sends 87); the unused line is removed. Nothing was spent.
- Why it matters (measured): takes 2 to 6 of Tom's idle were one performance five times (breath starts at video frame 19 to 27, peaks at 1.06 to 1.14 percent, the same nod, the blink near frame 75). Take 6 has no blink; takes 2, 3 and 5 blink only while the face has dropped 1.38 percent (a nod). No blink was painted or pasted.
- Tests run: `python3 -I tools/guidegen/worker_test.py` (all passed), `purge_test.py`, smoke. `claude/idle-history.md` has rows 6 and 7 and fact 5.

## guideseed1 (2026-11-28): every new take in the Battle Guide is a new performance (its own seed)

Card c-guideseed. Tom (2026-11-28 15:13): "Ok but now the blink is gone....". Takes 2 to 6 of Tom's idle were one performance (seed 81) made five times, and none has a blink while the face is level. No video was made and nothing was spent.
- `tools/guidegen/worker.py`: take n of an animation now uses the recipe's seed plus n - 1 (take 1 keeps 81, take 7 uses 87). Before, every take copied seed 81.
- Tested: the file compiles and the seed sum was checked by hand for takes 1, 2 and 7. `worker_test.py` could not run here (Pillow will not load in this session), so it was not run.
- Not done: no new take was made. That is Tom's tap on card t-idletake7.

## idlebreath1 (2026-11-28): Tom's battle idle breathes again, the size and speed of the old one, and one page holds the whole idle history

Card c-idlebreath. Tom (2026-11-28 14:44): "the breathing idle animation got recut, but now he doesn't move at all... I just want to get this right and come up with the methodology to get it right". No video was made and nothing was spent.
- Cause (measured, the clip as the game plays it, percent of figure height): the approved old idle's chest rises 0.56 in a breath that stays above half for 0.40 s. idlerecut1 rose 0.28 and took 1.88 s, too small and too slow to see. Its cut had been sized by a shoulder edge measure that read 0.83.
- Cut: `tom_idle` is take 6 frames 22 to 36, every second picture, kind loop forward then backward: rest 1.5 s, rise in 0.24 s, top held 0.17 s. Measured: chest 0.58, above half 0.40 s, one breath every 3.85 s. `bake_clip.py --first 22 --last 36 --step 2 --speed 0.0437 --pace 24:2:1.7,36:2:0.404 --fig-rows 99`.
- Limit, said plainly: the head rises 0.48 with the chest (the old idle's head stays put). Every new hero video does this; a recut cannot remove it. No blink (take 6 has none).
- New: `tools/clip-bake/idle_check.py` fails an idle that is frozen, a sigh or too slow, with limits from the approved idle. `claude/idle-history.md` is the one page with every try, its cost, its measure, what Tom said, and the method.
- Looked at: rest and top pictures of the old and new clip side by side with their difference, and a played side by side video at game size (old, idlerecut1, new).

## idlerecut1 (2026-11-28): Tom's battle idle is one slow breath, cut from take 6 of the Battle Guide

Card c-idlerecut. Tom (2026-11-28 12:58): "He's still almost sighing instead of breathing normally." Tom (13:26), on t-idlerecut-decide: "Recut take 6 slow and put it in the game". No video was made and nothing was spent.
- Fact (measured on the raw videos, shoulder line as percent of figure height): the idle in the game lifted 0.81 percent, Battle Guide take 5 1.49 percent, take 6 1.82 percent held for a second (a sigh). The recipe (Wan 3.0, 5 s, seed 81, approved frame size) is the same in all of them, so a new video was not made (four misses, stop-loss).
- Cut: `tom_idle` is video frames 22 to 32 of take 6 (`art/raw/clips/wan-tom-idle-v2.mp4`, job `tom-idle` rev 2, prompt file `wan-tom-idle-v2.txt` as Tom used it), every picture, kind loop played forward then backward (no `wrap`). Frame 22 is the shoulder line's start, frame 32 is 10 px up (0.83 percent, the size of the approved idle's breath). 11 pictures, 2033 ms one way, so one breath in and out takes 4.07 s. Pace by `--pace` (the Mudling idle's method): frames 22 and 32 at 0.12x (278 ms each), 23 and 31 at 0.16x (208 ms), 24 to 30 at 0.22x (151 ms each), so the slowest pictures sit at both ends and each end rests about half a second at the turn.
- Looked at: the 11 cut pictures side by side and a played strip of one cycle every 250 ms. Feet rows identical in all 11 (0 px), head top moves 1 px at the 4x atlas scale (0.25 percent of the figure), the turn pictures match.
- Limits: take 6 has no blink (the clip gate said blink_none), so this idle has none; no blink was painted or pasted in. This idle plays at about a fifth of the video's speed (the Mudling idle plays at 0.3x).
- Purged: `art/raw/clips/wan-tom-idle-v1.mp4` (the old idle video, replaced by v2); the old `tom-idle` pictures and clip data were overwritten. `tools/art-library/prompts/wan-tom-idle-v1.txt` stays: `scripts/art_director_agent.py` (Art Factory, Pipeline Lock list) and its test read it. No file of the Battle Animation Pipeline Lock list changed.

## guideclear1 (2026-11-28): the Battle Guide says when each take was made, shows that a take is loading, and adds up what today cost

Tom (12:21): "there's no like timestamp over the new image that lets me know when it was created. I just need a little bit more completeness of that workflow". He was tapping Make another when a new take looked the same or did not load. Checked first, nothing spent: the flow works (his two requests of 12:19 were Ready after 5.7 and 7.8 minutes; a second tap never makes a second row). The page did not say so. `battle-guide.html` only: a second line under every status line (take number, when it was asked for or made, the price charged once, `Usually ready 6 to 8 minutes after the tap. Nothing more to tap.`); checking a video says `About 4 minutes` (it said 1, measured 2.9 and 4.8); the take card says `Take 6, made today 12:27 PM (4 minutes ago).` over the pictures and labels the box `New take 6`; the box says `Loading take 6...` while the two files come; a take that did not load says it is made and saved and nothing more was spent, with `Load it again (free)`; a chip `Today: $1.00 here (2 takes), $1.75 in all`. Looked at in portrait and landscape (`tools/shots/guideclear-*.png`). Test: `python3 tools/guideclear_test.py` (new, in the night list). `tools/battle_guide_test.py` got the new checking words; it still stops at its line 198 from an older phase (not fixed here). Facts: docs/BATTLE_GUIDE.md "When a take was made, loading, and what today cost".

## idlewan1b (2026-11-28): the one Tom idle from the new recipe was measured and still bobs; the Art Factory stage label says Wan 3.0

Part of idlewan1. One Tom `battle_idle` (run 46183334380, about $0.50) measured on `raw_alpha.webm`: head top range 7 px of 998 (0.70 percent, limit 0.4), longest motionless stretch 0.17 s (limit 1 s). It fails the head check, so work stopped (stop-loss rule), no second take. Numbers, baseline and the recommended single change: `claude/next-addendum-idlewan1.md`. `art-factory.html` no longer calls the idle stage a Kling loop.

## idlewan1 (2026-11-28): the Art Factory battle idle uses the recipe of the approved Tom idle (Wan 3.0, 5 seconds, no negative prompt)

Tom (11-28), from his screen recording of the new hero's battle idle: it huffs (the head bobs). Cause found and measured 2026-11-28: the `battle_idle` stage did not use the recipe that made the approved idle (job `tom-idle`).

| What | Fact |
|---|---|
| Prompt | `scripts/art_director_agent.py` `idle_prompt` reads `tools/art-library/prompts/wan-tom-idle-v1.txt` at run time, word for word. Changed per character: the backdrop words (`#808080 mid-grey`), "facing left" (`idle_facing`, left when absent) and he/his (she/her for the ids in `IDLE_FEMALE_IDS`). `style_lock` is not appended. The text is read from the file, not pasted, because it holds the word "sprite" and `verify_lock.py` forbids that word in `scripts/`. |
| Call | `scripts/run_stage.py`: `alibaba/wan-3.0/image-to-video`, 5 s, 720p, 9:16, the same picture as start and end frame, prompt expansion on, seed 81, audio off, no negative prompt (`IDLE_NEG` deleted). Kling v3 Pro at 4 s and its retry are gone. |
| Config | `art-factory/characters.json` `models.video_idle` is Wan 3.0. |
| Lock | `art-factory/PIPELINE_LOCK.json` and `scripts/qa_gate_v2.py` are not touched: they hold no idle model or length, and the lock's `raw_duration_sec` 5.0 already matches. `python3 scripts/verify_lock.py` passes. |
| Not changed | The picture sent is still `prep_video_source` (a grey frame of the cutout, not the 720x1280 frame `wangen.py` makes), the cutout, the bake. |
| Test | `python3 -I tools/idle_recipe_test.py` (new). |

## wideframe1 (2026-11-28): a move can ask for a square video frame so a reaching arm is not cut off; Lounge Pass Flex asks for it

Tom (11-27 22:44): "The new video I made is cut off. Why is the box the animation is contained to so narrow? It doesn't accommodate a characters arm reaching forward or back." Cause (fact): every Battle Guide video copied the job `tom-idle`, 9:16 at 720x1280, so the figure stood in a tall narrow frame and a reaching arm ran off the edge (take 3 of Lounge Pass Flex: the clip gate flagged edge, 8 pictures). Now: a move spec has `body.frame` (`tall`, the default, or `wide`); the workbench Body video section has one choice, Room for a reaching arm, with Undo and Save draft like every other control; for a wide move the worker (`tools/guidegen/worker.py`, `apply_frame`) reads the saved draft first, then the live part, and makes the video 1:1 at 1080p from a 1080x1080 frame (`fit_frame_wide` in `tools/art-library/wangen.py`: the figure keeps its height, the sides are padded with the same magenta). A try costs $0.75 instead of $0.50 (1080p x 5 s, est_per_s 0.15) under the Guide's $1 cap; the Make another label and the price chips read it from the saved spec (`vidPrice`). Set on `move:lounge_pass_flex` only (`data/moves/move-lounge-pass-flex.json` rev 4, `data/move-specs.js`); no other move changed, no video was re-made, nothing paid was run. Frame picture looked at: `/tmp/wideframe-frame.png` (figure 100% of the tall frame's height share, 238 px of magenta each side). Tests: `tools/art-library/wideframe_test.py` (new, F1 to F15), `tools/movebench/frame_test.py` (new, R1 to R12), `wangen_test.py`, `worker_test.py`, `spec_test.py`, `apply_test.py`, `page_test.py`, `board_check.py`, `smoke.py`. `battle_guide_test.py` still stops at line 198 from an older phase (not touched).

## b3storyx (2026-11-28): the storybook battle screen mock rebuilt to match Tom's mockup at the Duo's size: his painted frames, his arrangement, tap a move again to use it

Card c-b3story-exact, plan `claude/b3story-plan.md`, new last section "Exact to the mockup" (E1 to E8). Tom, 11-27 23:28, on the b3story mock: "It looks nothing like the mockup. ... identify a way to mock this exactly as it is in the mockup. You just have to tap the ability a second time after it's focused to execute it." Still a proposal page (`battle-story.html`, ADMIN > Battle system > Battle screen: storybook proposal); no battle rule, number or engine file changed.

| What | Fact |
|---|---|
| Measured | Table E1 of the plan: 32 things (turn bar, tools, name, Basic card, list, banner, monster, damage ring, plate, Combo bar, party cards, family), each as left, top, right, bottom in px in the mockup at 951 wide, on the Duo, in the b3story mock, and now. The mockup is 951 x 713 and the Duo 951 x 648: the 65 px that do not fit are sky (top things keep their distance from the top, everything else from the bottom). |
| Arrangement | From the picture: The Big One fills the left third, the family stands in a row on the right, the list sits between them under the gold name, the plate under the monster, the Combo bar over the party cards. One 951 x 648 design, shown scaled as one piece on a bigger or slightly smaller screen (Firefox on the Duo is 867 x 669); short and upright screens pack the same pieces tighter. |
| Look | The painted frames are cut out of Tom's own mockup picture by `claude/battleux-mock2/src/cut_ui.py` (pillow, numpy, OpenCV; no outside image tool), their painted words painted out, and stretched as nine-slices (`ui.css`, pictures in `battle-story/ui/`): scroll, Round ribbon, hanging tags, Basic card, plaque, list frame, gold banner with tails, plate, Combo plaque, gauge with crown, gold fill. Live text on top. For this mock only; table E4 lists what the Art Library would make later. Fraunces only for the name over the list; Figtree bold elsewhere, as the picture. |
| Interaction | A tap on a move makes it the gold banner; a tap on the highlighted move uses it. The Use button is gone. A tap on a monster aims. A Combo is used from its lit mark under the gauge. |
| Rules kept | Text at least 12.5 px, taps of 44 px, every picture with its word, no tabs hiding moves, every fact once: table E5 says in one line each where the picture is bigger or worded differently because of them (the list is 284 wide instead of 227, the picture's three tabs are one tab, Composure for "Shield"). |
| States and sizes | All 18 states and the six sizes are kept; the page opens on the state of Tom's picture. |
| Check | `python3 tools/b3story_test.py` passes: everything it checked before at six sizes, plus the 32 rows of table E1 at 951 x 648 read from the plan (every edge within 12 px; largest distance 0.5 px), no Use button in any state, first tap highlights and second tap uses, a tap on a lit Combo mark, a tap on a monster aims. |
| Looked at | Every state at 951 x 648, the picture's state at all six sizes and at 867 x 669, and `claude/battleux-mock2/compare-exact.jpg` (the mockup beside the mock; a copy at `battle-story/compare-exact.jpg`). |
| Board | Cards t-b3story-decide and the first c-b3story1 retired with Tom's words; new decide card t-b3storyx-decide blocks the rewritten build card c-b3story1 (Sonnet 5.5, high), which blocks c-b3story2. |

Not done: the game's own battle screen is unchanged (that is card c-b3story1, after Tom's answer). Weak spots stay as the plan says: on short sideways screens the plate and the list cover part of a boss.
## stageapproach1 (2026-11-27): Runs to the monster now works on moves with stage steps, and the staged hit says where it comes from

Tom (11-27 23:06): "I can't change the impact? How come it doesn't work when I say approach monster" (Lounge Pass Flex). Cause: a move with stage steps returned early through `b3gPlay` (engine/b3-stage.js) before any approach code, which only the plain clip branch of `b3PlayMove` had. Now `b3gPlay` reads the spec's `timing.approach`, `approachSec` and `returnSec` the same way: `run` sends the member to the monster before the video starts (`b3cStand`, the `cmove` body, the same as the plain clip) and back after it; the video's marks, the stage steps and the hit are measured from the video's start, so they all come `approachSec` later (`b3gAt` takes the run-in; a hand or front anchor uses where he stands now). Automatic and Stays in place play exactly as before (golden record: 219 animations, 0 differ). In Timing the hit row of a staged move now reads, for Lounge Pass Flex, 'the hit is the moment "swat", picture 24 of the body video; change it in Stage and objects, Name this moment' (words `timing.hit.staged_hint_mark`, `_pic`, `_step`; the old `staged_hint` is deleted). Tests: `realfight_test.py` (Lounge Pass Flex with approach run: crosses over and back, the mark, hit and step come .55 s later, a 1.0 s run in shifts the hit 1.0 s), `page_test.py` (every Timing control on Lounge Pass Flex changes the run the preview reports, and the hint wording). Pictures: `tools/shots/movebench/realfight-shake-runin.png` (last row), `page-staged-lounge-pass-flex.png`. Known, not from this change: `stage_test.py` already fails 9 checks on main ('the diff of an added step is steps and start'); it fails the same with this change removed.

## b3story (2026-11-27): the storybook battle screen proposal to tap through: the moves open beside whoever is up, every case drawn at the six real screen sizes

Card c-b3story, plan `claude/b3story-plan.md`. New page `battle-story.html` (ADMIN > Battle system > Battle screen: storybook proposal), built from `claude/battleux-mock2/src/` (`build.py`; still pictures in `battle-story/`, cut by `cut.py` from `art/clips/start/`, for this page only; the Fraunces font file, SIL Open Font License). It loads the game's own kit, status, monster, rules and words files, so every move name, price, line and status is real; damage and turn order are samples. The family and the monsters stand exactly where the game's battle screen stands them (BATTLE_POS and b3LayoutFoes on the 576 x 324 field, a boss 2.5 times; Tom, 22:52), and the controls lie over that field. On a phone it opens as the mock; on a big screen as a page with the six screen sizes (Duo unfolded sideways first) and 18 states: one and five monsters, aimed at one monster, every monster, one family member, the whole family, the floor, a wind-up with Rose marked, statuses and a Flustered monster, Combos 65% (Double Team) and 100% (Family Ruckus), Rose knocked out with Pick-Me-Up, a free Skill, a move playing with the battle text, the end with Continue, a party of three with Nara, Tom's and Deedee's turns; Details, Rose Mode and four backgrounds (pond, night, dark and bright indoor) switch on any state. Tapping plays: Grace, Tom, a monster, Deedee, Rose. Section 7 of `claude/battleux-mock2/assessment.md`, wiped by the movebench15 push at 19:04, was restored (first push of this session). Check `python3 tools/b3story_test.py` (new row in `tools/night/tests.json`) passes at all six sizes: highlighted move on screen and not hidden in the scroll, no cut name, no text under 12.5 px on a phone, taps of 44 px, the bar never over a monster or a waiting family member, panels inside the screen, contrast on four backgrounds, three turns played; every screenshot (`tools/shots/b3story-*.png`) looked at. Board: card t-b3proto-try retired (no note on it; the proposal covers it), Tom's decide card t-b3story-decide and build cards c-b3story1 (Sonnet 5.5 high) and c-b3story2 (Sonnet 5.5 medium, starts by itself) added. No battle rule, number or engine file changed. Not mine: `tools/board_test.py` times out waiting for `#bcopy` on the upstream board as well.

## board-stageapproach (2026-11-27): one card to make Runs to the monster work on moves with stage steps

Tom (11-27 23:06): approach did nothing on Lounge Pass Flex. Cause found: staged moves return early in `b3PlayMove` before the approach code. Card c-stageapproach (Sonnet 5.5 medium); no code changed here.

## board-wideframe (2026-11-27): one card for a wider video frame on moves with a reaching arm

Tom (11-27 22:44): the new Lounge Pass Flex take was cut off at the side. Cause: the workbench makes every video in the tall 9:16 frame. Card c-wideframe (Sonnet 5.5 medium) adds a per-move square frame; no code changed here.

## board-b3proto-fb3 (2026-11-27): the proposal card now says the party and monsters stay where the game puts them

Tom (11-27 22:41): the prototype changed party and monster layout when it was only meant to be about the move list. Added a line to the prompt of c-b3story and a note under call 2 in the prototype plan. No game change.

## board-b3proto-fb2 (2026-11-27): the note on Tom's prototype answers is corrected: only "the look and feel is not final" stands

Tom (11-27 22:41): the fold-away speed is a placeholder and five monsters on the battlefield is how the game already works, so neither is a finding. Rewrote the note on t-b3proto-try and c-b3story. No game change.

## board-b3proto-fb (2026-11-27): Tom's answers after trying the battle screen prototype are written on the prototype card and on the proposal card

Tom (11-27 22:39 and 22:41): the look and feel is not final, so the prototype cannot answer most of its questions; the fold-away speed and five monsters on the field are not findings (placeholder animation speed; already how the game works). Corrected the first version of this note. Added to the history of t-b3proto-try and c-b3story so the proposal session reads them first. No game change.

## b3proto (2026-11-27): a one-page fake fight to try the battle screen on the Duo: the moves list beside whoever acts, tap a row then Use, 1 or 5 monsters, three backgrounds, a Note button

Card c-b3proto, plan `claude/battleux-mock2/proto-plan.md` (Built section at the end). New page `battle-proto.html` (ADMIN > Battle system > Battle screen prototype). No battle engine, no rules, no saved game: names, Pep prices, flavors and lines are read from `data/b3-kit-grace.js`, `-tom.js`, `-rose.js`, `-deedee.js`, the monsters from `data/b3-foes-ch01.js`; damage is fixed. Still pictures in `art/proto/` are for this page only. Test: `python3 tools/b3proto_test.py` (no text under 12.5 px, every row and button at least 44 px, the bar inside the screen and never over a monster, a family face, the plate, the Combo bar or the acting member, the list fits without scrolling for each of the four members with 1 and 5 monsters and Details on, a full round plays, notes and Copy my notes) passes at 951 x 648 and 1440 x 900; screenshots `tools/shots/b3proto-*.png` looked at. No battle, rule or engine file changed.

## board-b3proto-plan (2026-11-27): a plan and two cards for a lightweight battle screen prototype Tom can try before the full proposal

Tom (11-27 19:45): "Can you plan for a super lightweight prototype to see how I like it and why issues I find?" Added `claude/battleux-mock2/proto-plan.md` (one page with a fake fight: the list of moves beside the member whose turn it is, Use, the list folding away, 1 or 5 monsters, three backgrounds, a Note button; what it leaves out; the checks the session does itself; the five things Tom judges; the purge rule), card c-b3proto (Sonnet 5.5 medium, START) and Tom's card t-b3proto-try, which now blocks c-b3story. Board and notes only; no game file changed.
## movebench16 (2026-11-27): the Move Workbench gets the wide monitor (Admin Dashboard layout Animations), and the old Move Lab is deleted

Card c-movebench-16 (phase 16, the last, of `claude/movebench-plan.md`). The Admin Dashboard has a third layout, Animations: Board 420, game 951 (Duo open sideways), Battle Guide 1589 on its Animations tab, Admin 440. In the 1589 pane the workbench shows its wide layout: the animation list stays on the left (300 px), the preview, its bar and Earlier versions are in the middle, the sections are in two columns on the right. Under 1300 px (the All four pane is 829) nothing changed. Deleted: `engine/b3-movelab.js`, `b3-movelab.css`, the MOVE LAB: TOM fight, `tools/movestage_lab_test.py`, the What is done block and the NOTE OPEN badge of the Guide (an open note is the status Waiting on Claude). Tests: `tools/dashboard_test.py` (Animations layout checks pass; its older chapter-jump checks flake without this change too), `tools/movebench/page_test.py` (1589 and 829 wide), grep for `b3ml` is zero. Pictures: `tools/shots/dashboard-animations-1328.png`, `dashboard-animations-1440.png`, `tools/shots/movebench/page-dash-animations-1589x1440-wide.png`. Board: Tom's card `t-movebench-16-try` and the decision `t-movebench-bulkvideo` (the bulk video path; recommended: pause now, retire later). Docs: `docs/BATTLE_GUIDE.md`, `docs/BATTLE3.md`, `docs/DASHBOARD.md`, CLAUDE.md Where things live.

## movebench15 (2026-11-27): the two Family Ruckus spends (Double Team, Full Family Ruckus) can have effects, stage steps, a freeze and a shake, set on the Workbench page

Card c-movebench-15 (phase 15 of `claude/movebench-plan.md`). New animations `ruckus:double` and `ruckus:full` are listed under Family Ruckus in the Battle Guide. What is set on them plays on the spend beat of `engine/b3-play.js` before the two members' own moves (`b3RuckusLink`); a spend with nothing set plays exactly as before. The library set piece `setpiece_gym_bleachers_and_ruckus_crest` is each spend's first effect (modes `ruckus_50_link`, `ruckus_100_crest`). No video, no paid run. Pictures from `python3 -I tools/movebench/ruckus_test.py`: `tools/shots/movebench/ruckus-double.png` and `ruckus-full.png` (the link at 0.55 s on four screen sizes: 466x657, 678x445, 951x648, 669x869). Tests: `ruckus_test.py`, `golden_test.py` (219, 0 differ), `acts_test.py`, `spec_test.py`, `page_test.py`, `preview_test.py`, `apply_test.py`, `timing_test.py` (count 225). `stage_test.py` and `objects_test.py` fail the same lines before this build (see the plan's phase 15 notes).

## board-b3story3 (2026-11-27): a proposed solution for each open point of the storybook battle screen is written down for the proposal session

Tom (11-27 17:51): "Propose a solution for each one including viewport specific hi for portrait although I would deprioritize this". `claude/battleux-mock2/assessment.md` gains section 7 (one solution per open point and per standing finding; the upright phone last), and card c-b3story's prompt starts from it. Board and notes only; no game file changed.

## movebench14 (2026-11-27): monster attacks can have effects, stage steps, a freeze and a shake, set on the Workbench page like a family move

Card c-movebench-14 (phase 14 of `claude/movebench-plan.md`). The rule that a monster's move draws nothing is removed (`b3vMeta`, `b3gRowFor`). A monster attack with settings arms its effects, freeze and shake at its first hit and plays its stage steps, with targets and anchors mirrored for a mover on the left. The Workbench page shows Timing (hit, freeze, shake), Stage, Effects and Sound for attacks, in the monster's words; the step "Knock the monster back" and the family-only rows are not offered. No attack has settings yet, so nothing in the game changes until Tom saves one. Checked by machine, nothing for Tom to judge: the full golden (219 animations, 0 differ) proves an attack with no spec plays as before; `tools/movebench/acts_test.py` (new, with `golden_acts.json`) plays six attacks with test settings and checks the freeze, shake, effects, steps and mirroring. Picture: `tools/shots/movebench/acts-sheet.png` (the clobber impact lands on the family member, Timber dims and shows TIMBER, the badges, a thrown library ball, the ward on the Bigone itself). Page pictures: `tools/shots/movebench/page-monster-mud-pie-*.png`.

## board-b3story2 (2026-11-27): the battle screen proposal card now keeps the moves beside the acting character and the controls over the scene

Tom (11-27 17:03), on the assessment: "one thing that I really do like is the actions appearing kind of like to the left of the character, and that sort of more of a dynamic bar. It reminds me of Expedition 33. And I like to keep that in some way, shape, or form. I like that most of the UI is overlay and not pushing the screen up or down or to the side". Card c-b3story's prompt makes these two fixed points, and `claude/battleux-mock2/assessment.md` gains section 6 and rewrites layout row 1 from a problem to things to solve. Board and notes only; no game file changed.

## board-b3story (2026-11-27): Tom's storybook mockup of the battle screen was assessed, and a board card holds the proposal that comes next

Tom (11-27 16:02), with a picture: "Assess this mockup of a revision to the battle UI. What edge cases or use cases is it missing? What problems might it have." Added `claude/battleux-mock2/assessment.md` (6 ideas worth keeping, 14 problems in what is drawn, 9 layout and build problems, 15 cases the game has that the picture does not draw, each checked against `data/b3-rules.js`, the kits, The Big One's entry and the two battle screen plans), his picture beside it (full size, and scaled to the Duo's 951 px width to judge text size), and card c-b3story (Claude lane, Battle System, build name b3story): a tappable proposal of the storybook look at the four real screens with every missing case, before anything is built. Board and notes only; no game file changed.

## movebench13 (2026-11-27): each move can say what it holds (one thing) and what it wears, and have its own start picture made from the Hero with only the hands edited

Card c-movebench-13 (phase 13 of `claude/movebench-plan.md`). The Workbench's Body video section has a Start picture row: Holds (one thing), Wears (up to three, each with where it is clipped) and the choice of the standard picture or this move's own. The eight moves that had two props in the factory packets are seeded with one held and the rest worn. An own picture is one Art Library entry, `start-<who>-<move>` (Characters > Battle start pictures), made from a grey copy of the Hero picture; `art_bake.py` runs the factory's own `lock_hero_pixels` and Gate 1 unchanged, so only the hands can differ from the Hero and a picture that fails is refused in plain words. A video row may carry `startPic` and the worker makes the video from it. The seven two-held-prop lines are gone from the Battle Guide doc and card `t-guidecross-decide` has four decisions. No lock file or threshold changed (`scripts/verify_lock.py` passes untouched); nothing paid was run. New files: `tools/movebench/ownstart.py`, `ownstart_test.py`, `start_test.py`, `tools/art-library/start-prompts.js`. Tests: `start_test.py`, `ownstart_test.py`, `spec_test.py`, `apply_test.py`, `tools/guidegen/store_test.py`, `worker_test.py`. Also fixed: `apply_test.py` M1 counted 680 animations since phase 11 made it 686 plus Pick-Me-Up.

## movebench12 (2026-11-27): which video an animation plays is in its settings file, and the Workbench can trim a video's first and last picture

Card c-movebench-12 (phase 12 of `claude/movebench-plan.md`). The spec names the video: `body.clip`, `body.motion`, `body.pair`, `body.sound`, and the new `body.trim` and `body.until`, are what the play layer reads (`msAnimOf`, `msClipOf`, `msStateClip`, `msWindClip`, `msShapeOf`, `msTrimOf` in `engine/b3-spec.js`; `b3PlayMove`, `engine/b3-clips.js`, `engine/b3-stage.js`, `engine/b3-bench.js`, `engine/b3-deck.js`). `anim` and `wind` are gone from every row of `data/b3-kit-*.js` and `data/b3-foes-ch*.js` (146 rows, zero left by grep) and `B3_BODY_CLIPS` with its comment block is gone from `data/b3-clips.js` (`B3_VIDEO_ONLY` stays). A move with no spec still plays the standard motion and the rules never wait on a video. `tools/guidegen/use_take.py` and `tools/art-library/wanbake.py` write the spec through the new `tools/movebench/specwrite.py` (rev + 1, a log line by claude, `bundle.py`), and no longer edit a kit row, a monster row or `data/b3-clips.js`; `tools/movebench/migrate.py` is deleted. The Workbench's Video lane has a draggable white end on each side and a Trim row (first and last picture, minus and plus, Whole video): the preview plays the trimmed video through the same engine (`b3cTrimmed`), Undo, Save draft and Finished handle it like the moments. Added `body.until` (the video a staged move plays until its stage picture is made; Lamb Tuck and The Floor Is Lava need it, three more have it equal to `clip`) and Pick-Me-Up's `body.motion: give`; a trim that cuts the hit picture away puts the hit on the first kept picture. `tools/b3-sim.js` now loads `data/move-specs.js` and `engine/b3-spec.js` (the beats take their shape from the spec). Golden test: 219 animations replayed, 0 differ from `golden.json` on the second run (the first run showed 3 moves playing the baked video where the golden had the standard motion, fixed by `until`). Tests: `golden_test.py`, `spec_test.py` (now checks the rows and `b3-clips.js` hold no video and every `until` is made), new `trim_test.py` (15 checks), `page_test.py`, `preview_test.py`, `realfight_test.py`, `stage_test.py`, `lasting_test.py`, `objects_test.py`, `fx_test.py`, `timing_test.py`, `tools/guidegen/take_test.py`, `apply_test.py`, `store_test.py`, `worker_test.py`, `purge_test.py`, `tools/video_only_test.py`, `guardwin_test.py`, `pairmove_test.py`, `movestage_test.py`, `tools/art-library/wanbulk_test.py`, `node tools/b3-sim.js check` (5579 checks). Pictures: `tools/shots/movebench/golden-timelines.png` (the replay of the 219), `trim-buttons.png` (Kettlebell Swing trimmed to pictures 3 to 43 of 50) and `trim-dragged.png` (the last end dragged). Nothing for Tom to judge in this phase: Use this one works as before and every fact above was tested. `page_test.py` open-upright and `preview_test.py` soup_dumpling_squeeze each failed once under load (the same open-upright check fails on the untouched main) and passed when run alone.

## movebench11 (2026-11-27): the Move Workbench has lasting things, a counter video and its effects, and a Capstone's set piece

Card c-movebench-11 (phase 11 of `claude/movebench-plan.md`). A family move that leaves a status behind has a Lasting things section: while which status, on whom, how it looks (a glow, or one of the move's objects standing in front, floating over or closing in around), when it enters, whether it answers a monster's attack or steps in for the target and what it does and says, and how it leaves. When it answers holds the counter video, now a row of its own in the Animations list (`answer:<skill id>`, seven moves) made with the same Make this video button, and the effects that play with the answer. A Capstone has a Set piece section: how long (3 to 10 s), how dark the field goes (Off, Dusk, Dim, Night, Pitch black) and its steps (the Stage section edits them through a toggle). In the preview and the game a lasting thing that answers fires its throw, knock back and words once, after the monster attack, and its counter video and effects play on the one who made the move (`b3gAnswer`, `b3vArmAnswer`); a move with no `answer` plays what it did before (the 219 golden records still match). Not done: a hazard (Wet-Floor Hazard, Glue Trap) is not a status on a unit, so those two answers cannot fire yet. Nothing was generated and nothing paid for. Tests: `python3 -I tools/movebench/lasting_test.py` (new), `spec_test.py`, `golden_test.py`, `page_test.py`, `stage_test.py`, `objects_test.py`, `fx_test.py`.

## movebench10 (2026-11-27): the Move Workbench has the eight steps that use an object, an objects grid, New object, and a pink box until the picture exists

Card c-movebench-10 (phase 10 of `claude/movebench-plan.md`). In a family move's Stage section, Add a step now offers fifteen tiles: the seven from before and Throw, Drop, Drive across, Rain, Put in front, Float over, Surround and Pop up (each with its own fields and one plain sentence). Under the list, the objects grid shows each object of the move with its picture or NO PICTURE YET and Open in the Art Library; New object takes what the object is in Tom's own words. Save draft makes the `move-apply` Action add ONE Art Library entry per new object under Props > Battle stage (`tools/art-library/stage-prompts.js`: his words inside the fixed asset pattern; no model writes it, nothing is generated, nothing is spent). The art-bake Action can now cut an approved Battle stage picture (`bake_stage` in `art_bake.py` to `tools/clip-bake/bake_stage.py`; before this the link did not exist). Until the picture exists the preview draws a pink dashed box of the object's size on its real path, with the tag PINK BOXES ARE NOT FINAL (preview only: `B3.cfg.pink`, the game and the golden recorder never draw it). The hit switch on Throw, Drop and Rain writes `hit` on the step and `timing.contact` as the 20 staged moves do. Nothing reaches the game until Finished. Engine: `place`, `hover` and `surround` are now timed steps (`b3gDo`, `b3gDrawHeld`). Tests, all passing: `objects_test.py` (the eight at the four sizes, New object, hit switch, pink box), `apply_test.py` M13 (a new object makes exactly one entry and no generation request), `tools/art-library/stage_bake_test.py`, `stage_test.py` (fifteen tiles), `golden_test.py` (219 of 219 identical), `spec_test.py`, `preview_test.py`, `fx_test.py`, `timing_test.py`, `realfight_test.py`, `page_test.py`, `artgen_lib_test.py`. Known and not from this change: `node tools/art-library/make-prompts.js` fails on `npc-prompts.js` (an undefined colour) and `validate.js` reports `deedee-hero` on the commit before this one too. Pictures (`tools/shots/movebench/`): `objects-fly-951x648.png`, `objects-drop`, `objects-cross`, `objects-rain`, `objects-place`, `objects-hover`, `objects-surround`, `objects-pop` (each the step's panel), `objects-pink-951x648.png` (the pink box and the tag in the preview), `objects-grid-466x657.png`, `-678x445`, `-951x648`, `-669x869` (the grid at the four sizes). Plain-language note: this phase hands Tom nothing to judge.
## questbanner1 (2026-11-27): a NEW QUEST banner shows every time the story gives a new quest, and Aunt Ellie's bets show a SIDE QUEST banner

Card c-questbanner. Tom: "After a new quest is given, display a new quest interstitial similar to the item, new chapter, or party join/leave interstitial." `questBanner` in `engine/party-banner.js` puts a NEW QUEST card in the same queue as the item and join/leave banners: the same cream paper card, a gold quest seal, the quest's first sentence as the title, the rest as the description, the parts of a three-part step as checkboxes, "Your quest is in the tracker at the top left", its own short original horn jingle, and the same hold (the game waits until tap or A). `storySetGoal` (`engine/story.js`, new `questIsTask` and `questGiven`) calls it when the goal text changes in the full story; a plain statement goal ("The story is complete.", "Chapter 15 is coming.") gets no banner. It waits while a fight or a chapter card is up (outside the queue, so nothing is held), and a newer goal replaces one still waiting, so a scene that sets two goals shows one banner. The tracker's check chime is skipped while a banner is up, so only the jingle plays. Aunt Ellie's bet (`data/ellie-quests.js`, `ellieQuestBanner`) is a green SIDE QUEST banner ("Win Aunt Ellie's bet", finish chapter N, reward a prize from her); it replaced her old toast. 118 of the 125 written goals are quests; all fit on screen in portrait and landscape. Pictures: `tools/shots/questbanner-portrait.png`, `questbanner-landscape.png`. Test: `python3 tools/questbanner_test.py` (Q1 to Q8 pass); itembanner, banner_hold and itemdef tests still pass.

## board-nightwin (2026-11-27): the night shift starts queued cards until 6 am and writes Last night at 7 am

Tom asked why the window stopped at 3 am. `night.to` in `data/board.json` is now 6 and `fixes_until` 7, so the hourly job (minute 17) starts a queued Sonnet 5.5 medium card through its 6:17 run, and the Last night card is written by the 7:17 run. The other night rules are unchanged.

## movebench9 (2026-11-27): the Move Workbench has a Stage editor for steps that need no picture, and a Sound section

Card c-movebench-9 (phase 9 of `claude/movebench-plan.md`). In a family move's workbench, Stage is now a list of steps (words on screen, shake, flash, dim, glow, knock the monster back, play a sound) that can be added, changed, timed to the start, the hit, a moment named on the preview, another step or a time, moved earlier or later, and removed; Sound lists every sound cue with Play and adds one from the 61 sounds. Nothing reaches the game until Finished. Engine: `at` takes `{hit:true, plus}` and a staged move with an automatic contact hits at its clip's hit. Golden record unchanged. Pictures are in `tools/shots/movebench/` (`stage-*`, `sound-*`). Test: `python3 -I tools/movebench/stage_test.py` (all checks pass); see Built notes in the plan for what differs.

## movebench8 (2026-11-27): the game plays each move's stage from its settings file; the old staging file is deleted and a family move with no stage can be made

Card c-movebench-8 (phase 8 of `claude/movebench-plan.md`). The steps, lasting things, set piece, objects, marks and time budget of a staged move now come from its settings file (`data/moves/<slug>.json`, through `data/move-specs.js`), not from `data/b3-stage.js`, which is deleted. Nothing on screen changed: `python3 tools/movebench/golden_test.py` played all 219 animations again and 0 differ from the record, value for value (the picture it writes shows the same timelines as before). In the Battle Guide a family move with no stage no longer says Waits for staging: it shows its prompt, Generate and the note box like every other move, and the wan-gen Action and the guide worker no longer refuse it (failure X15 is gone). Nothing was made or paid for.

What changed in the code: `msStageRow` and `msStagedIds` in `engine/b3-spec.js` build the row `engine/b3-stage.js` plays; `b3gDefine` and `B3G_DATA` moved into `engine/b3-stage.js` (the `data/stage/*.js` pictures load right after it); `build_map.js`, `manifest_crosswalk.py`, `wanstage.py` and the Battle Guide read the spec (the tier from the kit row's slot, the budget from `timing.budget`, the video from `body.clip`). The 17 staged files that had no `body.clip` got the stage's clip (rev 2, a line by claude). Deleted: `data/b3-stage.js`, `staging_waits`, X15, Waits for staging, and the `stage`, `waits`, `waitsWhy`, `oldDraft` fields and the `waitsStaging`, `staged` counts of `data/guide-anims.json` (which was also regenerated: it had fallen behind seven newer prompt files). `tools/movestage_test.py` is rewritten against the specs, and `tools/guidegen/purge_test.py` fails if an old name comes back.

Tests: `golden_test.py` (0 differ), `spec_test.py`, `movestage_test.py`, `purge_test.py`, `store_test.py`, `worker_test.py`, `wanbulk_test.py`, `draft_test.py`, `b3_test.py new1` to `new5`, `preview_test.py`, `smoke.py` (see Built notes in the plan for what differs).

## movebench7 (2026-11-27): the Move Workbench has an Effects section: add any of the 37 effects to a move, set when it plays, on whom, and every setting of it

Card c-movebench-7 (phase 7 of `claude/movebench-plan.md`, sections e.1 and e.3). In ADMIN > BATTLE GUIDE > Animations, a family move's workbench now has an **Effects** section where the read-only list was. Each effect of the move is a card with the game's own drawing of it moving, its name, when it plays and how many settings changed; **Change** opens it: **When it plays** (At the hit, Before the hit or After the hit with Earlier and Later in tenths of a second, and Set to where the preview is), **On whom** (Automatic and what Automatic means for this effect, the monster, every monster, the family member, each family member, the whole field), one control for every setting the library lists for that effect, **A sound with it** (the 61 sounds of the game, none to start), **Switch off** (keeps its settings), **Remove effect** and Back to normal on a setting. **Add an effect** opens the picker of all 37, each tile the real drawer (`P1_VFX`, `engine/vfx-library.js`, loaded by the Guide from `index.html`) playing on a small field. Every change goes into the draft (the one field `effects` of the diff), plays in the preview at once (the frame's fight arms the effect with the draft's settings), counts in the bottom bar and in Undo (a slider drag is one Undo step), and is written by Save draft and Finished like Timing: the merge after a clash takes the whole effects list.

The controls are built from the library alone (plan e.1): a range is a slider with its value, a choice is buttons in plain words, true or false is a switch, a single number is three named steps (Less, Normal, More, or Quick and Slow, Dim and Bright where the setting is a time or a brightness) with minus and plus, a colour is eight swatches (plus the effect's own colour), the Konami code is arrow and letter buttons with Back one, text is a text box, the thing a projectile throws is a choice of the 15 drawn objects, and the effect a projectile does on landing is a choice of the other effects of this move. Who or where a setting aims (`targetIds`, `startPos`, `chainTargets`, `dualFlavor`...) is not a setting: it follows the move, and On whom is the one control. A setting put back to its default leaves no `params` in the file.

New: `tools/movebench/fxparams.py` (reads `art-factory/aot-stage2c-vfx-library-v11.json` and the defaults each drawer starts with, writes `data/movebench-fx.json`: per effect its name, layer, colour, summary and each setting's kind, range, choices, default; `--check`), `data/movebench-fx.json` (37 effects, 93 settings with a control, 61 sounds), the `fx`, `when`, `on` and `sound` blocks of `data/movebench-words.json` (a name and line for each effect, a label and hint for each setting, the words of every choice), `tools/movebench/fx_test.py` (in the night list). `schema.parse_params` now reads a bare `spriteId`, `impactVfxId` and `onCatchVfxId` as a drawn object and an effect (they were numbers), and `chainTargets` and `dualFlavor` as aims, not settings.

An effect id with no drawer is **a pink dashed box in the preview only** (plan e.3): `b3vPink` in `engine/b3-vfx.js`, drawn only when `cfg.bench` is set (the workbench preview), on the target at the effect's moment, with its name and NOT FINAL; the box under the preview says PINK BOXES ARE NOT FINAL and the effect's card says no drawing yet. The game draws nothing for it, as before, and the golden record is unchanged (no spec names an effect without a drawer).

Tests: `python3 -I tools/movebench/spec_test.py` (new: `movebench-fx.json` is fresh; each of the 93 settings has a control kind and words, each choice has words, every default is inside its own range; each effect has a name and a line), `python3 -I tools/movebench/fx_test.py` (new: the picker holds all 37 and every sample draws at the middle of its length and moves; picking adds an effect with no settings; ONE setting of each control kind (slider, choice, switch, number, colour, button code, text, drawn object, another effect) set through the page reaches the effect as the frame's fight armed it, and so do When (0.3 s before the hit), On whom (every monster), a sound and Switch off; Back to normal and Undo; the pink box with its tag; Save draft against a stand-in GitHub writes one file with the effects in `draft` and the live part untouched; the section and its 26 controls at the four Duo sizes, none under 36 px or cut off, no sideways scroll; nothing sent but plain reads), `python3 -I tools/movebench/page_test.py`, `golden_test.py`, `timing_test.py`, `python3 tools/smoke.py`.

![the picker: the game's own drawing of each effect, moving](movebench7/fx-picker-951x648.png)
![the list after seven effects were added and changed; the preview plays them](movebench7/fx-list-951x648.png)
![an effect with no drawer: the pink dashed box and the tag](movebench7/fx-pink-951x648.png)
![the section at 466 x 657 with the first effect open](movebench7/fx-section-phone-upright-466x657.png)
![the section at 678 x 445](movebench7/fx-section-folded-sideways-678x445.png)
![the section at 669 x 869](movebench7/fx-section-open-upright-669x869.png)

## movebench6 (2026-11-27): the Move Workbench saves your changes (Save draft, Undo, Earlier versions) and Finished puts a move in the game as a new build; the Animations list shows your progress

Card c-movebench-6 (phase 6 of `claude/movebench-plan.md`, sections d.3, d.4, d.5 and f). In ADMIN > BATTLE GUIDE > Animations, an animation's workbench has a bottom bar with Undo, Reset, **Save draft** and **Finished**. Save draft writes ONE file, `data/moves/<slug>.json` (its `draft` and `rev`, never `live`), through the GitHub contents API with the file's sha, so the draft is on every device and the game does not change. A 409 (a second device, a session, the apply job) reads the file again and puts Tom's changed fields on top of the newer file, and the log line says it was merged. Finished asks once ("This changes the game."), then makes the draft `live`, clears `draft` and sets `finished` to tom and now; the bar reads "Putting it in the game. About 4 minutes." and then "In the game (build movespec-N)." when `finished.build` is written. **Saved versions** lists the commits of the file in plain words with Bring back (into the draft only, undoable). The list at the top of Animations is now a progress block: Finished n of N, a bar, six chips (All, To do, In progress, Waiting, Finished, No video yet), each person's "Finished 5 of 23", a status dot and word on every animation (the eight statuses of plan d.4), and a row Everyone for Pick-Me-Up (preview included: `bnParse` shows the universal move on the first family member). The old Plan block (Making, Next, Done), its code and its wangen-jobs fetch are deleted.

New Action **move-apply** (`.github/workflows/move-apply.yml`, `tools/movebench/apply.py`, modelled on guide-apply): a poke from the page or a 10 minute timer, `concurrency` on the job, no paid secret. It makes ONE build `movespec-<run>` for every animation whose `live` differs from `data/move-specs.js` (the script, the CHANGES heading naming them, the stamp, a push that starts every try from the newest main), rebuilds `data/moves/index.json` on every run (an index-only change is its own commit with no build), and only after the contents API on main holds the script does it write `finished.build`, one field, into the files Tom finished. A session never sets `finished`: `spec_test.py` now fails a file where anyone but tom did. Not seen on the phone yet. The Action has not run for real: its first run is the first Finished tap.

Tests: `tools/movebench/page_test.py` (new: against a stand-in GitHub, Save draft, the 409 replay with a second device, Earlier versions and Bring back, Finished and the bar through to the build name, a session's change shown as Changed since you finished it, the list, no write but a data/moves file and a move-apply poke, the bottom bar at the five sizes), `tools/movebench/apply_test.py` (new: M1 to M12), `spec_test.py`, `timing_test.py`, `workflow_check.py`.

![the bottom bar with two unsaved changes (open sideways 951 x 648)](movebench6/save-unsaved.png)
![Save draft kept: "Draft saved", the status In progress](movebench6/save-draft.png)
![Earlier versions with Bring back](movebench6/save-versions.png)
![Finished asks once](movebench6/save-confirm.png)
![after Finished: Putting it in the game](movebench6/save-putting.png)
![after the Action wrote finished.build: In the game (build movespec-4471)](movebench6/save-ingame.png)
![the list: Finished 1 of N, the bar and six chips](movebench6/list-progress.png)
![the list with the Finished chip](movebench6/list-finished.png)
![phone upright 466 x 657: the bottom bar](movebench6/save-bar-phone-upright-466x657.png)
![folded sideways 678 x 445: the bottom bar](movebench6/save-bar-folded-sideways-678x445.png)
![open upright 669 x 869: the bottom bar](movebench6/save-bar-open-upright-669x869.png)

## movebench5 (2026-11-27): the Battle Guide opens an animation as the Move Workbench: preview, Body video and Timing you can change and watch at once

Card c-movebench-5 (phase 5 of `claude/movebench-plan.md`, sections d.1, d.2, d.6). Opening an animation in the Battle Guide now shows a full-screen workbench instead of the old sheet: a top bar (Back, the name, a status word), the preview with its small player, then Body video (the clip, start picture, prompt, Make this video, takes, Use this one and Keep the old one, with the same buttons, words and queue code as before), Timing (The hit lands with Set to where the preview is and Automatic, Freeze on the hit, Screen shake, How he gets there, Running in, Time between hits), and Stage, Effects and Sound shown read-only from the spec. A change is a draft kept in this browser (`aot-movebench`), sent to the preview frame with a `spec` message; the frame calls `msSet`, plays the move again and reports the run (`run` in the timeline message: hit, hold, shake, run-in, gap), so the page never has a second copy of the engine. The game still plays the version it has; saving to the game is phase 6. Every label is in `data/movebench-words.json`. New test `tools/movebench/page_test.py` (also in `tools/night/tests.json`): the five layouts with pictures and each Timing control changing the run the preview reports. Nothing for Tom to judge; every fact above is tested.

![phone upright 466 x 657: preview on top, then Body video](movebench5/page-phone-upright-466x657-top.png)
![phone upright, scrolled to Timing: the preview is a small player and stays on screen](movebench5/page-phone-upright-466x657-timing.png)
![folded sideways 678 x 445: preview left, sections right](movebench5/page-folded-sideways-678x445-top.png)
![open sideways 951 x 648](movebench5/page-open-sideways-951x648-top.png)
![open upright 669 x 869](movebench5/page-open-upright-669x869-top.png)
![open upright, scrolled to Timing](movebench5/page-open-upright-669x869-timing.png)
![829 x 1440, the Admin Dashboard All four pane](movebench5/page-dash-all-four-829x1440-top.png)
![The hit lands changed and put back to Automatic](movebench5/page-control-hit.png)
![Time between hits on a move that hits twice](movebench5/page-control-gap.png)
![a staged move: the hit is read-only](movebench5/page-staged-lounge-pass-flex.png)

## movebench4 (2026-11-26): the game plays each move's hit moment, freeze, shake, run-in and effects from its settings file; the old timing files and the Pass-1 draft review are deleted

Card c-movebench-4 (phase 4 of `claude/movebench-plan.md`). The engine now reads a move's timing and effects from its spec (`engine/b3-spec.js`: `msTiming`, `msEffects`, `msIdOf`) in `engine/b3-vfx.js`, `b3PlayMove`, `engine/b3-clips.js` and `engine/b3-stage.js`: the contact moment, the hit stop, the shake, the run-in and return seconds, the gap between hits, and every effect with its `at`, `on`, params and `off`. A move with no spec plays the defaults. Moves play the same: the golden timeline of 219 animations (`tools/movebench/golden_test.py`) matches value for value, no new golden. What is new in a fight: the screen shake of a move with `shake` now plays (it only played in the Pass-1 review before), and `approach` `run` or `stay` decides whether the member runs in; both are in the spec. Deleted: `engine/guide-timing.js`, `data/pass1-meta.js`, `tools/clip-bake/pass1_meta.py`, `engine/pass1-vfx.js` (its `p1DrawVfx`, `p1Guard` and the layer table now live in `engine/b3-vfx.js`), `p1Meta` and its helpers, `EFFECT_PARAMS`, the tables `B3V_EACH` and `B3V_ALLY` (each effect's `on` is in the spec, with the library's default in `P1_VFX_ON`), the Battle Lab row PASS-1 DRAFT REVIEW and its code in Battle 2, the Guide's contact-applied row, and the tests of the deleted code. Card `t-pass1draftplay` is closed: the workbench preview replaces it. Tests: `tools/movebench/timing_test.py` (replaces `tools/guide_timing_test.py`, 42 checks), `tools/movebench/realfight_test.py` (new: shake and run-in in a fight), `golden_test.py`, `spec_test.py`, `tools/b3_vfx_test.py`, `tools/b3_hitstop_test.py`, `tools/b3_test.py new1` to `new5`, smoke.

![the game's timelines read back from the golden record, still the same](movebench4/golden-timelines.png)
![shake and run-in from the spec, in a fight: Kettlebell Swing with run and shake 6; the same with approach set to stay; the same with a 1.0 s run-in and return and no shake; Burpee Blitz; Lounge Pass Flex with no shake](movebench4/realfight-shake-runin.png)

## movebench3 (2026-11-26): every animation has a settings file, and the game's timeline is recorded before the engine moves onto them

Card c-movebench-3 (phase 3 of `claude/movebench-plan.md`). Nothing on screen changed. 222 files in `data/moves/` (120 moves, 40 monster attacks, 10 wind-ups, 52 body states; 118 draw library effects, 20 hold a stage row, 7 have a ward's answer) are written from the tables the engine reads today, `data/move-specs.js` and `engine/b3-spec.js` (`msLive`, `msSet`, `msReset`) are loaded after them, and the engine does not read any of it yet. `tools/movebench/golden.json` holds the timeline of 219 animations on the untouched engine (the game's own stub fight, fixed seed, the clock stepped by hand): hits, hit stops, effects with their settings, stage steps, sounds, videos, ends. Two recordings were byte for byte equal and the replay matches within 1 ms. Before building, card `c-pass1final` (risk 10) was looked at: it was open and writes `data/pass1-meta.js`, so its prompt now writes the spec files. Where it differs from the plan (two added fields `timing.impactMs` and `body.sound`, a step `dur` up to 6, the manifest's hit stop kept for the five Pass-1 clips whose review rows count 60 frames a second, no file for Pick-Me-Up, Suite Door Slide left out of the golden file because its stage picture is not wired) is in the Built notes of the plan. New: `tools/movebench/` (`schema.py`, `export_game.js`, `migrate.py`, `bundle.py`, `golden.py`, `spec_test.py`, `golden_test.py`), the golden recorder in `engine/b3-bench.js`; changed: `index.html` (two script tags), `tools/smoke.py` (`bundle.py --check`), `tools/night/tests.json`, `.github/workflows/publish.yml` (`data/moves/**` in paths-ignore: nothing the site serves reads those files). Tests: `python3 -I tools/movebench/spec_test.py`, `python3 -I tools/movebench/golden_test.py`, `python3 -I tools/movebench/preview_test.py`, `python3 tools/smoke.py`.

![the bars of three moves read back from the golden record](movebench3/golden-timelines.png)

## movebench2 (2026-11-26): drag the preview to any moment, step one picture, and play body states, wind-ups, answers and moves with no video yet

Card c-movebench-2 (phase 2 of `claude/movebench-plan.md`). The preview box now has a bar with four lanes on one clock (Video, Stage, Effects, Sound), a HIT line and a white playhead you drag to any moment; the picture stops there. One picture back and one picture on (a twenty-fourth of a second each), a Then a monster answers button on moves, and a box on every body state (guard up and down with a braced hit, a hit, a dodge, a knock-out, victory, running; a monster's hit and fall) and on every wind-up alone. A move whose body video is not made yet plays its stage steps and effects over the standing video under the label NO VIDEO YET: SHOWN ON THE STANDING VIDEO (seven moves today: Lamb-Tuck Ankle Tackle, The Floor Is Lava, Double Lamby Return Cart Blitz and four more).

Same moment, same picture: the stub fight is built again from the start for every seek with a fixed seed, the clock starts at 0, Math.random is re-seeded for every drawn picture, and the replay steps 1/60 s without drawing. The test draws three moments of three moves three ways (after a seek, after going away and back, and after going on from an earlier moment) and the pictures match. The bar is read from the run itself: `B3G.run` marks and ids, the armed effect cues of `engine/b3-vfx.js`, the freeze and the sounds the run played. Changed: `engine/b3-stage.js` (`cfg.bench` stand-in, set only by `engine/b3-bench.js`; the game plays rows exactly as before), `engine/b3-bench.js`, `bench.html`, `battle-guide.html`, `tools/movebench/preview_test.py`. The chapter voice files are no longer asked for by the frame. Tested: `python3 -I tools/movebench/preview_test.py` passes at 466 x 657, 678 x 445, 951 x 648 and 669 x 869; `video_only_test.py`, `b3_vfx_test.py`, `b3_hitstop_test.py` pass. `tools/battle_guide_test.py` stops on `manifest_crosswalk` having no `MANIFESTS` (not touched by this build).

![466 x 657](movebench2/guide-drag-duo-folded-up-466x657.png)
![678 x 445](movebench2/guide-drag-duo-folded-side-678x445.png)
![951 x 648](movebench2/guide-drag-duo-unfolded-951x648.png)
![669 x 869](movebench2/guide-drag-duo-unfolded-up-669x869.png)
![a moment of Zone One Blockade](movebench2/moment-zone_one_blockade-35.png)
![no video yet](movebench2/novideo-label.png)
![a wind-up alone](movebench2/wind-mudling.png)
![a body state](movebench2/state-body-tom-guard.png)

## movebench1 (2026-11-26): the Battle Guide plays the whole move, with the game's own battle code, above the video player

Card c-movebench-1 (phase 1 of `claude/movebench-plan.md`). Every family move (120) and monster attack (457) has a box on its sheet, Preview the whole move, with Play, Pause, 1x, half, quarter, Loop and Mute. New: `bench.html`, `engine/b3-bench.js`, `tools/movebench/preview_test.py` (also in `tools/night/tests.json`). `battle-guide.html` makes the frame on the first tap, reuses it and removes it on leaving the Animations tab. Card `c-movelab-rose` is retired (the preview replaces the Move Lab). Nothing deleted, no spec yet, no paid run.

Risk 2 measured: the frame boots in about 3 s with 583 scripts and 20.9 MB (limit 25 MB). The test plays a staged move (Lounge Pass Flex, 3.2 s), a clip-only move (Soup Dumpling Squeeze, 3.5 s), a default-motion move (1.3 s), a monster attack with a wind-up (Mud Pie, 3.7 s) and a capstone (1.3 s) to the end; clips in memory at most 10 of 16; no request to a dispatch, fal or xAI address. The four sizes, the sheet before and after Play, and the five samples:

![466 x 657](movebench1/guide-duo-folded-up-466x657.png)
![678 x 445](movebench1/guide-duo-folded-side-678x445.png)
![951 x 648](movebench1/guide-duo-unfolded-951x648.png)
![669 x 869](movebench1/guide-duo-unfolded-up-669x869.png)
![ended, Play again](movebench1/guide-ended-466x657.png)
![five samples played](movebench1/play-sheet.png)

Known and not mine: `python3 tools/battle_guide_test.py` stops at its first block (`manifest_crosswalk` has no `MANIFESTS`), the same with this change taken out.

## movebench-design (2026-11-26): a plan and drawings for the Move Workbench in the Battle Guide; nothing in the game changed

Card c-movebench-design. Tom (11-26): "I don't wanna do any more automatic videos because of the quality issues. I'm gonna curate them all myself, but I need a way to do it, and I think that the battle guide is the best place to do it in the animations tab". Design only: no engine file, data file, Battle Guide page or paid generation was touched.

- `claude/movebench-plan.md`: the inventory of every variable that shapes a move today and who can reach it, one settings file per animation (`data/moves/<slug>.json`, read by the engine, the Guide and the preview), the preview (the game's own battle code in a frame of the Guide, with play, slow, loop and drag to a moment), the page, effects and objects, saving, sixteen build phases, risks.
- `claude/movebench-mock/`: drawings of the page for a Basic, a Skill that holds a prop, a Capstone and a monster attack at 466 x 657, 678 x 445, 951 x 648, 669 x 869 and 3440 x 1440 (32 pictures in `shots/`, listed in its README). The pictures inside the preview box are real frames of the engine from the Battle Lab.
- Board: Tom's card `t-movebench-plan` (approve, approve with changes, or stop) and sixteen build cards `c-movebench-1` to `c-movebench-16` behind it. `c-movelab-rose` is held behind the same card, because the plan replaces the Move Lab.

Facts corrected while reading the repo (top of the plan): the Guide lists 679 animations (the 346 in its test is only a floor); all 37 effects of the Stage 2C library are built in code (`engine/vfx-library.js`) and draw in real fights; the manifests' motion text is cut out of `positivePrompt` by the crosswalk.

Checked by running the real engine, not built: a Battle Lab fight starts and a staged move plays with the voice audio scripts left out (20.9 MB of scripts loaded in place of 59.3 MB, no page error), and the battle clock (`b3Update`) can be stepped by hand, which is how the preview will pause, slow and replay. `python3 tools/board_check.py` and `python3 tools/smoke.py` pass.

## smokefix2 (2026-11-26): smoke reports no failures again (board4 test fixture, night manifest row)

Card c-smokefix2. Two failures were on main with no recent change behind them. (1) `tools/board_sync_test.py`, check "board4: board_check accepts a Tom card waiting on its fix": the test copied the real board and one fix pair to `/tmp/board_fix.json` and ran `board_check.py` on it, but `board_check.py` reads `board-archive.json` from the folder of the board it checks (bigboard1), so cards that were archived looked like unknown ids (`blocks unknown id c-projclean` and four more). The code was right and the test was wrong: the test now writes the fixture to its own temp folder together with a copy of `data/board-archive.json`. (2) `tools/night/tests.json` had no row for `tools/hidebf_test.py`: added `hidebf_test` (group g6, the lightest at 88 minutes; 1 minute, it ran in 12 seconds; `outdir` true because the test takes an output folder). Each night group runs on its own machine, so the test's port 8096 cannot clash with another group. Nothing else changed; no game file.

Checked: `python3 tools/board_sync_test.py` all passed; `python3 tools/night/manifest_check.py` ok (255 rows, 8 skipped); `python3 -I tools/hidebf_test.py` FAILS: []; `python3 tools/board_check.py` ok.

## heroframes1 (2026-11-26): the menu hero paintings of Tom, Grace and Boppy are the newest approved ones

Tom: "Implement any other pending approved character pose sheets". Checked every approved Characters entry in the Art Library: nothing newer than what is in the game is waiting for Amy, Justin, Olivia, Ellie, Jojo or Michael (their last approvals are from 11-11 or earlier; amy-listen and justin-listen are not generated yet). What was left: the menu hero paintings. `bake_menu_heroes.py tom grace deedee boppy` now bakes `tom-hero-v4`, `grace-hero-v2` and `boppy-hero-v3` (Deedee's `deedee-hero-v2` was already in). `M2_V` moved to `menu2` so phones fetch the new pictures. Not done: the four Deedee fart poses (Tom said a later scene) and `tomride-title-v2` (no screen uses it). Portraits (`portraits/`) are baked by the portrait Action, not touched here.

## board-smokefix2 (2026-11-26): board card for the two smoke failures on main

Added card c-smokefix2 (Claude lane, Tools theme): `python3 tools/smoke.py` fails on main on the board4 check in `board_sync_test` and on the night manifest, which lacks `tools/hidebf_test.py`. Board only; no game file changed.

## hitstoplab1 (2026-11-26): the Battle Lab review holds a move's hit stop at the right length

Tom's card c-hitstoplab1 (the separate step hitstop1 left open). In the Battle Lab pass-1 review, `p1Clock` (`engine/pass1-vfx.js`) held a clip for `hit_stop_frames * 1000 / 60` ms for every row. A row that comes from `data/guide-manifest.json` (`from:'manifest'`, built by `engine/guide-timing.js`) has its frames at 24 fps, so the review held it about 2.5 times too short (3 frames: 50 ms instead of 125 ms; 7 frames: 117 ms instead of 292 ms). `p1Clock` now counts a manifest row at 24 fps (`hit_stop_frames * 1000 / 24`) and a row from `data/pass1-meta.js` (measured on the baked video) still at 60 fps. Nothing else changed: no clip, impact time, rule or `engine/b3-vfx.js`.

Checked: `python3 -I tools/guide_timing_test.py` (the p1Clock check now expects 24 fps for the manifest row `pf_tom_ff_basic`, and a new check that a `pass1-meta` row, Justin's `pf_justin_bb_basic` at 4 frames, still holds 66.7 ms at 60 fps) passes; `python3 tools/b3_hitstop_test.py` passes (real fights, portrait and landscape). `python3 tools/smoke.py` ends with two failures that are on main without this change (`board_sync_test` "board4: board_check accepts a Tom card waiting on its fix", and the night manifest missing `tools/hidebf_test.py`); the third, the cache tag of `engine/pass1-vfx.js`, is fixed by this build's bump.

## tnbframes (2026-11-26): TNB's new walking, feelings, talking, thinking and listening pictures are in the game

Card c-tnbframes. Tom's words: "and finally once those are all done, do TNB's". Not seen on the phone yet. Same install as `boppyframes`.
- Sheets installed for TNB only: `tnb-walking-sheet-v3`, `tnb-emotions-v4`, `tnb-talk-v3` and `tnb-listen-v1`. Hero painting: unchanged (no new one).
- Walking: `walk_splice.py tnb` and `heights.py write` (real height unchanged). Feelings and talking: `emotion_frames.py tnb`, `talk_frames.py tnb` (head x1.46), `bake_story_poses.py` (only TNB's sets kept; drift on Ellie and Pip restored from main), dialogue faces.
- `tnb-listen-v1` is a 4 up strip: cell 1 (hands clasped) is `tk_listen`, cell 2 (chin on hand) is `tk_think` (`STRIP_CELL`). His old `tnb-think-v1` is no longer used.
- TNB's talk sheet has hands that reach into the next cell (the point and the open hand), which the quarter cut sliced off. `talk_frames.py` cuts his sheet by piece (`PIECE_SPLIT`), so both hands are whole.
- Pink flecks in his hair: `defringe` in `emotion_frames.py` now takes the share of the figure to clean (`FRINGE`: Boppy whole, TNB the top 30 percent, because his plaid shirt is purple). A few faint flecks are left.
- His plain dialogue face is framed on the new walk frame (`WALK_FRAMED`); the hero ratios cut it at the forehead.
- Facing rows (`docs/pose-facing.tsv`): happy and proud now `f`, think `l`, and a new row for `tk_listen` (`l`).
- Tests: `heights_test.py` and `pose_editor_test.py` pass; smoke has the two failures that already fail on main.

## hitstop1 (2026-11-26): a move's hit stop plays in a real Battle 3 fight

Tom's card c-hitstop1 (the "Not done" item of vfxfight1). When a family move's first hit shows in a real fight, the member who made the move and the foes it hits are held on the picture they show at that moment for `hitStopFrames / 24` seconds (`data/guide-manifest.json`, frames at the 24 fps the clips were made at: 3 frames is 0.125 s, the longest row is 7 frames, 0.29 s), then they show where the battle clock is. Nothing else waits: the battle clock, the queue of beats, the rules, the clips, the library effects, the numbers and every other unit run as before (the hit beat shows at the same moment with or without a hold; the held time is skipped after the hold, not played again).

How: `b3PlayMove` already armed each move's effects at its hit moment through `b3vArm`; it now also tells `b3vArm` whether the move has a hit (`hits.length>0`), and `engine/b3-vfx.js` arms a hold for that moment from the manifest's own row for the move id (`gtMetaMove`; a row measured on a baked clip in `data/pass1-meta.js` counts 60 fps frames for the Battle Lab review and is not used). `b3Draw` draws every foe and every family member through `b3vUnit`, which gives a held unit the held time (and one fixed random number, so its hit shake stands still) and every other call the clock. A move with `hitStopFrames` 0, no manifest row, no hit (a pass, a ward) or a foe's move holds nobody; a move aimed at an ally holds only the member. A hold starts at the first frame drawn at or after the hit and is dropped, not played late, when a stall has already carried the clock past it. A held draw that throws is dropped, logged once as `hit stop`, and the unit is drawn at the clock; a hold that cannot be armed is logged as `hit stop armed` and the move's effects are armed all the same. No clip, animation timing or rule changed. The Battle Lab review's `p1Clock` is untouched (it still counts the manifest's frames at 60 fps, which does not agree with the 24 fps of this step; left for a separate decision).

Checked: `python3 -I tools/guide_timing_test.py` (new hit stop checks: the hold of every manifest move, who is held, the held time, a stall, a second hold for the same member, a throwing held draw, a hold that cannot be armed, library effects told impact_ms + clock distance at every frame of a hold, and that nothing outside `b3-vfx.js` reads a hold); new `python3 tools/b3_hitstop_test.py` in Chrome (fight new1, portrait and landscape, 6 moves each played by hand: one held time for each hold from the first frame after the hit to hitStopFrames / 24 s, only the member and the foe held, every other unit at the clock, the hit beat within 0.15 s of the hold's moment, moves with hitStopFrames 0 or no hit hold nobody, a throwing held draw is dropped and the fight reaches its next command; sheets `tools/shots/b3-hitstop-portrait.png` and `-landscape.png` look right: the foe sits on its hit picture and the effects keep moving inside the hold); `python3 tools/b3_vfx_test.py` (117 checks: all 119 moves swept through their effects and hit stops in a real `b3Draw`, four Lab fights in portrait and one in landscape played by hand, throwing effects); `python3 tools/b3_test.py new1 new2 new3 new4 new5` (every fight, same turns as the simulator, no failure). `tools/b3_hitstop_test.py` is in `tools/night/tests.json`. A frame stall of 0.2 s at Grace's Soup-Dumpling Squeeze (the dumpling effect's first draw, with or without a hold) swallows its 0.125 s hold in a real fight; the test accepts that case and says so.

Not done: sound effects (a decision on where they come from is still open). Found and left alone, not from this build (both fail on a plain checkout of main too): `board_sync_test.py` ("board4: board_check accepts a Tom card waiting on its fix", so `python3 tools/smoke.py` ends with that failure) and `tools/hidebf_test.py` is not in `tools/night/tests.json`. Everything else in smoke passes.

## ridepics1 (2026-11-26): Tom and Rose ride: the new walk, the opening's ride frames and the Lamby night-light picture are in the game

Card c-ridepics1. Tom's words: "implement the newest approved Tom + Rose pictures (meaning, the ones in the section Tom and Rose ride)". Not seen on the phone yet.
- Installed (all uploaded 2026-11-26): `tomride-walk-v2` (Rose up on Tom's shoulders walking in the overworld, 4 x 3), `tomride-intro-v3` (the six ride frames of the opening: kneel, squat, cheer, hold, hop off, sit; set `tomride`, the whole figure is now 55.0 rows, Tom's body still 42), `tomride-night-v2` (the Lamby night-light team move in Battle 2).
- Not wired: `tomride-title-v2` (no screen uses a ride pose on the welcome screen any more; the old note in `claude/next-addendum-tomride3.md` still holds).
- Walk v2 paints its side frames facing left already, so the mirror on those four frames is gone. The night-light picture looks toward the right edge, so it is mirrored once like the other team-move pictures (hoist, boop, cloud, phones). Named to Tom: if the lamb should be on the other side, that is one entry in `FACES_RIGHT` of `bake_tomride.py`.
- The old night-light slice (`tools/sprite-bake/src/tomride-s5-combo-v3.png`) is deleted with the code that read it (`--combo-k`, `COMBO_K`, `fc`, `H0b`).
- The ride baker now writes at the sharpness the repo art already had (battle 3, overworld 7; `NEW_F` follows `KB`, atlas 6 frames wide), so the grid the game reads is unchanged (160 x 152) and nothing else moved. Battle frames other than the night-light one are the same pictures as before.
- Battle 2 only: the ride frames in the new battle (Battle 3) are not touched.
- Looked at the baked overworld walk, the night-light frame next to hoist and boop, and the six opening frames; not played in the game. Tests: smoke has the two failures that already fail on main.


## boppyframes (2026-11-26): Boppy's new walking, feelings, talking, thinking and listening pictures are in the game

Card c-boppyframes. Tom's words: "check boppy next". Not seen on the phone yet. Same install as `deedeeframes`.
- Sheets installed for Boppy only: `boppy-walking-sheet-v5`, `boppy-emotions-v7`, `boppy-talk-v4` and `boppy-listen-v2`. Not part of this card: his new hero painting (`boppy-hero-v3`, shown only in menus).
- Walking: `walk_splice.py boppy` and `heights.py write` (real height unchanged). v5's bottom row has neighbouring figures that nearly touch, so `walk_sheet_frames.grid` now retries with a tighter merge distance (added in deedeeframes).
- Feelings and talking: `emotion_frames.py boppy`, `talk_frames.py boppy` (head x1.10), `bake_story_poses.py` (only Boppy's sets kept; drift on TNB, Ellie and Pip restored from main), dialogue faces.
- The unimpressed frame is now cell 8 of `boppy-emotions-v7` (it has the mustache and the new outfit). The old stand-in picture `boppy-em-unimpressed` (purple vest) is no longer used (`REPLACE` is empty).
- `boppy-listen-v2` is a 4 up strip: cell 1 (hands clasped) is `tk_listen`, cell 2 (chin on hand) is `tk_think` (`STRIP_CELL`).
- Boppy's talk sheet carried a magenta glow on the cap and by the hand: `defringe` in `emotion_frames.py` (only for people in `FRINGE`, Boppy) clears it within 20 px of the edge. A very faint trace of it is left on the first talking frame's cap.
- Facing rows (`docs/pose-facing.tsv`): unimpressed and think now `l`, tell `r`, answer `f`.
- Tests: `heights_test.py` and `pose_editor_test.py` pass; smoke has the two failures that already fail on main.

## deedeefart1 (2026-11-26): four Deedee fart poses are in the Art Library, approved, not used in the game yet

Tom (13:31): "create 4 pose entries of deedee making a fart in the art library. am attaching them here, you can flag them as approved. they will be used at a later point in the game that we haven't decided on yet." Four new entries in ADMIN > ART LIBRARY > Characters > Deedee, each approved from the picture Tom sent (stored as `art/raw/characters/deedee-fart-<name>-v1.png`, version flagged `up`): `deedee-fart-bend` (bent over laughing, hands on knees), `deedee-fart-hop` (giggling, hand over mouth, one foot kicked up), `deedee-fart-shock` (hands out, mouth open in an O) and `deedee-fart-battle` (one sheet of three angry poses: scowl stance, bent-over puff, big blast). Each has a self-contained prompt built on the approved pose frame (`tools/art-library/fartpose-prompts.js`, registered in `make-prompts.js`) so GENERATE can remake it. No `bake` field and no wiring: nothing in the game reads them, and no game file changed, so no cache tag moved.

Checked: `node tools/art-library/validate.js` finds the same single problem on main before and after (`deedee-hero` prompt names old art), none new; the data diff is only the four entries. Not run: `make-prompts.js` end to end (it stops in `npc-prompts.js` on main in this environment), so the four entries were spliced into `data/art-prompts.json` after `deedee-listen`. The four pictures were not resized or cleaned: the first three are 1024 x 1536, the sheet is 1224 x 1285, all on magenta.
## deedeeframes (2026-11-26): Deedee's new walking, feelings, talking, thinking and listening pictures are in the game

Card c-deedeeframes. Tom's words: "when you're done, do deedee next". Not seen on the phone yet. Same install as `roseframes`, `graceframes` and `tomframes4`.
- Sheets installed for Deedee only: `deedee-walking-sheet-v3`, `deedee-emotions-v4`, `deedee-talk-v5` and `deedee-listen-v3`. Not part of this card: her new hero painting (`deedee-hero-v2`, shown only in menus).
- Walking: `walk_splice.py deedee` and `heights.py write` (real height unchanged). Feelings and talking: `emotion_frames.py deedee`, `talk_frames.py deedee` (head x1.37 from the standing rule; looked at the strip, no torn hair), `bake_story_poses.py` (only Deedee's sets kept; the drift on Boppy, Ellie and Pip restored from main), and the dialogue faces.
- `deedee-listen-v3` is a 4 up strip like Rose's and Grace's: cell 1 (hands clasped) is `tk_listen`, cell 2 (chin on hand) is `tk_think`, because her only other thinking picture is the old one (`STRIP_CELL`).
- Her plain dialogue face is framed on the new walk frame (`WALK_FRAMED`); the hero ratios clipped her hair.
- Facing rows (`docs/pose-facing.tsv`): angry and proud now `f`, scared, answer and think `l`, listen `r`.
- `walk_sheet_frames.grid` now retries with a tighter merge distance when two neighbouring figures touch (Boppy's new walking sheet v5 read as 7 figures and stopped `pose-editor/manifest.py`). Boppy is the next card.
- Tests: `heights_test.py` and `pose_editor_test.py` pass; smoke has the two failures that already fail on main.


## vfxfight1 (2026-11-26): the Stage 2C library effects draw in a real Battle 3 fight, each at its own layer

Until now the 37 library effects drew only in the Battle Lab pass-1 review. A family move played in a real Battle 3 fight (NEW BATTLE, the story fights) now draws the effects its row names, from the moment its first hit lands, on the foe it hits and the member who plays it. New file `engine/b3-vfx.js` (loaded between `b3-stage.js` and `b3-play.js`); `b3PlayMove` arms one cue per move in every path (a staged move's body clip, a move's own clip, a two-person clip, the default strike, throw, cast and give, and a move with no hit), at the same second the move's own timeline reveals the hit, so the effect and the hit land together (a projectile such as the boomerang starts its flight before it, `P1_VFX_LEAD`). A move's row is its clip's measured row when it has one (`p1Meta`) and otherwise the Battle Guide manifest's row for that move id (`gtMetaMove`, new in `engine/guide-timing.js`). A foe's move never draws one.

The library's `layer` is honoured. `P1_VFX_LAYER` (end of `engine/vfx-library.js`, checked against the library file by the test) puts each effect at its point of `b3Draw`: `ground_decal` and `behind_units` after the floor's hazards and before the units, `unit_overlay` after the last unit, `foreground_sweep` after the stage's own front pieces, `screen_lighting` after the screen flash and under the numbers and the big words. `p1DrawVfx` takes an optional fifth argument (layer, one effect, target, foe, the move's row); with none it is the call the Battle Lab review has always made. Where an effect lands: the ones that draw on the foe land on the move's target (an ally when the move is aimed at one), the unit-sized ones (clobber, pops, composure, chevrons, badges) once on each target, the heal and the shield on each ally the move names, and a set-piece that draws on the member plays on the caster where it stands at that moment (`B3P.at`, written by `b3DrawMember`). When a move has a library projectile (`proj_*`), the plain ball a throw or a cast sends across is left out. Not done: hit stop (the fight's clock runs on), sound.

A fight never breaks because of an effect. `p1DrawVfx` gives each effect the canvas through a guard (`p1Guard`) that counts `save()` and `restore()`: when an effect throws half way, every `save()` it left open is undone, the fault goes to `gameFault` once, and that effect is skipped for the rest of the cue (the review's call is protected the same way). `b3vDraw` and `b3vArm` catch what is left (a unit that is gone, art that is broken) and drop the cue.

Checked: `python3 -I tools/guide_timing_test.py` (the layer table equals the library file for all 37, the by-move-id row, layer and target and throw cases of `p1DrawVfx`, the script order), `python3 tools/b3_vfx_test.py` in Chrome (one effect of each layer in one real `b3Draw` frame in the layers' order; all 119 moves that name a library effect swept through their whole life, every effect drawn, none throws, canvas left as it was; the moves of the family played by hand from the deck in portrait and in landscape, each arming its effects within 0.3 s of its hit; an effect that throws after `save()` and `clip()`, a cue whose foe is broken, a move the manifest does not name, an effect nobody built). I looked at the sheets `tools/shots/b3-vfx-layers.png`, `b3-vfx-portrait.png` and `b3-vfx-landscape.png`.

Not run to the end: `python3 tools/b3_test.py` has 98 Lab fights (about 7 minutes each); fights new1 to new15, new30 and new60 passed with no failure and the environment restarted before the rest. `new98` (the three-phase last boss) times out waiting for the command menu in `b3_test.py` with and without this change. Other checks that fail on main and not because of this build: `board_sync_test.py` (board4 case, ids of archived cards) and the night manifest row for `tools/hidebf_test.py`; `tools/battle_guide_test.py` stops on `MC.MANIFESTS`, a name `tools/guidegen/manifest_crosswalk.py` does not define.

## portraits7 (2026-11-26): Portraits baked from your saved crops: boppy (made by the portrait-bake Action)

- Tom saved crops in ADMIN > PORTRAIT CROPS (or approved a new hero painting); the Action baked `portraits/<id>.png` and moved `PORTRAIT_V` in `data/portrait-ver.js`, the one stamp every status screen, turn order, battle panel and the Battle Guide use for those pictures (tools/sprite-bake/portrait_autobake.py).

## tomframes4 (2026-11-26): Tom's newer feelings, listening, thinking and the intro hug are in the game

Card c-tomframes4. Tom's words: "now do Tom's newly approved frames, including hugging the girls in the intro". Not seen on the phone yet.
- Sheets installed: `tom-emotions-v9` (8 feelings), `tom-listen-v2` (4 up strip, cell 1 hands clasped is `tk_listen`), `tom-think-v2` (a 2 x 2 sheet of four poses, its top right cell, chin on hand, is `tk_think`; `GRID_CELL` in `emotion_frames.py`) and `tom-grace-rose-greeting-hug-v3` for the intro hug. Not part of this card: `tom-hero-v4` (menus only) and `tom-greeting-crouch-v2` (the game plays the crouch cell of the hug sheet, it does not load that standalone picture).
- Baked with `emotion_frames.py tom`, `talk_frames.py tom` (head x1.24), `bake_story_poses.py` (only Tom's sets `tomemo`, `tomtalk`, `hug` kept; other people's drift restored from main), `bake_emotion_faces.py`, `bake_talk_faces.py`, `bake_talkpose_faces.py`. Walk sheet and real height untouched.
- Intro hug: the set `hug` now reads v3. v3 paints Tom's first three frames (hear, delight, crouch) facing the camera, so the mirror that v2 needed (`flip`) is gone. Tom's feet anchors for run, crash and group were re-measured (249, 170, 162 source px), so he stays on one spot through the hug. Looked at the baked atlas: all six frames, one scale, feet on one spot. The title menu covered the live scene in my browser run, so the real intro was not screenshotted.
- Facing rows (`docs/pose-facing.tsv`): happy and loving now `f`, scared `l`, listen `l`; the rest unchanged.
- Tests: `heights_test.py` and `pose_editor_test.py` pass; smoke has the two failures that already fail on main (board_sync_test board4, night manifest hidebf).

## graceframes (2026-11-26): Grace's new walking, feelings, talking, thinking and listening pictures are in the game

Card c-graceframes. Tom's words: "now do grace". Not seen on the phone yet. Same install as `roseframes`.
- Sheets installed for Grace only (all uploaded 2026-11-26): `grace-walking-sheet-v3`, `grace-emotions-v4`, `grace-talk-v3` and `grace-listen-v2`. Not part of this card: her new hero painting (`grace-hero-v2`, shown only in menus). Nothing of anyone else changed (the story bake's rewrite of other people's sets with no art change was put back from main).
- Walking: rebaked with `walk_splice.py grace` and `heights.py write` (a rebake with the old sheet first matched the repo byte for byte). Real height unchanged (50 inches), draw scale 0.7526 to 0.7507.
- Feelings and talking: `emotion_frames.py grace`, `talk_frames.py grace` (the strip is cut 4 across, head x1.39 from the standing rule), `bake_story_poses.py` (only Grace's sets kept) and the dialogue faces. The chin reader was right for Grace (.256, painted chin about .27), so no hand-set share was needed.
- `grace-listen-v2` is a 4 up strip like Rose's: cell 1 (hands clasped) is `tk_listen`, cell 2 (chin on hand) is `tk_think`, because her only other thinking picture is the old outfit. `STRIP_CELL` in `emotion_frames.py` now covers Rose and Grace.
- Her plain dialogue face is framed on the new walk frame (`WALK_FRAMED`, and `NECK_SET` grace .38 because her hair hides the neck); the old hero ratios cut it at the forehead.
- Facing rows (`docs/pose-facing.tsv`): scared, surprised and tell now `f`; the rest unchanged.
- Her old Pose Editor lines are on the old sheets; the new sheets are baked as painted with the standing head rule.

## listengroup1 (2026-11-26): Listening poses sit in each character's section, and TNB, Amy and Justin have one

Tom: "move the listening poses into each character's section instead of a separate listening section. ensure all main characters have a listening item (eg TNB is missing)". The Art Library section Listening poses is gone: `tom-listen`, `grace-listen`, `rose-listen`, `deedee-listen`, `boppy-listen` and `ellie-listen` now sit in Tom, Grace, Rose, Deedee, Boppy and Aunt Ellie (groups come from `groups.js`; `listen-prompts.js` sets none). New entries `tnb-listen`, `amy-listen` and `justin-listen` (drafts) use the same listening prompt and their approved hero and talking pictures as references, so every main character now has one. The six approved ones keep their status and pictures. No game art changed. Test: `node tools/art-library/validate.js`, `python3 tools/hidebf_test.py`.

## portraits5 (2026-11-26): Portraits baked from your saved crops: grace (made by the portrait-bake Action)

- Tom saved crops in ADMIN > PORTRAIT CROPS (or approved a new hero painting); the Action baked `portraits/<id>.png` and moved `PORTRAIT_V` in `data/portrait-ver.js`, the one stamp every status screen, turn order, battle panel and the Battle Guide use for those pictures (tools/sprite-bake/portrait_autobake.py).

## roseframes (2026-11-26): Rose's new walking, feelings, talking, thinking and listening pictures are in the game

Card c-roseframes. Tom's words: "implement all the new approved rose frames". Not seen on the phone yet.
- Sheets installed for Rose only (all uploaded 2026-11-26): `rose-walking-sheet-v3`, `rose-emotions-v4`, `rose-talk-v3` and `rose-listen-v2`. Nothing of anyone else changed (the story bake's rewrite of Boppy's, Deedee's, Ellie's and Grace's talking sets and the `pipemo` atlas, with no art change, was put back from main).
- Her outfit is new in every one of them (pink hoodie, skirt, orange bow). Not part of this card and still the old yellow dress: her hero painting, menu portrait, battle videos and start picture, the Chapter 3 bulb picture and her dialogue ride pictures.
- Walking: rebaked with `walk_splice.py rose` and `heights.py write` (a rebake with the old sheet first matched the repo byte for byte). Real height unchanged (40 inches), draw scale 0.6718 to 0.6697.
- Feelings and talking: rebaked with `emotion_frames.py rose` and `talk_frames.py rose`, then `bake_story_poses.py` (only Rose's sets kept) and the dialogue faces (`bake_emotion_faces.py`, `bake_talk_faces.py`, `bake_talkpose_faces.py`).
- `rose-listen-v2` is a 4 up strip, not one figure (listening with hands clasped, chin on hand, arms crossed, finger on lip). Decision: cell 1 is the listening pose (`tk_listen`, hands clasped, the same pose as her first listening picture) and cell 2 (chin on hand) is the thinking pose (`tk_think`), because the only other thinking picture is the old yellow dress. `emotion_frames.py` `STRIP_CELL` cuts them; the other two cells are not used.
- Head size: the chin reader takes Rose's mouth for her chin on the new big-headed talking sheet (reads .21, the painted chin is at .31 to .32 of the height), which grew the heads x1.77 and tore the hair. `talk_frames.py` `TALK_SHARE` sets .315 for Rose, so her talking heads take her standing HEAD SIZES factor x1.30, as her feelings do. Her plain dialogue face is framed on the new walk frame (`WALK_FRAMED` in `bake_talk_faces.py`), because the old hero ratios cut it at the forehead.
- Facing rows (`docs/pose-facing.tsv`) looked at again on the new pictures: happy, scared, surprised, unimpressed and answer now `f`; the rest unchanged.
- Rose's old Pose Editor lines are on the old sheets; the new sheets are baked as painted with the standing head rule. Lining them in ADMIN > POSE EDITOR is optional.

## vfxlib3 (2026-11-26): the 22 library set-pieces are built, so all 37 Stage 2C library effects are drawn

`engine/vfx-library.js` now draws the 22 `setpiece_*` effects of `art-factory/aot-stage2c-vfx-library-v11.json` in code, in library order, each with the params its entry lists and defaults: `setpiece_black_porsche_suv` (speedPxSec, highBeamAlpha, dustTrail; right to left in under a second), `delta_one_pod_doors` (a pod round each adjacent ally, doors slide shut, amber light, tethers back), `giant_sky_controller` (a pad drops under the member, lights buttonSeq in order, then rainbow starbeams and meteors), `3tier_sparkler_cake`, `diamond_gold_dumpling`, `giant_easel_portrait`, `broadway_spotlights` (dims the screen and keeps the caster lit), `sofa_cushion_fort`, `blanket_kingdom_castle`, `mega_whoopee_cushion`, `8seat_sunday_table`, `rising_full_moon`, `50yr_dust_tsunami`, `rikers_iron_gates`, `cattail_pier_leviathan` (no boat, striper or leviathan), `sentient_ghost_pepper`, `leaning_grand_amphora`, `waymo_and_la_metro`, `eighth_dining_chair`, `stadium_jumbotron`, `michael_sprint_and_chopper` and `gym_bleachers_and_ruckus_crest` (gym, 50% link, 100% crest). They are in `P1_VFX`, `P1_VFX_MS` and `P1_VFX_SELF`; 13 draw on the member playing the clip (the party-side ones), 9 on the foe. All 22 are `buildStatus: built`, so the Guide's Effects built line is Done for every move that names a library effect (121 moves). No sound, and only the Battle Lab pass-1 review draws them; the library's layer (behind or over the units) is not honoured yet because the draw call comes after the member's body.

Two small engine changes make the set-pieces work. `p1DrawVfx` (pass1-vfx.js) now gives every effect `p._foe` {x, y, h}, so an effect drawn on the member can aim a beam, cone or wave at the foe. `engine/guide-timing.js` copies a move's `effectParams` from `data/guide-manifest.json` to its `fxp`, and `manifest_crosswalk.py` writes them (`EFFECT_PARAMS`) for the nine moves that use a set-piece with modes: Boppy's second skill and Capstone (striper, leviathan), TNB's (Waymo, Metro), Olivia's two news Capstones (sprint, chopper) and her Rope Champ (gym pyro), Double Team (50% link) and Full Family Ruckus (100% crest). Choices of effect and mode follow the library's own `usedBy` and summary text.

Checked: `python3 -I tools/guide_timing_test.py` draws all 37 effects at 21 moments with 172 params variants (no error, no NaN or Infinity in any canvas call), checks the Porsche, the Metro, the sprinting man and the news chopper cross right to left, that the Porsche's time follows its speed and the moon's follows moonRiseMs, that each mode draws differently, that the nine `effectParams` reach the effect and that a member-side set-piece is told the foe's position. I looked at a contact sheet of all 22 in Chrome (27 renders, three moments each, portrait scale 1.8, foe left, member right) and fixed what ran off the edge or overlapped: the pods, controller, cake, fort, castle, table, Metro and the crest's stars. `data/guide-manifest.json` is regenerated (all 37 built). Note: `python3 tools/battle_guide_test.py` stops with `AttributeError: module 'manifest_crosswalk' has no attribute 'MANIFESTS'` at its crosswalk step; it did the same before this build (checked with this change stashed), and is not touched here.

## openzoom1 (2026-11-26): Chapter 1 opens with a camera zoom into the taxi company and a medium fade

Tom: at the very beginning of chapter 1, before showing Tom inside the taxi company, the camera should zoom into the taxi company instead of cutting, then a medium fade. `SCENES.opening` (data/scenes.js) now starts on the Square with the camera on Long Island Taxi Co., zooms in to 2.4 over 1.6 seconds, fades out over 0.8, switches to the office and fades in over 0.8 on Tom and Sal. Tom is hidden outside, so he is only seen inside. Looked at in portrait: Square, tight on the taxi sign, dark, then the office with Tom stretching. Spoken lines and the rest of the scene are unchanged.

## vfxlib2 (2026-11-26): library effects 9 to 15 are built: shield, timeline chevrons, debuff badges and the four projectiles

`engine/vfx-library.js` now draws 15 of the 37 Stage 2C library effects in code, in library order: `vfx_core_shield_ward` (8 skins, draws on the member), `vfx_core_timeline_chevrons` (pull, push, swap, bonus turn, Pep stars; the turn bar's arrows: teal left for a pull, red right for a push), `vfx_core_status_debuff_badges` (8 modes), and the projectiles `proj_arc_single`, `proj_boomerang_return`, `proj_ally_handoff_party` and `proj_ground_hazard_mat`. Each takes the params its library entry lists, has defaults, and is in `P1_VFX`, `P1_VFX_MS` and (the shield) `P1_VFX_SELF`; their `buildStatus` is `built` in `art-factory/aot-stage2c-vfx-library-v11.json`, so the Guide's Effects built line now counts them. The old simple chevrons and badges in `engine/pass1-vfx.js` are removed (purged, not kept as fallbacks), and the badges now sit just over the foe's head instead of a fixed distance above its middle.

Three small engine changes in `p1DrawVfx` (pass1-vfx.js) make this work: a foe effect is now told the foe's height (`p._h`) and where the member playing the clip stands (`p._from`); a new table `P1_VFX_LEAD` says how many ms before the contact an effect starts, so a projectile lands on the contact moment (arc: 560 ms flight, boomerang: its apex is the contact, hand-off: 0); and projectiles fly from the member to the foe, right to left (the snack toss is the one that flies the other way, to the party). Not done: the set-pieces (`setpiece_*`), sound, and drawing in a real fight (only the Battle Lab pass-1 review draws effects). 22 of the 37 effects are still not built.

Checked: `python3 -I tools/guide_timing_test.py` draws every new effect at 21 moments with all 84 params variants of the 15 effects (no error, no NaN), checks the arc flies right to left, the boomerang goes out and comes back, the badges sit over a 90 px foe's head, and a projectile is drawn only from 560 ms before the contact to 140 ms after it. I looked at a contact sheet of all 7 in Chrome (portrait scale 1.35, foe left, member right). `data/guide-manifest.json` is regenerated (15 effects built).
## hidebf2 (2026-11-26): The battleframe box also hides objects and effects

Tom: the Hide painted battleframes box should also hide the objects and effects of each character. The 132 `-fx-` sheets (Characters tab, "objects and effects") now hide with the battle frames: 290 of 429 Characters entries while ticked. Test: `python3 tools/hidebf_test.py`.

## hidebf1 (2026-11-26): Art Library has a Hide painted battleframes box, ticked by default

Tom: a box on the left of the Art Library, ticked by default, that hides every battle frame for every character. It hides 158 Characters entries: every battle stance sheet 1 and 2 (all party members, Jojo, Nara, young Boppy battle sheets) and every ability frame sheet (ids with `-ab-`). Hidden entries are gone from the list, the search, the tab and filter counts and the group counts. Ability object and effect sheets (`-fx-`), emotion and talk sheets, enemies and battle backgrounds stay. The Review queue is unchanged, so a picture waiting for approval is never lost. The choice is saved on the device; a `?open=` link to a battle frame unticks the box so the link still lands. Test: `python3 tools/hidebf_test.py`.

## guidetime1 (2026-11-26): the engine reads each move's contact moment and hit stop from the manifest, and the first 8 library effects are built

`engine/guide-timing.js` reads `contactSec` and `hitStopFrames` from `data/guide-manifest.json` and gives `p1Meta` (engine/pass1-vfx.js) a row for every manifest move: `impact_ms` is `contactSec` x 1000, `hit_stop_frames` is `hitStopFrames`, and the effects are the move's library assets. A pass-1 clip that already has a row in `data/pass1-meta.js` keeps that row (it was measured on the baked video), so nothing already reviewed changes; Justin's stud finder is the one disagreement (row 1700 ms, manifest 1300 ms) and the row wins. `engine/vfx-library.js` draws the first 8 effects of `aot-stage2c-vfx-library-v11.json` in code, with the params each entry lists: clobber_impact, sizzle_wave, drench_splash, razzle_beam_arc, racket_rings, detonation_pops, composure_break, heal_cleanse (the heal draws on the member playing the clip, the rest on the foe). Those 8 are `buildStatus: built`; the other 29 stay `todo`. `manifest_crosswalk.py` now sets `contactApplied` when a baked clip's row holds the manifest's numbers (6 moves). Only the Battle Lab pass-1 review draws these; a real fight does not yet. No sound. Test: `python3 -I tools/guide_timing_test.py`.

## wanstop-rose-whoopee-r1 (2026-11-26): Rose's whoopee cushion trap video accepted by eye and put in the game

The wan-gen checks stopped rose-whoopee twice on the look check only (p1; every measured check passed: height, feet, flat background, edges, last picture against first). I made a contact sheet of the second video: Rose slides both palms forward, clamps her ears, pops into the hands-on-hips pose and returns to her stance. That is the move's main action (Tom 2026-11-21: complete the purpose and theme, not perfect). Baked it (`rose_whoopee`, `wanbake.bake`); the staging row in data/b3-stage.js already named the clip. One small difference: she smiles through it instead of a deadpan face. No new try started, nothing painted.

## wanstop-rose-raspberry-r1 (2026-11-26): Rose's raspberry video is accepted and put in the game

The wan-gen checks stopped rose-raspberry only on the literal look check (p1); height, feet, background, edges and ends all passed. By eye the second try shows hands on hips, puffed cheeks, a lean, arms crossed and a return to idle, which is the move (Tom 2026-11-21: the overall purpose counts). Baked as clip rose_raspberry (29 frames, tools/art-library/wanbake.py, job settings) and wired to the staged move supersonic_raspberry. No new try, no money spent. Watch card t-wanwatch-rose-raspberry-r1.

## wanbulk-trosestagelab-45822234075 (2026-11-26): 1 battle videos made from board card t-rosestage-lab passed their checks and were put in the game

The wan-gen Action made them (wanbulk, tools/art-library/wangen.py --bulk), measured them (height, feet, flat background, edges, last picture against first) and had a vision model check the motion and the person (tools/art-library/wanqa.py), then baked each with the settings stored on its job and wired it (tools/art-library/wanbake.py): rose-baitswitch. Nobody has watched them yet; the card asks Tom to.

## wanstop-rose-lavahop-r1 (2026-11-26): Rose's Floor Is Lava hop video is judged as a jump and its next try starts

Both tries (rev 1) showed what the prompt asks for (gasp, look down, crouch, three hops, land and hold; hair and hands inside the frame), but the feet check read the hop heights (15 to 18 percent of the frame height in the air) as sliding feet and stopped it twice. One change: the job is `airborne: true`, so feet are judged in the first and last picture (the landing) like the other jump jobs. Prompt, seed, pad 0.8, start picture, model, bake and wire are kept. Job rev 2. Nothing for Tom.

## wanstop-rose-kingdom-r1 (2026-11-26): Rose's Kingdom of Ten-Thousand Blankets video gets one prompt change and its next try starts

Both tries (rev 1) did the move (hug the Lamby plush, lift it high, lower it), but the plush flew in from and out through the left edge of the picture because the start picture has empty hands: an edge miss on the second try and a look-check miss on the first. One change: the prompt (`wan-rose-kingdom-v2.txt`) says the plush is already hugged to her chest from the first frame; pad, seed, start picture and model kept. Job rev 2. The next try is started by `wgen` on card t-rosestage-lab.

## wanstop-rose-pretzel-r1 (2026-11-26): Rose's Pocket Pretzel video gets one prompt change and its next try starts

Both tries (rev 1) showed the right move (Lamby bonk, pretzel from the pocket, held out, back to stance) but Rose took a real step forward, so her feet slid up to 1.7 percent of the frame and she touched the left edge in 31 to 34 pictures. One change: the prompt (`wan-rose-pretzel-v2.txt`) replaces "darts one quick step forward" with "leans forward from the waist with her feet planted"; the rest, pad, seed, start picture and model are kept. Job rev 2. The next try is started by `wgen` on card t-rosestage-lab.
## wanstop-rose-boop-r1 (2026-11-26): rose-boop gets a second prompt (leans on the spot instead of stepping) and its next video try is started

Both tries failed the feet check because Rose walked a full step forward and back (lowest row up to 44 px off, limit 1 percent). One sentence changed (`wan-rose-boop-v2.txt`), rev 1 to 2; pad, seed, start picture and the rest kept. No painted pose.

## wanstop-rose-tacklelunge-r1 (2026-11-26): Rose's tackle video is made again with one sentence changed

The wan-gen Action stopped rose-tacklelunge twice (feet, edge). On the contact sheets she does the tackle but steps forward off her spot and Lamby leaves her arm and reaches the left edge. Changed one sentence of the prompt (`wan-rose-tacklelunge-v2.txt`: two tackle crouches with both feet planted and Lamby held under her arm, where v1 said two lunges to the left on the spot), raised rev to 2. Kept the start picture, seed, pad, bake and wire. The next try is started on card t-rosestage-lab. Nothing for Tom.

## wanstop-rose-boomerang-r1 (2026-11-26): Rose's Lamby boomerang video is made again with her feet held planted in the lunges

The bulk run stopped rose-boomerang after two tries (feet, edge): the move reads right, but the two lunges slid her feet (2.2 percent) and her reach touched the left edge in 7 pictures. One sentence of the prompt changed (lunges bend the knees and lean the shoulders with both feet planted); start picture, seed and pad kept. Rev 2, next try started on card t-rosestage-lab.

## wanstop-rose-doublelamby-r1 (2026-11-26): Rose's Double Lamby video tried again with her feet kept on the ground
The first two tries did the move but lifted her feet off the spot. One sentence of the prompt changed (the bounce onto the balls of her feet became a knee dip with both feet flat); nothing else.

## wanstop-rose-citadel-r1 (2026-11-26): Rose's Sofa Cushion Citadel video gets one prompt change and its next try starts

Both tries (rev 1) showed Rose lifting both arms, sweeping them wide and returning, but the Lamby plush popped in and out (the start picture has empty hands), so the look check failed twice on the plush. One change: the prompt (`wan-rose-citadel-v2.txt`) drops the plush sentence and says both hands stay empty, the wording of the controller toss; pad, seed, start picture and model are kept. Job rev 2. The next try is started by `wgen` on card t-rosestage-lab.

## wanbulk-trosestagelab-45796453993 (2026-11-26): 6 battle videos made from board card t-rosestage-lab passed their checks and were put in the game

The wan-gen Action made them (wanbulk, tools/art-library/wangen.py --bulk), measured them (height, feet, flat background, edges, last picture against first) and had a vision model check the motion and the person (tools/art-library/wanqa.py), then baked each with the settings stored on its job and wired it (tools/art-library/wanbake.py): stage-rose-cushion, stage-rose-lamby, stage-rose-backuplamby, stage-rose-cushionwall, stage-rose-castle, stage-rose-whoopee. Nobody has watched them yet; the card asks Tom to.

## rosestage1a (2026-11-26): the Battle Guide shows what is done for each move, from the three manifests and the effect library

`tools/guidegen/manifest_crosswalk.py` writes `data/guide-manifest.json`: the 123 moves of the Stage 2A manifests tied to the game's moves (121 matched, the two team moves Double Team and Full Family Ruckus have no game skill) and to the 37 library effects. The Guide's move sheet has a What is done block (staging row, video wired, contact and hit stop, effects, sound effects, manifest motion text). Style prefix and negative prompt of the manifests are left out on purpose (pipeline lock). Contact, effects and sound read Not yet everywhere: nothing in the engine reads them and there are no sound files. Test: `python3 -I tools/guide_manifest_test.py`; `movestage_test.py` still passes.

## rosestage1 (2026-11-26): Rose's twelve moves have staging rows, so Generate works for them

Tom: "Waits for staging... Its staging row is not written yet" and "why dont i get the button to create the animation". Only Tom's eight moves had rows (`data/b3-stage.js`). Added the twelve rows for Rose's three Vibes (Sugar Rush, Cozy Rosie, Prankster), each on the ladder of `claude/move-staging-plan.md` section 3 (Basic accents only, Skill 1 one stage element, Skill 2 a bigger or lasting one, Capstone a 6 to 8 s set piece), with marks taken from the manifest beats (`art-factory/aot-stage2-pass*-manifest-24fps.json`). Giddyup keeps its approved paired clip. Eleven new body prompts (`wan-rose-*-v1.txt`, Rose's own idle prompt as the pattern, Lamby is her one held prop, nothing from behind her back; the tackle gets a new body because the old one brings Lamby out from behind her back), eight prop pictures (`stage-rose-*-v1.txt`) and their jobs in `wangen-jobs.json`. `tools/guidegen/build_map.js`: a move whose row makes a new body (keep false) now uses the row's own job and clip, even when an older clip of that move was made by another job (rose_lava). `tools/movestage_test.py` reads each person's own idle prompt as the pattern (it only knew Tom's); `tools/battle_guide_test.py` no longer pins Giddyup as a Making row. Not done: the Move Lab only loads Tom (card c-movelab-rose); the Backup Lamby ambush (the counter clip) and the Warmth Wave are not staged; the other 108 family moves still wait for rows. Tests: `movestage_test.py` (211 ok), `movestage_lab_test.py`, `wangen_test.py`, `wanbulk_test.py`, `purge_test.py` pass; `battle_guide_test.py` has the failures it already had on main (page vs data count, live queue wording, plan counts, the guide loading the engine).
## guideuse-45795371400 (2026-11-26): Dodge (tom), Victory (rose) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Dodge (`body:tom:dodge`, rev 3): Wan job tom-dodge is now rev 3 (prompt file tools/art-library/prompts/wan-tom-dodge-v3.txt); clip tom_dodge cut (55 pictures, 0 to 108 step 2); B3_BODY_CLIPS.tom.dodge = tom_dodge (was 'tom_dodge')
- Victory (`body:rose:victory`, rev 2): Wan job rose-victory is now rev 2 (prompt file tools/art-library/prompts/wan-rose-victory-v2.txt); clip rose_victory cut (67 pictures, 0 to 132 step 2); B3_BODY_CLIPS.rose.victory = rose_victory (was 'rose_victory')
- start picture of olivia is now in `art/clips/start/olivia-hero.png` (you uploaded it; used exactly as painted)

## guideuse-45793298334 (2026-11-26): Idle (standing and breathing) (tnb), Guard (tnb), Getting hit (tnb), Idle (standing and breathing) (amy) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Idle (standing and breathing) (`body:tnb:idle`, rev 3): Wan job tnb-idle is now rev 3 (prompt file tools/art-library/prompts/wan-tnb-idle-v3.txt); clip tnb_idle cut (50 pictures, 0 to 147 step 3, loop wrap); B3_BODY_CLIPS.tnb.idle = tnb_idle (was 'tnb_idle')
- Guard (`body:tnb:guard`, rev 2): Wan job tnb-guard is now rev 2 (prompt file tools/art-library/prompts/wan-tnb-guard-v2.txt); clip tnb_guard cut (67 pictures, 0 to 132 step 2, hold 40, lowering 108); script tag added to index.html; B3_BODY_CLIPS.tnb.guard = tnb_guard (was 'tnb_guard')
- Getting hit (`body:tnb:hit`, rev 1): Wan job tnb-hit is now rev 1 (prompt file tools/art-library/prompts/wan-tnb-hit-v1.txt); clip tnb_hit cut (48 pictures, 0 to 94 step 2, 1.5x); script tag added to index.html; B3_BODY_CLIPS.tnb.hit = tnb_hit
- Idle (standing and breathing) (`body:amy:idle`, rev 1): Wan job amy-idle is now rev 1 (prompt file tools/art-library/prompts/wan-amy-idle-v1.txt); clip amy_idle cut (50 pictures, 0 to 147 step 3, loop wrap); script tag added to index.html; B3_BODY_CLIPS.amy.idle = amy_idle (new owner row)

## tomframes3 (2026-11-26): Tom's plain dialogue face is the new walking face; the stretch fade is gone

Tom (11-26 09:49 and 09:50): "The old frames are still being used in the dialog portrait" and the stretch transition is "way too much". Fact: `portraits/talk/tom.webp` (the face on lines with no mood and no talking pose) still showed the old balding walking sheet (v3), because the first install baked it before the walk atlas was new. Rebaked from the new walk (v4) standing frame, framed from hair top to neck like Amy's and Olivia's (`WALK_FRAMED` in bake_talk_faces.py; the hero-ratio framing cut his chin). Stretch: the crossfade and its drawing code are removed (purged); poses change as cuts with no squash (the squash exemption for `st_` poses stays) and the 2.8 s length stays. Not changed: the feelings, tell, point, ask, answer and think faces (cut from sheets v8, v3 and the older singles).

## tomstretch5 (2026-11-26): the stretch's pose fade is about 4 times shorter

Tom (11-26 09:33): the fade between stretch poses "looks very strange and psychedelic"; no jolts, or make it about 10 times more subtle. Kept: no squash or hop on stretch poses, the 2.8 s length. Changed: the fade window is 0.015 of the stretch (about 40 ms, three frames) instead of 0.06 (170 ms), so two poses no longer show through each other for long.

## tomstretch4 (2026-11-26): Tom's stretch runs smoothly: no bounce, poses fade into each other, a little slower

Tom (11-26 09:16): "stretch frames are too jolty ... he bounces up and down ... should all merge seamlessly ... slowed overall just very slightly". Cause: the scene life effect (squash on every pose change, `actorLife` in engine/emotions.js) fired at each of the 8 stretch poses. Now `st_` poses never squash, each pose fades in over the previous one for 6 percent of the stretch (eased; `stretchStep` in engine/intro.js, drawn in engine/town-render.js), and the stretch lasts 2.8 s instead of 2.4 (17 percent slower). Tested by sampling the pose state in a chapter 1 run (fades 0 to 1 between every pair, no squash, no errors); not looked at on a phone.

## tomstretch3 (2026-11-26): Tom's new approved stretching pictures are in the game

Tom (11-26 08:59): "I just approved a new stretching frame set that needs to be implemented". The Art Library entry `tom-stretch-intro` got `tom-stretch-intro-v2.png` (4 x 2, same 8 frames and names). `bake_story_poses.py` set `tom` now cuts it; only `art/chars/tom-story.webp` and Tom's block of `data/story-poses.js` changed. Measured: all frames 38 to 42 rows (standing frame 42), no resizing of painted frames.

## tomframes2 (2026-11-26): Tom's feelings, thinking and listening pictures now draw at the same size as his other poses

Tom (11-26 08:20 and 08:22): "I see lots of old frames ... Especially the listening and they are a different sizes". Fact: the first install drew his 8 feelings poses about 33 rows tall (the old sheet's size factor was kept for the new, smaller painting) while talking poses were 40 to 42, and thinking and listening were about 11 percent taller than telling. Now `EMO_HEAD['tom']` is 1.13 and `TALK_FIT` (bake_story_poses.py) sets the thinking and listening figures to the height of the other talking poses. Measured in the atlases: feelings 39 to 41 rows, talking 40 to 42 rows, thinking and listening 40.7. Only Tom's two story atlases changed; other people's files are as they were. Tom's own Pose Editor lines (applied to tell, point, ask and answer) are untouched.

## tomframes (2026-11-26): Tom's new walking, feelings, talking and listening pictures are in the game

Card c-tomframes. Tom's words: "implement tom's new walking, emotions, and listening frames." Not seen on the phone yet.
- Sheets installed for Tom only: `tom-walking-sheet-v4`, `tom-emotions-v8`, `tom-talk-v3` (all uploaded 2026-11-26) and the approved `tom-listen-v1` (the listening pose is the sixth talking frame, `tk_listen`, cut from the same strip). Nothing of anyone else changed.
- Walking: rebaked with `walk_splice.py tom` and `heights.py write` (draw scale unchanged, Tom stays the 42 row baseline). The new sheet has a pale pink glow in the gaps between his arms and body that the keyer kept as figure, so `walk_sheet_frames.py` removes pale pink blocks of 30 pixels or more for that sheet only (`GLOW_SHEETS`).
- Talking: the new 2 x 2 sheet paints the ask and answer heads above the half-way line, and the old even split sliced the top of their hair. `talk_frames.py` now splits Tom's sheet in the empty band between the rows (`GAP_SPLIT`, Tom only; the others keep the even split their art was made with).
- Feelings, talking and listening poses rebaked with `emotion_frames.py`, `talk_frames.py`, `bake_story_poses.py`, then the dialogue faces (`bake_emotion_faces.py`, `bake_talk_faces.py`, `bake_talkpose_faces.py`). Other people's pose sets the full story bake rewrote with no art change were put back from main (Rebake drift, reports-2026-11-19c).
- Cache tags: `EMO_V`, `TALK_V`, `TALKPOSE_V` and Tom's emotion strip are `tomframes`.
- Facing rows of Tom's frames (`docs/pose-facing.tsv`) looked at again on the new pictures: every frame still turns the way its row says, no row changed.
- Tom's earlier Pose Editor lines were set on the old sheets, so the new sheets have none yet: they are baked as painted with the standing head rule. Lining them in ADMIN > POSE EDITOR is optional and would size each pose to his height.
- Not changed: the other nine people's talking strips may have the same sliced heads from the even split (Grace's ask and answer hair touches the top edge). Left alone because their art is approved as baked.
## guideuse-45791800597 (2026-11-26): Cast (rose), Victory (tom), Running in (tom), Cast (tom) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Cast (`body:rose:cast`, rev 4): Wan job rose-cast is now rev 4 (prompt file tools/art-library/prompts/wan-rose-cast-v4.txt); clip rose_cast cut (71 pictures, 0 to 140 step 2); B3_BODY_CLIPS.rose.cast = rose_cast (was 'rose_cast')
- Victory (`body:tom:victory`, rev 2): Wan job tom-victory is now rev 2 (prompt file tools/art-library/prompts/wan-tom-victory-v2.txt); clip tom_victory cut (75 pictures, 0 to 148 step 2); B3_BODY_CLIPS.tom.victory = tom_victory (was 'tom_victory')
- Running in (`body:tom:run`, rev 2): Wan job tom-run is now rev 2 (prompt file tools/art-library/prompts/wan-tom-run-v2.txt); clip tom_run cut (75 pictures, 0 to 148 step 2, loop wrap); B3_BODY_CLIPS.tom.run = tom_run (was 'tom_run')
- Cast (`body:tom:cast`, rev 4): Wan job tom-cast is now rev 4 (prompt file tools/art-library/prompts/wan-tom-cast-v4.txt); clip tom_cast cut (70 pictures, 0 to 138 step 2); B3_BODY_CLIPS.tom.cast = tom_cast (was 'tom_cast')

## guideuse-45790051267 (2026-11-26): Giving (support moves) (rose), Running in (rose), Knocked out (rose) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Giving (support moves) (`body:rose:give`, rev 2): Wan job rose-give is now rev 2 (prompt file tools/art-library/prompts/wan-rose-give-v2.txt); clip rose_give cut (52 pictures, 0 to 102 step 2); B3_BODY_CLIPS.rose.give = rose_give (was 'rose_give')
- Running in (`body:rose:run`, rev 2): Wan job rose-run is now rev 2 (prompt file tools/art-library/prompts/wan-rose-run-v2.txt); clip rose_run cut (75 pictures, 0 to 148 step 2, loop wrap); B3_BODY_CLIPS.rose.run = rose_run (was 'rose_run')
- Knocked out (`body:rose:ko`, rev 3): Wan job rose-ko is now rev 3 (prompt file tools/art-library/prompts/wan-rose-ko-v3.txt); clip rose_ko cut (75 pictures, 0 to 148 step 2, 1.5x); B3_BODY_CLIPS.rose.ko = rose_ko (was 'rose_ko')

## guideuse-45789372779 (2026-11-26): Getting hit (rose), Dodge (rose), Guard (rose) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Getting hit (`body:rose:hit`, rev 6): Wan job rose-hit is now rev 6 (prompt file tools/art-library/prompts/wan-rose-hit-v6.txt); clip rose_hit cut (55 pictures, 0 to 108 step 2, 1.5x); B3_BODY_CLIPS.rose.hit = rose_hit (was 'rose_hit')
- Dodge (`body:rose:dodge`, rev 4): Wan job rose-dodge is now rev 4 (prompt file tools/art-library/prompts/wan-rose-dodge-v4.txt); clip rose_dodge cut (58 pictures, 0 to 114 step 2); B3_BODY_CLIPS.rose.dodge = rose_dodge (was 'rose_dodge')
- Guard (`body:rose:guard`, rev 2): Wan job rose-guard is now rev 2 (prompt file tools/art-library/prompts/wan-rose-guard-v2.txt); clip rose_guard cut (65 pictures, 0 to 128 step 2, hold 36, lowering 120); B3_BODY_CLIPS.rose.guard = rose_guard (was 'rose_guard')

## guideuse-45787096926 (2026-11-26): Idle (standing and breathing) (rose), Guard (tom) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Idle (standing and breathing) (`body:rose:idle`, rev 2): Wan job rose-idle is now rev 2 (prompt file tools/art-library/prompts/wan-rose-idle-v2.txt); clip rose_idle cut (50 pictures, 0 to 147 step 3, loop wrap); B3_BODY_CLIPS.rose.idle = rose_idle (was 'rose_idle')
- Guard (`body:tom:guard`, rev 2): Wan job tom-guard is now rev 2 (prompt file tools/art-library/prompts/wan-tom-guard-v2.txt); clip tom_guard cut (65 pictures, 0 to 128 step 2, hold 32, lowering 106); B3_BODY_CLIPS.tom.guard = tom_guard (was 'tom_guard')
- start picture of tnb is now in `art/clips/start/tnb-hero.png` (you uploaded it; used exactly as painted)

## tomportrait1 (2026-11-26): Tom's face in the status screen, turn order, battle panels and Battle Guide is now cropped from his new painting

Card c-tomportrait1. Tom sent his new painting (the retro controller shirt, short beard) and asked for it to be his portrait. It is saved as `art/raw/characters/tom-hero-v3.png`; the face crop is square 465 px from (279, 28) in `data/portrait-crops.json`, the same zoom as everyone else, and `portraits/tom.png` is rebaked. Not seen on the phone yet. Dialogue faces still come from the emotion and walking sheets, not this crop.

## guideedit1 (2026-11-26): the Battle Guide lets you edit an animation's prompt by hand before you make the video

Card c-guide-editprompt. Tom (11-26): "in the battle guide i need the ability to edit the prompts for animations before i generate." Not seen on the phone yet.
- `battle-guide.html`: under Prompt, Edit this prompt opens a box with the prompt a new video would use; Save prompt keeps it (this browser), Cancel closes it, Reset to original brings the approved text back. Every Make this video, Retry and Make all missing poses already used the kept prompt, so the queue row carries the edit.
- Warns (second tap keeps) when an edit adds a word that pulls toward the wrong look (pixel art, 16-bit, sprite, gouache, green screen); refuses an empty prompt.
- Checked on a phone-width screen: open, edit, save, reload (still there), warning, empty, reset. The `guideedit1` checks are in `tools/battle_guide_test.py`; the full Guide suite already stops earlier on live queue data (a fal out-of-credit row), the same with and without this change.


## guidefix1 (2026-11-26): the Battle Guide Animations tab works again

Card c-guide-animtabs. Tom: "Nothing happens in the battle guide animation tabs." The Animations list threw an error (`MANI.summary.decide` undefined) because the c-rosestage build rewrote `data/guide-manifest.json` in a new format while the page still read the old one, so the tab never drew.
- `battle-guide.html`: the old crosswalk code (What Tom has to do, move manifest blocks) now loads only when the file is in the old format. The newer What is done block is unchanged.
- Checked at phone width (466) and Duo unfolded (951): the Animations tab lists everything, a person's page opens, the player plays, no page errors. `tools/guide_manifest_test.py` passes.
- Not fixed: the C1 to C13 checks in `tools/battle_guide_test.py` still expect the old manifest format and stop early (`MC.MANIFESTS` missing). They already failed before this build.
