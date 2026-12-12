# Starter Splash keyframes: prep record (2026-12-10)

Card: c-polishloop7 (Star Baker). Source: Tom's zip `1a3c5bb8-ss.zip` (ss-A, ss-B, ss-Bopen, ss-prop-glob, JPEG 1530x2720) plus his sb-idle upload (JPEG). Files: `art/raw/keyframes/star-baker/`.

Prep (no fal spend): resized 1530x2720 to 720x1280 PNG (area filter); background connected to the border within 14 levels of grey snapped to exactly #808080 (JPEG noise was 120 to 128).

| File | Head top row | Feet row | Height | Feet x-center |
|---|---|---|---|---|
| sb-idle | 333 | 1101 | 768 | 361 |
| ss-A | 333 | 1101 | 768 | 361 |
| ss-B (after 1 px up shift) | 332 | 1101 | 769 | 361 |
| ss-Bopen (same shift) | 332 | 1101 | 769 | 361 |

Only shift applied: ss-B and ss-Bopen moved 1 px up (feet row 1102 to 1101). Limit was 6 px. ss-A needed none.
ss-Bopen is a mouth-only composite onto ss-B: the mouth and jaw region (beard to chin, x 272 to 414, y 496 to 587, 8,261 px) comes from the supplied ss-Bopen; every pixel outside it is byte-identical to ss-B (checked). ss-prop-glob was only resized.
