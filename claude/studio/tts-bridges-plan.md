# Three-Tier Showstopper Cake bridges: plan and price (2026-12-10). QUOTED, NOT RUN.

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
