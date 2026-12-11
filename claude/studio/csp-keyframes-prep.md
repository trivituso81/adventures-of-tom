# Crunchy Sugar-Cube Pop keyframes: prep record (2026-12-10)

Card c-gracekf1, thread anim-grace-1. Move: Crunchy Sugar-Cube Pop (live id `move:crunchy_sugar_cube_pop`), Grace, Squishy Collector, Skill 3, 7.0 s. Source: Tom's zip `462df573-csp.zip`. Files: `art/raw/keyframes/grace-squishy-collector/`. Anchor: `art/raw/stage/studio-grace-idle-grey.png` (no custom Vibe anchor). Script: `python3 -I tools/polish/csp_prep.py <zip folder> <out folder>` (a copy of bbp_prep.py with the names changed; csp-B aligns its feet row only). No fal spend.

Colour lock (Tom 2026-12-10): the Crunchy Sugar-Cube squishy and the crunch burst prop are bright vivid tangerine-orange with sparkly crunchy white and tangerine sugar crystals, replacing the brief's pastel pink, so every squishy in Squishy Collector has its own bright colour.

## What the zip held (differs from the message)

| Asked for | In the zip |
|---|---|
| csp-A.png | `csp-A.png.jpeg`, JPEG 1530x2720 |
| csp-B.png | `csp-B.jpeg`, JPEG 1530x2720 |
| csp-C.png | `csp-C.png.jpeg`, JPEG 1530x2720 |
| csp-Copen.png | `csp-Copen.jpeg`, JPEG 1530x2720 |
| csp-prop-crunch.png | **missing** (not in the zip) |

The four figure keyframes are prepped and committed. The crunch burst prop is the only gap. It is needed only at the wiring step (Step 3), not for the bridges, so Steps 1 and 2 went ahead.

## Prep

Resized to 720x1280 PNG (box filter); background connected to the border within 14 levels of grey snapped to exactly #808080; figures auto-shifted to the anchor by at most 6 px.

| File | Head top row | Feet row | Height | Feet x-centre | Shift applied |
|---|---|---|---|---|---|
| studio-grace-idle-grey (anchor) | 344 | 1095 | 752 | 369.5 | none |
| csp-A | 343 | 1095 | 753 | 369.5 | none needed |
| csp-B (before) | 344 | 1097 | 754 | 396.0 | dy -2, dx 0 (feet row only) |
| csp-B (after) | 342 | 1095 | 754 | 396.0 | |
| csp-C | 342 | 1095 | 754 | 369.5 | none needed |
| csp-Copen | composite | 1095 | 754 | 369.5 | registered to csp-C at dx 0, dy 0 |

csp-B is the wide lunge: the feet x-centre reads 396.0 because the back foot is stepped out; per Tom's rule no x shift was applied.

csp-A against csp-C: they differ only in the head (2,975 pixels changed above row 640, 44 below, which is JPEG noise). So csp-C is a face-only edit of csp-A, and the face swap at 2.8 s (after Bridge 2 played backward ends on csp-A) changes only the face.

csp-Copen is a mouth-and-jaw-only composite onto csp-C: mask x 259 to 412, y 511 to 582 (7,706 px), hard outer edge, 4 px feathered inside. The other 913,894 pixels are byte-identical to csp-C (asserted by the script, result True). Looked at 3x: eyes, nose and cheeks are csp-C's, the mouth is open with the top teeth showing, no seam.

## Checks

`piccheck.py --anchor art/raw/stage/studio-grace-idle-grey.png --feet 1095`: csp-A, csp-B, csp-C, csp-Copen all PASS (ghost, background, feet row).

Seen by eye on a side-by-side sheet with the feet line and the anchor's centre line:

| File | What it shows |
|---|---|
| csp-A | Standing, both hands hold the tangerine-orange sugar cube at her chest, closed-mouth smile, eyes to the front |
| csp-B | Lunge with the front knee bent and the back leg stretched; far arm punched straight out at shoulder height, cube squashed in the fist; bangle hand in a fist at her ribs; brows down, eyes on the target, mouth closed |
| csp-C | csp-A's body with a bigger, prouder closed smile |
| csp-Copen | csp-C with the mouth open |

Nothing broken, no drift, nothing cropped. Measurement to know, not a problem: in csp-B the mouth is a flat closed line, not a clenched-teeth grin as the brief's table asked; the punch still reads as an attack (brows down, eyes on the target, whole body forward).
