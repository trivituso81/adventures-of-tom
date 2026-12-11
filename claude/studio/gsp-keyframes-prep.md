# gsp keyframes prep: STOPPED at the alignment limit (Grace, Stage Performer Skill 4, Good-Scrunchie Pirouette, 7.0 s)

Zip `520ef495-gsp.zip`, 2026-12-11 (card c-gspkf1). **Stopped by Tom's rule: a pose frame more than 6 px off the anchor means stop and report the exact offsets, no redraw.** Nothing was committed to art/raw/keyframes/, nothing was run on fal, spend $0.00. Draft fits were made in a temporary folder only.

## Mapping (by eye; the zip had Gemini names, 1440x2560 each, exact 2x to 720x1280)

| Keyframe | Gemini file | What it shows |
|---|---|---|
| gsp-A | `Gemini_Generated_Image_iljwegiljwegiljw.jpeg` | standing, raised hand holds the lavender scrunchie in a fist at chest height, bangle hand at her side, serious look at the scrunchie, mouth closed |
| gsp-Aopen | `Gemini_Generated_Image_v29bl7v29bl7v29b.jpeg` | same pose, mouth open speaking |
| gsp-B | `Gemini_Generated_Image_iljwegiljwegiljw(1).jpeg` | ballet finish, feet together, tall, both arms open at shoulder height, scrunchie hanging from the far hand, warm closed smile |
| gsp-Bopen | `Gemini_Generated_Image_v29bl7v29bl7v29b(1).jpeg` | same finish, mouth open |

## Anchor and the transform

Anchor `studio-grace-performer-idle-grey.jpeg` (1530x2720), raw after resize: top 325, feet row 1086, height 762, feet x-centre 362.5. The repo's `gpf-idle.png` is that picture after one uniform scale 0.9869 about its feet row and a shift of +7 x, +9 y (top 344, feet 1095, height 752, x 369.5). Every raw frame below sits where the raw anchor sits, so that same transform was applied first (as in jhc, fse, hip and srb), then the residual shift was measured.

| Frame | Raw: top / feet row / height / feet x | After the anchor transform: top / feet row / height / feet x | Residual needed (dx, dy) | Within 6 px |
|---|---|---|---|---|
| gsp-A | 326 / 1086 / 761 / 362.5 | 345 / 1095 / 751 / 369.5 | 0, 0 | yes |
| gsp-Aopen | 326 / 1086 / 761 / 362.5 | 345 / 1095 / 751 / 369.5 | 0, 0 | yes |
| gsp-B | 326 / 1086 / 761 / 336.0 | 345 / 1095 / 751 / 343.5 | **+26.0, 0** | **no** |
| gsp-Bopen | 326 / 1087 / 762 / 336.0 | 345 / 1096 / 751 / 343.5 | **+26.0, -1** | **no** |

Against the raw anchor, B is 26.5 px left in feet x-centre; A is 0. Without the anchor transform the raw offsets to the stated targets are 9 px down and 7 px right for A and B alike, plus a 1.2 percent scale (761 against 752).

## Why B reads 26 px off (the diagnosis)

The feet x-centre is the middle of the lowest 40 rows. In A the two shoes are apart (x 283 to 357 and 404 to 456, centre 369.5). In B they are together (x 288 to 399, centre 343.5), under the body. The body itself has not moved:

| Measure (after the anchor transform) | gsp-A | gsp-B | gsp-Bopen |
|---|---|---|---|
| shorts, centre x | 353.5 | 351.5 | 351.5 |
| eyes and brows, centre x | 391.5 | 390.5 | 391.0 |
| slippers, centre x | 369.5 | 343.5 | 343.5 |
| feet row | 1095 | 1095 | 1096 |

So B's head and hips are within 2 px of A's, and only the feet pair is at a different x because the stance narrows. Forcing the feet centre to 369.5 (a +26 px shift) would put her head 26 px right of A's. Same situation as hip-C and fse-C in earlier moves, where x was not forced. Not redrawn, not shifted.

Draft piccheck on the four temporary fits (`--anchor gpf-idle.png --feet 1095`): A PASS, Aopen PASS, B PASS, Bopen PASS (feet row 1096). Mouth composites were NOT run. Comparison sheet: `claude/studio/gsp-keyframes-sheet.jpg` (anchor, gsp-A, gsp-B as drawn, gsp-B shifted +26 px; magenta line row 1095, cyan line x 369.5).

## What happens on Tom's answer (card t-gspb-x)

Recommended: keep gsp-B as drawn (no x shift, feet row aligned). Then: copy `tools/polish/srb_prep.py` to `gsp_prep.py` (anchor transform, residual shift, mouth-only composite for both Aopen and Bopen with the same asserts), commit the four PNGs to `art/raw/keyframes/grace-stage-performer/`, then write `gsp-bridges.json` and quote the three bridges (B1 standing to A 0.0 to 0.6 s, B2 A to B 1.9 to 2.9 s, B3 B to standing 5.6 to 7.0 s) with no spend.

Spent: $0.00.
