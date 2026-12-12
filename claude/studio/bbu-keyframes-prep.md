# Mystery Blind-Box Unbox keyframes: prep record (2026-12-10)

Card c-gracekf1, thread anim-grace-1. Move: Mystery Blind-Box Unbox (live id `move:mystery_blind_box_unbox`), Grace, Squishy Collector, Skill 4, 7.0 s. Source: Tom's zip `f2a1a401-bbu.zip`. Files: `art/raw/keyframes/grace-squishy-collector/`. Anchor: `art/raw/stage/studio-grace-idle-grey.png` (720x1280, flat #808080, head top 344, feet row 1095, figure height 752, feet x-centre 369.5). Script: `python3 -I tools/polish/bbu_prep.py <zip folder> <out folder>` (a copy of csp_prep.py with the names changed; reproduces the four PNGs byte for byte). No fal spend.

## What the zip held (differs from the message)

| Asked for | In the zip |
| --- | --- |
| bbu-A.png | `bbu-A.jpeg`, JPEG 1530x2720 |
| bbu-Aopen.png | `bbu-Aopen.jpeg`, JPEG 1530x2720 |
| bbu-B.png | `bbu-B.jpeg`, JPEG 1530x2720 |
| bbu-prop-holocard.png | `bbu-prop-holocard.jpeg`, JPEG 1530x2720 |

All four were present. They are JPEGs, not PNGs, so they were converted. Only the prepped PNGs are committed (the JPEG originals stay in Tom's zip, as with the earlier moves).

## Prep

Resized to 720x1280 PNG with a box filter (exact 2.125 scale); background connected to the border within 14 levels of #808080 snapped to exactly #808080 (all four borders are exactly 128 on every channel); the two pose pictures checked against the anchor.

| File | Head top row | Feet row | Height | Feet x-centre | Shift applied |
| --- | --- | --- | --- | --- | --- |
| studio-grace-idle-grey (anchor) | 344 | 1095 | 752 | 369.5 | none |
| bbu-A | 344 | 1095 | 752 | 369.0 | none (feet row exact, x 0.5 px off, rounds to 0; limit 6 px) |
| bbu-B | 344 | 1095 | 752 | 369.0 | none (same) |
| bbu-Aopen | composite | 1095 | 752 | 369.0 | registered to bbu-A at dx 0, dy 0 |

Alignment never came near the 6 px limit, so nothing stopped. Outline overlap with the anchor: bbu-A 0.857, bbu-B 0.793 (the arms and the box are the difference); bbu-A against bbu-B 0.831.

bbu-Aopen is a mouth-and-jaw-only composite onto bbu-A: mask x 287 to 368, y 535 to 603 (3,807 px), hard outer edge, 4 px feathered inside. The other 917,793 pixels are byte-identical to bbu-A (asserted by the script, result True). Check on the raw pictures: the 1,113 pixels of the open-mouth picture that differ from bbu-A by more than 30 levels all sit inside x 292 to 362, y 540 to 598, so the mask holds the whole change; 0 pixels differ outside the face box and 0 in the eye and brow band. Looked at 3x: the eyes, nose and cheeks are bbu-A's, the mouth is open with the top teeth showing, no seam. The mask is smaller than the earlier moves' (about 7,000 px) because this open mouth is smaller.

bbu-prop-holocard was only resized and background-snapped: one shiny holographic trading card (rainbow foil, an eight-point star with small sparkles, ornate border, no brand), rows 330 to 950, columns 142 to 578, no ghost shapes.

## Checks

`piccheck.py --anchor art/raw/stage/studio-grace-idle-grey.png --feet 1095`: bbu-A, bbu-Aopen and bbu-B all PASS (ghost, background, feet row 1095). bbu-prop-holocard passes ghost and background and FAILS the feet check, by design: it has no figure (same as the earlier props). The side-by-side sheet with the feet line and the anchor's centre line is `claude/studio/bbu-keyframes-sheet.jpg`.

Seen by eye:

| File | What it shows |
| --- | --- |
| bbu-A | Standing like a video host; the bangle hand holds the lilac question-mark box up beside her cheek, front toward the viewer; the far hand waves at shoulder height; bright closed-mouth smile, eyes to the viewer |
| bbu-Aopen | The same with the mouth open and the top teeth showing |
| bbu-B | Leaning toward the monsters; both hands hold the box at chest height, its top torn open with the flaps bent back and tipped toward the monsters; the far hand grips a flap; eyes wide on the opening, open happy mouth |
| bbu-prop-holocard | One rainbow-foil card with a star; the game blasts a spinning fan of it at 2.4 s and one card turns golden |

Nothing broken, no drift, nothing cropped.

Measurement to know, not a problem: bbu-A and bbu-B differ below the waist (4,252 pixels over 30 levels from row 800 down),; the feet land on the same row.
