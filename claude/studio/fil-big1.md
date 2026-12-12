# fil-big1: The Floor Is Lava!, bigger lava and cushion, Rose jumps (filbig1, 2026-12-11)

Tom (12-11 20:31, after the lock at rev 6): "lava and cushion should be 50% bigger. rose should jump up and down on the cushion. specify any needed animations".

| Change | Where | Result |
|---|---|---|
| Lava 50% bigger | object `rose/floorlava-lava` h 0.62 to 0.93 | wide pool under every monster, still behind everyone |
| Cushion 50% bigger | object `rose/floorlava-cushion` h 0.4 to 0.6 | Rose lifted 13 px (was 9) so her feet stay on the bigger top |
| Rose jumps up and down | four `hop` steps on `self`, 20 px, 0.5 s, at 3.05, 3.55, 4.05, 4.55 s; a `boing` at each take-off | she lands on the cushion at 3.55, 4.05, 4.55, 5.05 s, then the hop back at 5.2 s |
| Cushion takes each landing | new `squishAt` on the cushion pop (0.6, 1.15, 1.65, 2.15, 2.65 s after it appears) | a mild squash on its foot at each landing |

Animations needed: none new. The jumps move her held-on-toes video up and down by the game; no new picture, no new video, $0.00. Optional, only if Tom wants a real crouch and spring in her body on each bounce: one new B to B bounce video (a Bridge between two B pictures, about the price of the two earlier bridges, $0.07 each); not made, not quoted for a go.

Frames looked at (951x648, big fish, trio, trio Overpepped): at 3.0 s her feet are on the cushion top; peaks about 33 px above it; at 4.95 s feet back on the cushion; the lava reaches no family member; Overpepped shows lava and the hit on all three monsters. Move file rev 7, spend $0.00.
