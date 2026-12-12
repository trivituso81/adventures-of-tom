# flb Bria matte quote (2026-12-11, card c-rosekf29)

Quote only, nothing paid. For Rose's Fort Lamby (sofa_cushion_citadel), after Tom's 18:16 answer (B1 as is, B2 retry made).

| Item | Basis | Cost |
|---|---|---|
| B1 `flb-bridge1-stand-A-t1.mp4`, first 19 pictures (0 to 18, 0.79 s) | bria/video/background-removal/v3, $0.05 a second (fal get_pricing, 12-11) | $0.0396 |
| B2 retry `flb-bridge2-A-B-t2.mp4`, first 16 pictures (0 to 15, 0.67 s) | same | $0.0333 |
| Stills flb-A, flb-Aopen, flb-B (shifted) | fal-ai/bria/background/remove, $0.018 a picture (fal get_pricing; estimate_cost says not supported for this endpoint) | $0.0540 |
| Total at list price | | $0.1269 |
| Cap if each clip is billed as a whole second | 2 x $0.05 + $0.054 | $0.154, ask for $0.16 |

No prop stills (cushionwall and lambypillow are already in the game). The trims come from the frames: B1 changes by 1.2 or less per picture from frame 15 and holds flb-A's pose, B2 changes by 0.4 or less from frame 14. The move holds flb-A and flb-B as stills there, so the cut-off pictures are not played. The trim is made by the tool before the request; the matte of a trimmed clip is a different request from the whole clip, so Claude sends the trimmed clips. The video endpoint has no estimate; the fal bill was not read back.

Not included: voice, a retry of B2, any second seed.
