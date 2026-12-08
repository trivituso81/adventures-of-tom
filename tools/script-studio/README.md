# AoT Script Studio (hosted at /script-studio/)

React + Tailwind + lucide-react, built with Vite into `script-studio/` (committed; the site has no build step).

- Rebuild after changing the app: `cd tools/script-studio && npm install && npm run build`, then commit `script-studio/`. (The `build-script-studio` Action also rebuilds on a push to `tools/script-studio/`.)
- The seven reference docs live in `script-studio/reference-vault/` and are fetched at runtime, so editing a `.md` there needs no rebuild. `python3 tools/script-studio/sync_vault.py` refreshes them from `claude/`, `docs/` and `data/script-index.json`. `world-state-facts.md` is a straight copy of `claude/world-state-facts.md` (edit it there).
- The keys (Gemini, and the optional Anthropic and OpenAI keys) are typed into API Settings and kept in the browser only; they are never in the repo, the build or a project export.

## The 5-stage gated pipeline (studiopipe1, Tom 2026-12-05)

A chapter is written top down in five stages. Each stage has its own screen; the stepper under the top bar switches the whole workspace to it.

| Stage | Screen | What it holds | The model sees ONLY | Model, temp |
|---|---|---|---|---|
| 1 Story Break | Beat Card Board | 14 to 18 numbered index cards, one story moment each: a bold header of 3 to 6 words, 1 or 2 terse bullets, a Party Join picker, a Split button. No paragraphs, no locations, no dialogue. The collapsible strip `Prior Chapter Ending State` and the `Chapter Arc Goal` are its inputs. | Prior Chapter Ending State, Chapter Arc Goal, Hard World-State Facts | Planner, 0.5 |
| 2 Step Outline | Scene & State Ledger | One Scene Card per beat, stacked top to bottom: a header bar (Scene ID, bold title, status pill; pills for Map Room, cast, Line Budget and, when someone joins, Party Join), the beat's bullets across the full width, and a Wayfinding footer when the player moves maps. Click a card for the State Drawer. | The locked beat cards, the playable map list, Hard World-State Facts | Planner, 0.3 |
| 3 Functional Pass | Pacing Reader | One plain sentence per scene: what the conversation accomplishes. | The locked ledger | Planner, 0.2 |
| 4 Script Draft | Focused Scene Room | Spoken dialogue, one scene on screen at a time. | One scene's micro-context (below) | Writer, 0.75 |
| 5 Polish & QA | 5A, 5B, 5C sub-tabs | 5A Mechanical Check (code only). 5B Logic & Continuity Audit. 5C Comedy & Warmth Punch-Up (optional). | 5B: the scene's ledger row, its lines, Hard World-State Facts. 5C: the lines and the comedy-bible profiles of the speakers present. | 5B Planner 0.2, 5C Writer 0.8 |

Planner is the "Planner and Audit Model" of API Settings (default Gemini 4 Carbon); Writer is the "Writer Model" (default Gemini 4 Neon). Each can be any Gemini, Claude or GPT model, chosen separately (see Model providers).

### Rules the code enforces

- **One Beat Card = one Scene Row = one Playable Map Room.** A scene points at its beat (`scene.beatId`); the scenes always follow the beat order. Approval of Stage 2 is refused while a beat has no row, a row has no beat, a Map Room is not an id of the playable map list, a card has two or more joins that are not allowed (below), or a second row is the Chapter Turning Point and is not allowed (below).
- **Gating.** A stage cannot call the model until every stage above it is approved, locked and in step (`generateGate`). Stages 1 to 3 are approved as a whole (`Approve & Lock ...`); Stage 4 is approved scene by scene (`Lock Scene`); Stage 5 works on locked scenes only. An approved stage is read-only until `Unlock to Edit`.
- **Non-destructive unlock, Out of Sync.** Unlocking and editing never deletes a drafted line. Out of Sync is worked out, never stored: each stage stamps a signature of the upstream input it was made from (`ledgerSig`, `summarySig`, `draftSig`, `audit.sig`); when the input changes, only that scene shows Out of Sync downstream. Clear it by regenerating that one item, or by reviewing it and pressing "mark up to date". With rows or summaries already written, `Generate Outline` and `Generate Summaries` rewrite only the ones that are missing or Out of Sync. Deleting a beat whose scene has lines keeps the scene as an orphan row until the user restores the beat or deletes the row.
- **State chaining.** Row N's State Carried Out is Row N+1's State Carried In, computed every time (`chainStates`): location is the row's own Map Room, the party is the party in plus the row's Join minus who leaves, the known facts are the facts in plus the row's new facts. Row 1 carries in the Prior Chapter Ending State, which follows the previous chapter's final locked scene until the user types their own. Wayfinding is corrected in code when the next row sits on another map.
- **Zero silent skips.** `canon-and-characters.md`, `comedy-bible.md` and Hard World-State Facts (`world-state-facts.md`) are mandatory. Every runner calls `requireMandatoryDocs` first: one that is missing, empty or switched off stops the run with an error that names it, before any model call. The same goes for an empty Chapter Arc Goal, an empty prior state (chapters after the first), a missing playable map list, a row or summary that is missing or out of date.
- **Stage 4 micro-context** (`buildScenePayload`, target under 5,000 tokens; `Inspect Payload` shows the exact text and count). It holds only: the scene's locked ledger row and functional summary; the last 2 spoken lines of the scene before it; the comedy-bible section and the canon rows of the speakers in the scene, plus the pair rows when both people are present; the global comedy dials (four dial lines from API Settings plus The Brief and The Voice Sheet); the Hard World-State Facts note. Speaker profiles are trimmed to fit. The Vault (about 86,000 tokens) is never sent. The `Custom Animation Note` of a scene is typed by hand and never sent or written by the model.
- **Cloud copy (all stages).** The project (chapters and audits, no keys) is pulled on open and saved about 4 seconds after edits stop, as `script-studio/project.json` on the `studio` branch (`src/lib/cloudsync.js`). It never overwrites a cloud copy this browser has not seen: a clash shows a banner with Use the cloud copy or Keep this browser's copy. Needs a GitHub token on the device: paste it once in API Settings under GitHub Token (cloud copy), or click the Cloud chip when it says no GitHub token (sstoken1). It is kept under the same browser key as the Art Library's token (`aot-gh-token`), so either page can set it; saving it starts the sync without a reload, and Clear turns it off. Test: `python3 -I tools/script-studio/cloud_e2e_test.py`.
- **Chapter Ending Cutscene (ssboppy1).** Stage 1 has a note for what a chapter's silent, engine-played ending shows (a ride, a text left unread). Its lines flow into the next chapter's Prior Chapter Ending State as already-revealed facts, so no dialogue scene is needed for them.
- **Map Room picker (ssmapgroups1).** The row drawer's Map Room is a searchable tree (category, subcategory, room), folded by default. The groups are the table in `src/lib/mapgroups.js`; a new playable map with no entry there falls under its region as "Other rooms", so add it to the table when `sync_vault.py` gains a room.
- **Text boxes (sstextsel1).** Only the grip of a Story Break card drags it; the card itself is never `draggable`, because Firefox then stops mouse selection in its text boxes (cursor placement, double and triple click). Test: `pipeline_e2e_test.py` (also runs in Firefox when installed).
- **Edit | Read and Copy (Stages 1 to 5, Read Mode).** Read swaps a stage for a plain document; Copy buttons paste clean text (`src/lib/readtext.js` builds both the screen and the clipboard text; Stage 4 also has Copy Scene + Context).
- **Delivery routing and Delivery Lens (Stage 4).** Every Stage 4 payload routes each line's phrasing through the comps in the speaker's profile (sentiment-to-comp) under the Cadence-Not-Impersonation Rule (`src/lib/lens.js`). Each dialogue line has a Delivery Lens (Auto, ten archetypes or Custom, stored as `line.lens`) that Rewrite Unlocked Lines applies to open lines only; Inspect Payload lists them.
- **Rewrite Direction (Stage 4).** Up to 3 tone chips plus an optional note per scene steer Draft Scene and Rewrite Unlocked Lines through a first payload section, `DIRECTOR REWRITE DIRECTION`, that always starts with the Character-Filter Rule (each speaker expresses the tone in their own voice). Locks, line budgets and canon still win. Code: `src/lib/direction.js`.
- **Writer rules.** Spoken dialogue only, the scene's Line Budget, one thought per line, no speaker twice in a row, the wayfinding cue when the row moves maps. Lines the model writes that are not spoken dialogue are dropped and counted in the toast.
- **Line Budgets.** 1 to 2 (quick beat), 2 to 4 (default), 5 to 6 (major or boss beat), 7 to 8 only on a row with the `Chapter Turning Point` toggle. One row per chapter; a second one needs Allow Exception.
- **5A Mechanical Check** (`mechanicalCheck`, `lintScene`, `lintLine`; zero AI): 115 characters or fewer (there is no minimum); zero em dashes; zero narrator lines and zero action or cutscene boxes (Nara's sounds included); no two lines in a row from the same speaker; TNB no `!` and no ALL-CAPS words; Nara never speaks; over the scene's Line Budget or over 8 lines; a second scene with 7 to 8 lines in the chapter. Also kept from before: contractions (a clause-final "it is" passes), banned and deprecated words, "Tata", "Rosie", mood tags. Lines are fixed inline until the list reads All Clear.
- **5B** audits five failure modes only: Physical, Repeat, NonSequitur, Join, Wayfinding. `Fix Flagged Issues` rewrites unlocked lines only (the model returns patches by line number; a locked line and an approved action or narrator line are never changed, in code).
- **5C** never overwrites: the punched-up version waits beside the draft for `Accept Punch-Up` or `Keep Original`. A punch-up that changes the line count, a speaker or breaks a 5A rule is refused in code.

### Index cards, Party Join, Split (studiopipe2, Tom 2026-12-05)

- **A beat card is an index card**, never a paragraph: `{id, header, bullets[], joins[], exceptions{}}`. `Generate Beats` asks for a header of 3 to 6 words and 1 or 2 bullets of at most 20 words (`BEATS_SCHEMA`, the INDEX-CARD FORMAT rule of `buildBreakPrompt`). More than 2 bullets is an error that points at Split; a header over 6 words or a bullet over 20 words is a hint that does not block.
- **Party Join is a field, not a guess.** Each card has a multi-select Party Join picker (default None, names from `RECRUITABLE`). The old warning that counted character names in the card's prose is deleted: a card may name anyone. The card's joins are written to its Stage 2 row at once (`updateBeat`, `syncJoins`); the drawer shows Party Join read-only, and a join the model writes on a row is ignored. One join: no warning. Two or more: the overridable warning "Multiple party joins on one card".
- **A row's Single Beat is the card's own words** ("Header: bullets", `beatText`). The model no longer writes it; a hand edit in the drawer still wins for that row.
- **Split** (the scissors beside the move and delete icons): one click turns a card into two (`splitBeat`). Two bullets become one card each; one bullet is cut at a sentence end, then a semicolon, then and/then/but/so, then a comma, else the middle word (`cutText`). The first card keeps its id, header and scene; with several joins the first card keeps the first and the new card gets the rest.
- **Older saves**: a text-only card becomes a card with the linked scene's title as header and its text as the one bullet; the row's old `join` becomes `joins`; nothing downstream turns Out of Sync (`ensurePipeline`).

### Allow Exception (studiopipe2)

Two kinds of rule. **Engine and canon locks** are hard red errors and can never be allowed: over 115 characters, em dashes, Nara speaking, TNB `!` or ALL-CAPS, and the other 5A rules not listed below. **Creative guardrails** carry an `Allow Exception` button (`ExceptionNote`), and once allowed show an `Exception Approved` pill with `Undo` (`ExceptionPill`):

| Code (`EXCEPTIONS`) | Guardrail | Stored on | Where the button shows |
|---|---|---|---|
| `MULTI_JOIN` | two or more party joins on one card | the beat card | the card (Stage 1), the row's drawer (Stage 2) |
| `EXTRA_TURNING` | a second Chapter Turning Point (the later row in order) | the scene | the row's drawer (Stage 2), 5A |
| `LINE_BUDGET` | a scene over its Line Budget or over 8 lines | the scene | the scene header (Stage 4), 5A |
| `ACTION_LINE` | an action or narrator line written by hand (`+ Action line`) | the line | the line card (Stage 4), 5A |

- Until it is allowed, a guardrail blocks like before (approval of Stage 1 or 2, the 5A list). Once allowed it blocks nothing: `validateBreak`, `validateOutline` and `mechanicalCheck` skip it. Export was never blocked and is not now.
- The approval travels to the model: `exceptionNotes(chapter, scene)` writes each one as a plain sentence into the Stage 4 payload (section APPROVED EXCEPTIONS, and the LINE BUDGET rule itself is replaced) and into the 5B audit prompt ("NEVER report an approved exception as a problem"). In a rewrite or fix an approved action or narrator line is marked `[LOCKED: APPROVED EXCEPTION]` and code refuses any change to it (`isProtectedLine`).
- 5A lists every approved exception of the chapter with Undo (`approvedExceptions`). An exception that no longer applies is dropped (one join left, the Turning Point switched off).

### Kept utilities (top bar, right)

- **Reference Library (Vault)**: the storage library. Upload, edit, revert, Sync Hosted Defaults. An untouched hosted copy follows the hosted file at startup; an edited or uploaded doc is never overwritten. The playable map list is the `Playable maps` table that `sync_vault.py` adds to `workshop-and-map-spec.md`.
- **Read Mode**: screenplay view, Current Scene or Full Chapter, a QA pill per scene (mechanical errors and audit findings); click a line to edit it in Stage 4.
- **Import / Export**: project JSON in and out (the API key is left out), script exports as Workshop paste-back, Markdown, TSV or JSON, and Paste a Script or Workshop Packet.
- **Audits**: the Chapter Coherence Audit and the Cross-Chapter Tie-In Audit (whole-chapter story checks, unchanged).
- **API Settings**: the Gemini key and the two optional keys (Anthropic, OpenAI), the two model selectors (grouped Gemini, Anthropic and OpenAI), Test Connection (one status line per provider the two selectors use), the global comedy dials, banned words (click a word to switch it off for the open chapter).
- **Model providers** (`src/lib/providers.js`): every Stage 1 to 5 call and both Chapter Audits go through `callModelJSON` or `callModelText`, which read the vendor from the model id (`claude-*` Anthropic, `gpt-*` / `chatgpt-*` / `o1` to `o4` OpenAI, anything else Gemini), take that vendor's key, and stop with a named `Missing ... API Key` error before any request when it is empty. Anthropic is called straight from the browser with `x-api-key`, `anthropic-version: 2023-06-01` and `anthropic-dangerous-direct-browser-access: true`, the stage schema sent as GA structured output (`output_config.format` `json_schema`, every object closed with `additionalProperties: false`, unsupported keywords stripped) and the JSON read from the text block. There is no `tools`, `tool_choice`, `top_p`, `top_k`, prefill or `thinking`, and no `temperature` on Claude 5 or later and Fable; a schema that cannot be closed (`oneOf`, `$ref`, an object with no named properties) falls back to a strict JSON-only system prompt. Reasoning depth, when asked for, is `output_config.effort`. OpenAI uses `/v1/chat/completions` with a `json_schema` response format (no temperature for the o-series). The stage schemas stay in one dialect and are converted (`toJsonSchema`). Prompts, micro-context payloads, token estimates and the checks after each call are the same for all three.

### Older project files

A project saved by an older Script Studio (scenes with `mandatoryBeats`, `blueprintCheck`, `qa`, no `pipeline`) loads as it is (`hydrateState`, `ensurePipeline`): every scene and line is kept, each old scene becomes one beat card and one scene row, nothing is auto-approved, and the old dialogue starts in step so a later upstream edit shows it Out of Sync.

## Stage 4 pipeline (stage4pipe1, Tom 2026-12-07)

Draft Scene and Rewrite Unlocked Lines run four steps (`src/lib/stage4.js`, `critic.js`, `stage4lint.js`, `context.js`, `telemetry.js`, `runners.js` `runDraft` and `runRewrite`):

1. **Micro-context, local code, no model call.** `microContext` slices `claude/relationship-dynamics.md` to the pairs of speakers in the scene and `claude/delivery-lenses.json` to those speakers' archetypes (the vault copies are `script-studio/reference-vault/relationship-dynamics.md` and `delivery-lenses.json`, written by `sync_vault.py`).
2. **Writer pass (AI call 1, default Claude Opus 5.5 at medium effort).** One structured reply per open line with the fields `beat`, `prevRead`, `knowledgeState`, `sceneGoalStep`, `relationshipFraming`, `concreteDetails`, `genericLine`, `referenceQuote`, `text` (plus `speaker` and `mood`). Locked lines are never sent for change and pass through untouched. The request is `output_config.format` JSON schema; the static system, relationship and lens blocks carry `cache_control` ephemeral.
3. **Linter (code).** `deterministicFlags` plus `stage4Rules`. Hard locks block 5A as before (over 115 characters, em dash, a common noun with 's, TNB `!` or capitals, Nara speaking, Tom's bans, Deedee petnames). Soft style flags are advice only and never block (`monster` and `monsters` banned, `camera` before Chapter 10, fourth-wall words that are not grounded gamer analogies, babe and nickname overuse, AI crutches and repeated openers, four or more short sentences in a row). They show in 5A under Style flags.
4. **Showrunner Critic and Auto-Polish (AI call 2, default ON, Claude Sonnet 5.5 at low effort).** A clean room: it gets the scene goal, the cast and relationship lines, the raw lines and the linter flags, and none of the Writer's scratchpad (`SCRATCHPAD_FIELDS` never reach it). It returns polished lines, `showrunnerNotes` and a `budgetWarning`. `sanitizeCritic` keeps locks, speakers and line count, and reverts a line that would add a new hard error. A Critic failure keeps the draft and says why.

**Settings:** Auto-Polish Pass toggle and model, and three effort selectors (Writer medium, Planner low, Critic low). **Delivery Lens** dropdown groups each speaker's own comps first (`Best Fit for <Speaker>`, then `Other Archetypes`, then `Custom...`). **Inspect Payload** shows the Draft and Rewrite requests, the relationship and archetype slices, the cache split, the per-line chain (genericLine, referenceQuote, raw draft, polished line), flags, notes, the budget warning and Run Telemetry (input, cached and output tokens per call, cost, flags before and after, lines changed). The cost uses the price table in `telemetry.js` (`PRICES`); a model with no price shows no cost. Saves older than this keep their Gemini defaults and the Critic follows their Planner model; fresh projects default to Claude.

### stage4pipe2 (Tom 2026-12-07, from his Chapter 2 runs ch2_s3, ch2_s4, ch2_s7)

- **Inspect Payload exports** (`src/lib/diagnostic.js`): three buttons at the top of the drawer. Copy Diagnostic Summary (plain text: scene id and title, final lines, Run Telemetry, Critic notes, `summaryConflict`, `budgetWarning`, Step 3 and Post-Critic flags, blocked regressions, and genericLine -> referenceQuote -> raw draft per line; no system prompt, no reference docs). Copy Full Payload (both requests and both responses, kept on the run as `run4.payload`). Download JSON (`<sceneId>-payload.json`). The reasoning chain is always shown open, so copying the drawer picks it up.
- **Post-Critic guard** (`sanitizeCritic`): the Step 3 linter runs again on the Critic's lines. An edit that adds a new hard error or a new style flag (a second "babe", "orange block", four or more sentences, a common-noun 's) is thrown out, that line keeps the Writer's text, and the block is logged in `showrunnerNotes` and `run4.blocked`. A flag that lands on an untouched line is traced to the edit that caused it.
- **Linter:** `ORANGE_CUBE` (hard) for "orange block" in dialogue; the common-noun 's check also catches a capitalized noun that opens a sentence ("Door's right there").
- **Prompts:** Writer and Critic carry the Anchor vs Editorial Label split (Critic: Outline-Speak Detector), Earned Callbacks and Human Entry. The Critic may return `summaryConflict` when the locked Stage 2 or 3 plan fights State Carried In or relationship-dynamics.md; Stage 4 shows it as an amber banner under the scene header and in the drawer.
- **Slicer:** PAIRS PRESENT keeps a comedy-bible pair row only when every side of it is in the scene (`pairRowApplies`; "Tom/TNB" means either, "the girls" Grace or Rose, "everyone" anyone else). `stripHouseNumber` removes "3468" from every injected section unless Bernadette speaks in the scene (it is her name for Tom).
- **Docs:** TNB's "Well, well, well..." is out of his comedy-bible cadence and signature lines (it was his first-ever greeting, already built). Every archetype in `delivery-lenses.json` names the source its quotes were checked against; eight quotes that could not be confirmed were replaced.
- The 5,000 token target is the per-scene micro-context; the whole Writer request with the fixed rules stays under 5,500 (`pipeline_e2e_test.py`).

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
| `src/lib/stage4.js`, `critic.js`, `stage4lint.js`, `context.js`, `telemetry.js`, `diagnostic.js` | The Stage 4 Writer, Critic and Post-Critic guard, Stage 4 lint rules, micro-context slicer, Run Telemetry, Inspect Payload exports |
| `src/lib/storage.js`, `formats.js`, `gemini.js`, `providers.js`, `audits.js`, `constants.js`, `util.js` | Saved state and upgrade, parsers and exports, the Gemini call, the provider adapter (Gemini, Anthropic, OpenAI), chapter audit schemas |

## Tests (Gemini is mocked; the browser tests need playwright and chromium)

| Command | Checks |
|---|---|
| `node tools/script-studio/pipeline_test.mjs` | Pure rules (and section 12, provider routing: each stage to the vendor and model of its role, the exact Anthropic and OpenAI requests, missing keys, vendor errors, Test Connection): gating, non-destructive Out of Sync, state chaining, the hard stop for each of the 3 mandatory docs at every stage, Stage 4 payload isolation on the real vault, every 5A rule (no minimum length), index cards, Party Join, Split, Allow Exception (each guardrail blocks, is allowed, reaches the Writer and the Logic Checker, and Undo), the upgrade of text-only cards, old project files |
| `python3 -I tools/script-studio/pipeline_e2e_test.py` | The page: shell and pills, gating, the named error and zero requests when a mandatory doc is missing, all five stages, index cards, the Party Join picker, Split, the Scene Cards of Stage 2, the Allow Exception flow from Stage 1 to 5B, the payload drawer, 5A to 5C, Out of Sync end to end |
| `python3 -I tools/script-studio/io_test.py` | An old project file imports with every line; Workshop, Markdown, TSV and JSON exports; paste a packet; API Settings |
| `python3 -I tools/script-studio/read_test.py` | Read Mode and manual line editing on an old save |
| `python3 -I tools/script-studio/audit_test.py` | Chapter Audits and the model selectors on an old save |
| `python3 -I tools/script-studio/e2e_test.py` | The Reference Library |
| `node tools/script-studio/stage4_test.mjs` | Stage 4 pipeline units: micro-context slicing, the linter (hard and soft), Writer schema and locked-line pass-through, Critic isolation and sanitising, caching and telemetry math, lens ordering; section 8: Post-Critic guard, orange cube, Door's, PAIRS PRESENT, 3468, summaryConflict, the three exports |
| `python3 -I tools/script-studio/stage4_e2e_test.py` | Stage 4 in the page with Anthropic mocked: settings, two calls, caching, clean-room Critic, Inspect Payload, telemetry, lens groups, style flags, Auto-Polish off, the three export buttons (clipboard and download), the open reasoning chain, the guard's blocked edit, the summaryConflict banner |
| `python3 -I tools/script-studio/providers_e2e_test.py` | The two key boxes, the grouped selectors, Test Connection per provider (missing key, vendor error), a Claude-planned Stage 1, keys left out of exports |

All nine run in the night shift (`tools/night/tests.json`).
