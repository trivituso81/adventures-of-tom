# Handoff: v12kits (Battle 3, spec v12.1 Stage A part d: the new moves of Amy, Justin and Olivia, and the rename), 2026-12-04

Card c-v12kits, the last part of Stage A (`v12kitsa`, `v12kitsb`, `v12kitsc`, then `v12kits`). Spec: `claude/battle-spec-v12.1.md` "How to read it", 0.4, 2, 4.8 to 4.10, 6 and 7 (7.5 included).

| Item | State |
|---|---|
| New moves | All 18 SOON rows of `data/b3-kit-amy.js`, `b3-kit-justin.js`, `b3-kit-olivia.js` have their rules (target, power, hits, flavor, effects, desc, short) and lost `soon:true`. No move of the six Vibes shows SOON now (36 of 36 built). |
| Marks on live ids | Retuned: Four-Tab Binder (`four_tab_binder`, light to standard, Defense -20% for 2 turns as Binder Slammed) and "Is This Real?" Fact-Check (`is_this_real_fact_check`, +35% per buff, inverts the heaviest buff, Exposed when none). Replaced: Stubbed-Toe Halftime Roar (`jumbotron_instant_replay`, capstone Racket, -25% Defense, 2 pips, 35% splash, replays half the last hit), "Lachlan, NO!" Tackle (`lachlan_no_tackle`), Organic Juice-Box Bomb (`cool_mist_humidifier`, words only; its status `cool_mist` is now named Juice Geyser). Every id is kept. |
| Overpep, stars, forks | Not built, and no Overpep text is in any row (Stage B and later). |
| Rename (spec 7.5) | Double Team is Tag Team and Family Ruckus is Super Tag Team in every name a player sees: the book's Combo bar, the log and banners, the deck, the Battle Guide pages and its Manifest panel, the Lab, the toasts and tips in the scenes, the VFX crest, the stage 2 words, the rules docs and the spec's own words (its 7.5 rename record keeps the old names on purpose). Every id and key is kept (`ruckus`, `family_ruckus`, `ruckus:double`, `ruckus:full`, `doubleTeamPower`, save fields). |
| New statuses | `data/b3-status.js`, last block: green_checked, meeting_circle, slam_circuit, purse_look, binder_slam, chalk_snapped, sawdusted, whistle_hurry, heckled, quoted, fact_exposed, rapid_bulletin, calendar_block, bowled_over, relay_momentum. |
| Engine seams (`engine/b3-ops.js`, `b3-play.js`, `b3-resolve.js`) | `row:'trade'` (a Front and a Back monster trade places), the `unmark` op (and its `unmark` beat), and the status flag `blockPush`. Written in docs/BATTLE3.md "What Stage A part d holds". |
| Spoken lines | None added. A Battle 3 move speaks through the `say` step of its stage spec in `data/moves/`, and none of the 18 new moves has a stage spec. `unused_voice.py` shows the same two items as before this build (rose.sharing_caring and rose "Come on, Tata! Let's go!"). |
| Battle Guide | `data/guide-anims.json` rebuilt by `node tools/guidegen/build_map.js`, `data/guide-manifest.json` by `tools/guidegen/manifest_crosswalk.py` (it now shows the new names for the two team moves; the pipeline manifests it reads keep the old words). Nothing was made, paid or started. |
| New check file | `tools/b3-check-v12d.js` (run by `node tools/b3-sim.js check`, after v12c): no SOON row in the three kits, a shape check of every new move, every new move played once, one group per move, the five marks, the three seams. 110 more checks (5833 after part c, 5943 now). |

## My calls (each one line of data to change)

| Move | Call |
|---|---|
| Green-Pen Checkmark | Green-Checked is 25% less Attack for 2 turns (the spec's "Attack" cut on a standard hit). |
| Morning-Meeting Circle | One status, Meeting Circle: 15% less Attack and 15% less Speed, plus the common Fatigue. |
| Resistance-Band Snap, Medicine-Ball Slam Circuit | Clobber hits with the common Slow, and 15% less Defense on the row. Both carry `counter:'reps'` so Amy's Reps also build from the Pocket; "+1 Rep" needs no extra effect (Reps build on every non-Basic action; precedent: part c's "+1 Tally"). |
| Third-Row Carpool Swap | The spec's "a Front and a Back member trade rows" is `tradeRows` on the `ally_pair` (the member picked and the lowest-HP other). If both stand in the same row, the swap changes nothing. Then the new `unmark` op takes every enemy Mark and Taunt off both, and each gets a 20% shield. |
| Purse-Wipe & Stern Look | Drench then Racket (no Detonation: Hydro-Slip! needs Clobber). Stern Look is 20% less Attack; strips 1 buff from each monster of the row. |
| Laser-Level Chalk Snap | Light Razzle then Clobber on the row. The Clobber half sets off Sensory Overload! on the Dazzled the Razzle half left (the general Prime rule), so the row is not left Dazzled; Chalk Snapped is 20% less Evasion and 15% more Crit taken. |
| Shop-Vac Sawdust Blast | Blind for 1 turn goes on the first monster only (`firstTarget`); Sawdusted (15% less Attack) goes on the whole row. |
| Zip-Tie Cable Bundle | The monster hit comes to the Front only if there is a free Front place (as Backyard Squirrel Lunge, part c), then Slow. |
| Work-Lamp Floodlight Sweep | The Razzle hit leaves Dazzled by itself; Wired is its own status; every Evasion buff on the row is stripped. |
| Two-Minute Warning Whistle | A party move on two family members (`ally_pair`): each moves 15 ticks up (`next`, so Justin himself counts when he is the pick) and gets Whistle Hurry (15% more Speed and Attack, 2 turns). |
| Bleacher Heckle Wave | Heckled is 20% less Defense; the row is pushed 10 ticks back. |
| On-The-Record Quote | Quoted is 20% less Attack and 15% less Defense for 2 turns. |
| Teleprompter Speed-Read | A move takes one target (the monsters), so "the family moves up" is Olivia and the family member due next, 20 ticks each. Rapid Bulletin is 15% less Speed on the row. |
| Color-Coded Calendar Block | 25% shield and Calendar Block on one family member (3 turns): it ends the next debuff aimed at them (`blockDebuff`) and the next push (`blockPush`, new), once. Carries `counter:'momprep'`. |
| "Lachlan, NO!" Tackle (Replaced) | Standard Clobber and Racket on the row, Bowled Over (20% less Attack, 2 turns), then one Front monster trades places with one Back monster (`row:'trade'`). Carries `counter:'momprep'`. |
| Jump-Rope Tripwire Sweep | Standard Clobber on the row, Slow, and the monsters' Stance (Guard Stance and its kind) ends. Carries `counter:'cadence'`. |
| Dutch-Rope Relay Pass | Heavy Clobber and Racket on one monster; the family member due next gets Relay Momentum (25% more Speed and Crit Rate, 2 turns). Carries `counter:'cadence'`. |
| Four-Tab Binder | The spec's Mix reward (1 pip, 2 on a Pet Peeve or Detonation, party +1 Pep) was already built in `engine/b3-ruckus.js`; only the tier, the Defense cut and the words changed. |
| Stubbed-Toe Halftime Roar | The splash is listed before the replay, so the replay's damage does not add to it. |
| Organic Juice-Box Bomb | Rules unchanged (Drenched on every monster, 25% less projectile and AoE damage for the family); words and status name only. |
| Rename, screens looked at | One screen of each place was opened and looked at: the Party page's Combos gauge (marks Tag Team and Super Tag Team, `tools/shots/v12kits-family.png`), the fight screen's deck and Combo bar in a Lab fight (`tools/shots/b3-s6.png`) and the Battle Guide's Super Tag Team rules page (`tools/shots/v12kits-guide.png`). "Full Family Ruckus" became "Full Super Tag Team" wherever a sentence needs to tell the 100% spend from the gauge; the deck row itself reads Super Tag Team. |
| Rename, left as it was | "RUCKUS" the bar and button label (`The RUCKUS bar (◀)` in `data/b3-story.js` tips, the Battle Guide's `ruckus` group key) is not one of the two names in 7.5 and was left; `Dual Ruckus` in the old comments too. |

## Numbers that moved (assertions changed, nothing in a monster changed)

The open ones of `docs/handoff/v12kitsc.md` first (I tried to bring each back to its old bound), then the new ones.

| Check | Before this build | After | What I did |
|---|---|---|---|
| s22ch13 Gold Knight (new73), rounds | 7.31 (top 7.5, old top 7) | 5.96 | Top back to its old 7. |
| s22ch20 Collector, rounds | 8.38 (top back at 9) | 8.22 | Nothing: inside 9, the old bound. |
| s22ch17 new90, rounds | 5.74 (top 6, old 5.5) | 5.74 | Unchanged by this build; the old 5.5 is still not met, the top stays 6. |
| s22ch19 Censor (new97), rounds | 4.17 (floor 4, old 5) | 3.90 | Floor 4 to 3.5 (the old 5 cannot be met: the new Amy, Justin and Olivia moves are real damage now). |
| s22ch14 Boppy's Gold Armor (new74), rounds | 6.13 (window 6 to 8) | 5.90 | Floor 6 to 5.5, new. |
| s10 "36 Skill rows" | 4 built, 2 SOON per Vibe | 6 built | The check now counts 6 built per Vibe. |
| Capstone-use floors in s5, s5c, s6, s7; s7 recommended move 8 of 10; s19 Never Met a Bad Slice | as v12kitsc left them | same | Not touched; none moved this build. |

What I found for the loosened ones: the simple player now has 18 more damage and control moves to pick from, so the fights where Amy, Justin or Olivia are in the party get shorter (the Censor's lab party has all three kits). Bringing the Censor and the Gold Armor back to their old floors would mean retuning a move's tier or a monster's number, which this build is not allowed to do.

## Quoted words for the animation thread (spec words, nothing recorded or wired)

`SNAP!` (Laser-Level Chalk Snap, the line pulled taut across the row), "Is This Real?" (the Fact-Check's name and its graphic), "Lachlan, NO!" (the Tackle's name; the spec writes it `LACHLAN, NO!` in the Trait text). No other new move has a spoken word in its spec row. A line needs a stage spec with a `say` step first (no unused voice).

## Tests run

| Test | Result |
|---|---|
| `node tools/b3-sim.js check` | 5943 checks, FAILS: [] |
| `python3 tools/b3_migrate_test.py` | FAILS: [] |
| `python3 tools/battle_guide_test.py` | FAILS: [] |
| `python3 tools/guide_manifest_test.py` | one failure, the same one as on the commit before: "every game family move has a manifest entry" (60 moves have no pipeline manifest entry; the crosswalk output is rebuilt) |
| `node tools/guidegen/build_map.js`, `python3 tools/guidegen/manifest_crosswalk.py` | rebuilt |
| `python3 tools/clip-audit/unused_voice.py` | the same two items as before this build |
| `python3 tools/board_check.py` | board ok |
| `python3 tools/smoke.py` | every check passes except the tag check ("tags not bumped"), which only a stamped build passes: `ship.py` bumps the tags in the same push |
| `python3 tools/ch5_b3_test.py` | the same stall as on the commit before: the Tardy Bell fight does not end (4bell, 4a, 4b, 4c, 5 fail after it) |
| `python3 tools/ch7_test.py` | "staff door goes to the Stacks" and "5fic: battle won" fail; both fail the same way on the untouched commit (checked on a clean copy of HEAD) |
| `python3 tools/ch12_b3_test.py` | passes up to the Gridlock Prime fight, which does not finish inside the 25 minute cap (exit 124), as before; the Run With Us, Mommy! toast check now looks for "Full Super Tag Team" and passes |
| `python3 tools/b3_test.py s6` | the same old command menu checks fail as before; its frames show the deck's two gold rows reading Tag Team and Super Tag Team |
| `python3 tools/movebench/*` | not run: only comments and test labels changed there |

## Found, not changed

- `tools/guide_manifest_test.py` "every game family move has a manifest entry" fails on the commit before this build too. It is a count of moves with no pipeline manifest entry, and every part of Stage A added moves it does not list. A real fix is a decision about whether the check still means anything (the pipeline was purged in c-partsflow1).
- Browser tests that failed on the commit before (`docs/handoff/v12kitsa.md`) are not re-listed here.
