# tmb keyframes prep (Deedee, Registered Nut, To the Moon & Back, Capstone, 1.5 s banner then 10.0 s)

Tom's zip, 2026-12-11 20:04, processed alone in its own folder (one of four zips that night: tmb, ccm, wbt, asw, never mixed). Free prep only, $0.00 spent. Script: `tools/polish/rn4_prep.py tmb`. Card c-deedeekf1 (build deedeekf1g). Raw Gemini files are kept beside each PNG as `<name>-raw.jpeg`.

## Mapping (every picture looked at, never from the Gemini names)

| File | Gemini source | What it shows |
|---|---|---|
| tmb-A.png | `Gemini_Generated_Image_h0kc2h0kc2h0kc2h.jpeg` | standing, both arms open out to the sides at chest height, elbows soft, palms up and empty, eyes on the viewer, closed smile |
| tmb-Aopen.png | `Gemini_Generated_Image_umkx04umkx04umkx.jpeg` | same open-arms pose, mouth open in a smile (only its mouth and jaw are used) |
| tmb-B.png | `Gemini_Generated_Image_h0kc2h0kc2h0kc2h(1).jpeg` | both hands flat over the middle of her chest, one over the other, well below the chin; eyes closed, closed smile |
| tmb-Bopen.png | `Gemini_Generated_Image_umkx04umkx04umkx(1).jpeg` | same hands-on-chest pose, eyes closed, mouth wide open (only its mouth and jaw are used) |
| tmb-C.png | `Gemini_Generated_Image_h0kc2h0kc2h0kc2h(2).jpeg` | standing straight, both hands clasped in front of her chest well below the chin, eyes open on the viewer, closed smile |
| tmb-prop-moon.png | `Gemini_Generated_Image_i9dcv7i9dcv7i9dc.jpeg` | glowing golden-white full moon with painted craters, no figure |
| tmb-prop-wave.png | `Gemini_Generated_Image_i9dcv7i9dcv7i9dc(1).jpeg` | low rolling wave of translucent golden light, curling crest at one end, no figure |
| tmb-prop-beam.png | `Gemini_Generated_Image_i9dcv7i9dcv7i9dc(2).jpeg` | soft vertical column of pale golden-white light, no figure |

Count: 8 pictures in the zip, 8 named in the brief, 8 mapped. No spares.

## Scale and drift (flagged, not silent)

Every figure arrives at 720x1280 about 1,008 px tall, feet row 1207, feet x-centre 346.5: against the anchor (`art/raw/stage/studio-deedee-nurse-idle-grey.png`, top 337, feet 1097, 761 px, x-centre 360.0) that is **110 px too low, 13.5 px off centre and 1.32x too tall**, far past the 6 px limit. A shift cannot fix a size gap. The same step dmb took (0.7542, approved by Tom 12-11 18:29) was applied: ONE factor for the move, **0.755** (anchor height over the median figure height), about each frame's feet, INTER_AREA, then a pure shift. Nothing redrawn. Say so if you want the stop instead.

| Frame | raw (top / feet / h / x) | shift after scale | after (top / feet / h / x) | aligned on |
|---|---|---|---|---|
| tmb-A | 200 / 1207 / 1008 / 346.5 | dx +13, dy -109 | 338 / 1097 / 760 / 360.0 | feet row and feet x-centre |
| tmb-B | 199 / 1207 / 1009 / 346.5 | dx +13, dy -109 | 338 / 1097 / 760 / 360.0 | feet row and feet x-centre |
| tmb-C | 200 / 1207 / 1008 / 346.5 | dx +13, dy -109 | 338 / 1097 / 760 / 360.0 | feet row and feet x-centre |

## Mouth-only twins

- **tmb-Aopen** onto tmb-A: same scale and shift as the closed frame, registered on forehead and eyes (extra dx 0, dy 0, mean abs diff 1.016). Mask 5997 px, bbox x 301-403, y 522-593 (mouth, smile lines, chin), hard outer edge, 4 px inner feather. **Outside the mask it is pixel-identical to the closed frame (915,603 px, asserted).** The raw open picture differs outside the face box on 0 px; none of that is taken.
- **tmb-Bopen** onto tmb-B: same scale and shift as the closed frame, registered on forehead and eyes (extra dx 0, dy 0, mean abs diff 0.546). Mask 5589 px, bbox x 303-416, y 530-595 (mouth, smile lines, chin), hard outer edge, 4 px inner feather. **Outside the mask it is pixel-identical to the closed frame (916,011 px, asserted).** The raw open picture differs outside the face box on 0 px; none of that is taken.

Zoom (closed, open registered, composite, mask): `claude/studio/tmb-mouth-zoom.jpg`.

## piccheck (`python3 -I tools/polish/piccheck.py <png> --anchor art/raw/stage/studio-deedee-nurse-idle-grey.png --feet 1097`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| tmb-A | PASS | PASS | PASS | 1097 | PASS |
| tmb-Aopen | PASS | PASS | PASS | 1097 | PASS |
| tmb-B | PASS | PASS | PASS | 1097 | PASS |
| tmb-Bopen | PASS | PASS | PASS | 1097 | PASS |
| tmb-C | PASS | PASS | PASS | 1097 | PASS |

Props have no figure, so piccheck was not run on them; their corners are exactly #808080 (asserted). Side by side with the anchor (red = feet row 1097, cyan = anchor feet centre, yellow = anchor head top): `claude/studio/tmb-keyframes-sheet.jpg`.

## Flags for Tom's eye

- tmb-A: the arms open out to the SIDES at chest height and her eyes look at the viewer; the brief asked for arms forward and upward at shoulder height with eyes up. Bridge 1 is worded to this picture (the last frame decides), not to the brief.
- tmb-Aopen and tmb-Bopen come from a different Gemini set than their closed frames; their upper faces register at 1.02 and 0.55 mean difference and nothing outside the face box differs, so only the mouth was taken.

## Bridges

`claude/studio/tmb-bridges.json`. Quoted, not run. Spent: $0.00.
