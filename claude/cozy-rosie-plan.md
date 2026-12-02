# Rose's moves: design rules and the approved Lamby Lover plans (Tom 2026-12-01)

The vibe was renamed from Cozy Rosie to Lamby Lover (Tom 11:30, build lambylover1). "Cozy Rosie" stays as the family's nickname for Rose in dialogue.

Status: the move names are in the game (build cozyrosie1). The animation plans and the new Capstone effect below are APPROVED by Tom but NOT built (he said "dont implement anything"). Card c-cozyrosie2 builds them when Tom says go.

## Design rules Tom set in this review (apply to every move)

1. Names: short, cute, say what happens; not vague, not too literal, not long. Use the real word ("Nerds", "Chocolate", "Ice Cream", "Lamby").
2. Length is a target, not just a limit: Basic 4 s, Skill 1 5 s, Skill 2 7 s, Capstone 10 s. A move that spans two turns gets the length per turn.
3. Capstones are full-screen experiences: dim the battle, take over the screen, music, flashes, then return.
4. The video stays simple: the body and the held props only, one action per clip. Everything else is drawn by the game (flights, glows, hearts, pillows, waves, tags). A bubble or anything added to the video is risk.
5. Every move has a spoken line, and the clip shows the mouth moving (the voice is a game clip).
6. Things drawn by the game must look right on every monster: nothing stuck to a monster's body (heads move inside their videos); use the ground line or the screen instead.
7. Don't overlap vibes: no food in Cozy Rosie (Candy Crusher has it); no repeat of another kit's Capstone.
8. Never say "tattered Lamby". Lamby (worn) is in the near hand, Backup Lamby (brand new) in the far hand, in every Cozy move. One shared start picture of Rose holding both.
9. Wait for Tom's explicit "go" before building anything; a name pick is not approval of a set.
10. Open: Lamby Bop heals ONE family member as today (Claude's recommendation; Tom approved the plan without answering this explicitly).
11. Open (decide before the first paid clip): Tom's one-held-prop rule (11-25) versus two lambs. Recommendation: one paid test clip of Lamby Bop first.

## Lamby Bop (Basic, about 2.5 s). Line: "Lamby bop!"
| # | Part | Clip/game | s | What you see |
|---|---|---|---|---|
| 1 | dash to monster | game | 0.4 | runs over holding both lambs |
| 2 | bop | clip | 1.2 | says "Lamby bop!", bops with Lamby (near hand) while raising Backup Lamby (far hand); hit freeze |
| 3 | glow | game | 0.3 | Lamby glows on the hit, the glow streaks to Backup Lamby |
| 4 | heart | game | 0.4 | a heart flies from Backup Lamby to the most hurt family member, who glows (tiny heal) |
| 5 | dash home | game | 0.4 | runs back |

## Lamby Launch (Skill 1, two turns). Lengths: each turn may run up to 5 s. Lines: "Get 'em Lamby!", "Give him back!"
This turn (about 3.2 s): hammer throw clip 2.5 s (Lamby held by one leg in the near hand, swung above her head twice, released; Backup Lamby at her side; near hand ends empty); game flight 0.4 s, bonk (light hit); game drop 0.3 s, he flops on the ground at the monster's feet; tag LAMBY DROPPED.
Next turn, before she picks (about 2.2 s): dash 0.4; tackle clip 1.2 (2 hits; the ground Lamby disappears as her hands reach it); shield glow 0.3; dash home 0.4.
Tag: name "Lamby Dropped", short LAMBY DROPPED, details: "Rose threw Lamby at this monster and he's sitting at its feet. At the start of Rose's next turn she runs over and tackles it to get him back: 2 more hits, plus a small shield for Rose."
Pictures: start (both lambs), and Rose holding only Backup Lamby. The flying Lamby is cut free from the throw video.

## Fort Lamby (Skill 2, about 7 s). Line: "Let's build a pillow fort, Lambys!"
Hush 0.4 (dim, hum); call clip 2.4 (both lambs raised high, the line); glow 0.6; pillow rain 1.8 (glow bursts into lamb-shaped pillows that land one by one around each family member); fort rises 0.8 (wall around the family, two giant lamb pillows on top as lookouts); shields 0.6; settle 0.5 (fort sinks, FORT tag on each). Pictures: lamb pillow, giant lamb lookout pillow (paid, price shown first).

## Lamby Group Hug (Capstone, 10 s, full screen). Line: "Group hug, Lambys!"
Lights down 0.6 (warm dusk, heartbeat); squeeze clip 2.4; charge 0.8 (gold pulses, sparkles); lift off 1.0 (two lamb spirits, cut free from the clip, fly toward the viewer and grow); the big hug 2.0 (hoof in hoof, arms wide, filling the screen, light rays, swell, flash); hearts 1.4 (hearts stream to every family member at once, heals and shields, debuffs puff away); home 1.2 (lambs shrink back into her arms); lights up 0.6 (HUG tag). Next turn: a golden warmth ring rolls across every monster (the hit).
NEW EFFECT (option B "Big Squeeze", approved): every family member heals 30%, debuffs cleared, a shield of 20% of their HP; the warm wave on every monster at the start of her next turn. Chosen because the shields feed Mint-Condition Backup and Emergency Stuffy Swap, and A (revive) repeats Deedee's To the Moon & Back. Numbers to be confirmed with node tools/b3-sim.js.

## Built notes: cozyrosie2 (2026-12-01)

Lamby Bop and Lamby Launch are built from Tom's own clips (docs/CHANGES.md "cozyrosie2"). Lengths on screen: Bop about 2.0 s (run .4 + 1.2 + .4), Launch throw 2.6 s then the next-turn tackle about 2.1 s, shorter than the 4 s and 5 s targets because Tom's videos are that long; slow a part with `parts[].speed` if he wants it bigger. Heart and glow are drawn by the game; the thrown Lamby is cut from the throw video. No P1/P2 pictures or seeds were attached, so the pictures lists are empty.

## Built notes: cozyrosie3 (2026-12-01)

Fort Lamby and Lamby Group Hug are built from Tom's own clips (docs/CHANGES.md "cozyrosie3"). Fort: about 7.1 s. Hug: 10 s set piece, the effect is Big Squeeze (rules changed in `data/b3-kit-rose.js`). The pictures O1 to O3 are Art Library entries `stage-rose-lambypillow`, `stage-rose-lambyarms`, `stage-rose-backuparms` (card t-lambypics); the P1 and P2 pictures were not needed because his videos exist. The dropped Lamby in Launch now stands on the ground in front of the monster.
