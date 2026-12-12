# Crunchy Sugar-Cube Pop: bridge plan and quote (gracekf1t, 2026-12-10)

Card c-gracekf1. Grace, Squishy Collector, Skill 3, 7.0 s. Data: `claude/studio/csp-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/csp-keyframes-prep.md`. Raw bridges made 12-10 20:42 on Tom's Go ($0.2752 booked, gracekf1u); not matted.

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge.

## Timeline (7.0 s)

| Seconds | Part | Source | Cost |
|---|---|---|---|
| 0.0 to 0.6 | Bridge 1: both hands bring the cube from behind her back to her chest | csp1, standing to csp-A, 0.92 s clip at about 1.53x | $0.0736 |
| 0.6 to 1.1 | Bridge 2: lunge and punch, cube crushed in the far fist; crunch at 1.1 s | csp2, csp-A to csp-B, 0.92 s clip at about 1.84x | $0.0736 |
| 1.1 to 2.2 | Hold the hit pose | csp-B still | free |
| 2.2 to 2.8 | Bridge 2 played backward, then face swap to csp-C | csp2 reversed (reuse plus reverse), about 1.53x | free |
| 2.8 to 5.4 | Hold csp-C; line "Crunchy ones are the BEST." from 2.9 s for 1.6 s | csp-C / csp-Copen mouth swap | free |
| 5.4 to 7.0 | Bridge 3: cube goes behind her back, arms come down | csp3, csp-C to standing, asked as 1.6 s so it plays at 1.0x | $0.128 |

Decision (mine): Bridge 3 is asked at 1.6 s, not the 0.92 s minimum, so its two-step motion plays at real speed instead of slowed to 0.58x (about 14 pictures a second). It adds $0.054.

## Quote

| Item | Price |
|---|---|
| 3 unique bridges (fal estimate, exact, list price) | **$0.2752** |
| Free reverse reuse | $0.00 |
| Worst case if billed on delivered length (up to +0.7 s each) | $0.44 |
| Spent on this move so far (ledger) | $0.00 |

Logging: each paid bridge is a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add crunchy_sugar_cube_pop ...`); `spend.py` prints ALERT when the move passes $2. Bria matting comes later, priced after Tom's raw-bridge QA.

## Prompts

Physical motion words only; no left or right words; no emotion metaphors. Full text in `csp-bridges.json`.

## Still missing

`csp-prop-crunch.png` (the tangerine-orange and white crunch burst) was not in the zip. Needed only for wiring (Step 3).

## Raw bridges (gracekf1u, 2026-12-10)

Made once each on Tom's Go, $0.2752 booked (move total $0.27). Files: `art/raw/clips/csp-bridge1-idle-A-t1.mp4`, `csp-bridge2-A-B-t1.mp4`, `csp-bridge3-C-idle-t1.mp4`.

| Bridge | Delivered | What the frames show | Verdict |
|---|---|---|---|
| 1 standing to csp-A | 0.917 s, 22 pictures | Cube pops into the far hand at her side (pictures 1 to 2), not from behind her back; up to the chest by 8, held on csp-A 10 to 21; eyes shut in a smile 5 to 9; feet steady | Usable. Same entry as bbp bridge 1, which you accepted. |
| 2 csp-A to csp-B | 0.917 s, 22 pictures | Holds A 0 to 3, lunge with the cube raised by her face as a wind-up 4 to 7, full punch at 9, holds B 10 to 21; one cube, no duplicate; feet land on B's spot | Passes. Free bake trim so full reach lands on the 1.1 s crunch. |
| 3 csp-C to standing | 1.625 s, 39 pictures | Bangle hand takes the cube to her hip 9 to 17, out of sight behind the hip at 18; hand on hip 18 to 22; arms at her sides from 24, idle held 24 to 38; eyes shut in a smile 13 to 23 | Passes. |

Next: Bria matte only after Tom's look (t-cspbridge-look). Still missing: csp-prop-crunch.png.

## Bria matte quote (gracekf1v, 2026-12-10 20:49)

Tom approved all three raw bridges ("Bridges OK"). Bridge 2 is trimmed for free to frames 0 to 11 (0.5 s, `art/raw/clips/csp-bridge2-A-B-t1-trim12.mp4`): the punch reaches full reach at frame 10, frames 11 to 14 settle, 15 to 21 are still. Forward plays at 1.0x so full reach is on screen 1.02 to 1.1 s; the hit hold 1.1 to 2.2 s holds frame 11 (not the csp-B still, which differs by the settle); the reverse 2.2 to 2.8 s plays the 12 pictures backward at about 0.83x and moves from its first picture.

| Item | Length or count | Price at list |
|---|---|---|
| Bria video matte, bridge 1 (whole) | 0.917 s | $0.0458 |
| Bria video matte, bridge 2 (trimmed) | 0.5 s | $0.025 |
| Bria video matte, bridge 3 (whole) | 1.625 s | $0.0813 |
| Bria still cut-outs, csp-C and csp-Copen | 2 | $0.036 |
| **Total** | | **$0.188** (at most $0.24 if billed per started second) |

Endpoint `bria/video/background-removal/v3` at $0.05 a second (fal get_pricing; fal's estimator does not cover it). Move total after: about $0.46. Waits for Tom's Go on t-cspmatte-go.

## Matte, bake, wiring and critic (gracekf3a, 2026-12-10 20:55)

Tom's Go 20:55 (up to $0.24): Bria video matte of the three bridges (bridge 2 from the trim) and cut-outs of csp-C and csp-Copen, booked $0.20 (move total $0.47). Edges checked on magenta: clean hair and fist, no halo. Baked by `tools/clip-bake/csp_bake.py`, wired by `tools/polish/csp_wire.py`, test `studiomove_test.py crunchy_sugar_cube_pop` FAILS: []. The hold 1.1 to 2.2 s is its own clip (`grace_csp_hit`, the punch's last picture), because a part's pad stops at 0.5 s.

Round 1 fixes (free): the punch now ends on picture 10 (the first at full reach) so full reach lands on the 1.1 s crunch; bridge 3 starts at picture 8 (its first eight are a still C) so the put-away moves from 5.4 s.

Separate critic, two rounds at 951 x 648 (cards and films in `claude/studio/csp-critic/`): STOP after round 2, lowest 4 (L2 did not gain).

| Line | Round 1 | Round 2 |
|---|---|---|
| L1 | 4 | 5 |
| L2 | 4 | 4 |
| L3 | 5 | 5 |
| L4 | 5 | 6 |
| L5 | 6 | 6 |
| L6 | 6 | 7 |
| L7 | 5 | 5 |
| L8 | 6 | 5 |
| L9 | 7 | 7 |
| L10 | 6 | 6 |
| L11 | 7 | 7 |
| L12 | 6 | 6 |
| L13 | 6 | 7 |

What the critic still names, and what it needs:
- No visible crunch (L1, L2): the cube in her fist looks the same before and after; the crunch burst is a painted stand-in. Needs Tom's csp-prop-crunch.png (two chat attachments did not arrive; the upload panel was opened).
- The turn-bar push back does not show (L10): the rule pushes 30, which did not change the order in the Lab fights. A rules question, not an animation fix.
- The open mouth reads small (L4): csp-Copen's open mouth is a small gap at 951 x 648.
- The bursts read about 0.1 s after full reach on the fight clock (0.25 s in film seconds); Tom locked the crunch at 1.1 s.
- About 0.9 s of still hold after the line (4.5 to 5.4 s), as in Tom's locked timeline.

## Tom's wiring pass (gracekf3b, 2026-12-10 21:32, $0.00)

Tom: hold sign-off for one free wiring pass. Done in `tools/polish/csp_wire.py`:
- The punch's first full-extension picture (10) shows from 1.05 s (FULL). At FULL: the fist burst, a 0.15 s tangerine shockwave ring and a white one 0.05 s behind it (painted `racket-rings`), a bonk.
- At 1.2 s (CONTACT, the ring's 0.15 s after FULL): the hit (damage, `clobber-impact`), a larger burst on the monster, CRUNCH! in storybook lettering over the monster (`words`, `style: story`, as Konami Code and the Capstone banners), the knock-back and the camera punch.
- With the prop in the repo the script also flies two sugar-crystal chunks (the prop picture at 0.3 and 0.22, spinning) from her fist to the monster over those 0.15 s, and both bursts become the prop (0.55 at the fist, 1.25 on the monster). Without it, the bursts are painted stand-ins and no chunks fly.
- The line from 3.1 s for 1.6 s (ends 4.7 s); the talk part 2.8 to 5.1 s; the put-away 5.1 to 7.0 s (bridge 3 pictures 8 to 38 at 0.68x). A 0.4 s beat after the line.
- The turn-bar rule is unchanged (Tom: r2-trio shows the push).
Checked: `studiomove_test.py crunchy_sugar_cube_pop` FAILS: [] (hits [1.2], line 3.1 s, lower 5.1 s); `smoke.py` passes but for the tag bump the push makes; a check recording of both fights shows the rings at her fist, the burst and CRUNCH! over the monster, nothing cut by the edge.

### Stuck: csp-prop-crunch.png has not reached the session (every try)

| Try | What was tried | Why it failed | Plan after it |
|---|---|---|---|
| 1 (20:42) | Tom attached csp-prop-crunch.png to his message | The uploads folder still held only the first message's zip and text file | Ask again, and say so |
| 2 (20:49) | Tom attached the PNG again | Same: nothing new in the uploads folder | Open the fal upload panel instead (a different route) |
| 3 (20:55) | fal upload panel | The panel never sent a file link back (the app did not answer) | Tom zipped it |
| 4 (21:32) | csp-prop-crunch.zip attached | Same: nothing new in the uploads folder. Only the session's first message's attachments arrived | Next: a fresh conversation with the zip attached to its FIRST message (that is how csp.zip arrived) and the prompt on card c-gracekf3 |
| 5 (21:58) | Fresh chat, zip on the first message | The only upload was 35c4769e-csp.zip: the four old keyframes as jpegs (csp-A, csp-B, csp-C, csp-Copen), not csp-prop-crunch. A search of the whole workspace found no prop file | Stop. Nothing made, nothing paid. Tom zips only csp-prop-crunch.png as csp-prop-crunch.zip and checks the attachment chip; if it still arrives as csp.zip, add an Art Library entry so Tom uploads it with UPLOAD MY OWN and APPROVE. Not done: a stand-in prop made from the cube in csp-B (it would not be his burst picture) |

## Prop installed, round 3 and critic (gracekf3c, 2026-12-10 22:45, $0.02)

csp-prop-crunch arrived as an image attached to the first message of the new chat (a 1530 x 2720 JPEG, the sugar-cube burst on grey). Prep, free: resized to 720 x 1280 PNG (box filter), border-connected grey within 14 levels snapped to exactly #808080 (773,927 px), saved as `art/raw/keyframes/grace-squishy-collector/csp-prop-crunch.png` (content x 69 to 649, y 350 to 932). `piccheck.py`: ghost PASS, background PASS, feet FAIL by design (no figure, same as the earlier props). On magenta the soft dust rays kept a grey fringe on the flat key, so one Bria still cut-out was run (`fal-ai/bria/background/remove`, $0.018, booked $0.02, request 01a263c8-1adb-7981-97be-a0c961ad0d48; move total $0.49, inside the $0.24 matte cap). The cut-out is `bridges/csp-prop-crunch-cut.png`; the prop is baked from it with `--bg alpha` (`csp_bake.py` now builds `grace/csp_crunch` from `PROP_CUT`).

Wiring (`csp_wire.py`, move file rev 8): both bursts are the prop (0.55 at the fist, 1.25 on the monster) and two sugar chunks (0.3 and 0.22) fly from the fist to the monster from 1.05 s over about 0.15 s. One fix was needed: the second chunk had `arc: -14`, which the move schema refuses (arc is 0 to 200); it is `14` now. `studiomove_test.py crunchy_sugar_cube_pop` FAILS: []; `smoke.py` passes but for the tag bump `ship.py` makes.

Frames looked at (film at 50 frames a second, big monster and trio): fist burst and white ring at full reach; two chunks leave the fist and reach the monster's chest in about 0.1 s of film; the burst on contact is larger than the fist burst; CRUNCH! and 18 sit clear of the panels and the screen edge. The chunks are small (about 12 px at 951 x 648). The first recording of the big fight was flagged by the recorder as not real time (a stall over 0.12 s on this two-core machine); the second run was 55.5 frames a second with no stall and is the one kept.

Separate critic (a fresh agent that had not seen this plan), round 3: L1 6, L2 5, L3 4, L4 0 (it could not judge a line), L5 5, L6 6, L7 3, L8 3, L9 7, L10 5, L11 7, L12 6, L13 7. `loop.py score` says STOP (lowest 0, stop-loss on L3, L4, L5, L7, L8, L10, L12). Card and films: `claude/studio/csp-critic/r3-card.json`, `r3-big.mp4`, `r3-trio.mp4`; log `claude/studio/polish/crunchy_sugar_cube_pop.md`.

Caveats on the critic's round 3 (measurement flags, Tom's eye decides):
- The packet's sharp stills are captioned with the beat's planned second (0.99, 1.01, 1.06, 1.27, 1.29) but are rendered at move seconds 1.13, 1.30, 1.37, 1.47, 1.55 (`report.json`, `sharp[].clock`). The critic read "burst already on screen at 1.01 while the arm only starts at 0.99" from that caption, so its L3 and L8 timing complaints rest partly on a mislabelled caption. The film itself shows the order right: fist burst, chunks in flight, then the burst on contact.
- L4 0: the critic saw her mouth closed in every frame it opened. In three frames I pulled from the big film at 3.55, 4.0 and 4.45 s (the line is 3.1 to 4.7 s on the move clock) her mouth reads open and smiling; three frames do not prove the lip sync alternates all the way through, so Tom's eye on the film is the check.
- What stays true in the frames: the cube in her hand is small (about 15 to 25 px, under a quarter of her height), the chunks are small, the face does not change on the hit, and about three seconds after the line are held.

### Every try at csp as a whole (three critic rounds below the bar)

| Round | Lowest | What was changed before it | Why it missed | Plan after it |
|---|---|---|---|---|
| 1 | 4 | Baked from Tom's bridges, painted stand-in bursts | Cube did not visibly crunch (stand-in burst); crunch landed after the fist was already out | Punch ends on the first full-reach picture; bridge 3 starts at picture 8 |
| 2 | 4 | Round 1 fixes | L2 still 4: still no visible crunch; turn-bar push not shown; open mouth small | Tom held sign-off for a free wiring pass and the real prop picture |
| 3 | 0 (L4 not judged); next lowest 3 (L7, L8) | His prop picture (Bria cut-out), chunks, rings at full reach, CRUNCH! on contact, line 3.1 s, put-away 5.1 s | Cube in hand and the flying chunks read small; no wind-up, no face change on the hit; about 3 s of hold after the line; two timing complaints rest on mislabelled stills | Stop-loss: not a fourth round the same way. Tom looks at r3-big and r3-trio and decides (sign-off card t-cspsignoff-r3); notes become one free change each |
