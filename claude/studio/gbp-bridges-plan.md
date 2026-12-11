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
