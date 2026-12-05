# Batch 01: Tom's Frequent Flier Skill 3, Skill 4 and Capstone (card c-studiobatch1)

Process: claude/animation-studio.md. Route: the API (section 7), one board button per step, docs/STUDIO_API.md. This record is written as the batch runs.

Status: plan revised 2026-12-04 21:4x after Tom's notes (Suite Door line first; Skill 4 renamed Flight Canceled; Capstone rebuilt twice, now on Delta Million Miler status itself). Waiting for Tom's go. Nothing is paid.

## 1. The plan (draft, not yet approved)

Common to all three: Tom, the anchor `art/raw/stage/studio-tom-idle-grey.png` (feet row 1101, 770 px tall), seed 1, H3 Max 768P, hand names "the forward arm, the one without the wristwatch" and "the wristwatch arm". No move runs in or home: Tom stays on his home spot and the game slides the set pieces in, so the 1.05 s of running is in no plan. Every plan adds to its length exactly.

### Names and spoken lines (proposals; none is in data/lines.js, none ships until Tom approves it)

| Move | Line found | Line | Whose wording | Length |
|---|---|---|---|---|
| Suite Door Slide (`suite_door_slide`) | none | "Go away." said just before the doors close; the close is a quick motion (Tom 12-04 21:15 and 21:23) | Tom's | 3 syllables, 0.9 s |
| Flight Canceled (was Gate-Podium Mic Change, `gate_podium_mic_change`; Tom 12-04 21:27: "way too ambiguous", "Tom announces your flight is canceled") | none | "Your flight is canceled. Enjoy the terminal." | my draft, snarkier at his request | 11 syllables, 3.1 s |
| Million-Miler Bump (was Widebody Flyover, `tarmac_porsche_transfer`) | none for this move | "Million Miler. You've been bumped." | my draft, snarky at his request | 7 syllables, 2.0 s |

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

### Move 3: Million-Miler Bump (was Million-Miler Widebody Flyover; id `tarmac_porsche_transfer` stays), Capstone, 1 s banner then 10.00 s, type 4

Tom (12-04 21:27 and 21:32): the flyover "doesn't really match million miler status logic", and the Porsche was "too much like car related and not enough status related, like it should be Delta million miler status specific". What Delta's Million Miler status is (delta.com Million Miler page, thepointsguy.com): lifetime miles flown unlock a Medallion tier (1 million Gold, 2 million Platinum, 3 to 4 million Diamond, 5 million Delta 360), with priority for complimentary upgrades, Sky Priority check-in, security and boarding, special personalized bag tags, and a gift at each milestone. The spec's own Million-Miler Status is priority (Tom is pulled forward in line). The joke built on that: status means you are the last one bumped off a full flight, so Tom flashes his status and everyone else gets bumped. That is the heavy hit; the monsters then all turn on the one passenger who is still aboard, which is the spec's attention lock (every attack aimed at his family has to aim at Tom for 2 turns). Effects are unchanged: heavy Racket on all, strip 1 buff from each (their perks are revoked). No car, jet, wands or sunglasses.

The card is one gold card with MILLION MILER printed on it in small black capitals (one held prop; Delta's page mentions no physical card, so this is a stand-in the game reads as his status). The banner (1.0 s, his bust) covers the cut from his idle to picture A; a white flash hides the cut back to idle.

| # | State | Sec | What plays | Game draws |
|---|---|---|---|---|
| 2 | Stance | 1.30 | clip 1 A to B: wristwatch arm drops, the forward hand raises the card beside his face | gold dim, spotlight on Tom |
| 3 | Action | 1.30 | clip 2 B to C: the forward arm snaps the card out toward the left edge | a gate scanner beeps green, a gold board reads MILLION MILER (about 2.8 s) |
| 4 | Spoken line | 6.50 | hold on C, mouth swap for the line (2.0 s, said right after the stamps) | a red BUMPED stamp slams down on every monster (about 3.6 s): flash, shake, heavy hit, each loses a buff. The monsters turn to Tom. The board shows the monsters on STANDBY. |
| 5 | Recovery | 0.90 | clip 3 C to A: arm lowers, the wristwatch arm comes up to check the watch again | dim out, white flash 0.15 s hides the cut to idle |
| 6 | Run home | 0 | none | |
| | Body in all | 3.50 | | |
| | Total | 10.00 | | |

The scanner, the gold board and the BUMPED stamp are stage art for the wiring card (Art Library), not studio pictures. The Porsche, jet and runway-light art of the old version is purged there.

### Pictures (Nano Banana 2.1 edit, 1K, seed 1; Claude fits and region-pastes each one after the pull)

| Job | Name | Edited from | Change |
|---|---|---|---|
| 1 | studio-tom-sds-A | anchor | Both arms stretched out wide to his sides at chest height, elbows slightly bent, palms forward toward the left edge, fingers together, hands empty. |
| 2 | studio-tom-sds-B | 1 | Both hands pressed flat together in front of his chest, fingers up, elbows bent close to his body. Head tipped forward a little in a small nod, eyes open looking straight ahead, lips closed. |
| 3 | studio-tom-sds-Atalk | 1 | Mouth open in a relaxed oval, as if mid-word. Nothing else. |
| 4 | studio-tom-fcx-A | anchor | The forward hand raised in a loose fist just in front of his mouth, elbow bent. The wristwatch arm hangs at his side. Chin lifted a little, eyes open looking straight ahead, brows level. |
| 5 | studio-tom-fcx-B | 4 | Both forearms crossed in front of his chest in an X, fists near the opposite shoulders. Chin lifted a little, eyes open looking straight ahead, lips closed in a straight line. |
| 6 | studio-tom-fcx-Btalk | 5 | Mouth open in a relaxed oval, as if mid-word. Nothing else. |
| 7 | studio-tom-mmt-A | anchor | The forward hand holds one gold card with MILLION MILER printed on it in small black capitals, low at his side, edge toward the floor. The wristwatch arm is raised and bent, the wrist turned toward his face, eyes looking at the watch. Lips closed. |
| 8 | studio-tom-mmt-B | 7 | The wristwatch arm hangs at his side. The forward hand holds the gold card up beside his face, card facing forward. Chin lifted a little, eyes open looking straight ahead, lips closed. |
| 9 | studio-tom-mmt-C | 8 | The forward arm stretched straight out toward the left edge at shoulder height, the card held face-out between finger and thumb. The wristwatch hand rests on his belt. Eyes looking straight ahead, lips closed. |
| 10 | studio-tom-mmt-Ctalk | 9 | Mouth open in a relaxed oval, as if mid-word. Nothing else. |

Every picture also carries: "His legs, feet, clothes and the flat grey background stay exactly as they are, with no shadow." No arm goes above his head (Tom 12-04: arms overhead looked distorted on the big head).

### Clips (H3 Max, 768P, seed 1, prompt expansion off, first and last frame locked; raw 1.5 s each, made about 1.63 s)

| # | Name | First | Last | On screen | Motion in one line |
|---|---|---|---|---|---|
| 1 | studio-tom-sds-open | anchor | sds-A | 1.30 | arms swing out to his sides |
| 2 | studio-tom-sds-slide | sds-A | sds-B | 0.50 forward, 0.90 backward | both hands slam together fast, head tips in a nod |
| 3 | studio-tom-fcx-ahem | anchor | fcx-A | 1.00 | forward fist rises to his mouth |
| 4 | studio-tom-fcx-cross | fcx-A | fcx-B | 1.30 | both forearms cross into an X |
| 5 | studio-tom-fcx-settle | fcx-B | anchor | 1.60 | arms lower, he straightens |
| 6 | studio-tom-mmt-card | mmt-A | mmt-B | 1.30 | wristwatch arm drops, card rises beside his face |
| 7 | studio-tom-mmt-snap | mmt-B | mmt-C | 1.30 | forward arm snaps the card out |
| 8 | studio-tom-mmt-lower | mmt-C | mmt-A | 0.90 | arm lowers, wristwatch arm rises to check the watch |

### Cost (studiocheck.estimate; fal reports no charge, so these are estimates)

| Move | Pictures | Clips | Matte | Planned | Most it can cost |
|---|---|---|---|---|---|
| Suite Door Slide | $0.12 | $0.24 | $0.42 | $0.78 | $1.09 |
| Flight Canceled | $0.12 | $0.36 | $0.63 | $1.11 | $1.57 |
| Million-Miler Bump | $0.16 | $0.36 | $0.63 | $1.15 | $1.61 |
| Batch | $0.40 | $0.96 | $1.68 | $3.04 | $4.27 |

## 2. Jobs, links and charges

(written as each step runs)

## 3. What was learned

(at the hand-off)
