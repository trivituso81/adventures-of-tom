# Battle combos v12.2: what it changes in the battle spec v12.1

Card c-combos-ingest (tag `combosingest`), 2026-12-04. Tom's file: `claude/battle-combos-v12.2.md` (saved as sent, 1063 lines). The spec it changes: `claude/battle-spec-v12.1.md`. Docs and board only; no game file was touched.

How the two files were compared: all 180 move names, the 45 pair rows (titles, riders, auras, numbers) and sections 5, 6 and the change log, line by line against the spec. Facts found:

- The 180 moves of section 4 are the same names in both files, and the kit text is Tom's v12.1 text. Every one of the 19 corrections of spec 0.3 is still needed (his file still prints Ankle Tackler, Velcro Shadow, "3.5s", "Gear Charm" and the other old words). Nothing to ingest there.
- The change is section 5: the combo visuals, the 45 pair titles, and a clip column in place of the bridge props.
- His file already says Tag Team and Super Tag Team. Renames of spec 7.5 stay in force (ids unchanged).

## Changes

Status: Applied (written into the spec), None (compared, no change), NEEDS CALL (conflict, not applied, spec keeps v12.1 or the stated stand-in).

| # | Spec section | Old text (spec v12.1) | New text (Tom, v12.2) | Reason in Tom's words | Status |
|---|---|---|---|---|---|
| 1 | Header, 0 change log, 1 to 4 | Tom's v12.1 with 19 corrections | Same text as v12.1, same 180 move names | none given | None |
| 2 | 0.1 override 3, 0 A4 row | Two layers: partners' own move clips, plus 10 optional finishers | "Unchanging Character Clips + Swappable Equipped Vibe Objects": 3 prop-free clips per hero (30) plus 2 for #02 = 32, and 30 Vibe object cutouts spawned on the canvas | "Each hero uses 3 prop-free combo clips ... while the Battle 3 Canvas dynamically spawns the 30 static Colored-Pencil Vibe Object PNGs" | Applied (override 3 row marked replaced) |
| 3 | 5.1 visuals | Table "Two layers of visuals" (Layer 1 always, Layer 2 optional finisher) | Clip model of row 2 | "Zero Early Spoilers & Zero AI Prop Morphing: ... the objects are crisp Canvas PNG cutouts" | Applied (new text in 5.1) |
| 4 | 5.1 Bond beats | Bond II and III described by numbers only | Bond I: Set-Up then Strike relay. Bond II: same clips, dual-object fusion VFX. Bond III: same sequence then the Attack Extension clip, never a static pose | "Additive Attack Evolution (Zero Show-Off Poses)" | Applied |
| 5 | 5.1 gauge, spend levels, power, pips, Bond unlocking | Gauge gains, 1.5x / 2.4x / 2.8x / 3.2x, pips 2/3/4/4/5, Bond II after 4 battles or from chapter 9, Bond III from chapter 12 | Same numbers and same rules | none given | None |
| 6 | 5.1 Combo Attack and flavors | Attack average, two equal flavor halves | Same (50 and 50 of the Main Vibes' primary flavors) | none given | None |
| 7 | 5.1 and 5.3 Super Tag Team target | Per row: a hit count or AoE word decides, else one monster; Bond II splash 50% for one-monster rows | "wide shockwaves hitting all foes" for every Super Tag Team; the hit counts of the old rows ("4-hit", "3-hit", "6-hit", "5-hit") are not in the new aura cells | "Super Tag Team (100% Gauge): Dimmed stage + twin cut-in + wide shockwaves hitting all foes" | Settled N2 (Tom, 12-04) |
| 8 | 5.3 aura, Bond III values | Where a row printed no Bond III value, "half again as big" | The new file prints explicit Bond III values on all 45 rows (for example #08 Defense +38%, twice a round) | "Bond 3 ★ ... 1.5x Aura" | Applied (31 rows that had none now carry the printed value) |
| 9 | 5.2 | Rank 4 skins and ten finisher slots (`<hero>_ruckus_finisher`) | No finisher in 5.2 (his 5.2 is the clip and object table). His A4 row and his Stage E row still say "10 optional Bond 3 Topper clips" | the file contradicts itself | Settled N4 (Tom, 12-04) |
| 10 | New 5.2a | none | Table of 32 clips and 30 Vibe objects by hero and Vibe | his 5.2 | Applied (as 5.2a, with lookup names and stand-ins) |
| 11 | 5.3 titles, 35 pairs with no recorded skin | v12.1 titles | New same-theme titles (Bond I, II, and III add a word: "Tata-Niece Alley-Oop", "Charged ...", "Showstopper ... ★") | "Same-Theme Titles" | Applied |
| 12 | 5.3 titles, 10 pairs with recorded skins (#01 to #07, #20, #22, #25) | The 26 recorded skins keep their names, ids, flags and lines (7.4) | New titles for all three Bonds, which replaces the recorded names | none given | Settled N1 (Tom, 12-04) |
| 13 | 5.3 column | "Art Library Bridge Prop (Bond II+)", 45 pair pictures | "Reusable Clip Sequence": who plays Set-Up, Strike and the Bond III extension | his 5.3 header | Applied (clip column; bridge props and their count removed) |
| 14 | 5.3 riders and auras | 45 riders, 45 auras | Same effects and numbers, new wording | none given | None (wording only; the spec's row text stays) |
| 15 | 5.3 #02 Tom and Rose | No clip text | One connected silhouette, Rose on Tom's shoulders, 2 combined clips | "#02 Tom & Rose Shoulder-Ride Exception" | Settled N6 (Tom, 12-04) |
| 16 | 5.3 clip sequence, 12 pairs | none | In #03, #04, #06, #08, #09, #18, #23, #26, #27, #34, #38 and #43 the Bond III extension is played by the same person as the Strike, so two clips of one body play back to back | the file chains "directly out of Beat 2" | Settled N5 (Tom, 12-04) |
| 17 | 5.1 length of a beat | none | No seconds given for any of the three beats | not stated | Settled N7 (Tom, 12-04) |
| 18 | 5.4 counts | Clips that block Stage E 0; 10 finishers; 45 bridge props | 32 clips; 30 Vibe objects | follows rows 2 to 13 | Applied (blocker count pending N3) |
| 19 | 6 Stage E row | "the finisher clip lookup" | His Stage E row: Layer 1 plus `<hero>_bond3_topper` lookup | his section 6 | Applied (row now names the 5.2a lookup and the open calls) |
| 20 | 6 Stages A to D, chaining | Unchanged | Same stage text | none given | None |
| 21 | 2.8 and "Parts 3.5s" in his file | Basic 4 s (correction 11) | Basic 3.5 s | none given | None (correction 11 stays) |

Rows: 21. Applied: 9 (rows 2, 3, 4, 8, 10, 11, 13, 18, 19). None: 6 (rows 1, 5, 6, 14, 20, 21). NEEDS CALL: 6 rows (7, 9, 12, 15, 16, 17), which are N2, N4, N1, N6, N5 and N7; the seventh call, N3 (does Stage E wait on the 32 clips and 30 cutouts), comes from row 18's blocker count.

## NEEDS CALL (all seven settled by Tom, 2026-12-04 09:54)

Tom's answers: N1 b, N2 a, N3 a, N4 a, N5 b, N6 a, N7 a. His words are in `claude/battle-spec-v12.1.md` section 0.5; the rows below stay as the record of the question.

Each row is one question. The spec text keeps the recommendation as the working rule until Tom answers, so a Stage E card written later can start without waiting.

| # | The conflict | Choices | Recommendation |
|---|---|---|---|
| N1 | New titles for #01 to #07, #20, #22 and #25 replace recorded skin names (Squishy Delivery, Pick the Rhubarb, Sleepover at Tom's and 22 more) that have recorded lines. Spec 7.4 and 5.1 say recorded skins keep their names. | (a) Recorded name shows once its story flag is set; the new title shows before that. (b) The new title always wins and the recorded lines play under it. (c) Recorded names stay, the new titles are dropped for these 10 pairs. | (a). It keeps every recorded line tied to the name Tom heard, and the new theme still shows for the first fights. |
| N2 | Super Tag Team hits all foes for every pair in v12.2; v12.1 gave each row a target by its words and hit counts ("4-hit", "3-hit", "5-hit", "6-hit"). The Bond II splash line (50% onto the others for one-monster rows) has no rows left to use it. | (a) Every Super Tag Team hits all foes at the 70% share; the hit counts and the splash line go. (b) Keep v12.1 per-row targets and hit counts. | (a). It is what v12.2 says in words, it is one rule for 45 rows, and a Capstone-sized move on every monster reads as the 100% spend. |
| N3 | v12.2 needs 32 combo clips and 30 Vibe object cutouts. v12.1 had 0 clips blocking Stage E and the rule that no stage waits on a clip or builds one. | (a) Stage E builds the lookups with stand-ins (the partner's own move clip, the Main Vibe icon); the animation thread makes the 32 and 30 later and nothing waits. (b) Stage E waits until all are made. | (a). It keeps the chain automatic and follows the standing rule for battle system stages. |
| N4 | v12.2 drops the 10 single-hero finishers in 5.2 but keeps "10 optional Bond 3 Topper clips" in its change log and its Stage E row. Its Bond III beat is now the Attack Extension clip. | (a) The Attack Extension replaces the toppers; the 10 finisher slots are removed. (b) Keep both. | (a). Two clips on the same beat is one too many, and the extension is the newer text. |
| N5 | 12 pairs play the Strike and the Bond III extension by the same person, back to back. The standing rule says two body clips never play back to back in view. | (a) Join behind the Bond III detonation flash for these 12. (b) Give the extension to the Set-Up partner in these 12. (c) Leave as written. | (a). It keeps Tom's casting and uses the join the rule allows. |
| N6 | #02 Tom and Rose is one video of two people (Rose on Tom's shoulders). Every proven clip is one person, and a two person start picture has never been made. | (a) Start with Tom's and Rose's own clips as the stand-in and make the two person clips only after a test. (b) Make the two person clips first. | (a). One test picture and one video prove it before anything else depends on it. |
| N7 | No beat has a length. Move lengths are targets (Tag Team a Basic 4 s, Super Tag Team a second skill 7 s, Capstone 10 s). | (a) Tag Team 4 s total; Super Tag Team 7 s, up to 10 s when Bond III adds beat 3. (b) Tom gives numbers. | (a). It matches the standing lengths without a new number. |

## Cards changed

- `c-combos-ingest`: result, `after`, history.
- New Tom card `t-combos-calls` (ask decide) with the seven calls above. It is `fyi: true` (the Stage E card is not written yet, so there is no Claude card for it to block; whoever writes `c-v12bonds` reads it first).
- Stage cards: only Stage E is touched. `c-v12bonds` is not on the board yet, so the change is in the Stage E row of spec section 6 (it names the 5.2a lookup and says N1 to N7 are settled before the card is written). `c-v12overpep` (Stage B) is not touched; `c-v12ledger` and `c-v12pins` are not touched.
