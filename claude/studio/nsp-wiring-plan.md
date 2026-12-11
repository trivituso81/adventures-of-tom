# nsp (NeeDoh Stretch Pass): wiring plan, Tom 2026-12-10 19:33 (card c-gracekf1)

Tom dropped H3 Max for bridge 3b (no more video spend on it). Failed 3b tries stay in the repo as evidence only: `art/raw/clips/nsp-bridge3b-B1-C-t1.mp4`, `nsp-bridge3b-B1-C-t2.mp4`, also `nsp-bridge1b-A0-A-t1.mp4`, `nsp-bridge3-B-C-t2.mp4`, `-t3.mp4`, `-bridge1-idle-A-t1/t2.mp4`. Never baked, never wired.

## Timeline (5.0 s, move:needoh_stretch_pass, Skill 1)

| On screen | Part | Source | How |
|---|---|---|---|
| 0.0 to 0.4 s | reach | bridge 1a, idle to nsp-A0 (22 pictures, 0.917 s) | played at about 2.3x; she ends with both hands behind her waist |
| 0.4 to 0.5 s | flash | game | a flash of about 0.1 s hides the ball appearing: the jump from nsp-A0 to nsp-A is under it |
| 0.5 to 1.5 s | stretch | bridge 2, nsp-A to nsp-B (approved) | speed about 0.92 |
| 1.5 to 1.72 s | gather | bridge 3a, nsp-B to nsp-B1 (approved) | played at about 4.2x (about 100 pictures a second, over the 8 minimum) |
| 1.72 s | release | game | the ball (nsp-prop-needoh) is launched from the ball's position in nsp-B1 with a brief pop and flash |
| 1.72 to 1.81 s | beat | still nsp-B2 (hands halfway out, open, no ball) | held 0.09 s, no video |
| 1.81 to 3.6 s | hold | still nsp-C, nsp-Copen mouth swap | snaps to C at 1.81 s; "Tag! You're it!" (ElevenLabs Ivy) from 2.0 s for 1.1 s on the C / Copen mouth swap |
| 3.6 to 5.0 s | lower | bridge 4, nsp-C to standing (approved) | speed about 0.66 |

Stage: the ball flies high over the family's heads from the ball position in nsp-B1 to the chosen member (never cut by the video edge, Grace never reaches toward the family), lands with a soft squish and a glow (`glow` on target, the contact step), and that member jumps up the turn bar (the move's rule: `hits: 0`, support). Anchor `ballhand` is measured on the baked last picture of 3a: ball centre x 274.2, y 644.8 on the 720 x 1280 keyframe (95.3 px toward the viewer's left of her feet centre 369.5, 450.2 px above her feet row 1095, that is 11.4 and 53.8 figure rows at 8.37 px a row); the unit and sign are checked against the baked frame, as bbp's `bunhand` was.

## Why it is not applied yet

The game plays an assembly only when every clip and still of it is baked (docs/MOVE_FILES.md); until then the move plays its own `body` section (the old clip). The bake needs the Bria matte first, so the wiring is written and tested in the same push as the bake, after Tom's Go on the Bria quote. Scripts to write then, modelled on bbp: `tools/clip-bake/nsp_bake.py` (clips grace_nsp_reach, grace_nsp_stretch, grace_nsp_gather, grace_nsp_lower; stills B2, C, C with Copen mouth; the ball from nsp-prop-needoh.png by `bake_stage.py --bg flatkey`) and `tools/polish/nsp_wire.py` (the assembly above, the line `needoh_stretch_pass: ["Tag! You're it!"]` in `data/lines.js` with its `say` step in the same change, `python3 -I tools/movebench/bundle.py`, `studiomove_test.py needoh_stretch_pass`, `spec_test.py`, `assembly_test.py`, `golden_test.py`, a recording at 951 x 648, the separate critic, the Battle Lab SOLO > Grace > REEL entry).

## Bria quote (nothing run)

`bria/video/background-removal/v3`, whole clip, Transparent, webm_vp9: listed $0.05 a second.
`fal-ai/bria/background/remove` for stills: listed $0.018 a picture. fal has no request estimate for either, so these are list prices.

| What | Count | List price | At the $0.14 a second earlier bookings used |
|---|---|---|---|
| Clips 1a, 2, 3a, 4 (0.917 s each, 3.667 s) | 4 | $0.1834 | $0.5134 |
| Stills nsp-B2, nsp-C, nsp-Copen (the three that are held or lip-synced on their own) | 3 | $0.054 | $0.054 |
| nsp-A0, nsp-A, nsp-B1 | 0 | no cutout: each is the last picture of a matted clip | |
| nsp-prop-needoh | 0 | free: keyed by `bake_stage.py --bg flatkey`, as the bbp bun was | |
| **Total** | 7 | **$0.2374** | **$0.5674 (ceiling to book)** |
