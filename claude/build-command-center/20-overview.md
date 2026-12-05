# Package P1 (card c-bcc2, build bcc2): navigation, shared counts, Overview

Spec sections: Navigation, Overview, Primary row content. Architecture: D6 to D8, D14. Read also `02-shared-invariants.md`.

## Objective
Replace the three tabs (Recent, In the works, Archive) with Overview (default), Pipeline, My Tests, History, and add the Overview. Pipeline, My Tests and History show what the old tabs showed until their own packages change them: Pipeline = old In the works, My Tests = its "Waiting on your test" group moved out, History = Recent with the Archive below.

## Files and functions
`engine/build-history.js`: `buildViewsHtml`, `buildAct` (act `view`), `buildRenderList`, `buildListHtml`, `buildWorksHtml`, `buildArchiveHtml`, `buildRenderChrome`, `BUILDLOG.view`. `build-history.css`. `tools/buildlog_test.py`.

## Instructions
1. Add `buildCounts()` returning `{building, queued, publishing, failed, needsYou, tests}` plus a `scope` sentence per key, computed from `buildMemo().pub`, `buildBoardCards('built' | 'queued' | 'test')` and `BUILDLOG.fail`. `needsYou` = `tests` for now. `buildWorksCount` keeps working by calling it.
2. `buildViewsHtml`: four buttons in the order Overview, Pipeline, My Tests, History; badges from `buildCounts()` on Pipeline (building + publishing) and My Tests (tests). Keep `aria-pressed` and `data-view` (`overview`, `pipeline`, `tests`, `history`). Default `BUILDLOG.view='overview'` in `buildHistoryOpen`.
3. `buildListHtml` serves `history` (the old Recent list, then the Archive months under it using `buildArchiveHtml`; read the archive on first History open as the old Archive tab did). `buildWorksHtml` serves `pipeline` (Publishing now, Being built, Queued, as today) and a new `buildTestsHtml` serves `tests` (the old "Waiting on your test" group, same rows).
4. Overview (`buildOverviewHtml`), in this order, each a section with a heading and a count with its scope: (a) Needs your attention: the 3 highest priority My Tests rows (play tests whose build is on this phone first, then the rest by newest `changed`) and "N in total" with a button to My Tests; each row opens its card (`board.html?card=<id>`) in one tap. (b) Pipeline summary: three counters "N building now", "N queued", "N publishing" that open Pipeline. (c) Active builds: the Being built rows. (d) Latest releases: the 5 newest non-housekeeping rows of the live list, tap opens the details sheet. When the board is not read yet show "Reading the board..." in (a) to (c), never zero.
5. Search (D7): typing switches `BUILDLOG.view` to `history` and remembers `BUILDLOG.prevView`; clearing the search (Clear button, Escape) restores it. Filters button and chips show on every tab; they filter History and the Overview latest releases.
6. Primary row text on Overview is the plain sentence; secondary line is build id, theme, time (the existing row). Cards without a build name show "no build name yet" as today.
7. Escape, the keyboard rules and the sheets keep working on every tab.

## Edge cases
Board unreadable (`boardState==='fail'`): sections (a) to (c) say "Could not read the board" with the existing Try again button; the header and (d) still work. No pushed list (token missing): publishing count is 0 with the scope text "from the GitHub list (not read)". Zero Needs your attention items: "Nothing needs you right now."

## Acceptance tests (add as B18 in `tools/buildlog_test.py`, portrait and landscape)
1. Open lands on Overview; the four tabs exist in order, each 44 px or more.
2. Overview counts equal the rows in Pipeline and My Tests (invariant I7), using the test's `BOARD2` data (4 building, 2 queued, 1 publishing with `PUBROW`, 2 tests).
3. Needs your attention lists at most 3 rows, the first being the play test whose build is on this phone, and "N in total" matches My Tests.
4. Tapping a Needs your attention row goes to `board.html?card=<id>` (check the link href).
5. History shows the same builds the old Recent tab showed plus the Archive months; B2 to B13 are updated to the new tab names and still pass in substance.
6. Typing a search from Overview shows History results; clearing it returns to Overview.
7. The header stays visible on every tab; polling (B17) is unaffected.
8. Every older check that named a tab is updated; no check is deleted without an equivalent.

## Definition of done
All of the above passes in both layouts, pictures of every tab looked at, full smoke passes, CHANGES heading `## bcc2`, Built notes added below, cards c-bcc2 shipped and c-bcc3 started (moved from Waiting by the board job when `bcc2` ships).

## Escalate when
The old tabs' tests encode behavior that cannot be kept on the new tabs without a design choice not in this file.

## Built notes
Built 2026-12-04, build `bcc2`. All in `engine/build-history.js`, `build-history.css` and `tools/buildlog_test.py`; no new script or data file.

What was built, against the Instructions:
1. `buildCounts()` returns `{building, queued, publishing, failed, needsYou, tests, boardReady, scope}`. `scope` is an object with one sentence per key ("building now", "queued", "publishing", "failed publish (the last run)", "waiting on your test"). Publishing and failed say "from the GitHub list (not read)" when that list was not read. `boardReady` was added beyond the listed keys so a screen can say "Reading the board..." instead of showing a zero. `buildWorksCount` calls it.
2. Four tabs, `data-view` `overview`, `pipeline`, `tests`, `history`; badges on Pipeline (building + publishing) and My Tests (tests), with an `aria-label` and `title` that carry the scope. Default view is Overview (`buildHistoryOpen`).
3. `buildListHtml` serves History (new `buildRecentHtml`, then an "Older than 7 days" divider, then `buildArchiveHtml`); `buildWorksHtml` is Pipeline; new `buildTestsHtml` is My Tests (same rows as the old group, same order: newest change first). Shared row builders (`buildCardRow`, `buildPubRows`, `buildBuiltRows`, `buildQueuedRows`, `buildTestRow`) feed all three screens. The archive is read when History opens (`act view`) or a search is typed.
4. `buildOverviewHtml` with the four sections in the order given. Priority for Needs your attention (`buildAttentionCards`): ask is play and the build is on this phone first, then newest `changed`. Each row is the same `<a href="board.html?card=<id>">` row Pipeline uses.
5. Search: `buildSearchChanged` switches to History, remembers `BUILDLOG.prevView` (and the scroll), and restores both when the search is cleared by the Clear button, Escape or deleting the text. Choosing a tab by hand forgets `prevView`. The search box and Filters button now show on every tab.
6. Rows on Overview are the existing rows (build name, sentence, theme and time); a card with no build name shows "no build name yet".
7. Escape, keyboard rules and sheets are unchanged and work on every tab.

Choices the package did not settle (all small, one line each):
- Latest releases is a flat list of the newest live rows, so tries of one card are not folded (History still folds them).
- The Filters "Show housekeeping" switch also shows housekeeping builds in Latest releases; otherwise they are left out.
- My Tests keeps the old group's order (newest change first). Only Needs your attention puts the play test of this phone first, so the two lists can differ in order until package 40.
- When the board is not read, the whole Pipeline section of Overview says "Reading the board..." (its publishing count needs only GitHub, but the package says sections a to c).
- A tab chosen by hand while a search is typed keeps the text in the box and leaves the tab's own list unfiltered.

Tests (`tools/buildlog_test.py`, 376 checks, portrait and landscape, all pass): new B18 covers acceptance 1 to 8 plus the edge cases (board reading, board unreadable with Try again, no pushed list, zero tests, the 3 row cap with the play test of this phone being the oldest change). Older checks that named a tab were moved, none deleted without an equivalent: B2 to B8, B11 and the archive checks run on History; B10 split into Pipeline and My Tests (the "In the works 7" badge became "Pipeline 5" and "My Tests 2"); B12 now says the archive is read once, when History opens or a search is typed (checked from Overview and on builds.html); B13 opens on Overview and checks the marker on History; B15 loops over the four tabs; B16 pills checked on Pipeline and My Tests. The helper `tags_in_list` now lists only rows with a build name. Every picture was looked at (`/tmp/bl`, 2-overview, 2b to 2e, 14 to 16b, 20 to 26).
