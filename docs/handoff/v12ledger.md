# Handoff: v12ledger (Battle 3, spec v12.1 Stage C: the ledger), 2026-12-04

Card c-v12ledger. Spec: `claude/battle-spec-v12.1.md` "How to read it", 0.4, 1.3, 1.4, 1.5, 2.1, 2.7, 4.0, the fork line of every Vibe in section 4, 6 and 7 (7.6 names the Extra Vibes Picker). Rules written up in `docs/BATTLE3.md` "What Stage C holds".

| Item | State |
|---|---|
| The move list | MAIN shows at most 7 rows. From chapter 7 a pennant on the list's left edge names the other frame and switches the same frame to the MINOR rows (the picks and the second Basic). A 44 px tap. Seven rows (Pick-Me-Up shown, Basic, five Skill slots) need no scroll on the Duo. No mock was made and Tom was not stopped for one. A member with no MINOR picks has no pennant. A turn whose recommended move (Rose Mode, Try this) is one of the MINOR picks opens on the MINOR frame, so the tag is on screen (`b3OpenDeck`; stage 7 of `tools/b3_test.py` found it). Looked at on the Duo, the Duo folded upright, the Duo folded sideways, an iPhone upright and sideways, in `tools/shots/b3-ledger-list-*.png`. |
| Extra Vibes Picker | From chapter 7: any 2 Core Skills of one other unlocked Vibe and, optionally, that Vibe's Basic as a second Basic. Kept in the loadout (`minor`, `basic`, `pocket`), saved, and the migration changes nothing the second time. Named Extra Vibes Picker on the Vibes page, in the Battle Lab book and in the Battle Guide; ids and save fields keep `pocket` and `pocket2`. |
| Two stars | Rank 3 and up: a Core Skill's damage, healing and shields x 1.10 (`B3_RULES.stars.pot`). No VP wallet. |
| Fork paths | 240 paths (120 Core Skills x A and B) in `data/b3-forks.js`; rules in `engine/b3-fork.js`; switched freely outside battle, from Rank 5, on the Vibes page. Path A is the default (stored as no entry), so from Rank 5 every Core Skill plays its A row. Rose Mode always plays A. `tools/b3-check-v12f-paths.js` plays every one of the 240 paths once (the same fight twice with the same seed, with and without the path) and looks for what its line says. |
| New Casual Mode | An On and Off switch on a real Main Vibe: Lean, Basic, Core Skills and Capstone of the Main Vibe, all three Traits, and 3 MINOR picks from the other two Vibes (a second Basic is allowed). Opens when every Vibe of the member is mastered. An old save in the Freelancer shape is read into it (the Vibe whose Basic it chose is the Main); reading twice changes nothing. |
| Counter badge | One badge on a portrait: the Main Vibe's counter (`u.badge`). Any other counter is in the tap list. |
| Gap found, not built | Spec 2.6 says Skill Lock, with no MINOR skills equipped, blocks the target's most expensive unlocked Core Skill. The live rule (`b3CanUse`, engine/b3-core.js) blocks only the MINOR skills, so a Skill Lock on someone with no picks (every fight before chapter 7, where Chapter 5's SHHH! and the Chapter 10 gate use it) still does nothing. No stage row and none of the six Stage C items names it, so I did not change it. It is a small rule in `b3CanUse` (and a line in the checks of `tools/b3-check-s11.js`); say if it should go into Stage D. |
| Not built (Stages D and E) | Gear Charms, Pins, the win counter, Bonds, Tag Team rules. No clip was built, wired or reviewed. No line was added (no unused voice). Overpep is untouched, except that a path is derived on top of an Overpepped Skill. |

## My calls (each one line of data in `data/b3-forks.js` or one rule in `engine/b3-fork.js`)

| Kind of row | Call |
|---|---|
| Raspberry's live row has no Rattled, which the spec's Path A names | Path A adds a status that takes 25% of the target's Attack for 2 turns. |
| Wide Reach | Counts the monsters the whole Skill reaches, so it does nothing on a one-target Skill unless that Skill is Overpepped (then it reaches a row). |
| Pep Spark | A `unmark` counts as a cleanse. |
| Lingering | Extends only the statuses in the Skill's own effect list and its shield turns; a Prime from a flavor hit is not extended. |
| Rose Mode | Path A is chosen in `b3RoseA()`, before the rows reach the simulator, so the simulator never sees a Rose Mode path. |
| Path-added statuses and variants | Non-enumerable fields, so they never show up when a row is compared or saved. |
| Pace-Partner Path A | Its own +20% Attack status, separate from the live buff. |
| Melty Mess, Splash Zone, Full Lidar, Vintage Brine | The flavor hit already primes, so the path lengthens a duration or widens the reach instead of adding a Prime. |
| Crispy Ear | A mark put on before the hit. |
| Three-Phase | The `thirdLinked` selector. |
| Thick Wall | The 40% shield cap holds, so Path A rises to the cap. |
| Main Breaker Overload | Fires on any boss. |
| Stars | Exactly +10% of the Skill's damage, healing and shields, rounded with the same rounding as the rest. |
| Old check groups | They play plain rows (`fork` is cleared on the units they build), as v12e does: from Rank 5 Path A is live and would change numbers those groups were written to pin. The groups that play whole fights, and v12f, keep paths on. |
| The pennant | It names the OTHER frame; a frame switch clears the highlight; the highlighted row decides the frame, so the keys can cross from one frame to the other. Upright phones hang it at the top right of the title row (the panel touches the screen edge there, so a pennant on the left edge would be cut off); every other size keeps it on the left edge. |
| Casual Mode on the page | The Freelancer card is an On and Off switch. The two Vibe cards that are not the Main Vibe show Primary (a tap makes that Vibe the Main Vibe and keeps Casual Mode on) and a fixed Secondary; the Main Vibe's card shows Primary only. Casual Mode earns no Vibe Points: every Vibe is mastered. |
| Counter badge | `u.badge` is the Main Vibe's counter id (null if it has none); `b3CounterShown` and the `counter` beat use it. |

## Numbers that moved

No check asserts a fight length or a win rate, so no assertion was loosened for a moved fight number. What did move is the simple player's fight length, because stars (Rank 3 and up) and Path A (Rank 5) make Core Skills hit harder. Measured with `node tools/b3-sim.js <fight> 100 --rank=R --support=S`, rounds to win on average, before this build (commit fe14540) and now:

| Fight | Rank | Support | Before | Now |
|---|---|---|---|---|
| new6 (The Big One) | 3 | 0 | 4.82 | 4.42 |
| new6 | 3 | 4 | 5.79 | 5.52 |
| new6 | 5 | 0 | 5.01 | 4.40 |
| new6 | 5 | 4 | 5.87 | 5.39 |
| new10 (Amy, Justin and Olivia, Big One) | 3 | 0 | 4.70 | 4.32 |
| new10 | 5 | 0 | 4.70 | 3.67 |
| new10 | 5 | 4 | 5.44 | 5.07 |
| new16 (The Big Shake) | 3 | 0 | 4.90 | 4.64 |
| new16 | 5 | 0 | 5.19 | 5.01 |
| new16 | 5 | 4 | 5.72 | 5.37 |
| new5 (Log Lump) | 3 | 0 | 3.02 | 2.76 |
| new5 | 5 | 0 | 3.02 | 2.44 |

Fights get 5 to 12 percent shorter at Rank 3 and Rank 5 (new10 at Rank 5 is 22 percent shorter). Stars start at Rank 3 and paths at Rank 5, so Ranks 1 and 2 play as before (by the rules; not measured). That is the intended size of the spec's stars (10%) and Path A rows. No monster number was touched; `claude/bestiary-v11.md` is unchanged. A later bestiary and simulator pass (spec section 6, "Later, not carded") is where this is balanced.

## Fixed in the old tests

| Test | What changed |
|---|---|
| `tools/b3-check-s5.js`, `s5b`, `s5c`, `s9b`, `v12e` | Six exact damage, shield and heal expectations multiply by `B3_RULES.stars.pot` (two stars at Rank 3 and up); v12e clears `fork` on its units. |
| `tools/b3-check-s21.js` | Rewritten for the new Casual Mode (the switch, the 3 MINOR picks, the second Basic, the old shape read into the new, twice). |
| `tools/b3_test.py` stages 5b and 5c | From Rank 5 Path A of "Hold On, It's Paused!", Bedazzle-Gun Glue Trap and Fort Lamby puts a path copy of the mark, the hazard or the fort (`winged_shell_fa`, `glue_trap_fa`, `pillow_fort_fa`; the hazard's name in the log is Rhinestone Spikes). The assertions take the id or its copy (`hasid`). No number moved. |
| `tools/b3_test.py` stage 21 | Rewritten the same way (Vibes page switch, picks, second Basic, a Lab fight, the win, Off). It also stopped pressing I after tapping a card: a tap on a card already opens the full list and I closed it again (the card tap code is not changed by this build). |
| `tools/b3_golden_test.py` | Its R22 Casual Mode check now sets the new shape. The file's pixel-mock comparison already fails 91 lines on the commit before (checked on a clean copy) and stops at the same place with a null `getBoundingClientRect`; it fails 93 lines now, the two new ones being the mock drawing 5 rows where MAIN shows 4, because MINOR picks are no longer in MAIN. |

## Tests run

Same failures "before" means the same run on a clean copy of the commit before this stage (fe14540).

| Test | Result |
|---|---|
| `node tools/b3-sim.js check` (with the new `v12f` and `v12f-paths` groups: 240 paths, one rule check each) | 6138 checks, 0 fails |
| `python3 tools/b3_ledger_test.py` (new: the list and pennant at five sizes, the Vibes page at five sizes, the save) | all passed |
| `python3 tools/b3_test.py` s21, s9b, s9c | pass |
| s4, s5, s5b, s5c, s6, new1 | the same failures as before (s4 2, s5 stops at the same line, s5b 2, s5c 2, s6 12 old command-menu checks, new1 1) |
| s7 | 2 failures found the Rose Mode bug above; fixed, now passes |
| `python3 tools/m2_test.py` | all passed |
| `python3 tools/b3_migrate_test.py` | only "chapter 3: the bag, the coins and the flags are not touched", which fails on and off before as well |
| `python3 tools/b3_layout_test.py` at six sizes | 222 lines, every one the Battle Lab clock text under 12.5 px (before too); no other line |
| `python3 tools/b3_golden_test.py` | 91 lines before, 93 now (see above) |
| `python3 tools/battle_guide_test.py` | the same 2 failures as before |
| Story tests, chapters 5, 7 and 12 | stop at the same places as before (ch5 at the Tardy Bell, ch7 at "staff door goes to the Stacks" and "5fic: battle won", ch12 at Gridlock Prime) |
| `node tools/guidegen/build_map.js` | wrote the same file (no change) |
| `python3 tools/clip-audit/unused_voice.py` | the same two old items (one battle clip with no live line, one dialogue clip not in harvest); no line was added |
| `python3 tools/board_check.py` | ok |
| `python3 tools/smoke.py` | everything passes except "tags not bumped", which `ship.py` sets when it stamps the build |

