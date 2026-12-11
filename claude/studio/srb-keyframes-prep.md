# srb keyframes prep (Grace, Stage Performer Skill 3, Showstopper Ringmaster Belt, 7.0 s)

Zip `ce62c25f-srb.zip`, 2026-12-11 (card c-srbkf1). Free prep only. Script: `tools/polish/srb_prep.py` (same method as fse and jhc, plus a chin cut for the mouth paste). Nothing paid, nothing uploaded or run on fal or Bria.

## Mapping (by eye)

| Keyframe | Gemini file | What it shows |
|---|---|---|
| srb-A | `Gemini_Generated_Image_825msu825msu825m.jpeg` | standing tall, bangle hand holds the pink paddle hairbrush at chest height below her chin, far arm swept out at shoulder height palm up, closed-lip smile |
| srb-Aopen | `Gemini_Generated_Image_srktfhsrktfhsrkt.jpeg` | same pose, mouth open speaking |
| srb-B | `Gemini_Generated_Image_825msu825msu825m(1).jpeg` | leaning back, chest and chin up, brush at chest height, far arm flung out wide, mouth open wide |
| srb-prop-spotlight | `Gemini_Generated_Image_825msu825msu825m(2).jpeg` | painted cone of warm golden light on grey, no person, no lamp |

All four are 1440x2560 (exact 2x to 720x1280), box-filter resized, PNG. Border grey (medians 118 to 129, up to 14 levels off the median) snapped to exact #808080.

## Anchor and alignment

Anchor `studio-grace-performer-idle-grey.jpeg` (1530x2720), read only. Raw after resize: top 325, feet row 1086, height 762, foot x-centre 362.5. The standing anchor in the repo (`gpf-idle.png`) is that picture after one uniform scale 0.9869 about its feet row and a shift of +7 x, +9 y; this run reproduces it with **0 differing pixels** and gives top 344, feet 1095, height 752, foot x-centre 369.5.

Raw A and B sit 9 px higher in the frame than the anchor (feet row 1086 against 1095) and 7 px further left in x (362.5 against 369.5), and A is 761 px tall against 752. That is exactly the anchor's own raw offset, so the same scale and shift (the anchor transform) is applied to every picture of the move first, then the +-6 px auto-shift on top. Read literally, the +-6 px limit alone would have stopped at the raw 9 px; I applied the anchor transform first, as jhc and fse did.

| Frame | Raw (top / feet / h / foot x) | After anchor transform | Residual auto-shift | Final (top / feet / h / foot x) |
|---|---|---|---|---|
| srb-A | 326 / 1086 / 761 / 362.5 | 345 / 1095 / 751 / 369.5 | dx 0, dy 0 | 345 / 1095 / 751 / 369.5 |
| srb-B | 338 / 1086 / 749 / 362.5 | 357 / 1095 / 739 / 369.5 | dx 0, dy 0 | 357 / 1095 / 739 / 369.5 |

Nothing exceeded 6 px (the residual shift is 0 on both) and nothing is broken. srb-B is 13 px shorter than 752 because she leans back (ponytail top 357); its feet row and foot x-centre are exactly the anchor's, so this is the pose, not misalignment. Figure extents: srb-A x 130 to 569, srb-B x 105 to 584, nothing near the 720 px edge.

## srb-Aopen: mouth only

Raw Aopen went through the same anchor transform, was registered on srb-A over the upper face (eyes, brows, nose, rows 430 to 540: dx 0, dy 0, mean abs diff 5.0), and then only the mouth was pasted onto srb-A: convex hull of the changes inside the box x 292-383, y 552-607, clipped 6 px inside srb-A's silhouette, 1,750 px, bbox x 307-371, y 562-599, hard outer edge, 4 px inner feather. Check: **1,732 pixels differ from srb-A, all inside the hull; 919,850 pixels outside it were compared and are byte-identical** (asserted in the script and re-checked on the saved PNGs). Eyes, brows, brush, hands and body are srb-A's.

Call made: the first version took the chin too (hull to row 623) and left a 2 px kink in the chin outline where the open picture's chin sits 2 to 4 px lower than srb-A's. Two tighter variants still kinked. The chin and jaw line now stay srb-A's, so the mouth opens without the chin dropping; at game size that is under 2 px. Zoom: `claude/studio/srb-mouth-zoom.jpg` (closed, composite, open original, hull outline). Side by side with the anchor and a feet line: `claude/studio/srb-keyframes-sheet.jpg`.

## srb-prop-spotlight

Resize and snap only. Border grey 129 (median) within 14 levels snapped to #808080 (554,509 px); all four corners are exactly #808080. Cone content bbox x 86-639, y 108-1126. **Flag:** the soft outer fade of the cone was inside the 14-level band, so the snapped cone has a hard edge with a step of up to 20 levels at the boundary, and the lower left is ragged. If that reads as a halo on the battle, the free fix is to snap only the 1 to 3 level noise and keep the fringe; Tom's call. The same file is reused by the Capstone tte.

## piccheck (`--anchor gpf-idle.png --feet 1095`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| srb-A | PASS | PASS | PASS | 1095 | PASS |
| srb-Aopen | PASS | PASS | PASS | 1095 | PASS |
| srb-B | PASS | PASS | PASS | 1095 | PASS |
| srb-prop-spotlight | PASS | PASS | FAIL | 1072 | FAIL (not applicable) |

The prop's feet FAIL is not a defect: piccheck measures the lowest row of a figure, and the cone has no feet (its lowest glow row is 1072). Ghost and background pass. No stray specks outside the figure in A, Aopen or B.

## Staging flags

srb-A: the brush head is clearly below her chin. srb-B: the top of the brush head sits about level with her chin line and crosses the underside of the far arm; it does not cover the mouth. Not redrawn. A mouth swap needs the brush below the mouth: it is, in all three pictures.

## Bridges and cost

`claude/studio/srb-bridges.json`: B1 standing to A (0.0 to 0.6 s), B2 A to B (2.8 to 3.3 s), B3 B to standing (5.6 to 7.0 s); minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion disabled, first and last frame locked, one pass each. Prompts script-checked: zero left or right words, zero emotion words; the hand is "the bangle hand", the other arm "the far arm".

| Bridge | Clip | Window | Played at | fal estimate (exact) |
|---|---|---|---|---|
| B1 | 0.92 s | 0.6 s | 1.5x | $0.0736 |
| B2 | 0.92 s | 0.5 s | 1.8x | $0.0736 |
| B3 | 1.4 s | 1.4 s | 1.0x | $0.1120 |
| Total | | | | **$0.2592** |

Worst case if billed on delivered length (up to 0.7 s over): $0.4272. Alternative with B3 at the 0.92 s minimum (played at 0.66x): $0.2208. Call made: B3 at 1.4 s so it plays at normal speed.

Risks: B1 must invent the brush coming out from behind her back (the standing picture has empty hands); B2's lean must not lift the brush into her mouth; B3 must hide the brush behind her back and stand her back up to 752 px.

Spent: $0.00. Waiting on Tom's GO.
