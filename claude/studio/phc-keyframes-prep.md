# Piping-Hot Cocoa Splash keyframes: prep record (2026-12-10)

Card c-rosekf2, thread anim-rose-1. Move: Piping-Hot Cocoa Splash (`piping_hot_cocoa_splash`, code phc), Rose, Candy Crusher, Skill 3, 7.0 s. Source: Tom's zip `9c61cc61-phc.zip` (JPEG, 1530x2720, props named `*.png.jpeg`). Script: `python3 -I tools/polish/phc_prep.py <zip folder> <out folder>` (a copy of gbp_prep.py). No fal spend.

## The standing picture

Tom attached it in this chat as `studio-rose-candy-idle-grey.jpeg` (1530x2720, background about #7a7a7a). It was not on main before. Normalised to 720x1280 PNG, border grey snapped to #808080, 1,880 enclosed background px snapped, shifted dy -1 so the feet are on row 1097. Measured: top 340, feet 1097, height 758, feet x-centre 357.0, shoes x 265 to 449. Tom's numbers say height 764 and x 356.5; this picture is 758 tall (the same as gbp-A, her head sits lower than in the hoodie idle). Feet row matches, x is 0.5 px off. Saved as `art/raw/stage/studio-rose-candy-idle-grey.png`. This also clears the blocker of card t-gbp-go (gbp bridges 1 and 4).

## Alignment (anchor: feet row 1097, x-centre 357.0)

| File | Feet row before | Feet x before | Shift | Result |
|---|---|---|---|---|
| phc-A | 1098 | 357.5 | dy -1 | feet 1097, x 357.5 |
| phc-B | 1098 | 357.5 | dy -1 | feet 1097, x 357.5 |
| phc-C | 1098 | 360.0 | dx -3, dy -1 | feet 1097, x 357.0 |

All inside plus or minus 6 px. Heights 758 to 759. piccheck PASS (ghost, bg, feet) on A, B, C, Copen and the anchor. Backgrounds were already flat except phc-B and phc-A enclosed gaps (3,773 and 2,695 px) snapped by the same 14-level rule.

## phc-Copen

Registered to phc-C on the upper face (dx -3, dy -1, mean difference 0.78 levels). Only the mouth and jaw are pasted: mask bbox x 247 to 354, y 561 to 633 (4,782 px), hard outer edge, 4 px inner feather. The other 916,818 pixels are byte-identical to phc-C (asserted). 123 px differ outside the mask between the raw Copen and C and were not pasted.

## Props

| File | Result |
|---|---|
| phc-prop-steam | OK. Content x 153 to 547, y 92 to 928, centred, isolated, no clipping. |
| phc-prop-splash | OK. Content x 51 to 669, y 343 to 953. One stray JPEG pixel at the bottom-left corner (18 levels off grey) set to #808080. |
| phc-prop-wave | **FAILS, not committed.** The picture is a rectangular slab: content touches x 0 and x 719 and ends in a straight edge along y 830 across the full width. Cut off at left, right and bottom, so it is not standalone. Needs a new picture with margin on all sides (see card t-phc-wave). |

## Seen by eye (`phc-keyframes-sheet.jpg`, feet line in red)

Anchor: hands clasped in front of her waist, no mug. A: both hands hold the pink mug at chest height, marshmallows heaped, wide closed-mouth smile. B: mug at her lips, eyes closed. C: arms straight out with the mug, brows up, lips pressed. Copen: C with a round open mouth. No broken pose, no drift. One note: in phc-C the mug stays level with its marshmallows in place rather than visibly tipped; the game draws the slosh.
