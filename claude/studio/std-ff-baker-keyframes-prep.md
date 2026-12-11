# Frequent Flier and Star Baker standard keyframes: prep record (2026-12-11)

Card c-stdanim2 (part stdanim2e). Tom's two zips (`tom_ff_poses.zip`, `tom_sb_poses.zip`). Nothing paid, no Bria. Script: `python3 -I tools/polish/std_prep2.py <ff zip folder> <sb zip folder> <ff anchor> <sb anchor> <out>` (reproduces the committed PNGs byte for byte). Sheets with the feet line (red): `std-ff-keyframes-sheet.jpg`, `std-baker-keyframes-sheet.jpg`.

## Folders and names

`art/raw/keyframes/frequent-flier/stdanim/` and `art/raw/keyframes/star-baker/stdanim/` (as the work order named them; no stdanim folder existed for either). Rose's set is in `art/raw/keyframes/standard/rose/<code>.png`, so these two differ: names are `tom-ff-<code>.png`, `tom-baker-<code>.png`, `studio-tom-ff-idle-grey.png`, `studio-tom-baker-idle-grey.png`. Each folder holds 10 keyframes plus the grey idle anchor, 11 PNGs, all 720x1280 on flat #808080.

## What was in the zips

Each zip had Gemini file names only. Matched by eye. The anchors were NOT in the zips (the Frequent Flier zip held 11 pictures, 10 poses plus a second tired pose; the Star Baker zip held 10): the anchors are the grey idle pictures attached to the messages.

- Frequent Flier: two tired pictures. Used `rmha...(2)` (bent well forward, hands on the knees, eyes up, mouth open) as trd, matching the brief's "bent forward". The unused one, `sfcv09...`, is more upright with the hands on the knees; it is not committed.
- Run pair, both people: runb is the one with the foreground arm swung across the chest over the shirt graphic or apron; runa is the one with that arm back behind the hip and the shirt clear (the occlusion prompts of stdanim2 worked, the pair differs in the arms and in which leg is forward).

## Prep

Resized to 720x1280 (box filter). Border grey of each picture (about 119 in the JPEGs) snapped to exactly #808080. Ground shading: Frequent Flier hit and trd, everything under the lowest solid outline per column; koa and kob, a flood fill from the border that stops at the dark outline (fabric is lighter than the ground, so the fill cannot enter the figure), then specks removed. Star Baker runb: the skin-toned far-elbow sliver behind the near shoulder (1090 px with its outline, x 452 to 473, y 644 to 704) painted to #808080; the near arm, sleeve and apron are untouched. Alignment to each anchor by up to 6 px: feet row for upright frames, feet row and x for giv, x only for koa and kob (torso-band centre, so the floor line stays where it was). A frame more than 6 px off is not shifted.

### Frequent Flier

Anchor (the attached grey idle picture, snapped to #808080): head top 333, feet row 1101, height 769.

| Frame | Zip file (Gemini name) | Feet row before | Shift | Result |
|---|---|---|---|---|
| grd | d0r7qwd0r7qwd0r7.jpeg | 1102 | y -1 | shifted |
| hit | d0r7qwd0r7qwd0r7(1).jpeg | 1101 | y +0 | already aligned; ground shading painted out (4466 px) |
| ddg | d0r7qwd0r7qwd0r7(2).jpeg | 1101 | y +0 | already aligned |
| runa | hkemr7hkemr7hkem.jpeg | 1101 | y +0 | already aligned |
| runb | hkemr7hkemr7hkem(1).jpeg | 1091 | y +10 | NOT shifted (over 6 px) |
| giv | hkemr7hkemr7hkem(2).jpeg | 1101 | y +0 | already aligned |
| koa | rmha2nrmha2nrmha.jpeg | 1107 | x +8 | NOT shifted (over 6 px); ground shading painted out (3924 px, flood) |
| kob | rmha2nrmha2nrmha(1).jpeg | 1097 | x -78 | NOT shifted (over 6 px); ground shading painted out (6671 px, flood) |
| trd | rmha2nrmha2nrmha(2).jpeg | 1101 | y +0 | already aligned; ground shading painted out (4148 px) |
| cst | swil4pswil4pswil.jpeg | 1101 | y +0 | already aligned |

### Star Baker

Anchor (the attached grey idle picture, snapped to #808080): head top 333, feet row 1101, height 769.

| Frame | Zip file (Gemini name) | Feet row before | Shift | Result |
|---|---|---|---|---|
| grd | bj6umzbj6umzbj6u.jpeg | 1101 | y +0 | already aligned |
| hit | bj6umzbj6umzbj6u(1).jpeg | 1101 | y +0 | already aligned |
| ddg | bj6umzbj6umzbj6u(2).jpeg | 1102 | y -1 | shifted |
| koa | 9302ep9302ep9302.jpeg | 1106 | x +16 | NOT shifted (over 6 px) |
| kob | 9302ep9302ep9302(1).jpeg | 1097 | x -90 | NOT shifted (over 6 px) |
| trd | 9302ep9302ep9302(2).jpeg | 1104 | y -3 | shifted |
| runa | 6qbbaw6qbbaw6qbb.jpeg | 1093 | y +8 | NOT shifted (over 6 px) |
| runb | 6qbbaw6qbbaw6qbb(1).jpeg | 1084 | y +17 | NOT shifted (over 6 px); far-elbow sliver painted out (1090 px) |
| giv | 6qbbaw6qbbaw6qbb(2).jpeg | 1101 | y +0, x -1 | shifted |
| cst | 4irozt4irozt4iro.jpeg | 1101 | y +0 | already aligned |

Not shifted (over 6 px, nothing redrawn): Frequent Flier runb (10 px high), koa (8 px), kob (78 px by design: the person sits leaning back with the legs out); Star Baker runa (8 px high), runb (17 px high), koa (16 px), kob (90 px by design). Shifting a run frame down by the measured amount is free and keeps the figure the same size.

## Seen by eye

Sheets side by side with the anchor: same face, hair, outfit and painting on all 22; one prop-free pose each; nothing cropped. Frequent Flier ground shading under the soles of hit and trd and the knees of koa gone, shoes and trousers whole. Star Baker runb: no skin shape behind the near shoulder; the back arm reads as occluded behind the torso.
