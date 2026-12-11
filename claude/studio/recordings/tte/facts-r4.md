# Measured facts: grand_jete_spotlight_finale, round 4

A measurement flags. It never fails a line by itself: look at the frame it points to.

| Rule | | What was measured |
|---|---|---|
| record | ok | 2 of 2 captures played in real time with no page error |
| E12 | ok | no shape or pixel word drawn in code |
| E31 | note | polish steps in the move file: takeover, punch, shake, slow, paint, takeover |
| E15 | ok | no hold or slow motion while the line is spoken |
| E24 | ok | on screen 10.02, 10.02 s; a Capstone is 10.0 s |
| E11 | note | 951x648-big: grace/tte_curtain is cut by the screen edge for 0.80 s (an entry or exit from off screen counts; look at the strip) |
| E28 | FLAG | 951x648-big: grace/tte_rose is behind a panel (b3-turns) for 0.40 s, at worst 47 percent of it |
| E11 | note | 951x648-trio: grace/tte_curtain is cut by the screen edge for 0.78 s (an entry or exit from off screen counts; look at the strip) |
| E28 | FLAG | 951x648-trio: grace/tte_rose is behind a panel (b3-turns) for 0.33 s, at worst 37 percent of it |

951x648-big: on screen 10.02 s, 56.6 frames a second, mover 168 px tall on this screen. Things drawn:

| Thing | From | To | Height (share of mover) | Px tall | Cut by edge (s) | Behind a panel (s) |
|---|---|---|---|---|---|---|
| grace/tte_curtain | 0.00 | 9.48 | 2.20 | 369 | 0.80 | 0.00 |
| grace/srb_spot | 0.00 | 8.27 | 2.00 | 336 | 0.57 | 0.12 b3-cards |
| paint:racket-rings | 4.37 | 5.07 | 1.82 | 306 | 0.00 | 0.00 |
| grace/tte_rose | 6.79 | 8.80 | 0.80 | 134 | 0.00 | 0.40 b3-turns |

951x648-trio: on screen 10.02 s, 56.9 frames a second, mover 168 px tall on this screen. Things drawn:

| Thing | From | To | Height (share of mover) | Px tall | Cut by edge (s) | Behind a panel (s) |
|---|---|---|---|---|---|---|
| grace/tte_curtain | 0.00 | 9.47 | 2.20 | 369 | 0.78 | 0.00 |
| grace/srb_spot | 0.00 | 8.25 | 2.00 | 336 | 0.44 | 0.23 b3-cards |
| paint:racket-rings | 4.36 | 5.07 | 1.82 | 306 | 0.00 | 0.00 |
| grace/tte_rose | 6.76 | 8.78 | 0.80 | 134 | 0.00 | 0.33 b3-turns |
