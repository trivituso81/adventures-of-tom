# Package P3b (card c-bcc6, build bcc6): build details

Spec section: Build details. Architecture: D12. Read also `02-shared-invariants.md`. Starts after bcc5 shipped.

## Objective
The details view shows every field the spec lists and is a docked side panel on a wide window and a full-screen view on a phone, never a modal on top of a modal.

## Files and functions
`engine/build-history.js`: `buildSheetHtml`, `buildSheetRender`, `buildSheetOpen`, `buildStatusSentence`, `buildCardInfo`. `build-history.css` (`.bl-dwrap`, `.bl-sheet`). `tools/buildlog_test.py`.

## Instructions
1. Fields, in order: sentence, build id with Copy name, made time (existing), lifecycle (Pushed, Publishing, Live, with the time the data has), deployment status (the Status line: live, publishing, failed publish, on this phone, update first), test status (the open Tom card's type label and `next`, or "No test open"), release notes (the CHANGES heading line is the sentence; add the build's `docs/CHANGES.md` heading text only if the data already carries it, else omit), related card with Open card link, acceptance criteria (the Tom card's `next`), actions: Copy name, Open card, Update game (only when the build is newer than this phone's and live).
2. Layout: when `#buildlog` is 900 px wide or more (media query on the page, `window.innerWidth>=900` for the in-game overlay does not apply), `.bl-panel` becomes two columns: the list on the left, the details panel on the right, no backdrop, and selecting another row replaces the panel content. Below 900 px the details cover the panel full screen (no backdrop sheet) with a Back button 44 px high at the top.
3. The Filters sheet keeps its own sheet; opening details while the Filters sheet is open closes Filters first (no stacked sheets).
4. `builds.html?build=<name>` still opens the details; on a wide window it opens the panel.

## Edge cases
A build with no card: no card section, "No card" text. Escape closes details, then clears search, then closes the screen (existing order). The panel keeps its scroll position across a poll (I6): only redraw it when its build's data changed.

## Acceptance tests (B22)
1. At 430 px wide the details are full screen with a Back button (44 px), no element with class bl-sheetwrap overlay.
2. At 1280 px wide (a new test context) the panel docks right and the list stays visible; clicking a second row replaces it.
3. All spec fields are present for a build with a card and a Tom test open.
4. Update game shows only for a live build newer than the phone's and calls the reload.
5. A poll while details are open does not reset the panel scroll.
6. Existing B3 and B13 sheet checks updated and pass.

## Definition of done
As P1 with `## bcc6`.

## Escalate when
The in-game overlay is always narrower than 900 px so the docked layout cannot be exercised outside `builds.html`; if so, build it for the page only and say so.

## Built notes
(not built yet)
