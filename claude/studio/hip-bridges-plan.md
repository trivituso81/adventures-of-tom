# Hip-Hop Isolation Pop: bridges, quote and run 1 (hipkf1, hipkf2, 2026-12-11)

Grace, Stage Performer, Skill 2 (`hip_hop_isolation_pop`, code hip), 5.0 s, 0 prop files. Data and exact inputs: `claude/studio/hip-bridges.json`. Keyframes: `claude/studio/hip-keyframes-prep.md`. Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, physical motion words only (a script check found no "left" or "right" in the four prompts).

## Quote (hipkf1)

| Item | Price |
| --- | --- |
| 4 bridges at the 0.92 s minimum, $0.08 a video second (fal estimate_cost, exact) | $0.2944 ($0.0736 each) |
| Worst case if billed on delivered length (1.62 s each) | $0.5184 |
| Bria v3 matting later, only after Tom has looked: 4 video mattes about $0.18, stills A, B, C, Copen about $0.07 (gpf-idle already matted) | about $0.25, not run |

## Run 1 result (2026-12-11, Tom's paste of the c-hipkf2 run prompt at 11:08)

Four requests, one each, seed 1, 0.92 s asked, delivered 768x1344, 22 frames, 24 fps (0.917 s). No retry, no second seed, no Bria. Booked: 4 rows in `claude/studio/fal-spend.json` ($0.28 logged, the tool rounds each row to the cent; list price 4 x $0.0736 = $0.2944; this move's ledger total is $0.28, under the $2 alert). Files: `art/raw/clips/hip-bridge{1-stand-A,2-A-B,3-B-C,4-C-stand}-t1.mp4`; sheets `claude/studio/hip-bridge-<n>-t1-sheet.jpg` (all 22 frames, the locked first and last picture beneath).

The brief's stop conditions for bridge 3 (steps forward off her spot, turns her to face the camera, lifts the near foot, an extra limb) were checked on the real frames and none happened.

| Bridge | What the frames show (Claude's look; Tom's eye decides) | Bake plan (free) |
| --- | --- | --- |
| 1 stand to A | Held still frames 0 to 3, moves frames 4 to 12 (hands to the hips, fists rise to chest height, settle at hip height, mouth opens), static from 13. Eyes shut frames 6 to 10. | Frames 3 to 13 into the 0.4 s window (0.2 to 0.6 s), about 1x. |
| 2 A to B | Pictures come in pairs (12 a second). Hands cross low, both arms lift overhead, then open out to shoulder height; far hand hangs down at the end. Eyes shut frames 6 to 10. A lift overhead more than a shoulder roll. | Frames 2 to 19 into the 0.7 s window (0.7 to 1.4 s), about 1x (12 pictures a second). |
| 3 B to C | Far knee up (frames 4 to 8), she hops: both feet off the floor frames 6 to 9, up to 31 px of 1344. Far foot lands at frame 10 (0.42 s), wide bent-knee stance, far arm points ahead, bangle hand to the hip, mouth closes. Stance centre moves 15 px of 768 (not a step). Faces the viewer's left throughout. Eyes shut frames 2 to 4 and 11 to 13. | Frames 1 to 19 into the 0.7 s window (1.5 to 2.2 s), about 1.1x; the landing falls at about 1.9 s, so STOMP (2.2 s) must be moved to the landing or the clip started later (the bake decides). |
| 4 C to stand | Held static frames 0 to 3, far arm flourish out and back (frames 6 to 9, not in the prompt), knees straighten, feet together by 14, arms at the sides, static from 17. Eyes shut 8 to 11. | Frames 3 to 17 into the 1.2 s window (3.8 to 5.0 s), about 0.5x (slow), then hold the idle. |

First and last frames match the locked pictures on all four (mean difference 4.4 to 4.8 grey levels against 6.2 to 9.3 for the wrong picture, the size of the 768x1344 re-encode), and the join pictures agree across bridges (feet at the same columns on bridge 1 frame 0 and bridge 4 frame 21). Closed eyes mid-motion on all four, as on jhc and fse, not prompted around.
