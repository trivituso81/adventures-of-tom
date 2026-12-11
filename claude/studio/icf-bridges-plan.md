# Ice Cream Fling: bridge plan and quote (rosekf1i, 2026-12-10)

Card c-rosekf1. Rose, Candy Crusher, Capstone, move `double_lamby_return_cart_blitz`. Data and prompts: `claude/studio/icf-bridges.json`. Keyframes: `claude/studio/icf-keyframes-prep.md`. Nothing is spent. It waits for Tom's GO.

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, 0.92 s each.

## Quote

| Item | Price |
|---|---|
| 3 paid bridges at 0.92 s (fal estimate_cost today, confidence exact) | **$0.2208** |
| Worst case if billed on delivered length (up to 1.62 s each) | about $0.39 |
| Bria matting of the 3 clips after QA (about $0.13 each, quoted again before it runs) | about $0.39 |
| Spent on double_lamby_return_cart_blitz so far | $0.00 |

## The three bridges

| # | From to | The one action | Window at wiring |
|---|---|---|---|
| 1 | standing to icf-A | Nose-side hand brings the cone out from behind her back to chest height | The take-out, to the live take.cone mark |
| 2 | icf-A to icf-B | She leans forward and swings the nose-side arm forward and upward in an underhand toss; the cone leaves her hand; the ear-side hand goes to her hip | Ends on the live release (fling.release) |
| 3 | icf-B to standing | She straightens up empty-handed and brings both hands together at her waist | From c6 plus 0.58 s to the end |

## Three things to know for Tom's GO

1. **Length.** The work order and the slot table say 10.0 s after the 1.5 s banner. The live move measures about 7.55 s. This plan keeps every effect, sound and line time as it is, so it does not stretch the move to 10 s. If you want the full 10 s, that is a separate change to the VFX timing.
2. **No repeated cycles.** The live move has one take, one fling, five game-drawn scoops and a game-drawn cone. There is nothing to reuse or play in reverse beyond holds.
3. **The shout picture.** The line "Ice cream for EVERYBODY!" starts in the live move before the release, on the A hold, and icf-Bopen is B's mouth. My call at wiring: keep the line time, no mouth swap on A, and use icf-Bopen on the B hold.

## Risks (from the gbp, lwh, phc and chs bridges)

- Bridge 2 starts with the cone in her hand and ends with it gone, so the model has to remove it. Frames after the release are never shown as video; the game draws the flying tower and cone (the "a thing that leaves the hand" rule).
- Bridge 1 starts from the empty-handed standing picture, so the cone must appear in 0.92 s. Earlier bridges of this shape closed her eyes for about 5 frames.
- icf-A's cone is three scoops and a cherry; the live held tower is five scoops tinted by the game. The tint table is re-derived at wiring (free).

## Remaining steps after Tom's GO

1. Run the three bridges once each (no retry without Tom), log each with `spend.py add`, extract frames, look at them, report, stop for Tom's visual QA.
2. After he passes them: quote Bria for the three clips and the two stills (icf-B, icf-Bopen), stop for GO.
3. Bake (erase the cone from the release frame), wire `double_lamby_return_cart_blitz` as a timeline of these parts over the live icfbanner1 stage (Sundae Stack, 1.35 camera, banner, SFX and line timings untouched), re-derive the held-scoop tint, run `assembly_test`, `kit_test.py rose --only=double_lamby_return_cart_blitz --speed2`, `b3-sim.js check`, `smoke.py`, look at the frames in portrait and landscape, ship.
