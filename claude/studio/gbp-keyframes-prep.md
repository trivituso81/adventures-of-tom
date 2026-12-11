# Giant Bubble-Gum POP! keyframes: prep record (2026-12-10)

Card c-rosekf1, thread anim-rose-1. Move: Giant Bubble-Gum POP! (`giant_bubble_gum_pop`, code gbp), Rose, Candy Crusher, Skill 1, 5.0 s. Source: Tom's zip `15e5af34-gbp.zip` (gbp-A, gbp-B, gbp-C, gbp-Copen, gbp-prop-bubble, gbp-prop-pop, gbp-prop-goo). They are JPEG (1440x2560, gbp-Copen and gbp-prop-goo 1530x2720), not PNG. Only the prepped PNGs are kept, in `art/raw/keyframes/rose-candy-crusher/`. Script: `python3 -I tools/polish/gbp_prep.py <zip folder> <out folder>` (made from bbp_prep.py). No fal spend.

## Two things to know first

1. **The standing picture named in the work order does not exist.** `art/raw/stage/studio-rose-candy-idle-grey.png` is not on main and was not in the zip. The measurements Tom gave (feet row 1097, height 764, feet x-centre 356.5) are exactly those of `art/raw/stage/studio-rose-idle-grey.png`, so alignment used that file's numbers. But that file is a different outfit (pink floral hoodie, skirt, headband, long hair, pink shoes). gbp-A, B and C wear a lavender lollipop t-shirt, rainbow leggings, lavender sneakers and a ponytail with a candy hair tie. Bridges 1 and 4 need the candy-outfit standing picture. Not guessed, not substituted.
2. **gbp-B's stance is wider than the standing pose** (shoe span 210 to 464 against 264 to 449), as she leans into the blow. Aligned on the feet row only, per the brief's rule for a lean or wide stance; the x shift that matching the feet x-centre would have needed (+20 px) would have put her head 17 px off the other poses, so it was not applied.

## Prep

Resized to 720x1280 PNG (box filter); background connected to the border within 14 levels of grey snapped to exactly #808080 (all four corners (128,128,128) in all seven files). gbp-B's background was flat #787878, so it needed the snap. One extra step, reported: gbp-B had an enclosed background gap between her legs (3,376 px, about 6 levels off grey, not border-connected) that piccheck called a ghost (1,025 px blob). It was snapped to #808080 by the same 14-level rule without the border condition (flat neutral blobs of 300 px or more). Nothing else changed.

| File | Head top row | Feet row | Height | Feet x-centre | Shoe span | Shift applied |
|---|---|---|---|---|---|---|
| studio-rose-idle-grey (anchor numbers) | 334 | 1097 | 764 | 356.5 | 264 to 449 | none |
| gbp-A | 340 | 1097 | 758 | 357.0 | 265 to 449 | dy -1 (was 1098), dx 0 |
| gbp-B | 348 | 1097 | 750 | 337.0 | 210 to 464 | dy -2 (was 1099), dx 0 (stance moved; head x 390.2 against 394.0 in gbp-A) |
| gbp-C | 341 | 1097 | 757 | 356.5 | 264 to 449 | dy -1, dx -1 |

Heights are 750 to 758 against the anchor's 764 because the head sits lower in these (leaning, ponytail): the feet row, the stance and the x-centre are what align. No pose is outside plus or minus 6 px.

## gbp-Copen

Mouth-and-jaw-only composite onto gbp-C. Registered to gbp-C on the upper face at dx -1, dy -1 (mean difference 2.5 levels). Mask: the lower face only (x 240 to 370, y 565 to 635 searched), the convex outline of every change of 20 px or more (the open mouth, its glow and the chin line, which drops a few px), mask bbox x 241 to 351, y 561 to 630 (4,889 px), hard outer edge, 4 px feathered inside it. The other 916,711 pixels are byte-identical to gbp-C (asserted by the script). The open picture is a separate generation, so its hair, eyes and brows differ slightly from gbp-C (4,807 px changed outside the mask); none of that is pasted. First try used a face box as wide as the head and caught hair (30,386 px); narrowed to the lower face before commit.

## Props

gbp-prop-bubble (content x 118 to 598, y 398 to 881, a glossy pink bubble with a small tip at its lower edge), gbp-prop-pop (x 57 to 657, y 358 to 949, burst of gum shreds) and gbp-prop-goo (x 45 to 672, y 507 to 800, a flat wide puddle) were only resized and background-snapped.

## Free checks

`python3 -I tools/polish/piccheck.py <pic> --anchor art/raw/stage/studio-rose-idle-grey.png --feet 1097`: gbp-A, gbp-B, gbp-C, gbp-Copen PASS on ghost, bg and feet (piccheck measures A at 1096, inside tolerance). The three props pass ghost and bg; their feet line does not apply (no figure). The `--anchor` flag only names the file in this version of piccheck; the standing candy picture could not be used because it is not there.

## Seen by eye (`gbp-keyframes-sheet.jpg`, feet line in red)

A: chin up, near fingertips on her closed lips, cheeks full, other arm loose. B: leaning forward, eyes closed, lips in a small round O, both hands in loose fists at her sides. C: standing upright, both hands behind her back, eyes on the viewer, small closed-lip smile. Copen: C with the mouth open and the jaw following. No broken pose, no drift. One note: gbp-B has a faint dotted speckle on the background beside her near shoulder (about 180 px away from the figure at 3 to 40 levels off grey, textured so piccheck passes it). It is untouched; a free clean-up of specks outside the figure outline is available if the matte shows it.

## gbp-B speckle clean-up (rosekf1b, 2026-12-10)

Tom (21:44) approved a free clean-up of the faint dotted speckle beside her shoulder. Every pixel 1 to 45 levels off grey that lies outside the figure's silhouette (the strong-colour core grown 6 px, holes filled) was snapped to exactly #808080: 400 px (the speckle plus a few stray dots, none touching the figure). Nothing inside the silhouette changed. Seen on a 6x contrast crop before and after. `piccheck` PASS (ghost, bg, feet 1097).
