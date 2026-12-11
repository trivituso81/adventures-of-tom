# Backup-Lamby Snuggle Tuck (bst): matte, bake and wire notes (rosekf13, 2026-12-11)

Card c-rosekf13. Tom (11:14) GO on t-bst-matte-go up to $0.22. Nothing is voiced: the draft line "You can borrow Backup Lamby!" has no voice, no data/lines.js entry and no say step until Tom approves the wiring.

## Spend (claude/studio/fal-spend.json, move backup_lamby_snuggle_tuck)
| What | Endpoint | List price |
|---|---|---|
| B1 matte, 0.917 s | bria/video/background-removal/v3 | $0.0458 |
| B2 matte, 0.917 s | bria/video/background-removal/v3 | $0.0458 |
| B3 matte, trimmed to 15 frames, 0.625 s | bria/video/background-removal/v3 | $0.0313 |
| 3 figure stills (A, A open, B) and 2 prop stills (blanket, sitting Backup Lamby) | fal-ai/bria/background/remove | $0.018 each, $0.09 |
Matte total $0.2129 at list (cap $0.22), one pass each, no retry. The ledger rounds each row to two decimals, so it shows a little more. Move total with the bridges is about $0.44, under the $2 alert.

## The bake (tools/clip-bake/bst_bake.py)
- b1 is Bridge 1 pictures 0 to 18; b2 is Bridge 2 pictures 0 to 18 with the video lamb erased from picture 11 on; b3 is all 15 trimmed pictures of Bridge 3 (Tom: pictures 0 to 14, the static hold cut); stand is b3 picture 14 held; holda is the A and A-open stills (mouth swap); holdb is the B still held.
- The lamb erase (Tom: from picture 11, checked on every picture 11 to 18). Pictures 13 to 18: the lamb is a separate piece, so only the biggest piece is kept. Pictures 12 and 11: the lamb touches her hair and the bow, so the next picture's head is lined up to this one, everything outside that head is removed above the hands (rows below 540 are never touched), and a 45 px zone is repainted from the next picture's head pixels so the bow's left tail the lamb covered comes back. Result: one connected piece in every picture 11 to 18, and no cream lamb above the hands (most is 158 px of cream). A very faint seam in the hair shows at the repaint edge in picture 11 (claude/studio/bst-b2-erase-sheet.jpg).
- Joins (outline overlap, 1.0 is identical): b1 end to holda 0.979, holda to holda open 1.0, holda to b2 start 0.991, b2 end to holdb 0.98, holdb to b3 start 0.989, b3 end to stand 1.0, stand to b1 start 0.994. All above the 0.95 the rule asks for.

## The lamb in the game (the handoff Tom asked about)
Compared rose-backuplamby.png (the old prop) with the video lamb and the new matted bst-prop-backuplambysit.png (claude/studio/bst-lamb-compare-matted.jpg). The old prop is whiter, fluffier, front facing and on a magenta cut-out: it would pop at the handoff. The matted sitting lamb has the video lamb's cream curly wool and tan ears and hooves, so it is the one the game draws (art/stage/rose-bst_lamb.webp, 255 x 320). The blanket is art/stage/rose-bst_blanket.webp (400 x 348). The old rose/backuplamby object is not used by this move.

## The staging (data/moves/move-backup-lamby-snuggle-tuck.json, written by tools/polish/bst_wire.py)
Release picture 2.33 s: the game's lamb flies from her hands (release anchor 11.9 rows left of her middle, 82.9 above the feet) to the ally's feet, arriving at 3.4 s. The blanket flies from her hands to the ally at 2.8 s. At 3.4 s the heal sound, the heal and cleanse glow, the DEF UP status and SNUGGLE TUCK! land together. While the snuggled status lasts, the sitting lamb stays beside the ally (lasting entry, no second drop-in).
Recording faults found and fixed in this session (three real-time recordings at 951 x 648): the lamb dropped in a second time from the top of the screen at 3.4 s and then stood about 140 px too far toward the monster (fixed: no drop-in, offset set so the flown lamb and the lasting lamb are the same spot); the flight arc was far too tall (110 down to 95, with a small dx and dy so it lands at her feet); both flights now end where the lasting lamb stands.

## Known and not done
- The blanket's `pop` at 3.4 s does not show at the ally (only the heal glow does); the blanket's flight lands on her at 3.2 to 3.4 s and the glow covers the rest. Left as is; a free change if Tom wants the blanket to stay on her for a beat.
- No critic scoring round yet (polish-loop.md): Tom asked to audit first.

## rosekf18 (12-11, after Tom's audit)
Blanket: flies beside the lamb from 2.33 s in the back layer, then drapes behind the ally 3.32 to 4.4 s (2.1 times size, fades 0.4 s). The line is wired: data/lines.js rose.lamby_borrow and a say step at 0.6 s; the voice is made on card t-bst-voice (Tom's tap). Critic round 1: FIX, see claude/studio/polish/backup_lamby_snuggle_tuck.md.
