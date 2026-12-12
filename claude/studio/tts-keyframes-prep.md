# Three-Tier Showstopper Cake keyframes: prep record (2026-12-10)

Card c-polishloop7 (Star Baker), thread anim-tom-3. Source: Tom's zip `0df91782-tts.zip` (tts-A, tts-B, tts-Aopen, tts-prop-slice). They are JPEG, not PNG: 1440x2560 (A, B, prop) and 1530x2720 (Aopen); no sb-idle in the zip, so the standing `sb-idle.png` on main is the anchor. Only the prepped PNGs are kept in `art/raw/keyframes/star-baker/`. Script: `python3 -I tools/polish/tts_prep.py <zip folder> <out folder>` (made from hdb_prep.py; reproduces the four PNGs byte for byte). No fal spend.

Prep: resized to 720x1280 PNG (box filter); background connected to the border within 14 levels of grey snapped to exactly #808080 (corner pixel (128,128,128) in all four).

| File | Head top row | Feet row | Height | Feet x-center | Shift applied |
|---|---|---|---|---|---|
| sb-idle (anchor) | 334 | 1101 | 768 | 361.0 | none |
| tts-A | 333 | 1101 | 769 | 361.0 | 1 px up (was 1102), dx 0, limit 6 |
| tts-B | 369 | 1101 | 733 | 361.5 | 1 px up (was 1102), dx 0, limit 6 |
| tts-Aopen | composite | 1101 | 769 | 361.0 | none (registered to tts-A at dx 0, dy -1) |

tts-Aopen is a mouth-and-jaw-only composite onto tts-A: mask x 270 to 421, y 484 to 599 (9,970 px), hard outer edge, 4 px feathered inside it; the other 911,630 pixels are byte-identical to tts-A (asserted by the script). tts-prop-slice (one slice of the three-tier cake, no person) was only resized and background-snapped; content spans x 100 to 637, y 311 to 984.

Free checks (`piccheck.py --feet 1101`): tts-A, tts-B, tts-Aopen PASS (ghost, bg, feet; tts-B feet row measures 1100, inside tolerance). Seen by eye on a contact sheet, arm crops and a mouth close-up: A has both arms open to waist height with palms up, head turned, small closed smile; Aopen is the same with the mouth wide open and the beard following the jaw, nothing else changed; B is a forward bow with the near hand flat on the chest over the apron, the far arm (the one wearing the wristwatch) out to the side with the palm up, eyes closed, a wide grin. No broken pose. Notes: B's bow is moderate (head top drops 36 px, 4.7 percent of height), so bridge 2 will read as a lean and arm sweep more than a deep fold. The wristwatch is on the far arm in both A and B, so bridge 2's prompt names the watch on the far arm (the request had it on the near arm).
