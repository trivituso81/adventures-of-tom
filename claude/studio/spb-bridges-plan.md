# Sheet-Pan Bribe bridges: plan, price and result (2026-12-10). RUN ONCE EACH (kfspb2); no matte yet.

Card c-polishloop7; Tom's approval card t-spbbridge-go. Exact inputs: `claude/studio/spb-bridges.json`. Move spec for later wiring: 5.0 s total; the line "Don't tell the others." from 1.5 s for 1.3 s on spb-B / spb-Bopen mouth swaps; spb-prop-pan.png skids across the floor to the chosen family member.

Method (Animation Studio): `minimax/h3-max/image-to-video`, 768P, first and last frame locked, prompt expansion disabled, seed 1, one pass per bridge, physical motion words only, no left or right words, no emotion words (checked by script).

| Bridge | First frame | Last frame | On screen | Output file when run |
|---|---|---|---|---|
| spb1 | sb-idle | spb-A | 0.0 to 0.6 s | art/raw/clips/spb-bridge1-idle-A-t1.mp4 |
| spb2 | spb-A | spb-B | 0.6 to 1.4 s (release at 0.9 s) | art/raw/clips/spb-bridge2-A-B-t1.mp4 |
| spb3 | spb-B | sb-idle | 4.2 to 5.0 s | art/raw/clips/spb-bridge3-B-idle-t1.mp4 |

Choices made: all three windows (0.6, 0.8, 0.8 s) are shorter than the model's 0.92 s minimum, so each asks for 0.92 s and the game's per-part speed (`parts[].speed`) fits it to the window afterward. In spb2 the diner-counter comparison is written as the literal motion (the pan slides forward along a flat low line at waist height). "The hand without the wristwatch" is the far hand.

Price: fal's estimate is $0.0736 per bridge at the requested 0.92 s ($0.08 per second), $0.22 for the three. fal bills the delivered seconds and can run up to 0.7 s over (the Starter Splash bridges asked 1.5 s and delivered 1.625 s), so the most the three can cost is 3 x 1.62 s x $0.08 = $0.39; expect about $0.25. The price list shows $0.05 per second; the ledger books the higher $0.08. Sheet-Pan Bribe spend so far: $0.00 (the $2 alert is far off). Bria matting is not run; it waits for Tom to look at the raw bridge videos.

## Result (Tom's go, 12-10 16:05; build kfspb2)

Run once each, seed 1, as quoted. Delivered 22 frames, 0.917 s, 768 x 1344, 24 fps each (no overrun), so booked 3 x 0.917 s x $0.08 = $0.22 (Sheet-Pan Bribe total $0.22). Raw files `art/raw/clips/spb-bridge1-idle-A-t1.mp4`, `spb-bridge2-A-B-t1.mp4`, `spb-bridge3-B-idle-t1.mp4`; contact sheet `art/raw/clips/spb-bridges-t1-sheet.png` (every second frame). No Bria matte.

The model fits the 720 x 1280 pictures to 768 wide and crops the height, so first and last frames were compared against the keyframes fitted the same way: mean difference 4.0 to 4.4 grey levels, 0.5 to 0.7 percent of pixels off by more than 40 (compression and resampling). Feet row (1164) and feet x (385) do not move in any frame of any clip.

| Bridge | Reaches its last frame | What happens | Flags |
|---|---|---|---|
| spb1 idle to A | yes | pan comes up from low at his side (not from behind his back), reaches chest height by about frame 11, then holds | eyes closed in frames 5 to 9 (about 0.2 s) |
| spb2 A to B | yes | dip, pan pushed forward, released, slides out of the frame toward the way he faces (gone by frame 21); watch hand stays forward palm up, far hand rises to his mouth | release is at about frame 13 (0.54 s into the clip), not a third of the way in (0.3 s); eyes closed in frames 9 to 15 (about 0.3 s); the pan drops to about knee height as it leaves instead of staying at waist height |
| spb3 B to idle | yes | arms lower, body straightens, head turns to standing; still from about frame 13 | eyes closed in frames 9 to 13; the last 9 frames are a hold |

No broken pose, no duplicate or ghost pan, no pan left in the last frame of spb2. For wiring later: at the 0.8 s window speed (1.15x) the release would land at about 1.07 s on screen, 0.17 s after the planned 0.9 s; starting the clip from about frame 4 (its first frames are a slow dip with the pan still at chest height) would bring it to 0.9 s.
