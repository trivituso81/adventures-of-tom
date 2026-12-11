# Frequent Flier and Star Baker: raw bridge run (stdanim2f, 2026-12-11)

Tom's go (08:13): 26 raw H3 Max 768P bridges only. No Bria, no fal image generation.

## Prep changes before the run
- Frequent Flier tired: now the softer, more upright picture (hands on knees), 720 x 1280 on #808080, ground shading painted out, feet row 1101.
- Shifted by the measured amount (no resize): FF run B down 10 px; SB run A down 8 px; SB run B down 17 px; FF koa right 8 px; SB koa right 16 px. Both kob left unshifted.
- `tools/polish/std_prep2.py` gained a `force` list for these.

## Spend
26 requests, one each, seed 1, expansion off, 768P. Requested-length price $3.584 (rows in `fal-spend.json`, move ids `std_tom_ff`, `std_tom_baker`). Bria: $0. Image generation: $0.
The model returned longer clips than requested (frame steps): 1 s and 1.4 s requests came back 1.625 s (39 frames), 4 s came back 4.458 s (107), 0.92 s stayed 0.917 s (22). Output 768 x 1344 at 24 fps. fal's final bill may differ from the requested-length price; check the fal usage page.

## What the frames show
Sheets: `std-ff-bridges-sheet-1..3.jpg`, `std-baker-bridges-sheet-1..3.jpg`; numbers in `std-ff-baker-bridges-metrics.json`.
- Every clip's first and last frame match the start and end pictures (mean pixel difference 5.4 to 6.6 on a 0 to 255 scale, the same on all 26, so no drift; feet row within 8 px; the figure is about 1.6 percent taller than the picture because the video is 768 wide).
- Background flat grey in all (border noise 0.1 to 1.4), faint blotches in a few middle frames (guard, ko2, cast).
- Run clips runab and runba, both people: in the middle of the stride the body turns toward the camera, then back. Needs an eye on the loop.
- No extra limbs or floating props seen at these sizes. Hit and dodge end on the hands-up and lean-back keyframes. KO clips sink to the knees then sit, as asked.
- Tom's eye decides; these are measurements and frame descriptions.
