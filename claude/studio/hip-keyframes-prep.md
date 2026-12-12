# Hip-Hop Isolation Pop keyframes: prep record (hipkf1, 2026-12-11)

Card c-hipkf1, thread anim-grace-1. Move: Hip-Hop Isolation Pop (code hip, id `hip_hop_isolation_pop`, Grace, Stage Performer, Skill 2, 5.0 s, 0 prop files). Brief: `claude/studio/grace-keyframe-brief.md` (section hip). Tom (12-11 10:49) sent four raw Gemini keyframes in `hip.zip`, the performer idle as an attachment, and approved repo access. **fal spend $0.00**: no fal call was made, only `estimate_cost`.

## Source files

The zip held four JPEGs with Gemini names, no hip names, so they were matched by what they show. Tom: check that each row is the picture you meant. Only the prepped PNGs are committed; the raw JPEGs stay out of the repo (as for fse).

| Prepped file | Source JPEG | Source size | What it shows |
| --- | --- | --- | --- |
| hip-A.png | Gemini_Generated_Image_gaz80igaz80igaz8.jpeg | 1440 x 2560 | both elbows bent down beside her sides, forearms angled a little outward, loose fists at hip height, knees slightly bent, mouth open, eyes open |
| hip-B.png | Gemini_Generated_Image_gaz80igaz80igaz8(1).jpeg | 1440 x 2560 | both arms out to the sides at about shoulder height, the far wrist bent so the far hand hangs down, mouth open, eyes open |
| hip-C.png | Gemini_Generated_Image_gaz80igaz80igaz8(2).jpeg | 1440 x 2560 | wide bent-knee stance, far arm pointing straight out at shoulder height, bangle hand on her hip, **mouth closed** (closed smile) |
| hip-Copen.png | Gemini_Generated_Image_mpr06mmpr06mmpr0.jpeg | 1530 x 2720 | the same stomp pose with the mouth open (mouth-only paste onto hip-C) |
| gpf-idle.png | attached studio-grace-performer-idle-grey.jpeg | 1530 x 2720 | the performer idle, already in the folder. Run through the same steps here it came out **pixel-identical** (0 differing pixels), so it was not rewritten |

Prep: `python3 -I tools/polish/hip_prep.py --A ... --B ... --C ... --Copen ... --idle ... --out art/raw/keyframes/grace-stage-performer` (free; a copy of fse_prep.py with the mouth twin on C instead of B). Re-run on the same sources it reproduces all four committed PNGs **byte for byte**. Full numbers: `claude/studio/hip-keyframes-prep.json`.

## Alignment (target: feet row 1095, feet x-centre 369.5, figure height 752)

The performer idle is the anchor. Raw A, B, C and Copen measure like the raw anchor (feet row 1086 to 1087, height 762 to 763), so each gets the anchor's own transform (scale 0.98688 about the feet row, then +7, +9), then an automatic residual shift (limit +-6 px, else stop). **No frame came near the limit.**

| Frame | Raw: top, feet row, height, feet x | After the anchor transform | Residual shift | After: top, row, height, x |
| --- | --- | --- | --- | --- |
| anchor (gpf-idle) | 325, 1086, 762, 362.5 | 344, 1095, 752, 369.5 | none | 344, 1095, 752, 369.5 |
| hip-A | 326, 1087, 762, 362.5 | 345, 1095, 751, 369.5 | 0, 0 | 345, 1095, 751, 369.5 |
| hip-B | 326, 1087, 762, 362.5 | 345, 1096, 752, 369.5 | dx 0, dy -1 | 344, 1095, 752, 369.5 |
| hip-C (feet row only) | 324, 1086, 763, 377.0 | 343, 1095, 753, 383.0 | dy 0 (no x) | 343, 1095, 753, 383.0 |
| hip-Copen (feet row only) | 324, 1086, 763, 377.0 | 343, 1095, 753, 383.5 | dy 0 (no x) | 343, 1095, 753, 383.5 (before the paste, which touches only the mouth) |

Honest notes. (1) The move from the raw files to row 1095 is 9 px down and 7 px right plus a 1.3 percent scale; it is the same transform the anchor itself needs, not a plus or minus 6 correction. (2) hip-C stands in a wide stance, so its feet x-centre (383) is 13.5 px from the standing 369.5; the brief says feet row only for a wide stomp stance, so x was not forced. Its shoes span x 231 to 535 (bottom 40 rows). (3) hip-C is 753 px tall, 1 px over the 752 anchor.

## Background

Gemini's grey differs by picture (border median 128 on A, C and Copen, 120 on B, 121 on the anchor). Every pixel within 14 levels of the measured border grey that touches the border became exactly #808080 (790,000 to 802,000 px per picture), plus flat enclosed pockets of 150 px or more (218 px on A, 202 on B, 2,402 on C, 2,217 on Copen: the triangles between her pointing arm, hip and legs). Independent check on the saved files: all four are 720 x 1280, every border pixel is exactly 128, 128, 128, and there are 0 non-flat pixels more than 12 px away from the figure.

## hip-Copen: mouth only

Registered on the aligned hip-C over the upper face (x 290 to 430, y 430 to 500, search +-14): best fit dx 0, dy 0, mean difference 3.0 levels. The mouth is a hull of the strong changes grown by the weaker lip and shading changes within 12 px, inside the box x 290 to 394, y 545 to 611: **x 302 to 371, y 566 to 602, 1,860 px, not touching the box edge**. Alpha is exactly 0 outside the hull (hard outer edge) and ramps over 4 px inside it. **Assertion passed in the script, and again on the saved PNGs: 1,801 pixels differ between hip-C.png and hip-Copen.png, all of them inside rows 566 to 602 and columns 302 to 371; every pixel outside the hull is byte-identical to hip-C.png.** Seen at 4x (`claude/studio/hip-mouth-zoom.jpg`, C left, Copen right): the closed smile becomes an open mouth with upper teeth and a tongue, no seam; eyes, nose, cheeks, chin, ear and hair are C's.

## piccheck (`--feet 1095`)

| Picture | ghost | bg | feet | Verdict |
| --- | --- | --- | --- | --- |
| hip-A | PASS | PASS | PASS (row 1095) | PASS |
| hip-B | PASS | PASS | PASS (row 1094) | PASS |
| hip-C | PASS | PASS | PASS (row 1095) | PASS |
| hip-Copen | PASS | PASS | PASS (row 1095) | PASS |
| gpf-idle | PASS | PASS | PASS (row 1095) | PASS |

Side by side with the performer idle: `claude/studio/hip-keyframes-sheet.jpg` (red line row 1095, cyan line x 369.5, yellow line row 344; left to right: idle, A, B, C, Copen).

## Seen by eye, for Tom

* hip-A: elbows bent with the forearms angled a little outward and loose fists at hip height; knees bent only slightly; chest pushed forward only a little; head tilted a touch back. It reads as a mild pop, not a hard one. Mouth open (Pop!). Not redrawn.
* hip-B: both arms straight out to the sides at about shoulder height, sloping slightly down; the far wrist bends so the far hand hangs down, as asked. Mouth open (Wave!). Margins 102 px and 93 px.
* hip-C: wide bent-knee stance leaning toward the monster, far arm pointing straight out at shoulder height, bangle hand on her hip, closed smile. hip-Copen: the same with the mouth open (STOMP!).
* The leotard, shorts, slippers, gold bangles, earring and ponytail match the performer idle in all five.
