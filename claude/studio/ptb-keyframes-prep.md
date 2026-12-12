# Pastry-Torch Creme Brulee keyframes: prep record (2026-12-10)

Card c-polishloop7 (Star Baker), thread anim-tom-3. Source: Tom's zip `cdc362c8-ptb.zip` (ptb-A, ptb-B, ptb-Bopen, ptb-prop-flame; JPEG, 1530x2720 for the three figures and 1440x2560 for the flame, not PNG; no sb-idle in the zip). The standing endpoint is the `sb-idle.png` already on main. Files: `art/raw/keyframes/star-baker/`. Script: `python3 -I tools/polish/ptb_prep.py <zip folder> <out folder>` (made from spb_prep.py). No fal spend.

Prep: resized to 720x1280 PNG (box filter); background connected to the border within 14 levels of grey snapped to exactly #808080.

| File | Head top row | Feet row | Height | Feet x-center | Shift applied |
|---|---|---|---|---|---|
| sb-idle (anchor) | 334 | 1101 | 768 | 361.0 | none |
| ptb-A | 333 | 1101 | 769 | 361.0 | none |
| ptb-B | 336 | 1101 | 766 | 370.0 | none (see below) |
| ptb-Bopen | composite | 1101 | 766 | 370.0 | none |

Feet row: all four are at 1101, the same row as sb-idle. Tom's note said "near y 1090"; 1090 is the one-foot-balance row in piccheck, and the standing anchor is 1101, so 1101 is kept (11 px from 1090).

ptb-B is a braced wide stance: its feet are at x 185 to 313 and 478 to 555, the standing feet at x 246 to 369 and 400 to 476 (ptb-A matches the standing feet exactly). The feet x-center (370 vs 361) is therefore not a drift to correct, so no sideways shift was applied. The brace widens his feet in bridge 2 (the prompt says so).

ptb-Bopen is a mouth-only composite onto ptb-B: mask x 368 to 433, y 484 to 603 (5,133 px), hard outer edge, 4 px feathered inside it; the other 916,467 pixels are byte-identical to ptb-B (asserted). ptb-prop-flame (flame only, no person) was only resized and background-snapped; its content spans x 19 to 691, y 514 to 768, hot blue tip at the right end.

Free checks (`piccheck.py --feet 1101`): ptb-A, ptb-B, ptb-Bopen PASS (ghost, bg, feet). All four files are 720 x 1280. Seen by eye on a contact sheet: A holds an orange torch upright at his chest, canister down, nozzle up and forward, big grin; B has the torch level, nozzle forward, wide braced stance leaning back; Bopen the same with his mouth open. No broken pose.
