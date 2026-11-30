# shipfast (2026-11-29): why parallel conversations delay each other, and the two builds that fix it

Tom (11-29 23:07): "When I have multiple conversations in this project running in parallel sometimes they conflict or cause 5-10 minutes delay in deployment. Can you tell me if there is a way to avoid such delays when this happens and /or make this scenario more efficient".

## Facts (measured 11-29 from the last 100 runs of publish.yml and the repo)

| Thing | Number |
|---|---|
| One publish, push to live | 3.3 to 4.3 min: checkout 56 to 73 s, bundle and upload 62 to 75 s, GitHub deploy 41 to 76 s |
| Site that is uploaded each time | 2.03 GB (GitHub's stated limit is 1 GB) |
| Biggest folders on the site | art-factory 1,254 MB (staging 964, benchmark 185, sandbox-justin-test 81), art without art/raw 435 MB, tools without sprite-bake/src about 15 MB, data 245 MB (voice 215) |
| Already left off the site | art/raw 2,240 MB, tools/sprite-bake/src 276 MB, claude 36 MB |
| Publishes run | one at a time, never cancelled (pubfast1). A push that lands during a publish waits for it, then needs its own |
| Example of the wait | 11-29 19:15 UTC: board-svcask pushed its work at 19:15:19 and its stamp at 19:15:51 as two pushes; the second was live at 19:22:12, 6 min 53 s after the first push |
| A push of only claude/ notes | starts a full publish that changes nothing on the site (claude/ is left off the site but is not in paths-ignore) |
| Files every build edits | docs/CHANGES.md (top), data/build-history.js, engine/main.js (stamp), index.html (cache tags). Two sessions that finish close together always conflict on these; the loser resolves by hand and reruns bump_tags (next.md "Rebase in a shallow clone" lists a dozen such cases) |

## Cause 1: the site is 2 GB, so a publish is 4 minutes, and two in a row is 8

art-factory came after pubfast1 and is 60 percent of the site. Who reads it from the site (grep 11-29, to be confirmed by the build): aot-stage-lab.html reads `art-factory/staging/<id>/battle_move_draft_<move>/...` and `art-factory/move-packets-slice.json`; art-factory.html reads characters.json, queue.json and refs through `rawUrl` (raw.githubusercontent.com, not the site); engine files only name the vfx library json in comments. The game itself reads none of it.

### shipfast1 (card c-shipfast1): take what no page reads off the site
1. List every path under art-factory/ that a page or script loads from the site: serve the full tree (`python3 tools/serve.py`), open the game and every admin page of admin.html with Playwright, log every request and every 404. Do the same for tools/ and docs/.
2. In .github/workflows/publish.yml add sparse lines that leave off art-factory/benchmark, art-factory/sandbox-*, and art-factory/staging unless step 1 shows a page that Tom still uses reads it. If only aot-stage-lab.html reads staging, change that page to read staging files from `https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/<path>` (public repo, fresh seconds after a push) with the site as fallback, then leave staging off. Test the pattern on a local copy as pubfast1's note shows (`git clone --no-checkout --depth 1 file://$PWD /tmp/trim; git sparse-checkout set --no-cone ...`).
3. Add `claude/**` to `paths-ignore` of publish.yml (never on the site).
4. Serve the trimmed copy and repeat step 1: the list of 404s must equal the full tree's list.
5. After the push, read the real run: `gh api 'repos/trivituso81/adventures-of-tom/actions/workflows/publish.yml/runs?per_page=3'` and the jobs of the newest. Write the new size and times here and in docs/WORKFLOW.md "How main reaches the phone". Target (an estimate, not measured): site under 1 GB, a publish about 2 min.
Do not touch art/raw rules, the concurrency block or the deploy job.

## Cause 2: every session resolves the same four conflicts by hand, and some push twice

### shipfast2 (card c-shipfast2): one command that ships a build
Build `tools/ship.py <tag>` (run from the repo root after the work is committed and docs/CHANGES.md has the build's heading):
1. Refuse if the tree is dirty, a rebase is in progress, or the heading `## <tag> ` is missing.
2. Loop, at most 6 tries (the pattern is `push_loop` in tools/guidegen/apply.py): `git fetch --depth=50 origin main`; rebase the session's own commits onto origin/main (`git rebase --onto origin/main <base>`, base = merge-base found before the fetch, or `--base <sha>`).
3. On a conflict resolve only the known files, by the rules already in claude/next.md: docs/CHANGES.md keep both, the session's entry on top (markers at line starts only); data/build-history.js, engine/main.js stamp line, index.html cache tags, data/voice-index.json, data/board.json: take upstream. A stale stamp commit of the session is dropped. Any other conflicted file: abort the rebase, print the file names, exit 2 (the session resolves those itself and runs ship again). Never `git add` a file that still has a line-start marker.
4. After a clean rebase: `python3 tools/art-library/bump_tags.py <tag> --base origin/main`, `python3 tools/board_check.py --push <tag>`, one stamp commit, then ONE `git -c push.negotiate=true push origin HEAD:main`. A refused push (main moved) drops the stamp commit and goes back to step 2.
5. Print the pushed commit and the publish run's id.
It runs no game tests: the session runs those before calling it. If the rebase brought in upstream changes to a file the session also changed, print those file names so the session can decide to retest.
Test `tools/ship_test.py` with local bare remotes (no network): clean push; main moved with a CHANGES and stamp conflict (both entries kept, mine on top, one stamp, tag check passes); main moves again between rebase and push (second try wins); a conflict in an unknown file exits 2 with the tree left clean; markers never reach a commit.
Then rewrite "Push procedure" and the rebase bullets of claude/next.md (repo and Project copies, same text) and CLAUDE.md "Build label" to: "write the CHANGES heading, commit, run `python3 tools/ship.py <tag>`; never push work and stamp as two pushes". Keep the old hand steps under "If ship.py stops".

## Built: shipfast1 (2026-11-30, commit c7284ee)

| Thing | Before | After |
|---|---|---|
| Site uploaded each publish | 2.1 GB | 828 MB (under GitHub's 1 GB) |
| Left off the site, added | none | art-factory/staging (964 MB), art-factory/benchmark (185 MB), art-factory/sandbox-* (87 MB) |
| Push of only claude/ notes | full publish | no publish (`claude/**` in paths-ignore) |
| Real run 46476384013 | checkout 61 s, upload 61 s (run 46475970324) | checkout 43 s, upload 24 s, deploy 23 s: 1 min 50 s of work |
| Push to live | 3 to 4 min alone | 7 min 31 s this time, because it queued behind run 46475970324 (2.1 GB, its deploy step took 5 min 30 s) |

- Step 1 result: the game and the 28 admin pages load from art-factory only `move-packets-slice.json` and the stage lab's `staging/<id>/battle_move_draft_<move>/preview.webm` or `safari_hvc1.mp4`; from tools only `art-library/wangen-jobs.json` (board.html, GitHub first); from docs nothing. tools/ and docs/ stay on the site (about 15 MB and 53 MB, nothing gained).
- `aot-stage-lab.html` loads a clip from raw.githubusercontent.com (main) first, the site second. Not tested against the live raw host (the sandbox cannot reach it); a clip that fails there shows "Placeholder Actor (no clip yet)" as before.
- Step 4 result: sparse copies of the old and new lists (2.1 GB, 828 MB) gave the same 459 failed requests in a Playwright run of index.html and every admin page (all `art/raw` thumbnails, off the site before this build). A run made at heavy load once showed a different art.html count; repeated alone it was 394 and 394.
- The target (about 2 min a publish) is met for the work itself. Two pushes close together still wait for each other; shipfast2 removes the double push and the hand conflict fixing.

## Built: shipfast2 (2026-11-30)

`tools/ship.py` and `tools/ship_test.py` as described above, with these choices: the session's commits are put on the newest main with cherry-pick onto a detached head (the same result as `rebase --onto`, and a stale stamp commit can be left out); `--dry-run`, `--base`, `--remote`, `--branch`, `--tries`, `--no-run` exist, and `--bump` and `--check` name the two commands (the test passes stubs); a conflict in index.html or engine/main.js is taken from upstream only when the sides differ in nothing but the stamp or the ?v= tags, otherwise exit 2; data/board.json is taken from upstream and ship says to re-apply your card change; the test seam `SHIP_TEST_BEFORE_PUSH` runs a command once before the first push. The Project copy of claude/next.md needs the same text as the repo copy.

## What was not done
Nothing in publish.yml or the push steps was changed by this session (planning only, on Fable; the builds are Sonnet 5.5 medium by handoff-rules row B: steps written here, tests catch mistakes).
