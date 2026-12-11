# gsp keyframes prep (Grace, Stage Performer Skill 4, Good-Scrunchie Pirouette, 7.0 s)

Zip `520ef495-gsp.zip`, 2026-12-11 (card c-gspkf1). Free prep only. Script: `tools/polish/gsp_prep.py` (same method as srb, fse and jhc, with a mouth-only paste for both pairs). Nothing paid, nothing uploaded or run on fal or Bria.

History: the first pass stopped at the 6 px alignment rule because gsp-B's feet x-centre read 26 px off (card t-gspb-x). Tom chose option 1 on 12-11 11:35: keep gsp-B's x as Gemini drew it, align the feet row to 1095 only, as in fse-C and hip-C. This record is the finished prep.

## Mapping (by eye; the zip had Gemini names, 1440x2560 each, exact 2x to 720x1280)

| Keyframe | Gemini file | What it shows |
|---|---|---|
| gsp-A | `Gemini_Generated_Image_iljwegiljwegiljw.jpeg` | standing, far hand holds the lavender scrunchie in a fist at chest height, bangle hand at her side, serious look at the scrunchie, mouth closed |
| gsp-Aopen | `Gemini_Generated_Image_v29bl7v29bl7v29b.jpeg` | same pose, mouth open speaking |
| gsp-B | `Gemini_Generated_Image_iljwegiljwegiljw(1).jpeg` | ballet finish, feet together, tall, chin up, both arms open at shoulder height, scrunchie in the far hand, warm closed smile |
| gsp-Bopen | `Gemini_Generated_Image_v29bl7v29bl7v29b(1).jpeg` | same finish, mouth open |

Border grey (median about 118 to 129, not 128) snapped to exact #808080 by the median-of-border rule used by earlier moves (the "within 14 levels of #808080" wording would have snapped almost nothing). All four corners are exactly (128,128,128).

## Anchor and alignment

Anchor `studio-grace-performer-idle-grey.jpeg` (1530x2720), read only. Raw after resize: top 325, feet row 1086, height 762, feet x-centre 362.5. The repo's `gpf-idle.png` is that picture after one uniform scale 0.9869 about its feet row and a shift of +7 x, +9 y; the script reproduces it with 0 differing pixels. Every frame got that same transform first, then the residual shift (at most 6 px).

| Frame | Raw (top / feet / h / foot x) | After anchor transform | Residual applied | Final (top / feet / h / foot x) |
|---|---|---|---|---|
| gsp-A | 326 / 1086 / 761 / 362.5 | 345 / 1095 / 751 / 369.5 | dx 0, dy 0 | 345 / 1095 / 751 / 369.5 |
| gsp-B | 326 / 1086 / 761 / 336.0 | 345 / 1095 / 751 / 343.5 | dx 0 (left as drawn, would need +26), dy 0 | 345 / 1095 / 751 / 343.5 |
| gsp-Aopen, gsp-Bopen | same as A and B | same | none: the open pictures only donate a mouth | feet row 1095 (the closed picture's) |

Nothing exceeded 6 px on the feet row. B's feet x-centre is 26 px left of the anchor's because her feet are together and the standing anchor's are apart; her head and shorts sit within 1 to 2 px of gsp-A (shorts 351.5 against 353.5, eyes 390.5 against 391.5). Height is 751 against 752 (1 px, anchor scale rounding). Figure extents: gsp-A x 147 to 568, gsp-B x 97 to 629 (margins 97 and 90 px); nothing is cropped.

## Mouth only: Aopen onto A, Bopen onto B

Each open picture got the anchor transform, was registered on its closed picture over the upper face (rows 430 to 540: dx 0, dy 0 for both; mean abs diff 3.76 and 3.87), and only the mouth and jaw region was pasted: convex hull of the changes inside the box x 292-383, y 552-607 (chin limit row 608), clipped 6 px inside the closed picture's silhouette, alpha 0 outside the hull (hard outer edge) and a 4 px inner feather.

| Pair | Hull (x, y) | Hull px | Pixels changed | Changed outside hull | Checked outside | Differing px, saved open vs closed |
|---|---|---|---|---|---|---|
| gsp-Aopen on gsp-A | 306-357, 564-597 | 1,222 | 1,194 | 0 | 920,378 identical | 1,194 (bbox 306,564 to 357,597) |
| gsp-Bopen on gsp-B | 305-359, 562-596 | 1,346 | 1,325 | 0 | 920,254 identical | 1,325 (bbox 305,562 to 359,596) |

Looked at on the zooms (`claude/studio/gsp-mouth-zoom-A.jpg`, `gsp-mouth-zoom-B.jpg`; columns: closed, composite, open as registered, hull outline): both hulls sit inside the box and touch no edge, the cheek and jaw outline are the closed picture's with no kink, and the pasted mouth reads as the open picture's mouth (A: open oval with teeth, B: wide open grin with teeth). Eyes, brows, nose, scrunchie, hands, ponytail and body are byte-identical to the closed picture.

## piccheck (`--anchor gpf-idle.png --feet 1095`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| gsp-A | PASS | PASS | PASS | 1095 | PASS |
| gsp-Aopen | PASS | PASS | PASS | 1095 | PASS |
| gsp-B | PASS | PASS | PASS | 1095 | PASS |
| gsp-Bopen | PASS | PASS | PASS | 1095 | PASS |

No stray specks outside the figure in any of the four. Sheet: `claude/studio/gsp-keyframes-sheet.jpg` (anchor, A, Aopen, B, Bopen; magenta line row 1095, cyan line x 369.5).

## Bridges and cost

`claude/studio/gsp-bridges.json`: minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion disabled, first and last frame locked, one pass each. Prompts script-checked: zero "left" or "right" words, zero emotion words; hands named far hand and bangle hand.

| Bridge | First to last | Window | Request | Played at | fal estimate (exact) |
|---|---|---|---|---|---|
| gsp1 | gpf-idle to gsp-A | 0.0 to 0.6 s | 0.92 s | 1.5x | $0.0736 |
| gsp2 | gsp-A to gsp-B | 1.9 to 2.9 s | 1.0 s | 1.0x | $0.08 |
| gsp3 | gsp-B to gpf-idle | 5.6 to 7.0 s | 1.4 s | 1.0x | $0.112 |
| Total | | | | | $0.2656 (worst case $0.4336 if billed on delivered length) |

Biggest risk is gsp2: one full 360 degree turn in 1.0 s with the scrunchie kept in the far hand and the feet moving 26 px sideways as they come together. A partial turn, two turns or a lost scrunchie is a stop with no second seed on my own.

Spent: $0.00. Waits on Tom's Go (t-gspbridge-go).
