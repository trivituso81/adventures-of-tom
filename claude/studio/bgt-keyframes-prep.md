# Bedazzle-Gun Glue Trap keyframes: prep record (bgtkf1, 2026-12-11)

Card c-bgtkf1, thread anim-grace-1. Move: Bedazzle-Gun Glue Trap (code bgt, Grace, Craft Artist, Skill 4, 7.0 s). Brief: `claude/studio/grace-keyframe-brief.md` (section bgt). Tom (12-11 09:14) sent four Gemini keyframes in a zip and approved repo access. **fal spend $0.00**: no fal image generation was called (Gemini makes every keyframe and prop; Claude only preps).

## Source files

The zip held four JPEGs named `Gemini_Generated_Image_*.jpeg`, not the bgt names, so they were matched by what they show. Tom: check that each name below is the picture you meant.

| Prepped file | Source JPEG | Source size | What it shows |
| --- | --- | --- | --- |
| bgt-A.png | Gemini_Generated_Image_deuiuideuiuideui.jpeg | 1440 x 2560 | pink glue gun at chest height in both hands, nozzle down and ahead, serious closed mouth, eyes on the floor ahead |
| bgt-B.png | Gemini_Generated_Image_deuiuideuiuideui(1).jpeg | 1440 x 2560 | leaning further forward, gun lower and nearer, nozzle down, proud closed smile |
| bgt-Bopen.png | Gemini_Generated_Image_deuiuideuiuideui(2).jpeg | 1440 x 2560 | the bgt-B pose with the mouth open |
| bgt-prop-glue.png | Gemini_Generated_Image_z2xvgfz2xvgfz2xv.jpeg | 1530 x 2720 | one long wavy line of clear glue with pink, teal and silver rhinestones |

The zip file names say nothing about order. A is the serious one, B and Bopen are the two with the lower gun and a leaning body (one smiling, one open mouth).

Prep: `python3 -I tools/polish/bgt_prep.py --A ... --B ... --Bopen ... --prop ... --out <dir>` (free; adapted from `ovs_prep.py`). Steps: box-filter resize to 720x1280, border-connected grey within 14 levels of #808080 snapped to exact #808080 (about 772,000 to 888,000 px each), then A and B shifted only (no resize) against `gca-idle.png`.

Anchor: the picture Tom attached, `studio-grace-artist-idle-grey`, is the unprepped 1530 x 2720 version of the repo's `gca-idle.png` (figure height 757 in both; the repo file is the shifted one, feet row 1095, feet x-centre 369.5). The alignment below is measured against `gca-idle.png`.

## Alignment (anchor gca-idle.png: feet row 1095, feet x-centre 369.5, figure height 757)

| Frame | Feet row before | Feet x before | Shift applied | After: row, x | Height | Limit 6 px |
| --- | --- | --- | --- | --- | --- | --- |
| bgt-A | 1100 | 364.0 | +6, -5 | 1095, 370.0 | 756 | inside |
| bgt-B | 1100 | 363.5 | +6, -5 | 1095, 369.5 | 756 | inside |
| bgt-Bopen | the same shift as bgt-B (pasted onto it) | | | 1095, 369.5 | 756 | inside |

Height 756 against the 752 to 757 you gave: inside. A and B both needed the same shift, so no frame is out of line with another.

## bgt-Bopen: mouth only

Registered on the aligned bgt-B over the forehead and hair (rows 380 to 470, search +-14 px): best fit dx +6, dy -5 (the same as B's own shift; mean difference 4.8 levels, so the head is not redrawn). Changes inside a box around the mouth (x 296 to 366, y 544 to 591) were thresholded, dilated and closed into a convex hull: x 296 to 366, y 551 to 591, 2,217 px. Alpha is exactly 0 outside the hull (hard outer edge) and ramps over 4 px inside it. **Assertion passed: every pixel outside the hull is byte-identical to bgt-B.png** (0 changed pixels outside; 2,159 changed inside, bounding box x 296 to 366, y 551 to 591, re-measured on the saved files).

One try was thrown away. The first box copied from the ovs script (x 285 to 424, y 535 to 639) gave a 7,704 px hull that pulled in the cheek dimple marks and a kinked jaw outline from the second generation. A second box that reached y 597 left a small step in the jaw line. The saved box ends at y 591 and x 366, clear of the jaw outline. Seen by eye at 4x: the closed smile becomes an open mouth with upper teeth and tongue; eyes, nose, cheeks, jaw, hair and the gun are bgt-B's; no seam.

## bgt-prop-glue

Resize and background snap only (no shift, no paste). Content x 48 to 671, y 593 to 706 (624 x 114 px), margins left 48, right 48, top 593, bottom 573; centre (359.5, 649.5) against the canvas centre (360, 640). It is a flat line in plan view; the game draws it in the floor's perspective, so it is scaled and skewed in the game, not in the picture.

## piccheck (`tools/polish/piccheck.py --anchor gca-idle.png --feet 1095`)

| Picture | ghost | bg | feet | Verdict |
| --- | --- | --- | --- | --- |
| bgt-A | PASS | PASS | PASS (row 1094 by its off-30 rule) | PASS |
| bgt-B | PASS | PASS | PASS (1094) | PASS |
| bgt-Bopen | PASS | PASS | PASS (1094) | PASS |
| bgt-prop-glue | PASS | PASS | not applicable (a prop has no feet; it reads row 704 and "fails" that one line) | ghost and bg PASS |

All four corners of every picture read exactly (128, 128, 128). Side by side with the anchor: `claude/studio/bgt-keyframes-sheet.jpg` (red line is feet row 1095, cyan line is x 369.5). Outfit, hair and slippers match gca-idle in every frame.

## Seen by eye, for Tom

* bgt-A and bgt-B: one glue gun in both hands, both frames; A holds it at the chest, B swung lower and nearer with the body leaning more.
* The leggings show a faint pixel stair-step at the edge in the source pictures (the same in gca-idle). Not touched.
* A has a serious mouth and B a smile, so bridge 2 changes her face as well as the arc.

## Re-sent zip (2026-12-11 10:32, fce44f27-bgt2.zip)

Tom sent the same four Gemini JPEGs again (names (3), (4), (5) and (1), same sizes). The same prep gave PNGs with 0 differing pixels against the committed bgt-A, bgt-B, bgt-Bopen and bgt-prop-glue, the same alignment (shift +6, -5, height 756), the same mouth-only result (0 changed pixels outside the hull) and the same piccheck verdicts. Nothing was re-committed. fal spend $0.00; the price of the three bridges re-read from fal's estimate: $0.0736 + $0.112 + $0.112 = $0.2976 (exact, list price).
