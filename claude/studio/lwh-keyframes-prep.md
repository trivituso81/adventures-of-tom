# Lollipop Whack (lwh): keyframe prep (rosekf4, 2026-12-10)

Card c-rosekf4. Tom's zip held four 1440 x 2560 JPEGs (not PNGs) on a #787878 background, not #808080. Prepped free with `tools/polish/lwh_prep.py` (copy of phc_prep.py, no props, plus a cleanup of JPEG specks: pieces under 300 px that are not the figure). Nothing redrawn, nothing spent.

| File | Size | Background | Feet row | Feet x-centre | Height | Shift applied | piccheck |
| --- | --- | --- | --- | --- | --- | --- | --- |
| anchor | 720x1280 | #808080 | 1097 | 357.0 | 758 | none | n/a |
| lwh-A | 720x1280 PNG | #808080 to every edge | 1097 | 357.0 | 758 | dy -1 | PASS |
| lwh-B | 720x1280 PNG | #808080 to every edge | 1097 | 357.0 | 757 | dy -1 | PASS |
| lwh-C | 720x1280 PNG | #808080 to every edge | 1097 | 401.0 (lunge, shoes span 238 to 564) | 751 (leans) | dy +1 | PASS |
| lwh-Copen | 720x1280 PNG | #808080 to every edge | 1097 | same as C | same as C | dy +1 | PASS |

Shifts are within the 6 px tolerance. C moves only its feet row, because a lunge widens the stance; its height is 751 because it leans.

Mouth composite: lwh-Copen was registered to lwh-C on the upper face (dx 0, dy +1, mean difference 3.0) and only the mouth and jaw were pasted onto lwh-C (mask x 262 to 362, y 579 to 638, hard outer edge, 4 px feather inside). Every pixel outside the mask is byte-identical to lwh-C. The raw Copen also differs from C in the eyes and hair (a separate generation); none of that is pasted.

## Remade A and B (rosekf4a, 2026-12-10 23:28)

Tom remade lwh-A and lwh-B (four attached 1530 x 2720 JPEGs; A and B used, his C and Copen attachments ignored, the rosekf4 C and Copen stay) so the far hand holds the lollipop in all four frames. Prepped with the same script: grey snapped, specks cleared, shift dy -1 each, feet row 1097, x-centre 357.0, shoe span 265 to 449, height 759, piccheck PASS. The first A and B (near-hand lollipop) are replaced. lwh-A's lollipop is paler and smaller than in B and C. Sheet: claude/studio/lwh-keyframes-sheet.jpg.
