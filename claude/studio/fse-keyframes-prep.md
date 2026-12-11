# Five-Six-Seven-Eight! keyframes: prep record (fsekf1, 2026-12-11)

Card c-fsekf1, thread anim-grace-1. Move: Five-Six-Seven-Eight! (code fse, id `five_six_seven_eight`, Grace, Stage Performer, Skill 1, 5.0 s, 0 prop files). Brief: `claude/studio/grace-keyframe-brief.md` (section fse). Tom (12-11 10:11) sent four Gemini keyframes in a zip, the performer idle as an attachment, and approved repo access. **fal spend $0.00**: no fal call was made, only `estimate_cost`.

## Source files

The zip held four JPEGs with Gemini names, no fse names, so they were matched by what they show. Tom: check that each row is the picture you meant.

| Prepped file | Source JPEG | Source size | What it shows |
| --- | --- | --- | --- |
| fse-A.png | Gemini_Generated_Image_ucvppaucvppaucvp.jpeg | 1440 x 2560 | both hands held apart at chest height, palms facing each other, a smile with teeth showing |
| fse-B.png | Gemini_Generated_Image_ucvppaucvppaucvp(1).jpeg | 1440 x 2560 | palms clapped together at chest height, closed smile |
| fse-Bopen.png | Gemini_Generated_Image_gv1a0qgv1a0qgv1a.jpeg | 1530 x 2720 | palms clapped, mouth open calling out (mouth-only paste onto fse-B) |
| fse-C.png | Gemini_Generated_Image_ucvppaucvppaucvp(2).jpeg | 1440 x 2560 | standing on one leg, other leg kicked up and forward to chest height, both arms out at shoulder height, mouth open |
| gpf-idle.png | attached studio-grace-performer-idle-grey.jpeg | 1530 x 2720 | the performer idle; already in the folder from jhc. Run through the same steps here and it came out **pixel-identical** (0 differing pixels), so it was not rewritten |

Prep: `python3 -I tools/polish/fse_prep.py --A ... --B ... --Bopen ... --C ... --idle ... --out art/raw/keyframes/grace-stage-performer` (free; a copy of jhc_prep.py with four pictures and the anchor's own transform).

## Alignment (target: feet row 1095, feet x-centre 369.5, figure height 752)

The performer idle is the anchor. Raw, A, B and Bopen measure the same as the raw anchor in every number (feet row 1086, feet x 362.5, height 761 to 762; all within 1 px), so against the anchor the shift is 0. They land on the target by the one transform the anchor itself got in jhc: scale 0.98688 about the feet row, then +7, +9. Then an automatic residual shift (limit +-6 px, else stop) put each on row 1095 and x 369.5. **No frame came near the limit.**

| Frame | Raw: top, feet row, height, feet x | Anchor transform | Residual shift | After: top, row, height, x |
| --- | --- | --- | --- | --- |
| anchor (gpf-idle) | 325, 1086, 762, 362.5 | 0.98688, +7, +9 | none | 344, 1095, 752, 369.5 |
| fse-A | 325, 1086, 762, 362.5 | same | 0, 0 | 344, 1095, 752, 369.5 |
| fse-B | 326, 1086, 761, 362.5 | same | 0, 0 | 345, 1095, 751, 369.5 |
| fse-Bopen | 325, 1086, 762, 362.5 | same | 0, 0 | 345, 1095, 751, 369.5 (before the paste, which touches only the mouth) |
| fse-C (feet row only) | 319, 1088, 770, 363.0 | same scale, +7 | dy -2 only (no x) | 336, 1095, 760, 370.0 |

Two honest notes. (1) The absolute move from the raw files to row 1095 is 9 px down and 7 px right plus a 1.3 percent scale, the same as jhc; it is not a ±6 correction, because the anchor needs it too and the standing bridge endpoint must match. (2) fse-C is 760 px tall, 8 px taller than the standing frames: she leans into the kick and the ponytail rises. Only its feet row was aligned, as the brief says for a one-foot pose.

## Background

Gemini's grey differs by picture: border median 119 (A), 128 (B, Bopen), 129 (C), 121 (anchor). The grey is measured as the border median; every pixel within 14 levels of it that touches the border becomes exactly #808080 (799,000 to 810,000 px per picture), plus flat enclosed pockets of 150 px or more (205 px on A, 215 on C, none on B and Bopen). Every border pixel of all four is exactly 128, 128, 128.

## fse-Bopen: mouth only

Registered on the aligned fse-B over the upper face (x 290 to 430, y 430 to 500, search +-14): best fit dx 0, dy +1, mean difference 3.6 levels. The mouth is a hull of the strong changes (difference above 300) grown by the weaker lip and shading changes within 12 px, inside the box x 290 to 395, y 545 to 612: **x 303 to 367, y 559 to 593, 1,601 px, not touching the box edge**. Alpha is exactly 0 outside the hull (hard outer edge) and ramps over 4 px inside it. **Assertion passed: every pixel outside the hull is byte-identical to fse-B.png (0 changed outside, 1,566 changed inside).** The first tries with a bare difference threshold pulled in the jaw and cheek outline, which shifts 1 to 2 px between the two Gemini generations; that outline stays B's. Seen at 6x: open mouth with teeth and tongue on B's face, no seam; eyes, nose, cheeks, chin and hair are B's.

## piccheck (`--feet 1095`)

| Picture | ghost | bg | feet | Verdict |
| --- | --- | --- | --- | --- |
| fse-A | PASS | PASS | PASS (row 1095) | PASS |
| fse-B | PASS | PASS | PASS (row 1095) | PASS |
| fse-Bopen | PASS | PASS | PASS (row 1095) | PASS |
| fse-C | PASS | PASS | PASS (standing foot, piccheck row 1094) | PASS |

Side by side with the performer idle: `claude/studio/fse-keyframes-sheet.jpg` (red line row 1095, cyan line x 369.5, yellow line row 344).

## Seen by eye, for Tom

* fse-A: both hands apart at chest height, palms facing, fingers up; **a smile with teeth showing**, where the brief says closed. Not redrawn.
* fse-B: palms together at chest height, closed smile. fse-Bopen: the same with the mouth open.
* fse-C: standing on one leg, the other leg kicked straight up and forward to about chest height, toward the viewer's left (the way she faces, ponytail trailing right), both arms out at shoulder height, mouth open. Frame margins: 90 px left (kicked foot), 81 px right (arm tip), 336 px top. Nothing is cropped.
* The leotard, shorts, slippers, gold bangles and ponytail match the performer idle in all four.
