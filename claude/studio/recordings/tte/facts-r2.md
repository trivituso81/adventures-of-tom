# Measured facts: grand_jete_spotlight_finale, round 2

A measurement flags. It never fails a line by itself: look at the frame it points to.

| Rule | | What was measured |
|---|---|---|
| record | ok | 2 of 2 captures played in real time with no page error |
| E12 | ok | no shape or pixel word drawn in code |
| E31 | note | polish steps in the move file: punch, shake, slow, paint |
| E24 | ok | on screen 10.02, 10.02 s; a Capstone is 10.0 s |
| E28 | FLAG | 951x648-big: grace/srb_spot is behind a panel (b3-cards) for 0.57 s, at worst 17 percent of it |
| E28 | FLAG | 951x648-trio: grace/srb_spot is behind a panel (b3-cards) for 0.65 s, at worst 17 percent of it |

951x648-big: on screen 10.02 s, 56.0 frames a second, mover 168 px tall on this screen. Things drawn:

| Thing | From | To | Height (share of mover) | Px tall | Cut by edge (s) | Behind a panel (s) |
|---|---|---|---|---|---|---|
| grace/tte_curtain | 0.00 | 9.45 | 2.20 | 369 | 0.00 | 0.00 |
| grace/srb_spot | 0.59 | 8.85 | 2.00 | 336 | 0.00 | 0.57 b3-cards |
| paint:racket-rings | 4.34 | 4.94 | 0.68 | 115 | 0.00 | 0.00 |
| grace/tte_rose | 6.75 | 8.77 | 0.55 | 92 | 0.52 | 0.22 b3-turns |

951x648-trio: on screen 10.02 s, 56.2 frames a second, mover 168 px tall on this screen. Things drawn:

| Thing | From | To | Height (share of mover) | Px tall | Cut by edge (s) | Behind a panel (s) |
|---|---|---|---|---|---|---|
| grace/tte_curtain | 0.00 | 9.47 | 2.20 | 369 | 0.56 | 0.00 |
| grace/srb_spot | 0.59 | 8.87 | 2.00 | 336 | 0.00 | 0.65 b3-cards |
| paint:racket-rings | 4.35 | 4.96 | 0.68 | 115 | 0.00 | 0.00 |
| grace/tte_rose | 6.77 | 8.79 | 0.55 | 92 | 0.53 | 0.22 b3-turns |
