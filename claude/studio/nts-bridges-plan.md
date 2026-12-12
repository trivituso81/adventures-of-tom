# Nerds Toss: bridge plan and quote (rosekf5, 2026-12-11)

Card c-rosekf5. Rose, Candy Crusher, Skill 2, 5.0 s, move `the_floor_is_lava` (the id is old; the move is named Nerds Toss). Data and prompts: `claude/studio/nts-bridges.json`. Keyframes: `claude/studio/nts-keyframes-prep.md`. Nothing is spent. It waits for Tom's GO.

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, 0.92 s each.

## Quote

| Item | Price |
|---|---|
| 2 paid bridges at 0.92 s (fal estimate_cost today, confidence exact) | **$0.1472** |
| Worst case if billed on delivered length (up to 1.62 s each) | about $0.26 |
| Bria matting of the 2 clips after Tom's raw QA (about $0.13 each, quoted again before it runs) | about $0.26 |
| Spent on the_floor_is_lava so far | $0.00 |

## The spoken lines (read from live main)

The order points at `data/lines.js` for Rose's line. The key `floor_is_lava` ("The floor is LAVA! Get on a cushion!") is not this move's: it is the Lamby Lover move The Floor Is Lava! (fil), and Nerds Toss has had no lava since nerdstoss2. The live Nerds Toss says four lines, all Rose's, all baked in `data/voice/rose.js` (lengths measured from the baked audio, which include a little silence):

| Key | Text | Starts on the live timeline (nerdstoss5) | Clip length |
|---|---|---|---|
| `nerds_have` | Have some Nerds! | 0.00 s (`present.start`) | 2.69 s |
| `nerds_grape` | Grape! | about 2.17 s (hit of Nerd 1: `toss1.release` plus 0.42 s) | 1.15 s |
| `nerds_strawberry` | Strawberry! | about 2.49 s (`toss2.release`) | 1.57 s |
| `nerds_lemon` | Lemon! | about 3.23 s (`toss3.release`) | 1.49 s |

The live move is 3.97 s (parts 0.95, 0.87, 0.74, 0.74, 0.67); the new one is 5.0 s. Where the order says to swap nts-B and nts-Bopen "for the spoken line", I apply it to the three flavour calls, which are spoken over the B hold. "Have some Nerds!" is spoken over A (closed smile; there is no nts-Aopen). No line is added or reworded.

## What is reused verbatim from live main (nerdstoss5; spec `data/moves/move-the-floor-is-lava.json`, mirrored in `data/move-specs.js`)

Zero new prop pictures. None of these is Rose's body:

| Asset | Used for | Files |
|---|---|---|
| `rose/nerdgrape`, `rose/nerdstrawberry`, `rose/nerdlemon` | The three Nerds that fly from the far hand to the three monsters (0.42 s, arc 36, spin 2) | `art/raw/stage/rose-nerd{grape,strawberry,lemon}.png`, `art/stage/rose-nerd{grape,strawberry,lemon}.webp`, `data/stage/rose-nerd{grape,strawberry,lemon}.js` (Art Library entry `stage-rose-nerds`, prompt `tools/art-library/prompts/stage-rose-nerds-v1.txt`, source `art/raw/props/stage-rose-nerds-v1.png`) |
| `rose/sugarburst`, the candy pop | The sparkle where the box comes out, refills and goes away; the pop on each landing (tinted violet, pink, yellow; gold and bigger on a Toasty or Dazzled monster) | `art/raw/stage/rose-sugarburst.png`, `art/stage/rose-sugarburst.webp`, `data/stage/rose-sugarburst.js` (prompt `tools/art-library/prompts/stage-rose-sugarburst-v1.txt`) |
| Sounds | pickup, whoosh, stun, ding (the game's own synthesised sounds, no files) | `engine/audio.js` |
| The four lines | Rose's voice | `data/lines.js` keys `nerds_have`, `nerds_grape`, `nerds_strawberry`, `nerds_lemon`; audio `data/voice/rose.js` |
| Game effects | 70 ms freeze (90 ms on the third), knock-back 8 px (12 px on the third), a small shake on the third, the 25 percent harder hit on Toasty or Dazzled | the `stage` section of the spec |
| Banner, floor props, projectiles beyond the Nerds, candy spill | None exist for this move. It is a Skill, so it has no Capstone banner; the lava, cushion and pool were removed in nerdstoss2 (the cushion pictures `art/stage/rose-cushion*.webp` still on main belong to Lamby Lover) | none |

The three anchors `pocket`, `box` and `refill` were measured on the old clips; they are re-measured on nts-A and nts-B at wiring (free).

Replaced (Rose's own body clips): `rose_nerds_take` and `rose_nerds_toss` (`data/clips/rose-nerds-take.js`, `data/clips/rose-nerds-toss.js`, `art/clips/rose-nerds-take.webp`, `art/clips/rose-nerds-toss.webp`, from `art/raw/clips/own-rose-nerds-take-t1.mp4` and `own-rose-nerds-toss-t1.mp4`). They are purged only when the new move plays.

## Proposed timeline (5.0 s, windows locked at wiring)

Three tosses, as the live move has. Bridge 2 plays forward for each toss (about 0.45 s, 2x) and backward after it (about 0.35 s, 2.6x); no speed passes 4x. The hit of each Nerd is the release plus 0.42 s, as now.

| Seconds | Part | Source | Cost |
|---|---|---|---|
| 0.00 to 0.55 | Box comes out from behind her back, fingers dip in; "Have some Nerds!" starts at 0.05 (the candy sparkle at the box) | nts1, standing to A | $0.0736 |
| 0.55 to 0.90 | Hold A | still | free |
| 0.90 to 1.35 | Toss 1: lean and swing, Nerd 1 released at about 1.30 (hit about 1.72, "Grape!") | nts2, A to B | $0.0736 |
| 1.35 to 1.50 | Hold B, mouth swaps B and Bopen for "Grape!" | stills | free |
| 1.50 to 1.85 | Pull back to A, refill sparkle | nts2 reversed | free |
| 1.85 to 2.30 | Toss 2: Nerd 2 released at about 2.25 (hit about 2.67, "Strawberry!") | nts2 forward again | free |
| 2.30 to 2.45 | Hold B, mouth swap | stills | free |
| 2.45 to 2.80 | Pull back to A, refill sparkle | nts2 reversed | free |
| 2.80 to 3.25 | Toss 3: Nerd 3 released at about 3.20 (hit about 3.62, "Lemon!", bigger pop and shake) | nts2 forward again | free |
| 3.25 to 3.55 | Hold B, mouth swap | stills | free |
| 3.55 to 3.95 | Pull back to A | nts2 reversed | free |
| 3.95 to 4.25 | Hold A | still | free |
| 4.25 to 4.80 | Box goes behind her back, hands clasp at her waist (the putaway sparkle) | nts1 reversed | free |
| 4.80 to 5.00 | Standing | candy idle | free |

The timeline is a proposal for the wiring session and is checked against the real fight before it is kept.

## Risks (from the gbp, lwh, phc and chs bridges)

- Bridge 1 starts from the empty-handed standing picture, so the box must appear from behind her back inside 0.92 s. Earlier bridges of this shape closed her eyes for about 5 frames.
- Bridge 2 ends on a stride with the knee barely bent (nts-B); the back foot may lift as in lwh bridge 3. The box must stay one box, in the same hand, in both pictures and in the middle frames.
- The Nerds in the box are tiny coloured dots; watch for the box changing colour or a second box.
- The game's Nerd flies from the far hand; in nts-B that hand is open and empty, which is what the release needs.

## Remaining steps after Tom's GO

1. Run the two bridges once each (no retry without Tom), log each with `spend.py add the_floor_is_lava`, extract frames, look at them, report, stop for Tom's visual QA of the raw bridges.
2. After he passes them: quote Bria for the two clips and the stills (nts-A, nts-B, nts-Bopen), stop for GO.
3. Bake, wire `the_floor_is_lava` as a timeline of these parts over the live nerdstoss5 stage (assets above, lines and timing), run `assembly_test`, `kit_test.py rose --only=the_floor_is_lava --speed2`, `b3-sim.js check`, `smoke.py`, add or update the tests, record the move in real fights at 951 x 648 and look at the frames, ship.
