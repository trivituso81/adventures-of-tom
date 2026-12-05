# Build Command Center: architecture and decisions (technical architect pass, 2026-12-04, build bcc1)

Read with `00-product-spec.md`. Every decision below is made; executors build it and write what differed into the Built notes at the end of their package file.

## 1. What exists (facts, read from the repo on 2026-12-04)

| Part | Where | Notes |
|---|---|---|
| The screen | `engine/build-history.js` (one classic script, state in `BUILDLOG`, functions named `build*`), styles `build-history.css` | Opens in the game (`buildHistoryOpen`, welcome chip and menu box) and as the page `builds.html` (`BUILDLOG.page`) |
| Tabs today | `buildViewsHtml`: Recent, In the works (count), Archive | Search box and Filters sheet (theme, status, housekeeping) already exist |
| Live list | `data/build-history.js` (last 7 days, at least 50), older in `data/build-archive/<YYYY-MM>.json` | Written by `tools/build_history.py` in the push that Pages publishes |
| Pushed list | `GET /contents/data/build-history.js?ref=main` (GitHub API) | A build in it but not in the live list is PUBLISHING (`BUILDLOG.pushed`, `buildMemo().pub`) |
| Publish result | `GET /actions/workflows/publish.yml/runs` | `BUILDLOG.fail` holds the time of the last failed run |
| Board | `GET /contents/data/board.json` (raw), site copy as fallback (`BUILDLOG.board`) | Cards: `lane`, `col` (`up`, `prog`, `wait`, `done`), `tag`, `ask`, `after`, `started_at`, `backlog` |
| Kanban link | `board.html?card=<id>` | Opens the card sheet |
| Tests | `tools/buildlog_test.py` (checks B1 to B17, portrait and landscape, GitHub and the board stubbed) | Add checks here; never a second test file for this screen |

## 2. Decisions

| # | Question | Decision | Why |
|---|---|---|---|
| D1 | What is the live build? | The newest row of the list the SITE serves (`buildLive()`). Publishing = in the pushed list, not on the site. Failed = the last completed `publish.yml` run failed. | The list file only reaches the site when the publish finished, so it is authoritative; a card's state or a phone's version is never used |
| D2 | Phone state | `buildDeviceState()`: `ok` (phone build is the newest live row), `update` (newer live rows exist), `unknown` (no list, no saved phone build, or the build is not in the list) | Spec: explicit up to date, update available, unknown |
| D3 | Real time | No SSE or WebSocket: the site is static (GitHub Pages) and has no server. Site files are polled every 10 s while the screen is open and in view (`buildPollSite`, free, not rate limited). GitHub API reads (pushed list, publish run, board) stay at 60 s with a saved token and 300 s without (3 reads a check, 60 reads an hour without a token). Foreground, `online` and back-forward restore read at once. | The spec's 1 to 2 s target cannot be met on static hosting. 10 s for LIVE and the phone's status, up to 60 s (with token) for PUBLISHING, board and test changes. Tell Tom this as a known gap, never claim 1 to 2 s. |
| D4 | Sync honesty | `buildSyncState()`: `checking`, `live` (last read worked, under 35 s old), `stale` (worked but older than 35 s, timers paused), `offline` (last read failed or `navigator.onLine` is false). The header shows the words and the time of the last good read. | Spec: display stale and offline honestly |
| D5 | Redraw rules | A poll that changed nothing redraws only the header (compare `BUILDLOG.stHtml`); a changed list redraws once and keeps `scrollTop`, filters, open days, tries and the open sheet (all kept in `BUILDLOG`). New or newly live rows get class `bl-new` for 4 s. Nothing in a poll ever reloads the game; only the UPDATE GAME button does. | Spec: preserve scroll, filters, expanded sections; highlight changes; never interrupt gameplay |
| D6 | New tab set | Overview (default), Pipeline, My Tests, History. History = today's Recent list with the Archive months below it in one scroll (Archive code reused, not rewritten). | Spec navigation; reuses `buildListHtml` and `buildArchiveHtml` |
| D7 | Search and filters | Search box and Filters button sit above the tab content on every tab. Typing a search on any tab switches to History and shows the results there (a search is a history list); clearing it returns to the tab the user was on (`BUILDLOG.prevView`). Filters apply to History and to the build rows of Overview. | Spec: global search and filters, without inventing a result layout per tab |
| D8 | One counting function | `buildCounts()` returns every number the screen shows: `building`, `queued`, `publishing`, `failed`, `needsYou`, `tests`, each with its scope sentence. Tab badges, Overview and Pipeline read only it. | Spec: counts reconcile with their defined scopes (invariant I7) |
| D9 | Pipeline groups | Publishing now (pushed list minus live list), Being built (Claude cards `prog`), Queued (Claude cards `up`), Failed or blocked (last publish failed, plus Claude cards in `wait`, each with its `waiting_on` lane). No percentages; elapsed time from `started_at` only when present; failure reason only the text the data has (a history line, a run time). | Spec: no fabricated progress. Note: today's "Queued" also holds `wait` cards; P2a moves them to Failed or blocked and updates the tests that count them |
| D10 | My Tests data | Open Tom cards (not backlog, lane `tom`, not `col: done`) with `ask` in play, pictures, animations, voice, script, decide or setup. Type label: play = Gameplay test, pictures and animations = Visual review, voice, script and setup = Asset or input request, decide = Approval. Group by the Claude card that hands to it (`after`) so one feature is one group. Latest applicable build = `buildTomBuild(card)` (existing rule), history of earlier outcomes read from the card's `history`. | Reuses the `buildBoardCards('test')` rule and `buildOf` |
| D11 | Test actions | Pass and Request changes live on the board card (All good, Something is wrong, I did this). My Tests and Overview link to the card (`board.html?card=<id>`), one tap; they do not copy the board's write code. Acceptance criteria shown are the card's `next` text. | A second writer of card state would be a second source of truth (invariant I3). This is a deviation from the spec's in-place actions; recorded here |
| D12 | Build details | The existing details sheet (`buildSheetHtml`) gains the fields the spec lists. Width 900 px or more (the page `builds.html` on a desktop): the sheet docks as a right side panel beside the list. Narrower: the sheet is a full-screen view (no nested modal). | Spec: desktop panel, mobile full screen |
| D13 | Visual system | New pieces use the spec's tokens from P0. P4 defines them as CSS variables in `build-history.css` (`--bc-canvas`, `--bc-surface`, `--bc-gold`, `--bc-text`, `--bc-live`, `--bc-building`, `--bc-action`, `--bc-failed`) and maps the old colors to them. Headings serif, build ids monospace. | Spec visual system, one place to change |
| D14 | Files | No new script. All code stays in `engine/build-history.js` and `build-history.css`. Packages are therefore strictly sequential. | One file owner at a time (invariant I9) |

## 3. Data contract (what each view may read)

| View | Reads | Never reads |
|---|---|---|
| Header | `buildLive()`, `buildMine()`, `buildDeviceState()`, `buildSyncState()`, `BUILDLOG.fail` | Cards |
| Overview | `buildCounts()`, `buildNeedsYou()` (My Tests rows, ranked), active Pipeline rows, newest 5 history rows | Anything not in these |
| Pipeline | `buildMemo().pub`, `buildBoardCards('built' / 'queued')`, `BUILDLOG.fail` | History |
| My Tests | `buildBoardCards('test')`, `buildTomBuild`, `buildEntry`, `buildStat` | Pipeline groups |
| History | `buildAllRows()`, archive rows, filters, search | Cards except titles for search |

## 4. Package order and owners

| Order | Card | Package file | Model and effort | Waits on |
|---|---|---|---|---|
| 0 | c-bcc1 | `10-live-status.md` | built this session | none |
| 1 | c-bcc2 | `20-overview.md` | Sonnet 5.5, high (a new tab bar and a counting function that three views share) | c-bcc1 |
| 2 | c-bcc3 | `30-pipeline.md` | Sonnet 5.5, medium | c-bcc2 |
| 3 | c-bcc4 | `40-testing-inbox.md` | Sonnet 5.5, medium | c-bcc3 |
| 4 | c-bcc5 | `50-history.md` | Sonnet 5.5, medium | c-bcc4 |
| 5 | c-bcc6 | `60-build-details.md` | Sonnet 5.5, medium | c-bcc5 |
| 6 | c-bcc7 | `70-visual-polish.md` then `90-integration-tests.md`, hands to Tom's play card `t-bccplay` | Sonnet 5.5, medium | c-bcc6 |

Escalation is by exception: a package that finds the instructions disagree with the code stops, writes "ended without shipping" with the one conflict on its card and does not redesign. No separate review model runs on a package whose acceptance tests pass.

## 5. Gaps Tom should know

| Gap | Effect | Option later |
|---|---|---|
| 1 to 2 s propagation is not possible on static hosting | LIVE and phone status refresh in 10 s; PUBLISHING, board and tests in 60 s with a saved GitHub token, 5 min without | A small status file written by `publish.yml` would not be faster; only a hosted backend would. Not planned |
| Pass and Request changes are on the board card, not in the Builds screen | One extra tap | Revisit only if Tom asks |
| Failure reasons | Only a time and the card's own history text | Needs the publish workflow to write a reason file; not planned |
