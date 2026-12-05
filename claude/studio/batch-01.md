# Batch 01: Tom's Frequent Flier Skill 3, Skill 4 and Capstone (card c-studiobatch1)

Process: claude/animation-studio.md. Route: the API (section 7), one board button per step, docs/STUDIO_API.md. This record is written as the batch runs.

Status: plan revised 2026-12-04 21:4x after Tom's notes (Suite Door line first; Skill 4 renamed Flight Canceled; Capstone now follows Tom's own design: the Porsche transfer with private stairs and a red carpet). Waiting for Tom's go. Nothing is paid.

## 1. The plan (draft, not yet approved)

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
| 6 | Spoken line | 3.10 | hold on B, mouth swap for "Million Miler coming through." (2.0 s) | the monsters turn on him; PLEASE ENJOY YOUR TRANSFER |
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

(written as each step runs)

## 3. What was learned

(at the hand-off)
