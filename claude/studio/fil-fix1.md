# The Floor Is Lava! (fil): free fixes after Tom's first watch (filfix1, card c-filfix1, 2026-12-11)

Tom (12:11): art, bridges, cushion landing, blink and the Bridge 2 join PASS; spend $0.00; do not regenerate art or mattes. Three free items.

| Item | Finding | Change |
|---|---|---|
| 1. The third trio monster (Skeeter Swarm, back row) had no lava, hit or Toasty | Not a bug and not an immunity. The move is a one-row hit (data/b3-kit-rose.js, target foe_row): the player picks the Front or Back row on the command screen and the recording picked the front (two Mudlings). Nothing makes flying monsters immune. The lava follows the targets (each_target_feet), so only the hit row shows lava. Overpep (data/b3-overpep.js) widens it to all monsters ("The whole monster floor turns to lava: all monsters go Toasty") | No rules change. Recorded the Overpepped play too (KC_OVERPEP=1, new in tools/polish/record.py): all three monsters, the swarm included, get lava, the hit, damage and Toasty |
| 2. The gold shield glow washed Rose out | The `glow` step was drawn additively in the front layer over the people | New `under: true` and `alpha` on a glow step (engine/b3-stage.js, tools/movebench/schema.py, docs/MOVE_FILES.md): a soft ground pool behind everyone. The move uses under, alpha 0.45; Rose and Lamby stay crisp (crops of 3.0, 3.9 and 4.3 s looked at) |
| 3. Splash punch on the big fish | scale 'target' gave 1.36x on the big fish | New `tboost` on a pop step (1 to 3); the splash uses 1.7, so a boss gets a bigger splash and the small monsters are unchanged |

Round 1 of this fix used alpha 0.3, which was barely visible; round 4 (0.45) is the one filmed. Spend $0.00. Move file rev 6.
