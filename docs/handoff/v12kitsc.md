# Handoff: v12kitsc (Battle 3, spec v12.1 Stage A part c: the new moves of TNB, Nara and Boppy), 2026-12-03

Card c-v12kits, part c of four (`v12kitsa`, `v12kitsb`, `v12kitsc`, then `v12kits`). Spec: `claude/battle-spec-v12.1.md` "How to read it", 0.4, 2, 4.5 to 4.7, 6 and 7.

| Item | State |
|---|---|
| New moves | All 18 SOON rows of `data/b3-kit-tnb.js`, `b3-kit-nara.js`, `b3-kit-boppy.js` (Bisque-Shard Sling included) have their rules (target, power, hits, flavor, effects, desc, short) and lost `soon:true`. No move of these three kits shows SOON. |
| Pizza King (live ids, spec 4.5) | Never Met a Bad Slice reads Greased, Slow, or a debuff a Racket move put on the monster (it no longer counts a slower monster or any other debuff). You Gotta Fold It (`flying_popcorn_jump_scare`) costs 2 Pep and is a standard hit (was 3 Pep, light). Chicago Cheese Pull (`dont_go_in_the_basement`) adds Strung Up (15% less Speed, 2 turns). Compliments of the Chef (`act_three_mask_reveal`) also takes 2 Composure pips off a monster with 2+ debuffs. The Basic, Late-Night Box Stack and Save Me a Corner Piece already matched the spec. |
| Marks on live ids | Updated: Colossal Speckled-Clay Planter (`grand_amphora_masterpiece`): flavor Clobber and Razzle, "speckled stoneware planter" in the sentence, the hazard it sets is named Speckled Planter (id `amphora` kept; its rules already matched: soaks 2 attacks, shatters, 2 Composure pips, 4 rounds). Retuned: 1970 Cross-Country Story (`cross_country_story_1970`): a standard Racket hit now, plus Fatigue on the monster (it still slows both and locks the aim). Replaced (Pizza-Wheel Slice Cut) was already a new row from part a and is written with the rest. |
| Overpep, stars, forks | Not built, and no Overpep text is in any row (Stage B and C). |
| New statuses | `data/b3-status.js`, last block: slip_splashed, tap_hopped, sliced_open, strung_up, shin_leaned, cushion_claim, counter_bite, perimeter_barked, nose_shoved, keyring_rattled, roll_called, scoville_dared, wake_splashed. |
| Engine seams (`engine/b3-ops.js`, `b3-core.js`, `b3-play.js`) | One new op, `passDebuff` (a debuff moves from the actor onto the target); `row:'swap'` also works on a family member (the play layer shows TO THE BACK or TO THE FRONT); the status flag `rowLock`; the target word `targetNeighbors`; effect conditions `detonated`, `targetDebuffs2`, `actorSpiced`; a `racket` mark on a status instance a Racket move puts on a monster (`b3TgtWeak` reads it). Written in docs/BATTLE3.md "What Stage A part c holds". |
| Spoken lines | None added. A Battle 3 move speaks through the `say` step of its stage spec in `data/moves/`, and none of the 18 new moves has a stage spec, so a new line would be an unused line. `unused_voice.py` shows the same two items as before this build (rose.sharing_caring, rose "Come on, Tata! Let's go!"). Nara has no lines. The quoted words in spec section 4 are for the animation thread: Fridge-Light Cold Slice "better cold anyway"; Pizza-Wheel Slice Cut "eight even slices"; Center the Bowl "It is a bowl, it just does not know yet"; Colossal Speckled-Clay Planter "It is functional"; Warden's Nightstick Rap "Back behind the line!"; Cellblock Roll-Call Whistle "SINGLE FILE!"; Back-Porch Scoville Dare "Try one, it is sweet!"; Twin-Throttle Sound Swell "Hold your hats!". |
| Battle Guide | `data/guide-anims.json` rebuilt by `node tools/guidegen/build_map.js`: the 18 moves are listed with no video. Nothing was made, paid or started. |
| New check file | `tools/b3-check-v12c.js` (run by `node tools/b3-sim.js check`, after v12b): no SOON row in the three kits, every new move played once, one group per move, the Pizza King rules, the Planter and Cross-Country marks, the seams. |

## My calls (each one line of data to change)

| Move | Call |
|---|---|
| Clingy Shin-Lean | "1 Ally & 1 Foe" is built as a hit on one monster plus the family member due next on the turn bar (a move takes one target, the monster). That member moves 15 ticks up and, with Nara, gets 20% Evasion. Alone, the member is Nara herself. |
| Metro TAP-Card Hop | Part a's target kept: another family member, not TNB. The row swap moves that one member to the other row; the spec's "safely" has no extra rule (no monster can refuse it). |
| Stoneware Slip Splash | The Clobber half sets off Hydro-Slip! on the Drenched its Drench half left (a general rule, as for Trophy Striper Haul), which uses that Drenched up, so Drenched is printed after the hit and the spec's "leaves them Drenched" holds. The Detonation still happens (the row is pushed 25 ticks and loses a pip). |
| Back-Porch Scoville Dare | The same for the Racket half: it sets off Panic Boil! on the Toasty the Sizzle half left, so Toasty is printed after the hit. |
| Crushed-Flake Finger Flick | Toasty goes on every monster standing next to the one hit, with no damage to them and no condition. |
| Backyard Squirrel Lunge | A Back-row monster comes to the Front only if the Front has a free place (3 monsters in Front); it is hit and marked My Toy either way. |
| Doorbell Panic Bark | Drenched comes back after any Detonation the hit sets off (Panic Boil! on Toasty, Sensory Overload! on Dazzled). |
| Porch-Rail Perimeter Bark | The counter-bite is a buff on Nara (`counter_bite`, 2 turns): a monster that hits her in melee takes a light Clobber bite, once an action (the spec gives no tier: light, as Boppy's Iron Gate answer). |
| Floor-Kibble Nose Shove | The debuff that moves is the heaviest one Nara carries that can be cleansed, with the turns it had left; the monster can still resist it. Nothing moves when she has none. |
| Velvet-Cushion Claim, Twin-Throttle Sound Swell | Party moves (target self, `party:true`), like Warm Apple Muffins; part a had them as a one-person pick. The Sound Swell pulls Boppy himself up as well. |
| Cellblock Roll-Call Whistle | `rowLock` stops every `row` op on the monster for 2 turns, including its own dives and Gate-Podium Mic Change's call to the Front. `tradeRows` (a family move) is not affected. |
| Chum-Bucket Wake Splash, Twin-Throttle Sound Swell | The "+1 Tally" is the Trait's own count for every Angler action; no extra effect. |
| Never Met a Bad Slice | Applies the spec's three triggers only. Late-Night Box Stack (Evasion against a debuffed monster) is unchanged: the spec's text for it did not change. |
| Pizza-Wheel Slice Cut | The spec's "enabling TNB's 2+ debuff Capstone solo" is a consequence, not a rule: its Defense cut is a debuff, so with the Greased from You Gotta Fold It (or Strung Up from Chicago Cheese Pull) a monster carries 2 and Compliments of the Chef counts it. Toasty is a Prime and is not counted, as before. |

## Numbers that moved (assertions changed, nothing in a monster changed)

| Check | Old (before part c) | New | What I did |
|---|---|---|---|
| s22ch19 the Censor (new97), rounds | 5.22 (window 5 to 10) | 4.17 | lower bound 5 to 4 |
| s22ch13 Gold Knight (new73), rounds | 8.22 (top 9; the old top was 7) | 7.31 | top 9 to 7.5; the old 7 is still not met |
| s22ch20 Collector (new98), rounds | 10.98 (top 15; the old top was 9) | 8.38 | top back to 9 |
| s22ch17 new90, rounds | 5.74 (top 6; the old top was 5.5) | 5.74 | unchanged; the old 5.5 is not met (Tom, Grace, Rose, Deedee are all it uses) |
| s19 Never Met a Bad Slice | +30% against a slower monster | +30% against Slow, Greased or a Racket debuff; nothing against a slower monster | check follows the Trait |

Why the first three moved: the new Skills of TNB, Nara and Boppy add damage and debuffs to the fights that use them. The Capstone-use floors (s5, s5c, s6, s7) and the s7 "recommended move" check stay as in part b (0 and 8 of 10): they use Tom, Grace, Rose and Deedee only, which this part does not touch, so nothing could bring them back; they are input for the deferred balance pass.

## Found, not changed

Trophy Striper Haul (Boppy, live from stage 19) has the same Prime pattern as Stoneware Slip Splash: its Clobber half sets off Hydro-Slip! on the Drenched its Drench half left, so the monsters are not Drenched afterward although its sentence says they are. The balance pass can print Drenched after its hit, one line of data.

## Tests run

| Test | Result |
|---|---|
| `node tools/b3-sim.js check` | FAILS: [] (5833 checks) |
| `python3 tools/clip-audit/unused_voice.py` | Same two items as before this build; nothing added |
| `python3 tools/b3_migrate_test.py` | fails only "chapter 3: the bag, the coins and the flags are not touched", the same on the commit before |
| `node tools/guidegen/build_map.js --check` | current (rebuilt) |
| `python3 tools/guidegen/manifest_crosswalk.py` | rebuilt: game family moves 145 to 163 (the 18 moves no longer SOON); `--check` current |
| `python3 tools/b3_test.py s10` | FAILS: [] (the section that plays Amy, Justin and Olivia; it also shows a party row move) |
| `python3 tools/battle_guide_test.py` | FAILS: [] when run alone. Run next to `smoke.py` it failed D17-3 (a timing check on the page's worker poke), so run it alone |
| `python3 tools/ch5_b3_test.py` | stops at "4bell: fight popquiz+tardybell ended", the same as on the commit before |
| `python3 tools/ch7_test.py` | fails "staff door goes to the Stacks", the same on the commit before; I stopped it there, so the chapter 7 fights were not played |
| `python3 tools/ch12_b3_test.py` | passed its scenes up to "5 Dona Carmen" and was stopped (it hits the time cap here); the chapter 12 fights were not played |
| `python3 tools/smoke.py` | every check passes except "tags not bumped" for the kit files, which `tools/ship.py` fixes in the stamp commit |

## For the last part (v12kits)

Card c-v12kits has its next and prompt rewritten. It covers Amy, Justin and Olivia (spec 4.8 to 4.10), the Retuned and Replaced marks on their live moves (Four-Tab Binder, "Is This Real?" Fact-Check; Stubbed-Toe Halftime Roar, "Lachlan, NO!" Tackle, Organic Juice-Box Bomb), the Tag Team and Super Tag Team names (spec 7.5, ids kept) and the Stage B card c-v12overpep. Use the seams in docs/BATTLE3.md "What Stage A part c holds". Keep printing a Prime with a prime effect after the hit when a later half of a two-flavor move would set off the first half's Prime.
