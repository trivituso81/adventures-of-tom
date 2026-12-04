# Handoff: v12overpep (Battle 3, spec v12.1 Stage B: Overpep on the 120 Core Skills), 2026-12-04

Card c-v12overpep. Spec: `claude/battle-spec-v12.1.md` "How to read it", 0.4, 2.1 to 2.3, 2.7, 4 (the Overpep line of every Core Skill, S1 to S4), 6 and 7.

| Item | State |
|---|---|
| Overpep rows | All 120 Core Skills have their `overpep` row in `data/b3-overpep.js` (`ov(id, text, patch)`), each with one plain sentence for the player. Ids and names unchanged. The Basic and the Capstone have none. |
| The rules | Opens for a Vibe at Rank 2 on its Core Skills (the Skill's own Vibe's Rank, so a Pocket Vibe counts at its own), costs 2 Pep more (every printed Overpep cost equals base + 2, checked for all 120), uses Base Recovery 110 (`overRec` item mods can take some off: the Brass Light Meter of Stage D), a one-target Skill turned into a row, the Front row or all monsters uses 75% of its tier per monster, a row or all-monster Skill stays at 70%. A free (granted) move is never Overpepped. `B3_RULES.overpep` holds the numbers. |
| The pill | Above Use on the scroll (wide screens) and at the foot of the open line (the other screens): `x.ov` on the deck entry, `B3.over`, `b3OverToggle`. A 44 px tap target. With it on, the price, aim, forecast and turn bar show the Overpepped move. Off again when another move is highlighted, on a list change, and after use. Looked at on the iPhone upright screen: `tools/shots/b3-layout-iphone-up-overpep.png`. |
| Rose Mode | No pill. The game Overpeps the starred move by itself only when it is a Core Skill with a row, the member holds 8 or more Pep and 2 or more monsters stand (`b3RoseOver`, `b3RosePick`); the aimed monster becomes its row or all monsters. `b3Recommend` returns `over`. |
| Simple player | Never picks Overpep. No fight length, win rate or monster number moved; no assertion was loosened. |
| New targets, selectors, small op changes | `foe_front`, `whole_family`; `frontFoes`, `attackerNeighbors`, `actorNeighbor(s)`, `nextAllies2`, `targetRow`, `targetRowOthers`, `backHexers`, `alliesBelowHalf`, `foesWith:<id>`, `targetsWith:<id>`, `targetsBuffed`; `when:'actorAirborne'`, bonus `if:'always'`; `steal give:'allies'`, `extend ids`, `strip hazard hazards:N`, `heal cleanBill` and `perCounter.fixed`. Written in docs/BATTLE3.md "What Stage B holds". |
| New statuses, hazard | `zone_aggro`, `stretch_atk`, `ringmaster_atk`, `pirouette_atk`, `choc_boost`, `gold_share`, `hype_atk`, `cool_mist_o`, `lead_cracked`, `sticker_det`, `winged_shell_o`, and the hazard `glue_trap_o`. |
| Not built (Stage C and later) | Overstars, forks, the ledger list, the MINOR pennant and Pocket picker. The Vibes page's rank list does not show an "Overpep" row at Rank 2 yet (the ladder `b3Ladder` lists skills, Traits and Quirks only). No clip was built, wired or reviewed. No line was added (no unused voice: `unused_voice.py` shows the same two items as before this build). |

## My calls (each one line of data to change in `data/b3-overpep.js`)

| Kind of row | Call |
|---|---|
| "2 Allies" and "2 Adjacent Allies" (from one ally or one member) | The Skill's target becomes `ally_pair` (the member picked and the other with the lowest share of HP), as v12kits did for "2 allies". The spec's word "adjacent" is not used. |
| "whole party" (from two allies, adjacent allies or a pair) | New target `whole_family` (everyone, the user included). |
| "an Enemy Row" from one monster | `foe_row`: the player picks the row (the same choice every row Skill has). "Front Row" is the new `foe_front` (the Back row when nobody stands in Front). |
| "all foes" from a row | `all_foes`, share stays 70%. From one monster the share is 75% (the same for a Front row sweep). |
| Hits added (Hip-Hop Isolation Pop +2, Nerds Toss 5 handfuls, "No Take, Only Throw!" twice) | The hit count changes and the tier is chosen so the total is what the words say: Hip-Hop 5 hits at heavy (was 3 at standard), Nerds Toss 5 hits for 1.10 in all, "No Take" 2 hits at heavy. |
| Aim for "2 allies" gains (Mystery Blind-Box Unbox, Wine O'Clock Pour) | The Pep goes to the next two family members due on the turn bar (`nextAllies2`) instead of the lowest-Pep member. |
| Four-Player Couch Co-Op | The pull goes to the next two allies due (`nextAllies2`) instead of the slowest one. |
| Teleprompter Speed-Read | Hits all monsters, and a third ally (the slowest) is also pulled 20 ticks; Olivia and the next one are pulled as before. |
| Cartridge Blow | `bonus if:'always'`: the 40% bonus is always on. |
| Zone One Blockade | Guard Stance 2 turns (as Tom's Trait does) and a new Zone Boss buff: 40% more aggro for 2 turns. |
| Pastry-Torch Creme Brulee, Bisque-Shard Sling | The second ally is the next one due on the turn bar (a shield of 20%, a heal of 15%). |
| Needoh Stretch Pass, Showstopper, Good-Scrunchie, Giddyup/Chocolate Sharesies, Hype | Each new buff is a small named status of 2 turns (listed above). |
| "Hold On, It's Paused!" | `winged_shell_o`: the surge fires on any act (a wait or a buff too), and a light Razzle spark goes to the monsters beside it. |
| Sticker-Book Collage Bomb | Sticker Seal: the next Detonation on each monster takes 1 more Composure pip, then it is used up. |
| Bedazzle-Gun Glue Trap | New hazard `glue_trap_o`: 3 rounds and Toasty on entry. |
| Lamby Launch | The 15% shield for the Skill's neighbours rides on the Give Lamby Back tackle (it lands when Rose's next turn begins). |
| Cherry-Cup Liquid Medicine | 25% heal; overheal becomes a shield of up to 25% Max HP (`cleanBill` on the heal). |
| Backup-Lamby Bait & Switch | The ambush shaves 1 pip and stuns; a Boss takes the Stun as a 30-tick push (the live rule), so "stuns normal foes" needs no extra code. |
| Dairy-Free Snack Pack | The Pep goes to allies under 50% HP before the heal, not after (a heal would lift them over the line first). |
| Backyard Squirrel Lunge | The Back-row Hexer is judged before the lunge calls it to the Front. |
| Diaper-Bag Snack Drop | Counts Mom Prep as 3 and keeps the stacks; the +1 Pep always lands. |
| Waymo Tailgate Rescue | Revives at 70%; when nobody is down, the family member picked and TNB each heal 20% after the balance. |
| Flag on the Play! | The push is 20 ticks as the spec says (the live Skill pushes 25 on one monster). |
| Brick-Oven Peel Toss | Swaps the rows of all monsters (`row:'swap'`). |
| Trophy Striper Haul | Always all monsters at heavy; the Tally widening no longer matters on that use. |

## Numbers that moved

None. Overpep is never picked by the simple player, so every fight length and win rate is the same as before this build, and no assertion in any check was changed.

## Tests run

| Test | Result |
|---|---|
| `node tools/b3-sim.js check` | 5996 checks, FAILS: [] (new group `tools/b3-check-v12e.js`: 53 checks, including every one of the 120 lines played once) |
| `python3 tools/b3_layout_test.py iphone-up` | The only failures are the Battle Lab clock text under 12.5 px (`4.5s 11`), which fails the same way on the commit before (checked on a clean copy). The pill: one at a time, 44 px tall, on the battle screen, on and off. |
| `python3 tools/b3_migrate_test.py` | One flaky check ("chapter 3: the bag, the coins and the flags are not touched", the flag `ch3-goal` appears by timing); it passes and fails run to run on the commit before too. |
| `node tools/guidegen/build_map.js` | rebuilt |
| `python3 tools/clip-audit/unused_voice.py` | the same two items as before this build |
| `python3 tools/b3_test.py s7` (Rose Mode screen) | FAILS: [] |
| `python3 tools/b3_test.py s6` | the same 12 old command menu checks fail as on the commit before (the gold Combo rows, the log naming Tag Team); nothing about Overpep |
| `python3 tools/ch5_b3_test.py` | the same stall as on the commit before: the Tardy Bell fight does not end (4bell, 4a, 4b fail after it); stopped after those |
| `python3 tools/ch7_test.py` | "staff door goes to the Stacks" and "5fic: battle won" fail, both as on the commit before |
| `python3 tools/ch12_b3_test.py` | passes up to the Gridlock Prime fight (11 checks), the same point as on the commit before, where it does not finish inside its cap; I stopped it there and did not wait for the cap |
| `python3 tools/smoke.py` | every check passes except the tag check ("tags not bumped"), which only a stamped build passes (`ship.py` bumps the tags in the same push), and `heights`, which needs the Python package scipy (this machine had none; with it installed `python3 tools/heights_test.py --fast` passes) |
| `python3 tools/board_check.py` | board ok |
