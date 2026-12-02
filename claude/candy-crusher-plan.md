# Rose's Candy Crusher vibe: the approved move plans (Tom, 2026-12-01)

Reviewed one move at a time with Tom on 2026-12-01 (conversation https://claude.ai/code/session_01RXeukDomYpGFBzYGVd2B6t). This file is the source for building the moves. Rules, numbers and ids of the moves are unchanged (data/b3-kit-rose.js). Design rules: claude/cozy-rosie-plan.md and CLAUDE.md ("A move is a timeline of parts", "The parts flow and move lengths", "A thing that leaves the hand is drawn by the game", "Clip pictures").

## What Tom settled for every move (apply to the other vibes too)

- Length is a target: Basic 4 s, Skill 1 5 s, Skill 2 7 s, Capstone 10 s. A Capstone is full screen (dim, spotlight, music, flashes, return), with no banner or cut-in.
- Props are oversized (about forearm sized) so they read at game size. A big prop comes from behind her back, not out of a pocket. The near hand holds the prop the whole move; the far hand throws.
- Videos show the body and one held prop, one action per clip. Anything thrown, passed or falling is drawn by the game and lands on the monster or family member the rules picked.
- Every clip starts and ends on a shared picture (her standing picture rose-hero, or her holding the prop), so clips chain and repeat with no jump. A video is: first picture + last picture + the motion in between.
- Picture prompts for Tom's generator: he already has the picture and context there, so give only a structured WHAT TO CHANGE block with labelled lines (Add only one thing, Prop, Holding hand, Position, Other hand, Everything else stays exactly the same), naming the real thing.
- A guest (Ms. Cathy) appears and leaves in a sparkle and has her own standing loop video while on screen.

## 1. Lollipop Whack (Basic, key lamb_tuck_ankle_tackle)

Tom (11:32): "current implementation of lollipop whack is fine". Keep as built from his fal clips (own-rose-jol-pull, lick, whack): pocket 0.6, lick 0.9, run in, whack twice (two hits, sugar burst, LOLLIPOP WHACK! on the second), run back, put away (pull played backward). About 3.5 s. No spoken line (kept by Tom's choice).

## 2. Nerds Toss (Skill 1, key the_floor_is_lava)

Built by card c-nerdstoss1 from Tom's two videos; its Nerd pictures wait on t-nerdstoss1-art, then c-nerdstoss2. The plan Tom approved: an oversized Nerds box in the near hand; "Have some Nerds!"; three tosses, each a single Nerd drawn large by the game flying to that hit's random monster, and Rose shouts the flavor as it lands: purple "Grape!", pink "Strawberry!", yellow "Lemon!" (Tom: watermelon looks too like the others). A Toasty or Dazzled target gets a bigger gold pop.

Box picture WHAT TO CHANGE (Tom's generator, attach rose-hero):

```
WHAT TO CHANGE
Add only one thing: an oversized box of Nerds candy.
Prop: a box of Nerds, about as tall as her forearm, top flap open, tiny colorful Nerds visible inside.
Holding hand: near hand (the hand closest to the viewer), gripping the box from the side.
Position: upright, in front of her near hip, clear of her face.
Other hand: far hand hangs relaxed at her side, open and empty.
Everything else stays exactly the same.
```

## 3. Chocolate Sharesies (Skill 2, key giddyup_tata_launch), version 3

Rules: the next family member in line gets 20% more Attack for 2 turns, then one heavy Sizzle and Clobber hit on one monster. Tom asked for Ms. Cathy (Rose's sitter, 5'4", approved hero art/raw/characters/cathy-hero-v2.png) and Rose calling for her.

| # | Part | Clip or game | Sec | What you see |
|---|---|---|---|---|
| 1 | Ask | Rose clip (hero to hero) | 1.5 | Rose cups her hands to her mouth: "Miss Cathy, can I have a snack?" |
| 2 | Arrive | game | 0.2 | A warm sparkle beside and behind Rose on the ground line; Ms. Cathy stands there at her real height, an open snack bag in her near hand |
| 3 | Offer | Cathy clip | 1.0 | Holds the bag up: "Who wants chocolate?" |
| 4 | Share | Cathy clip + game | 0.6 + 0.4 | Pulls an oversized chocolate bar from the bag with her far hand and tosses it; the game flies it to the next family member in line, who glows gold with the up arrow and IN ON IT (the buff) |
| 5 | Rose's turn | the same Cathy clip + game | 0.6 + 0.4 | Same toss; the bar flies into Rose's hands, catch sparkle |
| 6 | Run in | game | 0.3 | Rose dashes to the monster |
| 7 | Smack | Rose clip (bar to bar, ends on the hit) + game | 1.0 + 0.12 freeze | Jump smack with the bar: "You get one too!" The heavy hit: longer freeze, sizzle, steam, melty chocolate splat (it covers the bar), big shake, knock back 24 px |
| 8 | Run back | game | 0.3 | Rose dashes home empty handed |
| 9 | Goodbye | Cathy clip + game | 0.9 + 0.2 | Ms. Cathy waves goodbye with her far hand, then leaves in a sparkle |

About 7.3 s; trim the joins to 7.0. Ms. Cathy stays on screen until the end (Tom: "i like that she waves goodbye"), playing her standing loop video while Rose runs and smacks. Lines: Rose "Miss Cathy, can I have a snack?" and "You get one too!"; Ms. Cathy "Who wants chocolate?". Ms. Cathy has no ElevenLabs voice (the account is full at 30 voices): her line plays through speech synthesis until Tom decides a slot.

Needs: pictures (paid) Ms. Cathy holding the snack bag, Rose holding the oversized bar, the melty chocolate splat with steam; videos (paid) Rose ask, Rose smack, Cathy offer, Cathy toss, Cathy wave, Cathy standing loop; free: the flying bar cut from the toss video's release frame, sparkles, glow, tag, steam. Removed when the new parts play: the old Giddyup video, the comet, the ONE FOR YOU! words.

## 4. Ice Cream Fling (Capstone, key double_lamby_return_cart_blitz)

Rules: 6 Clobber hits, each on a random monster; on a Flustered monster each hit is stronger than the last (+10% to +60%).

| # | Part | Clip or game | Sec | What you see |
|---|---|---|---|---|
| 1 | Lights down | game | 0.6 | The battle dims to dusk, spotlight on Rose, an ice cream truck jingle starts |
| 2 | Take out | video (A to C) | 1.2 | From behind her back, Rose brings out a giant waffle cone with a tower of five sprinkle scoops, near hand |
| 3 | Announce | video (C to C) | 1.2 | Raises the cone high: "Ice cream for EVERYBODY!" |
| 4 | Fling | video (C to D) + game | 1.0 | Big overhead swing; the game launches the scoop tower off the top of the screen; she holds the empty cone |
| 5 | Cone too | video (D to A) + game | 1.0 | She flings the empty cone up after the scoops and is empty handed; her standing video takes over |
| 6 | Scoop rain | game | 2.0 | Five scoops drop one at a time on random monsters: hits 1 to 5, each with freeze, ding, sugar burst, knock back; on a Flustered monster each burst is bigger than the last |
| 7 | The cone | game | 0.8 | The cone drops last, point first: hit 6, white flash, big shake, rainbow sprinkles across the whole screen |
| 8 | Proud | video (A to A) | 1.8 | Hands on hips, big proud grin: "Sharing is caring!" (Tom replaced "Don't tell Mom!"), the jingle ends |
| 9 | Lights up | game | 0.5 | The battle returns |

About 10.1 s. Pictures: A rose-hero (have it); C Rose holding the full cone (new, made from A); D Rose holding the empty cone (new, made from C so the cone and grip match); the sprinkle scoop (art/stage/rose-scoop.webp) and sugar burst (have them). Videos (paid): take out, announce, fling, cone too, proud. Music: one short ice cream truck jingle from the Music Library. Free: the flying cone cut from the cone-too video; dim, spotlight, flash, sprinkle rain, bursts. Removed when the new parts play: the old Double Lamby video and Lamby flights, the unused bite and fling prompts, and the shush video rose-dtm-guilty (a shush contradicts "Sharing is caring!").

Picture C WHAT TO CHANGE (attach rose-hero):

```
WHAT TO CHANGE
Add only one thing: a giant ice cream cone.
Prop: a waffle cone about as tall as her forearm, topped with a tall stack of five round vanilla ice cream scoops covered in rainbow sprinkles.
Holding hand: near hand (the hand closest to the viewer), gripping the cone.
Position: held upright beside her near side at waist height, the scoop stack rising to about the top of her head, clear of her face.
Other hand: far hand hangs relaxed at her side, open and empty.
Everything else stays exactly the same.
```

Picture D WHAT TO CHANGE (attach picture C):

```
WHAT TO CHANGE
Remove only one thing: all five ice cream scoops.
Prop: the same waffle cone, now empty, with a small smear of vanilla ice cream on its rim.
Holding hand: near hand, same grip, same place.
Position: exactly where the cone is now.
Other hand: unchanged.
Everything else stays exactly the same.
```

Tom sends C and D back in chat; the tool resizes them to picture A and cleans the background to exact #FF00FF for free.

## 4b. Ice Cream Fling, the Slapstick Sundae Stack rework (Tom's work order, 2026-12-01 16:45; build sundaestack1)

Tom sent a written work order for the Capstone's drawn show; it replaces the scoop rain and the cone finale of section 4 and keeps the five parts, the videos, their speeds and the two lines. As built: docs/CHANGES.md "sundaestack1" and docs/MOVE_FILES.md. Three things in it differ from rules he set earlier the same day, and the work order won because it is later and specific: the scoops sit on the monster's head (the 12-01 rule said nothing stuck on a monster's body), the wait after the throw is 0.30 s, and the white flash and the falling sprinkles are gone. The move still runs 10 s: the second saved after the throw now sits after the burst, under SUNDAE CRUSH!.

## 4c. Ice Cream Fling, the three-act finisher (Tom's second work order, 2026-12-01 17:48; build icfinisher1)

Tom failed the Sundae Stack ("FAIL. use this new work order to revise") and sent a second work order; it replaces 4b. As built: docs/CHANGES.md "icfinisher1". It wins over earlier rules where they differ: the move runs about 6.7 s (not the Capstone's 10 s), it has a cut-in again, the proud part and "Sharing is caring!" are out, scoops sit on the monster's head, and nothing of the show is drawn as shapes in code: the scoops, cone and splat are seven Art Library pictures (group Battle VFX - Rose Ice Cream Fling), and the white scoops Rose holds in her videos are coloured by the game (check strip: claude/icf-held-scoop-tint-strip.png).
