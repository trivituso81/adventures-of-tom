# Chocolate Sharesies: bridge plan and quote (rosekf1h, 2026-12-10)

Card c-rosekf1. Rose, Candy Crusher, Skill 4, 7.0 s, move `giddyup_tata_launch`. Data and prompts: `claude/studio/chs-bridges.json`. Keyframes: `claude/studio/chs-keyframes-prep.md`. Nothing is spent. It waits for Tom's GO.

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, 0.92 s each.

## Quote

| Item | Price |
|---|---|
| 2 paid bridges at 0.92 s (fal estimate_cost today, confidence exact) | **$0.1472** |
| Worst case if billed on delivered length (up to 1.62 s each) | about $0.26 |
| Bria matting of the 2 clips after QA (about $0.13 each, quoted again before it runs) | about $0.26 |
| Spent on giddyup_tata_launch so far | $0.00 |

## Two changes to the work order's prompts (one line each, for Tom's GO)

1. The order says no left or right words, but its pasted prompts contain three (facing left, toward the viewer's left twice, toward the left). They are replaced by the way her nose points and by forward. The first and last pictures already fix the direction. Both versions are stored in chs-bridges.json.
2. Rose is holding a bar from the first frame (chs-A), so the existing Cathy beat's second bar (it flies into Rose's hands at 3.31 to 3.66 s) would give her two. Recommendation at wiring: keep Ms. Cathy, her first bar to the ally, the glows, the sounds and every line verbatim; drop only the second bar's flight and catch pop, because Rose already holds the bar she smacks with. Not touched until Tom agrees.

## Proposed timeline (7.0 s, windows locked at wiring)

The sharesiesbake timing stays: Rose's line at 0.05 s, Ms. Cathy arrives 0.5, offers 0.9, tosses 1.6 and 2.55, smack part starts 3.62 and the hit is at 5.14 (smack.hit, 95 percent of 1.6 s), Cathy leaves 0.5 s after the hit, approach 0.3 s and return 0.3 s.

| Seconds | Part | Source | Cost |
|---|---|---|---|
| 0.00 to 0.55 | Bar comes out from behind her back to chest height; line "Miss Cathy, can I have a snack?" starts at 0.05 | chs1, standing to A | $0.0736 |
| 0.55 to 1.65 | Hold A; mouth swaps A and Aopen over the rest of the line | stills | free |
| 1.65 to 2.20 | Bar goes behind her back | chs1 reversed | free |
| 2.20 to 3.62 | Standing while Ms. Cathy tosses (game draws all of it) | candy idle loop | free |
| 3.62 to 4.15 | Bar comes out again | chs1 forward again | free |
| 4.15 to 4.55 | Hold A | still | free |
| 4.55 to 5.14 | Lean into the lunge and swing; the game slides her to the monster over the last 0.3 s; hit at 5.14 | chs2, A to B | $0.0736 |
| 5.14 to 5.60 | Hold B: freeze, shake, melty splat on the bar, knock-back; line "You get one too!" from about 4.0 s | still | free |
| 5.60 to 6.20 | Pull back from the smack; game slides her home | chs2 reversed | free |
| 6.20 to 7.00 | Bar goes behind her back, standing | chs1 reversed | free |

No repeat smack (sharesiesbake has a single hit). The chocolate splat anchor (`bar`, 19.1 and 30.0 rows) was set for the old clip and is re-measured on chs-B at wiring (free).

## Risks (from the gbp, lwh and phc bridges)

- Bridge 1 starts from the empty-handed standing picture, so the bar must appear from behind her back inside 0.92 s. Earlier bridges of this shape closed her eyes for about 5 frames.
- chs-B is a wide lunge (feet 263 to 574); the back foot may lift before the lunge, as in lwh bridge 3.
- The bar is half-unwrapped red foil in A and B; watch for a wrapper colour or bite-mark change.

## Remaining steps after Tom's GO

1. Run the two bridges once each (no retry without Tom), log each with `spend.py add`, extract frames, look at them, report, stop for Tom's visual QA.
2. After he passes them: quote Bria for the two clips and the two stills (chs-A, chs-Aopen), stop for GO.
3. Bake, wire `giddyup_tata_launch` as a timeline of these parts over the live sharesiesbake stage, run `assembly_test`, `kit_test.py rose --only=giddyup_tata_launch --speed2`, `b3-sim.js check`, `smoke.py`, look at the frames in portrait and landscape, ship.
