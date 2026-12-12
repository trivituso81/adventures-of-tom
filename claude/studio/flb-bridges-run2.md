# flb bridge 2, retry (run 2, 2026-12-11, card c-rosekf29)

Tom (18:16): B1 passes as is. B2 failed, retry once (cap $0.10), Bria held at $0.00. Before the retry flb-B was shifted so Rose lines up with flb-A, piccheck re-run. One pass, no second seed.

## What changed (one try, two edits Tom asked for)

| Item | t1 | t2 |
|---|---|---|
| flb-B.png | shifted up to feet row 1097 only | moved 34 px toward the picture's left edge on flat #808080 (exact shift, the 34 columns that came in are #808080), same feet row |
| Prompt | P2 of flb-bridges.json | P2 plus "In one continuous smooth motion", "Her eyes stay open the entire time" (replaces "Her eyes stay wide open"), "lowers smoothly" |
| Everything else | 768P, 0.92 s, seed 1, prompt expansion off, safety checker on, first = flb-A, last = flb-B | same |

Why 34 px: the body of flb-A and flb-B were not on the same column. Hip and skirt centre differed by 35 px and the whole-figure box centre by 33 px (A 326.5, B 359.5), so flb-B moved 34 px. After the move the box centres are A 326.5 and B 325.5, the head 342.0 and 337.7, the body mass below the chin line 340.8 and 326.1. The last number stays 15 px apart because the crossed legs reach forward. The 70 px of "slide" in t1 was the midpoint of the bottom 40 rows (feet), 357 standing and 288 seated: that moves when she sits cross-legged because the feet come forward, so it can not be removed by lining up the body. With the body aligned the same measure reads 357 and 253.5.

Words: Tom's "ear-side arm" and "nose-side hand" were written as the arm nearer the camera (hugs the lamb) and the hand farther from the camera (goes to the knee), the same two hands as t1, by the studio rule that hands are named by distance from the camera. Zero left or right words, zero emotion words in the prompt (175 words).

`tools/polish/flb_prep.py` now carries the shift (`DX`), reproduces flb-A and flb-Aopen byte for byte and flb-B with the shift. piccheck PASS (ghost, background, feet) on flb-A, flb-Aopen and flb-B.

## Spend

| Item | Amount |
|---|---|
| 1 bridge (fal list price) | $0.0736 |
| Ledger row (`sofa_cushion_citadel`) | $0.07, move total $0.21 (three rows at two places; list total $0.2208) |
| Tom's cap | $0.10, not exceeded; far under the $2 alert |
| Bria, second seed, further retry | none |

Request `01a2680b-5336-7ed0-873d-eea2b0d762cd`. File `art/raw/clips/flb-bridge2-A-B-t2.mp4` (768x1344, 22 pictures, 24 fps). Strip `claude/studio/flb-bridge2-t2-strip.jpg` (frames 0, 2, 4 ... 14). t1 is kept as the record of the first try.

## What the frames show (described first, then the verdict)

| Item | Frames | Reading |
|---|---|---|
| Overlap with locked pictures | first 0.954 (flb-A), last 0.958 (flb-B, shifted) | ends match |
| Horizontal alignment | box centre stays 320 to 326 for all 22 frames (flb-A 326.5, flb-B 325.5), body mass 341 falling to 323 then 326, feet row 1104 to 1105 at the ends | no sideways slide; t1 moved the feet midpoint 70 px |
| Head | head centre 342, 339 (frame 1), then leans forward to 289 at frame 9 (53 px) and comes back to 338 at frame 14 | the head leans forward over the lamb on the way down, a new thing compared with t1 to look at |
| Smoothness | steps between pictures: 2.3, 7.7, 0.6, 7.1, 7.2, 7.0, 7.3, 0.4, 6.8, 6.4, 4.7, 0.4, 4.5, 4.6, 0.4, 0.3, 0.6, 0.3, 0.2, 0.2, 0.2. Ten of 21 steps are near-duplicates (under 0.8). Picture pairs repeat at frames 2 to 3, 7 to 8, 11 to 12 and 14 to 15; the rest move in a steady 4 to 8 | the clip is steppy in the middle, about the same as t1; not smoother |
| Eyes | open at frames 0 to 6, lidded and looking down at 8, closed at 10 and 12, open at 14 and 16 (sampled every second frame) | closed for about 4 to 5 pictures in the middle of the sit (about 0.2 s, 0.1 s at game speed); the request "open throughout" was not met |
| Pose | straight drop, no hop or spin; lamb stays hugged in the nearer arm; the farther arm lowers and rests on her knee by frame 12; seated, crossed legs, closed smile | as asked |
| Settles | still from frame 14 (steps 0.4, 0.3, 0.6, 0.3, 0.2, 0.2, 0.2) | the last 7 pictures hold |

Measurements flag, Tom's eye decides. Two of the three asked changes are met (alignment, pose). The other two are not: eyes still close in the middle and the pictures still double up. No further retry was run.
