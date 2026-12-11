# Sheet-Pan Bribe keyframes: prep record (2026-12-10)

Card c-polishloop7 (Star Baker), thread anim-tom-3. Source: Tom's zip `89654df3-spb.zip` (spb-A, spb-B, spb-Bopen, spb-prop-pan; JPEG 1530x2720, not PNG; no sb-idle in the zip). The Star Baker standing endpoint is the `sb-idle.png` already on main (white baker's apron over a plain black crew-neck tee, medium-wash blue jeans, gray slip-on shoes, black wristwatch). Files: `art/raw/keyframes/star-baker/`. Script: `python3 -I tools/polish/spb_prep.py <zip folder> <out folder>` (reproduces the four PNGs byte for byte). No fal spend.

Prep: resized 1530x2720 to 720x1280 PNG (box filter); background connected to the border within 14 levels of grey snapped to exactly #808080 (JPEG noise was 119 to 131).

| File | Head top row | Feet row | Height | Feet x-center | Shift applied |
|---|---|---|---|---|---|
| sb-idle (anchor) | 334 | 1101 | 768 | 361.0 | none |
| spb-A | 333 | 1101 | 769 | 361.0 | none (limit was 6 px) |
| spb-B | 332 | 1101 | 770 | 361.5 | none (0.5 px off, rounds to 0) |
| spb-Bopen | composite, see below | 1101 | 770 | 361.5 | none |

spb-Bopen is a mouth-only composite onto spb-B. The supplied Bopen is a whole new render (beard hairs differ everywhere), so only the mouth and lower jaw were taken: mask x 271 to 414, y 488 to 588 (8,734 px), hard outer edge, 4 px feathered inside it. Every one of the other 912,866 pixels is byte-identical to spb-B (checked). The jaw outline drops a little inside the mask because the mouth is open. spb-prop-pan (a pan with the roll, no person) was only resized and background-snapped; its pan spans rows 501 to 795 and x 47 to 672.

Free checks (`tools/polish/piccheck.py --feet 1101`): sb-idle, spb-A, spb-B, spb-Bopen all PASS (no ghost shapes, flat #808080 border, feet row 1101). Seen by eye on a contact sheet: A holds the pan with the roll at chest height in both hands; B has the pan gone, the wristwatch hand forward with the palm open, the other hand cupped at the mouth. No broken pose.
