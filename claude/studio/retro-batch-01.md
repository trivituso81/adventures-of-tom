# Postmortem: Tom's Frequent Flier Vibe, all six moves (card c-ffretro1)

Written 2026-12-05 by card c-ffretro1. Tom (09:25): "Run a postmortem on Tom's Frequent Flier batch 1 ... Do not change any game file or the process yet"; (09:26): "To be clear I want this analysis for all of toms ff vibe kit". Nothing in the game or in claude/animation-studio.md was changed by this card. Sources: the board (data/board.json, its history lines quote Tom), claude/studio/batch-00-pilot.md, claude/studio/batch-01.md, docs/CHANGES.md, data/costs.json, and git history of main from 12-03 (the sds, fcx, mmt, ffs2 and ffb files, the move files, every commit's Claude-Session line). Million-Miler Transfer frames were also captured by this card from the repo's own bench (read only, picture `retro-batch-01-mmt.jpg` next to this file).

Marked in each row: **fact** (read from a record), **estimate** (worked out by me, method given), **recommendation**.

## 1. The answer in five lines

1. All six moves are in the game, made in 17.5 hours (12-04 15:27 to 12-05 09:02) by about 21 Claude sessions and 60 builds. None of the six has an All good from Tom on its current version yet; six play cards wait for him.
2. Money is not the problem: about $5.60 for the studio era, of which about $0.73 was rework (**estimate**, section 4). Time is: most of Tom's and Claude's hours went to things the paid steps never touch.
3. The biggest single cause, behind 7 of the 19 issues: **what the game draws (bags, doors, signs, podium, board, car, stairs) was never shown to Tom before it was built**. The plan named it in a line and the previews showed only Tom's body. Every Something is wrong and every play note Tom sent on this kit was about what the game draws or moves (including the run), never about a clip.
4. The second cause: **the batch started before the move types had played**. Batch 1 held two set pieces and the first Capstone while Zone One (the first set piece) was unplayed, which breaks the file's own rule (section 10: "a new type plays in the game before a batch holds more of it").
5. Million-Miler Transfer: keep Tom's design; change four things in its staging before he plays it. The one beat the design is named for (he gets out of the car) does not happen: he appears at the door (section 7).

## 2. Timeline (Los Angeles time, facts from commits and card history)

| When | What | Card or build |
|---|---|---|
| 12-04 15:27 | Cards for Tom's Gemini bundles: Reserve Card Flex (Basic) and Zone One Blockade (Skill 1) | c-reservecard1, c-zoneone1 |
| 16:13 to 16:21 | Zone One session starts, finds its blocker open, ends without shipping | c-zoneone1 |
| 16:50 | Reserve Card Flex in the game (3.80 s, line "Reserved." written by the build) | reservecard1 |
| 16:53 to 17:34 | One process written (animation-studio.md), then Astra's review taken in | animstudio1, animstudio2 |
| 17:18 | Tom: Reserve Card Flex All good ("im finally very happy with a result") | t-reservecardplay |
| 17:34 to 19:01 | Run too fast, then too slow, line becomes "Do you take AmEx?", said with the card up | reservecard2, 3, 4 |
| 17:42 | Pilot starts: Overhead-Bin Bag Bash through the fal chat | c-studiopilot1 |
| 18:19 | Zone One in the game (5.00 s) | zoneone1 |
| 18:16 to 20:21 | Pilot pictures and clips: 7 fal pastes, arms overhead dropped, Tom's own push picture, shove and settle remade | studiopilot1b to 1j |
| 19:43 | Tom: "this process is still onerous". API route card opens | c-studioapi1 |
| 20:22 to 20:27 | Parity clip through the API ($0.19) matches; API becomes the route | studioapi1 |
| 20:28 to 21:20 | Pilot: 7 previews only placing the game-drawn bag | studiopilot1k to 1q |
| 21:02 | Batch 1 starts (Suite Door Slide, Gate-Podium Mic Change, Widebody Flyover) | c-studiobatch1 |
| 21:02 to 21:49 | Plan: Mic Change "way too ambiguous" becomes Flight Canceled; Capstone rejected three times until Tom writes his own (21:38); Go 21:49 | studiobatch1a |
| 21:24 to 22:45 | Pilot: line and mouth from the first word; Tom records the line | studiopilot1r to 1u |
| 21:56 | Batch 1 pictures (9, $0.36) | t-studiobatch1pics |
| 22:08 to 22:12 | Tom passes the pictures, then: "he doesnt look smug enough" | studiobatch1c, 1d |
| 22:14 to 22:26 | Clips card retired, deleted again, held (three builds of card handling) | studiobatch1d, 1e, 1f |
| 22:35 | Smug pictures (9, $0.36); Tom: "ok its good" 22:41 | t-studiobatch1face |
| 22:46 | Clips (7, $0.91); Tom: "looks good to me" 23:01 | t-studiobatch1clips |
| 23:12 | Tom cannot find the matte card; started at his word; matte (7, $1.59) | t-studiobatch1matte |
| 23:13 to 23:32 | A second session on the same hand-off: 5 duplicate start commits; fixes the flat-chin talk stills | board-talkjaw1 |
| 23:21 | Batch 1 and the pilot handed off; three wiring cards | studiobatch1, studiopilot1 |
| 23:25 and 23:35 | Two sessions start wiring Suite Door; the first is dropped at 00:24 | c-suitedoor1 |
| 12-05 00:15 | Suite Door in the game (7.00 s) | suitedoor1 |
| 00:21 to 00:50 | Flight Canceled built; waits for podium and board pictures; a second claim ends without shipping | flightcancel1a, board-flightcancelq |
| 00:35 | Bag Bash wired (5.00 s) | studiowire1 |
| 00:59 to 01:35 | Tom approves podium and board (Library did not save it); last letter of CANCELED hidden, moved; shipped | flightcancel1b, flightcancel1 |
| 01:15 | Tom: "i dont see the objects only toms animation" (Suite Door) | suitedoor1b 01:24 |
| 01:40 | Tom: Zone One's suitcase "appears behind tom ... really small" | zoneonefix1 01:55 |
| 01:42 | Tom on Flight Canceled: "it looks reall bad ... the podium is super tiny, the cancelled sign is just on the ground? its not funny, the timing is off" | c-flightcancel2 |
| 01:55 to 02:03 | Flight Canceled re-staged, a stamp picture made ($0.05) | flightcancel2a |
| 02:15 to 02:58 | Rename to Overweight Bag Bash; Zone One becomes Baggage Blockade (Tom's new idea), bags made and live | studiopilot1v, zonewall1, zonewall2 |
| 02:34 to 03:55 | Million-Miler: wiring stops for 4 stage pictures; Tom (02:44): "I approve everything"; built | board-milerpics1, milertransfer1 |
| 08:55 to 09:02 | Flight Canceled stamp checked by a rescue session; back to Tom | flightcancel2 |

## 3. Where each move stands (facts, 12-05 09:30)

| Slot | Move | Builds | Tom's last word on it | Open card for Tom |
|---|---|---|---|---|
| Basic | Reserve Card Flex | 4 | All good on reservecard1; two notes since (run, line) | t-reservecard2play (unplayed). His mouth does not move during "Do you take AmEx?" (no mouth pictures for the card-up pose) |
| Skill 1 | Baggage Blockade (was Zone One) | 4 | Something is wrong 01:40, then a new design 02:15 | t-zonewallplay (unplayed) |
| Skill 2 | Overweight Bag Bash | 24 pilot, 1 wire, 1 rename | "ok looks good lets finish this move" on the preview | t-bagbashplay (unplayed) |
| Skill 3 | Suite Door Slide | 4 | "i dont see the objects" 01:15, fixed | t-suitedoorplay (unplayed) |
| Skill 4 | Flight Canceled | 6 | "it looks reall bad ... its not funny" 01:42, re-staged | t-flightcancelplay (re-play) |
| Capstone | Million-Miler Transfer | 2 | Designed it 21:38; not played | t-milertransferplay (unplayed) |

Also found: t-zoneonevoice is stale (the take of "Zone One on-ly." was merged in studiopilot1t at 22:28); retired in this push. The ledger (section 8 of the process file) still says Zone One is "matted, bundle with Tom" and does not mention Baggage Blockade.

## 4. Money (facts from data/costs.json and the records; estimates marked)

| Item | Amount | Kind |
|---|---|---|
| Parity clip through the API | $0.19 | fact (booked estimate; fal reports no charge) |
| Batch 1: pictures 9 + 9 remade, clips 7, matte 7 | $3.22 ($0.36 + $0.36 + $0.91 + $1.59) | fact (booked estimates) |
| Stage pictures on xAI: podium and board $0.09, stamp $0.05, Million-Miler four $0.21, three bags $0.14 | $0.49 | fact |
| Pilot through the fal chat: 5 pictures, 5 clips, 3 mattes | about $1.70 | estimate: the API's booked rates ($0.04 a picture, $0.08 a clip second, $0.14 a matte second) on the made lengths; fal never reported a charge |
| Reserve Card Flex and Zone One (Tom's Gemini chat) | not logged | the process file records about $3 of seeds on Move 1's face alone |
| Studio era total | about $5.60 plus the Gemini chat | estimate |
| Before 12-04 (old Wan route) | runs of 11-21 and 11-22 that included Frequent Flier pieces (tom-blockade, stage-tom-suitedoor, stage-tom-porsche, glare, carry-on, runway lights, jet wash) cost $16.02 together with other characters' pieces; not separable. Every Frequent Flier piece from them is now purged or replaced | fact (rows), not separable |

Rework money in the studio era: the first nine batch pictures replaced by the smug set ($0.36), the pilot's shove and settle made again on Tom's new push picture (about $0.32, estimate: 3.96 s at $0.08), the Flight Canceled stamp ($0.05): **about $0.73, 13 percent**.

Two money facts the process file has wrong: (a) section 3 prices Bria at $0.05 a second; batch 1 was booked at $0.14 a second, and the matte was 49 percent of the batch ($1.59 of $3.22); (b) every studio charge is an estimate booked by our own code, never checked against fal billing.

## 5. The issues, with cost and time

Tom's minutes are estimates from the times of his messages on the cards and in the records. Claude time is session wall time from the commits (sessions often ran in parallel, so the hours overlap).

| # | Issue | Move | Money | Tom's time (est.) | Claude time (est.) | Cause |
|---|---|---|---|---|---|---|
| 1 | Run in and home: too fast (0.35, 0.25 s), then too slow (0.55, 0.50), then 0.45, 0.38 | Reserve Card | $0 | 2 plays and 2 notes, about 15 min | about 1 h, 2 builds | The order's numbers were used unchecked; "too fast" was answered with slower playback when Tom meant a longer trip. Two fixes for one note. |
| 2 | The spoken line was written by the build ("Reserved."), then replaced by Tom; the replacement has no moving mouth | Reserve Card | a picture step still owed (about $0.08) | 1 note | 1 build | Bundle made before lines were Tom's to word; the new line sits on a pose with no mouth pictures. |
| 3 | Zone One session started while its blocker was open, ended without shipping | Zone One | $0 | 1 paste | about 10 min, plus a second start | The board let a card start while its blocker was In progress. (It did find a board-sync bug on the way.) |
| 4 | Carry-on drawn behind Tom, small, and gone at once | Zone One | $0 | screen recording and note, about 10 min | about 30 min | zoneone1 shipped at 18:19; the pilot learned "in front, sized by where the hands meet it" at 20:35 and the lesson was never carried back to the move already shipped. |
| 5 | fal chat friction: first message ran nothing (ask-first setting), anchor missing in fal, 7 pastes, 6 copy-backs, 4 unneeded file attachments | Bag Bash | $0 | about 1.5 h (17:40 to 20:09) | same | The route. Fixed by the API (studioapi1). |
| 6 | Arms overhead looked distorted; brace pose read differently by Claude and Tom; Tom made his own push picture; shove and settle remade | Bag Bash | about $0.32 | about 30 min, plus his own picture work (not recorded) | about 1 h | Poses chosen in words without a sketch; a big-headed caricature distorts long reaches. |
| 7 | The game-drawn bag placed in 7 previews (size, lighter colour, in front, release time, closer, lower, closer, cover the hand) | Bag Bash | $0 | 8 notes 20:31 to 21:24, about 55 min | about 55 min, 7 builds | No rough game-drawn object in the plan or first preview; the bag was placed by its middle, not by the edge the hands meet; each note fixed one dimension. |
| 8 | Mouth from the first word: new engine fields, mouth-open copies of moving clips | Bag Bash | $0 | 3 notes, about 20 min | about 2.5 h (pilot 21:24 to 22:44, plus part of the wiring) | Clips are made mouth closed by rule and the plan put the line on the hold only; Tom wanted the line from the first beat. |
| 9 | Design churn inside the batch plan: Mic Change "way too ambiguous"; Capstone rejected three times before Tom wrote his own | Flight Canceled, Million-Miler | $0 | about 30 min (21:02 to 21:49) | same | Moves from the v12.1 kit list went straight into a batch plan. The rule "review one move at a time and wait for an explicit go" (CLAUDE.md, Designing a move) was not applied to batch moves. |
| 10 | Faces not smug: 9 pictures remade after Tom's go; clips card retired, deleted, held | Batch 1 | $0.36 | 2 messages, about 10 min | about 30 min, 3 card-handling builds | The plan described poses, not expressions; head words ("eyes looking straight ahead") turned 7 of 9 heads to the camera. The ship tool's board merge restores a deleted card. |
| 11 | Tom could not find the matte card on his phone | Batch 1 | $0 | 1 message | 0 | Card discoverability: several studio cards in Up next with no order cue. |
| 12 | Talk stills cut the chin flat; found and fixed by a second session working the same hand-off (5 duplicate start commits) | Batch 1 | $0 | 0 | about 20 min | The talk paste kept the old outline; the checks looked at holds, not talk stills at 2x. Two sessions on one card. |
| 13 | Two sessions wired Suite Door at the same time; one dropped | Suite Door | $0 | 1 extra paste | about 1 h lost | Nothing stops a second start on an In progress card. |
| 14 | "i dont see the objects only toms animation": the sign floated off to the left; the doors did not show in the session's check | Suite Door | $0 | about 5 min | about 30 min, 1 build | Game-drawn parts were checked with the timeline dragged (seek), which does not replay a status (the doors); the sign's anchor was checked in the bench, not where the family stands in a fight. |
| 15 | Stage props not in the batch: wiring stopped twice for podium and board pictures; the Library did not save Tom's approval | Flight Canceled | $0.09 | 2 taps, 1 message | about 40 min, 2 sessions | The batch plan made only Tom's body; stage pictures were discovered at wiring. |
| 16 | "it looks reall bad ... the podium is super tiny, the cancelled sign is just on the ground? its not funny, the timing is off" | Flight Canceled | $0.05 | a phone recording and note, about 10 min | about 2 h over 3 sessions (one went quiet and was rescued) | The joke lives in the game-drawn staging, which the plan named in one line and the batch preview did not show (the caption bar only named the props). The session's own looks checked letters and overlap, not whether it reads as a joke. It is also the one move where both the design and the line are Claude's drafts. |
| 17 | Million-Miler stopped for 4 stage pictures; the red carpet was keyed away and the car had holes (two new key modes) | Million-Miler | $0.21 | 1 message ("I approve everything") | about 1.4 h | Same as 15. |
| 18 | Million-Miler shipped with Tom appearing at the open door instead of getting out (the session wrote it down as "Tom's call at the play") | Million-Miler | $0 | not yet | not yet | A known miss handed to Tom as a play. The spirit of nightqa1 (a session fixes what it can see) applies: the session saw it and wrote it down. Section 7. |
| 19 | Batch 1 started before a set piece or a Capstone had played; five play cards now wait | Kit | $0 | the backlog of plays | | The pilot's gate asked "did the protocol hold" (it did), not "has this move type played well". Section 10 of the process file already says a new type plays before a batch holds more of it. |

Totals by cause (estimates from the table):

| Cause | Issues | Tom's time | Claude time | Money |
|---|---|---|---|---|
| Game-drawn staging never shown before building | 4, 7, 14, 15, 16, 17, 18 | about 1.5 h | about 6 h | $0.35 |
| Design, line and face not settled before production | 2, 8, 9, 10 | about 1 h | about 3.5 h | $0.36 |
| Session and board mechanics (double starts, blockers, card handling, discoverability) | 3, 10 (cards), 11, 12, 13 | about 15 min | about 2.5 h | $0 |
| fal chat route | 5 | about 1.5 h | about 1.5 h | $0 |
| Poses picked in words | 6 | about 30 min | about 1 h | $0.32 |
| Gate on protocol, not on a played type | 19 | (multiplies the rest) | | |

## 6. What worked (facts)

| What | Evidence |
|---|---|
| The API route | Batch 1: 0 pastes, 4 two-tap buttons, every job made, none failed (the pilot needed 13 hand-carried pastes). |
| Clips | All 10 studio clips of the kit (3 pilot, 7 batch) passed Tom's eye on the first seed; the two pilot clips made again were remade because Tom changed their end picture, not for a clip fault. |
| Matte and bake | 0 pinhole pixels in the grey jeans on every move; Bria never failed. |
| Exact lengths | Every move hits its slot length exactly (4, 5, 5, 7, 7, 1 + 10 s), checked by its own test. |
| The talk hold | Tom judged it alive on Reserve Card Flex; used everywhere since. |

## 7. Should Million-Miler Transfer's design change?

**Recommendation: keep Tom's design (the beats, the line, the effects). Change four things in how the game stages it, before he plays it.** All four are move-file and engine staging; none needs a new picture, clip or matte.

What I saw in the frames I captured from the bench (Battle Guide size 951 x 535, one Pond Grump; the picture is `retro-batch-01-mmt.jpg`; times are on the move's clock after the 1 s banner):

| # | Beat | What the frames show | Change |
|---|---|---|---|
| 1 | He gets out of the car (4.80 s) | At 4.60 the door is open and nobody is there; at 5.20 Tom is standing in front of the car, already out. He appears; he does not get out. The milertransfer1 session noted this too. This is the beat the move is about. | Draw the open door in front of Tom and slide him out from behind its edge before the step-out clip starts (a game move of his idle video, as the back-away already is). If that still reads as a pop, the next try is one clip from a picture of him half behind the door, priced first. |
| 2 | Where the car stops (2.40 s on) | The car parks on the family's own spot: Grace, Rose and Amy stand in front of it, covering the door and the TOM card for the rest of the move, and Tom steps out into the middle of them. | Stop the car in the open ground between the family and the monsters, so the carpet, the door and Tom read clear of everyone. |
| 3 | The arrival (0.80 to 2.60 s) | For about a second the car is a small dark shape in the far field, easy to miss; the swerve is a cut from the front picture to the side picture. | Bring it in bigger and faster, and hide the cut to the side picture in a skid with a dust puff. |
| 4 | The stairs (2.60 to 3.80 s) | They swing in from the top left, partly off screen, and land behind a big monster, so they read as scenery more than a hit. | Keep them fully on screen and land them in front of the monsters' row; check against a big boss and a three-monster fight, in the real fight formation, at both phone sizes. |

Not changed by this recommendation: the 1 s banner, the 10 s length, the stair hit at 3.6 s, the line and its timing, the monsters turning on him, the VIP Arrival status. The Capstone rule asks for a full-screen experience; Tom's design plays on the battlefield with a dim, and his design wins.

## 8. What to change (recommendations; nothing applied by this card)

| # | Change | Fixes | Cost to adopt |
|---|---|---|---|
| R1 | **A staging preview in the plan step.** Before any paid picture, the plan page carries one rough preview per move: Tom's existing idle and run, every game-drawn object as a placeholder at its true size, place, layer and seconds, in the real fight formation, at a phone size. Tom approves the staging, not only the body. | issues 4, 7, 14, 15, 16, 17, 18 | one engine path that plays a move file with placeholders (the bench already draws a pink NOT FINAL box for a missing stage picture) |
| R2 | **Stage pictures are batch jobs.** Every stage picture a move needs is listed on the plan and made in step 2 with Tom's pictures (Art Library jobs started at plan approval), so a wiring session never stops to wait for art. | 15, 17 | plan template line; a session starts the Library job at the Go |
| R3 | **Design, line and face approved per move before a batch plan.** Use the existing Designing a move rule for every batch move. A move whose design or line is Claude's draft is not batched. The plan shows each picture's expression and head direction in words ("eyes toward the left edge"). | 2, 8, 9, 10 | none; already a rule |
| R4 | **A batch waits for its types to play.** A batch may hold a type only after one move of that type has an All good on Tom's phone. Batch 2 (Gamer Geek) waits for the six open play cards. | 19 | a check in board_check.py or the batch card's blocks |
| R5 | **One session per card.** The board refuses `board: start` on a card already In progress from another conversation, and refuses it while the card's blocker is open, and says so on the card. | 3, 12, 13 | board_sync.py rule |
| R6 | **Look at game-drawn parts in real time, in a real fight.** Never by dragging the timeline (a seek does not replay statuses). Measure each object's size on screen as a share of Tom's height and say it on the play card. | 14, 16 | wording in section 6 of the process |
| R7 | **A known miss is fixed, not handed over.** A session that sees a beat fail (the door pop-in) fixes it or stops; a play card is only for taste. | 18 | none; already a rule (nightqa1) |
| R8 | **Fix the process file's facts.** Bria $0.14 a second, run 0.45 and 0.38 s, the ledger rows (Zone One is Baggage Blockade, states as in section 3 here), and once per batch read fal billing against the booked estimates. | section 4 | a doc edit |
| R9 | **Studio cards in order on Tom's phone.** A step card for Tom says "step 2 of 4" and sits first in For you while a batch runs. | 11 | board page |

Not recommended: changing the route, the models, the seed rule or the clip settings. The clips were the one part with no miss.

## 9. Changed by this card

Board only: new card c-ffretro1 (this page), Tom's decision card t-ffretro1, two Claude cards that wait on it (c-ffretro2: apply R1 to R9 to the process; c-milerstage1: the four Million-Miler staging changes), and t-zoneonevoice retired as stale. No game file, no process file, nothing paid.
