# lps Bria matte quote (2026-12-11, card c-deedeekf4)

Quote only, nothing paid. Deedee's Little Pinch (little_pinch_syringe_poke) after Tom's chat decision 18:55: bridge 1 dropped, bridge 2 t1 is the only bridge. Neither Bria endpoint supports fal `estimate_cost`; rates are from fal `get_pricing` (12-11).

| Item | Basis | Cost |
|---|---|---|
| Bridge 2 `lps-bridge2-A-B-t1.mp4`, whole clip (22 pictures, 0.917 s), background Transparent, WebM VP9 with alpha | bria/video/background-removal/v3, $0.05 a second | $0.0458 |
| Stills lps-A, lps-Aopen, lps-B, lps-prop-pinch (4 pictures, background Transparent PNG) | fal-ai/bria/background/remove, $0.018 a picture | $0.0720 |
| Total at list price | | $0.1178 |
| Cap if the clip is billed as a whole second | $0.05 + $0.072 | $0.122, ask for $0.13 |

The prop still is included: the burst is on flat #808080 and the game draws it at the needle tip, so it needs a transparent matte. Transparent output means no black or grey boxes; each result is checked for all four corners fully transparent before anything is baked.
Not included: bridge 1 (dropped), any retry, voice. The entrance and exit are a game-drawn 0.1 s flash (no cost).
