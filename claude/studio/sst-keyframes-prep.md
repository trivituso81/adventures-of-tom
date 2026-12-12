# Safety-Scissor Trim keyframes: Part 1 record (2026-12-11)

Card c-sstkf1, thread anim-grace-1. Move: Safety-Scissor Trim (code sst, Grace, Craft Artist, Skill 1, 5.0 s). Brief: Tom's chat message of 12-11 01:38 and `claude/studio/grace-keyframe-brief.md`.

| File | How it was made | fal |
|---|---|---|
| sst-A | fal-ai/nano-banana-pro/edit, 1K, 9:16, one image, from gca-idle.png | $0.15 |
| sst-C | the same, one image, from gca-idle.png | $0.15 |
| sst-B | the same, one image, from sst-A (first) and gca-idle.png (texture); then only the scissors and the gripping fingers (box x 89 to 233, y 548 to 713) are pasted onto sst-A, so every other pixel is sst-A's | $0.15 |

Total $0.45 on `safety_scissor_trim` in `claude/studio/fal-spend.json`. One generation per frame, no retries.

Prep: `python3 -I tools/polish/sst_prep.py <dir with A_raw.png B_raw.png C_raw.png> <out>`. The 768x1376 outputs are scaled to 720x1280 (height 1280, grey padded at the sides), border grey snapped to #808080, then shifted only: all three are 758 px tall, feet row 1095, feet x-centre 369.5. `piccheck` against gca-idle: PASS on ghost, bg and feet for all three.

Seen by eye: A has the scissors held out with the blades open, angled up and out rather than flat forward; the brows are knit and the mouth is closed. B's own generation softened the face to a small smile, so only its hand and scissors were pasted (face as A). B's blades are closed with a hairline gap at the tips. C holds the closed scissors beside the cheek, blades up, nothing over the mouth, closed-lip smile.

## Part 2 (sstkf2, 2026-12-11): sst-C redone, sst-Copen, sst-prop-snip

Tom (01:49): sst-A and sst-B pass; sst-C fails (blades open in a V, an extra dark dot under the earring). Authorized up to $0.45, one generation per frame.

| File | How | fal |
|---|---|---|
| sst-C (redo) | nano-banana-pro/edit, 1K, 9:16, from gca-idle.png, blades pressed shut, clean earlobe | $0.15 |
| sst-Copen | the same endpoint, from the new sst-C (first) and gca-idle.png (texture); only the mouth and jaw (x 271 to 409, y 538 to 629, 7,742 px outline, 2 px feather) are pasted onto sst-C, so every other pixel is sst-C's | $0.15 |
| sst-prop-snip | the same endpoint, texture reference only, no figure | $0.15 |

Moves total $0.90 on `safety_scissor_trim`. Prep: `python3 -I tools/polish/sst_part2.py <dir> <out>`. piccheck PASS on sst-C and sst-Copen (the prop has no feet; its ghost and background checks pass).

Seen by eye: new sst-C has the blades pressed together into one narrow silver shape with only a seam line (zoomed at 6x), one small stud and a clean lobe, closed-lip smile. sst-Copen opens the mouth with the upper teeth and tongue showing, eyes, brows, scissors and body are sst-C's. The prop is a white zigzag with a pink edge, five peaks, 71 px grey margins left and right and 407 px top and bottom, centred at (359.5, 639.5); its left and right ends are cut flat rather than ending in points, and the glow reads brighter than Grace's painted texture. Not retried (the $0.45 is spent).
