# fil Bria matte quote (2026-12-11, card c-rosekf15). NOTHING PAID. Waits on Tom's GO.

Tom (11:26): "Approved on t-fil-bridges-qa: Bridges OK as they are. Quote the Bria matte for both fil bridges (c-rosekf15) with no retries, and STOP for my GO before making any paid Bria request." Both raw bridges passed, no retry, no second seed.

## The quote

Rates read from fal (`get_pricing`, 12-11): `bria/video/background-removal/v3` $0.05 per second of video; `fal-ai/bria/background/remove` $0.018 per picture. fal's estimate tool does not cover the video endpoint ("does not support request estimates yet"), so these are list rates times my own lengths, not a fal quote. I do not know whether the video endpoint rounds a clip up to a whole second; the cap below covers that case.

| Item | Length or count | Cost |
|---|---|---|
| B1 stand to A matte, trimmed (below) | 19 frames, 0.792 s | $0.0396 |
| B2 A to B matte, whole clip | 22 frames, 0.917 s | $0.0458 |
| Video mattes | | $0.0854 |
| Stills: fil-A, fil-Aopen, fil-B (Rose) | 3 x $0.018 | $0.0540 |
| Stills: fil-prop-cushion, fil-prop-lava, fil-prop-lavasplash | 3 x $0.018 | $0.0540 |
| **Total** | one pass each, 8 requests | **$0.1934** |
| **Cap proposed** | covers rounding each clip up to 1 s ($0.2080) | **$0.21 hard max** |

Without the three prop stills: $0.1394, cap $0.16. B1 matted whole instead of trimmed would be $0.0062 more.

Why the stills: fil-A and fil-Aopen are the two pictures the game swaps while Rose says her line (0.5 s for 2.0 s, ending closed), fil-B is her held hop pose (3.0 to 5.2 s), and the cushion, lava puddle and lava splash are the game-drawn things (they come on separate pictures and are never in a keyframe). No other still is needed: Lamby is never separate from her hand.

## Where each clip stops moving (measured, free)

Mean pixel difference inside the figure's box (0 to 255), frames counted from 0. "To last" is each frame against the clip's last frame; "step" is the change from the previous frame.

| B1 frame | 0 | 5 | 10 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| To last | 10.4 | 16.6 | 18.3 | 8.6 | 4.6 | 3.9 | 2.7 | 1.4 | 0.9 | 0.5 | 0.0 |
| Step | | | | 7.5 | 2.2 | 2.8 | 2.2 | 1.0 | 0.6 | 0.5 | |

B1 moves until frame 14, settles over frames 15 to 17 and is still (step 1.0 or less) from frame 18. Decision: keep frames 0 to 18 (19 pictures, 0.792 s). The game plays it in its 0.5 s window (0.0 to 0.5 s), about 1.58x instead of 1.83x, and the last picture is the fil-A pose the held picture takes over from. The 3 dropped frames are hold, not action. Played backward (6.4 to 7.0 s) it now starts moving at once.

| B2 frame | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 |
|---|---|---|---|---|---|---|---|---|
| Step | 3.0 | 18.1 | 13.4 | 21.0 | 17.4 | 13.9 | 9.8 | |
| To last | 23.2 | 23.3 | 23.3 | 22.5 | 20.1 | 15.5 | 9.8 | 0.0 |

B2 never holds: it is in the air to about frame 15, lands at frame 19 (feet back on the floor row) and is still settling at its last picture (step 9.8). Decision: matte the whole clip, no trim, because there is no hold to cut. The game plays it in its 0.4 s window (2.6 to 3.0 s) at about 2.29x and then freezes on fil-B; the arrival is not eased, so the settle into fil-B may show as a snap. That is a thing for Tom's eye at the watch, not a retry.

## Notes for the bake step (checked, free)

1. B1 is cut to its first 19 frames before it is matted; the trimmed file goes on main and reaches fal by its public link (the same way the keyframes did).
2. B1's last frame and B2's first frame have the same outline box, so the join at fil-A is continuous. The closed eyes (B1 frames 3 to 8, B2 frames 5 to 9) are about 0.14 s and 0.09 s in game time.
3. The existing `data/moves/move-the-floor-is-lava.json` has the id `move:the_floor_is_lava`, which is Nerds Toss's id in the ledger, not this move's (`lamby_floor_is_lava`). The wiring card must not edit it and must name its own file for this move.
4. The line "The floor is LAVA! Get on a cushion!" is in `data/lines.js` as `floor_is_lava` and is unbaked. No voice is generated or baked until Tom approves the wiring.

## Not done

No matte, no bake, no wiring, no voice, no spend. The ledger is unchanged ($0.14 for `lamby_floor_is_lava`).
