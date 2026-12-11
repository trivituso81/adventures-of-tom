# bst Bria matte quote (2026-12-11, card c-rosekf13). NOTHING PAID. Waits on Tom's GO.

Tom (11:08): the three raw bridges passed his QA, zero retries. Quote the matte, pause for GO. At bake: erase Backup Lamby cleanly at the B2 release so the game-drawn `rose-backuplamby.png` takes over, and trim B3's trailing static frames so the 0.5 s return stays crisp.

## The quote

Rates read from fal (`get_pricing`): `bria/video/background-removal/v3` $0.05 per second of delivered video; `fal-ai/bria/background/remove` $0.018 per picture. fal's own estimate tool does not cover either endpoint, so these are list rates times my own lengths, not a fal quote. The ledger rounds each row to two places.

| Item | Length or count | Cost |
|---|---|---|
| B1 stand to A matte, whole clip | 22 frames, 0.917 s | $0.0458 |
| B2 A to B matte, whole clip | 22 frames, 0.917 s | $0.0458 |
| B3 B to stand matte, trimmed (below) | 15 frames, 0.625 s | $0.0313 |
| Video mattes | | $0.1229 |
| Stills: bst-A, bst-Aopen, bst-B | 3 x $0.018 | $0.0540 |
| Stills: bst-prop-blanket, bst-prop-backuplambysit | 2 x $0.018 | $0.0360 |
| **Total** | one pass each, 8 requests | **$0.2129** |
| **Cap proposed** | | **$0.22 hard max** |

Without the two prop stills: $0.1769. B3 matted whole instead of trimmed would be $0.0125 more.

## B3 trim (measured, free)

Mean pixel difference inside the figure's box, each frame against the last frame (0 to 255), frames counted from 0:

| Frame | 0 | 4 | 8 | 10 | 12 | 13 | 14 | 15 | 17 | 19 | 21 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Diff to last | 16.5 | 13.0 | 10.8 | 7.8 | 4.8 | 2.6 | 1.8 | 1.6 | 1.5 | 0.8 | 0.0 |

Frame to frame motion stays above 2.9 until frame 13 and is 1.5 or less from frame 14. So the move ends at about frame 14 and frames 15 to 21 are a hold.

Decision: keep frames 0 to 14 (15 pictures, 0.625 s). The game plays it in its 0.5 s window (3.4 to 3.9 s), about 1.25x, and the last picture is the standing pose the idle takes over from. The 7 dropped frames are only overrun past the pose, not the action.

## B2 release and the lamb erase (checked on frames, free)

Frames counted from 0. The lamb is pressed against her cheek in frames 8 to 9 (it covers part of her cheek, so it cannot be erased before release: nothing is painted behind it). It touches her raised hand at frame 10 and is fully clear of her hands at frame 11. Release is at about 10.5, which is 2.29 s in move time (the plan said 2.4 s).

Decision: video lamb plays unchanged frames 0 to 10; the erase starts at frame 11, and the game-drawn lamb starts at the frame-11 lamb's position and size (about 190 px tall against her 815 px, 23 percent of her height).

Two risks, for the bake step and for Tom's eye (`bst-lamb-handoff-compare.jpg`):

1. The existing erase rule `--erase white` will not find this lamb. It keys on pixels brighter than 222 in every channel; this lamb is shaded cream (middle brightness 188, only 1.4 percent of its pixels over 222). A new colour rule is needed, checked on every frame 11 to 17, and at frame 11 the lamb's right edge sits next to her bow and hair.
2. The lamb in the video is a standing, three-quarter lamb with dangling legs. `rose-backuplamby.png` is a front-facing sitting lamb with a magenta background. The swap at frame 11 will pop in pose. The bake step should start the game lamb small and tilted to match the video lamb and turn it as it flies; if that still pops, that is a change for Tom to decide, not a retry.

## Not done

No matte, no bake, no erase run, no voice, no spend. The ledger is unchanged ($0.21 for this move).
