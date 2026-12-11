# Pastry-Torch Creme Brulee bridges: plan and price (2026-12-10). QUOTED, NOT RUN.

Card c-polishloop7; Tom's approval card t-ptbbridge-go. Exact inputs: `claude/studio/ptb-bridges.json`. Move beats: `claude/studio/beats/pastry_torch_creme_brulee.json` (7.0 s; the line "Just a little toasty." from 1.0 to 2.2 s on ptb-B / ptb-Bopen mouth swaps; the flame is `ptb-prop-flame.png`, drawn by the game).

Method (Animation Studio): `minimax/h3-max/image-to-video`, 768P, first and last frame locked, prompt expansion disabled, seed 1, one pass per bridge, physical motion words only (no left or right, no emotion words).

| Part | Pictures | On screen | Source | Speed to fit |
|---|---|---|---|---|
| ptb1 | sb-idle to ptb-A, torch swings out from behind his back to his chest | 0.0 to 0.6 s | new bridge `art/raw/clips/ptb-bridge1-idle-A-t1.mp4` | about 1.53x |
| ptb2 | ptb-A to ptb-B, squeezes the trigger, braces, leans back | 0.6 to 1.0 s | new bridge `ptb-bridge2-A-B-t1.mp4` | about 2.29x |
| hold | ptb-B, mouth swaps to ptb-Bopen on the syllables of "Just a little toasty." | 1.0 to 3.1 s (line 1.0 to 2.2 s) | stills | none |
| flame | `ptb-prop-flame.png` from the nozzle tip, pointing away from the nozzle toward the monster | 1.0 to 3.1 s | game-drawn stage object | none |
| ptb3 | ptb-B to ptb-A, torch back upright | 3.1 to 3.6 s | ptb2 played backward (free) | about 1.83x |
| hold | ptb-A | 3.6 to 6.3 s | still | none |
| ptb4 | ptb-A to sb-idle, torch back behind his back | 6.3 to 7.0 s | ptb1 played backward (free) | about 1.31x |

Choices made (all mine, per the working agreement): the two return parts are the entry bridges played backward, as the beat sheet says ("the squeeze played backward"; "the entry clip played backward"), so only two paid videos are needed, as with Proofing-Drawer Warmth. All four windows (0.4 to 0.7 s) are shorter than the model's 0.92 s minimum, so each bridge asks for 0.92 s and the game's per-part speed (`parts[].speed`) fits it to the window afterward. The flame anchor is the nozzle tip of ptb-B at (70, 601) in the 720 x 1280 frame; the flame picture's hot blue tip is at (691, 641) and goes on that point; the game scales the flame to reach the target. ptb2 asks for a wide braced stance, so it drops "feet planted in place" (ptb-B's feet are wider than the standing feet; see the prep record).

Price (same model and length as the pdw and spb quotes): $0.0736 per bridge at 0.92 s ($0.08 per second), $0.1472 for both. fal bills delivered seconds and has run up to 0.7 s over, so the most the two can cost is 2 x 1.625 s x $0.08 = $0.26; the ledger books the higher figure. Expect $0.15 to $0.26. Pastry-Torch Creme Brulee spend so far: $0.00. No Bria matte is run; it waits for Tom to look at the two raw bridge videos. Nothing is baked or wired into the game until the bridges are matted and approved (the game plays an assembly only when every clip is baked).
