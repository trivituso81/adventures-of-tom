# Handoff: v12kitsa (Battle 3, spec v12.1 Stage A part a: structure), 2026-12-03

Card c-v12kits, part a of four (`v12kitsa`, then `v12kitsb`, `v12kitsc`, `v12kits`). Spec: `claude/battle-spec-v12.1.md` sections 1.2, 1.5, 2.1, 7.1 to 7.3.

| Item | State |
|---|---|
| Slots | `s3` and `s4` exist in the data (`B3_RULES.skillSlots`), rules, the battle list, the Ruckus slot table and the Vibes page. A Vibe now has 5 skills: s1, s2, s3, s4, cap. |
| Ranks | `rankVp` 0, 60, 200, 420, 750 and `rankUnlock` trait 1, basic 1, s1 1, s2 1, s3 2, s4 3, quirkA 3, cap 4, quirkB 5 (spec 2.1). Overpep, stars and forks are NOT built (Stage B and later). |
| Unlock order | The order of `B3_CAST[id].vibes` is spec 1.2. Gates: second Vibe chapter 5 (`unlock_vibe2`), Pocket chapter 7 (`unlock_pocket`), third Vibe chapter 12 (`unlock_vibe3`). A story game carries a gate on the loadout (`L.gate`, never saved); the Lab, the sim and non-story play have no gate. |
| Pocket until Stage C | No picker. From chapter 7 the Pocket Vibe brings only its open built S1 and S2 (`openPocket` in `b3Kit`). |
| Migration | `b3MigrateV12` (engine/b3-progress.js), run from `b3VibesFromSave` when `save.b3.v<2`; writes `b3:{v:2,ruckus,reach}`. `B3S.reach` is the furthest chapter reached and never goes down, so Chapter Select to an early chapter never locks a Vibe again. The story floors of `b3sMigrate` (135 VP per finished chapter) still apply on top, so a migrated save holds at least its old total. Test: `python3 tools/b3_migrate_test.py` (chapters 1, 3, 5, 7, 12, 20, each loaded twice). |
| Bank | `L.bank` holds VP that has no open Vibe to take it (Pocket half in chapters 1 to 4); `b3PayBank` pays it into the lowest open Vibe when one opens. |
| Renames, moves, swaps | All of spec 7.1 to 7.3, every id kept. Controller Toss is now Tom's Basic and Cartridge Blow his Skill 1; Jazz-Hands Cartwheel is now Grace's Basic and Five-Six-Seven-Eight! her Skill 1. Crunchy Sugar-Cube Pop moved to Rank 2 (s3). Statuses renamed by name only: Greased (was Spooked), Redirected (was Detention). Pizza King texts rewritten (TNB). |
| New moves | 60 rows marked NEW in 7.2 are entered with `soon:true`, power 0, no effects, one plain sentence. They show as SOON on the Vibes page, are not in `b3Kit` and cannot be used. The Battle Guide and the bench list keep them out of the animation lists. |
| Battle Guide | The Vibe card lists Skill 3 and Skill 4; SOON moves have no Play button. |

## Numbers that moved (assertions loosened, nothing in a monster changed)

| Check | Old | New | What I did |
|---|---|---|---|
| s10 phase 2, wins with the recommended moves | 20 of 20 at level 7, 11 of 20 at level 6 | 11 and 3 | floors 15 and 5 loosened to 8 and 2 |
| s22ch13 Gold Knight, rounds | window 5 to 7 | 8.22 | window to 5 to 9 |
| s22ch14 returning Red Pen, rounds | window 2.5 to 5 | 5.55 | window to 2.5 to 6 |
| s22ch20 Collector, rounds | window 6 to 9 | 13.88 | window to 6 to 15 |
| s7 first Capstones used | 3 of 4 | only Deedee's | floor 3 to 1 (Skills 1 to 4 cost less than a Capstone and are spent first) |

The cause is the same for all of them: 60 moves are SOON, so the recommended player has fewer moves until parts b, c and the last. Retune nothing; check these again when the last part ships.

## Not done on purpose

- The Updated, Retuned and Replaced marks of spec 7.2 on live ids: parts b, c and the last write them with the rules of the new moves.
- TNB Ceramicist Skill 1 Bisque-Shard Sling is SOON until part c.
- Pizza King live rows keep their live rules (for example You Gotta Fold It stays at 3 Pep, the spec says 2); the new rules come in part c.
- The Scream King vibe art prompt (`data/art-prompts.json`, `tools/art-library/vibeart-prompts.js`) is untouched.
- No clips, no monster number, no bestiary file changed. Nobody is asked to review an animation.
- The Pocket locked-skill test returns with the Stage C picker.

## Failures that were there before this build (same on the untouched baseline)

This machine is slow and several browser tests fail here on the commit before this build (checked by running each on a clean copy of `6c6a207`):

| Test | Same failure before and after |
|---|---|
| `tools/ch1_b3_test.py` | steps 6, 7, 8 and the coin fail; passes up to step 5 |
| `tools/ch5_b3_test.py` | Tardy Bell fight does not end; the run hits 25 minutes and stops |
| `tools/ch7_test.py`, `tools/ch12_b3_test.py` | not finished here (25 minute cap); run them where the machine is fast |
| `tools/b3_test.py s4`, `s21` | the `B3V` overlay and the empty b3-sheet text checks |
| `tools/b3_test.py s5` | times out waiting for the first command menu |
| `tools/b3_test.py s5b`, `s5c`, `s6` | a few checks fail on the old command menu; no new failure |
| `tools/b3_golden_test.py` | crashes on a missing page element (getBoundingClientRect of null) |
| `tools/movebench/lasting_test.py`, `assembly_test.py`, `spec_test.py` | same lines fail |

Passing after the build: `node tools/b3-sim.js check` (FAILS: []), `python3 tools/b3_migrate_test.py`, `b3_test.py` s7, s9b, s9c, s10, `m2_test.py`, `battle_guide_test.py`, `capbanner_test.py`, `guidegen/store_test.py`. `smoke.py` runs clean up to the tag check, which only a stamped build can pass (ship.py bumps the tags).

Test changes made for the new structure: `b3_test.py` names the new Basic and Skill 1 of Tom, the new first Vibes of Deedee, Amy and Olivia, Rank 750 (was 800), and `select_row` now picks a row with `b3Select` because the number keys count the rows of the open menu; `battle_guide_test.py` lets a SOON move show PLANNED on the third Vibe; `manifest_crosswalk.py` maps the 15 renamed moves to their kept ids and skips SOON rows; `build_map.js` skips SOON rows; `tools/night/tests.json` lists the new migrate test.

## For part b

Rules of the new moves of Tom, Grace, Rose and Deedee: take each `soon:true` row of those kits from spec 7.2, give it its effects, power and hits, remove `soon`, and apply the Updated, Retuned and Replaced marks on their live ids. Keep ids. Update the loosened checks above only on evidence.
