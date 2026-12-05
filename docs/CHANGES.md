## v12pins (2026-12-04): Battle spec v12.1 Stage D: the 20 signature passives, the Family Scrapbook with its Pins and Pin slots, from chapter 7

Card c-v12pins, Stage D. Spec `claude/battle-spec-v12.1.md` 0.1, 0.4, 1.2, 1.4, 2.7 and section 3; handoff `docs/handoff/v12pins.md`; rules `docs/BATTLE3.md` "What Stage D holds".

- **20 passives:** each signature item (13 live, 7 new Charms) carries the passive its spec row prints, in the spec's words and numbers (`data/b3-pins.js`). Before chapter 7 they do nothing; a rule check plays chapter 1 to 6 fights with each item worn and compares them with no item.
- **Drops and selling:** every one of the 20 is a certain drop the first time (the 7 new ones from one boss of their chapter) and none can be sold; every other drop chance and every live price is unchanged.
- **The win counter:** from chapter 7 each win with a signature item worn counts for that item; the 4th win draws its Pin into the Family Scrapbook for good, and the victory card says so.
- **The Pin slot:** one per person from chapter 7, gives the passive only, one person per Pin, and the same passive never counts twice on one person. The save and the loadout have new fields with a migration that changes nothing the second time.
- **The Scrapbook page:** a new Pins tab in the menu book (phone first, 44 px taps), with each person's Pin slot and the 20 Pins. Every Pin has a picture entry (`engine/b3-pictures.js`); the 7 new items have Art Library notes and a 19th item sheet.
- **Rose Mode** wears the first Pin in the Scrapbook that nobody else wears.
- **Checks:** `tools/b3-check-v12g.js`, `tools/b3_pins_test.py`; the item banner, item picture, migration and Stage 4 tests were updated for the new items, the empty Scrapbook in every save and the sixth tab. No monster number moved and no fight check was loosened.
- **Not built:** Bonds, Tag Team rules, Combo Attack, riders and auras (Stage E). No clip, no new spoken line.
## studiopilot1a (2026-12-04): the studio pilot's plan for Overhead-Bin Bag Bash is written, waiting for Tom's go

Docs only, nothing paid, no game file changed (full test skipped: docs and board only). claude/animation-studio.md: Tom's answers on Reserve Card Flex written into sections 3, 9 and 11 before planning (talk hold, fast draw and grey jeans read; run in 0.55 s and home 0.50 s, reservecard2). New record claude/studio/batch-00-pilot.md: the plan of the pilot (5.00 s, seven states, three pictures, three clips of 1.5, 2.0 and 1.5 s, the bag dropped onto his raised hands and thrown by the game, planned $0.81, cap $2.50), the line "Items may have shifted." proposed for Tom to word.

## reservecard2 (2026-12-04): Reserve Card Flex runs in and home at the game's normal speed

Card t-reservecardplay, Tom 12-04 17:34: "his running animation is too fast". The run in was 0.35 s and the run home 0.25 s (the order's numbers); they are now 0.55 s in and 0.50 s home, the same as every other move that runs to the monster. The braking puff and the landing puff moved with them. Because the order's 3.80 s did not leave room, the move is now 4.25 s (4.47 s with the landing puff), which is OVER the 4 s Basic limit by about 0.4 s; the Battle Guide will say so. Not seen on a phone. Test: `python3 -I tools/movebench/reservecard_test.py` (times updated to 0.55, 1.10, 2.55, 3.25, 3.50, 3.75, 4.25; flaps at 1.75 and 2.05).

## board-perfprompt1 (2026-12-04): board only, the prompt of card c-perf-boardcheck1 no longer contradicts itself about board.html

## tomguardown1 (2026-12-04): Tom's Defend is now his own video (take 5), and the old Wan Tom guard and idle videos are removed

Tom (12-04): "i'm still seeing Tom's old defend and idle animations in the battle lab ... can we remove those old video files", then "yes, bake my guard upload". The idle was already his own upload (take 12). His Defend uploads (takes 4 and 5, one file) were refused by the free check "The video hardly moves", so the old Wan guard kept playing. Baked take 5 into `tom_guard` (37 pictures, hold from video frame 18, lowering from 46, magenta cut clean) as `art/raw/clips/own-tom-guard-t5.mp4`. Removed `wan-tom-guard-v1.mp4`, `wan-tom-guard-v2.mp4`, `wan-tom-idle-v2.mp4`, `wan-tom-idle-v3.mp4`; the Wan job records and prompt files stay. Play card: t-tomguardplay.
## perfaudit1 (2026-12-04): performance audit of saves, approvals, deploy and release tests (claude/perf-audit.md), ten fix cards and one decision card

Card c-perfaudit. Audit only: no game, tool or workflow file changed, nothing was run that spends money, and nothing was written to the game's data except the board. Tom: "times to make changes in the admin app via APIs is very slow, saving art to github, approval flows, and especially deployment, and the overhead of full end to end testing every release". Full game test skipped under the rule for pushes that change only docs, the board and notes; `python3 tools/smoke.py` was still run once as a measurement (exit 0, 172 s).

- **The GitHub API calls are not the slow part.** A board read is 0.34 s, a blob read 0.40 s. The waits are the Actions that run after a save: art-bake 303 s (171 s of it a depth 0 checkout of a repo GitHub reports as 12.2 GB, 26 s a fixed sleep), board-sync 60 s (39 s checkout; 17 of 47 finished runs failed on one bad card), night-tests (no result written in any of 12 scheduled nights: group g1 hits its 240 minute cap, the report step fails), publish 137 s (851 MB site uploaded whole), smoke 172 s (not 10 minutes).
- **Report:** `claude/perf-audit.md` (answer and ranked table first, then the five paths with measured seconds, causes, fixes, risks and proof; section 6 corrects the early numbers in the card, including that the board archive moves Done cards after 2 days, not 7 as CLAUDE.md says). `claude/perf-audit-measure.py` re-measures the workflow numbers the same way.
- **Cards (board only):** c-perf-boardcheck1 (a gate), c-perf-triggers1, c-perf-artbake1, c-perf-nightfix1 (a gate), c-perf-smoke1, c-perf-boardsize1, c-perf-artbake2, c-perf-nighttriage1, c-perf-testselect1, c-perf-artraw1, and one Tom decide card, t-perf-artraw-decide (the only choice that cannot be undone cheaply). Each Claude card has its own full prompt, `night: false`, and model and effort chosen by claude/handoff-rules.md. The ones with a blocker wait and move to Up next by themselves.
- **Found on the way, not fixed (audit only):** `python3 tools/board_test.py /tmp/board` fails on main before any change (timeout waiting for the Copy prompt button, line 240); it is the first step of c-perf-boardcheck1. CLAUDE.md "Load time" still says 306 script tags (there are 665) and "bigboard1" says 7 days (the code says 2); neither was edited.
- **Held by rule:** the Load time work (voice audio as real files, a loading bar, sprite loading per member) is the only real way to make the 851 MB site smaller; it starts only when Tom names it.
## animstudio2 (2026-12-04): the animation studio process takes in GPT-6.2 Astra's outside review before the pilot spends anything

Tom sent GPT-6.2 Astra's review of claude/animation-studio.md. Taken, each with its section: every join planned with its two pictures, including the idle and run videos, and a backward part that starts mid-clip treated as its own join (2); the seven states are a checklist, a prop-free gesture may use one clip for entry and action (2); the throw handoff for type 2 moves: release frame, matching position, size and rotation, drawing order, empty-hand follow-through and recovery, proven on the pilot (2); scale and ground line instead of identical height, paste mask covering the old and new limb (3, 6); the talking clip named as the one exception to two different end pictures (3); Bria's settings named in every matte message and a black background treated as a failed job (3); matte repair only inside solid body parts with the untouched matte kept (6); a failed fal job skips the jobs made from it, links recorded as each reply arrives, Tom's active minutes per accepted move in the batch record (5); decoded memory measured in a full-party fight (6); Nara's exceptions: four paws, no mouth picture (8); the pilot tests a picture by link as a source (9). Not taken: waiting for the recorded line before videos, since the hold is two pictures and lengthens for free (4). Ledger: Reserve Card Flex played, All good (Tom: "it looks awesome! im finally very happy with a result"). Docs and board only: the full game test was skipped (Battle Guide and docs rule).

## animstudio1 (2026-12-04): one final process for making family battle animations (claude/animation-studio.md), 42 old Battle Animations cards retired, and the cards for the first steps

Card c-animstudio1. Docs and board only: no game, tool or workflow file changed, no fal message was written and nothing was spent. Tom: "Quality comes first, cost second, and my copy-paste time is a real cost." Full game test skipped under the rule for pushes that change only docs and the board.

- **The process is `claude/animation-studio.md`.** Verdict on the batch proposal, the seven states of a move, the locked settings (Gemini's method: pictures first on the character's grey anchor, H3 Max clips with first and last frame locked, Bria only after a clip passes, a mouth picture for the line), the length table, the batch steps with what Tom does and what Claude checks, the fal chat as a bridge and the Battle Guide's Build tab as the destination, the ledger of Tom's 18 moves, what is fact and what is not known, Gemini's lessons, and the order to start.
- **The four changes to the batch idea:** the fal assistant does the free fit and region paste on pictures (a picture that starts or ends a clip has to be inside fal; Claude checks the result pixel by pixel); 8 to 10 pastes for a batch, not 6; batch size 1 (pilot), then 3, then at most one Vibe; a clip's length is planned from its time on screen (Reserve Card Flex paid for 3.21 s of pocket draw that plays in 0.55 s and 0.25 s).
- **Lengths, one table (section 4):** Basic 4 s; Skill 1 and Skill 2 5 s; Skill 3 and Skill 4 7 s; Capstone a 1 s banner, then 10 s. Source: battle spec v12.1 section 2.8 and rosepace1. Gemini's Blueprint (Skill 2 at 7 s) was wrong; CLAUDE.md ("The parts flow and move lengths") and docs/MOVE_FILES.md said first skill 5, second skill 7 from 12-01 and are corrected here. `tools/guidegen/plan.py` still holds the old table: card c-studiolen1.
- **CLAUDE.md:** new standing rule "The Animation Studio" that points every animation session to the file.
- **Checked by this session:** fal result links download in Claude's workspace and frames extract (Gemini's pocket clip 1: 39 frames at 24 a second, feet on row 1103 in every frame, last frame within 2.6 percent of its target picture, the clip's grey reads 125, not 128). The repo's files are public links. Reserve Card Flex shipped during the session (reservecard1). Not checked: anything that costs money, and whether the fal assistant runs a list of jobs without stopping or keeps exact file names (the pilot's job).
- **Board:** 42 open Battle Animations cards retired, each with its reason in its history: every card with a paid button of an old pipeline (the seven "did not pass in 4 tries" cards, the idle replay and takes, the wide frame takes, Grace's eleven videos, the first Guide flow, the old make sheets, one Pictures step try), the cards of the purged Art Factory, and play cards whose move or screen was replaced. Kept: Rose's play cards, the painted effects, the Ice Cream Fling sound, the bulk video decision (t-movebench-bulkvideo: it covers monsters too). `t-reservecardplay` now blocks the pilot and asks two more questions (the talking hold, the speed of the pocket draw). New cards: `c-studiopilot1` (one move, Overhead-Bin Bag Bash, through the batch steps, cap $2.50), `c-studiowire1` (wire it), `c-studiolen1` (the planner's length table).

## perfaudit0 (2026-12-04): board only, a card for the performance audit of saves, approvals, deploy and release tests

Card c-perfaudit (Project Ops). Tom asked which model and effort should audit the system; the card holds the full prompt (Sonnet 5.5, xhigh). No game, tool or workflow file changed.

## reservecard1 (2026-12-04): Tom's Lounge Pass Flex is now Reserve Card Flex, seven states in 3.80 s from his own videos

Card c-reservecard1. Tom's Frequent Flier Basic (`tom-ff-basic` bundle), move id `lounge_pass_flex` kept. Not seen on the phone yet; looked at in the Battle Guide preview and the bench fight (frames at every state boundary), not on a phone.
- **The move (`data/moves/move-lounge-pass-flex.json`, an assembly of five parts, 3.80 s, no jump cuts):** run in 0.00 to 0.35 (Home slot to Strike slot, a tinted dust puff on braking); pocket draw, whole clip at 5.83x, 0.35 to 0.90; snooty shoo, pictures 0 to 35 (the last 0.09 s is dropped) at 2.069x, 0.90 to 2.35; the tagline over the two stills, 2.35 to 3.05, ending closed; shoo backward from picture 8 at 3.0x, 3.05 to 3.30 (no flap); pocket draw backward at 12.83x, 3.30 to 3.55, ending on its first picture (Idle); run home 3.55 to 3.80 with a small landing puff, then the battle idle.
- **Flaps:** flap 1 at 1.55 s (rope brush whoosh, a #6B3FA0 glint ribbon to the target, a light flinch), flap 2 at 1.85 s (the hit and its damage number, a 0.08 s freeze, the backward knock, the words NOT ON THE LIST). The freeze shifts nothing after it (the tagline starts at 2.35 in the engine's own play).
- **Display name** is Reserve Card Flex in the kit (`data/b3-kit-tom.js`), the Battle Guide, the Stage 2 manifests and the move file. The id, the spec file name and the kit key stay `lounge_pass_flex`.
- **Sources and bake:** Tom's two lossless #FF00FF clips and the two stills are kept as `art/raw/clips/own-tom-ffb-draw-t1.mov`, `own-tom-ffb-shoo-t1.mov`, `own-tom-ffb-talk-t1-closed.png`, `-open.png`. Decoded by ffmpeg to PNG frames and keyed by `tools/clip-bake/bake_clip.py --key exact` (new: only the exact 255,0,255 is background; nothing is eroded or taken for a shadow). Draw: pictures 0 to 76 every 3 and the last two every picture (27 pictures). Shoo: 0 to 72 every 2 (37). Talk: the two stills (2). Never H.264, MP4 or the webm path. New clips `tom_ffb_draw`, `tom_ffb_shoo`, `tom_ffb_talk` (`data/clips/`, `art/clips/`).
- **Packed size** (in phone memory, as the engine holds them): draw 6.4 MB (379 KB file), shoo 11.9 MB (535 KB), talk 0.7 MB (30 KB). The old single clip was 14.1 MB (990 KB); the middle clip is 11.2 MB and the biggest 23.7 MB, so each new clip is at or under what existing clips use. The three together are 19.0 MB, 4.9 MB more than the one clip they replace, loaded for this move only.
- **Speed ceiling is 13, not 4:** `parts[].speed` (engine `B3C_SPEEDMAX`, `schema.py`, `msAssemblyRow`, the Workbench Assemble box and clamp). A cut part's own speed stays 0.25 to 4. The bake keeps 8 pictures a second of the clip's own video and the two fast parts show 49 and 108 pictures a second on screen after the speed (`B3C_MINPPS` is 8, checked in `reservecard_test.py`).
- **New part fields:** `pad` (the hold after a part, 0 to 0.5, default 0.12; 0 here so the seven states meet exactly) and `lipsync` (the mouth: two stills alternated every 0.10 s while the line plays, ending closed on the first still; a free engine step, `b3cLip` in `engine/b3-clips.js`). The mouth follows a loudness envelope read once from the baked line by `tools/clip-bake/lipsync_env.py` into `data/lipsync.js` (empty now); with speech synthesis it toggles on the fixed 0.10 s for 0.6 s. State 4 is 0.70 s; a baked line longer than that lengthens it (the Basic limit is 4.0 s, the move is 4.0 s with the landing puff).
- **The line:** no spoken tagline existed for this move, so Tom's `reserve_card` is new: "Reserved." (`data/lines.js`, played by the `say` step at 2.35 s). It plays by speech synthesis until Tom records it; then `python3 tools/clip-bake/lipsync_env.py tom "Reserved."` writes its envelope. No baked line was edited. `tools/clip-audit/unused_voice.py` still reports its two older findings (rose.sharing_caring and rose "Come on, Tata! Let's go!"), none from this change.
- **Stage anchors** `self_feet` (home feet) and `stand_feet` (strike-slot feet) for the two puffs, in `data/movebench-words.json` and `b3gPts`. One landing puff at 3.72 s so the move measures 4.0 s, not 4.1.
- **Note on the order's numbers:** the order says clip 02 from 0.00 to 2.95 s at 2.0x gives 1.45 s, but 2.95 s at 2.0x is 1.475 s; the timeline seconds win, so the shoo is 36 pictures (3.0 s) at 2.069x. State 5's 0.75 s of clip is 9 pictures (0 to 8).
- **Checks added:** `tools/movebench/pinhole_test.py` (every baked picture of the four assets, 0 pinhole pixels in all and 0 in the grey jeans; looks at `tools/shots/movebench/reservecard-jeans.png`) and `tools/movebench/reservecard_test.py` (the seven states, flaps, freeze, reverse pictures, no jump cuts at 0.95 outline overlap, speed 13, lip-sync, the envelope tool).
- **Old files:** `data/clips/tom-loungepass.js` and `art/clips/tom-loungepass.webp` are gone, with their script tag. KEPT ON PURPOSE: the Wan job `tom-loungepass`, its prompt files, the rejected Art Library entry `clip-tom-loungepass` and the raw takes (generation records; ten tests use them as fixtures); card c-loungepass-purge removes them.
- **Tests moved off the old clip:** cut_test (Soup Dumpling Squeeze, 48 pictures), take_test (Zone One Blockade), build_map_test and battle_guide_test (Suite Door Slide) used the lounge pass as their example of a one-video move with a job. `spec_test` now counts an assembled move's steps in `assembly.stage`; `tools/movebench/golden.json` has a new record for this move only. Failures that were already there and are not from this change: spec_test (8 moves with two props, the `_pa` probe), assembly_test (Ice Cream Fling banner, the speed row), cut_test C3 (two), build_map_test (jobs and start pictures), page_test (two words).
## board-zoneone1 (2026-12-04): Zone One Blockade card waits for Reserve Card Flex

Board only, no game files changed. A session started c-zoneone1 with Tom's zip, found its blocker c-reservecard1 not Done, and stopped as the card's prompt says. c-zoneone1 now waits behind c-reservecard1 (listed in its blocks) and returns to Up next by itself when that card is Done.

## board-notenext1 (2026-12-04): board-sync works again: the note card it makes now has its next step

Board only, no game files changed. `board-sync` failed on every push since a note card was made for the finished Tom card t-combos-calls, because a comment in `r10_notes` (`tools/board_sync.py`) swallowed the `'next'` key, so the new card c-note-combos-calls had no next step and `python3 tools/board_check.py` stopped the job ("c-note-combos-calls: missing next"). Cards could not move, so the start commit `board: start c-zoneone1` left the card in Up next. The comment now sits on its own line. Test: `python3 tools/board_sync_test.py` (new R10 check that the note card has a next step; it fails without the fix and passes with it). `python3 tools/board_test.py /tmp/board` times out waiting for `#bcopy` in this cloud workspace both with and without the change, so it was not a check of this fix.

## guardfps1 (2026-12-04): a guard video from a 24 pictures a second camera cuts instead of failing

Card c-guardfps1. Tom (12-04 15:31): "That check is stupid because the guard animation was fine". It was: the motion check passed. The guard marks (`guard_marks` in `tools/guidegen/recipe.py`) are counted in pictures at 30 a second, but the baker counts the video's own pictures, so Tom's 24 a second, 3 second upload (take 4 and 5) asked for picture 82 of 73, the baker stopped with "list index out of range", and the row said "The video hardly moves." `bake_args` now scales a guard's marks by the video's picture rate over 30. A 30 a second video is unchanged. Checked on his real upload: take 4 now cuts to 34 pictures (0 to 66 step 2, hold 16, lowering 48). Tests: `take_test.py`, `worker_test.py`. The full game test was skipped under the Battle Guide rule; nothing under `engine/`, `data/clips/` or `art/` changed. Not changed: the X9 words still cover a cut that fails for another reason.
## board-zoneone (2026-12-04): New card for Tom's Zone One Blockade video bundle

New Claude card c-zoneone1 (Battle Animations): the 5.00 s Zone One Blockade timeline, to start after c-reservecard1. Board only, no game files changed.

## guideuse-47446814763 (2026-12-04): Dodge (tom), Getting hit (tom), Idle (standing and breathing) (tom), Knocked out (tom), Running in (tom), Victory (tom) now plays a video chosen in the Battle Guide

Card c-guidegen, batched by c-guideflow-7. USE THIS ONE in the Battle Guide (the `use` of a row in queue.json, Action guide-apply). Not seen on the phone yet.
- Dodge (`body:tom:dodge`, your upload, take 3): your own video, saved as art/raw/clips/own-tom-dodge-t3.mp4; clip tom_dodge cut (26 pictures, 0 to 50 step 2); body:tom:dodge plays clip tom_dodge (data/moves/body-tom-dodge.json)
- Getting hit (`body:tom:hit`, your upload, take 2): your own video, saved as art/raw/clips/own-tom-hit-t2.mp4; clip tom_hit cut (20 pictures, 0 to 38 step 2, 1.5x); body:tom:hit plays clip tom_hit (data/moves/body-tom-hit.json)
- Idle (standing and breathing) (`body:tom:idle`, your upload, take 12): your own video, saved as art/raw/clips/own-tom-idle-t12.mp4; clip tom_idle cut (37 pictures, 0 to 72 step 2, loop wrap); body:tom:idle plays clip tom_idle (data/moves/body-tom-idle.json)
- Knocked out (`body:tom:ko`, your upload, take 4): your own video, saved as art/raw/clips/own-tom-ko-t4.mp4; clip tom_ko cut (31 pictures, 0 to 60 step 2, 1.5x); body:tom:ko plays clip tom_ko (data/moves/body-tom-ko.json)
- Running in (`body:tom:run`, your upload, take 3): your own video, saved as art/raw/clips/own-tom-run-t3.mp4; clip tom_run cut (20 pictures, 0 to 38 step 2, loop wrap); body:tom:run plays clip tom_run (data/moves/body-tom-run.json)
- Victory (`body:tom:victory`, your upload, take 3): your own video, saved as art/raw/clips/own-tom-victory-t3.mp4; clip tom_victory cut (17 pictures, 0 to 32 step 2); body:tom:victory plays clip tom_victory (data/moves/body-tom-victory.json)
- start picture of tom is now in `art/clips/start/tom-hero.png` (you uploaded it; used exactly as painted)

## v12ledger (2026-12-04): Battle spec v12.1 Stage C: the move list with MAIN and MINOR, the Extra Vibes Picker, two stars at Rank 3, the 240 fork paths, the new Casual Mode and one counter badge

Card c-v12ledger, Stage C. Spec `claude/battle-spec-v12.1.md` 0.4, 1.3, 1.4, 1.5, 2.1, 2.7; handoff `docs/handoff/v12ledger.md`; rules `docs/BATTLE3.md` "What Stage C holds".

- **The list:** MAIN shows at most 7 rows. From chapter 7 a pennant on the list's left edge switches the same frame to the MINOR rows (the picks and the second Basic) and back; seven rows need no scroll on the Duo. Upright phones hang the pennant at the top right of the title row.
- **Extra Vibes Picker:** from chapter 7 the player picks any 2 Core Skills of one other unlocked Vibe and may switch that Vibe's Basic on as a second Basic; kept in the loadout and saved, with a migration that changes nothing the second time. The name is Extra Vibes Picker on every screen.
- **Two stars at Rank 3:** each Core Skill's damage, healing and shields 10% bigger. No VP wallet.
- **Fork paths at Rank 5:** every Core Skill has Path A (the default) and Path B, switched freely outside battle (240 paths, `data/b3-forks.js`, `engine/b3-fork.js`); Rose Mode plays Path A. A rule check plays every path once.
- **New Casual Mode:** an On and Off switch on a real Main Vibe (Lean, Basic, Core Skills and Capstone kept, all three Traits, 3 MINOR picks from the other two Vibes). An old Freelancer save is read into it.
- **One counter badge:** a portrait shows the Main Vibe's counter; any other counter is in the tap list.
- **Fights:** the simple player wins about 5 to 12 percent faster at Ranks 3 and 5 (stars and Path A); no check asserts those numbers and no monster number moved (numbers in the handoff).
- **Checks:** `tools/b3-check-v12f.js` (213 checks), `tools/b3-check-v12f-paths.js`, `tools/b3_ledger_test.py` (the list, the pennant, the Vibes page, the save); `tools/b3_test.py` stage 21 and the golden test's Casual Mode check were rewritten for the new shape. The Battle Guide's rules text names the Extra Vibes Picker, Casual Mode, stars and paths.

## board-reservecard (2026-12-04): New card for Tom's Reserve Card Flex video bundle

New Claude card c-reservecard1 (Battle Animations): replace Lounge Pass Flex's single clip with the 7-state Reserve Card Flex timeline. Board only, no game files changed.

## v12overpep (2026-12-04): Battle spec v12.1 Stage B: Overpep, a pill on the move's scroll that spends 2 more Pep for a wider or stronger version of any Core Skill

Card c-v12overpep, Stage B. Spec `claude/battle-spec-v12.1.md` 2.1, 2.3, 2.7 and the Overpep line of each Core Skill in section 4; handoff `docs/handoff/v12overpep.md`.

- **The rule:** from Rank 2 a Vibe's Core Skills (Skills 1 to 4) can be used with Overpep: 2 Pep more, Base Recovery 110, and the effect the spec prints after "Overpep". A Skill that Overpep turns from one monster into a row uses 75% of its tier per monster. The Basic, the Capstone and free (granted) moves have none.
- **The 120 lines:** `data/b3-overpep.js`, one row per Core Skill, each with a plain sentence. A new target `foe_front` (the Front row) and `whole_family`, and some new effect selectors, in `engine/b3-core.js` and `engine/b3-ops.js`.
- **The pill:** above Use on the scroll (a tap target of 44 px); the price, the aim, the forecast and the turn bar all show the Overpepped move while it is on. Rose Mode has no pill: the game Overpeps the starred move by itself only for a Core Skill with 8 or more Pep and 2 or more monsters standing.
- **Fights:** the simple player never picks Overpep, so no fight length or win rate moved and no monster number changed.
- **Checks:** new group `tools/b3-check-v12e.js` (the rules, and every one of the 120 lines played once and compared with what its row prints); the layout test looks at the pill at the six sizes, on and off.
## combosingest (2026-12-04): the new combos spec is in the battle spec and the stage cards

Card c-combos-ingest. Tom's combos spec is saved as `claude/battle-combos-v12.2.md`; every change it makes to `claude/battle-spec-v12.1.md` is a row of `claude/battle-combos-ingest.md` (21 rows). Docs and board only; the full game test was skipped under the Battle Guide and docs rule.

- **Applied:** the combo clip and Vibe object model (spec 5.1, new 5.2a, 5.4: 3 prop-free clips per hero, 32 with the two Shoulder-Ride clips, and 30 Vibe object cutouts drawn by the game), the clip column in place of the 45 pair bridge props, new titles for the 35 pairs with no recorded skin, explicit Bond III aura values on 31 rows, and the Stage E row of section 6.
- **Not applied, NEEDS CALL (7):** recorded skin names against the new titles, Super Tag Team hitting all foes, whether Stage E waits on the clips and cutouts, Topper against Attack Extension, 12 pairs with the same person on Strike and extension, the two person Shoulder-Ride clips, beat lengths. Each has a recommendation; they are on the Tom card `t-combos-calls`.
- **Cards:** only Stage E is touched, and `c-v12bonds` is not on the board yet, so its row in spec section 6 carries the change. `c-v12overpep` is not touched.

## v12kits (2026-12-04): Battle spec v12.1 Stage A, the last part: the 18 new moves of Amy, Justin and Olivia work in a fight, their marked moves follow the spec, and Double Team and Family Ruckus are now Tag Team and Super Tag Team

Card c-v12kits, part d of four. Tom (12-04): "Build the last part of Stage A, build tag v12kits, and nothing else". Spec `claude/battle-spec-v12.1.md` 4.8 to 4.10, 7.2 and 7.5; handoff `docs/handoff/v12kits.md`.

- **New moves:** every SOON row of Amy, Justin and Olivia has its rules (power, hits, effects, one plain sentence, a short line). No move of the six Vibes shows SOON any more. Overpep, stars and forks are not built (Stage B and later).
- **Marks on live ids:** Four-Tab Binder and "Is This Real?" Fact-Check are Retuned; Stubbed-Toe Halftime Roar, "Lachlan, NO!" Tackle and Organic Juice-Box Bomb are Replaced. Every id is kept.
- **Seams:** `row:'trade'` (a Front and a Back monster trade places), the `unmark` op (a monster loses the Mark it put on a family member; a Taunt ends) and the status flag `blockPush`, all in `engine/b3-ops.js` (the play layer shows the `unmark` beat). Fifteen new statuses in `data/b3-status.js`.
- **Rename (spec 7.5):** Double Team is Tag Team and Family Ruckus is Super Tag Team in every name a player sees (book, log, deck, Battle Guide, Lab, toasts and tips, the spec's own words). Every id and key is kept.
- **Checks:** new group `tools/b3-check-v12d.js`; the six-Vibe row count counts 6 built per Vibe; the Gold Knight top is back at 7 (7.31 to 5.96), the Gold Armor floor is 5.5 (6.13 to 5.90) and the Censor floor is 3.5 (4.17 to 3.90). Numbers in `docs/handoff/v12kits.md`.
- **Battle Guide:** `data/guide-anims.json` rebuilt by `node tools/guidegen/build_map.js`; the Manifest panel shows the new team names. Nothing was made, paid or started. No line was added (no unused voice).
## b3famsize (2026-12-04): Battle screen: Amy, Justin, Olivia and Boppy are drawn at their real heights

Card c-b3famsize. Cause: `B3SB_FAM_H` in `engine/b3-book.js` listed only grace, tom, rose, deedee, tnb and nara, so everyone else fell back to 150 design px, which `B3_GROW` does not multiply (150 beside Tom's 231).

- **Heights:** Amy 160, Justin 187, Olivia 168 and Boppy 165 at Tom's scale (175 for 71 in, `data/heights.json`), each times `B3_GROW`. The fallback is now `150*B3_GROW` everywhere it is read.
- **Widths:** `B3SB_FAM_W` gets amy .36, justin .32, olivia .39, boppy .40 (mean row width over height of their idle pictures, scaled by the same factor the six older rows show against that measure).
- **Test:** `tools/b3_lineup_test.js` L7 fails when a `B3_CAST` member has no height or width. A party of four tall adults in one row shows 70% of each (the older fours show 75% or more), so the one-row floor in L2 is 70% (it was 75%); heads still show 55% or more.
- **Not done:** no art, voice or animation touched; the full-game test is described in the reply.

## v12kitsc (2026-12-03): Battle spec v12.1 Stage A part c: the 18 new moves of TNB, Nara and Boppy work in a fight, and their marked moves follow the spec

Card c-v12kits, part c. Tom (12-03): "Build part c of Stage A, build tag v12kitsc, and nothing else". Spec `claude/battle-spec-v12.1.md` 4.5 to 4.7 and 7.2; handoff `docs/handoff/v12kitsc.md`.

- **New moves:** every SOON row of TNB, Nara and Boppy has its rules (power, hits, effects, one plain sentence, a short line). Nothing of theirs shows SOON on the Vibes page. Overpep, stars and forks are not built (Stages B and C).
- **Marks on live ids:** Pizza King (Never Met a Bad Slice now reads Greased, Slow or a Racket debuff; You Gotta Fold It costs 2 Pep and is a standard hit; Chicago Cheese Pull adds Strung Up, 15% less Speed; Compliments of the Chef takes 2 Composure pips on 2+ debuffs). Updated: Colossal Speckled-Clay Planter. Retuned: 1970 Cross-Country Story (now a standard Racket hit, and Fatigue).
- **Seams:** the `passDebuff` op, `row:'swap'` for a family member, the `rowLock` flag, the target word `targetNeighbors`, the effect conditions `detonated`, `targetDebuffs2` and `actorSpiced`, and a `racket` mark on statuses a Racket move puts on a monster (docs/BATTLE3.md "What Stage A part c holds").
- **Checks:** new group `tools/b3-check-v12c.js`; the Never Met a Bad Slice check follows the new Trait; the Censor fight floor in `b3-check-s22ch19.js` is 4 (5.22 to 4.17 rounds); the Collector top is back at 9 and the Gold Knight top is 7.5 (docs/handoff/v12kitsc.md).
- **Battle Guide:** `data/guide-anims.json` rebuilt by `node tools/guidegen/build_map.js`. Nothing was made, paid or started.

## v12kitsb (2026-12-03): Battle spec v12.1 Stage A part b: the 24 new moves of Tom, Grace, Rose and Deedee work in a fight, and their marked moves follow the spec

Card c-v12kits, part b. Tom (12-03): "Build part b of Stage A, build tag v12kitsb, and nothing else". Spec `claude/battle-spec-v12.1.md` 4.1 to 4.4 and 7.2; handoff `docs/handoff/v12kitsb.md`.

- **New moves:** every SOON row of Tom, Grace, Rose and Deedee has its rules (power, hits, effects, one plain sentence, a short line). Nothing of theirs shows SOON on the Vibes page. Overpep, stars and forks are not built (Stages B and C).
- **Marked live moves:** Hold On It's Paused is a Racket hit and its surge is heavy Razzle with 1 Composure pip; Ultra-Rare Golden Squishy Share also heals 30% and clears debuffs; Warm-Blanket Triage Ward regens 10% a turn; Lift Your Feet Vacuum Ram is heavy and cuts Defense when there is no buff to take; Bait & Switch's ambush is heavy. Million-Miler Widebody Flyover, Bao-Bun Squishy Pop, Triple-Threat Encore Finale and Power-Washer Suds Tsunami got their new words. Every id kept.
- **Engine:** four small seams in `engine/b3-ops.js` (target backFoe, row room, steal give, condition notStripped), written in docs/BATTLE3.md. 18 new statuses in `data/b3-status.js`. The bare test unit of the stage 1 to 3 checks names its two Skills (`B3_PLAIN_SKILLS`).
- **No voice:** no spoken line added (no new move has a stage spec yet); the spec's quoted words are listed for the animation thread in the handoff. No clip built, wired or reviewed.
- **Checks:** new group `tools/b3-check-v12b.js`; checks that name a changed move updated; six simulator bounds loosened with old and new numbers (Capstones stop being used because the new 2 to 4 Pep Skills are spent first); two of part a's loosened bounds are back at their old values. `node tools/b3-sim.js check`: FAILS [] (5712 checks).
- **Browser tests:** each run here and on the untouched commit before it, side by side: `b3_test.py` s7 passes; s4, s5, s5b and s5c fail only where the old commit fails (the B3V overlay and Tom's tap list, the free-Skill deck crash, the Trait list, the Lamby log text); `battle_guide_test.py` passes; `b3_migrate_test.py` fails only its chapter 3 flags check, the same on the old commit; the story tests of chapters 5, 7 and 12 stop at the same fights on both (Tardy Bell, the 5fic fight, Gridlock Prime) and hit the 30 minute cap; `smoke.py` is clean up to the cache-tag check, which ship.py's stamp fixes.
- The Battle Guide's move list (`data/guide-anims.json`) was rebuilt: the 24 moves are listed with no video.

## v12kitsa (2026-12-03): Battle spec v12.1 Stage A part a: five skill slots, new Ranks, Vibe unlock by chapter, save migration, renames and 60 SOON moves

Card c-v12kits, part a. Tom asked for the structure of spec v12.1 first (`claude/battle-spec-v12.1.md` 1.2, 1.5, 2.1, 7.1 to 7.3) and no rules for the new moves yet.

- **Slots and Ranks:** every Vibe has Skill 1 to Skill 4 and a Capstone; Ranks open at 0, 60, 200, 420 and 750 VP (Skill 3 at Rank 2, Skill 4 and the first Quirk at Rank 3, the Capstone at Rank 4, the second Quirk at Rank 5).
- **Unlock order and gates:** each person's Vibes come in the spec's order; in a story game the second Vibe opens in chapter 5, the Pocket in chapter 7 and the third Vibe in chapter 12 (flags `unlock_vibe2`, `unlock_pocket`, `unlock_vibe3`). The Battle Lab ignores the gates. Until the Stage C picker, the Pocket Vibe brings its Skill 1 and Skill 2 only.
- **Save migration (v1 to v2):** a saved family's Vibe Points are poured into the Vibes that are open (Main first, up to 750 each), the rest waits in a bank and is paid in when a Vibe opens; Level, XP, items, gear and flags are untouched. Test: `python3 tools/b3_migrate_test.py`.
- **Names and moves:** all renames, slot moves and swaps of spec 7 (ids kept); statuses Greased and Redirected; Pizza King texts. 60 new moves are rows marked SOON and cannot be used yet.
- **Checks:** old slots, Ranks and starting Vibes updated in the sim checks; five fight-length or win-rate bounds loosened with old and new numbers in `docs/handoff/v12kitsa.md`.
- Full game test run. The Battle Guide's Vibe card lists Skill 3 and Skill 4.
## ch1redraft (2026-12-03): A trial chapter 1 script written from the three new story documents, next to the locked chapter 1; nothing in the game changed

Card c-ch1redraft. Tom (12-03 17:07): "i want to use these documents to try creating new dialogue for chapter 1". Written by Opus 5.5 at high effort with the method v2 loop.

- **New files:** `claude/story-ch01-draft3.md` (the candidate script: 15 short triggers plus one optional, 72 lines on the main path and 76 with the optional Aunt Ellie scene, voice scripts, delivery notes, facts table, a "Compared with locked chapter 1" table, a carry list for chapter 2), `claude/story-ch01-pitches.md` (the playbook's six thresholds fitted to the real map), `claude/story-ch01-candidates.md` (three or more versions of every exchange, three rounds) and `claude/story-ch01-review.md` (a fresh reviewer agent's verdicts: round 1 picked 39 of 46 exchanges and rejected 7, mostly for copying the locked chapter or Voice Studio examples).
- **Length:** the locked chapter 1 plays 88 lines on the main path. The draft is 72, under the playbook's 95 to 115, because the reviewer rejected every line whose only job was length, copying or a plant for a later chapter; no padding was added back. The reviewer's Cut first list takes it to 59. Joke share is about 42 percent, over the one-in-three target.
- **Checks:** copy check against bank.txt, old.txt, data/scenes.js, story-ch01.md and story-ch01-draft2.md (only canon phrases and plain facts are shared); every voice script matches its line word for word; no em dashes. Chapters 2 and 3 still fit (carry list in the draft).
- Locked chapter 1, `engine/` and `data/` are untouched (except the board), so the full game test was not run (docs and board only).

## board-ch1redraft (2026-12-03): A card for a trial chapter 1 script, and the three new story documents saved in the repo

Card c-ch1redraft. Tom (12-03 17:07): "i want to use these documents to try creating new dialogue for chapter 1, as well as any other inputs you have in our repo. which model and effort level should i use". The documents are `claude/ch1-redraft-core-story.md`, `claude/ch1-redraft-blueprint.md` and `claude/ch1-redraft-playbook.md` (text only, taken from his uploads). The card is Opus 5.5 at high effort (row D, a chapter written from scratch). Locked chapter 1 and the game are untouched, so no game test was run (board and docs only).

## effortfit1 (2026-12-03): Every effort level, xhigh and max included, is now chosen by what the task needs; the old ban is gone

Card c-effortfit1. Tom (12-03 15:36), asked why the project never used xhigh or max: "it should only be recommended when it's appropriate ... based on what these effort levels were designed for and the types of tasks they were defined for." He then gave full approval to make the change permanent and do it at once.

- **Rule:** `claude/handoff-rules.md` Step 3 is a fit table (low, medium, high, xhigh, max, each with what it fits and examples from this project); Step 4 says a task that fits xhigh or max starts there and a wrong size is corrected on evidence, one dial at a time; Step 6 shows the effort reason with the "Fits when" it met. Two limits kept: effort fits the task and never its failure history (a process mistake is not fixed with a higher level), and the model stays a separate, stricter choice (Fable still needs one of its three conditions). Evidence log has the entry.
- **Board:** `sizeIdea` in `board.html` now returns xhigh for a foundation (Fable, rules or story structure) and for a change across many files with shared state, and max for a "prove" request; `NC_EFFORTS` lets Tom pick xhigh or max by hand. Neither starts by itself (no START route), so a card of that size shows Copy prompt with the model and effort. `SIZES` in `tools/board_newcard_test.py` has the new cases.
- **Tests:** `python3 tools/board_newcard_test.py`: all 18 size checks pass. Its two "board_check accepts the saved board" checks fail the same way on the unchanged repo (archived card ids such as `c-projclean` are unknown to the check on the test's copy); `python3 tools/board_test.py` times out waiting for `#bcopy` the same way on the unchanged repo. Neither was touched here. `python3 tools/board_check.py` passes.
- No game file changed, so the full game test was not run (board and docs only, Battle Guide pushes rule).

## battlespec12a (2026-12-03): Battle spec v12.1 is locked as a written spec (Tom's five overrides kept); nothing in the game changed

Card c-battlespec12a. Tom (12-03 15:14) sent his v12.1 and asked for it to be reconciled "against live repo IDs and rules" with five overrides: defer all bestiary work; keep his 6-move Pizza King and his other Dec 3 move edits; two-layer combo visuals; keep all 45 pairs with a fast track from chapter 9; chapter gates in code with script-rewrite hooks. "Build nothing in game code yet."

- **New files:** `claude/battle-spec-v12.1.md` (the locked spec; its section 0.3 lists the 19 corrections the live data forced, 0.4 the calls Tom can overrule, 6 the five build stages, 7 every id) and `claude/battle-spec-v12-assessment.md` (the review of v12 that came before it).
- **Facts found:** all 120 live moves map to the spec by id (15 renamed, 60 new moves); 7 of the 20 gear ids v12.1 named do not exist and the Parking Ticket cannot be worn; the recorded Tombo skins `deedee2` (Pick the Rhubarb) and `ff1` (Sleepover at Tom's) were restored as titles; Crunchy Sugar-Cube Pop keeps its live 4 Pep at Rank 2.
- **Board:** c-pizzaworkshop and c-pizzavibe are retired (Tom's Pizza King lineup in the spec replaces Set B); new card c-v12kits is Stage A.
- No game file changed, so the full game test was not run (docs and board only). `python3 tools/board_check.py` passes.

## vlmerge3 (2026-12-02): Deedee's two apple muffin lines and five Rose lines (Boo, Shh Lamby, pillow fort, raspberry, sit down) merged into the game.

## rosepace1 (2026-12-02): Rose's twelve moves run to their lengths (4, 5, 7 and 1 + 10 seconds), Capstone banners sit above everything, and callouts stay clear of the Winding up bars and the Turn Scroll

Work order from Tom (12-02, "i approve full repository access for you to implement all of these changes"), card c-rosepace1. Cost $0.00 (no picture, video or voice was made).

- **Banner layer.** The Capstone banner is drawn on its own canvas `#b3-top` (z-index 5000) over the callout layer, the letter pills and the Winding up bars. Titles read `ROSE / Ice Cream Fling`, `ROSE / Lamby Group Hug`, `ROSE / Mega Whoopee-Cushion Trap` (`B3G_CAPBANNER`, bust `rose/proud`). The three moves lost their own in-move ribbons; the stage waits for the 1.0 s banner.
- **HUD safe box.** `coSafe` (engine/b3-book.js) moves every damage, status and parchment callout 12 px clear below a Winding up bar and 12 px left of the Turn Scroll (below it when there is no room). Spotlight cones are six nested soft cones.
- **Lengths at 1x** (Battle Lab clock pill, a new `#b3-clock` beside the speed button, `tools/rose_pace_test.py`): Basics 4.0 s, Ability 1 5.0 s, Ability 2 7.0 s (Bait & Switch turn 1 3.0 s), Capstones 1.0 s banner + 10.0 s. Done with part speeds, `approachSec`, `returnSec`, a set piece `dur` and stage step times in `data/moves/*.json`. No uniform slow-motion above 1.2x anywhere.
- **New effects drawn in code** (no pictures): `ribbon` (comet trail), `rings` (comic sound rings), `poof` (dust puff) in engine/b3-stage.js; used by Supersonic Raspberry (rings), Backup-Lamby Bait & Switch (poof), Mega Whoopee-Cushion Trap (rings), Lamby Group Hug (hearts).
- **Words.** Status badges now read `+20% ATK` (In On It) and `+10% SPD` (Sneaky Swift). Chocolate Sharesies gives Rose herself the +20% when no one else is on the turn bar (`nextAlly` in engine/b3-ops.js). Fort Lamby shows `+25% MAX HP SHIELD` over the family.
- Tests: `python3 tools/rose_pace_test.py`, `tools/whoopee_test.py` and `tools/lambyhug_test.py` rewritten to the new clocks (windows are read from the hit moment).
## battlecmd1 (2026-12-02): a turn now opens on Moves, Combo, Items, Guard and Escape; Items uses the Family Bag; Escape asks Run away? first

Card c-battlecmd1. Tom (12-02 10:00), with his mockup pictures and the Battle 3 item menu mockup sheet: "implement the attached menus and specs. you do not need to match the visual style of either exactly, but rather adapt them for our exisiting visual design. in the first screen with Moves items etc, we also need an item between Moves and Items called Combo". Plan and calls: `claude/battlecmd-plan.md`.
- **Ribbons.** "<Name>'s turn!" over five ribbons (the Combo bar's painted ribbon, gold when focused, grey with a reason pill) where the list stood, in an arc toward the acting member: Moves (the move list as before), Combo (Double Team and Family Ruckus with why one cannot be used; greyed "Needs 50%" below 50%; the Combo bar's marks still open it), Items, Guard, Escape. Every list has a Back tag; Esc and B go back. A free Skill's turn opens on its list as before.
- **Items.** The Family Bag's battle items in Heal, Revive, Boost and Throw, with counts and the item pictures; greyed with the reason when they would do nothing. One is used up per use (the real bag in story fights, a test bag in the Battle Lab). Heals are flat HP, revive half HP, Lemonade and Cocoa give Pep, the Gold Star Sticker gives everyone Gold Star, thrown items hit or put on Blind or Sensory Overload. The menu's and shop's item text now says the same.
- **Guard.** Guard Stance (25% less damage to the end of the next turn) and 1 Pep, a Quick wait.
- **Escape.** Run away? ("You won't earn XP or Vibe Points.", Keep Fighting, Escape). Always works from a map monster or a Lab fight; greyed on a boss and in a fight a story scene starts. The monster stays on the map.
- Rules: `node tools/b3-sim.js check` passes unchanged (no kit or monster number changed). Looked at 951 x 648, 1440 x 900, 852 x 393 and 393 x 852 (`tools/shots/battlecmd-*.png`). New test `python3 tools/battlecmd_test.py` ALL PASS.

## bghdinst1 (2026-12-02): the battle screen now uses the 30 HD backgrounds, loads only the fight's picture, and draws sharper on the Duo
## labstay (2026-12-02): Solo and test fights opened from the Battle Lab page go back to that page

Card c-labstay. Tom (12-02 11:02): "when I click on battle labs ... it like brings me back to the welcome screen menu. But once you enter battle labs, the only way you should go back to the main game screen or those gear screens is if the user manually does so in the top left corner".

- Cause: gearmenu made the gear menu open battle-lab.html, but Solo and the test fights open inside the game, and their Back and end of fight went to the in-game Battle Lab list on the welcome screen.
- Fix: every fight link on battle-lab.html carries `&from=lab`. For those, Back from the Solo fighter list (splashBack) and the end of a test fight (b3LabBack) return to battle-lab.html. After a Solo fight you still land on that fighter's Vibe list. Links without `from=lab` (the Battle Guide's See it in a fight, the dashboard) behave as before.
- Tests: checked in a browser: page Solo opens the picker, Back from Vibe list to fighter list to the page; a test fight's end returns to the page; no from=lab keeps the old behaviour; after a Solo fight the Vibe list shows. admin_hub_test.py passes. solo_test.py times out at 5 minutes with or without this change. Full smoke ran: its only complaint was the tags, bumped by ship.py.

## sfx1 (2026-12-02): ElevenLabs sound effects work in battle and inside voice clips (Rose's whoopee fart and raspberry first)
## sfx2 (2026-12-02): the whoopee fart and the raspberry are real ElevenLabs sounds

Tom approved the paid run (11:02). The sfx job made both files (about 176 credits in all); ElevenLabs refused the first raspberry prompt, so its wording lost "little kid" (rev 2). Rose's Mega Whoopee-Cushion Trap blast and the Supersonic Raspberry line now play them. Board: c-sfx2 retired, t-sfxhear asks Tom to listen.

## sfx-4 (2026-12-02): ElevenLabs sound effects made: raspberry

The sfx job made 1 sound effect file (raspberry) with the ElevenLabs sound-generation API, about 48 credits. They play in battle (`sfx` steps, `b3Sfx`) and as cues of spoken lines (data/voice-cues.js); until a file loads the synthesized sound of the same name plays. Facts: docs/SFX_CLIPS.md.

