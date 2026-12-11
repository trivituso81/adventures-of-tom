# Glitter-Brush Flick keyframes: prep record (2026-12-10)

Card c-gracekf4, thread anim-grace-1. Move: Glitter-Brush Flick (`glitter_brush_flick`, code gbf), Grace, Craft Artist, Basic, 4.0 s. Source: Tom's zip `a671d325-gbf.zip`. Files: `art/raw/keyframes/grace-craft-artist/` (gbf-A, gbf-B, gbf-Bopen, gbf-prop-splat). Anchor: `art/raw/stage/studio-grace-idle-grey.png` (720x1280, flat #808080, head top 344, feet row 1095, height 752, feet x-centre 369.5; measured again, matches). Script: `python3 -I tools/polish/gbf_prep.py <zip folder> <out folder>` (a copy of gss_prep.py with the open mouth made a twin of gbf-B and the registration search widened to 12 px). It reproduces the four PNGs byte for byte (checked). No fal spend.

## Two things to know first

1. **The zip held JPEGs, not PNGs**: four `.jpeg` files at 1530x2720 (9:16 exactly), not 720x1280 PNG. They were resized with a box filter. Only the PNGs are kept.
2. **The standing anchor is in a different outfit.** `studio-grace-idle-grey.png` is Grace in a pink floral t-shirt, brown floral leggings and tan sneakers. gbf-A and gbf-B show a dark grey t-shirt, a tan paint-splattered apron with brushes in the pocket, dark grey leggings and white fluffy slippers. The brief says no Vibe outfits (the base anchor for all of Grace), but for Craft Artist the apron is not in it. Bridges 1 and 3 start and end on the anchor, so her clothes change on screen. Not changed; Tom decides (see the bridges plan).

## Prep

Border grey within 14 levels snapped to exactly #808080 (all four corners (128,128,128) in all four files; raw backgrounds were 125 to 129). All four canvases are exactly 720x1280.

| File | Head top | Feet row | Height | Feet x-centre | Shoe span | Head x-centre | Shift applied |
|---|---|---|---|---|---|---|---|
| studio-grace-idle-grey (anchor) | 344 | 1095 | 752 | 369.5 | 282 to 457 | 361.5 | none |
| gbf-A | 338 | 1095 | 758 | 384.0 | 251 to 517 | 361.0 | dy -4 (was 1099), dx 0 |
| gbf-B | 338 | 1095 | 758 | 369.5 | 257 to 482 | 367.0 | dy -5 (was 1100), dx +6 (was 363.5) |

gbf-A: her weight is on the back foot, so the stance is wide (shoe span 266 against the anchor's 175) and its feet x-centre is 14.5 px right of the anchor's. Per the brief's rule for a wide stance it is aligned on the feet row only; matching the x-centre (dx -14.5) would have put her head 14 px left of the anchor and gbf-B. Her head sits at x 361.0, 0.5 px from the anchor's. Heights are 758 against 752 because the head top sits 6 px higher than the anchor's (338 against 344), with her hair and brush as drawn. Feet row is exact (1095); head x and height are within 6 px of the anchor.

## gbf-Bopen

A separate generation that is an exact twin of gbf-B (it registers to gbf-B at dx +6, dy -5, the same shift B needed, mean difference 3.4 levels on the upper face). Only the mouth and jaw are pasted onto the shifted gbf-B: mask bbox x 285 to 378, y 532 to 603 (5,235 px, convex outline of every change of 20 px or more, hard outer edge, 4 px feathered inside). The script asserts the other 916,365 pixels are identical to gbf-B; checked again afterwards: 5,185 pixels differ, all inside that box. Seen by eye: closed-lip smile on B, open smiling mouth with teeth and tongue on Bopen, jaw following, eyes, brows and hair identical.

## gbf-prop-splat

Pink glitter paint splash with a big central splat and drops and streaks flying outward, gold and magenta glitter specks. Content x 69 to 649, y 385 to 921 (580 x 537 px). Margins: 69 left, 71 right, 385 top, 359 bottom. Centred at (359, 653) on a 360, 640 canvas centre. Resized and background-snapped only.

## Free checks

`python3 -I tools/polish/piccheck.py <pic> --anchor art/raw/stage/studio-grace-idle-grey.png --feet 1095`: gbf-A, gbf-B and gbf-Bopen PASS on ghost, bg and feet (piccheck measures B at 1094, inside tolerance). The prop passes ghost and bg; its feet line does not apply (no figure).

## Seen by eye (`gbf-keyframes-sheet.jpg`: A, B, Bopen, anchor; feet line and anchor centre in red)

A: weight on the back foot, far hand holds a wooden brush with pink glitter bristles up beside her far shoulder, bangle hand on her near hip, one brow raised, closed-lip grin, pupils to the viewer's left. B: far arm out at shoulder height, brush pointing left with the pink bristles at the tip, bangle hand on her hip, pupils to the viewer's left. Notes for Tom's eye, not fixed: in B the lean is slight (the body stays almost upright) and the face reads as a gentle smile with eyes only a little wider than in A, rather than clearly raised brows and a firm smile. The brush tip in B reaches x 29, 29 px from the left edge of the canvas, so a Bria matte or clip box must not crop it.

## gca-idle: the Craft Artist standing anchor (gracekf4c, 2026-12-10 23:2x)

Tom held the Go card because Craft Artist wears Grace's apron, and sent `studio-grace-artist-idle-grey.jpeg` (1530x2720 JPEG, raw background 125 to 127). Prepped the same way: 720x1280 box-filter PNG, border grey within 14 levels snapped to #808080 (corners exact), then shifted only, dx +6, dy -4 (raw top 343, feet row 1099, feet x-centre 363.5, height 757, shoes 251 to 476, head x 361.5). Saved as `art/raw/keyframes/grace-craft-artist/gca-idle.png`. **Not rescaled to 752**: Tom's brief said 752 px, but gbf-A and gbf-B are drawn at 758 and the anchor is the same artwork scale (757); shrinking it 0.7 percent would make the bridge endpoints disagree on size. Feet row 1095 and feet x-centre 369.5 are exact.

| File | Top | Feet row | Height | Feet x-centre | Shoe span | Head x-centre |
|---|---|---|---|---|---|---|
| gca-idle | 339 | 1095 | 757 | 369.5 | 257 to 482 | 367.5 |
| gbf-A | 338 | 1095 | 758 | 384.0 | 251 to 517 | 361.0 |
| gbf-B | 338 | 1095 | 758 | 369.5 | 257 to 482 | 367.0 |
| gbf-Bopen | 338 | 1095 | 758 | 369.5 | 257 to 482 | 367.0 |

`piccheck` (`--feet 1095`): gca-idle PASS on ghost, bg and feet. Against gca-idle: gbf-B and gbf-Bopen have the identical shoe span and a head x within 0.5 px, so they sit on the same stance; gbf-A keeps its deliberate wide back-foot stance (feet row exact, head x 6.5 px left, inside the 6 px head rule plus the stance). Outfit: mean colours of the apron, leggings and slippers bands agree within 4 levels across gca-idle, gbf-A and gbf-B, so the clothes no longer change. gbf-A, gbf-B and gbf-Bopen are unchanged (B kept as approved, no redraw). Seen by eye on `gbf-keyframes-sheet.jpg` (now gca-idle, A, B; feet line and centre in red): same hair, apron with brushes and pencil in the pocket, grey t-shirt, dark leggings, white fluffy slippers; her gaze in gca-idle is to the viewer's left like the poses. The bangles show on the near wrist.

Matting rule (Tom): every cut-out of these pictures and of the bridges is kept at the full 720x1280 frame, never cropped to the figure, so the brush tip in gbf-B (29 px from the left edge) is never clipped.
