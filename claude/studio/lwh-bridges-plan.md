# Lollipop Whack: bridge plan and quote (rosekf4, 2026-12-10)

Card c-rosekf4. Rose, Candy Crusher, Basic, 4.0 s. Data and prompts: `claude/studio/lwh-bridges.json`. Keyframes: `claude/studio/lwh-keyframes-prep.md`. Run once each on 12-10 23:3x (rosekf4a, after Tom's GO), $0.2208 spent, waits for Tom's QA.

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, 0.92 s each. Every window is shorter, so each clip is sped to its window in the game (free).

## Timeline (4.0 s)

| Seconds | Part | Source | Cost |
| --- | --- | --- | --- |
| 0.0 to 0.5 | Lollipop comes out from behind her back to chest height | lwh1, standing to A | $0.0736 |
| 0.5 to 0.7 | Hold A | still | free |
| 0.7 to 1.1 | Lift to her mouth, one lick | lwh2, A to B | $0.0736 |
| 1.1 to 1.3 | Hold B | still | free |
| 1.3 to 1.6 | Lollipop comes down; game slides Rose to the monster | lwh2 reversed | free |
| 1.6 to 1.9 | First whack (impact 1.9 s) | lwh3, A to C | $0.0736 |
| 1.9 to 2.1 | Hold C | still | free |
| 2.1 to 2.4 | Swing back | lwh3 reversed | free |
| 2.4 to 2.7 | Second whack (impact 2.7 s) | lwh3 again | free |
| 2.7 to 3.4 | Hold C / Copen mouth swap, "Lollipop WHACK!" 2.7 to 3.4 s | stills | free |
| 3.4 to 3.65 | Swing back; game slides Rose home 3.4 to 3.9 s | lwh3 reversed | free |
| 3.65 to 4.0 | Lollipop goes behind her back | lwh1 reversed | free |

Game draws: rose-sugarburst.png on the monster at 1.9 s and 2.7 s (brief stop, small shake, knock-back); the words LOLLIPOP WHACK! over the monster from 2.7 s.

## Quote

| Item | Price |
| --- | --- |
| 3 paid bridges at 0.92 s (fal estimate_cost today, confidence exact) | **$0.2208** |
| Worst case if billed on delivered length (up to 1.62 s each) | about $0.39 |
| Bria matting of the 3 clips after QA (about $0.13 each, quoted again before it runs) | about $0.39 |
| Spent on lwh so far | $0.00 |

## Result (rosekf4a, 2026-12-10)

Tom (12-10 23:28) remade lwh-A and lwh-B so the far hand holds the lollipop in A, B and C (lwh-C and lwh-Copen unchanged from rosekf4). piccheck PASS on the new A and B (feet row 1097, x-centre 357.0, shift dy -1). The three bridges ran once each, seed 1, prompt expansion off, 0.92 s, 22 frames, 768 x 1344, $0.2208 logged (lamb_tuck_ankle_tackle total $0.22). Clips: `art/raw/clips/lwh-bridge1-stand-A-t1.mp4`, `lwh-bridge2-A-B-t1.mp4`, `lwh-bridge3-A-C-t1.mp4`. Sheet: `claude/studio/lwh-bridges-t1-sheet.jpg` (8 frames per clip).

| Bridge | First and last frame | What the frames show | My flag |
| --- | --- | --- | --- |
| 1 stand to A | Both match the pictures | Hands unclasp, far arm goes behind her, a swirl shows at her back, it comes out and lifts to chest height | Eyes closed and head dipped for about 5 frames (frames 5 to 9, about 0.2 s), the same closed-eyes miss as phc bridges 1 and 4 |
| 2 A to B | Both match | Lollipop rises to her mouth, one lick, ends with tongue on the candy; one laughing closed-eyes frame at frame 3 | The candy goes from pastel (A) to vivid (B) during the clip; looks smooth |
| 3 A to C | Both match | Knee lifts, lollipop goes up beside and behind her head, then the arm snaps out to full extension, near hand on hip, ends in the lunge | No hand swap. The lollipop is partly hidden behind her head in frames 6 to 9 and the arm jumps to full extension between frames 9 and 10; her back foot lifts before the lunge (not planted) |

Not retried: the cap leaves $0.078 (one more bridge) but a second seed needs Tom's word.

## Retry (rosekf4b, 2026-12-10)

Tom: bridge 2 passes; bridges 1 and 3 fail. One prompt-only retry each (same keyframes, seed 1), $0.1472, clips `lwh-bridge1-stand-A-t2.mp4`, `lwh-bridge3-A-C-t2.mp4`, sheet `lwh-bridges-t2-sheet.jpg`. Bridge 1: eyes still close and head dips for about 3 frames, swirl still shows at the hip, then rises (not fixed). Bridge 3: lollipop stays in front, direct thrust into the lunge, one small knee lift (improved). Not retried again: a third bridge 1 try is Tom's call.

## Matte, bake, wire (rosekf4c, 2026-12-11)

Tom locked bridge 1 (t2, his override), bridge 2 (t1), bridge 3 (t2). Bria v3 $0.1375 (3 x $0.0458), clips baked by `tools/clip-bake/lwh_bake.py`, wired by `tools/polish/lwh_wire.py`, test `tools/movebench/lwh_test.py`. The timeline above holds except the run home is 0.3 s (put-away 3.7 to 4.0 s). Recording: art/raw/clips/lwh-solo-test-r1-big.mp4 and -trio.mp4. Open: the runs show the pink hoodie.

## Risks

- lwh-A's lollipop is paler and a little smaller than the vivid one in B and C, so bridges 2 and 3 start pastel and end vivid.
- Bridge 1 starts from the clasped-hands anchor, so the lollipop appears from behind her back inside 0.92 s; it did, but her eyes close while it does.
- Everything else is the free staging in the timeline above; Bria matting and wiring wait for Tom's QA.
