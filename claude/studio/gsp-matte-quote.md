# gsp Bria matte quote (Grace, Good-Scrunchie Pirouette, 2026-12-11, card c-gspkf3). NOTHING PAID. Waits on Tom's GO.

Tom (12:24): "All good on t-gspbridge-qa ... Proceed with c-gspkf3 now: quote Bria background matting for gsp1, gsp2, and gsp3, list exact per-clip and total cost, and stop for GO before spending." Bridges passed on pass 1, no retry, no second seed. Frames below are numbered as on the sheets (1 to 22 and 1 to 39, frame 1 is the first picture); the measurements were made on the same pictures counted from 0.

## The quote

Rates read from fal (`get_pricing`, 12-11): `bria/video/background-removal/v3` $0.05 per second of video; `fal-ai/bria/background/remove` $0.018 per picture. fal's estimate tool does not cover the video endpoint ("does not support request estimates yet"), so the video lines are the list rate times my own lengths (frames at 24 fps), not a fal quote. I do not know whether the endpoint rounds a clip up to a whole second; the cap covers that case. Settings as in earlier moves: Transparent, webm_vp9, no audio, no crop.

| Item | Frames kept | Length | Cost |
|---|---|---|---|
| gsp1 matte, trimmed (frames 1 to 14 of 22) | 14 | 0.583 s | $0.0292 |
| gsp2 matte, trimmed (frames 1 to 33 of 39) | 33 | 1.375 s | $0.0688 |
| gsp3 matte, trimmed (frames 1 to 35 of 39) | 35 | 1.458 s | $0.0729 |
| **Video mattes, three clips** | 82 | 3.417 s | **$0.1708** |
| Stills gsp-A, gsp-Aopen, gsp-B, gsp-Bopen | 4 x $0.018 | | $0.0720 |
| **Total, one pass each, 7 requests** | | | **$0.2428** |
| **Cap proposed** | covers rounding each clip up to whole seconds (1 s + 2 s + 2 s = $0.25) plus the stills | | **$0.33 hard max** |

Clips only, no stills: $0.1708, cap $0.25. The same three clips matted whole (no trim) would be $0.2083 ($0.0458, $0.0813, $0.0813), so the trims save $0.0375.

Why the stills: gsp-A and gsp-Aopen are the two pictures the game swaps while she says "My good scrunchie." (0.7 s for 1.1 s, ending closed), gsp-B and gsp-Bopen the two it swaps for "Never fails." (3.4 s for 0.9 s, ending closed). No prop stills: there is no prop picture for this move (the game draws the golden Poise shimmer and her turn icon).

## Where each clip stops moving (measured, free)

Mean pixel difference inside the figure's box (0 to 255), counted from frame 0. "Step" is the change from the previous frame (a step near 0.6 every fourth frame is a repeated picture in the 24 fps file, not a stop). "To last" is each frame against the clip's last frame.

| gsp1 frame (from 0) | 1 | 5 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 17 | 21 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Step | 6.3 | 3.4 | 7.6 | 6.5 | 0.9 | 0.9 | 0.4 | 0.5 | 0.3 | 0.8 | 0.2 |
| To last | 8.0 | 13.4 | 6.5 | 1.8 | 1.4 | 0.9 | 0.8 | 0.8 | 0.7 | 0.7 | 0.0 |

gsp1 moves from frame 1 to 9, is within 1.4 of its last picture from frame 10 and still from there (step 0.9 or less). Decision: keep frames 0 to 13 (14 pictures, 0.583 s). The game plays it in its 0.6 s window (0.0 to 0.6 s) at about 1.0x instead of 1.53x, with four settle pictures before the held gsp-A takes over (their difference to gsp-A is 12.8 either way, the same as the last picture's). The 8 dropped pictures are hold.

| gsp2 frame (from 0) | 1 | 3 | 10 | 14 | 18 | 22 | 26 | 29 | 30 | 31 | 32 | 34 | 38 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Step | 9.0 | 10.6 | 15.2 | 10.9 | 11.3 | 10.5 | 13.0 | 5.6 | 6.8 | 0.3 | 0.7 | 1.1 | 0.2 |
| To last | 12.0 | 14.8 | 13.4 | 16.3 | 17.4 | 14.9 | 10.8 | 7.0 | 1.5 | 1.4 | 1.2 | 0.6 | 0.0 |

gsp2 moves from frame 1 to 30 (the turn is about frames 9 to 30, the wind-up frames 1 to 8) and is still from frame 31 (step 0.7 or less, 1.4 from the last picture). Decision: keep frames 0 to 32 (33 pictures, 1.375 s) and drop the held finish (frames 33 to 38, 6 pictures). There is no dead wind-up: the arms start dropping at frame 1 (step 9.0) and every frame to 8 is real motion (arms down, small plie), so cutting it would cut the start of the move. In the 1.0 s window that is 1.375x, a little over the 1.0x to 1.2x you asked for; 1.2x would need about 4 pictures taken out of the wind-up. The matte covers the whole 33, and trimming the wind-up or choosing the speed is free at the bake (a speed is `parts[].speed`, never a new video), so that call can be made from the matted frames.

| gsp3 frame (from 0) | 16 | 18 | 20 | 21 | 22 | 23 | 24 | 26 | 30 | 33 | 34 | 35 | 38 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Step | 0.4 | 6.3 | 7.5 | 0.5 | 6.6 | 0.3 | 0.6 | 1.2 | 0.6 | 0.4 | 0.8 | 0.4 | 0.2 |
| To last | 11.3 | 9.5 | 6.2 | 6.3 | 2.6 | 2.5 | 2.5 | 1.4 | 1.2 | 0.8 | 0.5 | 0.3 | 0.0 |
| Figure vs gpf-idle (figure pixels only) | 34.7 | 29.5 | 19.7 | 20.0 | 15.5 | 15.3 | 15.4 | 14.0 | 13.6 | 12.6 | 12.5 | 12.5 | 12.5 |

Your question: does ending gsp3 around frame 22 to 23 and holding the standing idle remove the slow blink without a pop? Measured and looked at: **no, keep the blink's frames and cut only the tail.** In sheet numbering the arms are down and the feet apart by about frame 21 (zero-based 20), but her head is still tilted up toward the right with the gsp-B smile on frame 22 (zero-based 21) and her eyes close on frame 23 (zero-based 22). The head comes back to level and the face to the standing expression during the blink (frames 23 to 34, eyes open again at frame 35), so a cut at 22 would end on a tilted-up, smiling head, and a cut at 23 would end with closed eyes. Either one then jumps to the level, open-eyed standing idle: the figure's difference to gpf-idle is 20.0 at frame 22 against 12.5 for the settled last frames (that 12.5 is the video's grey and softness, so the real gap is about 7.5), and the last frame is the only one with the head and eyes of the standing pose. Decision: keep frames 0 to 34 (35 pictures, 1.458 s) and drop the held tail (frames 36 to 39, 4 pictures, step 0.2 to 0.4). That plays in the 1.4 s window at 1.04x. If you would rather lose the blink, the free way is a hold at the bake, not a cut; that needs your eye on the matted frames, so I did not decide it.

## Notes for the bake step (checked, free)

1. Each clip is cut to its kept frames before it is matted (frame-accurate, no re-timing); the trimmed files reach fal by upload, as the keyframes did, and are kept in `art/raw/clips/` as `gsp-bridge1-stand-A-t1-trim.mp4`, `gsp-bridge2-A-B-t1-trim.mp4` and `gsp-bridge3-B-stand-t1-trim.mp4`.
2. Joins: gsp1 ends within 12.8 of gsp-A and gsp2 starts at gsp-A (first picture within 12.4 to 13.4 of its keyframe, the grey-level offset); gsp2 ends at gsp-B and gsp3 starts at gsp-B; gsp3 ends at gpf-idle. These are the same locked pictures on both sides of every join.
3. Closed eyes, in game time at the speeds above: gsp1 pictures 5 to 9 (about 0.2 s), gsp2 about pictures 7 to 28 of the turn (about 0.6 s at 1.375x in the 1.0 s window; kept as you said, a smile with closed eyes that opens on landing), gsp3 pictures 23 to 34 (about 0.5 s).
4. The move's id in the ledger is `good_scrunchie_pirouette`; the spend so far is $0.2656 ($0.26 in the ledger), and the matte quote would bring the move to $0.5084 (about $0.51), well under the $2 alert. The wiring card names its own move file for this move.
5. The lines "My good scrunchie." and "Never fails." are not baked or generated; no voice is made until you approve the wiring.

## Not done

No matte, no trim, no bake, no wiring, no voice, no spend. The ledger is unchanged ($0.26 for `good_scrunchie_pirouette`).
