# Batch 01: Tom's Frequent Flier Skill 3, Skill 4 and Capstone (card c-studiobatch1)

Process: claude/animation-studio.md. Route: the API (section 7), one board button per step, docs/STUDIO_API.md. This record is written as the batch runs.

Status: all five steps done 2026-12-04 23:3x. Plan approved 21:49, pictures 21:56, smug remake 22:35, clips 22:46, matte 23:15. Three wiring cards (c-suitedoor1, c-flightcancel1, c-milertransfer1) are in Up next. Nothing in the game changed yet.

## 1. The plan (as approved)

Common to all three: Tom, the anchor `art/raw/stage/studio-tom-idle-grey.png` (feet row 1101, 770 px tall), seed 1, H3 Max 768P, hand names "the forward arm, the one without the wristwatch" and "the wristwatch arm". No move runs in or home: Tom stays on his home spot and the game slides the set pieces in, so the 1.05 s of running is in no plan. Every plan adds to its length exactly.

### Names and spoken lines (proposals; none is in data/lines.js, none ships until Tom approves it)

| Move | Line found | Line | Whose wording | Length |
|---|---|---|---|---|
| Suite Door Slide (`suite_door_slide`) | none | "Go away." said just before the doors close; the close is a quick motion (Tom 12-04 21:15 and 21:23) | Tom's | 3 syllables, 0.9 s |
| Flight Canceled (was Gate-Podium Mic Change, `gate_podium_mic_change`; Tom 12-04 21:27: "way too ambiguous", "Tom announces your flight is canceled") | none | "Your flight is canceled. Enjoy the terminal." | my draft, snarkier at his request | 11 syllables, 3.1 s |
| Million-Miler Transfer (was Widebody Flyover, `tarmac_porsche_transfer`) | none for this move | "Million Miler coming through." | Tom's own | 7 syllables, 2.0 s |

The ids, file names and kit keys stay as they are. Only display names change, at wiring.

### Move 1: Suite Door Slide, Skill 3, 7.00 s, type 3

| # | State | Sec | What plays | Game draws |
|---|---|---|---|---|
| 1 | Run in | 0 | none, he stays home | |
| 2 | Stance | 1.30 | clip 1 anchor to A: both arms swing out wide, like opening doors | nothing |
| 3 | Spoken line | 1.50 | hold on A: 0.3 s beat, "Go away." (0.9 s, A and A_talk swapped, ends closed), 0.3 s beat | nothing |
| 4 | Action | 0.50 | clip 2 A to B, quick (about 1.4x): hands slam together, head tips in a nod | doors slide shut, `ding`, DO NOT DISTURB |
| 4b | Doors shut | 2.10 | hold on B, mouth closed | doors stay; a hit aimed at the family lands on Tom |
| 5 | Recovery | 1.60 | clip 2 backward 0.90 s, then clip 1 backward 0.70 s (both end on exact pictures) | doors open |
| 6 | Run home | 0 | none | |
| | Total | 7.00 | | |

### Move 2: Flight Canceled, Skill 4, 7.00 s, type 3

What it is: Tom makes a gate announcement as an attack. Nothing is thrown. What hits is the noise of the announcement (the game's damage word is Racket). Spec v12.1 effects stay: standard Racket on an enemy row, strip 1 buff from each monster hit (their plans are canceled), pull one back-row monster to the front (called up to the desk).

| # | State | Sec | What plays | Game draws |
|---|---|---|---|---|
| 1 | Run in | 0 | none | |
| 2 | Stance | 1.00 | clip 1 anchor to A: forward fist rises to his mouth, a throat clear | podium slides in |
| 3 | Action | 1.30 | clip 2 A to B: both arms cross in front of his chest in an X, the cancel sign | split-flap board flips to CANCELED |
| 4 | Spoken line | 3.10 | hold on B, mouth swap while the line plays; the announcement booms on "terminal" (about 5.2 s on the move clock): the row is blasted back, loses a buff, one back monster is pulled forward | the board stays CANCELED |
| 5 | Recovery | 1.60 | clip 3 B to anchor: arms come down, he straightens | podium slides out |
| 6 | Run home | 0 | none | |
| | Total | 7.00 | | |

### Move 3: Million-Miler Transfer (was Widebody Flyover; id `tarmac_porsche_transfer` stays), Capstone, 1 s banner then 10.00 s, type 4

Tom's own design (12-04 21:38, after he rejected the jet, then the Porsche alone, then my status rebuild): Tom backs away off screen to the right. A Porsche comes from the distance in the background, swerves round and stops, and nothing has hit the monsters yet. A private staircase with a red carpet comes in from the left behind the monsters and hits them as its steps come down. Then the carpet rolls out, and Tom gets out of the car with his aviator glasses on and says "Million Miler coming through." The VIP arrival is the status: private stairs, red carpet, the car at the plane's foot. Effects unchanged: heavy Racket on all (the staircase hit), strip 1 buff from each, every attack aimed at his family has to aim at Tom for 2 turns (after the line the monsters turn on him).

| # | State | Sec | What plays | Game draws |
|---|---|---|---|---|
| 1 | Back away | 0.80 | no clip: the game slides his idle video off screen to the right (the dodge slide) | dim, gold light |
| 2 | Car arrives | 1.80 | none (he is off screen; the glasses go on here, unseen) | the Porsche comes from the far background, swerves round, stops. No hit. |
| 3 | Stairs | 1.20 | none | private stairs slide in from the left behind the monsters, the steps come down on them: flash, shake, heavy hit, each monster loses a buff (about 3.6 s) |
| 4 | Carpet | 1.00 | none | the red carpet rolls out from the stairs to the car, the car door opens (a second car picture) |
| 5 | Gets out | 1.30 | clip 1 A to B: he steps out of the car and pushes the aviators up his nose with the forward hand | |
| 6 | Spoken line | 3.10 | hold on B, mouth swap for "Million Miler coming through." (2.0 s) | the monsters turn on him |
| 7 | Recovery | 0.80 | clip 2 B to A: hand lowers | dim out, white flash 0.15 s hides the cut to idle at home |
| | Body in all | 2.90 | slide 0.8, clip 1 1.3, clip 2 0.8 | |
| | Total | 10.00 | | |

Stage art for the wiring card (Art Library, not studio pictures): the Porsche exists (side view); the door-open picture of it, the private stairs and the red carpet are new, and a three-quarter front picture of the car is needed if the side picture does not read as coming from the distance. If the car art cannot show him stepping out convincingly, the wiring play is where Tom judges it. The banner (1.0 s, his bust) is the engine's. The old jet, wands, runway lights and glare art is purged at wiring.

### Pictures (Nano Banana 2.1 edit, 1K, seed 1; Claude fits and region-pastes each one after the pull)

| Job | Name | Edited from | Change |
|---|---|---|---|
| 1 | studio-tom-sds-A | anchor | Both arms stretched out wide to his sides at chest height, elbows slightly bent, palms forward toward the left edge, fingers together, hands empty. |
| 2 | studio-tom-sds-B | 1 | Both hands pressed flat together in front of his chest, fingers up, elbows bent close to his body. Head tipped forward a little in a small nod, eyes open looking straight ahead, lips closed. |
| 3 | studio-tom-sds-Atalk | 1 | Mouth open in a relaxed oval, as if mid-word. Nothing else. |
| 4 | studio-tom-fcx-A | anchor | The forward hand raised in a loose fist just in front of his mouth, elbow bent. The wristwatch arm hangs at his side. Chin lifted a little, eyes open looking straight ahead, brows level. |
| 5 | studio-tom-fcx-B | 4 | Both forearms crossed in front of his chest in an X, fists near the opposite shoulders. Chin lifted a little, eyes open looking straight ahead, lips closed in a straight line. |
| 6 | studio-tom-fcx-Btalk | 5 | Mouth open in a relaxed oval, as if mid-word. Nothing else. |
| 7 | studio-tom-mmt-A | anchor | Dark aviator sunglasses on his face. Both arms hang relaxed at his sides. Chin lifted a little, lips closed in a straight line. |
| 8 | studio-tom-mmt-B | 7 | The forward hand raised to his face with one finger on the bridge of the aviators, as if pushing them up. The wristwatch arm hangs at his side. Chin lifted a little, lips closed in a straight line. |
| 9 | studio-tom-mmt-Btalk | 8 | Mouth open in a relaxed oval, as if mid-word. Nothing else. |

Every picture also carries: "His legs, feet, clothes and the flat grey background stay exactly as they are, with no shadow." No arm goes above his head (Tom 12-04: arms overhead looked distorted on the big head).

### Clips (H3 Max, 768P, seed 1, prompt expansion off, first and last frame locked; raw 1.5 s each, made about 1.63 s)

| # | Name | First | Last | On screen | Motion in one line |
|---|---|---|---|---|---|
| 1 | studio-tom-sds-open | anchor | sds-A | 1.30 | arms swing out to his sides |
| 2 | studio-tom-sds-slide | sds-A | sds-B | 0.50 forward, 0.90 backward | both hands slam together fast, head tips in a nod |
| 3 | studio-tom-fcx-ahem | anchor | fcx-A | 1.00 | forward fist rises to his mouth |
| 4 | studio-tom-fcx-cross | fcx-A | fcx-B | 1.30 | both forearms cross into an X |
| 5 | studio-tom-fcx-settle | fcx-B | anchor | 1.60 | arms lower, he straightens |
| 6 | studio-tom-mmt-out | mmt-A | mmt-B | 1.30 | one step forward, the forward hand rises and pushes the aviators up |
| 7 | studio-tom-mmt-lower | mmt-B | mmt-A | 0.80 | the hand lowers, he stands relaxed |

### Cost (studiocheck.estimate; fal reports no charge, so these are estimates)

| Move | Pictures | Clips | Matte | Planned | Most it can cost |
|---|---|---|---|---|---|
| Suite Door Slide | $0.12 | $0.24 | $0.42 | $0.78 | $1.09 |
| Flight Canceled | $0.12 | $0.36 | $0.63 | $1.11 | $1.57 |
| Million-Miler Transfer | $0.12 | $0.24 | $0.42 | $0.78 | $1.09 |
| Batch | $0.36 | $0.84 | $1.47 | $2.67 | $3.75 |

## 2. Jobs, links and charges

Step 2, pictures. Action run https://github.com/trivituso81/adventures-of-tom/actions/runs/47486275343, Tom's taps 21:55, all nine made, none failed, $0.36 booked (an estimate: fal reports no charge). Tom's pastes: 0 (one two-tap button).

| Job | Name | Made from | Link | Seed | Booked |
|---|---|---|---|---|---|
| 1 | studio-tom-sds-A | anchor | https://v3b.fal.media/files/b/0ab52a58/PXQ6xzFbVRJ7hAc0B6pl-_9q2ybCDx.png | 1 | $0.04 |
| 2 | studio-tom-sds-B | job 1 | https://v3b.fal.media/files/b/0ab52a5b/GJs6S8VZqPhoJNHUWm9u3_m0qcqprI.png | 1 | $0.04 |
| 3 | studio-tom-sds-Atalk | job 1 | https://v3b.fal.media/files/b/0ab52a5d/R-3TqoCh-c8esfYAwRUjV_PVPDdd2E.png | 1 | $0.04 |
| 4 | studio-tom-fcx-A | anchor | https://v3b.fal.media/files/b/0ab52a5f/2SU1qjXDB8kxkdACSb8mT_5vcgcFS8.png | 1 | $0.04 |
| 5 | studio-tom-fcx-B | job 4 | https://v3b.fal.media/files/b/0ab52a62/ftei3pAu5ypGatvUJG1Q0_uN6tBVF0.png | 1 | $0.04 |
| 6 | studio-tom-fcx-Btalk | job 5 | https://v3b.fal.media/files/b/0ab52a64/Q21Jivm7hVgskRB-9TL6__kgOaHmj2.png | 1 | $0.04 |
| 7 | studio-tom-mmt-A | anchor | https://v3b.fal.media/files/b/0ab52a66/NzCnY7_2Kko0YfUt5w_U5_pNBRFIqX.png | 1 | $0.04 |
| 8 | studio-tom-mmt-B | job 7 | https://v3b.fal.media/files/b/0ab52a68/ZosCQfNURgLSlEjZng9e0_EiYbif1y.png | 1 | $0.04 |
| 9 | studio-tom-mmt-Btalk | job 8 | https://v3b.fal.media/files/b/0ab52a6b/BmZsdErhTs79wP_GAFYPS_bpwfx2Ls.png | 1 | $0.04 |

### Fit and checks (Claude, free, 2026-12-04)

Each raw picture is 768x1376. Fit: scaled by 1280/1376 and centred on a 720x1280 #808080 canvas; alignment search found shift 0,0 for all nine; feet row 1102 in all nine (anchor 1102). Region paste: rows 900 and below (legs, shoes, lower hands) come from the source picture exactly (difference 0 in the B and talk pictures; at most 10 levels on the A pictures where grey pixels at the figure's edge were set to flat 128); above row 900 only the changed region (difference above 28, closed and widened) is new. The three talk pictures are the B picture with only a feathered mouth box (about x 285 to 420, y 495 to 600) taken from the generated talk picture, which is how they will be used. Background set to flat 128 everywhere it connects to the border (the generator's background was 126 to 127 with faint ghost bands where arms had been).

Looked at (3x face crops against the anchor and the pilot's pictures):

| Picture | What is drawn | Flag |
|---|---|---|
| sds-A | Both arms straight out to his sides at chest height, palms forward, fingers together, hands empty, watch on the far arm. Head turned left like the anchor, eyes looking left, small smile. | none |
| sds-B | Palms pressed together at the chest, fingers up. Head turned toward the camera, eyes looking at the viewer, small closed smile. | head angle differs from sds-A and the anchor |
| sds-Atalk | Mouth open in an oval, eyes and head as sds-A. | none |
| fcx-A | Forward fist at his mouth, the knuckles against the lower lip; the watch arm hangs. Head turned toward the camera, eyes at the viewer. | head angle; the lips under the fist show a slightly open mouth |
| fcx-B | Forearms crossed in an X, fists at the shoulders, watch visible. Head toward the camera, brows level, lips closed. | head angle |
| fcx-Btalk | As fcx-B with the mouth open. | head angle (as fcx-B) |
| mmt-A | Dark aviators on, arms at his sides, lips closed. Head toward the camera. | head angle |
| mmt-B | Forward hand up, index finger on the bridge of the aviators; the hand overlaps the near cheek. Head toward the camera, lips closed. | head angle |
| mmt-Btalk | As mmt-B with the mouth open. | head angle (as mmt-B) |

Cause found: the plan's words "eyes looking straight ahead" and "chin lifted a little" read as "at the camera" for 7 of the 9 pictures (the pilot's B kept the head turned left). sds-A, with no head words, kept the anchor's head angle.

### Step 2b: faces remade (Tom 12-04 22:12)

Tom passed the nine pictures at 22:08 ("go"), filed them, wrote clip jobs 10 to 16 and the clips card; at 22:12, before any clip tap: "im just a little worried he doesnt look smug enough. his face looks so unexpressive in most of these". Faces belong to the pictures (section 3), so the clips card was retired unpaid and the nine pictures are remade as jobs 17 to 25 (names end -t2, the first nine stay in the repo until Tom picks). One change: the expression words are now "a smug look: one eyebrow raised, eyes half-lidded, the corner of his mouth pulled up in a closed-lip smirk" (fcx-A, with the fist over the mouth: half-lidded eyes, one eyebrow raised, lips closed). The old "brows level", "lips closed in a straight line" and "eyes open" are gone; the head words ("chin lifted a little", "looking straight ahead") are kept so the head angle can be compared. The three talk pictures keep their words (mouth only). Clip jobs 10 to 16 now point at the -t2 pictures. $0.36 planned, cap $0.45.


Made 2026-12-04 22:3x by the studio-gen Action (run 47489379129), nine of nine made, none failed, $0.36 booked, Tom's pastes 0.

| Job | Name | Link | Seed | Booked |
|---|---|---|---|---|
| 17 | studio-tom-sds-A-t2 | https://v3b.fal.media/files/b/0ab52b30/4JJsJeCBqI_kCc-Njm30V_7ke9EcHl.png | 1 | $0.04 |
| 18 | studio-tom-sds-B-t2 | https://v3b.fal.media/files/b/0ab52b33/eQd58me8QW2daH8yLVqzc_xPkI7506.png | 1 | $0.04 |
| 19 | studio-tom-sds-Atalk-t2 | https://v3b.fal.media/files/b/0ab52b35/5siztPjX74q6ghN-9G-T1_C16ilRMh.png | 1 | $0.04 |
| 20 | studio-tom-fcx-A-t2 | https://v3b.fal.media/files/b/0ab52b37/Q94M97gaKNVazcYzmd5OR_FrtoTC7K.png | 1 | $0.04 |
| 21 | studio-tom-fcx-B-t2 | https://v3b.fal.media/files/b/0ab52b3a/V4yqhxYSAcDIjH3gkkoTs_EofAqH23.png | 1 | $0.04 |
| 22 | studio-tom-fcx-Btalk-t2 | https://v3b.fal.media/files/b/0ab52b3c/B4jjlYFUlIq1kD1z1hsCw_CNcwIhkb.png | 1 | $0.04 |
| 23 | studio-tom-mmt-A-t2 | https://v3b.fal.media/files/b/0ab52b3e/jis8ncW4AuVcFgUFXk0po_cn3gSgmO.png | 1 | $0.04 |
| 24 | studio-tom-mmt-B-t2 | https://v3b.fal.media/files/b/0ab52b40/ZXqSScA4d2dL4VOocWz3d_DGF6A13B.png | 1 | $0.04 |
| 25 | studio-tom-mmt-Btalk-t2 | https://v3b.fal.media/files/b/0ab52b42/IKjVdogD_5l98OBOVTWLC_dHd6kV7Q.png | 1 | $0.04 |

Fitted the same way as the first set (shift 0,0 for all nine, feet row 1102, legs and shoes identical to the source picture in the B and talk pictures, talk pictures mouth-only, flat background). Looked at, 3x face crops against the first set: every face now has one eyebrow raised, half-lidded eyes and a closed-lip smirk (fcx-A: the fist covers the mouth, so only eyes and brow show it; in the mmt pictures the half-lidded eyes show through the aviator lenses). Poses are as before. Head angle: all nine heads are now turned toward the camera, including sds-A, which kept the anchor's left turn in the first set (the expression words changed it); the head words were kept on purpose so the angle could be compared. Pictures filed as `art/raw/stage/studio-tom-<move>-<state>-t2.png`; the first set stays until Tom picks.


### Step 3, clips (2026-12-04 22:46)

Tom tapped Make the clips on t-studiobatch1clips at 22:44 (one two-tap button, 0 pastes). Action run https://github.com/trivituso81/adventures-of-tom/actions/runs/47490466086, seven of seven made, none failed, $0.91 booked (an estimate: fal reports no charge; the plan said $0.84, each clip ran 1.625 s instead of 1.5). H3 Max, 768P, prompt expansion off, seed 1, first and last frame locked.

| Job | Name | First | Last | Link | Seed | Made | Booked |
|---|---|---|---|---|---|---|---|
| 10 | studio-tom-sds-open | anchor | sds-A-t2 | https://v3b.fal.media/files/b/0ab52b7c/Dpronrb0tY92r6qC6VuZ7_minimax-h3.mp4 | 1 | 1.625 s, 768x1344, 24 fps, 39 frames | $0.13 |
| 11 | studio-tom-sds-slide | sds-A-t2 | sds-B-t2 | https://v3b.fal.media/files/b/0ab52b7d/1jBjz41p6_s6zKnohm0u9_minimax-h3.mp4 | 1 | 1.625 s, 768x1344, 24 fps, 39 frames | $0.13 |
| 12 | studio-tom-fcx-ahem | anchor | fcx-A-t2 | https://v3b.fal.media/files/b/0ab52b7f/H_pYy7F-CBu9S2Bo32kAU_minimax-h3.mp4 | 1 | 1.625 s, 768x1344, 24 fps, 39 frames | $0.13 |
| 13 | studio-tom-fcx-cross | fcx-A-t2 | fcx-B-t2 | https://v3b.fal.media/files/b/0ab52b80/oHfjIzgIgT-HPGX00ks5x_minimax-h3.mp4 | 1 | 1.625 s, 768x1344, 24 fps, 39 frames | $0.13 |
| 14 | studio-tom-fcx-settle | fcx-B-t2 | anchor | https://v3b.fal.media/files/b/0ab52b81/Hg2RwbmMlfE3GiyD3ML3w_minimax-h3.mp4 | 1 | 1.625 s, 768x1344, 24 fps, 39 frames | $0.13 |
| 15 | studio-tom-mmt-out | mmt-A-t2 | mmt-B-t2 | https://v3b.fal.media/files/b/0ab52b82/yMxX7qOiY_eMuxkUMZfG7_minimax-h3.mp4 | 1 | 1.625 s, 768x1344, 24 fps, 39 frames | $0.13 |
| 16 | studio-tom-mmt-lower | mmt-B-t2 | mmt-A-t2 | https://v3b.fal.media/files/b/0ab52b84/aV3uBQGsJDxJ-nkVuE2kl_minimax-h3.mp4 | 1 | 1.625 s, 768x1344, 24 fps, 39 frames | $0.13 |

Measured (every frame extracted; the clip follows its first picture scaled to 768 wide and centre-cropped to 1344 high, which is how the pictures were mapped for the comparison):

| Measure | Result |
|---|---|
| First frame against the first picture, last frame against the last picture | outline overlap 0.946 to 0.951 for all 14 (compression and resampling; never exact), mean difference 4.4 to 4.8 levels, 0.4 to 0.7 percent of pixels differ by more than 40 |
| Feet row in every frame | 1163 to 1165 in clip space in all seven (the pictures' row 1102 maps to 1164): no drift |
| Figure top and height | head top moves up to 14 px in sds-open and 12 in fcx-settle (the head dips and returns), 2 to 8 px in the others |
| Background | 124 to 125 in every frame (the clips are 3 levels darker than the pictures' 128), noise 0.1 to 1.5 levels, no blotches |
| Joins that share a picture | outline overlap 0.957 (sds-open end to sds-slide start), 0.961 (fcx-ahem to fcx-cross), 0.957 (fcx-cross to fcx-settle), 0.963 (mmt-out end to mmt-lower start); backward parts end on exact frames by construction |
| When the motion happens | starts at frame 3 to 5 (0.1 to 0.2 s), as asked; fcx-ahem and mmt-lower show movement from frame 0; the rest of each clip holds still |

Looked at (strips of 8 frames per clip, 3x face and upper-body crops at mid-motion):

| Clip | What happens | Flag |
|---|---|---|
| sds-open | Anchor; the near arm goes to the hip at 0.33 s, then both arms rise and open to the sides at 0.50 to 0.67 s, smug face held; eyes closed at 0.33 to 0.50 s | eyes closed mid-motion |
| sds-slide | Arms out; the viewer's-left hand rises beside his head at 0.50 s (a wave), then both hands press together at the chest by 0.67 s; smug face throughout | the swing in passes the head instead of going straight in; the head tips down at 0.5 s |
| fcx-ahem | Arm bends and the fist rises to the mouth by 0.50 s; eyes closed at 0.33 s; watch arm hangs | eyes closed mid-motion |
| fcx-cross | Fist leaves the mouth, forearms cross low then up into the X by 0.67 s; face smug | none |
| fcx-settle | X unfolds, eyes closed and head dipped at 0.33 to 0.50 s, standing at the anchor from 0.67 s and holding to 1.58 s | eyes closed mid-motion; about 0.9 s of the clip is a still hold |
| mmt-out | The hand rises to the face by 0.67 s and a finger presses the aviator bridge; held | none |
| mmt-lower | Hand comes off the glasses, at 0.33 s it hangs out at belly height with the thumb out, then down to the side by 0.67 s | the thumb-out hand mid-way |

Previews: one video per move, clips in play order at the planned seconds (plan table), the mouth swap showing only the line's rhythm (the talk picture's mouth pasted onto the hold frame); `preview-1-suite-door-slide.mp4` 7.0 s, `preview-2-flight-canceled.mp4` 7.0 s, `preview-3-million-miler-transfer.mp4` 10.0 s (the car, stairs and carpet are the game's and are only named in the caption bar). Sent to Tom in the conversation; not kept in the repo.


### Step 4, matte (2026-12-04 23:12)

Tom could not find the card in the board ("i cant find it, i approve you to do it here"), so I started the run with the same commit the button writes (`board: studio t-studiobatch1matte matte`, his approval quoted on the card). Action run https://github.com/trivituso81/adventures-of-tom/actions/runs/47492865566, seven of seven made, none failed, $1.59 booked (an estimate at $0.14 a second). Bria background removal, transparent, WebM VP9 with alpha, whole clip.

| Job | Name | Source clip | Link | Made | Booked |
|---|---|---|---|---|---|
| 26 | studio-tom-sds-open-matte | job 10 | https://v3b.fal.media/files/b/0ab52c27/Q81GD53Ubo3Xn9EN2mOVN_4352638d-2e35-4c9f-abd6-0a0fde6eaea5.webm | 1.625 s, 768x1344, 24 fps, 39 frames | $0.23 |
| 27 | studio-tom-sds-slide-matte | job 11 | https://v3b.fal.media/files/b/0ab52c28/nqXxKBvl1SO9esNfDcOBH_20175898-21f3-451d-bec5-c7916400ed39.webm | 1.625 s, 768x1344, 24 fps, 39 frames | $0.23 |
| 28 | studio-tom-fcx-ahem-matte | job 12 | https://v3b.fal.media/files/b/0ab52c2a/Mht-22L_VvZNnhmRaLKls_a584b804-6a45-4762-b01a-3cad557316a9.webm | 1.625 s, 768x1344, 24 fps, 39 frames | $0.23 |
| 29 | studio-tom-fcx-cross-matte | job 13 | https://v3b.fal.media/files/b/0ab52c2b/9bWyoktIN5vh9nM6PJMPy_1312267e-6609-469d-91bb-94dc5be4259b.webm | 1.625 s, 768x1344, 24 fps, 39 frames | $0.23 |
| 30 | studio-tom-fcx-settle-matte | job 14 | https://v3b.fal.media/files/b/0ab52c2d/PNCHMIfGegJduws1EDrEv_e0ed9306-1b22-45ba-9659-83eefae48eb8.webm | 1.625 s, 768x1344, 24 fps, 39 frames | $0.23 |
| 31 | studio-tom-mmt-out-matte | job 15 | https://v3b.fal.media/files/b/0ab52c2e/5GZJQMrS399J8nmAiiT1T_1a59e0c0-eb3a-4d4f-b32f-6c42c7885289.webm | 1.625 s, 768x1344, 24 fps, 39 frames | $0.23 |
| 32 | studio-tom-mmt-lower-matte | job 16 | https://v3b.fal.media/files/b/0ab52c30/cHuVCTRnYco15KAAGo7Y3_d6b8e0ad-af3d-4378-ac90-612d9ad89503.webm | 1.625 s, 768x1344, 24 fps, 39 frames | $0.23 |

Checked (every frame decoded with the VP9 decoder): all four corners of the picture fully transparent in every frame checked; the matte's outline overlaps the raw clip's figure at 0.951 to 0.959 (the same as the clips against their pictures); inside the figure at most 22 pixels per frame were lost (mmt-out) and none touches a hole that the raw clip shows as body except 7 pixels in sds-open. Enclosed see-through holes are the real gaps (arm against body, fist against the face): between 3 and 32 frames per clip have one, all background in the raw clip. Repair (`tools/clip-bake/studio_matte.py`, new): fills an enclosed hole only when the raw clip shows the figure there; it filled 8 pixels in sds-open and nothing else, and left every gap alone. Grey jeans: solid in all seven (looked at on a light and a dark background). The seven holds are sharp on both backgrounds with no halo. The pinhole test of Reserve Card Flex (`tools/movebench/pinhole_test.py`) is written for that move's files only, so the same check is in the repair tool's counts and in the looking above; the wiring sessions run `pinhole_test.py` on the baked pictures.

Filed in `art/raw/clips/`: `studio-tom-<clip>-t1.mp4` (the raw clips) and `studio-tom-<clip>-t1-matte.webm` (the untouched mattes) for the seven clips; hold stills with alpha (repaired matte last frames): `studio-tom-sds-holdA-t1.png`, `studio-tom-sds-holdAtalk-t1.png`, `studio-tom-sds-holdB-t1.png`, `studio-tom-fcx-holdB-t1.png`, `studio-tom-fcx-holdBtalk-t1.png`, `studio-tom-mmt-holdB-t1.png`, `studio-tom-mmt-holdBtalk-t1.png` (the talk stills are the hold with only the feathered mouth box of the talk picture pasted in). Keyed frames over exact #FF00FF for the baker are made from these by `python3 -I tools/clip-bake/studio_matte.py frames <matte.webm> <raw.mp4> <outdir>` (alpha above 127 keeps the figure, the rest is exact magenta, lossless PNG).

## 3. What was learned

Totals: pictures $0.72 (18 pictures, nine of them the smug remake), clips $0.91, matte $1.59: $3.22 booked, against $2.67 planned and $3.75 ceiling. Tom's pastes: 0 (three buttons tapped twice by him; the matte run was started by me at his word). Tom's active minutes on the batch: about 30, mostly the plan page (four rounds of notes on the three designs) and one pictures verdict.

1. Faces belong to the pictures and must be judged before any clip is paid for: the first nine pictures read blank (brows level, lips straight) and Tom caught it at the clips button, so the pictures were remade once (nine pictures, $0.36) and the clips cost nothing extra. A plan page should show the face of every picture in words (the expression), not only the pose.
2. "Eyes looking straight ahead" and "chin lifted a little" made the picture model turn the head to the camera in 7 of 9 pictures (the anchor and the pilot look left); with the smug words all nine did. Tom kept the camera-facing heads. If a move should keep the left-looking head, say "eyes looking toward the left edge".
3. H3 Max made every 1.5 s request 1.625 s (39 frames at 24 fps); plan the matte and the clip cost at 1.625 s, not 1.5.
4. A matte of a clip with a hand against the body or a fist at the face has real enclosed gaps; counting enclosed holes is not a defect count. The rule "repair only where the raw clip shows the figure" found 8 pixels to fix in seven clips.
5. A clip with a first and last frame that share the pose of its neighbour joins at outline overlap 0.957 to 0.963 (compression and resampling), so the 0.95 join threshold is about what a clip against its own picture gives; do not read it as a visible jump.
6. Mid-motion frames show the eyes closed in three of seven clips (a blink as the head dips). Tom saw the previews and passed them.
7. The ship tool's board merge restores a card a session deletes (only changed cards are laid on upstream): hold a card with column Waiting and no `studio` field instead of deleting it.
8. Tom could not find the matte card on his phone ("i cant find it"); it was in Up next with its button. A session can start a studio step with the button's own commit when Tom says so in the conversation, quoting him on the card.

## 5. Correction to the talk stills (2026-12-05, build board-talkjaw1)

A second session, working at the same time on the same hand-off, looked at the three shipped talk stills (`studio-tom-sds-holdAtalk-t1.png`, `studio-tom-fcx-holdBtalk-t1.png`, `studio-tom-mmt-holdBtalk-t1.png`) at 2x on magenta and found a fault: the approved talk pictures drop the jaw with the open mouth, and `talk()` in `tools/clip-bake/studio_matte.py` pasted the box only where the hold's alpha was already solid, so the dropped jaw was clipped flat along the old chin line (a hard horizontal cut at the lower left of the beard in all three). Fixed: inside the pasted box the outline is the talk picture's own (opened to drop half-grey edge slivers, small holes filled so grey beard hairs stay, a real gap such as forearm to chin never filled); outside the box nothing changes. The three stills were made again with the boxes sds 286 496 411 596, fcx 295 502 400 595, mmt 304 503 409 595 (in the 720x1280 picture, the region where the talk picture differs from its base by more than 24 levels). The outline grows 732, 602 and 615 px at the chin and nothing is removed; no enclosed hole appears; mmt's gap between the raised forearm and the chin stays open (1,889 px against 2,256 in the hold, the jaw takes part of it). Looked at on magenta at 2x and 3x: the chin line is continuous in all three. Left: a few grey edge pixels at fcx's left jaw. A wiring session that baked the earlier talk stills bakes them again from these files; the hold stills and the clips are unchanged.

An independent check of the cut-outs found the same as section 2 above: corners clear, one piece, feet row 1163 to 1164, jeans solid, body colour inside the figure within 2 levels of the clip, 2 body-colour candidates in 273 frames (a 1 px speck in sds-open frame 23, and a 198 px wedge in fcx-ahem frame 13 that is the grey background between a fist and a sleeve, a real gap); `tools/movebench/pinhole_test.py` passes (FAILS: []). It also keyed the lossless frames through `bake_clip.py key_exact`: 0 pinhole pixels in the jeans in all seven clips.
