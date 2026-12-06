# AoT Script Studio (hosted at /script-studio/)

React + Tailwind + lucide-react, built with Vite into `script-studio/` (committed; the site has no build step).

- Rebuild after changing the app: `cd tools/script-studio && npm install && npm run build`, then commit `script-studio/`. (The `build-script-studio` Action also rebuilds on a push to `tools/script-studio/`.)
- The seven reference docs live in `script-studio/reference-vault/` and are fetched at runtime, so editing a `.md` there needs no rebuild. `python3 tools/script-studio/sync_vault.py` refreshes them from `claude/`, `docs/` and `data/script-index.json`. `world-state-facts.md` is a straight copy of `claude/world-state-facts.md` (edit it there).
- The Gemini key is typed into API Settings and kept in the browser only; it is never in the repo or the build.

## The 5-stage gated pipeline (studiopipe1, Tom 2026-12-05)

A chapter is written top down in five stages. Each stage has its own screen; the stepper under the top bar switches the whole workspace to it.

| Stage | Screen | What it holds | The model sees ONLY | Model, temp |
|---|---|---|---|---|
| 1 Story Break | Beat Card Board | 14 to 18 numbered beat cards, one story moment each. No locations, no dialogue. The collapsible strip `Prior Chapter Ending State` and the `Chapter Arc Goal` are its inputs. | Prior Chapter Ending State, Chapter Arc Goal, Hard World-State Facts | Planner, 0.5 |
| 2 Step Outline | Scene & State Ledger | One row per beat: Scene, Map Room, Who & Why, Single Beat, Join, Line Budget, Wayfinding. Click a row for the State Drawer. | The locked beat cards, the playable map list, Hard World-State Facts | Planner, 0.3 |
| 3 Functional Pass | Pacing Reader | One plain sentence per scene: what the conversation accomplishes. | The locked ledger | Planner, 0.2 |
| 4 Script Draft | Focused Scene Room | Spoken dialogue, one scene on screen at a time. | One scene's micro-context (below) | Writer, 0.75 |
| 5 Polish & QA | 5A, 5B, 5C sub-tabs | 5A Mechanical Check (code only). 5B Logic & Continuity Audit. 5C Comedy & Warmth Punch-Up (optional). | 5B: the scene's ledger row, its lines, Hard World-State Facts. 5C: the lines and the comedy-bible profiles of the speakers present. | 5B Planner 0.2, 5C Writer 0.8 |

Planner is the "Planner and Audit Model" of API Settings (default Gemini 4 Carbon); Writer is the "Writer Model" (default Gemini 4 Neon).

### Rules the code enforces

- **One Beat Card = one Scene Row = one Playable Map Room.** A scene points at its beat (`scene.beatId`); the scenes always follow the beat order. Approval of Stage 2 is refused while a beat has no row, a row has no beat, a Map Room is not an id of the playable map list, a row has two joins, or more than one row is the Chapter Turning Point.
- **Gating.** A stage cannot call the model until every stage above it is approved, locked and in step (`generateGate`). Stages 1 to 3 are approved as a whole (`Approve & Lock ...`); Stage 4 is approved scene by scene (`Lock Scene`); Stage 5 works on locked scenes only. An approved stage is read-only until `Unlock to Edit`.
- **Non-destructive unlock, Out of Sync.** Unlocking and editing never deletes a drafted line. Out of Sync is worked out, never stored: each stage stamps a signature of the upstream input it was made from (`ledgerSig`, `summarySig`, `draftSig`, `audit.sig`); when the input changes, only that scene shows Out of Sync downstream. Clear it by regenerating that one item, or by reviewing it and pressing "mark up to date". With rows or summaries already written, `Generate Outline` and `Generate Summaries` rewrite only the ones that are missing or Out of Sync. Deleting a beat whose scene has lines keeps the scene as an orphan row until the user restores the beat or deletes the row.
- **State chaining.** Row N's State Carried Out is Row N+1's State Carried In, computed every time (`chainStates`): location is the row's own Map Room, the party is the party in plus the row's Join minus who leaves, the known facts are the facts in plus the row's new facts. Row 1 carries in the Prior Chapter Ending State, which follows the previous chapter's final locked scene until the user types their own. Wayfinding is corrected in code when the next row sits on another map.
- **Zero silent skips.** `canon-and-characters.md`, `comedy-bible.md` and Hard World-State Facts (`world-state-facts.md`) are mandatory. Every runner calls `requireMandatoryDocs` first: one that is missing, empty or switched off stops the run with an error that names it, before any model call. The same goes for an empty Chapter Arc Goal, an empty prior state (chapters after the first), a missing playable map list, a row or summary that is missing or out of date.
- **Stage 4 micro-context** (`buildScenePayload`, target under 5,000 tokens; `Inspect Payload` shows the exact text and count). It holds only: the scene's locked ledger row and functional summary; the last 2 spoken lines of the scene before it; the comedy-bible section and the canon rows of the speakers in the scene, plus the pair rows when both people are present; the global comedy dials (four dial lines from API Settings plus The Brief and The Voice Sheet); the Hard World-State Facts note. Speaker profiles are trimmed to fit. The Vault (about 86,000 tokens) is never sent. The `Custom Animation Note` of a scene is typed by hand and never sent or written by the model.
- **Writer rules.** Spoken dialogue only, the scene's Line Budget, one thought per line, no speaker twice in a row, the wayfinding cue when the row moves maps. Lines the model writes that are not spoken dialogue are dropped and counted in the toast.
- **Line Budgets.** 2 to 4 (default), 5 to 6 (major or boss beat), 7 to 8 only on the row with the `Chapter Turning Point` toggle, and the toggle can be on for one row per chapter.
- **5A Mechanical Check** (`mechanicalCheck`, `lintScene`, `lintLine`; zero AI): 115 characters or fewer (there is no minimum); zero em dashes; zero narrator lines and zero action or cutscene boxes (Nara's sounds included); no two lines in a row from the same speaker; TNB no `!` and no ALL-CAPS words; Nara never speaks; over the scene's Line Budget or over 8 lines; a second scene with 7 to 8 lines in the chapter. Also kept from before: contractions (a clause-final "it is" passes), banned and deprecated words, "Tata", "Rosie", mood tags. Lines are fixed inline until the list reads All Clear.
- **5B** audits five failure modes only: Physical, Repeat, NonSequitur, Join, Wayfinding. `Fix Flagged Issues` rewrites unlocked lines only (the model returns patches by line number; a locked line is never changed, in code).
- **5C** never overwrites: the punched-up version waits beside the draft for `Accept Punch-Up` or `Keep Original`. A punch-up that changes the line count, a speaker or breaks a 5A rule is refused in code.

### Kept utilities (top bar, right)

- **Reference Library (Vault)**: the storage library. Upload, edit, revert, Sync Hosted Defaults. An untouched hosted copy follows the hosted file at startup; an edited or uploaded doc is never overwritten. The playable map list is the `Playable maps` table that `sync_vault.py` adds to `workshop-and-map-spec.md`.
- **Read Mode**: screenplay view, Current Scene or Full Chapter, a QA pill per scene (mechanical errors and audit findings); click a line to edit it in Stage 4.
- **Import / Export**: project JSON in and out (the API key is left out), script exports as Workshop paste-back, Markdown, TSV or JSON, and Paste a Script or Workshop Packet.
- **Audits**: the Chapter Coherence Audit and the Cross-Chapter Tie-In Audit (whole-chapter story checks, unchanged).
- **API Settings**: key, the two model selectors, the global comedy dials, banned words (click a word to switch it off for the open chapter).

### Older project files

A project saved by an older Script Studio (scenes with `mandatoryBeats`, `blueprintCheck`, `qa`, no `pipeline`) loads as it is (`hydrateState`, `ensurePipeline`): every scene and line is kept, each old scene becomes one beat card and one scene row, nothing is auto-approved, and the old dialogue starts in step so a later upstream edit shows it Out of Sync.

## Where the code is

| File | What |
|---|---|
| `src/App.jsx` | The shell: saved state, top bar, stepper, and the kept utilities |
| `src/components/StoryBreak.jsx`, `StepOutline.jsx`, `FunctionalPass.jsx`, `ScriptDraft.jsx`, `PolishQA.jsx` | One screen per stage |
| `src/lib/pipeline.js` | The data model, gating, signatures and Out of Sync, state chaining, approval checks (pure functions) |
| `src/lib/prompts.js` | Every prompt and the Stage 4 payload builder |
| `src/lib/runners.js` | The model calls; each checks the gate and the mandatory sources first |
| `src/lib/vault.js` | Hosted docs, mandatory sources, the speaker and map extracts |
| `src/lib/lint.js` | The linter and the 5A Mechanical Check |
| `src/lib/storage.js`, `formats.js`, `gemini.js`, `audits.js`, `constants.js`, `util.js` | Saved state and upgrade, parsers and exports, the API layer, chapter audit schemas |

## Tests (Gemini is mocked; the browser tests need playwright and chromium)

| Command | Checks |
|---|---|
| `node tools/script-studio/pipeline_test.mjs` | Pure rules: gating, non-destructive Out of Sync, state chaining, the hard stop for each of the 3 mandatory docs at every stage, Stage 4 payload isolation on the real vault, every 5A rule (no minimum length, max 1 turning point per chapter), old project files |
| `python3 -I tools/script-studio/pipeline_e2e_test.py` | The page: shell and pills, gating, the named error and zero requests when a mandatory doc is missing, all five stages, the payload drawer, 5A to 5C, Out of Sync end to end |
| `python3 -I tools/script-studio/io_test.py` | An old project file imports with every line; Workshop, Markdown, TSV and JSON exports; paste a packet; API Settings |
| `python3 -I tools/script-studio/read_test.py` | Read Mode and manual line editing on an old save |
| `python3 -I tools/script-studio/audit_test.py` | Chapter Audits and the model selectors on an old save |
| `python3 -I tools/script-studio/e2e_test.py` | The Reference Library |

All six run in the night shift (`tools/night/tests.json`).
