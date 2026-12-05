# Handoff: v12bonds (Battle 3, spec v12.1 Stage E: the Bonds), 2026-12-04

Card c-v12bonds, in three parts: `v12bondsa` (this file's part a), `v12bondsb` (the 45 riders), `v12bonds` (the 45 auras and the Milestone card). Spec: `claude/battle-spec-v12.1.md` 0.5 (N1 to N7), 5.1 to 5.4, 7.4. Rules written up in `docs/BATTLE3.md` "What Stage E holds".

## Part a (`v12bondsa`): what is built

| Item | State |
|---|---|
| 45 pairs and 135 titles | `data/b3-bonds.js` (`B3_BONDS`): the spec's 45 rows in order, each with its two members, the Set-Up and Strike partners, its three titles and its rider and aura words as printed. `tools/b3-check-v12h.js` reads the spec file and compares every title, rider and aura with the data. |
| Bond ranks and the fast track | `engine/b3-bond.js`: Bond II after 4 won battles together, Bond III from chapter 12 after 4 battles together once both have mastered one Vibe. A pair with Justin or Olivia, or one that first fights together from chapter 9, is Bond II at once and Bond III after 2 battles. A pair's Bond never resets when a Vibe is swapped. |
| The save | `save.b3.bond = {v, seeded, first, n}`, always written. A save with no record gets one once; a damaged one is put right; both run twice with no change (`tools/b3_migrate_test.py`, `b3_bonds_test.py` part d, the rule check). A replay from Chapter Select keeps the Bonds. |
| Story fights | A fight is handed every pair's rank (`cfg.bonds`); a pair is born when it first fights together; a won fight counts one battle for each pair; the victory card names a pair whose Bond went up (`Bond up: <title> (Bond II).`, a line under the rows like the Pin line). |
| Combo Attack | `data/b3-rules.js` `combo`: Tag Team 1.5 x (both halves together) with a Composure cap of 2, 3, 3; Super Tag Team 2.4, 2.8, 3.2 x with 4, 4, 5; Bond III Tag Team gives 1 Pep back to both. Each half is (Attack of A + Attack of B) / 2 times half the multiplier, in the flavors of the partners' Basics. The combo adds nothing to the gauge. Super Tag Team hits every monster at the 70% share for all 45 pairs (N2). A wind-up cancelled by a rider never stops a `noInterrupt` act. |
| Titles on screen | The Combo rows, the herald ribbon, the log and the Preview show the pair's Bond title for every pair, locked skin or not. A long title wraps onto a second line of the ribbon inside the stage (it did not fit on a phone before: 736 px against 393). Birthday Wish and The Extra Place still replace the title by their story flag (`b3SkinTitle`). |
| The 26 skins | Ids, flags and lines are untouched. 12 lines are muted (below). The Lab no longer renames a pair by its skin. The toasts of the old skins name the pair, not the old skin. |
| Lookups with stand-ins (N3, N5, N6, N7) | `b3ComboSeq`: Set-Up, Strike, and at Bond III Set-Up again (the Attack Extension), so the 44 standard pairs run A, B, A. Names `<hero>_combo_setup`, `_strike`, `_ext` and `vobj_<vibe id>` (`B3_COMBO_ASSETS`); until one exists the partner's own Basic move and the Main Vibe icon stand in. #02 asks for the combined Shoulder-Ride Charge (Bond I and II) and Charge then Overhead Slam (Bond III) and runs the standard stand-ins meanwhile. Lengths: Tag Team 4.0 s, Super Tag Team 7.0 s and 10.0 s at Bond III (`ruckusSpend.secs`). |
| The Battle Lab | A BOND RANK row on the Lab list turns I, II, III (starts at III, kept on the device) so every pair's numbers show. |
| Not built in part a | The 45 riders (part b) and the 45 auras (part c). Until then a Tag Team at Bond II and III and a Super Tag Team do the damage above and nothing more. No clip was built, wired or reviewed. No line was added (no unused voice). No monster number moved. |

## My calls (part a)

| Call | Why |
|---|---|
| A half is (Attack of A + Attack of B) / 2 times half the table's multiplier | The spec calls the base "Combo Attack" and prints only the multiplier for both halves together (1.5 x at every Bond). The average of the two Attack stats is the plain reading; two equal partners give the old +50% total. |
| Recorded lines play for a Super Tag Team only | As before. A Tag Team shows its title and plays no recorded line. |
| 12 lines are muted (N1 b) | The spec says skip a legacy clip whose words name a retired thing. I read every recorded line of the 26 skins (53 in all) and muted the 12 below. All the lines of the Family Finishes and Birthday Wish (11) stay. The clips and the lines stay in the data. |
| The toasts of the old skins | They now read "New recorded lines: Tom + Grace ..." (the pair), because the old name no longer shows anywhere. Birthday Wish's toast keeps its name: it replaces a title. |
| The Battle Lab starts at Bond III | So the strongest numbers and the Bond III beat show first; the row turns it. A saved game's pairs are at the rank the story gave them. |
| The Attack Extension is a beat of the plan, not a third act | The damage is two halves. The Extension is the Bond III clip beat (`seq`), so there is no extra hit and no third ledger entry. |
| The combo adds nothing to the gauge, but a Break's own gain is kept | `F.comboNoGain` holds only until the first Composure payment. The spend's Break, Mix and Detonation add nothing back. Riders and auras may print a gain; those pass `why: 'rider'` or `'aura'` and are allowed (part b). |
| A long title wraps on the ribbon | `coRibbon` sets a width when the title is wider than the stage and the ribbon breaks it at a hyphen or space. The ribbon was already one line of capitals; nothing else about it changed. |
| #02 Tom and Rose | The spec lists the two combined clips as Charge for Bond I and II and Charge plus Overhead Slam at Bond III. The stand-ins stay the standard A, B (A) beats until both combined clips exist. |

## The 12 muted lines (N1 b), with the item each names

| Skin | Line | What it says | The retired thing it names |
|---|---|---|---|
| `grace1` Squishy Delivery | grace.tombo | "Ta-Ta, I need a new squishy! Pleeease!" | the squishy |
| `grace1` | tom.tombograce | "Fine. One squishy. Just one." | the squishy |
| `grace3` The Golden Dumpling Wish | grace.tombo3 | "Ta-Ta, make a wish on my dumpling! A BIG one!" | the dumpling |
| `deedee2` Pick the Rhubarb | tom.tombodeedee2 | "The rhubarb is fighting back." | the rhubarb |
| `tnb1` Popcorn Jump | tom.tombotnb | "I was NOT scared. The popcorn was." | the popcorn |
| `tnb3` Cone Six Across the Miles | tnb.tombo3 | "First cup I ever threw. It always brings you home." | the first cup |
| `nara1` Sit. Paw. Treat. | tom.tombofetch | "Sit. Good. Paw. ...Gentle paw, Nara." | the treat trick |
| `boppy1` You Hold the Net | boppy.tombo | "Hold the net STILL. Why's it moving?" | the net |
| `boppy1` | tom.tombopier | "It's a very big fish, Dad." | the fish |
| `boppy3` Garden Lesson | boppy.tombo3 | "A tomato needs a cage, Tom. Like an inmate." | the tomato |
| `amy2` Ymamot Creation | amy.tombo2 | "Ketchup, pickles, chocolate. It's a Ymamot Creation!" | the Ymamot food |
| `amy2` | tom.tomboamy2 | "Yama-Mott. It's Tom backwards. We were six." | the Ymamot food |

The other 41 lines are generic or fit the new title (for example "Nobody gets past us!" and "Knock it off!" kept). `python3 tools/clip-audit/unused_voice.py` is run in the tests below; the muted clips still have live lines, so they are not reported as unused.

## Numbers that moved (part a)

| Thing | Old | New |
|---|---|---|
| Tag Team damage | each partner's Basic at +50% power on its own Attack | two halves of Combo Attack: 0.75 x the average Attack each, so 1.5 x in all (the same total for two equal partners) |
| Super Tag Team | both fire their highest Skill free at one monster, 2 hits | two halves in the Basics' flavors on every monster at the 70% share, 2.4 x, 2.8 x, 3.2 x (N2) |
| Composure cap of one spend | Tag Team 3, Super Tag Team 4, plus each move's printed Composure | Tag Team 2, 3, 3 and Super Tag Team 4, 4, 5 by Bond; a move's printed Composure is no longer added |
| Gauge after a spend | Detonation, Mix and Break filled it back | 0 gain from the combo itself |
| Time on screen | not set | 4.0 s Tag Team, 7.0 s Super Tag Team, 10.0 s at Bond III (meant, nothing waits on it) |

No assertion about a fight length or a win rate moved (the simulator's whole-fight groups pass unchanged), so none was loosened.

## Fixed in the old tests

| Test | What changed |
|---|---|
| `tools/b3-check-s3.js` line 60 | The Composure cap of the Super Tag Team is read from `RULES.combo.sup.pips[0]`. |
| `tools/b3-check-s6.js` | The gauge numbers no longer include `doubleTeamPower`. The "+50% power" check is two halves of 0.75 x Combo Attack. The hit-group and pip-cap checks follow the new rule (a move's printed Composure is not part of a combo; each half is one hit group). Section 132 is rewritten for Super Tag Team on every monster (plan, pips, share, free, two halves each). The gauge checks after a spend, a Detonation and a Break expect no combo gain. The dead-target check asserts the last hit's target is not the dead monster. |
| `tools/b3-check-s16.js` | The skins' toasts name the pair; the line order, the muted lines (12, none among rank 4) and the title rule (`b3SkinTitle`) are checked. The test constant `T` that clashed was renamed `TF`. |
| `tools/b3_migrate_test.py` | The next save carries the Bond record (made once, run again with no change); the old strip of `scrap` also strips `bond`. |
| `tools/ch11_b3_test.py`, `ch12_b3_test.py`, `ch15_b3_test.py` | The toast strings ("New recorded lines: ..."). |
| `tools/b3_test.py` sections s6 and s16 | The Combo rows and the Super Tag Team name are the pair's Bond title. (Both sections fail on the commit before for another reason, see below.) |
| `tools/night/tests.json` | A row for `tools/b3_bonds_test.py`. |

## Finding: topper and finisher slots

N4 says remove the leftover topper and finisher slots. I searched the data, rules, engine and Battle Guide for slots or rules named topper or finisher (`b3-check-v12h.js` checks the skill slots and every key of the rules). None is left: Stage A removed them (the ten finisher clips were not built). The words "finisher" in `engine/b3-hug.js` and `engine/b3-sundae.js` are comments about Rose's Capstone shows, which stay.

## Tests run (part a)

Browser tests ran one at a time. "Before" means the commit before this build (`50bdb2b`), run in a clean copy.

| Test | Result |
|---|---|
| `node tools/b3-sim.js check` (new group `tools/b3-check-v12h.js`) | 6313 checks, 0 fails |
| `python3 tools/b3_bonds_test.py` (new: the titles at five sizes, the longest three on the row and the ribbon, Tag Team and Super Tag Team at each rank in a Lab fight, a story fight with the Bond line in portrait and landscape, the save) | all passed |
| `python3 tools/b3_migrate_test.py` | only "chapter 3: the bag, the coins and the flags are not touched" (listed in v12kitsb, v12kitsc, v12ledger, v12overpep and v12pins as failing on and off before) |
| `python3 tools/b3_pins_test.py` | all passed |
| `python3 tools/b3_test.py` s6 and s16 | the same failures as on the commit before (the test finds no Combo row in the list, then the checks after it fail) |
| `python3 tools/b3_ledger_test.py` | all passed |
| `python3 tools/b3_test.py` sections s4, s5, s7, s21 | s7 and s21 pass. s4 fails two checks ("the old Vibes overlay is still defined: ['B3V']" and "tapping Tom should show his Vibes"), s5 stops on a null `b3Entry()` read; both are the failures the earlier handoffs list on the commit before (v12kitsa, v12ledger) and are not in anything this build touches |
| `python3 tools/b3_layout_test.py` at six sizes | 222 lines, every one the Battle Lab clock text under 12.5 px (before too); no other line |
| `node tools/guidegen/build_map.js` | runs (746 animations) and prints "data/guide-anims.json is OLD" on this commit and on the commit before; I did not change that file |
| `python3 tools/clip-audit/unused_voice.py` | the same two old items as before (`rose.sharing_caring` has a baked clip with no live line, and one dialogue clip is not in the harvest); no new line was added |
| `python3 tools/ch5_b3_test.py` | stops at the Tardy Bell victory card, as before |
| `python3 tools/ch7_test.py` | stops at "staff door goes to the Stacks" and "5fic: battle won" (the check repeats; I stopped it), as before |
| `python3 tools/ch12_test.py` | the same four checks fail on this build and on the commit before (boss won, ending, greenlight given, colour returned: the boss fight lists no monsters) |
| `python3 tools/ch12_b3_test.py` | 11 checks pass, up to the Gridlock Prime fight, which does not finish; I stopped it there, as the earlier handoffs did. The Run With Us, Mommy! toast check passes |
| `python3 tools/smoke.py` | everything passes except "tags not bumped" for the files this build changes; `tools/ship.py` bumps them |
| Not run | `ch11_b3_test.py`, `ch14_b3_test.py`, `ch15_b3_test.py` (about 30 minutes each; I did not record a baseline for them). I changed only the toast strings in them; `ch12_b3_test.py` checks the same string. |

## Failures that were there before this build

- `python3 tools/b3_test.py s6` and `s16`: fail on `50bdb2b` the same way (the test finds no Combo row in the list; I did not find out why, the move list changed in Stages C and before). I updated their asserts to the new titles anyway so they are right when the selectors are fixed.
- `python3 tools/battle_guide_test.py`: crashes at line 953 (`#list .row.plan >> text=Collector`, timeout) and prints two "generator:" lines, the same 308 checks passing on `50bdb2b`. The Battle Guide's own text for the Combo rule was updated (`R.combo.*`); that change is read by the page and is not covered by a passing test.

## Part b (`v12bondsb`): the 45 Tag Team riders

| Item | State |
|---|---|
| The riders | `data/b3-bond-fx.js` `B3_BOND_FX[<pair no>].rider.effects`: the effect list of each pair's rider, in the order the spec prints it. `b3BondFx` (engine/b3-bond.js) runs it on the monster a Tag Team hit, after both halves, at Bond II and III. Bond I has no rider. |
| Bond III | The rider is the same as Bond II. The only Bond III extra is the 1 Pep back to both partners (the Tag Team table row of the spec). "Half again as big" is read as an Aura rule and is built in part c. |
| New ops and selectors | `engine/b3-bond-ops.js`: ops `lock`, `breakShields`, `pullBehind`, `bondSplash`; selectors `lowest2Allies`, `mostDebuffedAlly`, `targetBack`, `chosenAlly`. Small changes to existing rules: `ruckus` takes `why`, `shield` takes `reflect`, the damage op takes `ignoreGuard`, a granted action takes `hits`, a monster can carry `noCharge`. |
| Statuses | 11 generated `bd_<stat>_<d or u><percent>` statuses (a stat moved by that percent, 2 turns unless the effect names a number) and five by hand: `bd_nododge`, `bd_lock`, `bd_nocharge`, `bd_pepmark`, `bd_crit`. All have a short pill name. |
| Checks | `tools/b3-check-v12h.js` section 6: every rider in a real Tag Team at Bond II in both orders against the same fight without the rider, Bond I equals no rider, Bond III equals Bond II, every printed number is found in the effects, only pairs 2 and 10 add gauge, the reflective shield (13), Rose's 1-hit follow-up (22), the `noInterrupt` wind-up (45). `tools/b3_bonds_test.py` Part E: the riders on screen in a Lab fight. |
| Not built in part b | The 45 auras (part c) and the Milestone card. No clip was built, wired or reviewed. No line was added. No monster number moved. |

## My calls (part b), where the spec prints no number or no target

| Pair | Call | Why |
|---|---|---|
| all | A rider "crack N% Defense (2t)" (4, 23, 43) is a 2-turn Defense debuff of N%; pair 34's "permanently cracks 10% base Def (1/foe)" is the game's own `crack` op, once per monster (`once:'bond34'`). | The spec writes "(2t)" for one and "permanently" for the other. |
| all | A debuff or buff with no length printed lasts 2 turns; "Dazzled", "Toasty", "Drenched" are applied the way the game applies them (a Prime), with the length printed where there is one. | Matches the statuses' own default and the spec's "(2t)" wherever it prints a length. |
| 1, 7, 14, 36, 37, 39, 40 | A "pull N ticks forward" on the turn bar is held until the end of the combo's own turn (`next:true`). | Otherwise the spender's own turn end puts the pulled unit back. |
| 1 | "The next ally who hits that foe" is a Pep Mark on the monster, taken by the first family hit, lasting 3 rounds. | The spec prints no length; 3 rounds is the length the spec gives on/off effects at Bond III. |
| 4 | "Tom or Boppy" is whichever of the two spent the combo; the lock ends after 2 turns. | A Tag Team has no pick. |
| 9 | "Reveals/locks enemy target" is the game's `foresee`: the monster says who it will aim at and keeps to it. | The existing op does exactly that. |
| 10 | "2 extra Clobber/Razzle bounces" are two splashes of 25% of what the Tag Team dealt, one Clobber and one Razzle, each on a monster the dice pick; 25% is my number. | The spec prints no share. |
| 15 | "Chosen ally" is the family member outside the pair who is furthest back on the turn bar; they are pulled to just behind the partner due next. | A Tag Team has no pick. |
| 17 | The 40% splash to the Enemy Row is in the Set-Up partner's Basic flavor, on the other monsters of the row. | The spec prints the share, not the flavor. |
| 22 | Rose's follow-up is a free Basic of hers that hits once (her Basic hits twice; the grant clamps it). | "1-hit follow-up". |
| 29 | "Frames 20% shields on Front allies" is read as "grants 20% Max HP shields". | I took "frames" for "grants". |
| 33 | "Locks its charge_up or AoE (1t)" is a 1-turn status: the monster cannot start a charge-up and cannot attack the whole family. | The status carries `noCharge` and `noAoe`. |
| 13 | A reflective shield throws 30% of what it soaks back at the attacker as plain damage. | The spec prints 30% reflect and no flavor. |
| 16 | "Guarantees Grace's next Crit" is a status that makes her next hit a sure crit, 2 turns at most. | The spec prints no length. |
| 23 | "Ignores shields/Guard Stance" applies to both halves of the Tag Team, so the rider is read before the halves (Evasion still counts). | The halves are what the rider is for. |

## Numbers that moved (part b)

None. A Tag Team at Bond II and III now adds its rider; the damage, the pips and the gauge cost are the numbers of part a. No assertion about a fight length or a win rate moved.

## Tests run (part b)

Browser tests ran one at a time, on the newest main (14ebf72 and its stamp commits) with part a already shipped. The failures listed under "Failures that were there before this build" above are unchanged.

| Test | Result |
|---|---|
| `node tools/b3-sim.js check` (group `tools/b3-check-v12h.js` section 6: every rider in a real Tag Team in both orders against the same fight without it) | 6324 checks, 0 fails |
| `python3 tools/b3_bonds_test.py` (Part E: the riders on screen) | all passed. The first run found four mistakes in the test, none in the game: a rider's own +10% of the gauge (pairs 2 and 10) is allowed after a spend; a rider status from the turn before was still on a family member at Bond I; and Rose gets one free Basic a round, so a second spend of Rose and Amy in the same round correctly gives none. The test now says so. |
| `python3 tools/b3_ledger_test.py` | all passed |
| `python3 tools/b3_pins_test.py` | all passed |
| `python3 tools/b3_migrate_test.py` | only "chapter 3: the bag, the coins and the flags are not touched", as on the commit before |
| `python3 tools/b3_test.py` sections s7 and s21 | pass |
| `python3 tools/smoke.py` | everything passes except "tags not bumped" for the files this build changes (`tools/ship.py` bumps them) and "night manifest FAIL": `tools/board_studio_test.py` and `tools/art-library/studiogen_test.py` are not in `tools/night/tests.json`. That second one is on `origin/main` (14ebf72) too and is not from this build. |
| Not run for part b | the layout test at six sizes, s4, s5, the story tests of chapters 5, 7 and 12: part b changes rules, not screens, and they run for the last part. |

## Part c (`v12bonds`): the 45 Super Tag Team auras

| Item | State |
|---|---|
| The auras | `data/b3-bond-aura.js` gives every row of `B3_BOND_FX` an `aura`: `cast` (and `cast3`), `st` (and `st3` at Bond III) and `rounds`. `b3BondFx` (engine/b3-bond.js) runs the cast, puts the statuses on the family or the monsters and pushes an `aura` beat (a gold AURA stamp on the spender and a message line: "<title>: the pair’s aura is up for N rounds."). |
| Statuses | `au<pair no><a for Bond I and II, c for Bond III><letter>`: 45 pairs x 2 sets, each a buff on the family (`aura:true`) or a debuff on the monsters, 2 rounds (3 where a Bond III on or off effect grows; pair 45's monster status lasts 1 turn). A status that lands shows a pill over the head that reads "AURA", "EXPOSED", "SHAKEN", "RESIST DOWN" or "DISABLED". The family cards draw no status icons in a fight (Details is off since deckfit2): a member's aura is read on the All details sheet a tap on her card opens ("<pair> Aura (2 rounds left)" and the printed effect); a monster's statuses are chips on its plate. |
| Bond I and II | One aura for both ranks (the spec prints one set of numbers for Bond I and II). |
| Bond III | The value the row prints where it prints one; where it prints none, half again as big (whole percent, ties to the even number: 15 to 22, 25 to 38, 35 to 52; a count of Pep or ticks the same way) and an on or off effect lasts 3 rounds (`r3`). A line the spec prints "for 2 rounds" at Bond III stays 2 rounds. |
| New rule pieces | Mod conditions `inFront`, `selfPipsBelow`, `afterAlly`, `tgtDrenchedOrBare`, `skillFlavorAny` (and `selfWhen` on a mod, so a condition that looks only at its holder counts for Speed too); flags `matchSpd`, `freezeBuffs`, `noPush`, `counterX2`, `ruckusHits2`, `noRowGuard`, `noCounterAct`, `noBuffAct`; status fields `reflectAll`, `pierceFlavors`, `extraHit`, `overheal`, `immune`, `onEnd`; hook fields `limit`, `limitKey`, `peeveHit`, `multiHit`, `answer:'thorns'`; the op `matchSpeed`. `engine/b3-bond-aura.js` holds the rules the old code did not have. |
| Checks | `tools/b3-check-v12h.js` section 7: every aura at Bond I, II and III in both orders (statuses, numbers, lengths, casts, the Bond III rule) and what each of the 45 does in a real fight against the same fight without it. I broke 20 aura rules on purpose, one at a time, and each was caught. `tools/b3_bonds_test.py` Part F: the auras on screen. |
| Not built in part c | No clip, Vibe object or animation was built, wired or reviewed. No line was added (no unused voice). No monster number moved. |

## My calls (part c), where the spec prints no number, no target or an unclear one

| Pair | Call | Why |
|---|---|---|
| all | A cast is the printed effect of the row (a heal, Toasty, a shield, a status on every monster) and runs once when the Super Tag Team is spent, before the aura statuses go on. Heals and shields use the game's own caps (a shield stops at 40% of Max HP). | The spec prints the effect in the same cell as the aura. |
| all | Where a row prints a Bond III value, it is used; where it prints none the number is half again as big and an on or off effect lasts 3 rounds. The Bond I and II value is the printed one. | The N-rule of section 0.5 (A Bond III aura with no printed Bond III value). |
| 2 | The chip is 15% of the hit, split into a Racket chip and a Razzle chip (7.5% each) on every hit of a multi-hit move; 22% at Bond III, 3 rounds. | The spec prints no size. |
| 4 | The counter is a light Clobber hit by the family member who was hit, once a round for each, on a melee hit; 3 rounds at Bond III. | The spec prints no power. |
| 5 | Both Pep refunds count against the 3-a-round refund cap; the Detonation refund is once a round for the whole family. | The spec says "within cap" and "1/round". |
| 8 | "Twice/round" at Bond III is two separate once-a-round shaves. | The spec prints no other reading. |
| 14 | The pull is held to the end of the actor's own turn (`next:true`), once a round for the whole family; a dodge and a crit share it. | Otherwise the turn's own end puts the unit back (the same as the riders). |
| 18 | "1/cast" at Bond I and II is one ward for each family member (the first fatal hit leaves them on 1 HP); at Bond III a second status gives a second ward, and the 10% heal comes with the +1 Pep as their turn starts. | The spec prints the counts. |
| 20 | The extra hit is X of what each hit of the Basic was (a Basic's power is split over its hits), and a Basic that already hit more than once still gets one extra hit. | The spec prints "an extra time at 35% power". |
| 23 | "+20% Attack" is +20% damage on Clobber and Racket moves only, because it is printed next to those moves. | The spec prints no other reading. |
| 25 | "Sizzle/Drench thorns" is: a monster that hits a family member is set Toasty and Drenched (once a round for each member). | The two flavors the thorns carry. |
| 32 | The counter-bite is one bite a round for the whole family, by whoever spent the combo (Boppy or Nara), at 1 x power (1.5 x at Bond III, which the spec prints). | The spec prints no Bond I and II power. |
| 38 | A Toasty set arcs Sizzle, a Drenched or Dazzled set arcs Razzle, each a share of what the move dealt, on the monsters beside the target. | "Razzle/Sizzle" in the spec; the Primes carry the flavors. |
| 43 | "+25% Composure damage (+1 pip on Pet Peeves)" is built as the +1 pip on a hit on a Pet Peeve (and any hit once an action at Bond III). The percent is not built: Composure is whole pips, nothing in the rules scales them. | **Open reading.** If the author meant a share of hits that shave a second pip, that is a one-line change in `A[43]` of `data/b3-bond-aura.js` and a new line in the rule check. |
| 44 | "Buffs do not tick down" freezes every buff on the family except the aura's own statuses, which do. | Otherwise the aura holds itself forever. |

## Numbers that moved (part c)

None. No assertion about a fight length or a win rate moved. A Super Tag Team now adds its cast and aura; the damage, the pips and the gauge are part a's numbers.

## Fixed in the old tests (part c)

| Test | What changed |
|---|---|
| `tools/b3-sim.js` | The two new files are in its `DATA` and `RULES` lists. |
| `tools/b3_bonds_test.py` | Part F added (the auras on screen). |

## Tests run (part c)

Browser tests ran one at a time on the newest main with parts a and b already shipped. The failures listed under "Failures that were there before this build" above are unchanged.

| Test | Result |
|---|---|
| `node tools/b3-sim.js check` (group `tools/b3-check-v12h.js`, section 7 is the auras) | 6333 checks, no failures. 20 deliberate breakages of the aura rules were each caught |
| `python3 tools/b3_bonds_test.py` (Parts A to F) | all passed. Part F spends Super Tag Team at Bond I, II and III in the Lab fight and checks the aura statuses on the family and the monsters, what the spend cast on the monsters, the aura beat, the heal or shield for pairs 3, 11, 18, 21, 22, 25, 30 and 44, the screen's status list, and that a tap on a family card opens her details with the aura, its rounds left and its effect |
| `python3 tools/b3_ledger_test.py`, `python3 tools/b3_pins_test.py` | all passed |
| `python3 tools/b3_migrate_test.py` | one line fails, "chapter 3: the bag, the coins and the flags are not touched", as on the commit before |
| `python3 tools/b3_test.py` s7 and s21 | passed |
| `python3 tools/b3_test.py` s4 | the same two failures as before ("the old Vibes overlay is still defined: ['B3V']", "tapping Tom should show his Vibes") |
| `python3 tools/b3_test.py` s5 | stops on a null `b3Entry()` read, as before |
| `python3 tools/b3_layout_test.py` (six sizes plus the rotated phone) | 222 lines, every one the Battle Lab clock text under 12.5 px (before too); no other line |
| `python3 tools/dashboard_test.py` | crashes at its Change page step ("waiting for locator #menu button Board"), after 132 checks pass; the same on the pushed part b commit (e4686ef), so it is not this build. Because it never reaches its real-board jump checks, I proved the new card's jump by hand: Take me there with `{fight:'new', i:39}` on the dashboard puts the game in NEW 40: TWO DOG-EARS with Tom, Grace, Rose and Boppy against Dog-Ear A and B, the pane header names the fight, no page errors |
| `node tools/guidegen/build_map.js` | runs (746 animations) and changes no file |
| `python3 tools/clip-audit/unused_voice.py` | the same two old items as before (`rose.sharing_caring`, one dialogue clip not in the harvest); no line was added |
| `python3 tools/smoke.py` (the full game test; this build changes engine files) | everything passes except "tags not bumped" (`tools/ship.py` bumps them) and "night manifest FAIL" for `tools/board_studio_test.py` and `tools/art-library/studiogen_test.py`, two tests added by other sessions that are on origin/main the same way |
| `python3 tools/ch5_b3_test.py` | stops at the Tardy Bell victory card, as before (8 checks pass) |
| `python3 tools/ch7_test.py` | stops at "staff door goes to the Stacks" and "5fic: battle won", as before (5 checks pass) |
| `python3 tools/ch12_b3_test.py` | 11 checks pass, up to the Gridlock Prime fight, which does not finish; I stopped it there, as the earlier handoffs did |
| Not run | `ch11_b3_test.py`, `ch14_b3_test.py`, `ch15_b3_test.py` (about 30 minutes each, no baseline recorded); `b3_test.py` s6 and s16 (they fail on the base) |

## Where the aura shows on screen

The fight screen's family cards never draw status icons (Details has been off since deckfit2, `b3Details()` is false), so there is no AURA pill on a card. What shows: a gold AURA stamp over the spender and a message line when the spend lands, a short pill over each head as a status lands (AURA on the family; EXPOSED, SHAKEN, RESIST DOWN or DISABLED on a monster), a chip on a monster's plate for each status it carries, and, on a tap on a family card, the details sheet with "<pair> Aura (N rounds left)" and the printed effect (screenshot `tools/shots/b3-bonds-aura.png`). Auras from different pairs stack when two Super Tag Teams land within 2 rounds of each other (the test sets the gauge to 100 each time to do it); I did not measure how often that can happen in real play. The only screen code part c added is the aura beat's stamp and message line in `b3Show` (`engine/b3-play.js`).
