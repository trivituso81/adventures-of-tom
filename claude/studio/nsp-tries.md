# nsp (NeeDoh Stretch Pass): every try that missed (three-fails rule, Tom 2026-12-08)

Records bridges 1 and 3 of `claude/studio/nsp-bridges.json`. Oldest first. All on H3 Max 768P, seed 1, expansion off, $0.0736 each.

## Bridge 1 (the NeeDoh has to come to her hands)

| Try | What was tried | Why it failed (frames) | Plan after it |
|---|---|---|---|
| 1 (t1) | idle to nsp-A, "both hands come out from behind her back holding the ball" | The ball falls into the picture from above her head, she catches it. Hands never go behind her back. | Rewrite the prompt: arms bend behind her waist, ball brought forward from behind her back, "space above her head stays empty". |
| 2 (t2) | same two pictures, new wording | Same miss: ball falls in from above (frames 2 to 8), passes her face, ends held. | Wording is not the lever. The first picture has no ball and the last has one, so the model invents a ball entering. Add a keyframe: nsp-A0 (hands tucked behind waist, no ball), split into idle to A0 and A0 to A. |
| 3 (1a, 1b) | 1a idle to A0 | **Passes**: arms bend, both hands go behind her waist, ends on A0 (one wink in frames 6 to 9). | Keep 1a. |
| 3 (1b) | A0 to nsp-A, "hands come out from behind her waist holding the ball" | Same miss a third time: ball falls in from above (frame 3 at the top edge, frame 6 beside her face), held from frame 9. | Stop. The ball cannot appear in a video from nothing without falling in. Plan now: the game draws the ball appearing (flash, 0.1 s) and bridge 2 starts from nsp-A; no more bridge 1b tries. |

## Bridge 3 (gather, toss up, open empty palms, hands below the chin)

| Try | What was tried | Why it failed | Plan after it |
|---|---|---|---|
| 1 (t1) | B to C, "snap together and push upward, pop the NeeDoh" | Declined by fal's content filter, no video, not billed. | Neutral wording, no snap, pop, chest, NeeDoh. |
| 2 (t2) | neutral wording | Made. Hands lift the ball up in front of her face, hands cover the lower face, eyes closed at the release. Tom: bangle hand covers her near eye. | Prompt only: hands stay below her chin, toss is a short wrist flick. |
| 3 (t3) | "both hands stay below her chin ... tosses straight upward with a flick of both wrists" | Same miss: frames 10 to 13 she lifts the ball to her mouth with both hands (hands over lower face, eyes closed), release is at face height, hands go beside her head (frame 14). Hands are above the chin. | Words did not move it. The path is set by the two end pictures (stretch pose to hands-out pose) and the model passes the hands through the face. Add a keyframe nsp-B1: the release moment, hands at belly height below her chin, round ball a hand's length above them, eyes up. Split into B to B1 and B1 to C. |

## Bridge 3 split (nsp-B1 added, Tom 12-10 19:19)

| Try | What was tried | Result | Plan after it |
|---|---|---|---|
| 4 (3a) | B to nsp-B1 | Passes by frames: hands stay below her chin, toy gathers into a ball at the belly, ball floats up, ends near B1. Eyes closed in frames 6 to 12. | Keep. |
| 4 (3b) | nsp-B1 to C | Partial miss: the ball rises straight up and leaves the picture at about frame 12 and she ends on nsp-C. But in frames 5 to 9 her bangle hand goes to her near cheek and her eyes close. | Waits for Tom's QA. If the cheek hand is not acceptable: one prompt-only retry that names the hands staying open at belly height until they lift outward. |

| 5 (3b try 2) | nsp-B1 to C, "both open hands stay below her chin and well away from her face, mouth and cheeks ... sweep outward to her sides and up to shoulder height, eyes open" | Same miss, worse: in frames 4 to 9 BOTH hands go over her mouth and cheeks, eyes shut (try 1 was one hand). Ball rises straight up and out at about frame 12 and she ends on nsp-C. | Stop (two misses the same way). The prompt names the rule and the model still does it, so the gap between B1 and C is the cause (hands go to the face as a surprise gesture while the ball leaves). Plan: add a middle keyframe nsp-B2 (hands halfway out and open below her chin, no ball, eyes up) and split 3b into B1 to B2 and B2 to C. |
