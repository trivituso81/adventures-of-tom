# Chapter 6: the fresh reviewer's verdicts (card c-ch6write)

A separate reviewer agent with fresh context judged every candidate in claude/ch6-candidates.md (round 1) and the rewrites (round 2). Round 2's candidates are at the end of this file. A last single-slot check picked 12.4 A ("I fell asleep around forty.").

## Round 1 (independent reviewer, 2026-12-02)

Read in full before judging: story-line-rules.md (1 to 16), tom-line-edits.md, story-benchmark.md, voice-digest.md, story-engine-capabilities.md, story-ch02-draft4.md, story-ch03-draft1.md, story-ch06-pitches.md, ch6-candidates.md, old-ch6-lines.txt. Also checked for facts: story-ch04.md, story-ch05.md, story-thread.md (what the player has heard about the hole, the hat coin, the award).

## Counts
| Verdict | Count | Slots |
|---|---|---|
| PICK | 58 | (12 of them with a wording fix, marked *) |
| REJECT ALL | 5 | 1.2, 5.4, 10.4, 11.1, 12.1 |
| CUT SLOT | 11 | 2.6, 7.6, 8.7, 8.8, 9.2, 9.4, 10.1, 10.2, 12.2, 12.3, 12.4 |
| Total slots | 74 | Lines after this pass: 58 picks + 5 rewrites = 63 (target 60 to 75) |

How I applied "never copy" (so the next round can predict it): a candidate is rejected when its point or joke is the same as an old chapter 6 line and the wording overlaps (example: 5.4, the stick insisting it is a stick, is old line 54 reworded). A line that shares only an unavoidable plot fact or a common idiom ("get him back", "one slice") and makes a new joke or does a plain job is not a copy; each of those is flagged "borderline" below so you can overrule me.

## Facts I checked that change verdicts
| Fact | Source | Effect |
|---|---|---|
| The player has heard "a little round hole" (ch4 Tom, ch5 Tom), never "dent" (ch3lessons removed it). "Dent" is only the story-thread's word | story-ch04.md, story-ch05.md, story-line-rules.md Known orphans | Any spoken "dent" breaks rule 12 (the family's word is "hole") |
| Tom never says "babe" in chapters 2 to 5. It is TNB's word | grep of ch2 to ch5 | 1.2 C and 10.4 A are off-voice |
| TNB's coin is his award: the megaphone gave it to him for "best costumes" (ch4); it has a cowboy hat on it | story-ch04.md | 9.7 B and 10.3 C are correct |
| "It's a gumball machine!" is Rose's line in story-thread.md (canon), not only an old chapter 6 line | story-thread.md line 22 | 11.3 is not rejected for copying |
| Ch5: "I've been telling you on the phone for weeks!" | story-ch05.md | "a MONTH" (9.6 A) is plausible; confirm against the timeline |
| The pitch says nobody speaks from the click until the color is back, and bans every gag from the old chapter | story-ch06-pitches.md | 9.2 (a proclamation cut off by the shrink, old lines 105 to 106) is cut |

## Verdicts, slot by slot

### Scene 1. Tom's kitchen
| Slot | Verdict | Reason |
|---|---|---|
| 1.1 | PICK A | Plain, warm, and "new house" sets up 1.3's "He moved out". Borderline copy: same idea as old 128 ("I made him a bigger home"), different words and a new joke. B implies the gift is for the starter instead of Tom (whole-show rule: no banter that one cares about something more than the other). C: "threw Bready a crock" reads as throwing it (rule 6), and "Name on it" restates the action (rule 7) |
| 1.2 | REJECT ALL | All three reword old 129 ("You made him a crock! It has his name on it.") and restate the painted name the player sees (rule 7). A greets TNB after reacting (Tom's Sal edit: answer the person in front of you first; rule 9). C opens with "Babe" (TNB's word). Needs: Tom wants to say hello with energy first (rule 9), then delight in what TNB made, in his own words, aimed at TNB or the crock (not its name), then notice Bready is not in it, so 1.3 answers him. C's last beat, "...Why is it empty?", is the right turn |
| 1.3 | PICK A | The pitch's joke in four words, TNB understatement. Stops at the first laugh. B stretches it (benchmark: stop at the first laugh) and says "Out the window" before the footprints are shown. C is a wry button |
| 1.4 | PICK B* | "That is NOT a fair trade" is a clear, concrete joke aimed at the thief. Fix: delete "Excuse me, whoever you are." (rule 15: excuse me only to someone who can hear it; chapter 2's one to an object was cut). Carry the shock in the voice tag on the first sentence. A restates the screen ("Those are FEET", rule 7). C's "I'm going to need that to not be the deal" is clumsy and spends the chapter's "Okay. So." |
| 1.5 | PICK B* | Fix: delete "Little feet, an acorn, some fur on the screen." (rule 7 recap). Leaves "Babe, we got robbed by a squirrel.", a TNB understatement. A's "fluffy tail on the screen" is unclear (window screen or TV screen?) and not shown (rule 6). C uses up Bernadette and "she was right" before scenes 2 and 3 can |
| 1.6 | PICK A | One plain transition line saying where they go (rule 8). B carries two jobs. C's "Nobody puts Bready Mercury out a window" is a film reference plus a tag joke on a functional line (rule 8) |

### Scene 2. 2nd Avenue
| Slot | Verdict | Reason |
|---|---|---|
| 2.1 | PICK A* | Olivia's own move (three fast questions), no copy. Fix: delete "When?" (it never gets an answer; whole-show rule: a question always gets an answer). B rewords old 21 (truck, keys, tennis balls) and "Here's the headline" names her own trade (rule 2). C copies "Tom, thank goodness" (old 20) and the old list |
| 2.2 | PICK C | Answers both of 2.1's remaining questions ("what" and "acorn"); "sourdough starter" is clear to a first-time listener |
| 2.3 | PICK A | Plain setup. B gives the punchline away before the name ("I hate my source"). C's "Unconfirmed" collides with 2.5 |
| 2.4 | PICK A | Shortest straight line. Note: Tom feeds a setup question twice in the chapter (2.4, 5.9). That is the limit |
| 2.5 | PICK A | The joke works on first hearing: whoever Bernadette is, Olivia does not trust her, and 3.1 proves it. B and C are wry buttons (benchmark) |
| 2.6 | CUT SLOT | Rules 7 and 8: 1.6 already says they are grabbing Nara and the action line hands her over. A and B reword old 20 ("Can you take her? ... She hasn't slept since Sunday"). C is generic (any character could say it) |

### Scene 3. Old Oak Park, the picnic tables
| Slot | Verdict | Reason |
|---|---|---|
| 3.1 | PICK B | The sharpest Bernadette: blames the victim, digs at his house, one clear image ("like a drive-through"), and "your house" teaches a first-time listener that 3468 is Tom's house number. Bonus: an open window with no food served is exactly the Chairman's complaint in 7.4. A and C are fine insults but weaker, and A spends the shoes |
| 3.2 | PICK C | "Please don't say it." pre-empts her, politely, and 3.3 A says it anyway. That pair is the scene's best exchange. A and B make Tom say she was right himself, which leaves 3.3 nothing to do |
| 3.3 | PICK A | She says it at once ("I know I was right"), then moves them to the tables (job). B names her own trait ("I'm always right", rule 2). C spends the shoes and clothes dig needed for 4.4 |
| 3.4 | PICK C | Shock first ("Oh no"), exact adjective, then the image in short pieces with "Headfirst" as the laugh. B rewords old 37 to 38 (bathtub to hot tub, halfway into the basket). A reuses chapter 2's "Big. No, sorry. TAXI big." device. Borderline copy: C describes the same picture as old 37 to 38, in new words. This fragment shape is now used; do not use it again in the chapter (see 7.1, 9.6) |
| 3.5 | PICK A* | "Rule four. No flash photography in the park." is the chapter's one Neighborhood Watch rule, character-based, and lands on the burnt flashbulb Tom pockets next. Fix: delete "six in the morning," (echo of old 36, "Sunday, 6:12 in the morning") and delete the last sentence "Somebody broke rule four." (said twice). Reads: "Sunday, one big flash. Rule four. No flash photography in the park." B rewords old 36 (one flash, no thunder, squirrels giving orders). C's "birthday party" needs the streamers to be read off the screen (rule 6) and the squirrels are not big yet |
| 3.6 | PICK A | The pitch's joke, three words, TNB understatement. C rewords old 40 ("She doesn't know what to do with it", verbatim). B explains the gag (rule 16) |

### Scene 4. Splitting up
| Slot | Verdict | Reason |
|---|---|---|
| 4.1 | PICK C | "I'll supervise" is Bernadette in two words, and it makes 4.4 logical: she was never going to walk. A and B reword old 34's list of the three lookout spots |
| 4.2 | PICK C* | "It covers California" is a real joke from Deedee's chapter 3 rule, and works without chapter 3. Fix: "Twos." becomes "We go in twos." (a first-time listener hears "Twos" as nothing; rule 6). A and B are plain and correct but flat |
| 4.3 | PICK B | "She counts" puts Nara in the rule in this scene, which chapter 3's carry list asks for. A and C are the same line with less in it |
| 4.4 | PICK C | Clothes plus property value, delivered like a neighborhood announcement: her voice exactly. Watch: "property value" may pass over a nine year old, but adults get it. A and B are weaker; B spends the shoes for nothing |

### Scene 5. The three lookouts
| Slot | Verdict | Reason |
|---|---|---|
| 5.1 | PICK B* | The only one that does not reword old 49 ("Get off the stage! This is OUR playground!"); A and C do. "Boring!" sets up Tom's answer. Fix: delete "Bring back the swings!" (implies the swings are gone; nothing shows that; rule 6) |
| 5.2 | PICK B | Polite fury at a monster, one stressed word, answers "Boring!" exactly. This is the chapter's one "Excuse me". A spends "Okay. So." on a line that is not a request. C conflates Rose's scare BOO with a heckle (rule 6) |
| 5.3 | PICK A | The heckler ignores him and boos louder: the gag's last beat (rule 16). B narrates; C adds a word |
| 5.4 | REJECT ALL | All three are old 54 ("You didn't see me. I'm a stick. Sticks don't talk.") reworded: A "Just a stick", B "Nobody here. Just a regular stick", C "I'm a stick. Sticks don't...". A also repeats the old spy blurting "the Chairman" (old 56 to 58). Needs: the Twig Spy wants to keep watching without being caught, in short concrete monster words, by some other cover than "I'm a stick"; the binoculars stay in sight so 5.5 C and 5.6 A still work |
| 5.5 | PICK C | A compliment, not an accusation: TNB admiring the gear, which gives the stick something to defend. B copies old 55 ("That stick has binoculars.") and A rewords it. Borderline: C still notices the binoculars, but the joke shape is new |
| 5.6 | PICK A | Best button of the three, concrete, no explaining. B adds a jab; C is fine but weaker |
| 5.7 | PICK A | Long mumbling makes TNB's translation of it funnier |
| 5.8 | PICK B | "He's real clear about that" (clear while mumbling) is the joke. A and C copy old 62 and 82 ("Winter is coming", also an adult TV reference). Borderline: "Those are his sandwiches" shares three words with old 61 ("Those are somebody's sandwiches") with the opposite meaning; not a reword |
| 5.9 | PICK A | Plain feed that 5.10 answers best |
| 5.10 | PICK A | States his job plainly, so a first-time listener has it ("I wait tables"), then a concrete punch. C needs the player to know he waits tables (rule 6) |

### Scene 6. The Old Oak
| Slot | Verdict | Reason |
|---|---|---|
| 6.1 | PICK A* | The chapter's one oddly specific compliment, aimed at Nara, a clear image. Fix: delete "fearless," (brave and fearless say the same thing; nothing said twice). B rewords old 78 ("Very brave. ... a lot of chicken"). C's "I'll make a reservation" for a dog makes no sense (rule 6) and keeps the old chicken reward |

### Scene 7. The top of the Oak: Chairman Cheeks
| Slot | Verdict | Reason |
|---|---|---|
| 7.1 | PICK A* | Tom cares about Bready first, then the paw. Fix: "a squirrel the size of a mailbox" becomes "a giant squirrel" (old 80: "That squirrel is as big as a mailbox"). C copies old 80's opening word for word. B repeats 3.4's fragment shape ("That is a GIGANTIC squirrel. In a tie.") |
| 7.2 | PICK A | A squirrel who runs meetings, and it puts Tom "not on the agenda", which 7.3 answers. B rewords old 81 ("ORDER... Who let a DOG"). C's "Sit down. Not the dog." is unclear (rule 6) |
| 7.3 | PICK A | The chapter's one "Okay. So." formal request, aimed at the boss, and it answers "not on the agenda". C says "hoard" before the Chairman has (rule 6). B is fine but plain |
| 7.4 | PICK A* | Concrete, lonely, a squirrel's grammar. Fix: delete the second "Six years," (said twice). B's "shut the window on me" fights scene 1's open window; C's "the fence" is unexplained |
| 7.5 | PICK A | TNB sides with the villain because Tom's bread smells that good: caring, not dismissive. B and C are wry buttons |
| 7.6 | CUT SLOT | Rule 7: 7.4 and 7.5 already say why he took the jar. All three copy old 84 and 82 ("never runs out", "You feed it, it grows ... hoard", "Winter is coming") |
| 7.7 | PICK A | Tom's canon DEFEND line (project instructions). The overlap with old 88 is the catchphrase itself, not a copy. B spends a second "Okay. So." Needs an action line before it (see Flags), or it reads as Tom telling TNB "no touching" |

### Scene 8. After the fight
| Slot | Verdict | Reason |
|---|---|---|
| 8.1 | PICK C | "You threw me bread" pays off 7.4's "nobody ever throws out one crumb". B copies old 86 ("Nobody shares with a squirrel"). A rewords old 89 ("You shared with me. Three times."). Needs a hitting-win version (see Flags) |
| 8.2 | PICK A | Generous Tom, which makes "The whole loaf" funny. C's fragment terms echo old 91's shape ("Saturdays. On my back fence. One slice.") |
| 8.3 | PICK A | The pitch's joke |
| 8.4 | PICK A | Holds at one slice and sweetens it. Borderline: "One slice." is in old 91; it is the only way to say the deal |
| 8.5 | PICK A | The dazed echo is the last beat; stop there (rule 16) |
| 8.6 | PICK A* | Concrete and funny reunion; one line is the scene's payoff. Fix: "Hello" becomes "Hi" (old 92 opens "Hello, Bready Mercury"). B reuses "brave" from 6.1. C: you do not bathe a starter (rule 6) |
| 8.7 | CUT SLOT | Rule 8: the job is done (deal made, jar back) and the action shows Nara will not let go. A rewords old 97 ("The dog has my coin") |
| 8.8 | CUT SLOT | Goes with 8.7. C rewords old 96 ("Let her carry it, babe") and its logic is wrong (Nara rode the bucket for the family, not the Chairman). B explains Nara (rule 16). A is fine alone but answers a cut line |

### Scene 9. THE DISCOVERY
| Slot | Verdict | Reason |
|---|---|---|
| 9.1 | PICK B | "Underhand" is Tom's exact detail on a tiny thing. C rewords old 102 ("One throw. A very small one."). A explains the close-up to the dog (rule 7). Borderline: "One throw" is two common words also in old 102 |
| 9.2 | CUT SLOT | The pitch's own rule: nobody speaks from the click until the color is back. The gag itself, a happy proclamation cut off by the shrink, is old 105 to 106; B rewords old 105 ("By order of the Chairman ... the greatest"). A's "med..." could be medal or medic (rule 6). The shrink is supported art and plays silent |
| 9.3 | PICK A | After a silence, the understatement lands. C is a stock phrase any character could say. Borderline: old 115 is "The dog did it."; A is a different shape (an understatement, not an answer to a question) |
| 9.4 | CUT SLOT | Rule 7: the player just watched the coin roll in and the block break. A rewords old 111 to 112, B rewords old 103 ("It fits exactly"), C rewords old 151 ("Every coin goes back into the little round hole"). Put a silent page for Tom ("...", supported) here, so 9.3 and 9.5 are not two TNB boxes in a row |
| 9.5 | PICK C | TNB asks; Tom gets to realize it himself, which is the joke of 9.6. A hands him the answer |
| 9.6 | PICK A | Body report with a stressed word: Tom laughing at himself. B rewords old 117 ("carrying the answer"). C repeats 3.4's fragment shape. Borderline: shares "lemon ... in my pocket" with old 116, but the joke (how long) is new. Confirm "a MONTH" against the timeline |
| 9.7 | PICK B | "My award" is the true name of his coin (ch4) and sets up what it costs him in scene 10. A and C reword old 116 ("And I have a hat") |
| 9.8 | PICK A | Plain transition by places, sets up the text. B and C reword old 121 ("Then the lemon, then the hat. And then I'm calling my mother"). Borderline: A keeps old 121's three-step shape, which a transition list can hardly avoid. "Griffith Park" is the chapter 2 map name, so it stands |

### Scene 10. On purpose
| Slot | Verdict | Reason |
|---|---|---|
| 10.1 | CUT SLOT | Rule 7: the action shows it worked, and Nara's face is the laugh. A rewords old 138 ("It worked on purpose!"). B is a mild wry button (benchmark). C keeps count of what the player saw |
| 10.2 | CUT SLOT | Rule 8: a callback after the job is done; chapter 2's precedent is to end on Nara's action. All three reword old 140 ("Goodnight, sir. I'm still coming up for a nap on Sunday") |
| 10.3 | PICK C | The award's real name plus one homey detail (TNB's small thing). A rewords old 142 ("My first award"). B rewords old 146 ("the only award you ever won") |
| 10.4 | REJECT ALL | A and B reword old 143 ("You don't have to use it. We could look for another way."). A also has Tom say "Babe". C's "We'll find another coin" contradicts what the chapter just showed: each block takes its own coin (rule 6, facts). Needs: Tom wants TNB to keep the only thing he ever won and offers to carry the cost himself, in one concrete detail of his own (B's tabs are the right kind of detail; its "keep it / other ways" frame is the old line) |
| 10.5 | PICK A | "Leave a hat hanging" works as sound and as sense (the hat is literally hanging in the air), and TNB leaves the pun alone. C: "check it out" sounds like "look at it" (rule 6). B explains |

### Scene 11. Long Island, that evening
| Slot | Verdict | Reason |
|---|---|---|
| 11.1 | REJECT ALL | All three recap the rule the player has watched three times (rule 7). A rewords old 151 almost line for line; B copies "Nara figured it out" (old 151); C keeps "in its own block" (old 151). A and C say "dent", which no player has heard (rule 12: the family's word is "hole", chapters 4 and 5). Needs: Tom, excited, sends the family to their blocks with their coins, right now, short; it may name the hole, not explain the rule |
| 11.2 | PICK A | Functional, Deedee, no tag joke on a functional line (rule 8). C adds a Boppy tag. Note: labelled "(text)" but Deedee is with the family; make it speech |
| 11.3 | PICK A | Canon line (story-thread) plus a real six year old's question (rule 11). B and C are fine but A is the laugh |
| 11.4 | PICK A* | Fix: keep only "Catch and release!" and delete "Took me three weeks, but I released him." (the three weeks is a fact nobody gave the player; rule 6). Short tall claim, then the puncture. B rewords old 159's "Best thing I ever caught". C runs long |
| 11.5 | PICK C* | The cleanest puncture of the pair rule (he claims, she corrects). Fix: "you have to catch one to release one" becomes "you have to catch him to release him" ("one" makes Boppy a man who catches nothing, his Never rule). B is inaccurate (he tapped the coin with the rod) |
| 11.6 | PICK B | Physical, scoreboard, "my brother" is Amy's word. C has Amy say "Tata" (only the girls do) and claims a win she cannot know. A sets up a text that would then restate it |

### Scene 12. Tom's kitchen, night
| Slot | Verdict | Reason |
|---|---|---|
| 12.1 | REJECT ALL | C copies old 131 word for word ("I love watching you open the kiln"). A and B open the old ending's kiln-day exchange (old 128 to 132). All three are about Tom being away, which the pitch itself rules out ("No line about missing things") and touches Tom's Never (how he feels about two homes). Needs: one line from Tom to TNB as Bready goes into the crock, delight in what TNB made, the payoff of the rewritten 1.2. If it asks something, TNB answers in one line |
| 12.2 | CUT SLOT | The kiln-day exchange (12.2 to 12.4) is old 128 to 132 beat for beat (when it came out, I was elsewhere, next one I'll wait / save me the next one) |
| 12.3 | CUT SLOT | Same, and "I was on a plane / over Ohio / at Amy's school" is the missing-it theme |
| 12.4 | CUT SLOT | Same; 12.4 A and C reword old 132 ("I almost waited ... save me the next one") |
| 12.5 | PICK C | Short, sounds nine, and relays Amy's spin (three becomes "won") instead of restating the count Amy said in 11.6. A and B restate it (rule 7) |
| 12.6 | PICK A | Answers "won" with a tie. Tom knows they had three blocks because he sent them |
| 12.7 | PICK A | Amy invents a rule to win, and it is even true (Long Island's blocks are chapters 1, 3 and 5). B is false in a way the listener cannot know (Los Angeles had the bigger blocks). C is random. This is the last spoken line; then end on Nara's action |

## Flags

### Action lines that need art or engine work not in story-engine-capabilities.md (NEW ART)
| Scene | Action | Why |
|---|---|---|
| 1 | Crock with painted name, spilled flour, tiny footprints, acorn on the sill, open window | New prop art / room variant |
| 2 | Olivia hands over the leash, Nara pulls Tom down the street | Held prop and custom pet animation. A plain walk (Nara runs ahead, they follow) is free |
| 3 | Grey circle, picnic tables, streamers, hot-tub block with basket and squirrel | New painted variant (expected) |
| 3 | Nara charges, barks, play bow, sits and looks back | Custom pet animations. Also breaks Nara's Never: a play bow is friendly to another animal. Charge, bark, then sit and look back keeps the joke |
| 3 | Tom picks up the burnt flashbulb and pockets it | Probably the existing item pick-up staging; verify |
| 4 | Nara leans on TNB; Bernadette sits and uncaps her pen | Lean is a listed new frame; sit with pen is a held prop |
| 5 | Peanut rolls out of the sandbox with faces popping out | Monster entrance animation |
| 5 | After each fight Nara digs, dirt flies, she comes up with items and a knock scrap | Pet animation, environmental effect, item props. The knock scrap is the only way the player learns the knock: it needs a readable close-up (a close-up screen exists for coins and blocks; a paper close-up is new art) or Tom knocking on a tree will not make sense (rule 6) |
| 6 | Tom tugs the rope, Nara gets in the bucket, it sinks, the ladder unrolls, Nara jumps out and leans | Held prop, environment animation, pet animation |
| 7 | Chairman drops onto the pile and puts a paw on the jar | Boss entrance and a paw pose |
| 8 | Tom lifts the jar; Nara digs in the hoard throwing tennis balls, comes up with the coin in her mouth | Held prop, pet animation |
| 9 | Nara jumps on the bench, drops the coin, backs up, barks | Pet animation (ch2 listed these as new frames) |
| 9 | Coin rolls along the groove, tick, tick, tick | Rolling animation; can be done as two close-ups (supported) |
| 9 | Gold cracks, the block falls apart, pieces fade, the ring of color | Environmental effect; the Block Break Lab (index.html?go=block-break-lab) may already cover it: verify |
| 9 | Squirrel finishes its dive and pops out with a sandwich; the ribbon drops; two ordinary squirrels run up the Oak | Custom animation, prop, new small sprites. The Chairman and lookouts shrinking back is supported |
| 10 | Nara catches the lemon in the air, makes a face, drops it on Tom's shoe; the hill closes its eyes; the hat drops onto its stand | Pet animation (catch is listed), environmental effect, prop. Also watch Nara's fetch bit (once a chapter): scene 9 is it; the lemon catch is close |
| 11 | Dragonfly flies off; Boppy taps the coin with his rod; the fish finishes its jump with a splash; Amy catches the kickball; the sneaker lands | Held props, custom animations, effect |
| 12 | TNB pours Bready into the crock; Nara asleep across Tom's feet | "A mug tipping" is listed as unsupported; pet pose |

### Lines that do not answer the line before
| Where | Problem | Fix |
|---|---|---|
| 7.5 to 7.7 | With 7.6 cut, "No touching, please." follows TNB's line and can sound aimed at TNB | Add an action line before it: the Chairman pulls the jar closer (check the boss sheet has a pose for it, else NEW ART) |
| 9.3 to 9.5 | With 9.4 cut, two TNB boxes in a row | A silent page for Tom ("...") between them |
| 2.1 | "When?" never answered | Fixed by deleting it |
| 11.2 | Labelled a text, but Deedee is standing with the family | Make it speech |
| End of 12 | The pitch ends on Nara; the candidates have no closing action after 12.7 | Write the closing Nara action |

### Hitting-win version
8.1 ("You threw me bread") assumes a Kindness win by sharing. Chapters 3 and 4 wrote what plays if the player wins by hitting; chapter 6 needs the same note. Also confirm the Kindness action in this fight is bread, or the line is wrong.

### Scenes that run past their job (before this pass)
| Scene | What ran long | After this pass |
|---|---|---|
| 2 | Olivia handing Nara over after Tom already said they would grab her | Cut (2.6) |
| 7 | The Chairman explaining the theft twice | Cut (7.6) |
| 8 | A dispute over the coin after the deal | Cut (8.7, 8.8); ends on Nara's action |
| 9 | Three lines explaining the discovery the player watched | Cut (9.2, 9.4); silence, then TNB |
| 10 | Tom's reaction and TNB's goodbye to the hill | Cut (10.1, 10.2); Griffith Park is all action, like chapter 2's ending |
| 12 | Four lines about the kiln day | Cut (12.2 to 12.4) |

### Repeated joke shapes (rule 15 audit, on the picked lines)
| Shape | Count | Verdict |
|---|---|---|
| Tom "Okay. So." | 1 (7.3) | Fine. Do not pick 1.4 C, 5.2 A, 7.7 B or 10.1 B |
| Tom "Excuse me" | 1 (5.2) | Fine, after deleting it from 1.4 B |
| Fragment staccato ("That is an ENORMOUS X. And a Y. Headfirst.") | 1 (3.4 C) | Fine. 7.1 B and 9.6 C would repeat it; both passed over |
| Tom feeds a setup question, other person punches | 2 (2.4, 5.9) | The limit; no third |
| TNB "Huh." | 2 (3.6, 9.3) | Fine (chapter 2 had three) |
| TNB says "babe" | 5 (1.1, 1.5, 5.10, 7.5, 9.5) | Nit: chapter 2 had two in 73 lines. Drop "Babe" from 1.5 or 9.5 |
| TNB hobby as expertise | 2 (5.10 serving, 10.5 wardrobe) | Different hobbies; fine. Pottery is the crock (action only) |
| Oddly specific compliment | 1 (6.1, Nara) | Fine |
| Neighborhood Watch rule | 1 (3.5) | Fine |
| Tom laugh lines ("Ha!") | 0 | Fine (rule 14) |
| Deedee's twos rule | 2 (4.2 Tom quoting it, 11.2 Deedee) | Fine: once per coast |

Joke density: about half the picked lines are jokes, more than the one in three guideline, but almost every joke line also does a job (moves the scene or answers a line). Do not add jokes in the rewrites; the five rewritten slots should be plain lines with a job.

## Comedy score per scene (with the picks above)
| # | Scene | Score | Why |
|---|---|---|---|
| 1 | Tom's kitchen | 6 | "He moved out" and "NOT a fair trade" land; 1.2 is open |
| 2 | 2nd Avenue | 5 | One laugh ("I'd like a second source"), three lines of setup for it |
| 3 | Picnic tables | 7 | Drive-through, "Please don't say it / I know I was right", rule four, "She finally caught one" |
| 4 | Splitting up | 7 | "I'll supervise", "It covers California", the property value insult |
| 5 | Three lookouts | 6 | Booed before he did anything, the waiter line, the stick's hobby; the stick's opener is rejected |
| 6 | The Old Oak | 5 | One good line on a scene that is all new animation |
| 7 | Chairman Cheeks | 6 | "Not on the agenda", TNB siding with the squirrel; no standout boss laugh, and Tom's polite fury is barely used |
| 8 | After the fight | 6 | The loaf negotiation and "You smell like a tree" |
| 9 | The discovery | 6 | Silence, "The dog fixed the park", "a lemon in my pocket for a MONTH" |
| 10 | On purpose | 3 | Weakest. Griffith Park is all action now; the soundstage has one pun, and its one real beat (10.4) failed every candidate and was the old chapter's beat |
| 11 | Long Island | 6 | The gumball question and "catch him to release him" |
| 12 | Kitchen, night | 5 | Amy's "Older counts double" is good; the scene's heart (12.1) is open |

Overall: not yet funny enough for "Hacks but kid-safe". The density is there; the sharpness is uneven. Strongest stretch is scenes 3 and 4 (Bernadette gives Tom something to be polite at). Weakest is scene 10, because its two spoken beats were both taken from the old chapter and its laughs are left to animation. Tom's own best moves (already prepared with one absurd detail, bright side, polite fury at the boss) appear barely or not at all; the 10.4 rewrite and the boss scene are where they belong.

## The chapter as picked (for reading flow; * = fixed wording, [REWRITE] = rejected slot)
Scene 1: TNB 1.1 A / Tom [REWRITE 1.2] / TNB 1.3 A / Tom 1.4 B* "Somebody took Bready Mercury and left us one acorn. That is NOT a fair trade." / TNB 1.5 B* "Babe, we got robbed by a squirrel." / Tom 1.6 A
Scene 2: Olivia 2.1 A* "Tom! You too? What did they take? Did they leave an acorn?" / Tom 2.2 C / Olivia 2.3 A / Tom 2.4 A / Olivia 2.5 A / [leash, action]
Scene 3: Bernadette 3.1 B / Tom 3.2 C / Bernadette 3.3 A / Tom 3.4 C / Bernadette 3.5 A* "Sunday, one big flash. Rule four. No flash photography in the park." / TNB 3.6 A
Scene 4: Bernadette 4.1 C / Tom 4.2 C* "Sorry. We go in twos. My mother's rule. It covers California." / TNB 4.3 B / Bernadette 4.4 C
Scene 5: Peanut 5.1 B* "BOOO! Boring!" / Tom 5.2 B / Peanut 5.3 A // Twig [REWRITE 5.4] / TNB 5.5 C / Twig 5.6 A // Cheek 5.7 A / TNB 5.8 B / Tom 5.9 A / TNB 5.10 A
Scene 6: Tom 6.1 A* "My brave, forty-pound elevator."
Scene 7: Tom 7.1 A* "Bready! And a giant squirrel with his paw on our jar!" / Chairman 7.2 A / Tom 7.3 A / Chairman 7.4 A* "Six years your window smells like bread. Every morning. Nobody ever throws out one crumb." / TNB 7.5 A / [action: he pulls the jar closer] / Tom 7.7 A
Scene 8: Chairman 8.1 C / Tom 8.2 A / Chairman 8.3 A / Tom 8.4 A / Chairman 8.5 A / Tom 8.6 A* "Hi, Bready. You smell like a tree." / [Nara and the coin, action]
Scene 9: Tom 9.1 B / [click, break, color, shrink, silent] / TNB 9.3 A / Tom "..." / TNB 9.5 C / Tom 9.6 A / TNB 9.7 B / Tom 9.8 A
Scene 10: [Griffith Park, action only] / TNB 10.3 C / Tom [REWRITE 10.4] / TNB 10.5 A
Scene 11: Tom text [REWRITE 11.1] / Deedee 11.2 A / Rose 11.3 A / Boppy 11.4 A* "Catch and release!" / Deedee 11.5 C* "Hubby, you have to catch him to release him." / Amy 11.6 B
Scene 12: Tom [REWRITE 12.1] / Grace text 12.5 C / Tom text 12.6 A / Amy text 12.7 A / [closing Nara action, to write]


## Round 2 (independent reviewer, 2026-12-02)

Same rules as review 1: story-line-rules 1 to 16, Tom's edits, the benchmark, the voice digest Never rules, the engine list, and the old chapter 6 copy check (reject when the point or joke matches an old line and the wording overlaps; a shared plot fact or common phrase alone is not a copy, and is marked borderline).

## Counts
| Verdict | Count | Slots |
|---|---|---|
| PICK | 9 | 1.2, 5.4, 5.5, 5.6, 10.4, 11.1, 12.1, 12.2, 12.3 (4 with a word fix, marked *: 1.2, 11.1, 12.2, 12.3) |
| REJECT ALL | 0 | |
| CUT SLOT | 0 | |
| New slot needed | 1 | 12.4: a one-line TNB answer to 12.3 (see 12.3) |

## Verdicts
| Slot | Verdict | Reason |
|---|---|---|
| 1.2 | PICK A* | Hi first, then a specific delight aimed at TNB's craft ("Look at that glaze!"), then "Where's the tenant?", which plays TNB's house so that "He moved out" answers it exactly. Fix: delete "A new house!" (it echoes TNB's line back, the "I missed yours too" pattern Tom cut; rule 9). Reads: "Hi! Look at that glaze! ...Where's the tenant?" Watch: "tenant" is a grown-up word; adults get it at once. B's "You made that?" and C's "Is that a crock?" are questions TNB never answers (1.3 answers only the last one), and C's "I'm home" repeats TNB's "Welcome home" |
| 5.4 | PICK A | A new cover, not old 54: the stick claims a job ("I'm holding up this tomato. That's my whole job."), short and concrete. B keeps "Just a ..." (the round 1 shape) and blurts "Not watching anybody", close to the old spy's slip (old 56 to 57). C's "Keep moving" is round 1's rejected "Keep walking" |
| 5.5 | PICK A | Names what the stick is pretending to be ("tomato stake") so a first-time listener has it, and keeps the compliment shape. B is a third TNB "Huh" in the chapter (3.6, 9.3 already). C restates what the player sees and adds a "Babe" (nit count) |
| 5.6 | PICK B | "The tomato wanted to see." Blames the tomato: new, short, a real kid laugh, and it answers "Nice binoculars" (they're for the tomato). A repeats round 1's "allowed hobbies" joke and says "Tomato stakes" right after TNB did (nothing said twice). C's "for the tomato's safety" is weaker and more adult |
| 10.4 | PICK B | Already prepared, one absurd specific detail ("I'll bring a little brush"), and it makes sense: if TNB keeps the award, the block stays, and Tom offers to look after it himself. A and C fail rule 6: the hat already hangs in the air by itself and the shoot was saved with a backup hat (chapter 4), so holding it up is nothing. "Keep it." shares two common words with old 143's idea; borderline, not a copy. TNB's 10.5 "Nah. Wardrobe doesn't leave a hat hanging." answers it |
| 11.1 | PICK A* | An instruction, not the rule: it says what to do, not what happens, so it recaps nothing (rule 7). "Little round hole" is Tom's own phrase from chapter 4, so it is the family's word (rule 12). "Pictures, please!" is Tom's politeness aimed at someone. Fix: "the little round hole" becomes "the little round holes" (three blocks). Borderline copy: shares "little round hole" with old 151, but that phrase is in the game already from chapter 4, and the point differs (old 151 explained the result and credited Nara). B rewords old 151 more closely ("your coins go in" for "every coin goes back into") and "I'll explain everything later" is a sitcom line. C is the funniest (a telegram signed "Love, Tom"), but its fragments repeat 3.4's shape (rule 15 audit) and a rewrite here should be a plain line with a job |
| 12.1 | PICK C | Tom's manners aimed at someone else on TNB's behalf ("Bready, say thank you."): rule 3 done right, and warm to TNB without saying a feeling. One "house" callback to 1.1, once. A restates the action line ("He fits! With room to spare!", rule 7). B is good too (the joke goes to a concrete, lovable thing); C wins on character |
| 12.2 | PICK B* | Fix: delete "Came out of the kiln Tuesday." Reads: "It pinged till midnight. Glaze does that when it cools." The ping is a new, true fact; the second sentence is TNB's pottery expertise (once a chapter) and tells a first-time listener why a crock pings (rule 6). It is a modest answer to Tom's compliment: TNB deflects to a craft detail, which is his move. The deleted sentence is old 128 almost word for word ("It came out of the kiln on Thursday"); A and C carry it too. Tom's surprise in 12.3 shows he wasn't there, so the day is not needed |
| 12.3 | PICK A* | Tom wants every detail of what he missed, as a count: precise, funny, the Thread beat shown and not said. Fix: delete "All night?" (contradicts "till midnight"). Reads: "It PINGED? ...How many pings?" New slot needed: the question must get an answer (whole-show rule), so add one short TNB answer as 12.4 before the phone buzzes; a buzz cutting him off does not count. B's question has the same problem, and it is plainer. C ("And nobody recorded it?") faintly blames TNB; Tom is never the judge |

## Is 12.2 to 12.3 a copy of old 128 to 132 in shape?
As written, partly. Old 128 to 132 has four beats: TNB gives the kiln day, Tom echoes the day as a question and says where he was, Tom says he loves watching the kiln open, TNB says save me the next one. Every 12.2 candidate copies the first beat almost word for word ("came out of the kiln" plus a day), and 12.3 echoes TNB's fact back as a question, the way old 131 opens ("It came out on Thursday?").

With the day deleted (the 12.2 fix), it is not a copy. What is left is a new fact (the ping) and Tom asking for more of it. Nobody says where Tom was, nobody promises the next one, and the scene says no feeling. Keep it that way: the 12.4 answer must not drift into "next time" or "I wish you'd been here".

## Scores
| Scene | Review 1 | Now | Why |
|---|---|---|---|
| 1 Kitchen | 6 | 7 | "Where's the tenant?" / "He moved out." is now a real exchange |
| 5 Lookouts | 6 | 7 | "The tomato wanted to see." beats the old stick denial |
| 10 On purpose | 3 | 5 | Tom's little brush is a real Tom joke, it makes sense, and it sets up TNB's pun. Still the thinnest scene: Griffith Park's laugh is all animation (Nara's face, NEW ART) and the soundstage has three lines |
| 12 Kitchen, night | 5 | 6 | "Bready, say thank you", the ping, "How many pings?", then Amy's "Older counts double". Missing: 12.4 and the closing Nara action |

Scene 10 is still the weakest in the chapter, but it now does its job without the old chapter's lines.

## Flags
- 11.1's action line: "Amy reads the text on her phone. Everybody looks at her." Holding a phone up to read may be a held-prop pose (NEW ART); staging the family around Amy is supported.
- "Tomato" is said in all three Twig Spy lines. That word is the anchor of the bit, so it stays.
- 12.4 is the only open slot. Then the chapter's closing Nara action is still to be written.


## Round 2 candidates

Context changes accepted from review 1: all cuts taken (2.6, 7.6, 8.7, 8.8, 9.2, 9.4 becomes a silent page for Tom, 10.1, 10.2), all wording fixes taken, Nara's play bow removed (charge, bark, sit, look back), 11.2 is speech, an action line before 7.7, babe dropped from 1.5.

## 1.2 Tom (after TNB 1.1 "Hey, babe. Welcome home. I made Bready a new house." Before TNB 1.3 "Yeah. About that. He moved out.")
Wants: hello with energy first, delight at what TNB made, then notice nobody is in it.
- A: Hi! A new house! Look at that glaze! ...Where's the tenant?
- B: Hi! You made that? It's so SHINY. ...Why is nobody in it?
- C: Hi, I'm home! Oh, that's beautiful. Is that a crock? ...Where's Bready?

## 5.4, 5.5, 5.6 The Twig Spy (the stick claims a different cover: a tomato stake doing its garden job)
[A stick stands between the tomato beds, holding binoculars.]
5.4 Twig Spy
- A: Don't mind me. I'm holding up this tomato. That's my whole job.
- B: Just a tomato stake. Holding up tomatoes. Not watching anybody.
- C: Keep moving. This tomato needs me.
5.5 TNB
- A: Nice binoculars for a tomato stake.
- B: Huh. Tomato stakes get binoculars now.
- C: Babe. The tomato stake's watching us.
5.6 Twig Spy (last beat)
- A: Tomato stakes are allowed hobbies.
- B: The tomato wanted to see.
- C: It's for the tomato's safety.

## 10.4 Tom (after TNB 10.3 "Best costumes. I had it on the fridge." Before TNB 10.5 "Nah. Wardrobe doesn't leave a hat hanging.")
Wants: TNB to keep the only thing he ever won; offers to carry the cost himself, one concrete detail.
- A (yes, and bigger): Keep it. I'll stand on a chair and hold the hat up myself. As long as it takes.
- B (already prepared): Keep it. I'll come down here every morning and dust the block. I'll bring a little brush.
- C (yes, and bigger): Keep it. I'll stand under that hat with my arms up until the shoot's over.

## 11.1 Tom (text, to the family). Wants: send them to their blocks with their coins, now, short, excited; may say "hole", must not explain the rule.
- A: Everybody, take your coins to your blocks and push them into the little round hole. RIGHT NOW. Pictures, please!
- B: Rose, Dad, Amy: your coins go in the little round holes. Go! I'll explain everything later.
- C: URGENT. Coins. Little round holes. Go. Send pictures. Love, Tom.

[Deedee's kitchen on Long Island. Amy reads the text on her phone. Everybody looks at her.]
11.2 Deedee (speech): Coats on, everybody. In twos.

## Scene 12 (Tom's kitchen, night. TNB pours Bready Mercury into the new crock. He fits with room to spare. Nara is asleep across Tom's feet.)
The Thread beat: TNB finished something for their home while Tom was away; Tom is happy, and a little sorry he missed it. Shown, never said as a feeling. The old chapter's "when did it come out / I was away / next time I'll wait / save me the next one" exchange is not used.
12.1 Tom (delight in what TNB made, as Bready goes in)
- A: He fits! With room to spare! Did you measure him?
- B: Look at him in there. He's never had a house with a lid.
- C: Bready, say thank you. That's a handmade house.
12.2 TNB (answers, and gives the one fact: the kiln, while Tom was away)
- A: Eyeballed it. It came out of the kiln Tuesday. Pinged all night.
- B: Came out of the kiln Tuesday. It pinged till midnight. Glaze does that when it cools.
- C: Tuesday it came out of the kiln. It pinged for hours.
12.3 Tom (a little sorry he missed it, shown by how much he wants the detail)
- A: It PINGED? All night? ...How many pings?
- B: It pinged? I've never heard a crock ping. What does it sound like?
- C: Wait. It pinged. And nobody recorded it?
