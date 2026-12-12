# Rose bas turn 2: bake notes (bas2kf4)

| Item | Source | Result |
|---|---|---|
| b5 C to D | bas5-C-D video matte (Bria v3) | 21 pictures kept of 22 (overlap with D 0.981 at picture 20) |
| b6 D to E | bas6-D-E | 19 kept (0.987 at picture 18) |
| b7 E to standing | bas7-E-stand | 22 kept (0.933 at the last, the video's own end) |
| holdd | bas-D and bas-Dopen cut-outs | 2 pictures, mouths differ by 83 pixels |
| holde | bas-E cut-out | 13 copies |
| stand2 | last kept picture of b7 | 13 copies, joins b7 exactly |

Spend: video mattes $0.138, still mattes $0.054, total $0.192 (cap $0.21); bas ledger $1.35. One pass each, no retry.
Why stand2: turn 1's rose_bas_stand overlaps the end of b7 by only 0.93, under the 0.95 join rule, so turn 2 has its own standing hold.
Baker: python3 -I tools/clip-bake/bas2_bake.py <work dir>. Wiring: python3 tools/polish/bas2_wire.py (start from the committed move file), then bundle.py and build_map.js.
