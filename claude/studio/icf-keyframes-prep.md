# Ice Cream Fling keyframes: prep record (2026-12-10)

Card c-rosekf1, thread anim-rose-1. Move: Ice Cream Fling (`double_lamby_return_cart_blitz`, code icf), Rose, Candy Crusher, Capstone, 10.0 s after the 1.5 s banner. Source: Tom's zip `306095a6-icf.zip`. No fal spend. Script: `python3 -I tools/polish/icf_prep.py <folder> <out folder>` (made from chs_prep.py). Only the prepped PNGs are kept, in `art/raw/keyframes/rose-candy-crusher/`; the JPEGs are not.

## What was in the zip

Three JPEGs with Gemini file names, none named icf-A, icf-B or icf-Bopen. Matched by eye to the work order's description:

| Zip file | Shows | Used as |
|---|---|---|
| Gemini_Generated_Image_yktjxsyktjxsyktj.jpeg (1440x2560) | Standing, nose-side hand holds a three-scoop cone with a cherry upright at chest height, ear-side hand loose, open smile | icf-A |
| Gemini_Generated_Image_e7sddfe7sddfe7sd(1).jpeg (1530x2720) | Follow-through: nose-side arm out at shoulder height, palm open and up, ear-side hand on hip, closed smile, no cone | icf-B |
| Gemini_Generated_Image_1kbas81kbas81kba.jpeg (1530x2720) | Same pose as icf-B, mouth wide open | icf-Bopen (mouth only) |

## Prep

Resized to 720x1280 PNG (box filter); border-connected background within 14 levels of grey snapped to exactly #808080 (all four corners (128,128,128)). Enclosed gaps of 300 px or more snapped by the same rule (A 3786 px, B 922 px). The raw Gemini backgrounds carry a dotted speckle 15 levels off grey that the 14-level rule misses (icf-B 1,005 px, icf-A 38 px, icf-Bopen 15,789 px); it is snapped by the rosekf1b method (every pixel off grey outside the figure's silhouette, the strong-colour core grown 6 px, holes filled; nothing inside the silhouette changes). This is now a step of `icf_prep.py`.

| File | Head top row | Feet row (before, after) | Height | Feet x-centre | Shoe span | Shift applied |
|---|---|---|---|---|---|---|
| studio-rose-candy-idle-grey (anchor) | 340 | 1097 | 758 | 357.0 | 265 to 449 | none |
| icf-A | 341 | 1098, 1097 | 757 | 357.0 | 265 to 449 | dy -1, dx 0 |
| icf-B | 343 | 1096, 1098 | 756 | 383.5 | 265 to 502 | dy +2, dx 0: feet row only, as ordered |

Why B is +2 and not +1: its soles are soft. The row where the faint tail ends reads 1096, but piccheck's row (more than 30 levels off grey) reads 1093 before the shift, which would be 1094 after a +1 shift, 3 px from 1097 and a FAIL. B is aligned so that piccheck's row equals the anchor's own (1095): +2, inside the 6 px limit and within 1 px of the anchor by either reading. A was checked by registering its shoes and head against the anchor's pixels: both say -1.

## icf-Bopen

Mouth-and-jaw-only composite onto icf-B. Registered to icf-B on the upper face at dx 0, dy +2 (mean difference 0.883 levels). Mask: lower face only (x 244 to 357, y 561 to 636, 6,138 px), hard outer edge, 4 px feathered inside. The other 915,462 pixels are byte-identical to icf-B (asserted by the script, and re-checked: the two pictures differ only inside x 244 to 357, y 561 to 636). The open picture is a separate generation, so 1,279 px outside the mask differ a little (hair, brows, eyes); none of that is pasted.

## Free checks

`python3 -I tools/polish/piccheck.py <pic> --anchor art/raw/stage/studio-rose-candy-idle-grey.png --feet 1097`: icf-A (feet row 1097), icf-B and icf-Bopen (1095) PASS on ghost, background and feet.

## Seen by eye (`icf-keyframes-sheet.jpg`, anchor and the three keyframes, feet line in red; mouth crop of B and Bopen)

A: standing, chin level, nose-side hand holds the cone upright at chest height, three scoops with sprinkles and a cherry, bright open smile, ear-side hand loose. B: standing tall with weight on the far foot, nose-side arm out at shoulder height with an open palm up, ear-side hand on the hip, closed grin, no cone. Bopen: the same with a wide open shouting mouth. No broken pose, no drift, one prop held the same way (nose-side hand). Two notes, not blocking: A's cone has three scoops and a cherry while the live move's held tower is five scoops (the game tints the held scoops per frame, `data/clips/rose-ic-tint.js`, re-derived at wiring); B is a standing follow-through, not a deep lunge, so its shoe span (265 to 502) differs from the anchor's.
