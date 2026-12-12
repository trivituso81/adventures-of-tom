# wbt keyframes prep (Deedee, Registered Nut, Warm-Blanket Triage Ward, Skill 4, 7.0 s)

Tom's zip, 2026-12-11 20:04, processed alone in its own folder (one of four zips that night: tmb, ccm, wbt, asw, never mixed). Free prep only, $0.00 spent. Script: `tools/polish/rn4_prep.py wbt`. Card c-deedeekf1 (build deedeekf1g). Raw Gemini files are kept beside each PNG as `<name>-raw.jpeg`.

## Mapping (every picture looked at, never from the Gemini names)

| File | Gemini source | What it shows |
|---|---|---|
| wbt-A.png | `Gemini_Generated_Image_6ivspr6ivspr6ivs.jpeg` | standing, both hands hold a stack of two folded white waffle-weave blankets with a blue stripe at chest height, closed smile |
| wbt-Aopen.png | `Gemini_Generated_Image_95en0995en0995en.jpeg` | same pose and stack, mouth open mid-speech (only its mouth and jaw are used) |
| wbt-B.png | `Gemini_Generated_Image_6ivspr6ivspr6ivs(1).jpeg` | both empty hands open in front of her at chest height, palms up, reaching toward the side she faces; closed smile |
| wbt-prop-folded.png | `Gemini_Generated_Image_95en0995en0995en(1).jpeg` | folded white waffle-weave blanket with a thin blue stripe, no figure |
| wbt-prop-wrap.png | `Gemini_Generated_Image_95en0995en0995en(2).jpeg` | the same blanket wrapped into an open soft tube seen from the front, no figure |

Count: 5 pictures in the zip, 5 named in the brief, 5 mapped. No spares.

## Scale and drift (flagged, not silent)

Every figure arrives at 720x1280 about 1,008 px tall, feet row 1207, feet x-centre 346.5: against the anchor (`art/raw/stage/studio-deedee-nurse-idle-grey.png`, top 337, feet 1097, 761 px, x-centre 360.0) that is **110 px too low, 13.5 px off centre and 1.32x too tall**, far past the 6 px limit. A shift cannot fix a size gap. The same step dmb took (0.7542, approved by Tom 12-11 18:29) was applied: ONE factor for the move, **0.755** (anchor height over the median figure height), about each frame's feet, INTER_AREA, then a pure shift. Nothing redrawn. Say so if you want the stop instead.

| Frame | raw (top / feet / h / x) | shift after scale | after (top / feet / h / x) | aligned on |
|---|---|---|---|---|
| wbt-A | 200 / 1207 / 1008 / 346.5 | dx +13, dy -110 | 337 / 1097 / 761 / 360.0 | feet row and feet x-centre |
| wbt-B | 200 / 1207 / 1008 / 346.5 | dx +13, dy -110 | 337 / 1097 / 761 / 360.0 | feet row and feet x-centre |

## Mouth-only twins

- **wbt-Aopen** onto wbt-A: same scale and shift as the closed frame, registered on forehead and eyes (extra dx 0, dy 0, mean abs diff 1.617). Mask 7044 px, bbox x 300-414, y 520-601 (mouth, smile lines, chin), hard outer edge, 4 px inner feather. **Outside the mask it is pixel-identical to the closed frame (914,556 px, asserted).** The raw open picture differs outside the face box on 1,433 px; none of that is taken.

Zoom (closed, open registered, composite, mask): `claude/studio/wbt-mouth-zoom.jpg`.

## piccheck (`python3 -I tools/polish/piccheck.py <png> --anchor art/raw/stage/studio-deedee-nurse-idle-grey.png --feet 1097`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| wbt-A | PASS | PASS | PASS | 1096 | PASS |
| wbt-Aopen | PASS | PASS | PASS | 1096 | PASS |
| wbt-B | PASS | PASS | PASS | 1096 | PASS |

Props have no figure, so piccheck was not run on them; their corners are exactly #808080 (asserted). Side by side with the anchor (red = feet row 1097, cyan = anchor feet centre, yellow = anchor head top): `claude/studio/wbt-keyframes-sheet.jpg`.

## Flags for Tom's eye

- wbt-prop-folded reads as two folded layers stacked (the same look as the stack in wbt-A); the brief said one folded blanket. Kept: it matches what leaves her hands.
- wbt-B: the lean back is slight to none in the picture; her feet and height match the anchor exactly.
- Line: the zip says "Bundle up! Warm beats cold." (1.6 s); the brief of 12-11 says "Bundle up!" (0.8 s). Not wired yet; the wiring session uses the zip line unless you say otherwise.

## Bridges

`claude/studio/wbt-bridges.json`. Quoted, not run. Spent: $0.00.
