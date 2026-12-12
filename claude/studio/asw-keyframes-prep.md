# asw keyframes prep (Deedee, Registered Nut, Alcohol-Swab Wipe, Skill 2, 5.0 s)

Tom's zip, 2026-12-11 20:04, processed alone in its own folder (one of four zips that night: tmb, ccm, wbt, asw, never mixed). Free prep only, $0.00 spent. Script: `tools/polish/rn4_prep.py asw`. Card c-deedeekf1 (build deedeekf1g). Raw Gemini files are kept beside each PNG as `<name>-raw.jpeg`.

## Mapping (every picture looked at, never from the Gemini names)

| File | Gemini source | What it shows |
|---|---|---|
| asw-A.png | `Gemini_Generated_Image_dimdeodimdeodimd.jpeg` | standing, near hand holds a small square white swab pad up at chest height, far hand on her hip, closed smile |
| asw-Aopen.png | `Gemini_Generated_Image_beu1l7beu1l7beu1.jpeg` | same pose and pad, mouth open showing the upper teeth (only its mouth and jaw are used) |
| asw-B.png | `Gemini_Generated_Image_dimdeodimdeodimd(1).jpeg` | far arm extended straight toward the side she faces at chest height holding the pad, near hand on her hip, lips closed, focused |
| asw-B2.png | `Gemini_Generated_Image_dimdeodimdeodimd(2).jpeg` | same as asw-B with the extended arm about a hand's width lower (end of a downward wipe) |
| asw-prop-swipe.png | `Gemini_Generated_Image_beu1l7beu1l7beu1(1).jpeg` | one tall wet translucent wipe streak with small highlights and droplets, no figure |

Count: 5 pictures in the zip, 5 named in the brief, 5 mapped. No spares.

## Scale and drift (flagged, not silent)

Every figure arrives at 720x1280 about 1,008 px tall, feet row 1207, feet x-centre 346.5: against the anchor (`art/raw/stage/studio-deedee-nurse-idle-grey.png`, top 337, feet 1097, 761 px, x-centre 360.0) that is **110 px too low, 13.5 px off centre and 1.32x too tall**, far past the 6 px limit. A shift cannot fix a size gap. The same step dmb took (0.7542, approved by Tom 12-11 18:29) was applied: ONE factor for the move, **0.755** (anchor height over the median figure height), about each frame's feet, INTER_AREA, then a pure shift. Nothing redrawn. Say so if you want the stop instead.

| Frame | raw (top / feet / h / x) | shift after scale | after (top / feet / h / x) | aligned on |
|---|---|---|---|---|
| asw-A | 200 / 1207 / 1008 / 346.5 | dx +13, dy -110 | 337 / 1097 / 761 / 360.0 | feet row and feet x-centre |
| asw-B | 200 / 1207 / 1008 / 346.5 | dx +13, dy -110 | 337 / 1097 / 761 / 360.0 | feet row only (first frame dx) |
| asw-B2 | 201 / 1207 / 1007 / 346.5 | dx +13, dy -110 | 337 / 1097 / 761 / 360.0 | feet row only (first frame dx) |

## Mouth-only twins

- **asw-Aopen** onto asw-A: same scale and shift as the closed frame, registered on forehead and eyes (extra dx 0, dy 0, mean abs diff 2.289). Mask 8609 px, bbox x 262-410, y 516-593 (mouth, smile lines, chin), hard outer edge, 4 px inner feather. **Outside the mask it is pixel-identical to the closed frame (912,991 px, asserted).** The raw open picture differs outside the face box on 2,451 px; none of that is taken.

Zoom (closed, open registered, composite, mask): `claude/studio/asw-mouth-zoom.jpg`.

## piccheck (`python3 -I tools/polish/piccheck.py <png> --anchor art/raw/stage/studio-deedee-nurse-idle-grey.png --feet 1097`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| asw-A | PASS | PASS | PASS | 1096 | PASS |
| asw-Aopen | PASS | PASS | PASS | 1096 | PASS |
| asw-B | PASS | PASS | PASS | 1096 | PASS |
| asw-B2 | PASS | PASS | PASS | 1096 | PASS |

Props have no figure, so piccheck was not run on them; their corners are exactly #808080 (asserted). Side by side with the anchor (red = feet row 1097, cyan = anchor feet centre, yellow = anchor head top): `claude/studio/asw-keyframes-sheet.jpg`.

## Flags for Tom's eye

- Outfit: all four figures wear the School Nurse outfit (white coat, navy scrubs, red stethoscope, SCHOOL NURSE badge, gold hoops, white slip-ons), the same as the active anchor studio-deedee-nurse-idle-grey; not the old rust-top outfit of the Dec 10 brief.
- asw-B and asw-B2 lean only slightly; their feet and height land exactly on the anchor, so the feet-row-only rule changed nothing (same dx as asw-A).
- The hand switch is real: pad in the near hand in asw-A, in the far hand in asw-B and B2. Bridge 2 passes it across the chest below the chin.

## Bridges

`claude/studio/asw-bridges.json`. Quoted, not run. Spent: $0.00.
