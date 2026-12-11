# Chocolate Sharesies keyframes: prep record (2026-12-10)

Card c-rosekf1, thread anim-rose-1. Move: Chocolate Sharesies (`giddyup_tata_launch`, code chs), Rose, Candy Crusher, Skill 4, 7.0 s. Source: Tom's zip `ac6ea8df-chs.zip`. No fal spend. Script: `python3 -I tools/polish/chs_prep.py <folder> <out folder>` (made from phc_prep.py). Only the prepped PNGs are kept, in `art/raw/keyframes/rose-candy-crusher/`; the JPEGs are not.

## What was in the zip

Five JPEGs with Gemini file names, none named chs-A, chs-Aopen or chs-B (the work order's names in brackets did not match). Matched by eye to the work order's description:

| Zip file | Shows | Used as |
|---|---|---|
| Gemini_Generated_Image_2b0xaf2b0xaf2b0x.jpeg (1440x2560) | Standing, red wrapper, far hand out, mouth closed | chs-A |
| Gemini_Generated_Image_adgdr4adgdr4adgd.jpeg (1530x2720) | Same pose, mouth open | chs-Aopen (mouth only) |
| Gemini_Generated_Image_2b0xaf2b0xaf2b0x(1).jpeg (1440x2560) | Lunge, far arm forward, near hand on hip, red wrapper | chs-B |
| Gemini_Generated_Image_2m0xal2m0xal2m0x.jpeg and its (1) twin | The same two poses with a pink-and-lavender striped wrapper | Not used (the work order says red wrapper). Not kept. |

## Prep

Resized to 720x1280 PNG (box filter); border-connected background within 14 levels of grey snapped to exactly #808080 (all four corners (128,128,128) in all three files). Enclosed background gaps of 300 px or more (between arm and body in A, between the legs in B) snapped by the same rule, as in gbp: 3,781 px in A, 1,195 px in B.

| File | Head top row | Feet row | Height | Feet x-centre | Shoe span | Shift applied |
|---|---|---|---|---|---|---|
| studio-rose-candy-idle-grey (anchor) | 340 | 1097 | 758 | 357.0 | 265 to 449 | none |
| chs-A | 340 | 1097 | 758 | 357.0 | 265 to 449 | dy -1 (was 1098), dx 0 |
| chs-B (lunge) | 340 | 1097 | 758 | 418.5 | 263 to 574 | dy -2 (was 1099), dx 0: feet row only, as ordered |

## chs-Aopen

Mouth-and-jaw-only composite onto chs-A. Registered to chs-A on the upper face at dx 0, dy -1 (mean difference 2.55 levels). Mask: lower face only (x 240 to 370, y 565 to 635), mask bbox x 242 to 348, y 561 to 630 (4,502 px), hard outer edge, 4 px feathered inside. The other 917,098 pixels are byte-identical to chs-A (asserted by the script). The open picture is a separate generation, so 5,958 px outside the mask differ a little (hair, brows, eyes); none of that is pasted.

## Free checks

`python3 -I tools/polish/piccheck.py <pic> --anchor art/raw/stage/studio-rose-candy-idle-grey.png --feet 1097`: chs-A, chs-B and chs-Aopen PASS on ghost, bg and feet (chs-B measures 1096, inside tolerance).

## Seen by eye (`chs-keyframes-sheet.jpg`, feet line in red)

A: standing, chin level, far hand holds out a half-unwrapped red-wrapped chocolate bar with one bite gone at chest height in front of her, sweet closed-lip smile, near hand loose. Aopen: the same with a small open mouth. B: leaning into a wide lunge, far arm straight forward at shoulder height holding the bar, near hand on her hip, a sly determined look. No broken pose, no drift. Held the same way in every frame: one prop, far hand.
