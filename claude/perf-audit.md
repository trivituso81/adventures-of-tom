# Performance audit: saves, approvals, deploy, release tests (perfaudit1, 2026-12-04)

Card c-perfaudit. Audit only: no game, tool or workflow file was changed. Measured 2026-12-04 17:00 to 18:30 Los Angeles time (2026-12-05 01:00 to 02:30 UTC) from the last 100 runs of each workflow (`gh api`), the repo clone, and one full `tools/smoke.py` run. To measure again the same way: `python3 -I claude/perf-audit-measure.py` (section 8).

## 1. The answer

The GitHub API calls themselves are not what is slow. A board read is 0.34 s and a blob read 0.40 s (measured). What is slow is the GitHub Action that runs after every save, and four of those Actions waste most of their time or fail quietly.

| Where the time goes | Measured | Cause | Card |
|---|---|---|---|
| art-bake (picture approved to baked) | 303 s median, 171 s of it in checkout | `fetch-depth: 0` on a 12.2 GB repo, plus a fixed 26 s sleep | c-perf-artbake1 |
| board-sync (card tap to card moved) | 60 s median, 39 s of it in checkout; 17 of 47 finished runs failed | checkout pulls 570 MB for a 2 s script; one bad card stops every move | c-perf-triggers1, c-perf-boardcheck1 |
| night-tests | none of the 12 scheduled nights has produced a result; about 950 runner minutes a night | group g1 always hits its 240 minute cap; the report step fails every scheduled night | c-perf-nightfix1, c-perf-nighttriage1 |
| publish (deploy) | 137 s median, 263 s p90, 444 s max | 851 MB site uploaded whole on every deploy; checkout 48 s, upload 28 s, deploy 28 s | no card, see 3.4 |
| smoke.py (local release test) | 172 s total (not 10 minutes) | 13 checks run one after another, `b3-sim.js check` alone is 74 s | c-perf-smoke1 |

Three things the early numbers in the card got wrong (details in section 6): smoke is 172 s, deploy is not "publish plus Pages" (the Pages step is inside the 137 s), and `data/board.json` is 2.9 KB under the 1 MiB limit right now, not over it.

## 2. Ranked fixes

Rank is saving per hour of work. Items marked G are gates: other fixes cannot be proved until they land, so they go first. "Saved per week" scales the observed windows to 168 h; runner time is free (the repo is public) and counts only as queue and wait.

| Rank | Card | Fix | Now | Expected (estimate) | Saved per week | Work | Model, effort |
|---|---|---|---|---|---|---|---|
| 1 G | c-perf-boardcheck1 | board_check blocks only what a run changed; the night report stops running the whole-board check | 17 of 47 board-sync runs fail; night report 12 of 12 fail | 0 failures from an unrelated card | removes stalls of unknown length | 3 h | Sonnet 5.5, high |
| 2 | c-perf-triggers1 | Skip art-gen push runs at job level, trim board-sync checkout, keep voice-index off art record commits | 100 runs in 21 h, 60 s each | about half the runs, about 28 s each | up to about 13 runner hours; card moves 30 to 60 s faster | 2 h | Sonnet 5.5, medium |
| 3 | c-perf-artbake1 | art-bake partial checkout, poll for the record instead of sleeping | 303 s | about 135 s | 2.1 h of approval wait (45 runs) | 2 h | Sonnet 5.5, medium |
| 4 G | c-perf-nightfix1 | g1 finishes under the cap, `cv2` installed, report written | 0 results in 12 scheduled nights | one result a night, fix cards created | turns 950 runner minutes a night into a signal | 2 h | Sonnet 5.5, medium |
| 5 | c-perf-smoke1 | Run smoke's checks beside its browser pass, profile `b3-sim.js` and `tag_check` | 172 s | about 95 s | 77 s per full-test push | 1.5 h | Sonnet 5.5, medium |
| 6 | c-perf-boardsize1 | Done cards keep a stub, `sessions` trimmed, board page asks with If-None-Match | 0.92 to 1.10 MB (swings with the daily archive), 1.42 MB per read, polled every 60 s | about 0.45 MB, 304 replies when unchanged | about 85 MB an hour per open page; no 1 MiB cliff | 3 h | Sonnet 5.5, high |
| 7 | c-perf-artbake2 | art-bake survives overlapping pushes and cancelled runs | 3 of 23 finished runs failed on a rebase conflict | none lost | reliability | 4 h | Sonnet 5.5, high |
| 8 | c-perf-nighttriage1 | Sort the failing night rows into stale tests and real regressions | at least 25 fail (25 of 39 logged rows in g1 and g5; the other four groups were not read) | each row passes or is a card | reliability | 4 h | Sonnet 5.5, high |
| 9 | c-perf-testselect1 | Map changed files to the tests that can break, sessions run only those | not measured (see 6) | tens of minutes per release (estimate) | largest, least certain | 10 h | Sonnet 5.5, high |
| 10 | c-perf-artraw1 | Carry out Tom's answer on stored-only pictures in art/raw | art/raw 2.59 GB | by answer | by answer | by answer | Sonnet 5.5, high |

Not carded, with the reason:

| Finding | Why no card |
|---|---|
| `data/art-prompts.json` is 3.4 MB and every approval reads and rewrites it (4.7 MB each way) | Saves about 4 s per approval for 12 or more hours of work across art.html, art_bake.py, artgen.py, artqa. Lowest saving per hour. Revisit if approvals get slower. |
| publish `check` job (a separate runner to read one setting, about 10 s of 137 s) | 7 percent for one edit. Bundle it into the next session that edits `publish.yml`. |
| 665 blocking script tags, 57.8 MB, 37.5 MB of it base64 voice; site is 851 MB of GitHub Pages' 1 GB limit | Held by the "Load time" standing rule in CLAUDE.md: post-build only, Tom must ask for it by name. Reported once in section 5. |

## 3. The five paths

### 3.1 Admin saves through the GitHub API

Trace (board page, `save0` in `board.html`): read `contents/data/board.json`, and when `content` is empty read `git/blobs/<sha>`; change the card; `JSON.stringify(next, null, 1)`, base64, PUT the whole file back; on a 409 repeat from the read, up to 3 times. The page also re-reads the board every 60 s while open (`setInterval(reload, 60000)`, `visibilitychange`), each read plus `loadArt` and `checkSync`.

| Step | Measured | Note |
|---|---|---|
| contents read of board.json (1.05 MB) | 0.34 s median, 1.42 MB reply (n=5, from a data center, not a phone) | content comes back inline today |
| blob read of the same file | 0.40 s, 1.44 MB | needed only when `content` is empty |
| contents read of board-archive.json (441 KB) | 0.26 s, 0.6 MB | |
| contents read of art-prompts.json (3.4 MB) | 0.29 s, 925 B reply: `content` is empty | blob read follows |
| blob read of art-prompts.json | 0.62 s, 4.7 MB (base64) | |
| Art approval: the page's PNG commit to its record commit | 4.0 s median, p90 5.0 s, max 5 s (n=33 approvals, from commit times) | this is read 4.7 MB, change, write 4.7 MB, on Tom's own device and network |
| PUT of the board (1.4 MB up) | not measured: no writes during the audit | the 4 s record write above is the nearest real number |

Cause of the weight: Done cards are 178 of 316 cards and 647 KB of the 895 KB the cards take (prompt 387 KB, history 230 KB are the biggest fields). At clone time the file was 1,131,007 bytes (1,025,792 if written compactly); main held 1,045,685 bytes a little later, 2,891 under 1 MiB (1,048,576). Above that GitHub returns an empty `content` (the 2026-11-20 outage, bigboard1) and the page needs a second round trip. A second bulk is the `sessions` list: 144 KB, 14 percent of the file (measured at the end of the audit).

The size swings with the archive, not only with growth. `tools/board_archive.py` moves a Done card off the board when it is more than 2 days old (`DAYS = 2`; CLAUDE.md and its bigboard1 note say 7 days, which is stale) and no open card names it; it counts days in UTC. Measured on a copy at 01:29 UTC on 2026-12-05: with this audit's 11 new cards `data/board.json` is 1,097,477 bytes (over the line); the archive tool would move 40 cards and leave 920,850 bytes. I did not establish why those 40 had not moved yet (the UTC date had just changed; the 17 failed board-sync runs also throw away the archive step with their commit). The page already reads a file over 1 MiB through the blob API (`tools/board_big_test.py` passes), so crossing the line costs one more request, not a failure.

Fix: card c-perf-boardsize1 (stub a card's bulky fields when it goes Done; send `If-None-Match` so an unchanged board costs a 304 and no download). Expected (estimate): 0.92 MB just after an archive pass, up to about 1.1 MB before one, to about 0.45 MB (open cards 259 KB, about 148 Done stubs 52 KB, `sessions` 144 KB), or about 0.3 MB if `sessions` is trimmed too; polling traffic of about 85 MB an hour per open page to near zero.
Risk: readers of a Done card's `prompt`, `history`, `steps` (board.html Copy prompt, `build_history.py`, board_sync R3, `board_archive.py`). Cache tags: none. Saves: none (game saves are untouched).
Proof: `python3 tools/board_big_test.py`, `board_archive_test.py`, `board_test.py /tmp/board`, `board_sync_test.py`; size of `data/board.json` under 600,000 bytes; every archived or stubbed tag still resolves in `board_check.py --push`.

Not fixed here: the art record (3.4 MB) is the larger payload. Sharding it saves about 4 s per approval and also removes most 409 retries between two approvals tapped seconds apart, but it touches art.html, art_bake.py, artgen.py, artqa and their tests (12 or more hours). Revisit when a slower approval is reported.

### 3.2 Art save and approve (art.html, art-bake, publish)

Trace: Tom approves in the Art Library. The page commits the PNG to `art/raw/<tab>/<id>-v<n>.png` (push 1), 4 s later commits the record in `data/art-prompts.json` (push 2). Push 1 starts art-bake (`paths: art/raw/**`), board-sync and publish. art-bake checks out, sleeps, bakes, runs the tag check, commits `[skip ci]`, and publish starts after it through `workflow_run`.

| art-bake step (median of 8 successful runs) | Seconds |
|---|---|
| wait for a runner and set up | 3 |
| checkout (`fetch-depth: 0`, max 344) | 171 |
| install bake tools (pip) | 9 |
| wait for the approval record (`sleep 25`) | 26 |
| bake approved pictures and bump tags | 38 |
| tag check | 16 |
| commit and push | 2 |
| Total (run median 303 s, p90 528 s) | 303 |

Then publish (137 s median). Adding the two medians, the best case from push to live is about 440 s (7.3 minutes). Only two complete bake to live chains could be matched in the 100 run window: 360 s and 1,294 s (in the second, no publish started for 461 s after the bake finished, then the publish took 390 s; I did not establish why). Both chains began with a session push that touched art/raw, not a Library approval; the approvals could not be matched because most of their runs were cancelled or their publish was replaced by a newer one.

Causes, in order of size:
1. `actions/checkout` with `fetch-depth: 0` downloads the full history of a repo GitHub reports as 12.2 GB (12,806,879 KB). publish gets the 851 MB site with a depth 1 sparse checkout in 48 s; art-bake needs the bake tools, `data/`, `art/` outputs and only the changed `art/raw` files.
2. `sleep 25` waits for the record commit. Measured gap between the two commits: median 4.0 s, max 5 s (n=33). A poll for the record with a 25 s ceiling gives the same safety in about 6 s.
3. The long window makes overlap likely: 3 of the 23 non-cancelled runs failed at "Commit and push" with `CONFLICT (content): Merge conflict in index.html` (cache tags), retried identically three times (run 46930152923, 2026-12-02 16:57, 5 minutes after it started). A bake that fails this way is lost until someone re-runs it by hand. `ship.py` already resolves these files (take upstream for `index.html`, `engine/main.js`, `data/build-history.js`, then bump again); art-bake does not.
4. 77 of the last 100 runs were cancelled: GitHub keeps one waiting run per concurrency group, so a burst of approvals leaves one run. `art_bake.py` chooses its files with `git diff --name-only <push's before> HEAD`; only clips and stage pictures have a catch-up pass (`stale_clips`, `stale_stage`). Whether a plain `bake` picture whose run was cancelled is lost was NOT proved: 58 of 118 approved bake entries have no source file in `tools/sprite-bake/src/`, but sources are deleted after baking by the purge rule, so that is not evidence. The fix card starts with a test that proves it either way.

Fixes: c-perf-artbake1 (partial or shallow checkout of what the bake reads, poll instead of sleep; expected 303 s to about 135 s, estimate, the 48 s publish checkout of a larger tree is the reference) and then c-perf-artbake2 (conflict resolution like ship.py, and a bake range that covers cancelled runs).
Risk: cache tags (`tools/tag_check.py` and `bump_tags.py` read git history: they need `HEAD` and the base commit, not the full history), a bake that reads a file the partial checkout left out. Saves: none.
Proof: `python3 tools/art-library/bake_test.py`, `python3 tools/tag_check.py` in the run, one real approval with the checkout step under 40 s and the baked files byte for byte equal to a full checkout bake, and a temp-repo test of two overlapping bake commits conflicting on `index.html` (patterned on `tools/ship_test.py`).

Also on this path: voice-index runs on every push that touches `data/**` except a few files. The art record commit (`data/art-prompts.json`) matches, so each approval also starts a 126 s voice-index run (checkout 78 s, Playwright install 20 s, rebuild 6 s) that cannot change anything. It is cancel-in-progress, so it costs queue, not Tom's wait. It is in c-perf-triggers1.

### 3.3 Board and approval flows (board-sync)

Trace: Tom's tap writes `data/board.json` through the contents API (push). That push, every art-gen run (skipped on a push that is not a `board: generate` tap), and the start and end of clip-gen, art-gen, voice-gen, clip-gate, art-bake, wan-gen each start board-sync. It checks out, runs `board_sync.py`, then `board_check.py`, then commits only if a card moved.

| Measure (last 100 runs, 21.3 h) | Value |
|---|---|
| runs by event | push 26, workflow_run 71, schedule 3 |
| result | success 30, failure 17, cancelled 52 |
| success median / p90 | 60 s / 121 s |
| checkout (`fetch-depth: 100`, sparse cone `data docs tools .github`) | 39 s median of the 60 |
| failed runs sampled | 12 of 12 fail at "Check the board file", in under 1 s |

Causes:
1. Every art-gen run triggers board-sync twice (`requested`, `completed`) even when it skipped. 26 pushes in the window gives about 52 of the 71 workflow_run starts (estimate). The guard that ignores them is on one step, so checkout, numpy and the whole sync still run.
2. The cone sparse checkout includes `data/voice` (215 MB), `tools/sprite-bake/src` (299 MB) and `docs` (53 MB), none of which a card rule reads. 39 s of checkout for a script that runs in 2 s.
3. `board_check.py` validates the whole board and aborts the commit. Example, run 47452755598: `board FAIL: c-note-combos-calls: missing next`. One card written by a session or Tom's phone stops every later move until it is repaired, and the same check refuses the night report (section 3.5). `board_check.py` passes today (316 cards, 0.1 s), so the cards that failed it have since been repaired. I read the failure text of the latest failed run only; the other 11 sampled runs failed at the same step in under 1 s.

Fixes: c-perf-triggers1 (job level `if` for the art-gen push case, non-cone sparse checkout without the three big folders, voice-index path filter; expected about half the runs and about 28 s each, estimate) and c-perf-boardcheck1 (blocking only for what the run or push changed and for file validity; everything else a warning; the night report uses the new mode).
Risk: board rules that read a path the trimmed checkout lacks (fails loudly in `board_sync_test.py`), and weakening the checks that protect Tom's flows: they must stay strict in `board_check.py --push` for the card being shipped.
Proof: `python3 tools/board_sync_test.py`, `python3 tools/board_test.py /tmp/board`, `python3 tools/workflow_check_test.py`; new cases: a board with one malformed unrelated card still moves other cards; after a day, `claude/perf-audit-measure.py runs board-sync` shows fewer runs and a lower median.

### 3.4 Deploy (ship.py, publish.yml, service worker cache tags)

| publish step (median of 10 successful runs) | Seconds |
|---|---|
| `check` job: runner wait 2, one `gh api` read 1, job set up and finish (estimate) | about 4 |
| `build`: checkout (depth 1, sparse, 851 MB) | 48 |
| `build`: upload-pages-artifact (tar and upload the whole tree) | 28 |
| `deploy`: deploy-pages | 28 |
| Run median / p90 / max (31 successful of 100) | 137 / 263 / 444 |

100 runs in 56 h, but 72 of them were created in two hours (2026-12-02 16:00 to 17:59 UTC, an approval burst): 53 were cancelled, which is the design (one waiting run is kept, and it takes the newest main). The built-in Pages build (`pages-build-deployment`, median 218 s) last ran 2026-11-18; `publish.yml` has been the only deploy since.

ship.py side (nothing pushed during the audit): `git fetch --depth=1 origin main` 0.4 to 0.6 s (n=2), `tag_check.py` 13.6 s (it runs in smoke, ship and art-bake), `board_check.py` 0.1 s, `build_history.py check` under 0.1 s. Estimate for a whole ship: 20 to 40 s. Not a bottleneck.

Cause of the 137 s: Pages takes the whole site every time, and the site is 851 MB (the tree minus `art/raw`, `claude`, `tools/sprite-bake/src`: `art` without raw about 450 MB, `data` 248 MB of which `data/voice` 215 MB, `docs` 53 MB, `tools` 21 MB, the rest small). There is no partial deploy on Pages. The levers are fewer bytes (most of it is voice audio as base64 JS, held by the Load time rule, and art) and fewer deploys (already `paths-ignore` for the board and a few request files).

Fix: none carded. Dropping the `check` job saves under 10 s (at most 7 percent, an estimate); do it in the next session that edits `publish.yml`. Moving off Pages to a host with incremental deploys would change this path completely but is not justified by 137 s.
Risk if anyone does touch it: the service worker (`sw.js`, `SW_VER`) and `?v=` tags; `tools/sw_test.py`, `tools/tag_check.py` and `tools/buildlog_test.py` guard them.

The important deploy finding is headroom, not speed: 851 MB of a 1 GB limit (GitHub documents 1 GB for a published Pages site). About 150 MB left. Growth rate is not measurable from a depth 1 clone; the session that takes the Load time work should measure it first from `data/voice` and `art/` history.

### 3.5 Release test overhead (smoke.py, tag_check.py, night rows)

| smoke.py piece (2 vCPU container, idle, exit 0) | Seconds |
|---|---|
| whole run | 172 |
| the 13 checks after the browser pass, one after another | 92 |
| of which `b3-sim.js check` | 74.4 |
| of which `tag_check.py` | 13.6 |
| of which `board_sync_test.py`, `heights_test --fast` | 2.4, 1.3 |
| the other 8 checks | under 1 each |
| the browser pass (title, a dozen battle turns, landscape), by difference | about 80 |

So smoke is not the heavy part. The heavy part is what a session chooses to run beyond it: the manifest declares 839 minutes across 302 rows (g1 191, g2 105, g3 98, g4 105, g5 213, g6 127); `b3_test` alone is declared at 70 minutes, `ch12_b3_test` took 3,430 s and `ch15_b3_test` 2,787 s on 2026-12-04 (two tries each, both failed). I could not measure how long sessions spend on tests per release (no session logs in the repo); card c-perf-testselect1 starts by measuring that.

Night tests, last 13 runs (2026-11-21 to 2026-12-04):

| Finding | Evidence |
|---|---|
| g1 never finishes | cancelled at 240 min in 13 of 13 runs. After 22 of 57 rows (36 min) it reaches `b3_test`: declared 70 min, row limit 2 x minutes = 140 min per try, a failing row retries once, so up to 280 min against a 240 min job cap |
| The report step fails every scheduled night | 12 of 12 scheduled runs fail at "Write the night's result and the fix cards" (the first run, started by hand on 2026-11-21, wrote its report). Cause read in the latest run only: `RuntimeError: board_check refused the night cards: ... blocks unknown id c-startfix ... the prompt has a "<" blank`. No result has been written to branch `night` since, and no fix card for a newly failing test is created |
| 16 of 22 g1 rows fail | stale tests behind the parts flow (`KeyError: 'parts'` in `movebench_spec_test`, `AttributeError` in `movebench_apply_test`, "the page asks for the word settings.about_ ... has none"), plus `ModuleNotFoundError: No module named 'cv2'` (the night job installs `playwright pillow numpy scipy`; art-bake installs `opencv-python-headless`) |
| g5 | 17 rows logged in 190 min, 9 failed; `ch3_b3_test` and `ch5_b3_test` hit their limit twice (1,200 s each) |
| Runner time per night (latest run) | g2 107 + g4 97 + g6 130 + g3 138 + g1 240 + g5 240 = 952 min |
| Start times | cron is 11:23 UTC; observed starts 00:11, 09:12, 13:38, 19:27, 19:48 UTC (GitHub delays scheduled runs under load) |

The night suite is the safety net that any change-to-test selection depends on, and today it is blind. A test that "newly fails" cannot be detected when no night result has been written for 12 nights.

Fixes: c-perf-nightfix1 (after c-perf-boardcheck1: report uses the new check mode, `cv2` installed, g1 split or capped under 240 min, retry only for rows under 10 declared minutes), c-perf-nighttriage1 (the 25 failing rows into stale tests, real regressions, missing dependencies; each row passes, gets `known_fail` with a reason, or becomes a card), c-perf-smoke1, c-perf-testselect1 (after c-perf-nightfix1).
Risk: tests are the guard on game behaviour; a fix that silences a row loses it. Triage must keep a row's coverage or say what it gave up. Cache tags: none. Saves: none.
Proof: `python3 tools/night/night_test.py`, `tools/night/manifest_check.py`, a manual `night-tests` dispatch followed by a written result on branch `night`; smoke before and after prints the same lines and `FAILS: []`.

## 4. Architecture findings (ranked, report only)

| Rank | Finding | Evidence | Status |
|---|---|---|---|
| 1 | Deploy headroom: site 851 MB of 1 GB | tree minus art/raw, claude, sprite-bake/src, measured from the clone | held: only fix of size is the voice work below; mention to Tom once |
| 2 | Boot cost: `index.html` has 665 `<script src>` tags (the project notes say 306), 57.8 MB, no `defer` or `async` | counted from the file | held by "Load time" rule |
| 3 | 37.5 MB of the boot is voice audio as base64 JS in 11 files (`data/voice/tom.js` 7.9 MB, rose 4.7, grace 4.7, amy 4.2, boppy 4.1, tnb 4.0 ...); 215 MB under `data/voice` in all (`dialog-ch28.js` is 85 MB) | file sizes | held: mp3 files fetched on demand is the fix, needs Tom to name it |
| 4 | Repo size: GitHub reports 12.2 GB; a depth 1 clone is 3.5 GB; art/raw is 2.59 GB | `gh api repos/...`, `du` | see c-perf-artraw1 |
| 5 | 1,278 MB of art/raw (1,401 files, 1,020 entries) is approved but "stored only": no bake, clip or stage uses it. A further 1,084 MB is named by no entry version in `art-prompts.json` | `data/art-prompts.json` against `art/raw` | Tom decision card |
| 6 | 44 percent of the last 300 commits on main are board housekeeping (91 board-sync, 42 `board:`); 66 are Art Library (33 approvals, two commits each) | commit list | informs c-perf-boardsize1; no card |
| 7 | Service worker is sound: versioned files cache-first, untagged files revalidated; 460 of 665 scripts carry `?v=` | `sw.js`, `index.html` | no change |

## 5. For Tom (said once)

Two things need a person: the stored-only pictures in art/raw (card t-perf-artraw-decide), and the Load time work (voice audio as real files instead of base64, a loading bar), which the standing rule holds until Tom asks for it by name. It is the only real way to make the 851 MB site smaller and the title screen lighter. This report does not start it.

## 6. Corrections to the early numbers in the card

| Card said | Measured | Note |
|---|---|---|
| smoke.py takes about 10 minutes | 172 s once, idle 2 vCPU container, `IDS` default (tnb, nara) | CLAUDE.md records 10 minutes of smoke on 2026-11-28; I cannot say why it differs (machine or repo state). The night rows and chapter suites are the long tests |
| publish median 138 s plus Pages deploy | 137 s including the deploy-pages step (28 s) | the built-in Pages build stopped 2026-11-18; its 218 s median is old data |
| checkout is 46 s of publish | 48 s | agrees |
| repo is 3.7 GB with art/raw 2.6 GB | working tree 3.7 GB, `.git` of a depth 1 clone 3.5 GB, art/raw 2.59 GB; GitHub reports 12.2 GB in all | agrees, plus the full size |
| board.json is 1.12 MB, over the limit, page falls back to the blob API | 1,131,007 B at clone time, 1,045,685 B on main later (2,891 B under 1 MiB); contents read returns the file inline | it sits on the line and flips as cards come and go |
| board-sync failed 17 of its last 41 | 17 failed of 47 finished (52 more were cancelled) | same cause every time sampled |
| CLAUDE.md: Done cards older than 7 days move to the archive | the code moves them after 2 days (`DAYS = 2` in `tools/board_archive.py`), unless an open card names them | CLAUDE.md "bigboard1" is stale; not edited here. The audit's first draft repeated the 7 days and was corrected |
| art-bake median 310 s | 303 s | agrees |
| 306 script tags | 665 | CLAUDE.md "Load time" is out of date; not edited here |
| night-tests runs 303 rows | 302 rows (8 more skipped) | |

## 7. What I could not measure

| Item | Why |
|---|---|
| Phone upload and download times | the audit ran in a cloud container; the 4 s art record write is the one real measurement from Tom's device |
| Time of a PUT to the contents API | no writes to main during an audit |
| ship.py end to end | it pushes; its parts were timed |
| Pages settings | the proxy blocks `repos/.../pages`; the live deploys come from `publish.yml` and the built-in build last ran 2026-11-18 |
| Billing | the repo is public, so standard runner minutes are free; billing endpoints were not read |
| Whether a cancelled art-bake run loses a plain `bake` picture | the data cannot show it (sources are purged after baking); c-perf-artbake2 starts with a proving test |
| Time sessions spend on tests per release | no session logs in the repo |
| Why `python3 tools/board_test.py /tmp/board` fails | it times out at line 240 waiting for the Copy prompt button (`#bcopy`) after clicking the first ready Claude card of the board it loads (`first`, line 196). It fails the same way on the unmodified main board and with this audit's cards, so the audit did not cause it; the cause (a card the page offers START for instead of Copy, or the sandbox) was not established. c-perf-boardcheck1 starts with it |

## 8. How to measure again

`python3 -I claude/perf-audit-measure.py runs <workflow file or id> [n]` prints counts by result, median, p90 and max for the last n runs. `python3 -I claude/perf-audit-measure.py steps <workflow file> [n] [conclusion]` prints the median seconds of every step of the last n runs with that result. Both need `gh` and read only. Each fix card asks its session to run them before and after and put both lines in docs/CHANGES.md.
