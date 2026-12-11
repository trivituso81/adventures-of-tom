# Sparkle-Gel Mochi Bounce keyframes: prep record (2026-12-10)

Card c-gracekf1, thread anim-grace-1. Move: Sparkle-Gel Mochi Bounce (live id `move:sparkle_gel_mochi_bounce`), Grace, Squishy Collector, Skill 2, 5.0 s. Source: Tom's zip `e4a4d2e5-amb.zip` (smb-A, closed pose, smb-Bopen, smb-prop-mochi). Files: `art/raw/keyframes/grace-squishy-collector/`. Anchor: `art/raw/stage/studio-grace-idle-grey.png`. Script: `python3 -I tools/polish/smb_prep.py <zip folder> <out folder>` (a copy of nsp_prep.py with the names changed and two pose frames instead of three). No fal spend.

What the zip held (differs from the message): four JPEG files, not PNG (smb-A and the closed pose 1440x2560, smb-Bopen and the prop 1530x2720, all 9:16). The closed pose file is named `amb-B.jpeg` (the zip is also named `amb`); it was treated as smb-B because it is the same pose as smb-Bopen with the mouth closed. It is saved as `smb-B.png`.

Prep: resized to 720x1280 PNG (box filter); background connected to the border within 14 levels of grey snapped to exactly #808080; figures auto-shifted to the anchor by at most 6 px; the prop was only resized and snapped.

| File | Head top row | Feet row | Height | Feet x-centre | Shift applied |
|---|---|---|---|---|---|
| studio-grace-idle-grey (anchor) | 344 | 1095 | 752 | 369.5 | none |
| smb-A (before) | 344 | 1094 | 751 | 369.0 | dy +1 |
| smb-A (after) | 345 | 1095 | 751 | 369.0 | |
| smb-B (before) | 349 | 1096 | 748 | 389.5 | dy -1, dx 0 |
| smb-B (after) | 348 | 1095 | 748 | 389.5 | |
| smb-Bopen | composite | 1095 | 748 | 389.5 | registered to smb-B at dx 0, dy -1 |

smb-B is a follow-through lunge: the far foot stepped out, so the feet span is 217 px against the anchor's 175 and the feet x-centre reads 389.5. The near foot (left edge of the feet) is at x 281, the anchor's is 282, so it is on the anchor. Per the brief (wide stance aligns the feet row only) no x shift was applied. The head centroid sits 14 px left of the anchor's (350.6 against 364.7), the lean of the throw. Nothing needs to go back to Tom.

smb-Bopen is a mouth-and-jaw-only composite onto smb-B: mask x 256 to 385, y 511 to 617 (8,527 px), hard outer edge, 4 px feathered inside. The other 913,073 pixels are byte-identical to smb-B (asserted by the script, result True; rechecked on the saved files: 8,479 pixels differ, all inside the mask box).

smb-prop-mochi was only resized and background-snapped; content spans x 146 to 572, y 431 to 848. In smb-A the squishy in her hand is about 79 px across (the game draws the prop at its own scale as a share of her height).

Free checks (`piccheck.py --anchor art/raw/stage/studio-grace-idle-grey.png --feet 1095`): smb-A, smb-B, smb-Bopen PASS (ghost, bg, feet row 1095). smb-prop-mochi passes ghost and bg; its feet check does not apply (no figure).

Seen by eye on a side-by-side sheet with the feet line and an upper-body close-up: smb-A has the far hand raised beside her shoulder holding the vivid purple-violet glitter-gel squishy, bangle hand down at her side, closed-mouth smile, eyes looking to the front-right; smb-B has the far arm stretched down and out, the bangle arm held out, both hands empty, body leaning forward over a stepped-out foot, closed-mouth smile; smb-Bopen is smb-B with the mouth open in a shout, jaw lowered; the prop is a round violet gel ball with a pink-gold glitter fill and a glossy highlight. Nothing broken, no drift, nothing cropped.

Measurements to know, not problems:
- The squishy is vivid purple-violet with pink and gold glitter (Tom's message), not the clear pink-and-gold ball of the brief's table; the pictures win.
- Her skin, shirt and leggings carry pink and lilac, so erasing the squishy after the release (0.85 s on screen) will use a violet colour rule plus the smb-B figure outline as a safety check, decided at the bake, free, looked at on the sheet.
