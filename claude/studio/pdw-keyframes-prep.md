# Proofing-Drawer Warmth keyframes: prep record (2026-12-10)

Card c-polishloop7 (Star Baker), thread anim-tom-3. Source: Tom's zip `749dea57-pdw.zip` (pdw-A, pdw-B, pdw_Bopen, four prop pictures; JPEG 1530x2720; no sb-idle in the zip). The Star Baker standing endpoint is the `sb-idle.png` already on main. Files: `art/raw/keyframes/star-baker/`. Script: `python3 -I tools/polish/pdw_prep.py <zip folder> <out folder>` (reproduces the seven PNGs byte for byte). No fal spend.

Prep: 1530x2720 to 720x1280 PNG (box filter, exact 2.125 scale); border-connected grey within 14 levels snapped to exactly #808080 (so the pictures' grey was 124 to 129 before).

| File | Head top row | Feet row | Height | Feet x-center | Shift applied |
|---|---|---|---|---|---|
| sb-idle (anchor) | 334 | 1101 | 768 | 361.0 | none |
| pdw-A | 362 | 1101 | 740 | 361.0 | none (limit 6 px); shorter because he is bent forward |
| pdw-B | 333 | 1101 | 769 | 361.5 | none (0.5 px, rounds to 0) |
| pdw-Bopen | composite | 1101 | 769 | 361.5 | none |

pdw-Bopen is a mouth-only composite onto pdw-B: mask x 276 to 412, y 501 to 584 (7,355 px), hard outer edge, 4 px feathered inside it. The other 914,245 pixels are byte-identical to pdw-B (asserted by the script). The four props (pdw-prop-drawer-shut, -drawer-open, -dough, -steam) were only resized and background-snapped.

Free checks (`piccheck.py --feet 1101`): sb-idle, pdw-A, pdw-B, pdw-Bopen PASS. The props FAIL the feet check by design (no person; the check is for figures) and drawer-open (3,169 px) and steam (629 px) flag ghost blobs, which on the contact sheet are the drawer's brushed-metal interior and steam wisps, not an old shape. Props are cut out later. Seen by eye: A bent forward with the wristwatch hand out, B rocked back with both hands clasped at the chest and eyes shut, Bopen the same with the mouth open. No broken pose.
