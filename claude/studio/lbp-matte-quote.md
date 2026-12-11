# lbp Bria matte quote (2026-12-11, card c-rosekf19). NOTHING PAID. Waits on Tom's GO.

Tom (11:57): "Both raw lbp bridges passed visual QA (bridge 1 clean; bridge 2 handoff at f3 accepted as-is). Prepare the exact Bria matte cost quote for both passed bridges plus required stills, post the quote and stop for Tom's GO before spending anything on Bria." No retry, no second seed.

## The quote

Rates read from fal (`get_pricing`, 12-11): `bria/video/background-removal/v3` $0.05 per second of video; `fal-ai/bria/background/remove` $0.018 per picture. fal's estimate tool says "does not support request estimates yet" for both endpoints, so these are list rates times my own lengths, not a fal quote. I do not know whether the video endpoint rounds a clip up to a whole second; the cap below covers that case.

| Item | Length or count | Cost |
|---|---|---|
| B1 stand to A matte, trimmed (below) | 19 frames, 0.792 s | $0.0396 |
| B2 A to B matte, trimmed (below) | 18 frames, 0.750 s | $0.0375 |
| Video mattes | | $0.0771 |
| Stills: lbp-A, lbp-Aopen, lbp-B (Rose) | 3 x $0.018 | $0.0540 |
| Still: lbp-prop-heart | 1 x $0.018 | $0.0180 |
| **Total** | one pass each, 6 requests | **$0.1491** |
| **Cap proposed** | covers rounding each clip up to 1 s ($0.1720) | **$0.18 hard max** |

Without the heart still: $0.1311, cap $0.16. Both clips matted whole instead of trimmed: $0.1637 (B1 $0.0458, B2 $0.0458), $0.0146 more. The trim is free to undo: the whole clips stay on main, and a cut after matting is also free.

Why the stills: lbp-A and lbp-Aopen are the two pictures the game swaps while Rose says "Lamby bop!" (A held 0.5 to 1.8 s, A open for the line 0.6 to 1.4 s), lbp-B is the held bop pose (2.1 to 2.7 s), and the heart is the game-drawn thing (it flies 2.25 to 2.95 s and is never in a keyframe). A and A open come back as the held picture at 3.0 to 3.5 s. No other still is needed: Lamby is never separate from her hand.

## Where each clip stops moving (measured, free)

Mean pixel difference inside the union of the figure's box (0 to 255), frames counted from 0, 768x1344. "To last" is each frame against the clip's last frame; "step" is the change from the previous frame.

| B1 frame | 0 | 5 | 8 | 10 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| To last | 7.5 | 20.0 | 21.4 | 20.2 | 12.2 | 2.7 | 2.5 | 1.7 | 1.1 | 0.7 | 0.5 | 0.0 |
| Step | | 8.8 | 0.8 | 11.7 | 13.2 | 12.1 | 1.0 | 2.1 | 1.2 | 0.7 | 0.5 | 0.5 |

B1 moves until frame 15 (it reaches lbp-A there: to last 2.7), settles over frames 16 to 18 and is still (step 1.2 or less) from frame 18. Decision: keep frames 0 to 18 (19 pictures, 0.792 s). The game plays it in its 0.5 s window at about 1.58x instead of 1.84x, and the last picture is the lbp-A pose the held picture takes over from. The 3 dropped frames are hold. The one-frame near-pause at frames 7 to 8 (step 0.8) stays; it is inside the move.

| B2 frame | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 21 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| To last | 14.1 | 7.6 | 5.2 | 4.9 | 4.8 | 4.5 | 3.7 | 2.7 | 1.7 | 1.4 | 1.1 | 0.7 | 0.0 |
| Step | 14.4 | 13.6 | 6.0 | 2.5 | 2.6 | 2.5 | 2.8 | 2.4 | 1.7 | 0.8 | 1.1 | 0.8 | 0.4 |

B2 moves hard to frame 8, eases over frames 9 to 15 (step 6.0 down to 1.7, the arm settling) and is still (step 1.1 or less) from frame 16. Decision: keep frames 0 to 17 (18 pictures, 0.750 s). The game plays it in its 0.3 s window (1.8 to 2.1 s) at about 2.5x instead of 3.07x, so the screen shows about 18 of the 18 pictures at 60 Hz and the landing frame is kept. Frames 18 to 21 are hold, after the clip has reached lbp-B. Tom accepted the f3 handoff as it is; it is in frames 0 to 17 and is not touched.

## Notes for the bake step (checked, free)

1. Both clips are cut to their kept frames before they are matted; the trimmed files go on main and reach fal by their public link (the same way the keyframes did). The whole clips stay.
2. B1's last frame and B2's first frame have the same outline box, so the join at lbp-A is continuous. Closed eyes (B1 frames 6 to 13, B2 frames 3 to 5) are about 0.18 s and 0.04 s in game time.
3. `data/moves/move-pocket-pretzel-and-pat.json` and `data/move-specs.js` `move:pocket_pretzel_and_pat` are Tom's old Lamby Bop build (clip `rose_pretzel`). The wiring card replaces that body when the new one is baked and played, and purges the old clip, picture and prompts in the same push (purge rule).
4. The line "Lamby bop!" is in `data/lines.js` as `lamby_bop` and is unbaked. No voice is generated or baked until Tom approves the wiring.

## Not done

No matte, no bake, no wiring, no voice, no spend. The ledger is unchanged ($0.14 for `pocket_pretzel_and_pat`).
