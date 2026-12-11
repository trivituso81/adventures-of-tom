# Glitter-Brush Flick: bridge plan, quote and wiring plan (gracekf4a, 2026-12-10)

Card c-gracekf4. Grace, Craft Artist, Basic (`glitter_brush_flick`), 4.0 s. Data: `claude/studio/gbf-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/gbf-keyframes-prep.md`. **Nothing is spent. Waits for Tom's Go on t-gbfbridge-go.** Updated 12-10 23:2x (gracekf4c): bridges 1 and 3 lock to the Craft Artist anchor `art/raw/keyframes/grace-craft-artist/gca-idle.png` (Tom's apron picture), not `studio-grace-idle-grey.png`.

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, physical motion words only, hands named by the bangles (no left or right words).

## Timeline (4.0 s)

| Seconds | Part | Source | Cost |
| --- | --- | --- | --- |
| 0.0 to 0.6 | Bridge 1: gca-idle to gbf-A, brush up beside the far shoulder | gbf1, 0.92 s clip at about 1.5x | $0.0736 |
| 0.6 to 0.9 | Bridge 2: gbf-A to gbf-B, the flick | gbf2, 0.92 s clip at about 3.1x | $0.0736 |
| 0.85 | Game pops `gbf-prop-splat` at the bristles | stage object, free | free |
| 0.9 to 3.1 | Hold gbf-B; line "Do NOT smudge it!" from 1.1 s for 1.3 s | gbf-B / gbf-Bopen swapped by the engine | free |
| 0.85 to 1.05 | Splat flies from the bristles to the target; Dazzled lands at 1.05 s | game-drawn | free |
| 3.1 to 4.0 | Bridge 3: gbf-B back to gca-idle, brush behind her back | gbf3, 0.92 s clip at about 1.0x | $0.0736 |

## Quote

| Item | Price |
| --- | --- |
| 3 bridges at the model's 0.92 s minimum, $0.08 a video second (fal estimate_cost, 3 requests, confidence exact, list price before discounts) | **$0.2208** ($0.0736 each) |
| Separate line item, optional: Craft Artist idle video from gca-idle.png (2.0 s, same endpoint, first and last frame the same picture) | **$0.16** (worst case $0.216) |
| Both together | $0.3808 (worst case $0.6048) |
| Worst case if billed on delivered length (up to 1.62 s each) | $0.3888 |
| Spent on this move so far (ledger) | $0.00 |

Each paid bridge becomes a row in `claude/studio/fal-spend.json` right after it is sent. Bria matting is priced only after Tom has looked at the raw bridges.

## Decisions (mine)

All three bridges ask the 0.92 s minimum and are sped or held to the window. Bridge 2 plays at about 3.1x, under the 4x limit and far over the 8 pictures a second minimum; a one-flick whip reads as quick. Bridge 3 asks 0.92 s for a 0.9 s window, so it plays at real speed. The prompts name her hair only, not her clothes (the pictures hold the outfit).

## Risks to know before Go

| Risk | Evidence | What I would do |
| --- | --- | --- |
| Her outfit no longer changes: gca-idle, gbf-A and gbf-B all wear the grey t-shirt, apron, dark leggings and fluffy slippers (mean colours of apron, leggings and slippers agree within 4 levels) | resolved by Tom's gca-idle picture | none |
| Bridge 1 shows the brush appearing in her hand | the anchor's hands are empty at her sides; nsp and smb made props fall in from above | Run once. If the brush falls in or pops in, stop and say so (no second seed on my own). |
| The brush tip in gbf-B is 29 px from the canvas edge | measured | Matte and keep every bridge at the full 720x1280 frame, never cropped to the figure (Tom 23:14); the game draws the splat. |
| Idle video from one picture used as first and last frame may stay frozen | no second breath picture exists | Optional line item; run once, stop if frozen. |
| gbf-B barely leans and its smile is gentle | seen by eye | Mention only; Tom's eye decides. |

## Wiring plan (Battle 3), not applied

The game plays an assembly only when every clip and still of it is baked, so the wiring is written and tested in the push that bakes the bridges (modelled on `tools/polish/gss_wire.py`): three assembly parts, a `lipsync` part of gbf-B / gbf-Bopen for the line (a new `lines.js` entry and `say` step at 1.1 s for 1.3 s, synthesised speech until Tom records it), a `pop` of `gbf-prop-splat` at the measured bristle point (x 39, y 565 of the 720x1280 picture) at 0.85 s, a `fly` to the target landing at 1.05 s with Dazzled, the splat baked as a stage object with `bake_stage.py --bg flatkey`. Rules and numbers (Dazzled) unchanged. Checks then: `python3 -I tools/movebench/bundle.py`, `studiomove_test.py glitter_brush_flick`, `spec_test.py`, `assembly_test.py`, a recording at 951 x 648, the separate critic. The old `glitter_brush_flick` clip is retired by this set.
