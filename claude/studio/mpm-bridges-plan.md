# Masterpiece Portrait Makeover: bridge plan and quote (mpmkf1, 2026-12-11)

Card c-mpmkf1. Grace, Craft Artist, Capstone (`masterpiece_portrait_makeover`, code mpm), 10.0 s after the 1.5 s Capstone banner. Data: `claude/studio/mpm-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/mpm-keyframes-prep.md`. **Ran once each on 12-11 after Tom's Go (09:47, c-mpmkf2). Raw only: no matte, no bake, no wiring. Waits on Tom's QA (t-mpmbridge-qa).**

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, physical joint and prop motion words only (no left or right word, no emotion words), hands named by position (near bangle hand, far hand), the brush named once per prompt.

## Timeline (10.0 s)

| Seconds | Part | Source | Cost |
| --- | --- | --- | --- |
| 0.0 to 0.6 | Bridge 1: gca-idle to mpm-A, far hand brings the fat paintbrush from behind her back to chest height, near bangle hand onto hip | mpm1, 0.92 s clip at about 1.53x | $0.0736 |
| 0.3 to 9.0 | Game stands mpm-prop-easel on open grass (never over a family member), fades out by 9.0 s | stage object, free | free |
| 0.6 to 2.9 | Hold mpm-A; line "Hold that pose. Perfect. Don't move." from 0.8 to 2.8 s, mpm-A / mpm-Aopen swapped by the engine | stills, free (line is a voice take, priced separately) | free |
| 2.9 to 5.0 | Bridge 2: mpm-A to mpm-B, far arm extends and dabs forward, body leans; played forward and back for 4 dabs (7 passes of 0.3 s, ends on mpm-B), game draws the strokes | mpm2, 0.92 s clip at about 3.07x | $0.0736 |
| 5.0 to 5.5 | Bridge 3: mpm-B to mpm-C, both arms swing wide to shoulder height, palms up, brush gripped, head turns to the viewer, mouth opens wide | mpm3, 0.92 s clip at about 1.84x | $0.0736 |
| 5.4 | Game swaps the easel canvas to mpm-prop-portrait | free | free |
| 5.5 to 8.6 | Hold mpm-C, "Ta-da!" at 5.5 s; game blasts mpm-prop-glitterblast on the monster at 5.8 s (heavy hit, punch and slow) | stills and stage, free | free |
| 8.6 to 10.0 | Bridge 4: mpm-C to gca-idle, far arm lowers the brush behind her back, arms return relaxed to her sides | mpm4, 1.4 s clip at 1.0x | $0.112 |

## Quote

| Item | Price |
| --- | --- |
| 3 bridges at the model's 0.92 s minimum ($0.0736 each, $0.2208) plus bridge 4 at 1.4 s ($0.112); $0.08 a video second (fal estimate_cost on 12-11, confidence exact, list price before discounts) | **$0.3328** |
| Worst case if billed on delivered length (up to +0.7 s each) | $0.5568 |
| Cheaper option: bridge 4 at 0.92 s too, slowed to about 0.66x (not recommended: the settle would run at about 16 pictures a second) | $0.2944 |
| Spent on this move so far (ledger) | $0.00 |
| Bria matting | $0.00 now; priced only after the raw bridges pass your visual QA |

Each paid bridge becomes a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add masterpiece_portrait_makeover ...`); an ALERT prints above $2.

## Decisions (mine)

* Bridges 1 to 3 ask the 0.92 s minimum and are sped to their windows (1.53x, 3.07x, 1.84x, all under 4x). Bridge 4 asks 1.4 s so the settle plays at 1.0x, the same choice the bgt plan made.
* The four dabs are 7 passes of the one bridge 2 clip (forward, back, forward, back, forward, back, forward) so the run ends on mpm-B where bridge 3 starts. The engine already plays a clip backward (`reverse: true`, docs/MOVE_FILES.md).
* Prompts describe the face only by its mouth and head turn (physical), so the brow and smile come from the two pictures.

## Risks to know before Go

| Risk | Evidence | What I would do |
| --- | --- | --- |
| Bridge 1: the anchor's hands are empty and the brush must appear from behind her back | earlier bridges (nsp 1, smb 1) had props fall in from above | Run once. If the brush falls in, pops in, or a second brush appears, stop and report, no second seed on my own. |
| Bridge 2 played at about 3.07x and in reverse | planned in the work order | If the backward passes read wrong, play it forward only, 4 passes of 0.525 s (about 1.75x). Free. |
| mpm-C has an open mouth and is held 3.1 s | no closed-mouth C picture | Leave it; flagged. A closed-mouth mpm-C is one more Gemini picture. |
| The glitter hit at 5.8 s is near "Ta-da!" at 5.5 s | timeline from the work order | Polish rule: no beat or slow while a line is spoken. Check the length of the Ta-da take when wired. |
| Keep every matte and bridge at the full 720x1280 frame | Tom 12-10 23:14; mpm-A's brush tip is about 100 px from the left edge | Never crop to the figure. |

## Battle 3 wiring (after raw bridge QA and Bria matting)

1.5 s Capstone banner, stage dim, mpm-prop-easel on open grass from 0.3 s, mpm-A / mpm-Aopen mouth swap for the line (0.8 to 2.8 s), four brush strokes (2.9 to 5.0 s), reveal (5.0 to 5.5 s), canvas swapped to mpm-prop-portrait at 5.4 s, "Ta-da!" at 5.5 s, mpm-prop-glitterblast heavy hit with punch and slow at 5.8 s, easel faded out by 9.0 s. Pattern: `tools/polish/gbf_wire.py` and `claude/studio/gbf-bridges-plan.md`.

## Run 1 result (mpmkf2, 12-11)

Four H3 Max passes, seed 1, no retry. Files: `art/raw/clips/mpm-bridge1-stand-A-t1.mp4`, `mpm-bridge2-A-B-t1.mp4`, `mpm-bridge3-B-C-t1.mp4`, `mpm-bridge4-C-stand-t1.mp4` (768x1344, 24 fps; 22, 22, 22 and 39 pictures). Request ids are in `mpm-bridges.json`. Booked $0.3328 (list price; move total $0.33, under the $2 alert). Strips: `mpm-bridge1-t1-strip.jpg` to `mpm-bridge4-t1-strip.jpg`, zooms `mpm-bridge1-t1-zoom-f5-14.jpg`, `mpm-bridge4-t1-zoom-f15-39.jpg`. Every first and last picture matches its locked keyframe as closely as the others (mean difference about 5 levels of 255 in all eight, so none is an outlier).

| Bridge | What I saw in the frames (Tom's eye decides) |
| --- | --- |
| 1 gca-idle to mpm-A | Ends on mpm-A. The bangle hand goes onto the hip by picture 4. The far hand crosses to the apron pocket (pictures 9 and 10), comes up beside her face and the brush is in it at picture 13: it is not brought from behind her back. One brush in the hand. Eyes shut in pictures 5 to 10, which the prompt did not ask for. |
| 2 mpm-A to mpm-B | Ends on mpm-B. **Possible miss.** Pictures 3 to 9: the brush swings up beside her face and her eyes shut (6 to 9) before the arm reaches forward at 10; pictures 10 to 22 hold still. There is no forward dab, so played forward and back seven times the strokes would repeat the swing up beside her face. |
| 3 mpm-B to mpm-C | Ends on mpm-C. Arms fold in toward her face (pictures 5 to 9, eyes shut 6 to 9), then both swing wide with the brush gripped in the far hand; one brush all the way; pictures 11 to 22 hold still. |
| 4 mpm-C to gca-idle | Ends on gca-idle. Arms lower, the brush goes down by her far leg (15 to 17) and behind her far hip (bristle tip visible at 23 to 26), gone from picture 27. One brush. Eyes shut 16 to 22. Pictures 27 to 39 are a held settle. Delivered 1.625 s against the 1.4 s window (about 1.16x in the game). |

Bria matte, not run (Tom: $0.00 until all four pass his QA): rough estimate only, about $0.22 for four video mattes (105 pictures, carried from the sst and scb rates) plus $0.126 for seven stills (mpm-A, Aopen, B, C and the three props at $0.018), about $0.35 in all; priced exactly before any run.

## Bridge 2 retry t2 (mpmkf2, 12-11)

Tom's QA of run 1 (t-mpmbridge-qa): bridges 1, 3, 4 PASS; bridge 2 FAILS (at 0.167 s her eyes shut and the brush comes up beside her cheek, then she freezes from 0.333 s). Retry: his rewritten prompt word for word (eyes open, brush stays at chest height, never toward the face), same two pictures, seed 1, 0.92 s, one pass, $0.0736 booked (move total $0.39, no alert). File `art/raw/clips/mpm-bridge2-A-B-t2.mp4` (22 pictures, 768x1344), strip `mpm-bridge2-t2-strip.jpg`, request `01a2663d-7c8e-76f3-8668-4319ca8b4d19`. First and last pictures match their keyframes as before.

What the frames show: **the same miss.** Pictures 1 and 2 hold the start pose; 3 to 7 the brush lifts up beside her cheek and temple and her eyes shut (4 to 6); 8 and 9 the arm reaches forward; 10 to 22 hold still with the brush straight out. The prompt's "never lifts toward her face" did not change the route. Cause I think: the start picture A has the brush up near her face and the end picture B has it straight out; the model rotates the brush up and round between them, and the last 13 pictures are a hold because the move finishes early.

Second miss the same way, so: stop-loss. No third pass. Options are on t-mpmb2-look.
