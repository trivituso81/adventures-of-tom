# Open-String Violin Screech keyframes: prep record (ovskf1, 2026-12-11)

Card c-ovskf1, thread anim-grace-1. Move: Open-String Violin Screech (code ovs, Grace, Craft Artist, Skill 2, 5.0 s). Brief: `claude/studio/grace-keyframe-brief.md` (section ovs). Tom (12-11 08:09) sent the five Gemini keyframes in a zip and approved repo access. **fal spend $0.00**: no fal image generation was called (Gemini makes every keyframe and prop; Claude only preps).

## Source files

The zip held five JPEGs named `Gemini_Generated_Image_*.jpeg`, not the ovs names, so they were matched by what they show. Tom: check that each name below is the picture you meant.

| Prepped file | Source JPEG | Source size | What it shows |
| --- | --- | --- | --- |
| ovs-A.png | Gemini_Generated_Image_n7hjc5n7hjc5n7hj.jpeg | 1440 x 2560 | violin on her near shoulder, bow resting across the strings, serious |
| ovs-B.png | Gemini_Generated_Image_n7hjc5n7hjc5n7hj(1).jpeg | 1440 x 2560 | shoulders scrunched, eyes squeezed shut, teeth clenched, bow at full reach |
| ovs-C.png | Gemini_Generated_Image_n7hjc5n7hjc5n7hj(2).jpeg | 1440 x 2560 | standing, violin hanging by the neck at her near side, bow at the other side, brows pinched, closed frown |
| ovs-Copen.png | Gemini_Generated_Image_5t9j0k5t9j0k5t9j.jpeg | 1530 x 2720 | ovs-C with the mouth open |
| ovs-prop-screech.png | Gemini_Generated_Image_5t9j0k5t9j0k5t9j(1).jpeg | 1530 x 2720 | jagged sour-green and purple sound wave |

Prep: `python3 -I tools/polish/ovs_prep.py --A ... --out <dir>` (free). Steps: box-filter resize to 720x1280 (all five are exactly 9:16), border-connected grey within 14 levels of #808080 snapped to exact #808080 (the Gemini backgrounds were 124 to 128.6, so 760,000 to 880,000 px each), then A, B, C shifted only (no resize) against `gca-idle.png`.

## Alignment (anchor gca-idle.png: feet row 1095, feet x-centre 369.5, figure height 757)

| Frame | Feet row before | Feet x before | Needed (dx, dy) | Shift applied | After: row, x | Height | Limit 6 px |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ovs-A | 1100 | 364.0 | +5.5, -5 | +6, -5 | 1095, 370.0 | 759 | inside |
| ovs-B | 1100 | 364.0 | +5.5, -5 | +6, -5 | 1095, 370.0 | 756 | inside |
| ovs-C | 1100 | 364.0 | +5.5, -5 | +6, -5 | 1095, 370.0 | 757 | inside |

All three were off by the same amount, so no frame is out of line with another. The x-centre is 0.5 px to the right of 369.5 after the shift (a whole-pixel shift cannot do better: 5 and 6 are equally far). The bow tip in ovs-C ends 39 px above the slippers, so it does not move the feet measure (checked at 20, 30 and 40 row bands, all 364.0). No frame shows a broken pose: one violin and one bow in each, both hands holding them.

## ovs-Copen: mouth and jaw only

Registered on the aligned ovs-C over the forehead and hair (rows 380 to 470, search +-14 px): best fit dx +6, dy -5 (the same as C's own shift; mean difference 3.9 levels, so the head is not redrawn). Changes inside a box around the mouth and chin (x 285 to 424, y 535 to 639) were thresholded, dilated, and closed into a convex hull: x 306 to 347, y 538 to 594, 1,893 px. Alpha is exactly 0 outside the hull (hard outer edge) and ramps over 4 px inside it. **Assertion passed: every pixel outside the hull is byte-identical to ovs-C.png** (0 changed pixels outside; 1,871 changed inside). Seen by eye at 4x: the closed frown becomes an open mouth with upper teeth and tongue, the chin line drops a little; eyes, brows, hair, neck and the instruments are ovs-C's; no seam.

## ovs-prop-screech

Resize and background snap only (no shift, no paste). Content x 29 to 688, y 528 to 748 (660 x 221 px), margins left 29, right 31, top 528, bottom 531; centre (358.5, 638.0) against the canvas centre (360, 640). The game scales it, so the narrow side margins do not matter.

## piccheck (`tools/polish/piccheck.py --anchor gca-idle.png --feet 1095`)

| Picture | ghost | bg | feet | Verdict |
| --- | --- | --- | --- | --- |
| ovs-A | PASS | PASS | PASS (row 1094 by its off-30 rule) | PASS |
| ovs-B | PASS | PASS | PASS (1094) | PASS |
| ovs-C | PASS | PASS | PASS (1094) | PASS |
| ovs-Copen | PASS | PASS | PASS (1094) | PASS |
| ovs-prop-screech | PASS | PASS | not applicable (a prop has no feet; it reads row 747 and "fails" that one line) | ghost and bg PASS |
| gca-idle (control) | PASS | PASS | PASS (1095) | PASS |

Side by side with the anchor: `claude/studio/ovs-keyframes-sheet.jpg` (red line is feet row 1095, cyan line is x 369.5). Outfit, hair and shoes match gca-idle in every frame.

## Seen by eye, for Tom

* ovs-A and ovs-B: the violin sits on her near shoulder, single bow; in B the bow runs out to the lower left edge with the tip 104 px from the frame edge.
* ovs-C and ovs-Copen: the face is the pouty frown the brief asks for; the violin hangs low at her near side.
* The anchor's face is a closed smile and the screech frames have brows pinched; that is the move's acting, not a mismatch.
