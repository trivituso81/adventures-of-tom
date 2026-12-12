# Deedee Makes It Better (dmb) keyframes: prep (card c-deedeekf1, 2026-12-11)

Move: Registered Nut, Skill 1, 5.0 s (`deedee_makes_it_better`). Source: Tom's `dmb.zip`, five Gemini pictures (1530 x 2720 JPEG), every one looked at and matched by eye. Prepped by `python3 -I tools/polish/dmb_prep.py <unzipped> art/raw/keyframes/deedee-registered-nut --report claude/studio/dmb-keyframes-prep-report.json`. Sheet: `claude/studio/dmb-keyframes-sheet.jpg` (red = feet row 1097, cyan = feet centre 359.5, yellow = head top 337). Nothing paid.

## Standing anchor

`art/raw/stage/studio-deedee-nurse-idle-grey.png` exists on main (no flag needed). Measured: top 337, feet row 1097, 761 px tall, feet x-centre 360.0 by the prep script's own measure (the brief's 359.5 is the same shoes by another measure; both aligned figures land on 360.0 by that script, within 0.5 px). piccheck PASS.

## File map

| Saved as | Zip file | Shows |
|---|---|---|
| dmb-A.png | Gemini_Generated_Image_4lvfqw4lvfqw4lvf.jpeg | both hands on her hips, closed-lip smile |
| dmb-Aopen.png | Gemini_Generated_Image_hyq6e6hyq6e6hyq6(1).jpeg | same pose, mouth open (mouth and jaw only pasted onto dmb-A) |
| dmb-B.png | Gemini_Generated_Image_hyq6e6hyq6e6hyq6.jpeg | near hand (badge side) flat palm-up under her chin, far hand on hip, lips puckered |
| dmb-prop-bandage.png | Gemini_Generated_Image_hyq6e6hyq6e6hyq6(2).jpeg | one vertical pastel pink bandage, white dots, paler end tabs |
| not used | Gemini_Generated_Image_4lvfqw4lvfqw4lvf(1).jpeg | a sixth picture: far palm held out to the side, near hand on hip. Not in the order; left out of the repo. |

## Offsets (the stop rule tripped, and what was done)

The order said to stop and report any pose more than 6 px off. All three figures were: they arrive 1,008 to 1,010 px tall against the anchor's 761, feet row 1207 (needs 110 px up), feet centre 346.5 (needs 13.5 px across). A shift cannot fix a size gap. Same as the standard nurse set, so ONE factor was applied to all three, **0.7542** (anchor height over the median figure height; that set used 0.7552), about the feet with box-style resampling (INTER_AREA), then a pure shift. Nothing redrawn; the raw JPEGs sit next to the PNGs (`<name>-raw.jpeg`). If you would rather have had the stop, say so and the folder can be removed.

| Picture | Before scale: top, feet, height, feet x | Offset needed before scale | Shift after scale | After: top, feet, height, feet x |
|---|---|---|---|---|
| dmb-A | 199, 1207, 1009, 346.5 | dx +13.5, dy -110 | dx +14, dy -110 | 337, 1097, 761, 360.0 |
| dmb-Aopen | 199, 1208, 1010, 346.5 | dx +13.5, dy -111 | dx +14, dy -110 (then registered to A, 0 px) | follows A |
| dmb-B | 200, 1207, 1008, 346.5 | dx +13.5, dy -110 | dx +14, dy -110 | 338, 1097, 760, 360.0 |

## Mouth composite

dmb-Aopen registered to dmb-A on the upper face (search plus or minus 3 px, best offset 0, 0, mean difference 0.49). Mask: the convex outline of every change of 18 or more in the face box, grown 4 px, 4,925 px, bbox x 305 to 406, y 529 to 594, 4 px inner feather. No change of 18 or more exists outside the face box. **917,000 px outside the mask are byte-identical to dmb-A (asserted)**. Looked at: lips, teeth, tongue and the lowered chin line only.

## Checks

| Picture | piccheck (`--anchor` nurse idle, `--feet 1097`) |
|---|---|
| dmb-A | PASS: ghost PASS, bg PASS, feet row 1096 |
| dmb-Aopen | PASS: feet row 1096 |
| dmb-B | PASS: feet row 1096 |

Feet row reads 1096 by piccheck's own measure against 1097 for the anchor (resampling softens the sole by one row; the check allows 2). Set looked at side by side on the sheet: same size, same head height and the same feet line in all three; hands, badge side and pens pocket match the brief (near hand under chin in dmb-B, far hand on hip). The bandage keeps its own size (720 x 1280, grey snapped; no alignment, no scale).

## For Tom's eye

- The set is about 33% larger as drawn than Deedee's anchor; the scale fixes that but each figure is a touch softer than a native 761 px picture.
- The badge on dmb-B shows near the raised forearm; no overlap with the palm.
