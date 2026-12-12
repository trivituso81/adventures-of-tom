# Little Pinch! Syringe Poke: matte, bake and wire (deedeekf5, card c-deedeekf5, 2026-12-11)

Tom's GO (19:03): up to $0.13 ($0.1178 quoted) for a transparent Bria matte of bridge 2 t1 and the lps stills.

| What | Endpoint | Request id | Spend |
|---|---|---|---|
| Bridge 2 t1 whole clip (22 pictures) | bria/video/background-removal/v3 | 01a26835-b58c-7022-9d9c-e2815d8750cb | $0.0458 |
| lps-A | fal-ai/bria/background/remove | 01a26835-b589-7bf3-88bc-198bd57fb181 | $0.018 |
| lps-B | fal-ai/bria/background/remove | 01a26835-b58d-7ed3-8d58-4c1d3a6c5eb4 | $0.018 |
| lps-prop-pinch | fal-ai/bria/background/remove | 01a26835-b590-7673-848b-39a349b24382 | $0.018 |
| lps-Aopen | not matted: takes lps-A's alpha (Tom 19:03) | none | $0 (saved $0.018) |
| This card | | | $0.0998 (quote $0.1178, cap $0.13) |

Whole move so far: $0.31 of fal (two bridges $0.1472, the dropped retry $0.0736, matte $0.0998).

Checks: the four corners of every video frame (22) and of the three cut-outs are transparent or exact key; no retries.

Timeline wired (tools/polish/lps_wire.py): run in 0.45, flash 0.1, lps-A and lps-Aopen with the line from 0.45 to 2.8, bridge 2 forward 2.8 to 3.05, lps-B 3.05 to 3.15 (hit: punch, Pinched!, burst at the needle tip, freeze, shake, squash), bridge 2 backward 3.15 to 3.35, lps-A 3.35 to 3.52, flash 3.52 to 3.62, run home to 4.0.

Two changes from Tom's locked timeline, with reasons:
1. The baked line "Retired registered nurse! Little pinch!" is 3.6 s with a one second pause, not 1.8 s. It starts at 0.45 so "Little pinch!" lands on the lunge and ends at the hit. A 1.8 s recording would be needed to keep 0.95 to 2.75.
2. lps-B is held 0.1 s, not 0.05 s: the move file schema floor for a part is 0.1 s. The back part is 0.2 s instead of 0.25 s.

Flags for his eye: the feet slide about 50 px at the lunge (lps-B stands 72 px right of lps-A), a brief eye close in bridge 2.
Tests: python3 -I tools/movebench/lps_test.py. Recording: python3 -I tools/polish/record.py little_pinch_syringe_poke --sizes 951x648.
