# Batch 01: Tom's Frequent Flier Skill 3, Skill 4 and Capstone (card c-studiobatch1)

Process: claude/animation-studio.md. Route: the API (section 7), one board button per step, docs/STUDIO_API.md. This record is written as the batch runs.

Status: plan written 2026-12-04, waiting for Tom's go. Nothing is paid.

## 1. The plan (draft 12-04, not yet approved)

Common to all three: Tom, the anchor `art/raw/stage/studio-tom-idle-grey.png` (feet row 1101, 770 px tall), seed 1, H3 Max 768P, hand names "the forward arm, the one without the wristwatch" and "the wristwatch arm". No move runs in or home: Tom stays on his home spot and the game slides the set pieces in (type 3 and 4 rule, section 2), so the 1.05 s of running is not in any plan. Every plan adds to its length exactly.

### Spoken lines (proposals only; none is in data/lines.js, none ships until Tom words it)

| Move | Line found | Proposal | Syllables, planned seconds |
|---|---|---|---|
| Suite Door Slide | none | "Doors closing. Do not disturb." (built from the move's own words DO NOT DISTURB) | 7, 2.1 s at 0.3 s a syllable |
| Gate-Podium Mic Change | none in lines.js; the locked spec v12.1 (section 4.1 table) quotes "Attention: gate moved to C42" | the spec's quote as written | 10, 3.0 s |
| Million-Miler Widebody Flyover | none for this move; `delta_ult` (Tom's, old Boarding Group Zero) is "Thank you for being a Million Miler. Goodnight." and has a recording of 3.97 s in data/voice/tom.js | reuse that line and its recording | 12, 3.97 s measured |

### Move 1: Suite Door Slide (`suite_door_slide`), Skill 3, 7.00 s, type 3

| # | State | Sec | What plays | Game draws |
|---|---|---|---|---|
| 1 | Run in | 0 | none, he stays home | |
| 2 | Stance | 1.00 | clip 1 anchor to A, cut to its motion | doors start to slide in |
| 3 | Action | 1.40 | clip 2 A to B: both hands sweep shut, head tips in a nod | doors close, `ding`, DO NOT DISTURB |
| 4 | Spoken line | 3.00 | hold on B, B and B_talk swapped while the line plays (2.1 s), ends closed | doors stay |
| 5 | Recovery | 1.60 | clip 2 backward 0.90 s, then clip 1 backward 0.70 s (both end on exact pictures) | doors open |
| 6 | Run home | 0 | none | |
| | Total | 7.00 | | |

### Move 2: Gate-Podium Mic Change (`gate_podium_mic_change`), Skill 4, 7.00 s, type 3

| # | State | Sec | What plays | Game draws |
|---|---|---|---|---|
| 1 | Run in | 0 | none | |
| 2 | Stance | 1.00 | clip 1 anchor to A: forward fist to his mouth, a throat clear | podium slides in |
| 3 | Action | 1.30 | clip 2 A to B: the forward arm swings out and points toward the left edge | split-flap board rattles |
| 4 | Spoken line | 3.10 | hold on B, mouth swap while the line plays (3.0 s) | the board shows C42 |
| 5 | Recovery | 1.60 | clip 3 B to anchor (its own clip: backward would bring the fist back to his mouth) | podium slides out |
| 6 | Run home | 0 | none | |
| | Total | 7.00 | | |

### Move 3: Million-Miler Widebody Flyover (`tarmac_porsche_transfer`), Capstone, 1 s banner then 10.00 s, type 4

The banner is the engine's (1.0 s, his bust) and covers the cut from his idle to picture A (sunglasses and wands appear there, in no clip).

| # | State | Sec | What plays | Game draws |
|---|---|---|---|---|
| 2 | Stance | 1.30 | clip 1 A to B: wands from low to straight up, arms out to his sides | dim, runway lights |
| 3 | Action | 1.30 | clip 2 B to C: both arms swing forward, wands toward the left edge | the flyover crosses, shake, jet wash, every foe hit |
| 4 | Spoken line | 6.50 | hold on C, mouth swap for the line (3.97 s), set piece plays around him | PLEASE ENJOY YOUR TRANSFER |
| 5 | Recovery | 0.90 | clip 3 C to A: arms lower, wands point down | dim out, white flash 0.15 s hides the cut from A to the idle |
| 6 | Run home | 0 | none | |
| | Body in all | 3.50 | | |
| | Total | 10.00 | | |

### Pictures (Nano Banana 2.1 edit, 1K, seed 1; Claude fits and region-pastes each one after the pull)

| Job | Name | Edited from | Change |
|---|---|---|---|
| 1 | studio-tom-sds-A | anchor | Both arms stretched out to his sides at chest height, elbows slightly bent, palms facing forward toward the left edge, fingers together, hands empty. |
| 2 | studio-tom-sds-B | 1 | Both hands pressed flat together in front of his chest, fingers pointing up, elbows bent close to his body. Head tipped forward a little in a small polite nod, eyes open looking straight ahead, lips closed in a straight line. |
| 3 | studio-tom-sds-Btalk | 2 | Mouth open in a relaxed oval, as if mid-word. Nothing else. |
| 4 | studio-tom-gpm-A | anchor | The forward hand raised in a loose fist just in front of his mouth, elbow bent. The wristwatch arm hangs at his side. Chin lifted a little, eyes open looking straight ahead, brows level. |
| 5 | studio-tom-gpm-B | 4 | The forward arm stretched straight out toward the left edge at shoulder height, index finger pointing, other fingers curled. The wristwatch hand rests on his belt. Chin lifted a little, eyes open looking straight ahead, lips closed in a straight line. |
| 6 | studio-tom-gpm-Btalk | 5 | Mouth open in a relaxed oval, as if mid-word. Nothing else. |
| 7 | studio-tom-mmf-A | anchor | Dark aviator sunglasses on his face. Each hand holds one orange airport marshal wand, a solid orange tube with a bright tip, in front of his belly with both wands pointing at the floor, elbows bent. Brows level, lips closed in a straight line. No glow or rays around the wands. |
| 8 | studio-tom-mmf-B | 7 | Both arms stretched straight out to his sides at shoulder height, each hand holding its wand pointing straight up. |
| 9 | studio-tom-mmf-C | 8 | Both arms stretched straight out in front of him toward the left edge at chest height, each hand holding its wand pointing toward the left edge. Upper body tipped forward a little from the waist. |
| 10 | studio-tom-mmf-Ctalk | 9 | Mouth open in a relaxed oval, as if mid-word. Nothing else. |

Every picture also carries: "His legs, feet, clothes and the flat grey background stay exactly as they are, with no shadow." No pose has an arm above his head (Tom 12-04: overhead arms looked distorted on the big head).

### Clips (H3 Max, 768P, seed 1, prompt expansion off, first and last frame locked; raw 1.5 s each, made about 1.63 s)

| # | Name | First | Last | On screen | Motion in one line |
|---|---|---|---|---|---|
| 1 | studio-tom-sds-open | anchor | sds-A | 1.00 | arms swing out to his sides |
| 2 | studio-tom-sds-slide | sds-A | sds-B | 1.40 backward 0.90 | both hands sweep together, head tips in a nod |
| 3 | studio-tom-gpm-ahem | anchor | gpm-A | 1.00 | forward fist rises to his mouth |
| 4 | studio-tom-gpm-point | gpm-A | gpm-B | 1.30 | forward arm swings out and points |
| 5 | studio-tom-gpm-settle | gpm-B | anchor | 1.60 | arm lowers, he straightens |
| 6 | studio-tom-mmf-raise | mmf-A | mmf-B | 1.30 | wands turn from down to up, arms swing out |
| 7 | studio-tom-mmf-sweep | mmf-B | mmf-C | 1.30 | arms swing forward, wands point left |
| 8 | studio-tom-mmf-lower | mmf-C | mmf-A | 0.90 | arms lower, wands point down |

### Cost (studiocheck.estimate; fal reports no charge, so these are estimates)

| Move | Pictures | Clips | Matte | Planned | Most it can cost |
|---|---|---|---|---|---|
| Suite Door Slide | $0.12 | $0.24 | $0.42 | $0.78 | $1.09 |
| Gate-Podium Mic Change | $0.12 | $0.36 | $0.63 | $1.11 | $1.57 |
| Million-Miler Widebody Flyover | $0.16 | $0.36 | $0.63 | $1.15 | $1.61 |
| Batch | $0.40 | $0.96 | $1.68 | $3.04 | $4.27 |

## 2. Jobs, links and charges

(written as each step runs)

## 3. What was learned

(at the hand-off)
