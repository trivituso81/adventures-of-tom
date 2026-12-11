# gsp matte, bake and wire (gspkf4)

Tom's GO (12-11 12:34, t-gspmatte-go): matte the three trims and four stills once each, cap $0.33, quote $0.2428.

| Job | Endpoint | Units | Booked |
|---|---|---|---|
| gsp1 frames 1 to 14 | bria/video/background-removal/v3 | 14 frames | $0.0292 |
| gsp2 frames 1 to 33 | bria/video/background-removal/v3 | 33 frames | $0.0688 |
| gsp3 frames 1 to 35 | bria/video/background-removal/v3 | 35 frames | $0.0729 |
| gsp-A, gsp-Aopen, gsp-B, gsp-Bopen | fal-ai/bria/background/remove | 4 pictures | $0.072 |
| Total | | | $0.2329 |

Every job finished the first time, no retry, no second seed. Move total with the bridges: $0.50 (no $2 alert).

Bake (`tools/clip-bake/gsp_bake.py`): mattes decoded, detached specks under 80 px cleared (10 in all), A is the last intro frame and B the last turn frame, each with the mouth pasted from the open still (`mouthpaste.py`); parts intro 14 pictures, holda 2, turn 33, holdb 2, lower 35. Wiring: `tools/polish/gsp_wire.py`, test `tools/movebench/gsp_test.py`.

Decisions: the turn starts at 1.75 s (not 1.9) so all 33 pictures play at 1.2x instead of 1.375x; the four paid still cut-outs are kept (`gsp-*-cut.png`) but not used; the last picture of gsp3 has Grace mid-blink, kept as Tom asked (all 35 frames).

Recordings: gsp-fight-big-951x648.mp4, gsp-fight-trio-951x648.mp4, gsp-fight-beats-sheet.jpg.
