# Build instructions: TNB's pizza Vibe, Pizza King (card c-pizzavibe, build tag pizzavibe)

> **SUPERSEDED for names on 2026-12-03.** Tom's 6-move Pizza King in `claude/battle-spec-v12.1.md` section 4.5 replaces Set B below, and cards c-pizzavibe and c-pizzaworkshop are retired. Do not build from this file. Its lists of where the old Scream King and Spooked words sit in the code are still correct and Stage A (card c-v12kits) may use them.

Vibe name changed 2026-12-01 from the first pick to Pizza King (Tom 08:25: the first name, Crust Issues, "doesn't match the nomenclature of vibe names"; every other Vibe is a title for the person, such as Scream King, Star Baker, Home Cook, Candy Crusher). Slice King was tried first and dropped (Tom 08:35: "too vague ... Slice could be a slice of pie or a slice of anything"). Written 2026-11-30 by the planning session (Fable) so that a smaller model can carry it out. Tom (11-30 20:24): "let's plan the instructions that a lesser model can then execute". Every word the player or a video generator reads is written out below. Copy it exactly. Do not reword, improve or add to it. If a step cannot be done as written, stop and say which step and why (see Stop rules).

Tom's pick: Set B, funnier version, in claude/pizza-vibe-proposals.md. This file is the build order; that file is the background.

## 0. What must not change

- No effect, number, target, cost, flavor, id or rule. Only names, descriptions, comments, prompts and the four specs' start picture.
- Ids keep their old names (`tnb_scream`, `flashlight_under_chin`, `flying_popcorn_jump_scare`, `dont_go_in_the_basement`, `act_three_mask_reveal`, `dont_look_behind_you`, `forty_seven_rewatches`, `sequel_hook`, `spooked`, the mod kinds `behind`, `rewatch`, `spooked`, and the manifest ids `tnb-sk-*`).
- Not part of this build, leave alone: TNB's other two Vibes; Battle 2 (`engine/tnb-moves.js`, `data/battle2-data.js`, the Tombo Popcorn Jump, Slasher Jump Scare); `data/lines.js` and every voice file (these four moves have no spoken line and get none); story scenes (`data/script-index.json` only holds dialogue words); `demo/`; `script-studio/`; `art-factory/`; old notes in `claude/`; `tools/clip-audit/orig-scripts.json`; `data/build-history.js`.
- Start no video and no picture run. Tom makes the videos himself in the Battle Guide.

## 1. First push

`board: start c-pizzavibe` (subject exactly that; it only needs the card's `changed` date set to today).

## 2. Names and descriptions

### 2.1 `data/b3-kit-tnb.js` (the block that starts `B3_VIBES.tnb_scream`)

Write apostrophes the way the file already does (`\u2019`). Change only the fields listed.

| Row | Field | New value |
|---|---|---|
| `B3_VIBES.tnb_scream` | `name` | Pizza King |
| `B3_VIBES.tnb_scream` | `subtitles` | Has a Coupon, Has a Guy, Has a Reservation |
| `B3_TRAITS.dont_look_behind_you` | `name` | The Usual (no quote marks around it) |
| `B3_TRAITS.dont_look_behind_you` | `desc` | unchanged |
| `B3_SKILLS.flashlight_under_chin` | `name` | Still Counts as Dinner |
| `B3_SKILLS.flashlight_under_chin` | `short` | unchanged |
| `B3_SKILLS.flashlight_under_chin` | `desc` | TNB opens a Domino's box in the monster's face: a light Razzle hit that leaves the monster Dazzled. |
| `B3_SKILLS.flying_popcorn_jump_scare` | `name` | You Gotta Fold It |
| `B3_SKILLS.flying_popcorn_jump_scare` | `short` | Light hit. Greases it: weaker next hit, crits on it. |
| `B3_SKILLS.flying_popcorn_jump_scare` | `desc` | Light Racket hit with a folded New York slice. The monster is Greased: its next hit misses 30% more and does 30% less, and a faster or Airborne family member always crits it. |
| `B3_SKILLS.dont_go_in_the_basement` | `name` | Chicago Cheese Pull (no quote marks around it) |
| `B3_SKILLS.dont_go_in_the_basement` | `short` | unchanged |
| `B3_SKILLS.dont_go_in_the_basement` | `desc` | The cheese on a Chicago deep dish slice stretches and snaps back: a standard Racket hit on every monster, and the next family member due to act moves 20 ticks up the turn bar. |
| `B3_SKILLS.act_three_mask_reveal` | `name` | Compliments of the Chef |
| `B3_SKILLS.act_three_mask_reveal` | `short` | unchanged |
| `B3_SKILLS.act_three_mask_reveal` | `desc` | TNB serves a Pizzana pizza straight into the monster's face: a heavy Racket hit that does 50% more to a monster carrying 2 or more debuffs. |
| `B3_QUIRKS.forty_seven_rewatches` | `name` | Eats While Walking |
| `B3_QUIRKS.forty_seven_rewatches` | `desc` | TNB has 20% more Evasion against a monster that carries a debuff. |
| `B3_QUIRKS.sequel_hook` | `name` | Tenth One's Free |
| `B3_QUIRKS.sequel_hook` | `desc` | unchanged |

Comments in that block: the section line becomes `Pizza King (third Vibe, stage 19; sig 0). Pizza Vibe since build pizzavibe; the ids keep their older names.` Reword the other comments in the block so they use the new names (The Usual, Compliments of the Chef, Tenth One's Free). Keep what each comment explains.

### 2.2 `data/b3-status.js`, row `spooked`

`name` becomes `Greased`. If the row has a `desc` or other player text that says Spooked, change that word to Greased. Nothing else in the row.

### 2.3 Comments and test messages that use the old names (words only, no logic)

| File | What to change |
|---|---|
| `engine/b3-core.js` | The four comments near `b3TgtWeak` and `b3ModWhen`: Scream King's Trait to Pizza King's Trait; Forty-Seven Rewatches to Eats While Walking; Don't Look Behind You to The Usual; (Spooked) to (Greased). |
| `engine/b3-hooks.js` | The `tgtWeak` comment: Scream King to Pizza King. |
| `tools/b3-sim.js` | The stage 19 comment that lists the ten third Vibes: Scream King to Pizza King. |
| `tools/b3-check-s19.js` | Comments and the text inside `ok(..., '...')` messages for TNB's group: use the new names (Pizza King, The Usual, You Gotta Fold It, Greased, Eats While Walking, Compliments of the Chef). Every id and every check stays. |
| `docs/BATTLE3.md` | The row `TNB | Scream King` becomes `TNB | Pizza King`. |
| `docs/BATTLE_GUIDE.md` | The four `tnb-sk-*` rows carry the old names. First search the repo for the tool that writes that table (search for `held-prop queue`). If a tool writes it, run the tool. If none does, change only the four names by hand. |

Then search `data/*.js data/*.json data/moves engine tools docs *.html` for: `Scream King`, `Flashlight Under Chin`, `Popcorn Jump-Scare`, `Go In The Basement`, `Mask Reveal`, `Look Behind You`, `Forty-Seven Rewatches`, `Sequel Hook`, `Spooked`. What may remain: the files listed in section 0, `docs/CHANGES.md` history, and `data/guide-anims.json` and `data/guide-manifest.json` until step 5 rebuilds them. Anything else: change it to the new name.

## 3. The four video prompts

Each prompt is the head of TNB's approved prompt plus the MOTION below. The head is every line of `tools/art-library/prompts/wan-tnb-idle-v3.txt` above its `MOTION:` line, word for word (the parts IMAGE TO VIDEO REQUEST, WHAT THIS IS, CAMERA AND BACKGROUND). Join head and MOTION with one blank line.

All four motions already pass `draft.check_motion` in `tools/guidegen/draft.py` (checked 2026-11-30). Do not edit them. Each holds exactly one thing in his hands. Hands are named by position (near hand is the one closest to the viewer), by the rule Tom set 12-01 00:38.

### 3.1 Still Counts as Dinner (`move:flashlight_under_chin`, spec file `data/moves/move-flashlight-under-chin.json`)

Start picture holds: `a closed flat cardboard pizza box with no printing on it, held level in both hands`

```
MOTION: PIZZA BOX REVEAL
From his starting relaxed stance, holding a closed flat cardboard pizza box level in both hands, he fixes his eyes on the target in front of him, thrusts the box forward at chest height once and flips the lid wide open toward the target with a big proud grin, holding it open for a moment. Without repeating the gesture, he closes the lid, returns to his starting relaxed stance and remains completely still in that pose for the rest of the clip.
```

### 3.2 You Gotta Fold It (`move:flying_popcorn_jump_scare`, spec file `data/moves/move-flying-popcorn-jump-scare.json`)

Start picture holds: `one very large floppy New York pizza slice, flat on the open palm of his near hand (the hand closest to the viewer)`

```
MOTION: FOLD AND SLAP
From his starting relaxed stance, holding one very large floppy pizza slice flat on the open palm of his near hand, he looks at the target in front of him with a calm confident smile and folds the slice in half lengthwise with his far hand. He swings the folded slice forward once in a wide slap at head height and holds his arm fully extended. Without repeating the slap, he returns to his starting relaxed stance and remains completely still in that pose for the rest of the clip.
```

### 3.3 Chicago Cheese Pull (`move:dont_go_in_the_basement`, spec file `data/moves/move-dont-go-in-the-basement.json`)

Start picture holds: `one thick deep dish pizza slice with chunky red sauce on top, held in both hands at chest height`

```
MOTION: CHEESE PULL
From his starting relaxed stance, holding one thick deep dish pizza slice in both hands at chest height, he fixes his eyes on the target in front of him. He pulls the two halves of the slice wide apart once so thick strings of melted cheese stretch between his hands, then thrusts both hands forward toward the target and holds his arms extended. Without repeating the pull, he returns to his starting relaxed stance and remains completely still in that pose for the rest of the clip.
```

### 3.4 Compliments of the Chef (`move:act_three_mask_reveal`, spec file `data/moves/move-act-three-mask-reveal.json`)

Start picture holds: `a whole round pizza, flat on the raised open palm of his near hand (the hand closest to the viewer) at shoulder height, far hand at his side`

```
MOTION: SERVE TO THE FACE
From his starting relaxed stance, holding a whole round pizza flat on the raised open palm of his near hand at shoulder height, his far hand at his side, he looks at the target with a polite smile and draws his near arm back. He pushes the pizza forward once at face height and holds his arm fully extended. Without repeating the push, he gives one small bow from the waist, returns to his starting relaxed stance and remains completely still in that pose for the rest of the clip.
```

### 3.5 Where the prompts go

TNB's four moves have no video and no job today, so by the rule gracestage1 in CLAUDE.md each prompt is one entry in `data/guide-prompts.json`:

`anims["move:<id>"] = {"prompt": <head + blank line + MOTION block>, "rev": 1, "source": "model-draft", "model": "claude-fable-5-2 (pizzavibe plan, written for Tom)"}`

If an entry for one of the four ids already exists, replace it and set `rev` to its old rev plus 1. Then run `node tools/guidegen/build_map.js`. Make no job row and no prompt file.

### 3.6 The start picture holds the pizza

In each of the four spec files add to `live`: `"start": {"picture": "standard", "held": "<the Start picture holds text above>"}` (the same shape as `data/moves/move-lamb-tuck-ankle-tackle.json`). Raise the file's `rev` by 1 and add a `log` line: `{"rev": <new rev>, "at": "<now, ISO time>", "by": "claude", "what": "pizzavibe: the start picture holds the pizza for the new video prompt"}`. Change nothing else in the spec (body, timing and the empty effects stay). Then `python3 -I tools/movebench/bundle.py`.

## 4. Battle Guide rows (`tools/guidegen/manifest_crosswalk.py`)

Add to `RENAMED`: `'tnb-sk-basic': 'flashlight_under_chin', 'tnb-sk-s1': 'flying_popcorn_jump_scare', 'tnb-sk-s2': 'dont_go_in_the_basement', 'tnb-sk-cap': 'act_three_mask_reveal'`.

Add to `REWORDED` (same shape as the four `rose-sr-*` rows):

| id | motion | effects |
|---|---|---|
| `tnb-sk-basic` | TNB holds a pizza box up to the monster and flips the lid open. A golden glow from the box lights up the monster's face. | `vfx_pizza_box_gold_glow`, `vfx_razzle_flash_on_target` |
| `tnb-sk-s1` | TNB folds a huge New York slice in half and slaps the monster with it. Grease runs into a puddle under the monster and it slips. | `vfx_grease_drip_puddle`, `vfx_racket_slap_ring` |
| `tnb-sk-s2` | TNB pulls a deep dish slice apart and the cheese stretches. It snaps forward across every monster, and the far end tugs the next family member up the turn bar. | `vfx_cheese_string_whip_all`, `vfx_cheese_tug_next_ally` |
| `tnb-sk-cap` | TNB carries out a Pizzana pizza like a server, pushes it into the monster's face and gives a small bow. | `vfx_pizza_face_splat`, `vfx_racket_heavy_ring` |

Then run the crosswalk the way its header says, so `data/guide-manifest.json` is rebuilt, and `node tools/guidegen/build_map.js` again so `data/guide-anims.json` is current.

## 5. Board, canon and change log

1. `claude/canon-addendum.md` in the repo AND the Project doc of the same path (the same text in both), one new line at the end of its list:
   `- 2026-11-30 (Tom, 16:14 to 16:55, card c-pizzavibe): TNB's third Vibe is Pizza King (was Scream King). Set B "Pizza Tour": each move is a pizza he really eats, cheap to fancy. Moves: Still Counts as Dinner (Domino's), You Gotta Fold It (New York slice), Chicago Cheese Pull (deep dish), Compliments of the Chef (Pizzana); Trait The Usual; Quirks Eats While Walking, Tenth One's Free; ranks Has a Coupon, Has a Guy, Has a Reservation; the status Spooked is now Greased. Effects and numbers unchanged. Each move must be about the pizza itself, not a side prop. Horror stays in his Battle 2 moves and the story.`
2. Two new cards in `data/board.json` (copy the field shapes of `t-candycrusher-anims` and `c-candycrusher-stage`):
   - `t-pizzavibe-anims`: lane tom, col up, theme Battle Animations, ask animations, title `Make TNB's four Pizza King videos`, blocks `["c-pizzavibe-stage"]`, next: `Open ADMIN > BATTLE GUIDE > Family > TNB and make these four videos, one at a time: Still Counts as Dinner, You Gotta Fold It, Chicago Cheese Pull, and Compliments of the Chef. On each one tap Make this video, watch it, then tap Use this one. The new prompts are already in each one. Each video shows only TNB and the pizza in his hands: the glow, the grease, the flying cheese and the splat on the monster are added afterwards by card c-pizzavibe-stage, which this card starts when all four are in.`
   - `c-pizzavibe-stage`: lane claude, col wait, waiting_on tom, theme Battle Animations, tag `pizzastage`, title `Pizza King: pizza effects on TNB's four new videos`, after `nothing for Tom: end`, next: `Waits on Tom's four videos (card t-pizzavibe-anims). Then sets the marks on each video and adds the effects: gold glow from the box, grease puddle, the cheese whip across the monsters with the tug on the next family member, the pizza splat.` Its `prompt`: what `Sets each move's marks on the video you made and adds the pizza effects on top.`; before `["Make and use the four videos in ADMIN > BATTLE GUIDE > Family > TNB (card t-pizzavibe-anims). Nothing else to do first."]`; model `Claude Opus 5.5 (row D: effect looks and object picture prompts, judged by taste)`; effort `medium (the effects are listed in claude/pizza-vibe-proposals.md and the stage system is built)`; text `Read CLAUDE.md and card c-pizzavibe-stage in data/board.json, then claude/pizza-vibe-proposals.md (Set B and How each move is put together) and docs/BATTLE_GUIDE.md. Your first push is the commit board: start c-pizzavibe-stage. TNB's four Pizza King moves (data/moves/move-flashlight-under-chin.json, move-flying-popcorn-jump-scare.json, move-dont-go-in-the-basement.json, move-act-three-mask-reveal.json) now play the videos Tom made in the Battle Guide. Look at each video's frames, set the marks on them, and add the stage effects of Set B: the gold glow from the box, the grease puddle under the monster, the cheese string that whips across every monster and tugs the next family member forward, the pizza splat on the monster's face. Keep every rule, number and id. Test with node tools/b3-sim.js check, python3 tools/battle_guide_test.py and python3 tools/smoke.py, look at the frames in portrait and landscape, then ship build pizzastage. Attach trivituso81/adventures-of-tom with push access (add_repo).`
   - On `c-pizzavibe`: `after` is `t-pizzavibe-anims`; rewrite `next` to one line saying what shipped; add a history line.
3. `docs/CHANGES.md`: a heading `## pizzavibe (<date>): TNB's Scream King is now Pizza King, a pizza Vibe, with new move names, descriptions and four video prompts`, then the list of what changed in the shape of the `## candycrusher` entry (names, prompts, specs, Battle Guide rows, board, tests run with their results, and "No video run started").

## 6. Tests (all must pass before shipping; this build changes game files, so the full test runs)

1. `node tools/b3-sim.js check` (0 fails; this proves no rule or number moved)
2. `python3 tools/b3_test.py`
3. `python3 -I tools/movebench/spec_test.py` and `python3 -I tools/movebench/bundle.py --check`
4. `python3 -I tools/guide_manifest_test.py`, `node tools/guidegen/build_map.js --check`, `python3 -I tools/guidegen/draft_test.py`, `python3 tools/battle_guide_test.py`
5. `python3 tools/smoke.py`, and look at the pictures it writes in `tools/shots/`
6. `python3 tools/board_check.py`
7. Open the Vibes page for TNB in the test pictures or the Battle Lab (NEW BATTLE > VIBES AND RANKS) in portrait and landscape and check that every new name fits its box without being cut off. The longest are Compliments of the Chef and Still Counts as Dinner. If one is cut off, do not shorten it: stop and report (Stop rules).

Known before this build (not yours to fix): `tools/guidegen/build_map_test.py` stops on one Lounge Pass Flex check.

Then commit and `python3 tools/ship.py pizzavibe`.

## 7. Stop rules

- A test in section 6 fails and the cause is not one of your own edits in sections 2 to 5: stop, write a history line on c-pizzavibe containing "ended without shipping" with the test and its output, push the board, and tell Tom.
- The same fix fails twice: stop the same way. Do not try a third variant.
- A name is cut off on screen, a prompt fails a checker, or a file named here does not exist or looks different from what this file says: stop the same way. Do not rewrite names, descriptions or prompts yourself; they are Tom's approved words and a planning session's job.

## 8. The reply to Tom

First line: what was done and the build name. Then his exact next step: `Open ADMIN > BOARD and tap the card Make TNB's four Pizza King videos.` Then at most five lines of what changed. Last line: `Theme: Battle System. Pending your action: yes.`
