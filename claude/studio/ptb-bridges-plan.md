# Pastry-Torch Creme Brulee bridges: plan and price (2026-12-10). RUN ONCE EACH (kfptb2); no matte yet.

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

## Result (Tom's go, 12-10 16:21; build kfptb2)

Run once each, seed 1, prompts exactly as in `ptb-bridges.json`. Each came back as 22 frames, 0.917 s, 768 x 1344, 24 fps (no overrun), so booked 2 x 0.917 s x $0.08 = $0.15 (Pastry-Torch Creme Brulee total $0.15). Raw files `art/raw/clips/ptb-bridge1-idle-A-t1.mp4`, `ptb-bridge2-A-B-t1.mp4`; every-frame contact sheet `art/raw/clips/ptb-bridges-t1-sheet.png` (bridge 1 on top, bridge 2 below). No Bria matte.

Checked on the real frames (the 720 x 1280 keyframes fitted to 768 wide the same way the model does): first and last frames match their keyframes (mean difference 4.1 to 4.3 grey levels, 0.4 to 0.6 percent of pixels off by more than 40, compression and resampling). Feet row 1164 never moves in bridge 1; in bridge 2 the feet slide apart by frame 6 and end exactly on ptb-B's stance (foot columns 198 to 592 = ptb-B's 185 to 555 scaled), one foot lifts at most 5 px.

| Bridge | Reaches its last frame | What happens | Flags |
|---|---|---|---|
| ptb1 idle to A | yes | the torch comes into view at his near hip (frames 7 to 9), swings up with the nozzle first, and both hands take it at his chest by frame 12, then holds | eyes closed in frames 3 to 8 (about 0.25 s); it comes from his side, not from behind his back |
| ptb2 A to B | yes | the torch tips forward and down as the nozzle swings from pointing up to pointing forward (frames 4 to 7), then comes level; the wristwatch hand is on the trigger throughout; he widens his stance and leans back by frame 11, then holds | eyes closed in frames 6 to 8 (about 0.12 s); the nozzle dips to about hip height for 2 frames on its way level |

Torch and hands in bridge 2 (the check Tom asked for): the orange canister stays joined to the black handle and the silver nozzle in every frame; the wristwatch hand stays on the trigger grip and the far hand stays under the barrel; no warping of the canister, no duplicate or ghost torch, no detached or extra hand. The torch grows from the small one in ptb-A to the oversized one in ptb-B during frames 3 to 7 (the two keyframes draw it at different sizes; the video blends between them). For wiring later: the first and last 3 frames of each bridge are holds.
