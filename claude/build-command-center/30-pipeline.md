# Package P2a (card c-bcc3, build bcc3): Pipeline

Spec section: Pipeline. Architecture: D9. Read also `02-shared-invariants.md`. Starts after bcc2 shipped.

## Objective
Pipeline shows four sections: Publishing now, Being built, Queued, Failed or blocked, each with an explicit scope count, elapsed time and failure information only where the data has them.

## Files and functions
`engine/build-history.js`: `buildWorksHtml` (becomes `buildPipelineHtml`; keep `buildWorksGroup`, `buildWorksCount` as thin callers if tests use them), `buildBoardCards`, `buildCounts`, `buildStarted`. `build-history.css`. `tools/buildlog_test.py`.

## Instructions
1. `buildBoardCards('queued')` returns only Claude cards in `up` (not backlog). New kind `'blocked'` returns Claude cards in `wait` (not backlog). `buildCounts().queued` and `.failed` follow; `failed` = (publish failed ? 1 : 0) + blocked cards.
2. Sections in this order: Publishing now (open), Being built (open), Queued (closed, expandable, "Show all N" past 5 rows), Failed or blocked (open when not empty). Section headings show `N` and the scope: "N pushed, not on the site yet", "N cards in progress", "N cards up next", "N need attention".
3. Each Being built row shows the build stage word "Building" and "started <time>" (existing `buildStarted`); each Publishing row shows "Publishing" and the elapsed time since the build's `at` (words only: "4 min"), no percentage and no bar.
4. Failed or blocked: when `BUILDLOG.fail` is set, a first row "Last publish failed" with the time, linking to `https://github.com/trivituso81/adventures-of-tom/actions/workflows/publish.yml`. Each blocked card row shows its title, "waiting on <waiting_on>" (the lane name) and, when it has one, the text of its newest history line (cut to 2 lines). A card with no history line shows nothing extra.
5. Every row with a card links to `board.html?card=<id>`; a publishing row opens the details sheet.
6. Counts in Overview and tab badges follow `buildCounts()` (nothing else changes there).

## Edge cases
No board: the existing "Reading the board..." and Try again states. Card without `started_at`: no time shown (I8). A build that is both pushed and in the live list is not publishing (existing rule).

## Acceptance tests (B19)
1. With `BOARD2` the four sections show 1 publishing (with `PUBROW`), 4 being built, 2 queued, and the blocked count equals the test's `wait` cards after the test data is updated to have one `wait` card with a `waiting_on` and a history line.
2. Counts equal rows (I7), also in the Overview and the tab badge.
3. No row contains "%" or a progress bar element.
4. Failed publish: with the stubbed runs route returning a failure, the first row of Failed or blocked says "Last publish failed" with the time.
5. A card without `started_at` shows no time text.
6. Queued shows at most 5 rows closed, "Show all N" expands.
7. Existing In the works checks (B8, B9, B10, B15) updated to the new names and still pass.

## Definition of done
As P1: tests in both layouts, pictures looked at, smoke, CHANGES `## bcc3`, Built notes, c-bcc3 shipped.

## Escalate when
`wait` cards carry no field that says what they wait on and the lane name alone makes the section misleading.

## Built notes
(not built yet)
