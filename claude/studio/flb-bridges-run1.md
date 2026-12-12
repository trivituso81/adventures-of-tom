# flb bridges, run 1 (2026-12-11, card c-rosekf27)

Fort Lamby (Rose, Skill 4, 7.0 s, move id sofa_cushion_citadel). Two bridges, one pass each, `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, 0.92 s, first and last pictures locked, prompts word for word from `flb-bridges.json`. Tom's GO (18:06): "$0.1472 cap", Bria held until raw QA passes. Settings and inputs were not changed from the quote.

## Spend

| Item | Amount |
|---|---|
| 2 bridges x $0.0736 (fal estimate, list price) | $0.1472 |
| Ledger rows (`claude/studio/fal-spend.json`, move `sofa_cushion_citadel`) | 2 x $0.07, move total $0.14 (spend.py rounds each row to two places) |
| Cap Tom set | $0.1472, not exceeded; far under the $2 alert |
| Retries, second seed, Bria, voice | none |

fal's own billing was not read back; the figure is the list price. Both clips came back 0.917 s (22 frames at 24 fps).

Requests: B1 `01a26801-71c4-7f50-a28e-d555bd986160`, B2 `01a26801-71c4-7641-93db-48fcf462bc3e`. Inputs were uploaded to fal storage from the repo files and checked to the byte (anchor 233,180; flb-A 307,064; flb-B 307,972).

## What was delivered

| Bridge | File | Frames | Plays in the move (Tom's locked timeline) |
|---|---|---|---|
| B1 stand to A | `art/raw/clips/flb-bridge1-stand-A-t1.mp4` | 768x1344, 22, 24 fps | 0.0 to 0.5 s forward (x1.84), 6.4 to 7.0 s backward, free |
| B2 A to B | `art/raw/clips/flb-bridge2-A-B-t1.mp4` | 768x1344, 22, 24 fps | 3.1 to 3.6 s forward (x1.84), 5.4 to 5.9 s backward, free |

Sheets: `flb-bridge1-t1-strip.jpg` and `flb-bridge2-t1-strip.jpg` (frames 0, 3, 6 ... 21).

Measured (at 720x1280): outline overlap with the locked first and last pictures is 0.957 and 0.954 (B1), 0.954 and 0.958 (B2). In all four the figure sits about 8 px low, the same 768x1344 re-render offset as fil and bst, not a pose miss. B1's last frame and B2's first frame have the same outline box (top 327, x 140 to 505/506), so the join is continuous.

## What the frames show (described first, then the verdict)

| Bridge | Frames | Verdict |
|---|---|---|
| B1 stand to A | Hands together at her waist, head turned toward the viewer (0). Her head dips and her eyes close from frame 3 on (3, 6, 9, 12 all closed); both hands go behind her back and the lamb shows behind her hip (3 to 9), coming from behind her, not appearing. It comes round to the front at the near hip (12), then up to her chest, hugged in the near arm, with the far arm out ahead at chest height, palm open and facing up (15). Eyes open again at frame 15, closed smile throughout. Frames 15 to 21 settle (step change 1.2 falling to 0.6). Nothing falls, no glow, feet stay on the floor row (1104 to 1105). | Works. Flags: eyes closed for about 12 of 22 frames (frames 2 to 14), about 0.27 s at game speed; her feet centre drifts about 9 px right while she dips (frames 1 to 12) and is back by frame 15; the lamb is swung out at the hip before it reaches her chest. |
| B2 A to B | Standing, lamb at her chest, far arm out, palm up (0). She bends her knees (2 to 3, head down), her feet slide to the left of the picture, and she lowers to the ground in one straight drop, no hop and no spin (5 to 9). Eyes open at 6, closed at 9 and 12, open again at 15. Lamb stays hugged against her chest the whole time. Her far arm stays out until about frame 12, then comes down to rest on her knee (15 to 18). Seated, legs crossed, closed smile, far hand on knee (18 to 21). | Works. Flags: from frame 2 to frame 16 the clip repeats each picture twice (step change alternates 6 to 8 then 0.4), so it moves at about 12 pictures a second in that stretch and will read as steppy, slowed to x1.84 it is about 22 a second; eyes closed in the sampled frames 9 and 12; her feet centre slides about 70 px left (357 to 288) because the two locked pictures put her in different places; still very slightly moving at its last frames (step 0.2 to 0.3, settled from frame 18). |

Head turn QA that Tom asked for: flb-B's face is more toward the viewer than flb-A's. In the clip the head turns gradually along with the drop (frames 6 to 15), with no snap. That is for Tom's eye.

Measurements flag, Tom's eye decides. No second seed or retry was run on either bridge.

## Not done, on purpose

No Bria matting, no retry, no second seed, no voice (the line `lamby_fort` stays as baked), no wiring, no move spec change. cushionwall and lambypillow were not touched.

## Next, after Tom's QA

Card c-rosekf28 (quote the Bria v3 matte for the two bridges and the stills flb-A, flb-Aopen, flb-B, then stop for his GO), blocked by t-flb-bridges-qa.
