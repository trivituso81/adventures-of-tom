# Jazz-Hands Cartwheel: bridge plan and quote (jhckf1, 2026-12-11)

Card c-jhckf1. Grace, Stage Performer, Basic (`jazz_hands_cartwheel`, code jhc), 4.0 s. Data: `claude/studio/jhc-bridges.json` (also `art/raw/keyframes/grace-stage-performer/jhc-bridges.json`; prompts and exact inputs). Keyframes: `claude/studio/jhc-keyframes-prep.md`. **Quote only. Nothing is spent until Tom taps Go on t-jhcbridge-go.**

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, physical motion words only, no left or right word, no feelings.

## Timeline (4.0 s)

| Seconds | Part | Source | Cost |
| --- | --- | --- | --- |
| 0.0 to 0.5 | Bridge 1: gpf-idle to jhc-B, she kicks into a cartwheel, hands to the floor, legs up into a V (the game carries her to the monster) | jhc1, 0.92 s clip at about 1.8x | $0.0736 |
| 0.5 | Hit: her feet pass over the monster's head; game draws the hit burst and the Airborne status | engine, free | free |
| 0.5 to 0.9 | Bridge 2: jhc-B to jhc-C, legs come over, she lands, jazz hands | jhc2, 0.92 s clip at about 2.3x | $0.0736 |
| 0.9 to 2.9 | Hold jhc-C; line "Ta-Ta, are you WATCHING?" (ElevenLabs Ivy) from 1.0 s for 1.6 s, jhc-C / jhc-Copen swapped by the engine, ending closed | stills, free (the line is a voice take, priced separately) | free |
| 2.9 to 3.3 | Bridge 3: jhc-C to gpf-idle, hands come down to her sides | jhc3, 0.92 s clip at about 2.3x | $0.0736 |
| 3.3 to 3.7 | Her existing run video takes her home | existing, free | free |
| 3.7 to 4.0 | Standing at home | gpf-idle, free | free |

## Quote

| Item | Price |
| --- | --- |
| 3 bridges at the model's 0.92 s minimum, $0.08 a video second (fal estimate_cost on 12-11, 3 requests, confidence exact, list price before discounts) | **$0.2208** ($0.0736 each) |
| Worst case if billed on delivered length (up to 1.62 s each) | $0.3888 |
| Spent on this move so far (ledger) | $0.00 |
| Bria matting (3 video mattes and 3 stills B, C, Copen), only after Tom has looked at the raw bridges | about $0.19 (carried from ovs, not re-priced) |

Each paid bridge becomes a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add jazz_hands_cartwheel ...`); an ALERT prints above $2.

## Prompts (one per bridge, full text in the json)

| Bridge | Motion |
| --- | --- |
| 1 | Standing, arms relaxed. One smooth motion: both hands plant flat on the floor with straight arms while her legs swing up and apart into a wide V, upside down and side-on, ponytail hanging. Ends in that pose. |
| 2 | Upside down on both hands, legs in a V. Her legs swing over and down, she lands on both feet apart with knees slightly bent, rises upright, both hands spring up beside her face with fingers spread and palms to the camera, big smile. Ends in the landing. |
| 3 | Landing pose with jazz hands. Her hands lower smoothly to her sides, feet come together, knees straighten, mouth closes into a small closed smile. Ends standing. |

## Decisions (mine)

* All three bridges ask the 0.92 s minimum and are sped to the window; the fastest is about 2.3x, under the 4x limit and far over 8 pictures a second.
* The prompts name her leotard, shorts and ponytail once and nothing else about her; the pictures hold the look. Both hands move together, so no prompt names one hand.
* The first frame of bridge 1 and the last frame of bridge 3 is `gpf-idle.png` (the performer idle you attached), not the everyday-clothes anchor, so the leotard matches in every frame.

## Risks to know before Go

| Risk | Evidence | What I would do |
| --- | --- | --- |
| Bridge 1 is a real cartwheel; the model may rotate the wrong way, turn her to face the camera, lift a hand off the floor or add a limb | the sst and ovs bridges had limbs and props misbehave mid-motion | Run once. If it breaks, stop and report, no second seed on my own. |
| Bridge 2 must turn her from side-on and upside down to facing the camera, landing on both feet | same | Same rule. |
| jhc-C has fairly straight legs where the brief asked for slightly bent knees | seen in the frame | Not redrawn; bridge 2's prompt asks for slightly bent knees in the landing, and the last frame is locked to jhc-C. |
| The held pose lasts 2.0 s (0.9 to 2.9 s) with only the mouth moving | timeline | Free to adjust in wiring (a small sway is the engine's, not a video). |

## Run 1 result (jhckf2, 12-11 10:08)

Tom's Go on t-jhcbridge-go (10:06): zip mapping, scaling to 752 px, the gpf-idle name, no redraw of jhc-C and the line "Ta-Ta, are you WATCHING?" approved; one pass per bridge, no extra seeds, no Bria. Three H3 Max passes, seed 1, 0.92 s, 768x1344, 22 frames at 24 fps, no retry. List price $0.2208 (ledger rows $0.07 each, $0.21 for the move). Files: `art/raw/clips/jhc-bridge1-stand-B-t1.mp4`, `jhc-bridge2-B-C-t1.mp4`, `jhc-bridge3-C-stand-t1.mp4`. Request ids are in `jhc-bridges.json`. Strips: `jhc-bridge1-t1-strip.jpg`, `jhc-bridge2-t1-strip.jpg`, `jhc-bridge3-t1-strip.jpg`; zoom: `jhc-bridges-t1-zoom-mid.jpg`.

| Bridge | What I saw in the frames (Tom's eye decides) |
| --- | --- |
| 1 gpf-idle to jhc-B | Ends on jhc-B and holds it from frame 16. The cartwheel goes the right way, both hands on the floor, legs up into the V. **Possible fail:** at frame 8 the head becomes a smeared egg shape with no clear face, and frames 9 to 11 show a loose swirl of hair. Eyes shut frames 6 to 9 (not asked). |
| 2 jhc-B to jhc-C | Ends on jhc-C. **Possible fail:** at frames 9 to 12 a large mass of hair hangs over her body and hides her face and most of her torso, with smeared edges at frame 12. Upright by frame 13, arms out at 15 and 16, jazz hands from frame 17. Feet are not clearly apart in the landing. |
| 3 jhc-C to gpf-idle | Clean. Hands lower smoothly, feet stay put, no warp, no extra limb. Eyes shut frames 6 to 13 (not asked). |

No retry made (no second seed on my own). Bria matte, not run: three video mattes (about $0.1375) plus three stills B, C, Copen (about $0.054), about $0.19 in all, carried from ovs and sst, not re-priced.

## Route change: midpoint keyframes (jhckf3 prep, 12-11 10:24)

Tom's QA (10:14): bridge 3 PASS and kept; bridge 1 FAIL (egg face 0.29 s, far arm fuses with far leg 0.38 to 0.46 s); bridge 2 FAIL (hair-curtain somersault 0.30 to 0.40 s, melted face 0.50 s). He chose two sideways 90-degree midpoint keyframes, made fresh by Gemini from gpf-idle (not from jhc-B). Files `jhc-A.png` (head and torso tilted sideways, a planted hand, the other hand reaching to the floor, both legs in a scissor) and `jhc-B2.png` (one slipper planted, a planted hand, the other arm up, trailing leg up, head open to the viewer). Tool: `tools/polish/jhc_mid_prep.py`; numbers: `claude/studio/jhc-mid-prep.json`.

Prep: box resize to 720x1280, border grey snapped to #808080 (no enclosed pockets needed), scaled 0.9869 about the lowest contact row (the same factor the idle needed; a sideways figure has no standing height to measure), lowest floor contact on row 1095. piccheck: both PASS (A feet row 1094, B2 1095). Sheet: `jhc-keyframes-sheet.jpg` (idle, A, B, B2, C, Copen).

| Bridge | From, to | Motion (physical words, no left or right, no feelings) |
| --- | --- | --- |
| 1a | gpf-idle to jhc-A | tilts sideways at the hips, one hand plants flat under the shoulder, both legs lift into a wide open scissor |
| 1b | jhc-A to jhc-B | second hand plants beside the first, both legs swing up and together into an upside-down wide V, handstand |
| 2a | jhc-B to jhc-B2 | legs rotate down sideways, one foot lands flat, one hand stays planted, the other arm lifts |
| 2b | jhc-B2 to jhc-C | planted hand pushes off, trailing foot lands beside the leading foot, torso rises upright, both hands to shoulder height, fingers spread |
| 3 | jhc-C to gpf-idle | unchanged, PASS (t1) |

All four: minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion off, first and last frame locked, 0.92 s. Exact quote $0.2944 ($0.0736 each, list). Worst case if billed at 1.62 s each: $0.5184. Spent so far on this move: $0.21. Nothing is run until Tom's Go.

Timing: 1a, 1b, 2a, 2b share the old 0.5 s and 0.9 to 2.9 s windows, so each clip plays at about 2x to 3.7x in the game (parts[].speed, under the 4x limit); the 0.5 s hit now falls at the end of 1b. Wiring is decided after QA.

Risks: (1) head size: the new frames' heads look slightly larger than the idle's, since Gemini drew the head closer (scale was set by the idle factor, not measured on the head). (2) jhc-A has her head on the far side from jhc-B2's, so 1b and 2a must turn her over the top of the handstand; that is the thing to watch.

## Midpoint run result (jhckf3 / c-jhcmid2, 12-11 10:40)

Tom's Go on t-jhcmid-go (10:32). Head check first: face area (skin blob, neck and arms separated by erosion) of jhc-A and jhc-B2 measured 0.88 and 0.97 of the idle's, while eye size was bigger and eye distance about 1.05x, so the measures disagree and none shows oversize; I did not rescale (a rescale to match face area would have been UP by 3 to 10 percent). piccheck unchanged: both PASS. Four H3 Max passes, seed 1, 0.92 s, 768x1344, 22 frames, no retry, no Bria. List price $0.2944; ledger $0.07 each, move total $0.49, no ALERT. Files `art/raw/clips/jhc-bridge1a-stand-A-t1.mp4`, `jhc-bridge1b-A-B-t1.mp4`, `jhc-bridge2a-B-B2-t1.mp4`, `jhc-bridge2b-B2-C-t1.mp4`; strips `jhc-bridge1a-t1-strip.jpg` to `jhc-bridge2b-t1-strip.jpg`; zoom `jhc-bridges-t1b-zoom.jpg`.

| Bridge | What I saw (Tom's eye decides) |
| --- | --- |
| 1a idle to A | Reaches jhc-A by frame 15 and holds. Hair smears a little at frames 12 to 14, eyes shut 7 to 14. No fused or extra limb. |
| 1b A to B | Clean. Turns over, handstand by frame 9, then a long hold of the V (frames 12 to 22). |
| 2a B to B2 | **Possible fail:** legs open into a flat split past both frame edges at frames 11 to 13 (feet cut off); near arm crosses the legs and the hand touches the ankle at frame 17. Face stays clear. |
| 2b B2 to C | Clean. Two legs throughout, crouch then spring up, jazz hands from frame 16, ends on jhc-C. Eyes shut frames 5 to 16. |

## Revised jhc-B2 and re-quote of 2a and 2b (12-11 10:57)

Tom's QA of the midpoint run (10:41): 1a, 1b, 3 PASS and kept; 2a FAIL (flat split clips both feet off both frame edges 0.3 to 0.6 s, wrong arm lifts so the bangles vanish 0.5 to 0.7 s, hand crosses the ankle at 0.7 s, arms swap at 0.8 s); 2b FAIL (trailing leg vanishes at 0.1 s and fuses onto the raised bare arm, then a squat with eyes closed to 0.6 s). He supplied a revised `jhc-B2.png`: head on the right facing open, three-bangle hand planted at the lower right, bare hand reaching down just above the floor, both legs on the far side in a compact open V clear of both arms. Compare: `jhc-B2-old-vs-new.jpg`.

Prep (free): `tools/polish/jhc_mid_prep.py` with the same 0.9869 scale; background snapped (790,297 px, no enclosed pockets), shift 13 px so the planted palm is row 1095, figure x 53 to 690 (margins 53 left, 29 right). piccheck PASS (feet row 1094). jhc-A.png re-run from the same source came out byte-identical; the other keyframes and bridges 1a, 1b, 3 were not touched. Sheet: `jhc-keyframes-sheet.jpg`.

| Bridge | From, to | Motion (physical words, no left or right, no feelings) |
| --- | --- | --- |
| 2a | jhc-B to new jhc-B2 | From the upside-down V, both hands stay on the floor and both legs rotate down sideways together in a compact open V, the legs staying close to the body and clear of both arms, the body turning a quarter turn sideways. |
| 2b | new jhc-B2 to jhc-C | The planted hand pushes off the floor, the trailing foot lands beside the leading foot, the torso rises upright, and both hands lift to shoulder height with fingers spread, ending standing. The legs stay clear of both arms and both feet stay well inside the frame. |

Changes against the failed prompts: 2a now says both hands stay on the floor, both legs rotate together in a compact open V, close to the body and clear of both arms (the failed one said one foot lands and one arm lifts, which invited the split and the arm swap). 2b keeps its wording and adds that the legs stay clear of both arms and both feet stay well inside the frame. Both: minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion off, first and last frame locked, 0.92 s. Exact quote $0.1472 ($0.0736 each, list); worst case $0.2592. Spent so far on this move $0.49; $0.64 if both run. Nothing is run until Tom's Go.

Risk: the first pass of 2a went wrong in the middle of the swing where no picture pins the legs; a closer end picture helps but a prompt cannot force the path, so 2a can still fail. Fail count on 2a and 2b: one each so far.

## Revised-B2 run result (jhcb2run, 12-11 11:08)

Tom's Go on t-jhcb2-go (10:59): prepped jhc-B2 and the new 2a and 2b prompts approved as written. Two H3 Max passes, seed 1, 0.92 s, 768x1344, 22 frames at 24 fps, no retry, no Bria. List price $0.1472; ledger $0.07 each, move total $0.63 (list $0.64), no ALERT. Files `art/raw/clips/jhc-bridge2a-B-B2-t2.mp4`, `jhc-bridge2b-B2-C-t2.mp4` (the t1 files of both stay as the failed record); strips `jhc-bridge2a-t2-strip.jpg`, `jhc-bridge2b-t2-strip.jpg`; zoom `jhc-bridges-t2-zoom.jpg`. 1a, 1b, 3 untouched.

| Bridge | What I saw (Tom's eye decides) |
| --- | --- |
| 2a jhc-B to new jhc-B2 | No flat split, no arm swap, no hand crossing a leg, no extra limb. Frames 1 to 13 are a still hold of the V, the turn is frames 14 to 22. **Possible edge issue:** the far foot touches the left frame edge in frames 16 to 20 (slightly clipped at 16 to 18), far smaller than the first try. |
| 2b new jhc-B2 to jhc-C | No leg fusing onto the arm and no vanishing limb. Trailing leg lowers beside the planted hands, crouch frames 7 to 12, hands to shoulder height from frame 15, ends on jhc-C. Nearest edge is frame 5 to 6 at x 21 of 768 (not clipped). Eyes shut frames 5 to 16 (not asked). |

Wiring note: 2a holds the V for more than half its length; the game can start it at frame 13 (free, parts[].start or a trim) so the turn fills the window. Decided after QA.

## Built (jhckf3, 2026-12-11)

Tom passed all five bridges (1a, 1b, 2a t2, 2b t2, 3) and the stills on t-jhcb2-qa. Matte spend $0.2654 list (5 x $0.0458 video, 2 x $0.018 stills: jhc-C, jhc-Copen); move total $0.92. Trims (free, 1 based pictures): 1a 6 to 22, 1b 2 to 12, 2a 11 to 22 (picture 11 matches the apex at 0.99 outline overlap; 14 matched only 0.65), 2b 2 to 17, 3 2 to 14. Timeline (4.0 s): run-up 0 to 0.17 (engine run video), launch to 0.37, apex and hit at 0.50, exit to 0.67, land to 0.90, C held with the line from 1.0 s for 1.6 s to 2.9, lower to 3.3, run home to 3.7, idle to 4.0. Speeds 3.53, 3.53, 2.92, 2.92, 1.35 (all under 4x). Code: tools/clip-bake/jhc_bake.py, tools/polish/jhc_wire.py, test tools/movebench/jhc_test.py. Recording: tools/shots/polish/jazz_hands_cartwheel/r1.
