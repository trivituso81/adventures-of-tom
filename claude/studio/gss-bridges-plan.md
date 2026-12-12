# Ultra-Rare Golden Squishy Share: bridge plan, quote and wiring plan (gracekf2a, 2026-12-10)

Card c-gracekf2. Grace, Squishy Collector, Capstone (live id `colossal_diamond_gold_dumpling`), 10.0 s after the engine's 1.5 s Capstone banner. Data: `claude/studio/gss-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/gss-keyframes-prep.md`. **Nothing is spent. Waits for Tom's Go.**

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, physical motion words only, no left or right words.

## Timeline (10.0 s, starting after the 1.5 s banner)

| Seconds | Part | Source | Cost |
| --- | --- | --- | --- |
| 0.0 to 0.8 | Bridge 1: both hands come out from behind her back holding the golden dumpling up to her chest | gss1, standing to gss-A, 0.92 s clip at about 1.15x | $0.0736 |
| 0.8 to 3.5 | Hold gss-A; line "Only two in the whole world. Be GENTLE." from 1.0 s for 2.4 s | gss-A / gss-Aopen mouth swap | free |
| 3.5 to 4.1 | Bridge 2: both thumbs press gently into the dumpling | gss2, gss-A to gss-B, 0.92 s clip at about 1.5x | $0.0736 |
| 4.1 to 6.3 | Hold gss-B (the golden light-copy rises at 4.0 s and floats to the chosen member by 6.0 s) | gss-B still | free |
| 6.3 to 7.0 | Bridge 3: both hands bring the dumpling up to her far cheek, head tilts onto it | gss3, gss-B to gss-C, 0.92 s clip at about 1.3x | $0.0736 |
| 7.0 to 8.6 | Hold gss-C, the real dumpling cradled | gss-C still | free |
| 8.6 to 10.0 | Bridge 4: dumpling goes behind her back, arms return to her sides | gss4, gss-C to standing, asked as 1.4 s so it plays at about 1.0x | $0.112 |

Decisions (mine): bridges 1 to 3 ask the model's 0.92 s minimum and are sped (a faster press, lift and cheek tilt read as quick and playful; speeds under the 4x limit, far over the 8 pictures a second minimum); bridge 4 asks 1.4 s, its window, so its two-step motion plays at real speed, as bbu bridge 3 did. The cheek is named "her far cheek" (the side away from the viewer) so Tom's figure, drawn over her near side, does not cover the dumpling.

## Quote

| Item | Price |
| --- | --- |
| 4 bridges (fal estimate_cost, confidence exact, list price, $0.08 a video second) | **$0.3328** ($0.0736 x 3 + $0.112) |
| Worst case if billed on delivered length (up to +0.7 s each: 1.62, 1.62, 1.62, 2.1 s) | $0.5568 |
| Spent on this move so far (ledger) | $0.00 |

Logging: each paid bridge becomes a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add colossal_diamond_gold_dumpling ...`). Bria matting is priced only after Tom has looked at the raw bridges.

## Risks to know before Go

| Risk | Evidence | What I would do |
| --- | --- | --- |
| Bridge 1 makes the dumpling pop into the hands at her side instead of coming out from behind her back | bbp, csp and bbu bridge 1 all did this and Tom accepted them; nsp and smb bridge 1 missed twice (the prop fell in from above) and needed an extra keyframe | Run once. If it falls in from above, stop and say so (no second seed on my own). |
| The first frame is the standing anchor, the hands behind her back are not visible | same as the moves above | none |
| gss-B legs: print and shoe lacing redrawn against gss-A | prep record | the bridge between them is 0.6 s on screen; mention if it flickers |

## Wiring plan (Battle 3, 10.0 s timeline after the 1.5 s banner), not applied

The game plays an assembly only when every clip and still of it is baked (docs/MOVE_FILES.md); until then the move plays its own `body` clip (`pf_grace_sc_cap`, motion give) and `setpiece_diamond_gold_dumpling`. So the wiring is written and tested in the same push as the bake, after the bridges are made, approved and matted (modelled on bbp, nsp and bbu: `tools/clip-bake/gss_bake.py`, `tools/polish/gss_wire.py`).

| On screen | Step | How |
| --- | --- | --- |
| banner 1.5 s | engine Capstone banner (`b3gCapBanner`, bust from `make_bust.py`, already made) | not changed |
| 0.0 | `dim` (the stage dimmed) and `spot` on Grace (`amount` about .8, `in` 0.4 s; the banner hands over to it); `music` not touched | stays to the end |
| 0.0 to 0.8 | bridge 1 | assembly part |
| 1.0 to 3.4 | `say` "Only two in the whole world. Be GENTLE." (2.4 s), `lipsync` gss-A / gss-Aopen alternated by the engine, ending closed | new line in `data/lines.js` with its `say` step in the same change; plays through speech synthesis until Tom has the Ivy take recorded (no paid voice run until he asks to batch-record Grace's lines) |
| 3.5 to 4.1 | bridge 2 | assembly part |
| 4.0 | `pop` of `gss-prop-dumpling` big and golden (`tint` gold, glow, `grow` from 0.15 to 0.5 of her height) rising from her squeeze point (anchor measured from the baked last picture of bridge 2, as bbp's `bunhand`) | game-drawn light copy; the real dumpling stays in her hands |
| 4.0 to 6.0 | `fly` from that point to the chosen family member (`target` = the one the player chose, `prev_target` not used), a high arc over everyone's heads, never cut by the video edge, Grace never reaches toward the family | `under: false`; lands by 6.0 s |
| 6.0 to 7.5 | on the chosen member: `glow` (heal green, cleanse white, Pep gold) and the heal, cleanse and Pep numbers by the kit's `status` step (`all: true` holds the rules beat to this step); Grace's own Pep +1 glow at the same time | rules unchanged (heal 30 %, cleanse, Pep +1 each, then the free Skill of 4 Pep or less is the engine's grant, not part of this timeline) |
| 6.3 to 7.0 | bridge 3 | assembly part |
| 8.6 to 10.0 | bridge 4; `spot` and `dim` out at 9.6 to 10.0 | assembly part |

Prop: `gss-prop-dumpling` baked as a stage object by `bake_stage.py --bg flatkey` (flat #808080 background). Scripts to write then: the Bria cut of bridges 1 to 4 and of the held stills gss-A, gss-Aopen, gss-B and gss-C (gss-C has no open picture and no spoken line, so no mouth swap there). Checks then: `python3 -I tools/movebench/bundle.py`, `studiomove_test.py colossal_diamond_gold_dumpling`, `spec_test.py`, `assembly_test.py`, `golden_test.py`, a recording at 951 x 648 in a real fight, the separate critic, the Battle Lab SOLO > Grace > REEL entry.


## Run 12-10 21:40 (gracekf2b, Tom's Go on t-gssbridge-go)

One pass per bridge, seed 1, no retries, no second seed. Raw files in art/raw/clips/ (gss-bridge{1-idle-A,2-A-B,3-B-C,4-C-idle}-t1.mp4, 768 x 1344, 24 fps).

| Bridge | Request | Pictures | Length | Billed (booked) |
|---|---|---|---|---|
| 1 idle to gss-A | 01a26398-f0da-7641-ac7c-b4eca3400ac4 | 22 | 0.917 s | $0.0736 |
| 2 gss-A to gss-B | 01a26398-f0b0-7b33-9012-dfbfd3baaa2c | 22 | 0.917 s | $0.0736 |
| 3 gss-B to gss-C | 01a26398-f0dc-72a2-8de1-03291e825f45 | 22 | 0.917 s | $0.0736 |
| 4 gss-C to idle | 01a26398-f0db-71f2-8993-323b1e747cee | 39 | 1.625 s (asked 1.4) | $0.13 (0.112 plus 0.018 correction) |

Total booked $0.3508 of the $0.56 cap. The fal dashboard balance was not read; these are list-price figures at delivered length.

What the real frames show (extracted with ffmpeg, contact sheets looked at):
- Bridge 1: no drop from above. Pictures 0 to 1 she stands, arms down. From picture 2 the dumpling rises from hip height at the lower left in both hands to her chest by picture 8, then holds still to picture 21. Her eyes are closed in pictures 4 to 7. A faint gold smudge shows on her shirt in picture 1.
- Bridge 2: both thumbs press and the dumpling squishes slightly; eyes close in pictures 7 to 10 and reopen; her gaze drifts to the side from picture 13 to the end.
- Bridge 3: the dumpling goes up to her cheek and she tilts her head onto it, eyes closed; most of the motion is in pictures 0 to 6, then it holds nearly still.
- Bridge 4: holds on the cheek to picture 8, the dumpling lowers at the lower left from picture 10, is out of sight by picture 30, arms at her sides by picture 30, and the last picture is close to the standing picture (her gaze turns slightly up and to the side).
- Feet: row 1159 +/- 1 px and x between 392.5 and 394 in every picture of all four. The grey is 124 (the video codec), not 128; the mean difference to each locked first and last keyframe is 4.9 to 5.4 levels, the same size on all eight ends.

Free changes still open (none done): bridge 4 plays 1.16x to fit its 1.4 s window or is trimmed; bridges 1 to 3 are sped to their windows as planned; the closed-eye pictures in bridge 1 may need a trim at the bake. Nothing matted, baked or wired.


## Bria matte quote (gracekf2c, 2026-12-10 21:50)

Tom (21:44) approved the four raw bridges. Endpoint `bria/video/background-removal/v3` at $0.05 a second (the price booked on the Crunchy Sugar-Cube Pop matte today; fal's estimator does not cover it). Bria stills at $0.018. Nothing run.

| Item | Length | Whole clip | Trimmed (recommended) |
|---|---|---|---|
| Bridge 1 idle to gss-A | 0.917 s | $0.0458 | first 0.42 s: $0.0210 |
| Bridge 2 gss-A to gss-B | 0.917 s | $0.0458 | whole: $0.0458 |
| Bridge 3 gss-B to gss-C | 0.917 s | $0.0458 | first 0.38 s: $0.0190 |
| Bridge 4 gss-C to idle | 1.625 s | $0.0813 | first 1.4 s: $0.0700 |
| Four bridges | 4.376 s | $0.2188 | 3.117 s: $0.1559 |
| Stills: gss-A, gss-Aopen (the spoken line), gss-prop-dumpling (the golden light-copy) | 3 | $0.054 | $0.054 |
| Total | | $0.2728 (the cap, $0.28) | $0.2099 |

Move total after: $0.56 recommended, $0.62 at most (now $0.35). Bridge 2 is not trimmed.

Free bake trims from Tom (applied after the matte, no new generation):
- Bridge 1 (window 0.0 to 0.8 s): keep about the first 0.42 s so the lift fills the window smoothly; the static gss-A tail goes. Pictures 2 to 8 hold the lift (0.08 to 0.33 s).
- Bridge 3 (window 6.3 to 7.0 s): keep about the first 0.38 s so the cheek-hug lift paces across the 0.7 s window instead of snapping early and freezing. The motion is in pictures 0 to 6.
- Bridge 4 (window 8.6 to 10.0 s): trim about 0.225 s off the static idle tail (she settles on idle by about 1.17 s) so it fills 1.4 s at 1.0x.
- Decision (mine): the 7.0 to 8.6 s hold is the last matted picture of bridge 3 (no extra still); the trimmed lengths are what is matted, which saves $0.06. If the bake needs more length than a trim keeps, the whole clip is inside the $0.28 cap.

## gracekf2d: matte, bake, wiring and recording (2026-12-10 22:10)
- Bria run (Tom's Go, cap $0.28): four trimmed clips (10, 22, 9, 34 pictures) and three stills, $0.2103 booked in fal-spend.json (gss move total about $0.56). Edges clean.
- Bake: tools/clip-bake/gss_bake.py. Seams 0.989, 0.990, 0.996, 0.975 (bridge 3 end to bridge 4 start, the trim has not reached the gss-C pose), 0.992. Squeeze anchor [10.9, 51.0] rows.
- Wiring: tools/polish/gss_wire.py. Parts lift 0.8, held 2.7 (line 1.0 s to 3.4 s), squeeze 0.6, hold 2.2, cheek 0.7, hug 1.6, lower 1.4 = 10.0 s.
- Recording at 951x648: round 1 flagged the copy leaving the top bar; round 2 critic: nothing 7 or more (L2 3, L7 3, L8 3, L13 2; mouth not judged from frames); round 3 copy enlarged to 0.8 and arc 130, stays in view. Not yet fixed (free, Tom's call): no contact burst or camera push on the landing, Grace holds one pose 6.3 to 9 s as ordered, no monster reaction (the move has no damage).

## gracekf2e: free polish pass (2026-12-10 23:00)
Tom's four notes applied (landing burst, fade and punch; copy 0.65; ally glow and motes; hug sway and sparkles). Critic r4 (blind): L1 3, L2 3, L3 3, L4 0 (mouth not judged; Tom verified by eye), L5 4, L6 3, L7 5, L8 2, L9 5, L10 6, L11 5, L12 5, L13 3, L14 3. Its main asks (throw at the monster, a wind-up) contradict the ordered 10.0 s timeline and the ally target, so not applied. No more free rounds without Tom's note.
