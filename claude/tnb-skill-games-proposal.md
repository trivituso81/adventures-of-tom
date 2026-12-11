# TNB's third Vibe: Frisbee Golfer in place of Pizza King (proposal, 2026-12-11)

Revision b (12-11 09:51): Skill 4 is Cribbage Deal, not Frisbee Roller, on Tom's note. Nothing else changed.

Status: PROPOSAL. Nothing here is in the game or in the locked spec (claude/battle-spec-v12.1.md section 4.5) until Tom says go. Card c-tnbgames1; Tom's answer on t-tnbgames-go; the build is c-tnbgames2.

Tom (12-11 09:21): "pottery and long board should remain but the third vibe pizza should be replaced with something skill games related - mainly frisbee golf, but also regular gold, and also highlight cribbage. the archetype can shift from one move set to another if you feel that his skill games vibe doesnt transpose cleanly from the pizza vibe"

## 1. The calls made

| # | Call | Why |
|---|---|---|
| 1 | Ceramicist and Longboarder keep every rule and number. | Fact: nothing in either reads Greased or any Pizza King move. The three roles do not overlap: Ceramicist shields and heals (Support), Longboarder moves the turn bar and rescues (Tempo), the new Vibe aims and finishes (Striker). Tom's 12-03 override defers all balance numbers until after the script rewrite. |
| 2 | The third Vibe stays the Striker. | Aiming games are damage. No Lean moves between sets. |
| 3 | Pizza King's job (weaken the monster with debuffs, then punish it) does NOT carry over. | Greasing a monster and stretching its debuffs has nothing to do with frisbee golf, golf or cribbage. The new job is: line a monster up, keep score, finish it. The debuff job leaves TNB; his other Vibes already slow, blind and lower Defense. |
| 4 | Frisbee golf is 3 of the 6 moves (Basic, Skill 1, Capstone). Cribbage is 2 moves (Skill 2, Skill 4), the Trait (the counter on his portrait all fight) and a Quirk. Golf is 1 move. | Tom (12-11 09:51): "needs one more cribbage move instead of a frisbee move. but keep frisbee as basic and capstone". Skill 4 changed from Frisbee Roller to Cribbage Deal, with the same rule, so the games alternate down the list and Frisbee Tee-Off still sets up Round with Jojo. Golf is kept to one move with a club because Bobby's planned second Vibe is Weekend Golfer (card c-bobby-kit). |
| 5 | The Capstone is Round with Jojo. | Tom asked (11-06) for a TNB move dedicated to Jojo, a frisbee golf move. The old battle has one (`round_with_jojo`); the v12.1 kit lost it. |
| 6 | Flavors are Clobber (the disc, the ball) and Racket (the chains, the count, "Fore"). No Prime of its own. | These two flavors set off all three Primes his other Vibes leave: Toasty (Bisque-Shard Sling, Kiln Firing), Drenched (Slip Splash), Dazzled (Kickturn Spray, Baxter Hill). The new Vibe is the one that sets off what the other two set up. |
| 7 | Every number is at or below Pizza King's. | Fact (data/b3-foes-ch12.js to ch20.js, 28 monster entries): Racket is a Pet Peeve on 17 and Clobber on 16, the two most common; they are Resisted on 2 and 5. A Clobber and Racket Striker hits weak spots more often than Pizza King did, so nothing is raised. |
| 8 | The Vibe keeps its id `tnb_scream`. | Saves hold Vibe Points by id. Same reason the id survived horror to pizza. |

## 2. The Vibe

- **Name:** Frisbee Golfer (Vibe 3, unlocked chapter 12, id `tnb_scream`)
- **Role and Lean:** Sure-Shot Setter and Finisher (`Striker`: +15% Attack)
- **Subtitles:** `Friendly Round` -> `Sunday Regular` -> `Beat Jojo Once ★` (from Jojo's line in the loft: "He calls it a friendly round. I call it a round.")
- **Counter: Pegs (0 to 6), shown as a cribbage board on his portrait.**
- **Trait `Pegging Along` (cribbage):** TNB keeps score on a cribbage board. Each move of his that lands pegs 1. Setting off a Detonation pegs 1 more. Each Peg makes his hits 5% stronger (30% at 6). With a full board his hits also take 1 more Composure pip. Pegs last the whole fight and are cleared if he is knocked out. (Pizza King's Trait was +30% and +1 pip against a debuffed monster.)
- **Quirk A `Muggins` (cribbage, Rank 3):** in cribbage, muggins is taking the points the other player missed. When a monster's attack misses a family member, TNB pegs 2 and gets 1 Pep. Once a round. (Replaces Late-Night Box Stack, +20% Evasion against debuffed monsters.)
- **Quirk B `Snack at Every Hole` (Rank 5):** when TNB knocks out a monster or Breaks its Composure he gets 2 Pep back. Once a round. (The same rule as Save Me a Corner Piece, renamed. From Jojo: "Eighteen holes. He stops for a snack at every one.")
- **New status `Lined Up` (2 turns):** the next hit any family member lands on this monster is a sure critical hit. Then the mark is gone. (Replaces Greased.)

| Slot | Move | Game | Cost and flavor | Target | Length | What it does | Overpep (+2 Pep) | Draft line (TNB never shouts) |
|---|---|---|---|---|---|---|---|---|
| Basic | `Chain-Rattle Putt` | Frisbee golf | 0 Pep (+2), Racket | 1 monster | 4 s | Flicks a putter disc into a chain basket at the monster's feet: light Racket hit. On a monster at or below 30% HP it is a sure critical hit (a tap-in). | none (a Basic) | "Par 2!" (Tom 12-11 10:23) |
| Skill 1 (R1) | `Frisbee Tee-Off` | Frisbee golf | 2 Pep, Clobber | 1 monster | 5 s | A long, flat drive: standard Clobber hit, and the monster is Lined Up. | 4 Pep: the mark is good for the next 2 hits. | "It's gonna be a hole in one." (Tom 12-11 10:23) |
| Skill 2 (R1) | `Fifteen-Two` | Cribbage | 3 Pep, Racket | 1 monster | 5 s | Lays a cribbage hand on the board and counts it out loud. Three counts, three hits, standard power in total. Each count that lands pegs 1. | 5 Pep: counts the crib too. The three counts land on a whole row. | "Fifteen two, fifteen four, and a pair is six." |
| Skill 3 (R2) | `Fore!` | Golf | 4 Pep, Clobber and Racket | All monsters | 7 s | Drives a golf ball that bounces off every monster, and says the warning late: standard hit on all. The family ducks: +15% Evasion for 2 turns (`Heads Up`). | 6 Pep: heavy hit in place of standard. | "...Fore." |
| Skill 4 (R3) | `Cribbage Deal` | Cribbage | 4 Pep, Clobber | 1 row | 7 s | Deals six cards fast and low across a row; they land face up at the monsters' feet: heavy Clobber hit, and every monster it hits is Lined Up. | 6 Pep: deals to both rows. | "Six each. No peeking." |
| Capstone (R4) | `Round with Jojo` | Frisbee golf | 6 Pep, Clobber and Racket | 1 monster | 1.5 s banner, 10 s | The screen becomes the Sunday course. Jojo holds the scorecard. One throw, the whole fairway, into the chains: heavy hit (tier heavy, 1.6, as Compliments of the Chef) that ignores shields and Guard Stance. On a Lined Up monster it also takes 2 Composure pips (the mark makes it a critical hit). | none (a Capstone) | "Write that one down, Jojo." |

**Rank 5 forks**

| Skill | Path A | Path B |
|---|---|---|
| Frisbee Tee-Off | Tailwind: Quick Tempo (Base Recovery 15 lower) | Breaker Edge |
| Fifteen-Two | One for His Nobs: a fourth count (one more hit of the same size, one more Peg) | Pep Spark |
| Fore! | Wide Reach | Lingering Effect (Heads Up lasts 1 more turn) |
| Cribbage Deal | Tempo Shove | Heavy Impact |

## 3. How it plays

1. Tee-Off (2 Pep) lines a monster up. The next hit on it, from anyone, crits.
2. Every landed move pegs. Fifteen-Two fills half the board at once. Detonations and monster misses (Muggins) fill it faster.
3. A full board is +30% and a pip per hit, the same size as Pizza King's Trait, but earned by playing and kept, not put on one monster.
4. Round with Jojo on a Lined Up monster is the finisher: the same 1.5 times and 2 pips Compliments of the Chef gave on a monster with 2 debuffs.
5. With Longboarder skills in the Pocket: Kickturn Spray leaves a row Dazzled and Cribbage Deal sets all of it off; Waymo Tailgate Rescue blinds every monster and each miss is a Muggins.

## 4. Pizza King against Frisbee Golfer, slot by slot

| Slot | Pizza King | Frisbee Golfer | Kept | Changed |
|---|---|---|---|---|
| Trait | +30%, +1 pip on a debuffed monster | Pegs: up to +30%, +1 pip at a full board | The size | Earned by score, not by debuffs |
| Basic | Light Razzle, Dazzled | Light Racket, sure crit at 30% HP or less | Light, 0 Pep | No Prime; a finisher's Basic |
| Skill 1 | 2 Pep standard Racket, Greased | 2 Pep standard Clobber, Lined Up | Cost, tier, one mark | The mark helps the family hit, not the monster miss |
| Skill 2 | 3 Pep standard Sizzle and Clobber, Toasty, -20% Defense | 3 Pep standard Racket in 3 hits, 3 Pegs | Cost, tier | No debuff |
| Skill 3 | 4 Pep standard Racket on all, -15% Speed, pull an ally 20 | 4 Pep standard Clobber and Racket on all, family +15% Evasion | Cost, tier, target | The rider |
| Skill 4 | 4 Pep heavy Sizzle and Clobber on a row, debuffs +1 turn | 4 Pep heavy Clobber on a row, Lined Up | Cost, tier, target | The rider |
| Capstone | 6 Pep heavy Racket, 1.5 times and -2 pips on 2 debuffs | 6 Pep heavy Clobber and Racket, ignores shields and Guard Stance, -2 pips and a crit on Lined Up | Cost, tier 1.6, the 1.5 times and 2 pips | The condition |
| Quirk A | +20% Evasion against debuffed monsters | A monster's miss pegs 2 and gives 1 Pep | An Evasion theme | From defence to score |
| Quirk B | KO or Break: +2 Pep | The same | Everything | The name |

## 5. What else the swap touches (for the build, after go)

| Thing | Change |
|---|---|
| Greased (`spooked`), Strung Up, Eight Even Slices | Deleted with their rules (`tgtWeak`, the remembered Racket debuffs, `attackerFast`). Spec 2.6 loses the Greased row and Mental loses Greased. Only Pizza King used them. |
| New rule pieces | The counter `pegs` (a mod `per` counter, not spent), the status `lined_up` (a rider that gives the next family hit a crit and is used up), `heads_up` (+15% Evasion), a listener on the `dodge` and Blind miss events for Muggins, a `tgtBelow` crit on the Basic. `ignoreGuard`, `hits:3`, `foe_row` and the KO and Break refund exist. |
| Combos (spec 5.2a) | TNB's third Vibe Object changes from Blistering Brick-Oven Pizza to a frisbee golf disc. No pair's rider or aura reads a Pizza King status. |
| Battle Guide, move files, forks, Overpep rows, pictures | The six Pizza King entries are replaced (data/moves/, data/guide-*.json, data/b3-forks.js, data/b3-overpep.js, data/move-specs.js). |
| Vibe icon and emblem | A new Frisbee Golfer picture through the Art Library (Tom's Generate and Approve). |
| Animations | The six Pizza King moves in claude/studio/tnb-keyframe-brief.md (fcs, ygf, pwc, ccp, bpt, cot) are dead. Card t-keyframes-tnb now says to skip them. Six new brief entries are written after go. |
| The old battle (chapters 5 to 10) | Its move Frisbee Golf (`round_with_jojo`, line "Hey, Jojo! Catch!") is not touched. |
| Ceramicist | Nothing. One naming guard: no new move "skips" a thing, because Bisque-Shard Sling skips a tile. |
| Longboarder | Nothing. No Car, No Tickets (the first Dazzled Detonation cracks Defense) is easier to reach with the new Vibe, and it is once per monster, so no number changes. |
| Bobby's kit (c-bobby-kit) | Told on its card: TNB has one golf move, `Fore!`; Bobby's Weekend Golfer should not reuse it. |

## 6. Not decided here

- The six spoken lines are drafts. The kit rows carry `line:null` today, as every TNB move does; lines are written and tagged on the animation thread.
- Beat sheets, keyframes and prices for the six moves (claude/studio/polish-loop.md): after go.
- Balance numbers against the bestiary: deferred with the rest (Tom, 12-03).
