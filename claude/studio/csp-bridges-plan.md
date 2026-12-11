# Crunchy Sugar-Cube Pop: bridge plan and quote (gracekf1t, 2026-12-10)

Card c-gracekf1. Grace, Squishy Collector, Skill 3, 7.0 s. Data: `claude/studio/csp-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/csp-keyframes-prep.md`. Raw bridges made 12-10 20:42 on Tom's Go ($0.2752 booked, gracekf1u); not matted.

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge.

## Timeline (7.0 s)

| Seconds | Part | Source | Cost |
|---|---|---|---|
| 0.0 to 0.6 | Bridge 1: both hands bring the cube from behind her back to her chest | csp1, standing to csp-A, 0.92 s clip at about 1.53x | $0.0736 |
| 0.6 to 1.1 | Bridge 2: lunge and punch, cube crushed in the far fist; crunch at 1.1 s | csp2, csp-A to csp-B, 0.92 s clip at about 1.84x | $0.0736 |
| 1.1 to 2.2 | Hold the hit pose | csp-B still | free |
| 2.2 to 2.8 | Bridge 2 played backward, then face swap to csp-C | csp2 reversed (reuse plus reverse), about 1.53x | free |
| 2.8 to 5.4 | Hold csp-C; line "Crunchy ones are the BEST." from 2.9 s for 1.6 s | csp-C / csp-Copen mouth swap | free |
| 5.4 to 7.0 | Bridge 3: cube goes behind her back, arms come down | csp3, csp-C to standing, asked as 1.6 s so it plays at 1.0x | $0.128 |

Decision (mine): Bridge 3 is asked at 1.6 s, not the 0.92 s minimum, so its two-step motion plays at real speed instead of slowed to 0.58x (about 14 pictures a second). It adds $0.054.

## Quote

| Item | Price |
|---|---|
| 3 unique bridges (fal estimate, exact, list price) | **$0.2752** |
| Free reverse reuse | $0.00 |
| Worst case if billed on delivered length (up to +0.7 s each) | $0.44 |
| Spent on this move so far (ledger) | $0.00 |

Logging: each paid bridge is a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add crunchy_sugar_cube_pop ...`); `spend.py` prints ALERT when the move passes $2. Bria matting comes later, priced after Tom's raw-bridge QA.

## Prompts

Physical motion words only; no left or right words; no emotion metaphors. Full text in `csp-bridges.json`.

## Still missing

`csp-prop-crunch.png` (the tangerine-orange and white crunch burst) was not in the zip. Needed only for wiring (Step 3).

## Raw bridges (gracekf1u, 2026-12-10)

Made once each on Tom's Go, $0.2752 booked (move total $0.27). Files: `art/raw/clips/csp-bridge1-idle-A-t1.mp4`, `csp-bridge2-A-B-t1.mp4`, `csp-bridge3-C-idle-t1.mp4`.

| Bridge | Delivered | What the frames show | Verdict |
|---|---|---|---|
| 1 standing to csp-A | 0.917 s, 22 pictures | Cube pops into the far hand at her side (pictures 1 to 2), not from behind her back; up to the chest by 8, held on csp-A 10 to 21; eyes shut in a smile 5 to 9; feet steady | Usable. Same entry as bbp bridge 1, which you accepted. |
| 2 csp-A to csp-B | 0.917 s, 22 pictures | Holds A 0 to 3, lunge with the cube raised by her face as a wind-up 4 to 7, full punch at 9, holds B 10 to 21; one cube, no duplicate; feet land on B's spot | Passes. Free bake trim so full reach lands on the 1.1 s crunch. |
| 3 csp-C to standing | 1.625 s, 39 pictures | Bangle hand takes the cube to her hip 9 to 17, out of sight behind the hip at 18; hand on hip 18 to 22; arms at her sides from 24, idle held 24 to 38; eyes shut in a smile 13 to 23 | Passes. |

Next: Bria matte only after Tom's look (t-cspbridge-look). Still missing: csp-prop-crunch.png.
