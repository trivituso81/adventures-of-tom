# Neat Freak raw clips, QA (H3 Max 768P, try 1, Bria held)

Spend $2.064 (ledger shows $2.04, it rounds each row to the cent). 15 of 15 clips returned, 768x1344, 24 fps.
Outline overlap of first and last frame with the keyframe sent: 0.90 to 0.94 on every clip (idle to idle 0.93, so 0.93 is this Vibe's ceiling).
Sheets: std-deedee-neat-qa-a.png, std-deedee-neat-qa-b.png.

| Clip | Finding by eye |
|---|---|
| ko1 | Sinks straight onto one knee from frame 3, no upward rise. Fix from the Home Cook prompt held. |
| ko2 | Slides from kneel to seated, ends on target. |
| guard | Frame 3 throws both arms out wide before crossing them. Ends on target. Flag. |
| cast | Both hands rise by frame 4 and end open at chest and side, matches cst.png. |
| run clips | Real strides, ends on the next keyframe. Check in motion. |
| all others | Face, outfit and hair held. |

## Bria v3 cut-outs (2026-12-11, all 15, transparent webm vp9, art/raw/clips/cutout/)
Alpha is in the file (decode with libvpx-vp9; the default ffmpeg decoder drops it). 768x1344, frame counts match the source clips. Outline overlap with the source 0.89 to 0.92 (idle-to-idle ceiling is 0.93). No specks. About 10 percent of subject pixels are soft edge. One small enclosed transparent patch (about 100 to 220 px) beside the hair at the ear in every frame, plus legitimate gaps between arm and torso. No grey fringe, no background rectangle. Bria cost $1.50 for 30.04 s.
