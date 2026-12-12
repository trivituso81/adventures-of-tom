# lbp bridges, run 1 (2026-12-11, card c-rosekf17)

Lamby Bop (Rose, Basic, 4.0 s, move id pocket_pretzel_and_pat). Two bridges, one pass each, `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, 0.92 s, first and last pictures locked, prompts word for word from `lbp-bridges.json`. Tom's GO (12-11 11:43): "up to $0.15 cap", raw clips for his visual QA, stop before any matting spend. Settings and inputs were not changed from the quote.

## Spend

| Item | Amount |
|---|---|
| 2 bridges x $0.0736 (fal estimate, list price) | $0.1472 |
| Ledger rows (`claude/studio/fal-spend.json`, move `pocket_pretzel_and_pat`) | 2 x $0.07, move total $0.14 (spend.py rounds each row to two places) |
| Cap Tom set | $0.15, not exceeded |
| Retries, second seed, Bria, voice | none |

fal's own billing was not read back; the figure is the list price. Both clips came back 0.917 s (22 frames at 24 fps), so no bill on a longer length.

Requests: B1 `01a266a2-804f-78c3-8fdb-41d17b833e49`, B2 `01a266a2-8089-7993-b27c-96482602173c`. Inputs were uploaded to fal storage from the repo files and checked to the byte (standing anchor 233,180; lbp-A 287,309; lbp-B 377,798).

## What was delivered

| Bridge | File | Frames | Plays in the move |
|---|---|---|---|
| B1 stand to A | `art/raw/clips/lbp-bridge1-stand-A-t1.mp4` | 768x1344, 22, 24 fps | 0.0 to 0.5 s forward (x1.84), 3.5 to 4.0 s backward, free |
| B2 A to B | `art/raw/clips/lbp-bridge2-A-B-t1.mp4` | 768x1344, 22, 24 fps | 1.8 to 2.1 s forward (x3.07), 2.7 to 3.0 s backward, free |

Sheets: `lbp-bridge1-t1-strip.jpg` and `lbp-bridge2-t1-strip.jpg` (frames 0, 3, 6 ... 21).

Measured: outline overlap of the first and last frame with the locked pictures is 0.956 and 0.957 (B1), 0.956 and 0.950 (B2); shifted by up to 4 px vertically it is 0.961 to 0.964. In all four the figure sits about 8 px lower and about 1.8 percent taller than the locked picture (at 720x1280), the same offset as bst and fil, so it is the 768x1344 re-render and not a pose miss. B1's last frame and B2's first frame have the same outline box, so the join between the two is continuous.

## What the frames show (described first, then the verdict)

| Bridge | Frames | Verdict |
|---|---|---|
| B1 stand to A | Hands together at her waist, eyes open (0). Head dips and turns down, both hands go behind her back (1 to 5). Eyes closed in frames 6 to 13 (8 frames, 0.33 s) while the head is bowed. Lamb shows behind her back on the far side (5), comes round to her hip (10) and up against her belly, held by the hand nearer the camera, his face turned to the viewer by frame 13. Eyes open again from frame 14, head comes up, she holds the lbp-A pose (15 to 21). Her feet slide about 10 px toward her back between frames 1 and 13 and return by 15. Nearly still from frame 15 (change between pictures 0.15 to 0.7, mid-move 3 to 4.7), with one near-pause at frames 7 to 8 (0.25). | Works. Flags: eyes closed for 8 frames; feet drift about 10 px and come back; a one-frame pause mid-move. Lands on lbp-A and holds. |
| B2 A to B | Pose A at the start, Lamby against her belly (0). Lamby drops to hip height held across her body by the arm in front of her torso, she leans forward, back heel lifts, front foot steps out (1 to 5); eyes closed in frames 3 to 5 (3 frames). Eyes open from 6. The arm in front of her torso swings Lamby out and up, the other arm swings out behind with an open palm (6 to 9); the same arm holds him in every frame, no hand change seen. Feet reach lbp-B's stance by frame 8 (about 61 px from where she started). From frame 15 it is still (0.2 to 0.6); frames 9 to 14 are small settling (about 1.2). Last frame matches lbp-B by eye: lamb height, arm angles, lunge, smile, wide eyes. | Works. Flags: eyes closed for 3 frames; most of the motion is in the first 9 frames, about 0.12 s on screen after the x3.07 speed-up, then 13 frames hold; Lamby ends at chest-to-hip height, as in lbp-B. |

In game time the closed eyes last about 0.18 s (B1) and 0.04 s (B2) after the speed-ups, so B1 will read as a slow blink and B2 as a flicker. That is for Tom's eye.

Hand swap, the flag from the quote: I do not see it in these frames. The arm that hugs Lamby at the start is the arm in front of her torso, and the same arm swings him out. The outline cannot tell a sleeve from a sleeve, so Tom's eye decides.

Measurements flag, Tom's eye decides. No second seed or retry was run on either bridge.

## Not done, on purpose

No Bria matting, no retry, no second seed, no voice (the line "Lamby bop!" is in `data/lines.js` and was not baked or generated), no wiring, no move spec, no heart prop work.

## Next, after Tom's QA

Card c-rosekf19 (quote the Bria v3 matte for the two bridges and the stills, then stop for his GO), blocked by t-lbp-bridges-qa.
