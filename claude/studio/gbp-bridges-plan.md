# Giant Bubble-Gum POP!: bridge plan and quote (rosekf1a, 2026-12-10)

Card c-rosekf1. Rose, Candy Crusher, Skill 1, 5.0 s. Data: `claude/studio/gbp-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/gbp-keyframes-prep.md`. Nothing run, nothing spent.

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, 0.92 s each (the model's minimum; every window is shorter, so each clip is sped to its window in the game, free).

## Blocker before any GO can run

`art/raw/stage/studio-rose-candy-idle-grey.png` (the standing picture for bridges 1 and 4) is not on main and was not in the zip. Rose's only standing picture in the repo is a different outfit. Tom must attach the candy-outfit standing picture (same canvas, feet row 1097, feet x-centre 356.5, 764 px tall) before bridges 1 and 4 can be sent. Bridges 2 and 3 do not need it.

## Timeline (5.0 s)

| Seconds | Part | Source | Cost |
|---|---|---|---|
| 0.0 to 0.6 | Bridge 1: nose-side hand comes out from behind her back and pops a big pink gumball into her mouth, ear-side hand loose | gbp1, standing to gbp-A, 0.92 s clip at about 1.5x | $0.0736 |
| 0.6 to 0.9 | Hold gbp-A | still | free |
| 0.9 to 1.3 | Bridge 2: hand drops to her side in a loose fist as she leans forward, eyes close, lips push into a small round O | gbp2, gbp-A to gbp-B, 0.92 s clip at about 2.3x | $0.0736 |
| 1.3 to 3.0 | Hold gbp-B; the game grows gbp-prop-bubble at her lips 1.3 to 2.5 s, floats it to the monster, pops it at 3.2 s | gbp-B still plus game props | free |
| 3.0 to 3.4 | Bridge 3: she straightens, eyes open toward the viewer, closed-lip smile, both hands behind her back | gbp3, gbp-B to gbp-C, 0.92 s clip at about 2.3x | $0.0736 |
| 3.4 to 4.5 | Hold gbp-C; line "It was just ONE piece!" from 3.5 s for 1.0 s on the gbp-C / gbp-Copen mouth swap (draft, wire only once Tom approves) | stills | free |
| 4.5 to 5.0 | Bridge 4: both hands come out from behind her back and clasp in front of her waist | gbp4, gbp-C to standing, 0.92 s clip at about 1.8x | $0.0736 |

## Quote

| Item | Price |
|---|---|
| 4 paid bridges at 0.92 s (fal estimate_cost, confidence exact, list price: 0.92 s x $0.08) | **$0.2944** |
| Worst case if billed on delivered length (up to 1.62 s each) | $0.52 |
| Spent on this move so far (ledger) | $0.00 |
| Move alert line | $2.00 (far away) |

Each paid bridge is a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add giant_bubble_gum_pop ...`). Bria matting is priced only after Tom's visual QA of the raw bridges.

## Prompt discipline

Physical joint and head motion words only. No word left or right (hands are the nose-side and ear-side hand), no emotion label, no metaphor (checked by a script before writing). Full text in `gbp-bridges.json`.

## Risks (mine, from looking at the pictures)

- gbp-B's stance is 54 px wider on the back foot than gbp-A and gbp-C. Bridges 2 and 3 therefore say her feet shift apart and slide back together, because the last frame is a hard rule. If the video keeps her feet planted it will slide them at the end.
- gbp-A's gumball no longer shows (it is in her mouth), as the brief says.
- The line is a draft pending Tom's approval; nothing about the voice is wired by this step.

## Tom's look and the Bria quote (rosekf1e, 2026-12-10 22:40)

Tom (22:27): "All 4 raw gbp bridges (gbp-bridge1-stand-A-t1.mp4 through gbp-bridge4-C-stand-t1.mp4 from build rosekf1d) PASS visual QA." The four raw bridges were made at $0.2944. Nothing below is run until Tom's Go.

| Item | Quote |
| --- | --- |
| Endpoint | `bria/video/background-removal/v3`, list $0.05 per second (the price booked on the Crunchy Sugar-Cube Pop and Colossal Diamond Gold Dumpling mattes; fal gives no total estimate), whole clips, transparent WebM VP9 |
| Video mattes, 4 clips | 4 x 0.917 s = 3.667 s x $0.05 = **$0.1833** ($0.0458 each) |
| Still cut-outs gbp-C and gbp-Copen (the spoken-line mouth swap), `fal-ai/bria/background/remove`, $0.018 each | **$0.036** |
| Total | **$0.2193**, at most $0.25 booked by the cent |
| Move total after | about $0.51 (now $0.2944), far under the $2 alert |
| If fal bills the mattes at $0.14 a second, as the bbp rows were booked | mattes $0.5133, total $0.5493, move total $0.8437 |

Free, no Bria: gbp-A and gbp-B holds come from the matted clips' own pictures; the three props (gbp-prop-bubble, -pop, -goo) are flat grey and are keyed free by `bake_stage.py --bg flatkey`; trims to each window are applied at bake. One pass each; a matte that fails the edge check is reported to Tom, never re-run on my own.

## Remaining steps after the matte (nothing here spends)

1. Check the four mattes on magenta (hair, fist, gum, no halo), and the two stills.
2. Bake: `tools/clip-bake/gbp_bake.py` (modelled on `csp_bake.py` and `bbu_bake.py`) cuts each bridge to its window (0.0 to 0.6, 0.9 to 1.3, 3.0 to 3.4, 4.5 to 5.0 s), packs the clips, bakes the holds (A, B, C, Copen) and the three props.
3. Wire: `tools/polish/gbp_wire.py` writes `data/moves/move-giant-bubble-gum-pop.json` (bridges, holds, the bubble growing at her lips 1.3 to 2.5 s, floating to the monster, the pop at 3.2 s with the goo on the monster, the line on the C / Copen mouth swap), then `python3 -I tools/movebench/bundle.py` rebuilds `data/move-specs.js`.
4. Tests: `python3 -I tools/movebench/studiomove_test.py giant_bubble_gum_pop`, `python3 tools/smoke.py` (the push changes files the game loads), `python3 tools/clip-audit/unused_voice.py` if a line is wired.
5. Real-fight recording at 951 x 648 (iPhone Duo unfolded sideways, one big monster and three small) with `tools/polish/record.py`, then the separate critic (`loop.py facts`, `packet`, `score`): PASS is every line 7 or more, STOP after 4 rounds or two rounds with no gain.
6. Ship with `tools/ship.py`, a CHANGES entry and the ledger row; Tom watches the Candy Crusher reel, not a single move.

Open for Tom: the line "It was just ONE piece!" is a draft and is not in `data/lines.js`. It is wired only once he approves the words, and then he records it himself.
