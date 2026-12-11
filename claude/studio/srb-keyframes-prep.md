# srb keyframes prep (Grace, Stage Performer Skill 3, Showstopper Ringmaster Belt, 7.0 s)

Zip `ce62c25f-srb.zip`, 2026-12-11 (card c-srbkf1). Free prep only. Script: `tools/polish/srb_prep.py` (same method as fse and jhc, plus a chin cut for the mouth paste). Nothing paid, nothing uploaded or run on fal or Bria.

## Mapping (by eye)

| Keyframe | Gemini file | What it shows |
|---|---|---|
| srb-A | `Gemini_Generated_Image_825msu825msu825m.jpeg` | standing tall, bangle hand holds the pink paddle hairbrush at chest height below her chin, far arm swept out at shoulder height palm up, closed-lip smile |
| srb-Aopen | `Gemini_Generated_Image_srktfhsrktfhsrkt.jpeg` | same pose, mouth open speaking |
| srb-B | `Gemini_Generated_Image_825msu825msu825m(1).jpeg` | leaning back, chest and chin up, brush at chest height, far arm flung out wide, mouth open wide |
| srb-prop-spotlight | `Gemini_Generated_Image_825msu825msu825m(2).jpeg` | painted cone of warm golden light on grey, no person, no lamp |

All four are 1440x2560 (exact 2x to 720x1280), box-filter resized, PNG. Border grey (medians 118 to 129, up to 14 levels off the median) snapped to exact #808080.

## Anchor and alignment

Anchor `studio-grace-performer-idle-grey.jpeg` (1530x2720), read only. Raw after resize: top 325, feet row 1086, height 762, foot x-centre 362.5. The standing anchor in the repo (`gpf-idle.png`) is that picture after one uniform scale 0.9869 about its feet row and a shift of +7 x, +9 y; this run reproduces it with **0 differing pixels** and gives top 344, feet 1095, height 752, foot x-centre 369.5.

Raw A and B sit 9 px higher in the frame than the anchor (feet row 1086 against 1095) and 7 px further left in x (362.5 against 369.5), and A is 761 px tall against 752. That is exactly the anchor's own raw offset, so the same scale and shift (the anchor transform) is applied to every picture of the move first, then the +-6 px auto-shift on top. Read literally, the +-6 px limit alone would have stopped at the raw 9 px; I applied the anchor transform first, as jhc and fse did.

| Frame | Raw (top / feet / h / foot x) | After anchor transform | Residual auto-shift | Final (top / feet / h / foot x) |
|---|---|---|---|---|
| srb-A | 326 / 1086 / 761 / 362.5 | 345 / 1095 / 751 / 369.5 | dx 0, dy 0 | 345 / 1095 / 751 / 369.5 |
| srb-B | 338 / 1086 / 749 / 362.5 | 357 / 1095 / 739 / 369.5 | dx 0, dy 0 | 357 / 1095 / 739 / 369.5 |

Nothing exceeded 6 px (the residual shift is 0 on both) and nothing is broken. srb-B is 13 px shorter than 752 because she leans back (ponytail top 357); its feet row and foot x-centre are exactly the anchor's, so this is the pose, not misalignment. Figure extents: srb-A x 130 to 569, srb-B x 105 to 584, nothing near the 720 px edge.

## srb-Aopen: mouth only

Raw Aopen went through the same anchor transform, was registered on srb-A over the upper face (eyes, brows, nose, rows 430 to 540: dx 0, dy 0, mean abs diff 5.0), and then only the mouth was pasted onto srb-A: convex hull of the changes inside the box x 292-383, y 552-607, clipped 6 px inside srb-A's silhouette, 1,750 px, bbox x 307-371, y 562-599, hard outer edge, 4 px inner feather. Check: **1,732 pixels differ from srb-A, all inside the hull; 919,850 pixels outside it were compared and are byte-identical** (asserted in the script and re-checked on the saved PNGs). Eyes, brows, brush, hands and body are srb-A's.

Call made: the first version took the chin too (hull to row 623) and left a 2 px kink in the chin outline where the open picture's chin sits 2 to 4 px lower than srb-A's. Two tighter variants still kinked. The chin and jaw line now stay srb-A's, so the mouth opens without the chin dropping; at game size that is under 2 px. Zoom: `claude/studio/srb-mouth-zoom.jpg` (closed, composite, open original, hull outline). Side by side with the anchor and a feet line: `claude/studio/srb-keyframes-sheet.jpg`.

## srb-prop-spotlight

Re-prepped 12-11 11:26 at Tom's call (srbkf2): the soft outer fade of the cone is kept. Resize, then a continuous fade into #808080 instead of the hard snap: for border-connected pixels within 14 levels of the border grey (129), out = 128 + (raw - bg) x smoothstep((dev - 3) / 11), so deviation up to 3 levels is exactly #808080 and the fade reaches full strength by 14 with no step. Result: 505,426 px exactly #808080, all four corners and the whole border exactly #808080, largest step between neighbouring pixels 13 levels (was 20 at a hard edge), content bbox x 86-639, y 108-1126, ragged lower-left edge gone. Looked at the picture: soft glowing cone, no halo ring. piccheck: ghost PASS, bg PASS, feet FAIL as before (not applicable, the cone has no feet). srb-A, srb-Aopen and srb-B were rerun in the same pass and are byte-identical to the committed files. The same file is reused by the Capstone tte.

## piccheck (`--anchor gpf-idle.png --feet 1095`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| srb-A | PASS | PASS | PASS | 1095 | PASS |
| srb-Aopen | PASS | PASS | PASS | 1095 | PASS |
| srb-B | PASS | PASS | PASS | 1095 | PASS |
| srb-prop-spotlight | PASS | PASS | FAIL | 1072 | FAIL (not applicable) |

The prop's feet FAIL is not a defect: piccheck measures the lowest row of a figure, and the cone has no feet (its lowest glow row is 1072). Ghost and background pass. No stray specks outside the figure in A, Aopen or B.

## Staging flags

srb-A: the brush head is clearly below her chin. srb-B: the top of the brush head sits about level with her chin line and crosses the underside of the far arm; it does not cover the mouth. Not redrawn. A mouth swap needs the brush below the mouth: it is, in all three pictures.

## Bridges and cost

`claude/studio/srb-bridges.json`: B1 standing to A (0.0 to 0.6 s), B2 A to B (2.8 to 3.3 s), B3 B to standing (5.6 to 7.0 s); minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion disabled, first and last frame locked, one pass each. Prompts script-checked: zero left or right words, zero emotion words; the hand is "the bangle hand", the other arm "the far arm".

| Bridge | Clip | Window | Played at | fal estimate (exact) |
|---|---|---|---|---|
| B1 | 0.92 s | 0.6 s | 1.5x | $0.0736 |
| B2 | 0.92 s | 0.5 s | 1.8x | $0.0736 |
| B3 | 1.4 s | 1.4 s | 1.0x | $0.1120 |
| Total | | | | **$0.2592** |

Worst case if billed on delivered length (up to 0.7 s over): $0.4272. Alternative with B3 at the 0.92 s minimum (played at 0.66x): $0.2208. Call made: B3 at 1.4 s so it plays at normal speed.

Risks: B1 must invent the brush coming out from behind her back (the standing picture has empty hands); B2's lean must not lift the brush into her mouth; B3 must hide the brush behind her back and stand her back up to 752 px.

Run (srbkf2, 12-11): see the section below. Spent $0.2592 list ($0.25 in the ledger, which rounds to cents).

## Run 1 result (srbkf2)

Tom's Go (12-11 11:26): B3 stays at 1.4 s, srb-B kept as is, B1 run as planned, no Bria. Each bridge made once, seed 1, no retry.

| Bridge | Requested | Delivered | Size | Booked | Raw clip |
|---|---|---|---|---|---|
| B1 stand to srb-A | 0.92 s | 0.917 s (22 pictures at 24 fps) | 768x1344 | $0.0736 | `art/raw/clips/srb-bridge1-stand-A-t1.mp4` |
| B2 srb-A to srb-B | 0.92 s | 0.917 s (22) | 768x1344 | $0.0736 | `art/raw/clips/srb-bridge2-A-B-t1.mp4` |
| B3 srb-B to stand | 1.4 s | 1.625 s (39) | 768x1344 | $0.112 | `art/raw/clips/srb-bridge3-B-stand-t1.mp4` |

How a video maps back to the 720x1280 frame (a finding, for the matte step): the model scales the 720x1280 picture uniformly to 768 wide and centre-crops 10 rows off the top and bottom (1344 tall). To get back, scale each frame to 720x1260 and pad 10 rows top and bottom. Done that way the figure matches its keyframe within 1 px (feet row 1096 against 1095, x 252 to 569 against 251 to 568). A straight stretch to 720x1280 puts the feet 9 px low; do not do that. The video background is grey 123, not 128, which the matte removes; figure pixels differ from the keyframe by about 8 levels, a uniform darker tint.

Feet: bottom row 1096 on every frame of all three clips and feet x-centre 369.5 to 370.0, so her feet stay planted.

Frame sheets: `claude/studio/srb-bridge1-t1-strip.jpg`, `srb-bridge2-t1-strip.jpg`, `srb-bridge3-t1-strip.jpg`.

What the frames show (Claude's look, Tom's eye decides):

| Bridge | Frames | What happens |
|---|---|---|
| B1 | 1 to 4 (0 to 0.12 s) | she stands, a pink tip appears at the bangle hand beside the hip (the brush comes out from behind her back; it is not there in picture 1) |
| B1 | 5 to 8 (0.17 to 0.29 s) | eyes close, the far arm sweeps out, the brush swings across the front of the hip |
| B1 | 9 to 12 (0.33 to 0.46 s) | the brush reaches chest height, the far hand comes up to about chin height (a little above the shoulder), palm up |
| B1 | 13 to 22 | the far arm settles to shoulder height, the pose of srb-A, held, eyes open, mouth closed |
| B2 | 1 to 2 | holds srb-A |
| B2 | 3 to 7 (0.08 to 0.25 s) | an unasked wind-up: the far arm bends to a raised fist beside her head, the brush comes in across her chest with its bristle end up beside her chin (not at her mouth), eyes shut in a grin |
| B2 | 8 to 10 (0.29 to 0.38 s) | the far arm flings out wide, the head tips back, the mouth opens wide |
| B2 | 11 to 22 | holds srb-B almost still (0.5 s of hold) |
| B3 | 1 to 14 (0 to 0.54 s) | holds srb-B, slight settle only |
| B3 | 15 to 18 (0.58 to 0.71 s) | the brush sinks from chest height to the hip, the far arm starts to lower |
| B3 | 19 to 22 (0.75 to 0.88 s) | the brush goes behind the hip (a pink edge at the bangle hand at 19 and 20, gone at 21), eyes closed, mouth closed |
| B3 | 23 to 24 | the bangle hand rests on the hip, an unasked pose for about 0.1 s |
| B3 | 25 to 39 | arms down, eyes open, standing; no brush in either hand; same size and place as gpf-idle (top 345, feet 1096, height 751 against 752) |

Stop conditions from srb-bridges.json: none hit. B1 shows one brush, no hand at the mouth, and the far hand reaches chin height for about 0.2 s at its peak before settling to shoulder height (flagged, not a stop). B2 never lifts the brush into her mouth. B3 hides the brush and stands her back up.

Eyes close mid-motion on all three bridges (B1 pictures 5 to 8, B2 3 to 7, B3 19 to 24), as on the fse bridges. Not asked for; the keyframes have open eyes.

Timing for the bake (free, the bake trims and speeds): B1 reaches the srb-A pose by about picture 12 (0.46 s) and holds, so it fits its 0.6 s window at about 1x with the hold trimmed. B2's motion is pictures 1 to 10 (0.38 s) then holds, so it fits 0.5 s at 1x with the hold trimmed. B3 holds srb-B for 14 pictures (0.54 s) before it moves and holds standing for the last 14, and it delivered 1.625 s against a 1.4 s window: drop the leading hold (srb-B is held 3.3 to 5.6 s anyway) so the motion plays at 1.0x. Nothing was matted. Bria matte quote, not run, below.

Bria v3 quote, not run (same prices fse used): three video mattes, 0.917 + 0.917 + 1.625 = 3.459 s at $0.05 a second, about $0.173; three stills (srb-A, srb-Aopen, srb-B; gpf-idle is already matted for the other moves) at about $0.0175 each, about $0.05. Total about $0.23, so a cap of $0.25. Nothing more is spent until Tom says Go. A retry of one bridge is $0.0736 (B3 $0.112).

## Run 2 result (srbkf3, 12-11): matte, bake, wire

Tom 12-11 11:50 on t-srbbridge-qa: "Bridges OK: matte all three, up to $0.25." Free trims first (ffmpeg, no audio, 24 fps) so Bria billed only the kept seconds: B1 pictures 0 to 14 (15, 0.625 s), B2 pictures 0 to 11 (12, 0.5 s), B3 pictures 13 to 38 (26, 1.083 s; its leading 0.54 s hold of srb-B dropped). Trims are in art/raw/keyframes/grace-stage-performer/bridges/ with their mattes (`<trim>-matte.webm`). Bria v3 ran once each: 2.208 s at $0.05 a second, $0.11 booked ($0.025, $0.0313, $0.0542 before rounding), move total $0.36, under the $0.25 cap for this step and the $2 alert. No stills were matted: the holds are pictures of the matted bridges (last picture of B1 for A, last picture of B2 for B), the A mouth swap is `mouthpaste.paste_mouth` from srb-Aopen.png and srb-A.png (scale 1.070, match 0.977).

Mapping kept: the whole 768 x 1344 frame is baked, so the 720 x 1260 plus 10 rows top and bottom rule holds (feet on row 1095 as in the keyframes).

Claude's look at the keyed frames (Tom's eye decides): the ponytail, both hands, the slippers and the brush are whole and no halo shows on B1, B2 or B3; the A open-mouth copy shows no seam at the cheek. Parts and timeline (srb_wire.py): intro 0.0 to 0.6 (1.0417x), A held on two stills with the line from 0.7 and nine mouth windows (0.6 to 2.8), turn 2.8 to 3.3 (1.0x), B held 3.3 to 5.6 (14 identical pictures at 0.2535x, mouth open), lower 5.6 to 7.0 (34 pictures, 1.0121x). Game-drawn: dim 3.2 to 4.9; two soft cones sweep foe_0 to foe_2 and back 3.3 to 3.9 and a lit cone settles on every monster to 4.9; hit at 3.9 on every monster (ding, shake, glow, squash, painted gold rings); the rules add damage, Dazzled and the pull of 15. The spotlight prop is a derived light copy (srb-prop-spotlight-light.png: alpha = cone brightness, colour = the light, faintest 16 percent off, 0.55 strength) so the additive blend keeps Tom's soft fade; Tom's own PNG is unchanged. First light at full strength burned a light monster to white and hid the cone, so it was cut to 0.55 before the recording kept here.

Recordings (real time, 951 x 648, no sound): claude/studio/srb-fight-big-951x648.mp4, srb-fight-trio-951x648.mp4 and srb-fight-beats-sheet.jpg. The trio's back-row Skeeter Swarm is not lit or hit because the rules target the front row (`foe_row`). Not done: no critic round, no Ivy recording (the two lines are read by the computer voice).

## Locked (srbkf4, 12-11)

Tom 12-11 12:24 on t-srbwatch: All good. The move file is marked finished (rev 1, build srbkf4). His Vibe note: Grace's idle is the pink-shirt clip at 0.0 s and 7.5 s, so she changes outfit at the start and end of every Stage Performer move until the Vibe has its own idle (card c-gstopen). No new spend; the move total is $0.36.
