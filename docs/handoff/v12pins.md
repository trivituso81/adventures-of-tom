# Handoff: v12pins (Battle 3, spec v12.1 Stage D: the Pins), 2026-12-04

Card c-v12pins. Spec: `claude/battle-spec-v12.1.md` "How to read it", 0.1, 0.4, 1.2 (the chapter 7 gate), 1.4 (the Scrapbook Pin row of the loadout), 2.7 (Rose Mode's Pin and the picture rule), section 3 in full, 6 and 7. Rules written up in `docs/BATTLE3.md` "What Stage D holds".

| Item | State |
|---|---|
| The 20 passives | `data/b3-pins.js` (`B3_PINS`): each row prints the spec's words in `text` and the same numbers in its rule. Each is a listener row, a `mods` row or a one-off rule on the hook bus of Stages A to C. A rule check plays each one in a real fight (`tools/b3-check-v12g.js`). |
| Nothing before chapter 7 | While the Pocket gate is shut `b3PinsOn` gives an empty list. The check plays the chapter 1 to 6 formations of the story with all 20 items worn, each one worn alone, and each one in the Pin slot, and compares every fight with the same fight with no item: the same log, the same HP, the same turn bar. |
| 7 new items | Tasting Spoon (row 08), Pressed Rosebud, Pocket Loupe, Gold Armor Shard, Porcelain Teacup, Brass Light Meter, Dead-Letter Stamp (rows 15 to 20). Gear, slot Charm, no stats, no perk, a sell value that never shows (see below). Working names: Tom may rename them. |
| The 13 live items | Keep their stats, perk, slot and price. They are now marked `sig`. |
| Certain drop, first time | All 13 live items were already certain first drops (`chance:1, once:true`) except one: Priority Tag has three 0.4 sources (`p2-monsters`, ch13, ch17) and one certain source, the Long Line of chapter 10. I left the three 0.4 rows as they are (every other drop chance stays). The 7 new items are each a certain, once-only drop of one boss (see my calls). |
| Cannot be sold | `sellValue` (`data/party.js`) returns 0 for a `sig` item, so no shop buys it. Every live price stays. |
| Win counter | From chapter 7, each battle won with a signature item worn by someone who fought counts one win for that item. The 4th win draws its Pin into the Family Scrapbook for good, and the victory card says so (a `New Pin for the Family Scrapbook: ...` line under the rows). The item stays in the bag. |
| Pin slot | One per person from chapter 7 (it opens with the Pocket). It gives the passive and nothing else. One person wears a Pin at a time: giving it to someone takes it off whoever had it. The same passive never counts twice on one person: the signature items they wear and the Pin in the slot are one list with no repeats (`b3PinsOn`). |
| Save | `b3.scrap` ({wins, pins}) is always in the save. `vibes.pin` is written only when a Pin is worn. `b3ScrapFix` and `b3PinFixBook` put a bad save right (an unknown Pin, a Pin that is not drawn, a slot that is not open yet, a second wearer) and a second run changes nothing. A save with neither field loads as an empty Scrapbook and no Pins. |
| The Scrapbook page | A tab of the menu book (`engine/m2-pins.js`), labelled Pins, titled Family Scrapbook: one Pin slot card per person with a kit, then the 20 Pins in the spec's order. Each Pin shows its picture, its passive in the spec's words, its wins (x of 4) or "In the Scrapbook", who wears it, where it is found and a Give or Take off button. A phone-first page: 44 px taps, no text under 12.5 px, nothing off screen at the Duo, an iPhone upright or sideways, or the folded Duo. |
| Pictures | `engine/b3-pictures.js` has a `pin.<item>` picture entry for each of the 20 (emoji set in `data/battle-emoji.js`, rebuilt by `tools/build_bp_emoji.py`; the 205 existing pictures are unchanged). The 7 new items also have notes and a 19th item sheet in the Art Library (`prop-item-19`, 3 by 3), so the painted pictures can be made later; until one is approved the item shows its emoji. |
| Rose Mode | `b3RosePins`: a member the game picks the loadout for wears the first Pin in the Scrapbook (table order) that nobody else in the fight wears. |
| Not built (Stage E) | Bonds, Tag Team rules, Combo Attack, riders and auras. No clip was built, wired or reviewed. No line was added (no unused voice). No monster number moved. |

## My calls

| Call | Why |
|---|---|
| The 7 new items are Charms | The spec names no slot for them. Charm is the slot that already holds the passive-only items (Lily Pad Hat, Lucky Bobber), so it is the least surprise. Tom can change a slot in one word in `B3_PIN_NEW`. |
| Where each new item drops | The spec says only the chapter. Each is a certain once-only drop of that chapter's boss: Gridlock Prime (ch12 Pressed Rosebud), the Dual-Coast Drill Worm (ch13 Pocket Loupe), Warden Boppy (ch14 Gold Armor Shard), HUSH-9 (ch15 Porcelain Teacup), the Archivist's Twin Lenses (ch17 Brass Light Meter), the Oblivion Censor (ch19 Dead-Letter Stamp), and for row 08 (the spec says only "Bonus chapter") Brain Freeze, the boss of Nine Scoops (Tasting Spoon). |
| The tab is labelled Pins | Its page is titled Family Scrapbook. Six tabs need the short label; the other five names are one word each. The tabs are 46 px tall on a compact screen so six fit. |
| The Scrapbook's order | The spec's table, 01 to 20. |
| A win counts once per item per battle | It counts for an item worn by someone who fought (`F.everIn`, so a member swapped out after fighting still counts). |
| A replay from Chapter Select keeps the Scrapbook | A Pin is "for good". The furthest chapter is kept the same way. |
| Pin gate = Pocket gate | The Pin slot is open when the Pocket is (chapter 7 or the story flag `unlock_pocket`). |
| Rose Mode skips a Pin already given by a worn item | It would count once, so it takes the next one. |
| Priority Tag | It blocks Fatigue and Pep loss that a monster gives, in rounds 1 and 2. Nothing else is blocked. |
| Hall Pass | Counts any pull on the holder (a monster's or the party's), once a round. |
| Draft Stopper and Lucky Hubcap | The spec prints no limit per action, so they have none. |
| Skill Lock | The gap found in Stage C is still there. It was not in scope, so I did not build it. |
| The save carries `b3.scrap` always | An empty record is `{wins:{},pins:[]}`. `vibes.pin` appears only when a Pin is worn. |
| Item banner words | "Wear it: from chapter 7, <the spec's words> Win 4 fights with it on and it becomes a Pin in the Family Scrapbook." Priority Tag's words begin "Cannot", so its banner reads "the wearer can't" (the banner test needs a contraction). |

## Numbers that moved

None. Before chapter 7 nothing changes (checked fight by fight). From chapter 7 the passives change fights, and no check asserts a fight length or a win rate, so no assertion was loosened.

## Fixed in the old tests

| Test | What changed |
|---|---|
| `tools/b3-check-s5.js` | The "every row names a hook, a mod or a one-off" check lists the two one-off rules `priorityTag` and `goldShard`. |
| `tools/b3_test.py` stage 4 | The menu has six tabs now. |
| `tools/b3_migrate_test.py` | The next save of every chapter is `{v:2, ruckus, reach, scrap}`; the check expects the empty Scrapbook. |
| `tools/itemart_test.py` | 19 sheets: the last is a 3 by 3 sheet of 7 (`--grid=3`), the check that every sheet has 16 items now holds for the first 18 and checks the last one for its own shape. |
| `tools/art-library/itemart-prompts.js`, `itemart-items.json`, `data/art-prompts.json` | Seven notes and a 19th sheet. The other 18 sheets' prompts, bakes and approvals are unchanged; only their titles read "of 19". |

## Tests run

Same failures "before" means the baselines in `docs/handoff/v12kitsa.md`, `v12overpep.md` and `v12ledger.md`.

| Test | Result |
|---|---|
| `node tools/b3-sim.js check` (new group `tools/b3-check-v12g.js`: 105 checks) | 6243 checks, 0 fails |
| `python3 tools/b3_pins_test.py` (new: the Pins page at five sizes, Give and Take off and one wearer, a real story fight with no item, one item and the 4th win in portrait and landscape, the save) | all passed |
| `python3 tools/itemdef_test.py`, `itemart_test.py` | pass |
| `python3 tools/m2_test.py` | all passed |
| `python3 tools/b3_ledger_test.py` | all passed |
| `python3 tools/b3_migrate_test.py` | only "chapter 3: the bag, the coins and the flags are not touched" (it fails on and off before as well) |

| `python3 tools/b3_test.py` s7, s21 | pass |
| s4 | the same 2 failures as before (the old Vibes overlay `B3V` is still defined; tapping Tom shows no Vibes) |
| s5 | stops on the same line as on a clean copy of the commit before (the free Skill deck check after Esc, `b3Entry()` is null) |
| `python3 tools/b3_layout_test.py` (all sizes) | 222 lines, every one the Battle Lab clock text under 12.5 px (before too); no other line |
| Story tests, chapters 5, 7 and 12 | stop at the same places as before (ch5 at the Tardy Bell victory card, ch7 at "staff door goes to the Stacks" and "5fic: battle won", ch12 stalls in the Gridlock Prime fight) |
| `node tools/guidegen/build_map.js` | wrote the same file (no change) |
| `python3 tools/clip-audit/unused_voice.py` | the same two old items (one battle clip with no live line, one dialogue clip not in harvest); no line was added |
| `python3 tools/board_check.py` | ok |
| `python3 tools/smoke.py` (on the code merged with the other sessions' newest main) | everything passes except "tags not bumped", which `ship.py` sets when it stamps the build; it also found that the night test list needed a row for `tools/b3_pins_test.py` (added) |

Browser tests ran one at a time: two at once crash the pages on this machine.
