# Masterpiece Portrait Makeover keyframes: prep record (mpmkf1, 2026-12-11)

Card c-mpmkf1, thread anim-grace-1. Move: Masterpiece Portrait Makeover (code mpm, Grace, Craft Artist, Capstone, 10.0 s). Brief: `claude/studio/grace-keyframe-brief.md` (section mpm). Tom (12-11 09:38) sent seven Gemini images in a zip and approved repo access. **fal spend $0.00**: no fal image generation was called (Gemini makes every keyframe and prop; Claude only preps).

## Source files

The zip held seven JPEGs named `Gemini_Generated_Image_*.jpeg`, all 1440 x 2560, not the mpm names, so they were matched by what they show. Tom: check that each name below is the picture you meant.

| Prepped file | Source JPEG | What it shows |
| --- | --- | --- |
| mpm-A.png | Gemini_Generated_Image_54qvly54qvly54qv.jpeg | far hand holds a fat paintbrush up at chest height, near bangle hand on hip, brows slightly knit, eyes open, mouth closed |
| mpm-Aopen.png | Gemini_Generated_Image_54qvly54qvly54qv(1).jpeg | the mpm-A pose with the mouth open, speaking |
| mpm-B.png | Gemini_Generated_Image_54qvly54qvly54qv(2).jpeg | leaning slightly forward, far arm reached forward at chest height holding the brush, bangle hand on hip, concentrating smile, mouth closed |
| mpm-C.png | Gemini_Generated_Image_54qvly54qvly54qv(3).jpeg | both arms flung wide at shoulder height, palms up, brush still in the far hand, big open-mouth smile at the viewer |
| mpm-prop-easel.png | Gemini_Generated_Image_i3zymzi3zymzi3zy.jpeg | wooden kids' easel, blank white canvas, three-quarter view |
| mpm-prop-portrait.png | Gemini_Generated_Image_i3zymzi3zymzi3zy(1).jpeg | finished canvas: smiling blue-teal blob monster, long eyelashes, rosy cheeks, pink bow, glitter |
| mpm-prop-glitterblast.png | Gemini_Generated_Image_i3zymzi3zymzi3zy(2).jpeg | swirling burst of pink, gold and silver glitter |

The two A pictures are told apart by the mouth (closed is A, open is Aopen); the file names carry no order.

Prep: `python3 -I tools/polish/mpm_prep.py --A ... --Aopen ... --B ... --C ... --easel ... --portrait ... --glitter ... --out <dir>` (free; adapted from `ovs_prep.py`). Steps: box-filter resize to 720x1280 PNG, border-connected grey within 14 levels of #808080 snapped to exact #808080 (about 672,000 to 776,000 px each), then A, B and C shifted only (no resize). A second run reproduced all seven files byte for byte.

## Alignment (anchor gca-idle.png: feet row 1095, feet x-centre 369.5, figure height 757)

| Frame | Feet row before | Feet x before | Shift applied | After: row, x | Height | Limit 6 px |
| --- | --- | --- | --- | --- | --- | --- |
| mpm-A | 1100 | 363.5 | +6, -5 | 1095, 369.5 | 756 | inside |
| mpm-B | 1100 | 364.0 | +6, -5 | 1095, 370.0 | 757 | inside |
| mpm-C | 1100 | 364.0 | +6, -5 | 1095, 370.0 | 757 | inside |
| mpm-Aopen | the mouth is pasted onto mpm-A, so it has A's shift | | | 1095, 369.5 | 756 | inside |

B and C needed 5.5 px across, so the whole-pixel shift leaves them 0.5 px right of 369.5. No frame is more than 6 px off, so nothing was stopped. The anchor is the same one the earlier Craft Artist moves use.

## mpm-Aopen: mouth only

Registered on the aligned mpm-A over the eyes and nose (rows 440 to 535, search +-14 px, no mouth in view): best fit dx +6, dy -3 (mean difference 7.8 levels; Aopen is a separate Gemini generation, so brows and eyes differ slightly and are not used). Changes inside a box around the mouth (x 296 to 366, y 535 to 592) were thresholded, dilated and closed into a convex hull: x 296 to 348, y 541 to 592, 1,933 px. Alpha is exactly 0 outside the hull (hard outer edge) and ramps over 4 px inside it. **Assertion passed: every pixel outside the hull is byte-identical to mpm-A.png** (0 changed pixels outside; 1,884 changed inside, bounding box x 296 to 348, y 541 to 592, re-measured on the saved files). Seen at 5x: the closed straight mouth becomes an open mouth with upper teeth and a tongue; the jaw outline, cheeks, nose, eyes, hair and brush are mpm-A's; no seam.

## Props

Resize and background snap only (no shift, no paste).

| Prop | Content box (720x1280 canvas) | Margins l / r / t / b |
| --- | --- | --- |
| mpm-prop-easel | x 172 to 546, y 266 to 1102 (375 x 837) | 172 / 173 / 266 / 177 |
| mpm-prop-portrait | x 151 to 568, y 318 to 961 (418 x 644) | 151 / 151 / 318 / 318 |
| mpm-prop-glitterblast | x 31 to 689, y 314 to 972 (659 x 659) | 31 / 30 / 314 / 307 |

The glitter burst's faint outer flecks come close to the left and right edges; the game scales it down on the monster, so nothing is cropped in the picture.

## piccheck (`tools/polish/piccheck.py --anchor gca-idle.png --feet 1095`)

| Picture | ghost | bg | feet | Verdict |
| --- | --- | --- | --- | --- |
| mpm-A | PASS | PASS | PASS (row 1094 by its off-30 rule) | PASS |
| mpm-Aopen | PASS | PASS | PASS (1094) | PASS |
| mpm-B | PASS | PASS | PASS (1094) | PASS |
| mpm-C | PASS | PASS | PASS (1094) | PASS |
| mpm-prop-easel | PASS | PASS | not applicable (a prop has no feet; it reads row 1101 and "fails" that one line) | ghost and bg PASS |
| mpm-prop-portrait | PASS | PASS | not applicable (reads row 960) | ghost and bg PASS |
| mpm-prop-glitterblast | PASS | PASS | not applicable (reads row 965) | ghost and bg PASS |

All four corners of every picture read exactly (128, 128, 128). Side by side with the anchor: `claude/studio/mpm-keyframes-sheet.jpg` (red line is feet row 1095, cyan line is x 369.5). Outfit, hair and slippers match gca-idle in every frame.

## Seen by eye, for Tom

* The hands do what the work order says: A holds the brush up at chest height, B reaches it forward with the body leaning, C throws both arms wide with the brush still gripped. The bangle hand is on the hip in A and B.
* mpm-C's mouth is open and there is no closed-mouth C. It is held 5.5 to 8.6 s in the plan, so the mouth stays open about 2 s after "Ta-da!". Flagged in `mpm-bridges.json`; a closed-mouth C would be one more Gemini picture.
* The slippers are white fuzzy ones in every frame, the same as gca-idle (the brief's older outfit lock says cream sneakers; the anchor wins).

## mpm-mid2 (mpmkf3, 12-11, Gemini middle picture for bridge 2)

Saved as `art/raw/keyframes/grace-craft-artist/mpm-mid2.png` from the Gemini picture Tom attached (1530x2720). Box resize to 720x1280, border grey within 14 snapped to #808080, shifted by dx +6, dy -5 (limit 6, so inside; before: figure top 342, feet 1100, height 759, feet x-centre 364.0; after: top 337, feet 1095, x-centre 370.0). Script `tools/polish/mpm_mid_prep.py`. piccheck: ghost PASS, bg PASS, feet PASS (row 1094 by its off-30 rule), corners exact (128, 128, 128). Seen by eye: near bangle hand on the hip, far hand holds the brush half way out at mid-chest below the chin, eyes open, closed-lip smile.
