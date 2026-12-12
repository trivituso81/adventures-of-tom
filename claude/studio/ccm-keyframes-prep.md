# ccm keyframes prep (Deedee, Registered Nut, Cherry-Cup Liquid Medicine, Skill 3, 7.0 s)

Tom's zip, 2026-12-11 20:04, processed alone in its own folder (one of four zips that night: tmb, ccm, wbt, asw, never mixed). Free prep only, $0.00 spent. Script: `tools/polish/rn4_prep.py ccm`. Card c-deedeekf1 (build deedeekf1g). Raw Gemini files are kept beside each PNG as `<name>-raw.jpeg`.

## Mapping (every picture looked at, never from the Gemini names)

| File | Gemini source | What it shows |
|---|---|---|
| ccm-A.png | `Gemini_Generated_Image_5d7y85d7y85d7y85.jpeg` | standing, three-quarter view, both hands hold a small flat white tray level at chest height with four small clear cups of red syrup on it, closed smile |
| ccm-Aopen.png | `Gemini_Generated_Image_lxpmuclxpmuclxpm.jpeg` | same pose and tray, mouth open mid-speech (only its mouth and jaw are used) |
| ccm-B.png | `Gemini_Generated_Image_5d7y85d7y85d7y85(1).jpeg` | same pose, the same tray held level and empty, closed smile |
| ccm-prop-cup.png | `Gemini_Generated_Image_lxpmuclxpmuclxpm(1).jpeg` | one clear plastic medicine cup with graduations (5 to 30 ml) full of red syrup, side view, no figure |

Count: 4 pictures in the zip, 4 named in the brief, 4 mapped. No spares.

## Scale and drift (flagged, not silent)

Every figure arrives at 720x1280 about 1,008 px tall, feet row 1207, feet x-centre 346.5: against the anchor (`art/raw/stage/studio-deedee-nurse-idle-grey.png`, top 337, feet 1097, 761 px, x-centre 360.0) that is **110 px too low, 13.5 px off centre and 1.32x too tall**, far past the 6 px limit. A shift cannot fix a size gap. The same step dmb took (0.7542, approved by Tom 12-11 18:29) was applied: ONE factor for the move, **0.7553** (anchor height over the median figure height), about each frame's feet, INTER_AREA, then a pure shift. Nothing redrawn. Say so if you want the stop instead.

| Frame | raw (top / feet / h / x) | shift after scale | after (top / feet / h / x) | aligned on |
|---|---|---|---|---|
| ccm-A | 201 / 1207 / 1007 / 346.5 | dx +13, dy -109 | 338 / 1097 / 760 / 360.0 | feet row and feet x-centre |
| ccm-B | 200 / 1207 / 1008 / 346.5 | dx +13, dy -110 | 336 / 1097 / 762 / 360.0 | feet row and feet x-centre |

## Mouth-only twins

- **ccm-Aopen** onto ccm-A: same scale and shift as the closed frame, registered on forehead and eyes (extra dx 0, dy 0, mean abs diff 1.699). Mask 5084 px, bbox x 301-393, y 526-592 (mouth, smile lines, chin), hard outer edge, 4 px inner feather. **Outside the mask it is pixel-identical to the closed frame (916,516 px, asserted).** The raw open picture differs outside the face box on 371 px; none of that is taken.

Zoom (closed, open registered, composite, mask): `claude/studio/ccm-mouth-zoom.jpg`.

## piccheck (`python3 -I tools/polish/piccheck.py <png> --anchor art/raw/stage/studio-deedee-nurse-idle-grey.png --feet 1097`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| ccm-A | PASS | PASS | PASS | 1097 | PASS |
| ccm-Aopen | PASS | PASS | PASS | 1097 | PASS |
| ccm-B | PASS | PASS | PASS | 1096 | PASS |

Props have no figure, so piccheck was not run on them; their corners are exactly #808080 (asserted). Side by side with the anchor (red = feet row 1097, cyan = anchor feet centre, yellow = anchor head top): `claude/studio/ccm-keyframes-sheet.jpg`.

## Flags for Tom's eye

- ccm-B: the empty tray sits at about the same height as in ccm-A, not visibly higher; eyes look at the viewer, not up. Bridge 2 ends on this picture.
- ccm-prop-cup carries painted numbers 5 to 30 and "ml": read letter by letter, correct. At game size they are a few pixels tall.

## Bridges

`claude/studio/ccm-bridges.json`. Quoted, not run. Spent: $0.00.
