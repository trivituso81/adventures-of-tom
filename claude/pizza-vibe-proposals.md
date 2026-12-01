# TNB's pizza Vibe: three proposals to replace Scream King (2026-11-30)

Tom (11-30 16:14): "TNB wants to redo his horror themed vibe into a pizza themed vibe. we can keep the battle effects and vibe paradigm the same, but replacing the names, descriptions and animations to fit this theme. he enjoys making his own pizza, dominoes for a quick cheap bite, pizzana for fancy pizza, chicago style vs new york style pizzas, and anything else you can think of for this pizza them. propose 3 sets of abilities that each have a different take on how we can shape the abilities for this vibe."

Status: Tom picked Set B, funnier version (11-30 16:55: "no idea how these animations will actually work in the game, but OK"). Nothing in the game changed yet. Card c-pizzavibe builds it from claude/pizzavibe-build.md, which holds every exact word.

## What stays the same (facts, from data/b3-kit-tnb.js)

Ids in code keep their old names. Every number, target, cost, damage flavor and rule below stays exactly as it is.

| Slot | Name today | What it does (unchanged) |
|---|---|---|
| Basic (free) | Flashlight Under Chin | One light hit on one monster. Leaves it Dazzled. |
| Skill 1 (3 Pep) | Flying Popcorn Jump-Scare | One light hit on one monster. For 2 turns its next hit misses 30% more and does 30% less, and a faster or Airborne family member always crits it (the status called Spooked today). |
| Skill 2 (4 Pep) | "Don't Go In The Basement!" | One standard hit on every monster. The next family member due to act moves 20 ticks up the turn bar. |
| Capstone (6 Pep) | Act-Three Mask Reveal | One heavy hit on one monster. 50% more on a monster carrying 2 or more debuffs. |
| Trait | "Don't Look Behind You" | TNB hits 30% harder and takes 1 more Composure pip if the monster carries a debuff or is slower than he is. |
| Quirk A | Forty-Seven Rewatches | 20% more Evasion against a monster that carries a debuff. |
| Quirk B | Sequel Hook | A knock-out or a Composure Break by TNB gives him 2 Pep back (once a round). |
| Vibe name and rank titles | Scream King: Popcorn Tosser, Slasher Scholar, Untouchable Final Boy | |
| Status name | Spooked | The debuff Skill 1 puts on. Only this Vibe uses it. |

## How the pizza is matched to the moves

The match is by what each move does, not by the order Tom listed things.

| Slot | What the move needs from its picture |
|---|---|
| Basic | Something bright or in the eyes (it leaves the monster Dazzled). Small and quick: it is free and used every turn. |
| Skill 1 | Something that leaves one monster clumsy for 2 turns (it misses more and hits weaker). |
| Skill 2 | Something loud that reaches every monster, and a reason for the next family member to hurry up. |
| Capstone | The biggest, most expensive thing, and it should be bigger when the monster already has 2 or more debuffs on it. |

## Set A: Homemade (pizza night at home)

Theme: TNB makes his own pizza. The four moves are the four steps of making one, in order: flour, dough, oven, finished pie. Vibe name: Pizza Night.

| Slot | New name | What the move does (unchanged) | What you see, in order |
|---|---|---|---|
| Basic | Flour Clap | One light hit on one monster. Leaves it Dazzled. | 1. He claps his floury hands once in front of the monster. 2. A white cloud of flour puffs into its face. |
| Skill 1 | Dough Toss | One light hit on one monster. For 2 turns its next hit misses 30% more and does 30% less, and a faster or Airborne family member always crits it. | 1. He spins a round of dough on his fingertips. 2. He tosses it. 3. It lands on the monster's head and hangs over its eyes. |
| Skill 2 | Oven Timer | One standard hit on every monster. The next family member due to act moves 20 ticks up the turn bar. | 1. He holds up a kitchen timer. 2. It goes off with a huge DING that shakes every monster. 3. The next family member hurries forward because the pizza is ready. |
| Capstone | Fully Loaded | One heavy hit on one monster. 50% more on a monster carrying 2 or more debuffs. | 1. He pulls a finished pizza out on a long wooden peel (the flat paddle that goes in the oven). 2. He swings the peel over his head. 3. He brings the pizza down flat on the monster. On a monster with 2 or more debuffs the pizza is piled high with toppings. |
| Trait | Strike While It's Hot | Hits 30% harder and takes 1 more Composure pip if the monster carries a debuff or is slower than he is. | |
| Quirk A | Hot Pan Reflexes | 20% more Evasion against a monster that carries a debuff. | |
| Quirk B | Leftovers | A knock-out or a Composure Break gives him 2 Pep back (once a round). | |
| Rank titles | Dough Stretcher, Sauce Boss, Home Oven Hero | | |
| Status name | Dough Face (was Spooked) | | |

## Set B: Pizza Tour, funnier version (Tom leans this way; recommended)

Tom (11-30 16:38): "i like set b but can we make it funnier?" Kept: the four pizzas, their order (cheap to fancy by Pep cost), every effect. Changed: the names and the gag in each move. Each row now has one joke, and it is in what you see, because these moves have no spoken lines. The first version of this set is in git history (build pizzavibe-plan).

Vibe name: Pizza King (a title for the person, like every other Vibe name; changed 12-01 from a pun name Tom rejected).

| Slot | New name | Which pizza | What the move does (unchanged) | What you see, in order | The joke |
|---|---|---|---|---|---|
| Basic | Still Counts as Dinner | Domino's | One light hit on one monster. Leaves it Dazzled. | 1. He holds a delivery box up to the monster. 2. He lifts the lid slowly, like it holds treasure. 3. A golden glow lights up the monster's face and it stares. | The cheapest pizza gets the grandest reveal. |
| Skill 1 | You Gotta Fold It | New York slice | One light hit on one monster. For 2 turns its next hit misses 30% more and does 30% less, and a faster or Airborne family member always crits it. | 1. He holds up a slice bigger than his head. 2. He folds it in half and slaps the monster with it. 3. Orange grease runs out of the tip into a puddle under the monster, and it slips around in it. | The grease is the weapon. |
| Skill 2 | Chicago Cheese Pull | Chicago deep dish | One standard hit on every monster. The next family member due to act moves 20 ticks up the turn bar. | 1. He lifts one thick slice out of a deep dish pizza. 2. The cheese stretches and will not break, so he keeps backing up. 3. The cheese snaps back with a loud twang and whips across every monster. 4. The other end of the cheese is stuck to the next family member and tugs them forward. | The cheese pull is a real pull: it pulls the next family member up the turn bar. |
| Capstone | Compliments of the Chef | Pizzana | One heavy hit on one monster. 50% more on a monster carrying 2 or more debuffs. | 1. He carries a beautiful pizza out on one raised hand, the way he carries plates at the restaurant. 2. He holds it out and the monster leans in to smell it. 3. He pushes the whole pizza into its face. 4. He gives a small polite bow. With 2 or more debuffs, the pizza is twice as wide. | The fanciest pizza in the game is used as a pie in the face, with perfect manners. |
| Trait | The Usual | Hits 30% harder and takes 1 more Composure pip if the monster carries a debuff or is slower than he is. | | | |
| Quirk A | Eats While Walking | 20% more Evasion against a monster that carries a debuff. | | | |
| Quirk B | Tenth One's Free | A knock-out or a Composure Break gives him 2 Pep back (once a round). | | | |
| Rank titles | Has a Coupon, Has a Guy, Has a Reservation | | | | |
| Status name | Greased (was Spooked) | | | | |

Tom (11-30 16:51) on the first funnier version: "2 shouldnt be about the pan but rather the pizza. the capstone isnt really that fun or funny and its about the pepper instead of the pizza?" Only those two rows changed (build board-pizzarows): Skill 2 was Technically a Casserole (a heavy pan dropped), the Capstone was Say When (a pepper mill). Both are now about the pizza itself.

Calls made in this version:
- Chicago Cheese Pull takes no side in the Chicago against New York argument.
- One held thing per video still holds: the box, the New York slice, the deep dish slice, the Pizzana pizza. The grease, the stretching cheese and the tug on the next family member are Battle Guide effects.

### How each move is put together (Set B, for the build and for Tom's video making)

A battle video shows TNB alone on a flat background. The monster and the rest of the family are never in it. So each move is two parts: the video (his own motion, one thing in his hand) and effects the game lays on top in the Battle Guide's Move Workbench.

| Move | The video (TNB only) | Effects on top | How hard |
|---|---|---|---|
| Still Counts as Dinner | Holds a box out, lifts the lid slowly, holds the pose. | Gold glow from the box, flash on the monster. | Easy. |
| You Gotta Fold It | Holds up a big slice, folds it, one slapping swing. | Grease drip, puddle under the monster, the hit. | Easy. |
| Compliments of the Chef | Carries a whole pizza on one raised palm, draws the arm back, pushes the pizza forward at face height, small bow. The pizza stays in his hand. | A pizza splat on the monster's face, the hit. | Easy. |
| Chicago Cheese Pull | Holds one thick slice in both hands, pulls it apart so the cheese stretches between his hands, then thrusts both hands forward. Feet stay planted. | The cheese string whipping across the monsters, the tug on the next family member (the game moves them on the turn bar and the field). | Medium: the stretch is in the video now, so the effect only has to carry the snap. |

## Set C: Toppings (what goes on it)

Theme: every move is one thing you put on a pizza, and that thing does to the monster what it does to a person. Cheese in the eyes, pepper makes it sneeze, garlic clears the room. Vibe name: The Works.

| Slot | New name | What the move does (unchanged) | What you see, in order |
|---|---|---|---|
| Basic | Parmesan Shake | One light hit on one monster. Leaves it Dazzled. | 1. He holds up a parmesan shaker. 2. He shakes it twice over the monster. 3. A sparkly cloud of cheese lands in its eyes. |
| Skill 1 | Red Pepper Flakes | One light hit on one monster. For 2 turns its next hit misses 30% more and does 30% less, and a faster or Airborne family member always crits it. | 1. He flicks a pinch of red pepper flakes at the monster. 2. The monster does one giant sneeze. It keeps sniffling for 2 turns. |
| Skill 2 | Extra Garlic | One standard hit on every monster. The next family member due to act moves 20 ticks up the turn bar. | 1. He eats a garlic knot. 2. He breathes out one long loud "HAAAH" across every monster. 3. The next family member moves up fast to get out of the way. |
| Capstone | The Works | One heavy hit on one monster. 50% more on a monster carrying 2 or more debuffs. | 1. He holds one plain slice flat on his palm. 2. Toppings rain down onto it until it is a tall pile. 3. He pushes the whole pile into the monster. On a monster with 2 or more debuffs the pile is twice as tall. |
| Trait | Extra Cheese | Hits 30% harder and takes 1 more Composure pip if the monster carries a debuff or is slower than he is. | |
| Quirk A | Hands Off My Slice | 20% more Evasion against a monster that carries a debuff. | |
| Quirk B | One More Slice | A knock-out or a Composure Break gives him 2 Pep back (once a round). | |
| Rank titles | Plain Cheese, Half and Half, The Works | | |
| Status name | Sneezy (was Spooked) | | |

## Recommendation and calls made

- Recommended: Set B. Reason: it is the only set that uses all four things Tom named (Domino's, New York, Chicago, Pizzana), the cheap to fancy order matches the Pep cost, and the Capstone uses TNB's real server job. The funnier version also fixes its weakest row: the next family member now moves up because the cheese pull tugs them.
- Set A has the best Skill 2 (the DING is the noise and the reason to hurry). Set C has the tightest fit of picture to effect on every row (cheese in the eyes is Dazzled, the sneeze is the missing).
- Sets can be mixed: any row can be swapped for the same row of another set.
- Chicago against New York shows as Skill 1 and Skill 2 sitting side by side in Set B. No move says which one TNB thinks is better, because nobody has told a session which side he is on. The moves have no spoken lines today and none are added.
- Domino's and Pizzana are named in the move descriptions. The pizza boxes and plates in the videos are plain, with no logo: video models garble lettering.
- Each move holds one thing in his hand (the One held prop rule): the box, the slice, the pan, the plate, the shaker, the timer, the peel. Flour clouds, glow, steam, grease, the sneeze, the garlic breath, the silver dome and the falling toppings are Battle Guide effects on top of the video.
- Damage flavors stay (Basic Razzle, the rest Racket), so every picture above was chosen to be bright (Basic) or loud (the rest).
- His other two Vibes (Ceramicist, Longboarder) are untouched. Horror leaves his battle kit only; nothing in the story changes.

## What the build changes (for the session on c-pizzavibe)

1. Names, short lines and descriptions in data/b3-kit-tnb.js (Vibe name, subtitles, trait, basic, three skills, two quirks) and the name of the status `spooked` in data/b3-status.js. Effects, numbers and ids untouched. Write the in-game descriptions as plain sentences. Comments updated; grep for every old name and leave none (demo/, Battle 2 files and the frozen spec files in claude/ are history and stay).
2. The four rows of data/guide-manifest.json (tnb-sk-basic, tnb-sk-s1, tnb-sk-s2, tnb-sk-cap): name, motion and effects words.
3. Four new body video prompts in the BOOP_APPROVED pattern (three parts, each thing once, one held prop), put where the Battle Guide's Make another reads them, replacing the old four moves' prompts and job rows. Start no video run: Tom curates every animation himself in the Battle Guide (11-26).
4. Retire any open board card about a video of the old four Scream King moves.
5. One Tom animations card that names the four moves to make in ADMIN > BATTLE GUIDE.
6. Tests: node tools/b3-sim.js check, python3 tools/b3_test.py, python3 tools/battle_guide_test.py, python3 tools/smoke.py (the kit file is loaded by the game).
