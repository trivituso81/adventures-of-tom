# Nerds Toss keyframes: prep record (2026-12-11)

Card c-rosekf5, thread anim-rose-1. Move: Nerds Toss (`the_floor_is_lava`, code nts), Rose, Candy Crusher, Skill 2, 5.0 s. Source: Tom's zip `1d43253e-nts.zip`. No fal spend. Script: `python3 -I tools/polish/nts_prep.py <folder> <out folder>` (made from icf_prep.py). Only the prepped PNGs are kept, in `art/raw/keyframes/rose-candy-crusher/`; the JPEGs are not.

## What was in the zip

Four JPEGs with Gemini file names, none named nts-A, nts-B or nts-Bopen. The order says three keyframes, so one is a spare. Matched by eye to the work order's description:

| Zip file | Shows | Used as |
|---|---|---|
| Gemini_Generated_Image_l9ghn4l9ghn4l9gh.jpeg (1440x2560) | Standing, open pastel pink-and-purple polka-dot candy box held at the waist by the ear-side hand, nose-side hand dipping fingers into the box, closed smile | nts-A |
| Gemini_Generated_Image_l9ghn4l9ghn4l9gh(1).jpeg (1530x2720) | Lunge: nose-side arm out at shoulder height, hand open and empty, box tucked at her waist in the ear-side hand, open smile | nts-B |
| Gemini_Generated_Image_xdocj5xdocj5xdoc.jpeg (1530x2720) | Same pose as nts-B, mouth wide open | nts-Bopen (mouth only) |
| Gemini_Generated_Image_tflboetflboetflb.jpeg (1440x2560) | A second standing take: same pose, box a little higher | not used (spare) |

Why l9gh and not tflb for nts-A (a call, one line): the two A pictures measure the same, but l9gh is from the same Gemini generation as nts-B and is exactly the anchor's size (758 px, shoes 265 to 449), so nothing is rescaled. The spare is not committed; say so if tflb was the intended one and it is swapped (free, about a minute).

## Prep

Resized to 720x1280 PNG (box filter); border-connected background within 14 levels of grey snapped to exactly #808080 (all four corners (128,128,128)). Enclosed gaps of 300 px or more snapped by the same rule (A 3,773 px). The raw Gemini backgrounds carry a dotted speckle 15 levels off grey that the 14-level rule misses (A 316 px, B 170 px, Bopen 2,042 px); it is snapped by the rosekf1b method (nothing inside the silhouette changes).

| File | Head top row | Feet row (before, after) | Height | Feet x-centre | Shoe span | Shift applied |
|---|---|---|---|---|---|---|
| studio-rose-candy-idle-grey (anchor) | 340 | 1097 | 758 | 357.0 | 265 to 449 | none |
| nts-A | 341 | 1098, 1097 | 758 | 357.0 | 265 to 449 | dy -1, dx 0 |
| nts-B | 344 | 1094, 1096 | 751 | 419.5 | 264 to 575 | dy +2, dx 0: feet row only, as ordered |

nts-A: standing, so feet row and feet x-centre were both aligned; the x-centre was already 357.0. nts-B is a lunge (shoe span 264 to 575 against the anchor's 265 to 449), so feet row only. Its soles are soft: the faint tail ends at row 1094, piccheck's row (more than 30 levels off grey) at 1093. B is aligned so piccheck's row is 1095, the same reading the anchor gives (+2, inside the 6 px limit). No picture needed more than 2 px.

## nts-Bopen

Mouth-and-jaw-only composite onto nts-B. Registered to nts-B on the upper face at dx 0, dy +2 (mean difference 2.6 levels; higher than Ice Cream Fling's 0.9 because the two pictures were drawn separately, but the shift is the same 2 px as B's). Mask: lower face only (x 236 to 358, y 561 to 638, 7,367 px), hard outer edge, 4 px feathered inside. The other 914,233 pixels are byte-identical to nts-B (asserted by the script, and re-checked: the saved nts-B and nts-Bopen differ only inside x 236 to 358, y 561 to 638, 6,215 px). 8,019 px outside the mask differed a little in the raw pictures (hair, brows, eyes); none of it is pasted.

## Free checks

`python3 -I tools/polish/piccheck.py <pic> --anchor art/raw/stage/studio-rose-candy-idle-grey.png --feet 1097`: nts-A (feet row 1097), nts-B and nts-Bopen (1095) PASS on ghost, background and feet. No ghost blobs.

## Seen by eye (`nts-keyframes-sheet.jpg`: anchor and the three keyframes, feet line in red)

A: standing, chin level, the box open at her waist with candy visible, the nose-side fingers dipping into the top, one prop, closed smile. B: leaning into a stride, the nose-side arm out at shoulder height with the hand open and empty, the box tucked at her waist in the ear-side hand, the same box and the same hand as in A. Bopen: the same with a wide open mouth. No broken pose, no drift, no second prop, outfit and hair tie intact.

Notes, none blocking:

1. nts-B's mouth is a small open smile with teeth showing, not a shut mouth. The mouth swap still reads (small open smile to wide open), but it is a smaller swap than a closed-to-open one.
2. nts-B is a stride with the arm out, not a deep lunge: knees only slightly bent. The bridge prompt asks for a bent front knee; the last frame is locked to this picture, so the video model decides how far the knee bends on the way.
3. nts-A is standing, with no open-mouth twin. The line "Have some Nerds!" starts as the box comes out, so it is spoken over A with a closed smile unless Tom wants an nts-Aopen (a free mouth-only picture edit he would supply).
4. The box is a polka-dot pink and purple one; the live build's Nerds are drawn by the game as three coloured pieces, so the box need not match any other file.
