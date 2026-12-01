# Cozy Rosie redesign (Tom 2026-12-01, card c-cozyrosie1)

Tom (10:16): "Lamby and Backup Lamby (never called tattered lamby) need to appear in every move. only one move should focus on a blanket fort." Rules in force: one action per clip, the game draws anything that leaves her hand, the six clip picture rules in CLAUDE.md, the length limits (Basic 4 s, Skill 1 5 s, Skill 2 7 s, Capstone 10 s). Effects are unchanged; names and words changed in build cozyrosie1.

Hand chain for every Cozy move: Lamby (worn, well loved) in the NEAR hand, Backup Lamby (clean, brand new) in the FAR hand. One shared start picture: Rose holding both (not made yet; prop picture prompt `tools/art-library/prompts/hero-leftfacing-magenta-prop-v1.txt`).

| Move (id) | Name | Parts, in order | Second picture needed |
|---|---|---|---|
| pocket_pretzel_and_pat | Lamby Bop | 1 bop (at target, clip: bop once with Lamby); 2 home, raise Backup Lamby and squeeze once (clip); engine: "Baa!" bubble and a heart that flies to the most hurt ally, glow | no |
| tattered_lamby_boomerang | Lamby Launch | 1 throw (home, clip, ends empty near hand); engine: Lamby flies and stays stuck on the monster. Next turn: 2 run and tackle to grab him back (at target, clip, the two hits, words "Give Lamby back!"); 3 hug both (home, clip, the shield glow) | Rose with only Backup Lamby (end of the throw) |
| sofa_cushion_citadel | Fort Lamby | 1 set both lambs down and pat once (clip, ends empty-handed); engine: pillow fort around the family with both lambs on top as lookouts, shield glows | Rose empty-handed |
| kingdom_of_ten_thousand_blankets | Lamby Group Hug | 1 squeeze both to her chest (clip); 2 hold them out toward the family (clip); engine: lambs grow huge and hug the chosen ally, hearts and glow. Next turn: engine warm wave across every monster | no |

The main body clip's prompt of each move is in `data/guide-prompts.json` (rev 1). The other clips are written when the Build tab's Plan step exists (cards c-partsflow1 to 5).
