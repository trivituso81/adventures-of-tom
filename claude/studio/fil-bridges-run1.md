# fil bridges, run 1 (2026-12-11, card c-rosekf14)

The Floor Is Lava! (Rose, Skill 3, 7.0 s, move id lamby_floor_is_lava). Two bridges, one pass each, `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, 0.92 s, first and last pictures locked, prompts word for word from `fil-bridges.json`. Tom's GO: "$0.15 cap", both file mappings confirmed, fil-B and the fil-Aopen mouth composite kept as they are. Settings and inputs were not changed from the quote.

## Spend

| Item | Amount |
|---|---|
| 2 bridges x $0.0736 (fal estimate, list price) | $0.1472 |
| Ledger rows (`claude/studio/fal-spend.json`, move `lamby_floor_is_lava`) | 2 x $0.07, move total $0.14 (spend.py rounds each row to two places) |
| Cap Tom set | $0.15, not exceeded |
| Retries, second seed, Bria, voice | none |

fal's own billing was not read back; the figure is the list price. Both clips came back 0.917 s (22 frames at 24 fps), so no bill on a longer length.

Requests: B1 `01a2668c-4521-7ad3-96a2-7857d5101f8a`, B2 `01a2668c-4520-7cd1-b6d8-7cf148d770d7`. Inputs were uploaded to fal storage from the repo files and checked to the byte against `main` (standing anchor 233,180; fil-A 291,993; fil-B 283,368).

## What was delivered

| Bridge | File | Frames | Plays in the move |
|---|---|---|---|
| B1 stand to A | `art/raw/clips/fil-bridge1-stand-A-t1.mp4` | 768x1344, 22, 24 fps | 0.0 to 0.5 s forward (x1.83), 6.4 to 7.0 s backward, free |
| B2 A to B | `art/raw/clips/fil-bridge2-A-B-t1.mp4` | 768x1344, 22, 24 fps | 2.6 to 3.0 s forward (x2.29), 5.2 to 5.6 s backward, free |

Sheets: `fil-bridge1-t1-strip.jpg` and `fil-bridge2-t1-strip.jpg` (frames 0, 3, 6 ... 21).

Measured: outline overlap of the first and last frame with the locked pictures is 0.956 to 0.960 for all four ends. In all four the figure sits about 8 px lower and about 1.8 percent taller than the locked picture (at 720x1280), the same offset as bst, so it is the 768x1344 re-render and not a pose miss. B1's last frame and B2's first frame have the same outline box, so the join between the two is continuous. Mean pixel difference to the locked pictures 4.95 and 5.29 (B1), 5.36 and 5.27 (B2); the two locked pictures differ from each other by 4.19 and 4.36, so this number does not separate a miss from a hit.

## What the frames show (described first, then the verdict)

| Bridge | Frames | Verdict |
|---|---|---|
| B1 stand to A | Hands together at her waist (0). Head dips about 26 px and her eyes are closed in frames 3 to 8 (6 frames, 0.25 s); both hands go behind her back (3). The lamb shows behind her back (6), comes round to the near hip (9) and up to her chest, held with both hands, face toward the viewer (12). A finger lifts at shoulder height (11 and 12), then the arm swings out and points down and ahead (15). Smile closed throughout. Frames 15 to 17 settle, frames 18 to 21 are still (mean change under 0.5). Nothing falls, no glow. | Works. Flags: closed eyes for 6 frames; her feet centre slides about 12 px to the right through frames 1 to 11 and is back by frame 13 (feet row steady, 1159 to 1161); the pointing finger rises before the arm goes out, so the point arrives about frame 15 of 21. |
| B2 A to B | Pose A at the start, arm pointing down (0). Deeper crouch, head down (3 to 7), eyes closed in frames 5 to 9 (5 frames). She rises (8), feet leave the ground at frame 9, peak at frames 14 and 15 (feet 162 px above the floor row, in 768x1344 pixels), open hand out at shoulder height (12 to 15). Lamb held at her chest the whole time. She comes down (16 to 18, hair flying), feet back on the floor row at frame 19, then knees bent, closed grin with teeth showing, hand out at about chest height (21). | Works. Flags: closed eyes for 5 frames; the clip is still moving at its last frame (change from frame 20 to 21 is 4.1, the same size as mid-move), so it arrives on fil-B in motion and never holds; she lands at fil-B's foot position, 16 px right of where she took off, as the locked pictures differ. About 10 frames (0.42 s) are in the air. |

In game time the closed eyes last about 0.14 s (B1) and 0.09 s (B2) after the speed-up, so they will read as a blink. That is for Tom's eye.

Measurements flag, Tom's eye decides. No second seed or retry was run on either bridge.

## Not done, on purpose

No Bria matting, no retry, no second seed, no voice (the line "The floor is LAVA! Get on a cushion!" is in `data/lines.js` and was not baked or generated), no wiring, no move spec. The cushion, lava puddle and lava splash were not touched.

## Next, after Tom's QA

Card c-rosekf15 (quote the Bria v3 matte for the two bridges, the stills and the three props, then stop for his GO), blocked by t-fil-bridges-qa.
