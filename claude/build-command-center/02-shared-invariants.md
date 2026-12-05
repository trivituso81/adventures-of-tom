# Build Command Center: shared invariants (apply to every package)

Every executor reads this file and its own package file, and nothing else from this folder unless its package names it.

| # | Invariant |
|---|---|
| I1 | Reuse `engine/build-history.js` and `build-history.css`. No new script, no framework, no new data file. No unrelated refactoring. Classic script, one global scope. |
| I2 | Keep every existing function name and behavior a test uses unless the package says it changes; when a package changes wording a test checks, it updates that test in the same push and says so in its Built notes. |
| I3 | One source of truth per fact: live build = site list, publishing = pushed list minus site list, card state = the board. The screen never writes the board or any repo file. |
| I4 | Status is always words first (a label or icon), color second. Spec colors: live and success `#69D5A0`, building `#E4C779`, action required `#E6A16D`, failed `#EA7D7D`. |
| I5 | Every tappable thing is at least 44 px tall (the test helper `small(pg)` must return an empty list). |
| I6 | A refresh, poll or board read never reloads the game, closes a sheet, clears a search or filter, or moves the list's scroll position. Only UPDATE GAME reloads. |
| I7 | Counts come from `buildCounts()` only (after P1), and every count's scope is written next to it ("3 building now", "2 waiting on your test"). A test checks that each count equals the rows listed under it. |
| I8 | No fabricated progress: no percentages, no estimated times. Elapsed time only from a stored start time; when it is missing, show nothing. |
| I9 | The packages are sequential. A package never starts before the one before it has shipped (its card is Waiting until then). |
| I10 | No em dashes in anything shown to Tom or written to the repo docs and cards. |
| I11 | Tests: `python3 tools/buildlog_test.py /tmp/bl` passes in portrait and landscape and every picture it writes for the package is looked at before pushing. Because `engine/build-history.js` loads through `index.html`, the full `python3 tools/smoke.py` runs too. Then `python3 tools/board_check.py`. |
| I12 | Push with the repo routine: a `## <tag> (<date>): ...` heading in docs/CHANGES.md, commit with the attribution lines, `python3 tools/ship.py <tag>`. First push of the session is `board: start <card id>`. |
| I13 | Escalate only on a real conflict: write "ended without shipping" on the card with the one conflict and stop. Do not redesign. |
