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
