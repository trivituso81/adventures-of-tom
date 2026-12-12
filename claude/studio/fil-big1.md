# fil-big1: The Floor Is Lava!, bigger lava and cushion, Rose jumps (filbig1, 2026-12-11)

Tom (12-11 20:31, after the lock at rev 6): "lava and cushion should be 50% bigger. rose should jump up and down on the cushion. specify any needed animations".

| Change | Where | Result |
|---|---|---|
| Lava 50% bigger | object `rose/floorlava-lava` h 0.62 to 0.93 | wide pool under every monster, still behind everyone |
| Cushion 50% bigger | object `rose/floorlava-cushion` h 0.4 to 0.6 | Rose lifted 13 px (was 9) so her feet stay on the bigger top |
| Rose jumps up and down (filbig2, Tom 12-11 20:57: use her own jump animation, reversed, not the picture moving) | four parts `bounce1` to `bounce4` of the `rose_fil_hop` clip, backward, forward, backward, forward, 0.55 s each (1.67x), 3.0 to 5.2 s; a `boing` in each | she crouches, springs and lands on the cushion four times, then the hop back at 5.2 s; the held-on-toes clip is purged |
| Cushion takes each landing | new `squishAt` on the cushion pop (0.6, 1.15, 1.7, 2.25 s after it appears) | a mild squash on its foot at each landing |

Animations needed: none new. The jumps are her existing hop video (Bridge 2) used four times, reversed and forward alternately; no new picture, no new video, $0.00. Known limit: each bounce goes A to B or B to A (pointing pose and toes pose alternate); a bounce that starts and ends on the same pose would be one new video, a paid choice for Tom.

Frames looked at in filbig1 (951x648, big fish, trio, trio Overpepped; filbig2 re-recorded big fish and trio): at 3.0 s her feet are on the cushion top; peaks about 33 px above it; at 4.95 s feet back on the cushion; the lava reaches no family member; Overpepped shows lava and the hit on all three monsters. Move file rev 7, spend $0.00.
