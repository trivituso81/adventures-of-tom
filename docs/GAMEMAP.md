# Game Map (gamemap1, card c-gamemap1)

Tom (2026-12-07): the board moves work along but does not show the bigger topics, how far each is from done, or which are Active, waiting or parked. Plan: `claude/gamemap-plan.md`.

**Structure.** Pillar (7, fixed) > Part > Thread > Task. A thread is the unit Tom thinks in (for example Tom: Star Baker); a task is a board card. A board card links to a thread by one field, `thread`.

**Data.** `data/gamemap.json`: `limit` (4 Active), `quiet_hours` (48), `steps` (the five step names of each ladder), `pillars` (Tools has `pct: false`), `parts`, `threads` (`status` backlog, active, paused or done; `stage` 0 to 4 on a thread of a pillar with a percent, none on a shared thread or a tool; `est` the starting estimate and its reason; `by` and `at` set when Tom taps). A thread with a stage is done exactly when its stage is 4. Check: `python3 tools/gamemap_check.py` (also run by `board_check.py`, which refuses a `thread` that is not on the map).

**Maths.** Thread = stage x 25. Part = mean of its staged threads (planned ones count at 0). Pillar = mean of its parts. Tools has no percent. The page and the test both compute it (`rollup` in `gamemap.html`).

**Worked out from the board, never kept by hand.** Next step (first line of the newest open linked card), Waiting on (you if that card is Tom's, a service for a service run, else Claude, or whoever blocks it), Last touched (newest history stamp, or the end of a card's `changed` day). **Quiet** is Active and no linked card changed for 48 hours, or an open linked card is a Stuck twice card (`unstick`), or there is no card, or every card is Done.

**Saving.** The page saves like `board.html`: read the file again (blob API over 1 MiB), apply the one change, PUT with the sha, retry on 409; token in `aot-gh-token`. A fifth Active thread asks which of the four to pause and saves both in one commit. Stage 4 makes a thread Done; a Done thread moved elsewhere drops to stage 3.

**Where.** `gamemap.html` (ADMIN > Game Map, the Map button on the board, any Dashboard pane through Change page; `?thread=<id>` opens a thread). Test: `python3 tools/gamemap_test.py` (rollup, Quiet, limit, checkers, saves through the stub, screenshots at 951 x 648, 390 x 844 and 382 x 580).
