# Package P2b (card c-bcc4, build bcc4): My Tests inbox

Spec section: My Tests. Architecture: D10, D11. Read also `02-shared-invariants.md`. Starts after bcc3 shipped.

## Objective
My Tests becomes an actionable inbox of the open Tom cards, grouped by feature, typed, with the latest applicable build, acceptance text and one-tap access to the card where the pass and request-changes actions live.

## Files and functions
`engine/build-history.js`: `buildTestsHtml`, `buildBoardCards('test')`, `BUILD_ASKS` (add `decide`, `setup`), `buildTomBuild`, `buildEntry`, `buildStat`. `build-history.css`. `tools/buildlog_test.py`.

## Instructions
1. `BUILD_ASKS` becomes play, pictures, animations, voice, script, decide, setup. Update `buildCounts().tests` and the "Waiting on your test" wording to "Waiting on you".
2. Type label per card from `ask`: play = Gameplay test, pictures or animations = Visual review, voice, script or setup = Asset or input request, decide = Approval. Shown as a small label on the row (words, I4).
3. Group rows by the Claude card whose `after` is this card (the feature); group heading = that Claude card's title; a card with no such Claude card goes in "Other". Groups sorted by newest `changed` of their cards.
4. Each row: card title, type label, the build pill (`buildTomBuild`, else "build not named yet"), where it is ("on this phone", "update the game first", "still publishing", "build not found" as the existing rule), and the card's `next` text as the acceptance text, cut to 3 lines with "Show more".
5. Actions: one button "Open card" (`board.html?card=<id>`, 44 px). The Overview Needs your attention rows use the same link. No write code in this file (I3).
6. Earlier outcomes: when the card's `history` has lines, a "History" toggle lists them (date and text). Valid outstanding tests are never hidden because a newer build exists: the row says which build is the latest for the feature and keeps the older one listed.
7. Order inside a group: play tests whose build is on this phone first, then by `changed` newest.

## Edge cases
A decide card has `choices`: show their count only ("3 choices"), the choosing happens on the board. Cards in `wait` lane Tom (waiting on Claude) do not show (existing rule `c.col!=='wait'`). Backlog cards never show.

## Acceptance tests (B20)
1. With test data containing one card of each ask, the rows show the five type labels correctly.
2. Two Tom cards handed to by the same Claude card appear in one group with that card's title.
3. A decide card appears (new) and counts in the tab badge and the Overview total.
4. Each row has an Open card link with the right href and is 44 px or more.
5. The acceptance text is cut to 3 lines and Show more reveals the rest.
6. An older outstanding test stays listed when a newer build of its feature exists.
7. B9, B10 and the earlier "Waiting on your test" checks are updated and pass.

## Definition of done
As P1 with `## bcc4`.

## Escalate when
Grouping by `after` leaves most cards in Other on the real board (check `data/board.json`; if more than half, stop and report the counts).

## Built notes
Built as bcc4 (2026-12-06). Done as written, with these calls: Other is listed last (not by `changed`); `after` on a Claude card may be a list so one Claude card can hand to two Tom cards (the board only writes a string today); the detail sheet keeps its own test-or-look list; Overview rows show the type label as the chip. The real board has 70 open Tom cards, 5 under Other. B9 and B10 wording and counts updated, B20 added to `tools/buildlog_test.py`.
