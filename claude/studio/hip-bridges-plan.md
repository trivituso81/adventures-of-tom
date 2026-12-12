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

## Bridge 2 retry (hipkf2b, 2026-12-11, Tom's note on t-hipbridge-qa)

Tom (12-11 11:18): Bridges 1, 3, 4 pass; bridge 2 at 0.33 to 0.58 s folds her hands onto her face and flings them into a high V. Retry once with his prompt (arms strictly at or below shoulder height, away from her face; bangle arm out first, then a horizontal wave to the far hand). Only the prompt changed (the shared first sentence about camera, background and outfit is kept); same pictures, seed 1, 0.92 s, 768P. One request, $0.0736 (ledger $0.35 on this move in all). Clip `art/raw/clips/hip-bridge2-A-B-t2.mp4`, sheet `claude/studio/hip-bridge-2-A-B-t2-sheet.jpg`; the first try stays as `hip-bridge2-A-B-t1.mp4`. No Bria, nothing wired.

| What the frames show (Claude's look; Tom's eye decides) | Bake plan (free) |
| --- | --- |
| No arm rises toward the head (head top stays within 351 to 362 px of 1344 on all frames). Knees dip first and she turns a little toward the viewer. The viewer's-left arm (far arm) goes out first, not the bangle arm, with the forearm crossing the chest below the chin (frames 8 to 14, eyes shut 6 to 9); the bangle arm then opens and the far wrist bends down; static from frame 20. Pictures come in pairs again. | Frames 2 to 19 into the 0.7 s window (0.7 to 1.4 s), about 1x. |

## Bridge 3 bake note (from Tom, 12-11 11:18)

Trim the trailing static hold frames of bridge 3 so the foot stomp lands on beat 3 (2.2 s) instead of 1.9 s. The far foot lands at frame 10 and the clip settles from frame 19, so the bake plays frames 1 to 10 plus only the landing settle, shifts the bridge later so frame 10 falls at 2.2 s, and holds hip-C from there. The bake decides the exact start.

## Matte, bake and wire (hipkf3, 2026-12-11, Tom's "Bridge 2 OK: matte all four, up to $0.25")

Free trims first (ffmpeg, no generation): bridge 1 t1 frames 3 to 13 (11 pictures), bridge 2 **t2** frames 1 to 19 (19), bridge 3 t1 frames 0 to 19 (20; the settle after the landing is kept), bridge 4 t1 frames 3 to 17 (15): 65 pictures, 2.708 s. One Bria v3 matte per trim (transparent, webm, no auto zoom): $0.1354 at list, booked $0.13 (each row to the cent), under the $0.25 cap. No H3 Max bridge was run again. The move's ledger total is $0.48.

Keyed pictures checked on a contact sheet: no grey halo, ponytail, hands, bangles and both slippers whole on every frame looked at; the repair filled 0, 0, 0 and 3 hole pixels. Mouth: hip-Copen pasted onto the settle pictures (bridge 3 frames) 15 to 19 (match 0.93 to 0.98; pictures 11 to 14 turn the head and score 0.62 to 0.68, so they keep their own mouth) and onto the held C.

| Part | Seconds | What plays |
| --- | --- | --- |
| lead | 0.00 to 0.20 | standing, held |
| stand | 0.20 to 0.60 | bridge 1, 11 pictures at 1.15x; hit 1 at 0.60 |
| holda | 0.60 to 0.70 | A held (Pop!) |
| wave | 0.70 to 1.40 | bridge 2 try 2, 19 pictures at 1.13x (27 pictures a second shown); hit 2 at 1.40 |
| holdb | 1.40 to 1.70 | B held |
| stomp | 1.70 to 2.20 | bridge 3 pictures 0 to 9 at 0.83x (the knee lifts, the hop) |
| settle | 2.20 to 2.617 | bridge 3 pictures 10 to 19 at 1x: the far foot lands on picture 10, the first picture of the part, at 2.20 s; hit 3 at 2.20; STOMP! mouth swap |
| holdc | 2.617 to 3.80 | C held, slow (0.28x of eight identical pictures); STOMP! mouth swap to 2.7 s |
| land | 3.80 to 4.425 | bridge 4 at 1x |
| holdi | 4.425 to 5.00 | standing, held |

Three hit groups at 0.6, 1.4 and 2.2 s (the kit has two flavors, clobber and racket, so each group lands two numbers at one moment); each with a freeze, ding, squash, punch-in and a painted burst; the stomp shakes the ground once; one `status` step at 2.2 s holds the Popped (Defense) pill for the third hit. Words: three lines (Pop!, Wave!, STOMP!), one say step each at 0.6, 1.3 and 2.2 s, played by speech until Tom records them. Test: `python3 -I tools/movebench/hip_test.py`.

**A fault found in the first recording and fixed (free).** In the first film the idle clip (Grace in her everyday pink top and dotted leggings) showed through for about 0.1 s at hit 3: the 80 ms hit stop at 2.2 s straddled the boundary between the stomp part (ended 2.25 s) and the settle part, and the game drew the idle clip in the gap. The other two hits sit inside holds and were clean. Fix: the stomp part now ends exactly at 2.2 s (pictures 0 to 9) and the landing picture (10) starts the settle part, so the hit stop falls inside a part. Rebaked, rewired (move file rev 2), rerecorded: no frame of the second film lacks the purple leotard. Rule for a later move: do not put a freeze across a part boundary.

**Recording.** `claude/studio/hip-fight-big-951x648.mp4`, the big fight at 951 x 648, real time. This sandbox's two cores lost 0.39 s to slow frames (the strict check allows 0.12 s), so the script marks the capture FAIL for real time; the film's screen time is 5.02 s against a move clock of 5.02 s and no page error was raised. The trio fight was not filmed (same cores). No critic round was run (the builder never scores it).
