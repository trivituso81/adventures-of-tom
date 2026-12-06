# AoT Script Studio (hosted at /script-studio/)

React + Tailwind + lucide-react app (`src/App.jsx`), built with Vite into `script-studio/` (committed; the site has no build step).

- New version of the component from Tom: `python3 tools/script-studio/apply_vault_patch.py <his file.jsx>` (writes `src/App.jsx` with the hosted-vault patch), then rebuild.
- Rebuild after changing the app: `cd tools/script-studio && npm install && npm run build`, then commit `script-studio/`.
- The seven reference docs live in `script-studio/reference-vault/` and are fetched at runtime, so editing a `.md` there needs no rebuild.
  `python3 tools/script-studio/sync_vault.py` refreshes them from `claude/` and `docs/`. `world-state-facts.md` is a straight copy of `claude/world-state-facts.md` (edit it there). In the app, Tab 1 > Sync Hosted Defaults pulls the latest into the browser.
- Startup merge never overwrites a doc the user edited or uploaded. The Gemini key is typed into API Settings and kept in the browser only; it is never in the repo or the build.

## The 3-step loop (scripts of a scene are written in this order)

| Step | Button | What it does | Model |
|---|---|---|---|
| 1 World-State Check | `1. World-State Check` (`runBlueprintCheck`) | Splits the scene into conversations (the "triggers" of `docs/script-convos.tsv`) and fills `location`, `who_is_present_and_why`, `already_known_from_prior_scene`, `single_new_beat`, `wayfinding_target` for each. Zero dialogue. Shown as editable cards in the left Scene Blueprint tab; the user approves it (`Approve for Writer`). Saved on the scene as `blueprintCheck`. | Audit (carbon), temp 0.2 |
| 2 Writer | `2. Draft Next 3` or `4` (`draftNextChunk`, `runChunkDraft`) | Drafts the next 3 or 4 undrafted conversations, strictly from the approved check. Disabled until the check is approved. Marks them drafted, runs the linter. | Gen (neon), temp 0.75 |
| 3 Checker | `3. Run Checker` (`runFreshChecker`) | Fresh context: sees only the world-state facts, dossiers, scene facts, the approved check, earlier text and the numbered draft, never the Writer prompt. Looks only for Physical, Repeat, NonSequitur, Warmth and Clump problems. A high-severity finding fails the scene. | Audit (carbon), temp 0.2 |

- **Required docs.** The three steps, Fix Remaining Issues and Rewrite hard-fail with a plain message if any of `canon-and-characters.md`, `comedy-bible.md` or `world-state-facts.md` is missing, empty or has Inject unchecked (`requireWriterDocs`). Nothing is skipped silently. There is no Chapter 1 voice anchor in the vault.
- **Micro-scene rules (v2, scriptcaps1, Tom 2026-12-05).** Scripts are video-game micro-scenes, not movie scenes. (1) Spoken-line caps per scene: default target 2 to 4, standard story or boss scene 5 to 6 at most, hard ceiling 8, allowed once per chapter and only on the scene ticked "Chapter turning point" (Tone & Rules tab, `scene.turningPoint`, one per chapter; `isChapterTurningPoint`). Linter errors: `LINE_CAP` (over 6 without the flag, or a second flagged scene), `LINE_CAP_HARD` (over 8 always). The sliders default to 2 and 4 and the prompt clamps old saved scenes to 6 (8 on the turning point). (2) Dialogue only: the Blueprint, Writer and rewrite prompts ban narrator lines and `ACTION:` cutscene boxes; the linter flags `NARRATOR_BAN` and `ACTION_BAN` (Nara's sound line is the one allowed action line). (3) No in-transit scenes (airplane, flight attendant, airport transit, cab ride): Auto-Fill, Blueprint and Writer prompts skip them and start at the playable map location; Auto-Fill also drops any scene whose title, map or location names one (`isTransitScene`) and says how many it skipped. (4) The Checker fails a scene on any linter error (so on a cap breach or a narrator or action line) and has two more categories, `Cutscene` (reads like a movie cutscene) and `Transit` (in-transit filler), both forced to high severity. Caps count the whole scene (lines are not tagged to a conversation), so the Blueprint plans one conversation unless the place or cast changes, never more than 3.
- **Linter** (`lintLine`, `lintScene`, free): dialogue 115 characters or fewer (there is no minimum), zero em dashes, contractions, no speech inside action lines, banned words, TNB no `!` or ALL-CAPS, Nara never speaks, "Ta-Ta" must be "Tata", and no two dialogue lines in a row from the same speaker.
- **Fix Remaining Issues** (QA badge) runs one surgical rewrite on the linter errors and the saved Checker findings (`runFixPass`), then asks for a new Checker run.
- **Generate Chapter** (top of the chapter) handles each empty scene by its state: no check yet, it builds one (you approve it, then click again); a check not approved, it is skipped; an approved check, it drafts chunk by chunk and runs the Checker. The summary lists the scenes that still need you.
- **EP Note** (next to Rewrite) is the first line of the next Writer or Rewrite prompt, then clears. It never reaches the check or the Checker.

## Other tools

- Checkers tab: Chapter Coherence Audit (storyline, per chapter) and Cross-Chapter Tie-In Audit (trajectory, all populated chapters), both on the Audit Model at 0.2. Presets are Gemini 4 neon (generation, the default), carbon (audit), hydrogen (budget).
- Read Mode (header toggle): centered screenplay view, Current Scene or Full Chapter, QA pill per scene, click a line to jump back to it in Edit Mode.

## Tests (need playwright and chromium; Gemini is mocked)

`python3 -I tools/script-studio/qa_test.py` (the 3-step loop), `epnote_test.py`, `audit_test.py`, `e2e_test.py` (vault), `read_test.py`. All five run in the night shift (`tools/night/tests.json`).
