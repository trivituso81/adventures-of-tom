# Three-Tier Showstopper Cake bridges: plan, price and result (2026-12-10). RUN ONCE EACH (kfttsx2); no matte yet.

Card c-polishloop7; Tom's approval card t-ttsbridge-go. Exact inputs: `claude/studio/tts-bridges.json`. Move beats: `claude/studio/beats/three_tier_showstopper.json` (Capstone, 10.0 s after the 1.5 s banner; the line "Cake for everyone!" from 5.05 s for 1.3 s on tts-A / tts-Aopen mouth swaps, ending closed at 6.35 s; `tts-prop-slice.png` flies to each family member, drawn by the game; the three-tier cake on its brass cart already exists).

Method (Animation Studio): `minimax/h3-max/image-to-video`, 768P, first and last frame locked, prompt expansion disabled, seed 1, one pass per bridge, physical motion words only, no left or right words, no emotion words (script-checked).

| Bridge | First frame | Last frame | Motion | On screen | Output file when run |
|---|---|---|---|---|---|
| tts1 | sb-idle | tts-A | both arms swing outward to waist height, palms turning upward, torso upright | 2.2 to 3.2 s (1.0 s) | art/raw/clips/tts-bridge1-idle-A-t1.mp4 |
| tts2 | tts-A | tts-B | upper body hinges forward into a bow, near arm sweeps across the waist over the apron to the chest, far arm (wristwatch) sweeps out to the side, eyelids close into a full grin | 7.4 to 8.8 s (1.4 s) | art/raw/clips/tts-bridge2-A-B-t1.mp4 |

Return, 8.8 to 10.0 s (free): bridge 2 played backward (tts-B to tts-A) at 2x speed for 8.8 to 9.5 s, then bridge 1 played backward (tts-A to sb-idle) at 2x for 9.5 to 10.0 s. The mouth swap on tts-A / tts-Aopen is the hold between 3.2 and 7.4 s.

Prompts (exactly as in the JSON):
- tts1: "Locked camera, flat grey background, feet planted in place. A man in a white apron and a black t-shirt starts standing with both arms down. Both arms swing outward and wide open to waist height with the palms turning upward while his torso stays upright. His eyes stay open. The motion ends with both arms held still."
- tts2: "Locked camera, flat grey background, feet planted in place. A man in a white apron and a black t-shirt stands with both arms held wide open at waist height, palms up. His upper body hinges forward into a deep bow. His near arm sweeps in across his waist over the apron until the hand rests flat against his chest. His far arm, the one wearing the wristwatch, sweeps out to the side with the palm up. His eyelids close and his mouth spreads into a full grin. The motion ends with the pose held still."

Choices made (mine): (1) Each bridge asks exactly its window (1.0 s and 1.4 s), no speed change needed on the forward pass; the returns run at 2x because 1.2 s is all the time left for 2.4 s of footage. (2) The request put the wristwatch on the near arm; in tts-A and tts-B the watch is on the arm that ends out to the side (the far arm) and the near arm ends flat on the chest, so the last frame wins and the prompt names the watch on the far arm. (3) Dropped "as the cake cart stops" and "peaking" from bridge 1: the cart is drawn by the game and the phrase is not a body movement. (4) Added "His eyes stay open" to bridge 1 only (the A pose has open eyes); bridge 2 closes them by design.

Price (fal estimate_cost, exact for the inputs): tts1 1.0 s = $0.08, tts2 1.4 s = $0.112, total $0.192. fal bills delivered seconds and has run over before (the clips billed 1.625 s each), so the most the two can cost is 2 x 1.625 s x $0.08 = $0.26. Expect $0.19 to $0.26. Three-Tier Showstopper Cake spend so far in the ledger: $0.00. No Bria matte is run: it is held until both raw bridges pass visual QA. Nothing is baked or wired into Battle 3.

## Result (kfttsx2, 2026-12-10 16:5x)

Tom (12-10 16:51) approved the quote in chat and changed bridge 2's wording: no near or far, the arms named by the wristwatch ("the arm wearing the black wristwatch sweeps outward and holds open to the side", "the bare arm without a wristwatch sweeps inward and folds flat across the white apron over the chest"). JSON updated to that wording (script-checked: no left, right, near, far). Both bridges run once, seed 1, 768P, prompt expansion off. Raw files: `art/raw/clips/tts-bridge1-idle-A-t1.mp4` and `tts-bridge2-A-B-t1.mp4` (768 x 1344, 24 fps, 39 frames, 1.625 s each: the model delivers 1.625 s whatever is asked, so the windows 1.0 s and 1.4 s are met by the game's per-part speed, about 1.6x and 1.16x, or by trimming the hold). Contact sheet: `claude/studio/tts-bridges-contact.png`.

Cost: both billed at the 1.625 s the model delivered, $0.13 each (estimate at $0.08 per second; fal reports no charge), booked $0.26, the ceiling quoted. Three-Tier Showstopper Cake total $0.26 (under the $2 alert). No Bria matte run.

Looked at all 78 frames (every 3rd on the sheet, endpoints and the middle numerically): feet row 1164 to 1165 and x-center 385 to 385.5 throughout, the same as the keyframes scaled to 768 x 1344.
- Bridge 1: arms swing out and the palms turn up by about 0.6 s, then the pose is held to the end and matches tts-A. His eyes close for about 0.15 s around 0.25 to 0.4 s although the prompt said they stay open (a blink); the head stays turned.
- Bridge 2: bow and arm moves finish by about 0.9 s: the arm wearing the watch ends out to the side with the palm up, the bare arm folds across the apron to the chest, eyes shut with a wide open-mouth laugh mid-clip that settles to the closed grin of tts-B at the end. The open mouth mid-clip is not in either keyframe; hidden by the speed-up and the mouth swap is not used at this point (the line is spoken from 5.05 s, before this bridge).
- No broken pose, no extra limb, no prop. The two last frames match tts-A and tts-B by eye.

## Matte, bake and wire (kfttsx3, 12-10)
Tom (12-10 17:01) approved both raw bridges. Trimmed before matting to the active motion (bridge 1 frames 0 to 19 = 0.833 s, bridge 2 frames 0 to 22 = 0.958 s; outline overlap with the last frame .970 and .977), Bria v3 Transparent webm_vp9, $0.117 + $0.134 = $0.25 (Three-Tier total $0.51). Matted files and the trimmed sources: art/raw/keyframes/star-baker/bridges/tts1-idle-A and tts2-A-B (.mp4, -matte.webm). Bridge 1's blink (frames 6 to 12) gets the open eyes of the keyframes pasted; bridge 2's shut eyes are the bow's grin and stay. Bake `python3 -I tools/clip-bake/tts_bake.py <work>`, wire `python3 tools/polish/tts_wire.py` then `python3 -I tools/movebench/bundle.py`, test `python3 -I tools/movebench/three_tier_test.py`.
