# Ultra-Rare Golden Squishy Share keyframes: prep record (2026-12-10)

Card c-gracekf2, thread anim-grace-1. Move: Ultra-Rare Golden Squishy Share (live id `move:colossal_diamond_gold_dumpling`), Grace, Squishy Collector, Capstone, 10.0 s after the engine's 1.5 s banner. Source: Tom's zip `cb9f69cb-gss.zip`. Files: `art/raw/keyframes/grace-squishy-collector/`. Anchor: `art/raw/stage/studio-grace-idle-grey.png` (720x1280, flat #808080, head top 344, feet row 1095, height 752, feet x-centre 369.5). Script: `python3 -I tools/polish/gss_prep.py <zip folder> <out folder>` (a copy of bbu_prep.py; adds gss-C to the aligned set and only logs, not stops, an x gap over 6 px). It reproduces the five PNGs byte for byte (checked). No fal spend.

## What the zip held (differs from the message)

| Asked for | In the zip |
| --- | --- |
| gss-A.png (rc7OUQlt_w1tg-_l.jpg) | `gss-A.jpeg`, JPEG 1530x2720 |
| gss-B.png (sOvFicfCrpHjVXy6.jpg) | `gss-B.jpeg`, JPEG 1530x2720 |
| gss-C.png (z40YwBkXW3.jpg) | `gss-C.jpeg`, JPEG 1530x2720 |
| gss-Aopen.png (attachment_e21d7d_final.jpg) | `gss-Aopen.jpeg`, JPEG 1530x2720 |
| gss-prop-dumpling.png (file_data_dec45a_final_ready.jpg) | `gss-prop-dumpling.png.jpeg`, JPEG 1530x2720 |

The original upload names in your message were not in the zip; the five files were matched by the names gss-A, gss-B, gss-C, gss-Aopen and gss-prop-dumpling. All five were present. Only the prepped PNGs are committed.

## Prep

Resized to 720x1280 PNG (box filter, exact 2.125 scale); the background connected to the border within 14 levels of grey snapped to exactly #808080; each figure aligned to the anchor (limit 6 px).

| File | Head top | Feet row | Height | Feet x-centre | Shift applied |
| --- | --- | --- | --- | --- | --- |
| studio-grace-idle-grey (anchor) | 344 | 1095 | 752 | 369.5 | none |
| gss-A (before) | 343 | 1094 | 752 | 369.5 | dy +1, dx 0 |
| gss-A (after) | 344 | 1095 | 752 | 369.5 | |
| gss-B (before and after) | 343 | 1095 | 753 | 369.5 | none needed |
| gss-C (before) | 344 | 1094 | 751 | 370.0 | dy +1, dx 0 (x is 0.5 px off, rounds to 0) |
| gss-C (after) | 345 | 1095 | 751 | 370.0 | |
| gss-Aopen | composite | 1095 | 752 | 369.5 | registered to gss-A at dx 0, dy +1 (same as A's shift) |

No scale distortion: heights 751 to 753 against the anchor's 752. Largest shift 1 px.

gss-Aopen is a mouth-and-jaw-only composite onto gss-A: convex mask x 278 to 400, y 511 to 608 (9,119 px), hard outer edge, 4 px feathered inside. The other 912,481 pixels are byte-identical to gss-A (asserted by the script, result True, and re-checked from the committed files: every differing pixel, 8,804, lies inside x 278 to 400, y 511 to 608). Of the raw Aopen picture's pixels that differ from A by more than 30 levels, 1,502 all sit in x 281 to 397, y 511 to 602, so the mask holds the whole change. Looked at 3x: eyes, nose and cheeks are gss-A's, the mouth is open with the top teeth showing, no seam.

gss-prop-dumpling was only resized and background-snapped: the round gold dumpling squishy with pleated top, sparkle diamonds and a smiling face, rows 443 to 835, columns 152 to 573, no ghost shapes.

## Checks

`piccheck.py --anchor art/raw/stage/studio-grace-idle-grey.png --feet 1095`: gss-A, gss-Aopen, gss-B, gss-C all PASS (ghost, background, feet). gss-prop-dumpling passes ghost and background and FAILS the feet check by design (no figure, same as the other props). Side-by-side sheet with the feet line and the anchor's centre line: `claude/studio/gss-keyframes-sheet.jpg`.

Seen by eye:

| File | What it shows |
| --- | --- |
| gss-A | Standing, both hands hold the gold dumpling at her chest (bangle hand under it), closed smile, eyes to the viewer |
| gss-Aopen | The same, mouth open, top teeth showing |
| gss-B | The same stance, both thumbs on the dumpling, closed smile |
| gss-C | Head tilted onto the dumpling held at her cheek on her far side, eyes shut, closed smile |
| gss-prop-dumpling | The whole dumpling, round, facing the viewer |

Nothing broken, no drift, nothing cropped. Measurements to know, not problems: A against B differ in 28,764 pixels over 30 levels (6,578 of them below row 800; looked at side by side, the legs and shoes stand the same, the outline differs by only 692 pixels there, and the flower print and shoe lacing are redrawn, a small change the bridge hides); A against C differ in 44,003 (head tilt and arm lift, as drawn). The dumpling in gss-A and gss-B is smaller than the prop picture, as intended (the prop is drawn big by the game).
