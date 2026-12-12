# Five-Hundred-Degree Boule bridges: plan and price (2026-12-10). QUOTED, NOT RUN.

Card c-polishloop7; Tom's approval card t-hdbbridge-go. Exact inputs: `claude/studio/hdb-bridges.json`. Move beats: `claude/studio/beats/five_hundred_degree_boule.json` (7.0 s; the line "Oh... that's a good loaf." from 2.45 s for 1.4 s on hdb-B / hdb-Bopen mouth swaps, ending closed at 3.85 s; `hdb-prop-pot.png` slides under the lid, drawn by the game).

Method (Animation Studio): `minimax/h3-max/image-to-video`, 768P, first and last frame locked, prompt expansion disabled, seed 1, one pass per bridge, physical motion words only, no left or right words, no emotion words.

| Bridge | First frame | Last frame | Motion | On screen | Output file when run |
|---|---|---|---|---|---|
| hdb1 | sb-idle | hdb-A | both arms bring the red lid from behind his back into a level two-handed hold in front of his waist | 0.0 to 0.7 s forward; 6.4 to 7.0 s reversed (free) | art/raw/clips/hdb-bridge1-idle-A-t1.mp4 |
| hdb2 | hdb-A | hdb-B | torso leans back as both hands lift the lid upward and to the far side; head tilts down toward the space in front of his waist | 0.7 to 1.2 s forward; 5.4 to 6.0 s reversed (free) | art/raw/clips/hdb-bridge2-A-B-t1.mp4 |

Prompts (exactly as in the JSON):
- hdb1: "Locked camera, flat grey background, feet planted in place. A man in a white apron starts standing with his arms down. In one quick motion both arms bring a round red cast-iron pot lid out from behind his back into a level two-handed hold in front of his waist, knob facing up. His head tilts down slightly toward the lid. His eyes stay open. The motion ends with the lid held still."
- hdb2: "Locked camera, flat grey background, feet planted in place. A man in a white apron holds a round red cast-iron pot lid level in both hands in front of his waist, knob facing up. His upper body leans back as both hands lift the lid upward and out to the far side of his body until it is upright beside his shoulder. His head tilts down toward the space in front of his waist. His eyes stay open. The motion ends with the lid held still."

Choices made (mine): windows are 0.5 to 0.7 s, shorter than the model's 0.92 s minimum, so each asks 0.92 s and the game's per-part speed fits it afterward (about 1.3x and 1.84x). The hold 1.2 to 5.4 s is the hdb-B still, the mouth swaps to hdb-Bopen on the take. Added "His eyes stay open" because the Pastry-Torch bridges closed the eyes for 0.12 to 0.25 s; it is a physical statement, not an emotion word. hdb-B's feet match the standing feet, so "feet planted in place" is kept in both.

Price (fal estimate_cost, exact for the input): $0.0736 per bridge at 0.92 s ($0.08 per second), $0.1472 for both. fal bills delivered seconds and has run over before, so the most the two can cost is 2 x 1.625 s x $0.08 = $0.26 (also an exact estimate); the ledger books the real figure. Expect $0.15 to $0.26. Five-Hundred-Degree Boule spend so far: $0.00 in the ledger. No Bria matte is run: it is held until both raw bridges pass visual QA. Nothing is baked or wired into Battle 3.

## Result (Tom's go, 12-10 16:49; build kfhdb2)

Run once each, seed 1, prompts exactly as in `hdb-bridges.json`. Each came back as 22 frames, 0.917 s, 768 x 1344, 24 fps (no overrun), so booked 2 x 0.917 s x $0.08 = $0.15 (Five-Hundred-Degree Boule total $0.15). Raw files `art/raw/clips/hdb-bridge1-idle-A-t1.mp4`, `hdb-bridge2-A-B-t1.mp4`; every-frame contact sheet `art/raw/clips/hdb-bridges-t1-sheet.png` (bridge 1 on top, bridge 2 below). No Bria matte, nothing baked or wired.

Checked on the real frames (the 720 x 1280 keyframes fitted to 768 wide and cropped to 1344 high, the same way as the earlier bridges): first and last frames match their keyframes (mean difference 4.2 to 4.3 grey levels, 0.5 to 0.8 percent of pixels off by more than 40). Feet row 1163 to 1164 in every frame of both bridges (no slide). Both bridges settle on their last frame by frame 10 and hold it (diff to last under 2 grey levels from frame 10).

| Bridge | Reaches its last frame | What happens | Flags |
|---|---|---|---|
| hdb1 idle to A | yes | frames 0 to 3: hand to hip; the lid comes into view at his near hip in frame 4, held by the wristwatch hand, the far arm hidden behind his body; frames 5 to 9 it swings from upright to flat; both hands hold it level at his waist from frame 10 | eyes closed frames 5 to 8 (about 0.17 s) despite "eyes stay open"; the lid comes from his side, not clearly from behind his back; frames 8 to 9 the lid is a motion smear (frame 9 a flat red blur, knob not visible) |
| hdb2 A to B | yes | the lid tips edge-on (frames 3 to 5), then turns upright as both hands lift it (frames 6 to 10); torso leans slightly back; head tilted down; B reached at frame 10 | eyes closed frames 5 to 7 (about 0.12 s); frames 4 to 5 the lid is a thin smear edge-on; at frame 6 the lid is a foreshortened ellipse with a soft edge |

Lid and hands (the check for warping): in every frame there is one lid, one pair of hands plus the far arm hidden in bridge 1 frames 4 to 7, no duplicate or ghost lid, no extra or detached hand; the red enamel and knob stay one object. The knob reads silver in hdb-A and black in hdb-B (the two keyframes draw it differently), so it changes colour during bridge 2. For wiring later: the first 3 and last 11 frames of each bridge are near-holds.
