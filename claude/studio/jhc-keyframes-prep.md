# Jazz-Hands Cartwheel keyframes: prep record (jhckf1, 2026-12-11)

Card c-jhckf1, thread anim-grace-1. Move: Jazz-Hands Cartwheel (code jhc, Grace, Stage Performer, Basic, 4.0 s). Brief: `claude/studio/grace-keyframe-brief.md` (section jhc). Tom (12-11 09:55) sent three Gemini keyframes in a zip, the performer idle as an attachment, and approved repo access. **fal spend $0.00**: no fal call was made.

## Source files

The zip held three JPEGs with Gemini names, not the names in your message, so they were matched by what they show. Tom: check that each row is the picture you meant.

| Prepped file | Source JPEG | Source size | What it shows |
| --- | --- | --- | --- |
| jhc-B.png | Gemini_Generated_Image_807m8y807m8y807m.jpeg | 1440 x 2560 | upside down on both hands, legs in a wide V, ponytail hanging, side-on |
| jhc-C.png | Gemini_Generated_Image_807m8y807m8y807m(1).jpeg | 1440 x 2560 | standing, jazz hands at shoulder height, closed smile |
| jhc-Copen.png | Gemini_Generated_Image_v7nksnv7nksnv7nk.jpeg | 1530 x 2720 | jhc-C with the mouth open |
| gpf-idle.png | attached studio-grace-performer-idle-grey.jpeg | 1530 x 2720 | the performer idle (leotard, ponytail); first and last frame of the two standing bridges. Named by me: gpf = Grace PerFormer, because gsp is the move Good-Scrunchie Pirouette |

Prep: `python3 -I tools/polish/jhc_prep.py --B ... --C ... --Copen ... --idle ... --out art/raw/keyframes/grace-stage-performer` (free). A copy of ovs_prep.py with three changes.

## What was different from earlier moves

* **The grey is 117 to 121, not 124 to 128.** The old rule (within 14 of #808080) snapped almost nothing, so the grey is now measured as the median of the border and everything within 14 of that, touching the border, becomes exactly #808080 (767,000 to 802,000 px per picture).
* **A pocket of grey between her hair, shoulder and raised hand** does not touch the border. piccheck found it as a ghost blob (1,869 px) on C and Copen. Flat pockets of the same grey of 150 px or more are now snapped too (4,798 px on C, 4,672 on Copen, 194 on B, 192 on the idle). After that all four PASS.
* **The figure is 763 px tall in the source, not 752, so C, Copen and the idle are scaled** by one uniform factor (0.9856, 0.9830, 0.9869; cv2 INTER_AREA, about the feet row) and then shifted. This follows your step 3 (752 px height). The old brief said "shift only, never resize"; a 1.5 percent scale is the only way to hit 752, so I did it and say so here. The three sources were all about 10 px low and 7 px left, so the shift is +7, +9 (C), +7, +8 (Copen) and +7, +9 (idle). Check: after the fit all three read top 344, lowest foot row 1095, height 752, feet x-centre 369.5.

## Alignment (target: feet row 1095, feet x-centre 369.5, figure height 752)

| Frame | Source top, feet row, height, feet x | Scale | Shift | After: top, row, height, x |
| --- | --- | --- | --- | --- |
| jhc-C | 324, 1086, 763, 362.5 | 0.9856 | +7, +9 | 344, 1095, 752, 369.5 |
| jhc-Copen | 323, 1087, 765, 362.5 | 0.9830 | +7, +8 | 344, 1095, 752, 369.5 |
| gpf-idle | 325, 1086, 762, 362.5 | 0.9869 | +7, +9 | 344, 1095, 752, 369.5 |
| jhc-B (hands, not feet) | top 218, lowest row 1096 (the hands, x 434 to 521) | none | 0, -1 | top 217, lowest row 1095, x 113 to 618 |

jhc-B is the upside-down frame: it is shifted vertically only so her hands sit on row 1095, with no scale and no sideways move. Its legs top out at row 217, with 113 px left and 101 px right to the frame edges, so the V stays inside the frame with a margin. Its height (879 px, hands to feet) is not comparable to the 752 standing height.

## jhc-Copen: mouth and jaw only

Registered on the aligned jhc-C over the forehead and hair (x 290 to 430, y 440 to 500, search +-14 px): best fit dx 0, dy -1 (forehead mean difference 2.9 levels). Changes inside a box around the mouth (x 290 to 399, y 550 to 625) were thresholded, dilated and closed into a convex hull: x 298 to 372, y 562 to 621, 3,207 px, not touching the box edge. Alpha is exactly 0 outside the hull and ramps over 4 px inside it. **Assertion passed: every pixel outside the hull is byte-identical to jhc-C.png** (0 changed pixels outside; 3,182 changed inside). Seen at 4x: the closed smile becomes an open mouth with upper teeth and tongue; eyes, brows, nose, cheeks, ponytail and hands are jhc-C's; no seam. My first box (x 290 to 439, y 520 to 639) was too wide: it caught a faint difference along the jaw and the ponytail tie, so I narrowed it to the mouth.

## piccheck (`--anchor art/raw/stage/studio-grace-idle-grey.png --feet 1095`)

| Picture | ghost | bg | feet | Verdict |
| --- | --- | --- | --- | --- |
| jhc-B | PASS | PASS | PASS (hands, row 1095) | PASS |
| jhc-C | PASS | PASS | PASS | PASS |
| jhc-Copen | PASS | PASS | PASS | PASS |
| gpf-idle | PASS | PASS | PASS | PASS |

Every border pixel of all four is exactly 128, 128, 128. Side by side with the everyday-clothes anchor: `claude/studio/jhc-keyframes-sheet.jpg` (red line row 1095, cyan line x 369.5).

## Seen by eye, for Tom

* jhc-B: both hands flat on the floor, arms straight, legs in a wide V, ponytail hanging, eyes open with a grin. Both slippers are clear of the frame edges.
* jhc-C and jhc-Copen: feet apart, legs fairly straight (the brief said knees a little bent; I did not redraw it), jazz hands at shoulder height, palms to the viewer, big smile; Copen's mouth is open.
* The leotard, shorts, slippers, gold bangles and ponytail match gpf-idle in all three.
