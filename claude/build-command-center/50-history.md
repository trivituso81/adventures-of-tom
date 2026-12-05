# Package P3a (card c-bcc5, build bcc5): History

Spec section: History. Architecture: D6, D7. Read also `02-shared-invariants.md`. Starts after bcc4 shipped.

## Objective
History is the single place for every build: recent and archived together, searchable, filterable by date, theme, deployment status and test status, with the live and phone builds marked and older dates and months opened on demand.

## Files and functions
`engine/build-history.js`: `buildListHtml`, `buildArchiveHtml`, `buildArchiveLoad`, `buildHay`, `buildMatch`, `buildQuery`, `buildFilterPass`, `buildFiltersHtml`, `BUILDLOG.f`. `build-history.css`. `tools/buildlog_test.py`.

## Instructions
1. One scroll: today and the other days of the last 7 days (today open, others closed, as now), then the Archive months below (newest month open, days closed, as now). The old Archive button is gone since P1; remove any dead code.
2. Mark the live build and the phone's build on their rows with words: the row chips already say LIVE and YOUR TEST; add a "LIVE NOW" chip on the newest live row and keep "THIS PHONE IS HERE". Both stay visible even when a filter would hide them (like the existing phone rule).
3. Filters sheet gains Date (Today, Last 7 days, Older) beside Theme, Status and Housekeeping. Status options: Publishing, Live, On this phone, Waiting on you (test status). Chips show applied filters (existing).
4. Search matches build ids, sentences, themes, card titles and card ids (add the card id to `buildHay`); words are marked in rows as now.
5. Expanding an older day or month happens by tap and is remembered while the screen is open (existing state).
6. The Archive months load when History opens or a search is typed (existing `buildArchiveLoad`), with the "Still reading the older builds..." line.

## Edge cases
Search while the archive is still loading shows what is loaded and updates. A filter that matches nothing shows "No builds match" with a Clear all button (existing wording kept).

## Acceptance tests (B21)
1. History lists the Archive months under the recent days in one scroll.
2. LIVE NOW is on exactly one row, the newest live build.
3. The Date filter Older shows only archive rows; Today shows only today's.
4. Search by a card id finds its build.
5. The live and phone builds stay visible under a Theme filter that excludes their theme.
6. B2 to B13 (recent, tries, housekeeping, search, archive) still pass.

## Definition of done
As P1 with `## bcc5`.

## Escalate when
Merging the Archive under the recent list makes the page slower than 1 s to open on the test's 300 rows plus archive (measure in the test and report).

## Built notes
(not built yet)
