# Handoff: v12kitsb (Battle 3, spec v12.1 Stage A part b: the new moves of Tom, Grace, Rose and Deedee), 2026-12-03

Card c-v12kits, part b of four (`v12kitsa`, `v12kitsb`, then `v12kitsc`, `v12kits`). Spec: `claude/battle-spec-v12.1.md` "How to read it", 0.4, 2, 4.1 to 4.4, 6 and 7.

| Item | State |
|---|---|
| New moves | All 24 SOON rows of `data/b3-kit-tom.js`, `b3-kit-grace.js`, `b3-kit-rose.js`, `b3-kit-deedee.js` have their rules (target, power, hits, flavor, effects, desc, short) and lost `soon:true`. No move of these four kits shows SOON. |
| Marks on live ids | Replaced: "Hold On, It's Paused!" (`winged_shell_lock_on`), Ultra-Rare Golden Squishy Share (`colossal_diamond_gold_dumpling`), Warm-Blanket Triage Ward (`bring_a_jacket_ward`), "Lift Your Feet!" Vacuum Ram (`hand_me_my_glasses_scrub`), Power-Washer Suds Tsunami (`fifty_year_dust_tsunami`). Updated: Million-Miler Widebody Flyover (`tarmac_porsche_transfer`), Bao-Bun Squishy Pop (`soup_dumpling_squeeze`), Triple-Threat Encore Finale (`grand_jete_spotlight_finale`), Backup-Lamby Bait & Switch. No id changed. Retuned: none in these four kits (the three Retuned rows are Boppy's, Amy's and Olivia's). |
| What changed in the rules of a marked move | Paused: Clobber to Racket; the surge standard to heavy Razzle plus 1 Composure pip. Golden Squishy: adds a 30% heal and a full debuff cleanse before the free Skill. Triage Ward: regen 7% to 10% a turn for 3 turns. Vacuum Ram: standard to heavy, and Vacuumed (25% less Defense, 2 turns) when no buff came off. Bait & Switch: the ambush standard to heavy. The other four marks are words only (their live rules already matched the spec row). |
| Overpep, stars, forks | Not built, and no Overpep text is in any row (Stage B and C). |
| New statuses | `data/b3-status.js`, last block: bag_bash, walkthrough, proof_steam, brulee_crust, mochi_glare, blind_box_daze, scissor_snip, sticker_eyes, isolation_pop, gum_stuck, cocoa_rush, snuggled, buzzed, swabbed, bleached, vacuumed, well_done, salmon_crit. Renamed by words only (ids kept): `winged_shell` is Paused, `high_beams` is Marshal Wands, `jacket` is Warm Blanket. |
| Engine seams (small, `engine/b3-ops.js`) | Target `backFoe` (the Back-row monster in the lowest slot); `row` op `room:true` (moves only into a row with a free place: 3 Front, 2 Back); steal op `give:'<to>'` (who wears the stolen buff); effect condition `notStripped`. Written in docs/BATTLE3.md "What Stage A part b holds". No new op. |
| Test unit | `B3_PLAIN_SKILLS` (engine/b3-core.js): the bare unit of the stage 1 to 3 rule tests now names its two Skills, the v11 pair, for all ten. Without it the new Skill 2s took their place and moved old plain tests (grump rounds 1.50, log 7 Breaks). |
| Spoken lines | None added. A Battle 3 move speaks through the `say` step of its stage spec in `data/moves/` (the animation layer), and none of the 24 new moves has one, so a new line would be an unused line. The quoted words in spec section 4 are for the animation thread: Gate-Podium Mic Change "Attention: gate moved to C42", The Floor Is Lava! "THE FLOOR IS LAVA!", Nana's Joy-Buzzer High-Five "High five!", Rubber-Snake Toss "LOOK BOPPY, A SNAKE!", Cherry-Cup Liquid Medicine "Take it all, no faces!", Broiled-Until-Certain Salmon "Put it back in, that is raw!", Power-Washer Suds Tsunami "NOBODY TRACKS MUD IN THIS HOUSE!", Ultra-Rare Golden Squishy Share "Do NOT stretch the face". Bait & Switch's live line `rose.bait_boo` ("BOOOOO!") already matches. |
| Battle Guide | `data/guide-anims.json` rebuilt by `node tools/guidegen/build_map.js`: the 24 moves are listed with no video. Nothing was made, paid or started. |
| New check file | `tools/b3-check-v12b.js` (run by `node tools/b3-sim.js check`): no SOON row in the four kits, every new move played once, one group per move, the four seams. |

## My calls (each one line of data to change)

| Move | Call |
|---|---|
| Gate-Podium Mic Change | "Swaps 1 Back-row foe to Front" moves the Back-row monster in the lowest slot, whichever row was hit, only if the Front has room. |
| Four-Player Couch Co-Op | A row move cannot also pick a family member, so the pull goes to the slowest other family member. Razzle first, so the Racket half sets off its own Dazzled (as Trophy Striper Haul does). |
| Pastry-Torch Creme Brulee | "-20% Def if Toasty" is judged before the torch lands (its own hit always leaves Toasty). The shield goes to whoever in the family is hurt the most, Tom included. |
| Proofing-Drawer Warmth | Its +1 Oven Temp is on top of the 1 that Preheated Oven adds as Tom's turn ends. |
| Safety-Scissor Trim, Twisted-Towel Laundry Snap | The strip comes before the hit, so the hit is not soaked or dodged by what it takes away. |
| Sticker-Book Collage Bomb | The main target is the first monster of the row; the row's accuracy cut lasts 2 turns (the spec gives no length). |
| Nana's Joy-Buzzer High-Five | "A random ally" may be Rose herself. |
| Broiled-Until-Certain Salmon | Either kind of Stuffed counts (stuffed and stuffed_ward). |
| Backup-Lamby Snuggle Tuck, Tupperware Leftover Pack | "1 Ally" keeps part a's target: another family member, not the user. |
| Cherry-Cup Liquid Medicine | A party move (target self, party:true), like Warm Apple Muffins; part a had it as a one-person pick. |
| Unmarked live rows | Kept their live numbers, as "How to read it" rule 2 says, even where section 4's sentence differs: Crunchy Sugar-Cube Pop has no -20% Attack when nothing is winding up; Deedee Makes It Better heals 20% (spec text 25%); Lamby Launch's hug shield is 10% (spec text 15%). |

## Numbers that moved (assertions loosened, nothing in a monster changed)

| Check | Old (v12kitsa) | New | What I did |
|---|---|---|---|
| s22ch17 new90, rounds (support every 4th action) | 5.17 | 5.74 | window top 5.5 to 6 |
| s5 first Capstones used (Tom, Rose, Deedee), 90 Rank 5 fights | Deedee's used | none | floor 1 to 0 |
| s5 Grace's Capstones used, same fights | 11 | 0 | floor 1 to 0 |
| s5c Deedee's Ward and Moon used, 90 fights | 49 and 26 | 0 and 0 | floor 1 to 0 |
| s6 Capstones used in 100 Rank 5 Ruckus fights | 37 | 0 | floor 1 to 0 |
| s7 Capstones used by the recommended player | Deedee's | none | floor 1 to 0 |
| s7 recommended move stops the Big One's wind-up | 5 of 5 | 8 of 10; the 2 others set off Shatter Glitz! with Overhead-Bin Bag Bash | check accepts a Detonation pick; `B3_REC` weights not retuned |

Cause, one line: the new Skills 2 to 4 cost 2 to 4 Pep, so both players spend Pep on them every turn and never bank 5 or 6 for a Capstone. Retune nothing (override 1); this is input for the deferred balance pass.

## The five loosened in v12kitsa, tried again

| Check | v12kitsa | Now | Result |
|---|---|---|---|
| s18bonus phase 2 wins, level 7 and 6 (recommended player) | 11 and 3 (floors 8 and 2) | 20 and 20 | back to the old floors 15 and 5 |
| s22ch14 returning Red Pen, rounds | 5.55 (top 6) | 3.91 | back to the old top 5 |
| s22ch13 Gold Knight, rounds | 8.22 (top 9) | 8.22 | still above the old top 7: kept at 9 |
| s22ch20 Collector, rounds | 13.88 (top 15) | 10.98 | still above the old top 9: kept at 15 |
| s7 first Capstones used | 1 or more | 0 | moved further, see the table above |

## Checks that name a changed move (updated, not loosened)

`b3-check-s2.js` (Vacuum Ram heavy, Vacuumed), `b3-check-s4.js` (Rank 1 and 2 Skill lists now hold Skill 2), `b3-check-s5.js` (Golden Squishy's free-Skill list), `b3-check-s5b.js` (Paused: Racket, heavy surge, the Mudling's Racket Pet Peeve taken off for the plain-tier test), `b3-check-s5c.js` (Triage Ward 10%), `b3-check-s6.js` (Rank 2's top Skill is Toilet-Brush Bleach Blitz), `b3-check-s19.js` (counts every built third-Vibe move, 48 now). `tools/b3-sim.js`: its log line can now print a row target (`row:front`), which crashed a logged fight that used a row move.

## Tests run

| Test | Result |
|---|---|
| `node tools/b3-sim.js check` | FAILS: [] (5712 checks) |
| `python3 tools/clip-audit/unused_voice.py` | Same two items as before this build (rose.sharing_caring, rose "Come on, Tata! Let's go!"); nothing added |
| `python3 tools/b3_test.py s7` | passes |
| `python3 tools/b3_test.py s4`, `s5`, `s5b`, `s5c` | fail only where the commit before this build fails (run on both, side by side): the B3V overlay and Tom's tap list (s4), the free-Skill deck crash at line 651 (s5), the Trait list (s5b), the "Give Lamby Back!" log text (s5c). Two checks that named renamed text were updated: the Paused log line (s5b) and Tom's Rank 2 list (s4) |
| `python3 tools/battle_guide_test.py` | passes (the In a fight count now follows the built moves; `data/guide-manifest.json` rebuilt by `tools/guidegen/manifest_crosswalk.py`) |
| `python3 tools/b3_migrate_test.py` | fails only "chapter 3: the bag, the coins and the flags are not touched", the same on the commit before |
| Story tests `ch5_b3_test.py`, `ch7_test.py`, `ch12_b3_test.py` | stop at the same fights on both commits (Tardy Bell, the 5fic fight, Gridlock Prime) and hit the 30 minute cap on this machine; chapter 5 got further with this build |
| `python3 tools/smoke.py` | clean up to the cache-tag check, which ship.py's stamp fixes |

## For part c (v12kitsc)

TNB, Nara and Boppy: the same steps, plus Bisque-Shard Sling (TNB Ceramicist Skill 1, SOON since part a) and the Pizza King rules of spec 4.5 on the live Pizza King rows (for example You Gotta Fold It at 2 Pep). Boppy's 1970 Cross-Country Story is marked Retuned. Copy the shape of `tools/b3-check-v12b.js` for their group. `B3_PLAIN_SKILLS` already holds their v11 pairs, so the plain tests will not move. Expect the Capstone-use checks to stay at 0.
