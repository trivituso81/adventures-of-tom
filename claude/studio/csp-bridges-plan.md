# Crunchy Sugar-Cube Pop: bridge plan and quote (gracekf1t, 2026-12-10)

Card c-gracekf1. Grace, Squishy Collector, Skill 3, 7.0 s. Data: `claude/studio/csp-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/csp-keyframes-prep.md`. Nothing spent.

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
