# Rose's Lamby Group Hug (lgh): matte quote and fit plan (card c-lgh3, 2026-12-11)

Tom passed all three raw bridges on t-lgh-bridges-qa (build lghrun1, eb4c992). This file is the quote and the plan only. Nothing was run on fal or Bria for it, nothing was spent.

## Quote (stop for Tom's GO)

| What | How | USD |
|---|---|---|
| Bridge 1 video matte (lgh-bridge1-t1, 0.917 s) | Bria Video Background Removal v3 (`bria/video/background-removal/v3`), $0.05 per second | 0.0458 |
| Bridge 2 video matte (lgh-bridge2-t1, 0.917 s) | same | 0.0458 |
| Bridge 3 video matte (lgh-bridge3-t1, 0.917 s) | same | 0.0458 |
| Giant Lamby prop (`lgh-prop-giantlamby.png`) | free local cut, no Bria (see below) | 0.0000 |
| **Quote** | exact at list price (get_pricing 0.05 per second; fal gives no request estimate for this endpoint) | **0.1375** |
| **Cap** | the same three clips if fal billed a whole second each ($0.15); one pass each, no retry, no second seed | **0.15** |

Optional, not in the quote: a Bria still cut-out of the prop (`fal-ai/bria/background/remove`, $0.018) would make the cap $0.168. Not recommended, see below.

Ledger id for the run: `kingdom_of_ten_thousand_blankets` (now $0.2208 for the move; the run adds up to $0.15, total at most $0.37, under the $2 alert).

## The prop needs no paid matte

`lgh-prop-giantlamby.png` is already on exact #808080. A flood from the border (tolerance 14) leaves one connected piece of 212,564 px, bounding box x 116 to 610, y 333 to 1071, and only 3 px of enclosed grey (no holes between the arms). On a green test background it reads as a clean worn grey-beige Lamby with open arms. The edge is hard (binary), with a near-grey fringe of 4,743 of 15,603 edge px; the run feathers and decontaminates the edge locally (same repair code as `tools/clip-bake/studio_matte.py`). If Tom looks at the edge and dislikes it, the $0.018 Bria still is the one fallback.

## Fit: 768x1344 clips onto the 720x1280 canvas

The clips come back 768x1344. The old tool's note says fal follows the first picture "scaled to 768 wide, centre-cropped to 1344 high" (720x1280 at 768 wide is 1365 high, 21 rows cut). The inverse is one uniform scale of 720/768 = 0.9375 (the clip becomes 720x1260) with 10 rows of #808080 (later transparent) above and below. A stretch to 720x1280 is NOT used (it distorts, mean difference 16 against 9).

Measured on the real first and last frames of all three clips against the keyframes (figure box, feet row, foot x-centre), after that fit:

| Endpoint | Keyframe | top | feet row | foot x | left | right |
|---|---|---|---|---|---|---|
| Bridge 1 first | standing anchor | 0 | +2 | 0.0 | 0 | -1 |
| Bridge 1 last | lgh-A | +1 | +1 | 0.0 | -2 | +1 |
| Bridge 2 first | lgh-A | +1 | +1 | 0.0 | -1 | +1 |
| Bridge 2 last | lgh-B | 0 | +2 | -1.0 | -1 | -3 |
| Bridge 3 first | lgh-B | 0 | +1 | +0.5 | -1 | 0 |
| Bridge 3 last | lgh-C | +1 | 0 | +1.5 | -2 | +1 |

Every endpoint is within 3 px of its keyframe (feet within 2 px). That is not literally zero: the video model redraws the figure a little at each end. The free fix in the run: place each clip with the one uniform scale and pad, then shift the whole clip by the integer offset that puts its feet row on 1097 and its foot x-centre on the keyframe's, measured per clip from its start picture and checked at its end picture; the hold stills are the keyframes themselves, so the join between a hold and a bridge is at most the 1 to 3 px that remains, and the engine plays the bridge speed-scaled over 0.4 to 0.5 s. The run prints the table again after the shift and stops if any endpoint is over 3 px.

## What the run does after Tom's GO (one card, c-lgh4)

1. Upload the three raw mp4s to fal, run the three Bria video mattes once each (WebM VP9 with alpha, whole clip, no trim), log three rows with `python3 tools/polish/spend.py add ...`.
2. Repair and key with `tools/clip-bake/studio_matte.py`, fit by the rule above, cut the prop locally, save under `art/raw/clips/` and `art/raw/keyframes/rose-lamby-lover/`.
3. Stop and show Tom the matted frames. No baking into the game and no wiring until he passes them.
