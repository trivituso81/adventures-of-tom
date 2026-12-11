# Five-Hundred-Degree Boule keyframes: prep record (2026-12-10)

Card c-polishloop7 (Star Baker), thread anim-tom-3. Source: Tom's zip `9208fe30-hdb.zip` (hdb-A, hdb-B, hdb-Bopen, hdb-prop-pot). They are JPEG, not PNG: 1440x2560 for hdb-A, hdb-B and the pot, 1530x2720 for hdb-Bopen; no sb-idle in the zip. The standing endpoint is the `sb-idle.png` already on main. Files: `art/raw/keyframes/star-baker/` (only the prepped PNGs are kept, as with the other Star Baker moves). Script: `python3 -I tools/polish/hdb_prep.py <zip folder> <out folder>` (made from pdw_prep.py; reproduces the four PNGs byte for byte). No fal spend.

Prep: resized to 720x1280 PNG (box filter); background connected to the border within 14 levels of grey snapped to exactly #808080 (corner pixel is (128,128,128) in all four).

| File | Head top row | Feet row | Height | Feet x-center | Shift applied |
|---|---|---|---|---|---|
| sb-idle (anchor) | 334 | 1101 | 768 | 361.0 | none |
| hdb-A | 333 | 1101 | 769 | 361.0 | 1 px up (was 1102), limit 6 |
| hdb-B | 334 | 1101 | 768 | 361.0 | 1 px up (was 1102), limit 6 |
| hdb-Bopen | composite | 1101 | 768 | 361.0 | none (registered to hdb-B at dx 0, dy -1) |

Feet x-center matches sb-idle exactly in both. hdb-Bopen is a mouth-only composite onto hdb-B: mask x 275 to 422, y 492 to 590 (8,437 px), hard outer edge, 4 px feathered inside it; the other 913,163 pixels are byte-identical to hdb-B (asserted by the script). hdb-prop-pot (the open red Dutch oven with the boule, no person) was only resized and background-snapped; content spans x 27 to 690, y 387 to 897.

Free checks (`piccheck.py --feet 1101`): hdb-A, hdb-B, hdb-Bopen PASS (ghost, bg, feet). Seen by eye on a contact sheet and a mouth close-up: A holds the red lid level at his waist in both hands, head tilted down; B has the lid up beside his head in both hands, torso leaning back slightly, head tilted down, closed wobbly smile; Bopen the same with the mouth open and the beard following the jaw, nothing else changed. No broken pose. Note: B's lean is slight; bridge 2 will show it mostly as the lid lift.
