# bst bridges, run 1 (2026-12-11, card c-rosekf12)

Backup-Lamby Snuggle Tuck (Rose, Skill 2, 5.0 s). Three bridges, one pass each, `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, 0.92 s, first and last pictures locked, prompts word for word from `bst-bridges.json`. Settings and inputs were not changed from the quote.

## Spend

| Item | Amount |
|---|---|
| 3 bridges x $0.0736 (list price, fal estimate) | $0.2208 |
| Ledger rows (`claude/studio/fal-spend.json`) | 3 x $0.07, move total $0.21 (spend.py rounds to two places) |
| Cap Tom set | $0.40 hard max, one pass each |
| Retries, Bria, voice | none |

fal's own billing was not read back; the figure is the list price.

## What was delivered

All three: 768x1344, 22 frames, 24 fps (0.917 s), grey background. Feet row 1159 to 1163 (a 4 px range) and foot x within 5 px in every frame, so no walking or sliding. Ends versus the locked pictures, mean absolute pixel difference after scaling to 720x1280: first 4.9 to 5.4, last 4.9 to 5.2 (all three alike, so it is the 768 versus 720 width, not a pose miss).

Sheets: `bst-bridge1-t1-strip.jpg`, `bst-bridge2-t1-strip.jpg`, `bst-bridge3-t1-strip.jpg` (frames 0, 3, 6 ... 21), `bst-bridge2-t1-release-zoom.jpg` (frames 8 to 15).

## What the frames show (described first, then the verdict)

| Bridge | Frames | Verdict |
|---|---|---|
| B1 stand to A | Hands go behind her back (frame 3, a white tail at her hip). The lamb appears low at the near hip (frames 9 to 12) and rises to chest height, face toward the viewer (frame 15). Held still frames 15 to 21 in the bst-A pose. Head dips about 38 px and returns. Eyes closed about frames 5 to 12, open again by 15. Nothing falls, no glow or burst. | Works. Flag: closed eyes for about 8 frames (0.3 s). |
| B2 A to B | Lamb at chest (0 to 7), lifted beside her cheek with her eyes closed (8 to 9), leaves her hands between frames 10 and 11, rises above her head (12), reaches the top edge at frame 14 and is out of the picture by frame 18. Hands end open, palms up and empty, ending on the bst-B pose. | Works. Flag: the lamb goes up past her cheek and tilts a little, not straight up out of both palms. Release is about frame 10.5 of 21, which is about 2.3 s in move time (planned 2.4 s). The lamb is in the clip until it leaves, so the engine's erase and its own flight must cover frames 0 to 17. |
| B3 B to stand | Hands open at chest, palms up (0 to 3), arms come down and clasp at her waist, one blink frame at frame 6, then a slow settle, ends on the standing anchor with hands clasped. | Works. Flag: one blink frame. CORRECTION (12-11 11:20, after measuring): the pose keeps creeping until about frame 14; only frames 15 to 21 are a true hold (7 frames, 0.29 s). My first note said the hold began at frame 9, which was wrong. See bst-matte-quote.md for the trim. |

Measurements flag, Tom's eye decides. No second seed or retry was run on any of them.

## Not done, on purpose

No Bria matting, no retry, no second seed, no voice, no wiring, no move spec. The line "You can borrow Backup Lamby!" is still a draft and is not in `data/lines.js`.

## Next, after Tom's QA

Card c-rosekf13 (Bria v3 matte of the passed bridges and the stills, bake, wire, record), blocked by t-bst-bridges-qa.
