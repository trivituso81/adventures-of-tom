# Battle screen, the storybook look: the proposal (b3story, 2026-11-27)

Card c-b3story, build b3story. A proposal, not a build: no rule, number or engine file of the battle changed.

**Read the last section first: "Exact to the mockup" (b3storyx, 2026-11-28).** Tom rejected the first mock on 11-27 23:28 ("It looks nothing like the mockup"). Sections 1 to 10 below describe that first mock and its reasoning; the mock on the site is now the one the last section describes, and that section wins where they differ. Card t-b3story-decide and the first c-b3story1 were retired; Tom decides on t-b3storyx-decide.

Inputs: Tom's mockup `claude/battleux-mock2/tom-mockup-2026-11-27.jpg`, the assessment `claude/battleux-mock2/assessment.md` (sections 1 to 7; section 7 had been wiped from the file by an unrelated push at 19:04 and was restored from git in this session's first push), the approved screen `claude/battleux-plan.md` (11-21) and `claude/b3look-plan.md` (11-22). Tom's prototype card t-b3proto-try had no note and no answer when this session started (21:45), so nothing from the prototype overrules section 7 here. Tom, 22:52 (the card's prompt again, with one rule added): "Where the party and the monsters stand stays exactly as in the game's current battle screen: read engine/b3-play.js and the Battle Lab NEW BATTLE to see it first and draw the proposal on that arrangement. The prototype's queue of family members and its small monster boxes were shortcuts of the prototype, not proposals, and are not to be copied." The mock was redrawn on the game's arrangement before anything was pushed (section 1, first row).

| Where | What |
|---|---|
| The mock Tom taps | `battle-story.html` on the site: ADMIN > Battle system > Battle screen: storybook proposal. On a phone it opens as the mock, full screen; on a screen at least 1000 x 700 it opens as a page with the mock in a frame at each real screen size (Duo unfolded sideways first) and a list of states. `?frame=1` forces the mock; `&st=<state>&det=1&rose=1&bg=night` open a state with switches. |
| Its source | `claude/battleux-mock2/src/` (`app.css`, `app.js`, `shell.html`, `view.*`, and since b3storyx `cut_ui.py` and `ui.css` for the painted frames in `battle-story/ui/`); build with `python3 -I claude/battleux-mock2/src/build.py`. Still pictures: `battle-story/`, cut by `python3 -I claude/battleux-mock2/src/cut.py` from `art/clips/start/` (for this page only; stills are never drawn in a fight). The font file `battle-story/fraunces.woff2` (SIL Open Font License, copy beside it). |
| Real data | The page loads the game's own `data/b3-rules.js`, `b3-status.js`, `b3-kit-grace/tom/rose/deedee/tnb/nara.js`, `b3-foes-ch01.js` and `b3-ux-words.js`: every move name, price, flavor, short line, description, status and monster is the game's. Damage, heals and the turn order are sample numbers. |
| Check | `python3 tools/b3story_test.py` (row in `tools/night/tests.json`): every state at the six sizes; fails when the highlighted move is off the screen or hidden in the list's scroll, a name is cut, text is under 12.5 px on a phone-sized screen, a tap target is under 44 px, the bar covers a monster's face (not checked on short sideways screens, weak spot 2), a waiting family member, the plate, Combos, the party row, the turn bar or the tools, the bar is not beside the family, a panel leaves the screen, or the page errors. It plays Grace, Tom, a monster, Deedee in a row and checks contrast on four backgrounds. Shots: `tools/shots/b3story-*.png`. |
| Purge rule | The build card that ships the real screen (c-b3story3) deletes `battle-story.html`, `battle-story/` (with `battle-story/ui/` and `compare-exact.jpg`), `tools/b3story_test.py` and its tests.json row, and the ADMIN button, in the same push; also the prototype (`battle-proto.html`, `art/proto/`, `tools/b3proto_test.py`, its row and button), as `claude/battleux-mock2/proto-plan.md` section 5 asks. If Tom answers "Change something first" and then drops the redesign, the same files go in that session. This plan and the mock source stay in `claude/`. |

## 1. What the screen is

The scene keeps the whole screen; every control lies over it (Tom, 11-27 17:03). On an upright phone only, the list docks under the scene (section 7 row 6).

| Part | Where (sideways screens) | Holds |
|---|---|---|
| The field | The game's own 576 x 324 battle field (engine/b3-play.js, engine/battle-state.js), as large as it fits between the screen's top and the party row, standing on the party row so every foot stays in view; the backdrop fills the whole screen behind it | The family on BATTLE_POS: a diagonal from up-left (slot 0) to down-right (the last slot), a Back row member 14 further right. The monsters on b3LayoutFoes's spots: the Front row in a column near the middle (x 158 to 188), the Back row in a column behind it on the left (x 70 to 92), a boss drawn 2.5 times. Sizes from the game's frames. Nobody moves except the acting member's one step. |
| Turn bar | Top left, a paper scroll with rolled ends | Faces in turn order, the red Round ribbon, the ghost of where the acting member lands after the highlighted move (dashed face), "pushed back" beside a monster the move pushes, "!" on a monster winding up, "F" on a Flustered one |
| Tools | Top right, three hanging paper tags | Details switch, speed (1x, 2x), Exit |
| Monster strips | Under each monster's feet, as the game's meters are today | Each monster except the aimed one: letter, name, HP bar, Composure pips; Pet Peeves (flavor picture and word) when 3 or fewer monsters stand (with 4 or 5 they are on the plate when aimed, and the rows' Pet Peeve tags say which moves hit them). |
| Plate | Bottom left; top left under the turn bar when a monster stands in the bottom-left corner (a 3-monster Front row) | The aimed monster: letter, name, HP, Composure (the pips this move takes pulse), statuses by name, Pet Peeves, Resists, Back row; the forecast ring (damage) and tags (1.5x Pet Peeve, Knocks it out, BREAK!, Cancels Swamp Chomp; Details adds Composure lost and statuses left). For a move on every monster it sums up ("15 to 23 each, Pet Peeve on 2 of 5") and each strip shows its own number. |
| The bar | Left of the family group (the monsters' side), level with the acting member's shoulders, its tail pointing at them; in the lane between the monsters and the family | The member's name on a ribbon (Details adds the Primary Vibe), then one list: Combos moves when offered, Pick-Me-Up while someone is knocked out, the Basic (own frame and a "Basic" tab), the Primary Skills, a line "Secondary: <Vibe>", the Secondary Skills. Each row: flavor picture, name, under it the flavor word and kind, the Pet Peeve tag and the price. The highlighted row becomes a gold banner with its one line (Details: the full description) and the ink Use pill ("tap again"). A move that cannot be used says why ("needs 2 more Pep"). |
| Family | The game's diagonal (the field row above) | The acting member takes one step toward the monsters and stands on a pale ring; the aimed member gets a gold ring and an arrow; a knocked-out member lies down, grey |
| Combos | Under the tools, over the sky above the family (desktop: in the top line; short screens: the left end of the party row) | "Combos 65%", a gold gauge with a notch at 50, "50% Double Team" and "100% Family Ruckus" under it |
| Party row | Bottom, from the lane to the right edge | One card each: face, name, HP bar and HP. The acting member's card is wider, ringed in ink, and holds the Pep: 10 pips (ink kept, striped spent, green gained) and "4 → 6". The aimed member's card is lamplit with the forecast above it ("+26 HP", "Clears Drenched", "+29 shield"). MARKED, NEXT TARGET and Knocked out show on the card always. |
| Caption | Low in the lane, above the party row, only while a move or a monster plays | One line: "Grace uses Crunchy Sugar-Cube Pop!" and a second small line with the result |
| End | A panel in the middle | "You win!", XP, each member's Vibe points, what was found, Continue |
| All details | A sheet over the lane | Opened by tapping a family card that cannot be aimed at, or the plate of a monster the move cannot aim at |

The moving part, in order: a turn opens, the member takes one step toward the monsters, the bar slides in from where the last member stood and opens with the Basic highlighted (Rose Mode: the recommended move). Tap a row: it opens and its aim is set (a monster with that Pet Peeve, else the last aimed, else the front one; a heal goes to whoever is hurt most). Tap a monster or a card: aims. Tap Use: the bar folds in 150 ms, the caption shows, the move plays, numbers pop, and the next member's turn opens. Monster turns play with the bar away.

## 2. Section 7, drawn: what was kept and what the drawing changed

| # | Section 7 said | Drawn | Kept or changed, and why |
|---|---|---|---|
| 1 | The acting member takes one step toward the monsters; the bar opens on that side at shoulder height with a tail, slides from the last member's spot, clamped 12 px inside; above them if no room | Built on the game's diagonal: the step (16 field units), the tail at the shoulder (Nara's at her head), the slide from the last member | Changed one thing: the bar opens left of the whole family group, not right beside the acting member. In the game's diagonal every member but slot 0 has others to their left, so a bar right beside Tom, Rose or Deedee would lie over the family; the group's left edge is the first free line. There is no room above anyone (the diagonal fills the right side top to bottom), so the "above" fallback is not used. |
| 2 | An empty lane of at least 22% for a bar of 210 to 240 px; a full plate for the aimed monster, a strip under the others; the ring moves to the plate | Built | Changed what the game's arrangement forces. The lane is what the game leaves: from the right edge of the monsters (and their strips) to the family group's left edge. With five monsters it is about 280 px on the Duo and the bar fits. With a boss drawn 2.5 times it is about 165 px, so the bar (236 px at least, or names wrap to three lines) lies over the boss's right edge (The Big One's lure and coin), never its face; the test checks the face. The full plate has one home, bottom left, moving to top left only when the Front row fills that corner; under the aimed monster it would cover its neighbours in the game's column. |
| 3 | The bar folds away on Use (150 ms), stays away through the move and monster turns, opens beside the next member; one caption line low on the scene; party row, turn bar, Combo bar stay | Built as written | Kept. The caption sits in the lane, above the party row. |
| 4 | No text on the scene; solid paper, ink edge, shadow; a ribbon behind the name; a 15% shade behind the open bar | Built | Kept. Checked on the pond, a night scene (Moon Club dome), a dark indoor scene (library) and a bright one (classroom): see section 7. |
| 5 | 44 px rows, 15 px names, nothing under 12.5 px; a row shows flavor picture and word, name, price; only the highlighted row opens; party cards with Pep pips only for the member up | Built | Changed the row's shape: the flavor word and the price sit on a second line under the name (with the Pet Peeve tag), because on one line at 15 px nearly every name wrapped. In the lane the game leaves, the Duo shows the open move and 4 or 5 more; "More below" marks the rest and the open move always stays in view (tested). |
| 6 | Upright: the list docks as a sheet under the scene, the party row between; sideways iPhone keeps the overlay with 4 rows and scrolls | Built last | Kept, with the plate and the Combos gauge also between the scene and the sheet, and the scene cut to 2:1 instead of 16:9 so the sheet gets 25 px more. iPhone upright: party cards 2 x 2 (four in a row cut "Deedee"). Sideways iPhone shows the open move plus 2 rows (the open move is as tall as two rows), not 4: the plan says so as a weak spot. |
| Finding | Two moves picked; no Use; tabs; repeats; "Shield" | Built | Kept, one change: no "Primary" line. The name ribbon heads the Primary moves and "Secondary: Craft Artist" is the one divider, as section 7 drew it; Details adds the Primary Vibe's name to the ribbon. |

## 3. Every row of the assessment's sections 2, 3 and 4

Section 2 (problems in what is drawn):

| # | Problem | Solution in the mock |
|---|---|---|
| 1 | Two moves look picked | One list, one gold banner; the Pep forecast on the acting card follows it (Crunchy: "5 → 1") |
| 2 | No way to use | Use pill in the open row, "tap again"; Enter on a keyboard |
| 3 | Three Vibe tabs | No tabs; two Vibes, as the game brings them |
| 4 | Tabs hide moves | All 7 in one list (Open-String Violin Screech and Masterpiece Portrait Makeover in view, tagged Pet Peeve against The Big One) |
| 5 | The same fact several times | Pet Peeve: row tag and plate. Pep change: acting card. Push: turn bar. Name: ribbon and card. Max HP: Details only |
| 6 | Pep pips wrong | 10 pips, ink, striped and green, with the number |
| 7 | "Shield" | Composure; the pips this move takes pulse |
| 8 | Pictures with no word | Every flavor picture has its word; Pet Peeves are picture and word chips; the crest, the crown and the tab pictures are gone. Turn bar faces stay pictures (b3look: read at a glance) |
| 9 | Pet Peeves plain purple | Chips in the flavor's own color with its picture, the same picture as the rows |
| 10 | The turn bar lost its marks | Ghost, "pushed back", "!" and "F" badges |
| 11 | "30%" | The push shows as the monster's face moving back on the turn bar, no percent |
| 12 | Dimmed move without a reason | "needs 2 more Pep" on the row; the Use pill says it when highlighted |
| 13 | Ring on the body | Ring on the plate |
| 14 | The Big One's own state | Statuses named on the plate always (Muffin-Tin Crown); Details adds turns left |

Section 3 (layout and build):

| # | Problem | Solution |
|---|---|---|
| 1 | Panel over the scene | Kept as Tom asked; the lane (section 2 row 2) keeps it off every monster, tested |
| 2 | Family squeezed | The family stands as the game stands it (its diagonal, bigger than in the mockup); the bar opens left of the group; aiming at family works on the cards (always clear) and on bodies |
| 3 | Text too small | 12.5 px floor, tested at five phone sizes |
| 4 | One shape | Six real sizes drawn and tested |
| 5 | Tap sizes | 44 px, tested (rows, strips, cards, tools, Use) |
| 6 | Long names | Wrap to two lines, never cut, tested ("Kingdom of Ten-Thousand Blankets", "Stunt-Double Squirrel Intercept") |
| 7 | Painted frames vs live text | CSS frames, live text; painted pieces listed in section 6 |
| 8 | Light panels on bright scenes | Solid panels, ink edges, shadow, the shade; measured (section 7) |
| 9 | A third look | Storybook for the battle screen only; section 5 says what the menu would need |

Section 4 (cases the game has):

| # | Case | Mock state | Solution |
|---|---|---|---|
| 1 | More than one monster | Five monsters | 3 Front, 2 Back; strips; "Back row" on the plate |
| 2 | Moves that do not aim at one monster | Every monster; floor | Every monster: every strip ringed with its own damage, the plate sums up. Random: strips ringed dashed, the plate says how many hops. Floor: the monsters' ground glows with "Wet-Floor Hazard goes here". Self, the whole family, neighbours and pairs light the cards they reach |
| 3 | Aiming at a family member | One family member | Lamplit card, ring and arrow on the body, forecast over the card |
| 4 | Statuses | Statuses | Plate: always by name. Strips and cards: with Details on. MARKED, NEXT TARGET, Knocked out: always on cards |
| 5 | A monster winding up | Winding up, Rose marked | Red "Winding up: Swamp Chomp" over The Big One, "!" on its face in the turn bar, MARKED on Rose's card; Crunchy's forecast says "Cancels Swamp Chomp" |
| 6 | Break and big results | Statuses (Log Lump Flustered) | "Flustered: takes 35% more" in place of the pips, stars over it, "F" on the turn bar; BREAK!, Knocks it out, Cancels, Resists as plate tags |
| 7 | Using a Combo | Combos 65%, 100% | "Combos" group at the top: Double Team at 50, Family Ruckus at 100, each "With <the next family member on the turn bar>" and its price in Combos |
| 8 | Someone knocked out | Rose knocked out | Grey card "Knocked out", body lying; Pick-Me-Up under "Anyone" for everyone, aimed at her card; "Back on their feet" over it |
| 9 | A free Skill | A free Skill | Only the allowed Skills (4 Pep or less) under "Free from Grace", each marked Free; no way out, as today |
| 10 | While a move plays | A move playing | Bar away, caption in the lane, damage pops on the monster |
| 11 | The end | End of the fight | "You win!" panel and Continue |
| 12 | Details on | Details switch | Section 4 |
| 13 | Rose Mode | Rose Mode switch | Picture (the game's emoji set) beside the word on every row, "Try this" on the recommended move, which opens highlighted |
| 14 | Other parties | A party of three with Nara | Tom, TNB, Nara; the bar sits beside Nara with its tail at her head. Bosses with 7 pips fit the pip row. Skill Lock is not drawn: it would replace the row's price with a coral "Locked" |
| 15 | Keys and gamepad | Any state, desktop | Up and down move the highlight, left and right step the aim, Enter uses; after a key the Use pill says "Enter" and a key line shows at the foot of the bar |

## 4. The Details switch

| Part | Off | On adds |
|---|---|---|
| Bar | Name, flavor word and kind, price, Pet Peeve tag, why it cannot be used; the open row's one line | Every row's one line; the open row's full description; the Primary Vibe on the ribbon |
| Plate | Name, HP, Composure, statuses by name, Pet Peeves, damage, the big tags | Max HP, turns left on each status, Composure lost, statuses the move leaves |
| Strips | Name, HP, pips, Pet Peeves | Statuses |
| Cards | Face, name, HP bar and HP; Pep on the acting card; MARKED, NEXT TARGET | Max HP, Pep of the others, statuses, "Back" for a Back row member |

## 5. If the menu follows (Tom's call; the menu keeps its look in this proposal)

| Menu part (m2.css) | Today | To follow the storybook look |
|---|---|---|
| Backdrop | Plum dusk | A painted book cover or the current scene, dimmed |
| Pages | Flat paper (`--paper`) | Parchment with the ink edge and double gold rule (`.pn` of app.css) |
| Type | Bricolage Grotesque display, Figtree text | Fraunces display, Figtree text |
| Selected row | Lamplight fill | Gold banner with notched ends |
| Tabs (Family, Vibes, Gear, Bag, System) | Pills | Ribbon bookmarks |
| Gauges | `.m2-gauge` | The Combos gauge (dark channel, gold fill) |
| Chips, buttons, switch | Pills, ink pill, green switch | Unchanged |
| Work | | One CSS change in the shared variables plus the font file; no layout change |

## 6. Painted pieces that would come from the Art Library (none made)

The mock draws every frame in CSS and that is the recommendation. If Tom later wants painted frames, these are the pieces, each one Art Library entry (never an outside image tool), cut to stretch (nine-slice: corners kept, edges repeated):

| # | Piece | Used by |
|---|---|---|
| 1 | Parchment panel with ink edge and double gold rule, nine-slice | Bar, plate, strips, cards, tools, end panel, sheet |
| 2 | Rolled scroll ends, a pair | Turn bar |
| 3 | Red Round ribbon with a swallowtail | Turn bar |
| 4 | Brown name ribbon with notched ends | The bar's header |
| 5 | Gold highlight banner with notched ends, stretchable middle | The open row |
| 6 | Combos gauge: dark wood channel with gold end caps and the 50 notch, plus the gold fill | Combos |
| 7 | Small brass corner diamonds | Panel corners |
| 8 | Gold face medallion ring | Turn bar faces, card faces |
| 9 | Gold aim arrow and the ground ring | Scene |
| 10 | Composure coin, full and empty | Plate, strips |
| 11 | Six flavor badges (Clobber, Sizzle, Drench, Razzle, Racket, Support) in the flavor colors | Rows, Pet Peeve chips |
| 12 | Red wind-up banner | Scene |
| 13 | Hanging string and tag for the tools | Tools |

## 7. Contrast (measured by the test)

| Check | Result |
|---|---|
| Ink #2B1A10 on parchment #F7EDD3 | 14.3:1 |
| Dimmed row text (ink at 60% on parchment) | 4.2:1 |
| Panel edges against the scene, 4 px outside every panel: pond, night, dark indoor, bright indoor, with 1 and 5 monsters, Duo and desktop | every sample at least 2.2:1 against the parchment or the ink edge (0 misses in 16 screens, 298 to 486 samples each) |
| Text straight on the scene | None (damage pops have an ink outline) |

## 8. Calls Claude made that Tom can overrule

| # | Call | The other way |
|---|---|---|
| 1 | The bar opens left of the whole family group, level with the acting member, its tail pointing at them; the acting member takes one step | Right beside the acting member (it would lie over the members to their left) |
| 2 | The aimed monster's full plate has one home, bottom left (top left when the Front row fills that corner); the others keep strips | The plate under the aimed monster |
| 3 | The bar is 236 to 290 px on the Duo, 340 on desktop, and may lie over a boss's edge (never its face) | 210 to 240 px, three-line names |
| 4 | Strips under each monster as the game's meters; with 4 or 5 monsters no Pet Peeve line on the strips | Pet Peeves on every strip (taller strips over the monster below) |
| 5 | Flavor word, Pet Peeve tag and price on a second line under the name | One line, more names wrap |
| 6 | Use is an ink pill beside the open row's line ("tap again"); in a narrow bar it gets its own line | A full-width gold bar |
| 7 | The Combos gauge sits under the tools, over the sky above the family (desktop: the top line), so the party row stands clear and the family's feet show | Above the cards as in the mockup (covers Rose's and Deedee's feet) |
| 8 | Short screens put the Combos gauge at the left end of the party row | Above the cards |
| 9 | The caption sits low in the lane | At the top under the turn bar |
| 10 | Fraunces (free font, SIL OFL) for names, headings and numbers; Figtree for the rest | The menu's Bricolage Grotesque |
| 11 | Monster statuses are named on the plate with Details off (b3look had them behind Details; The Big One's healing crown changes what you pick) | Behind Details, as 11-22 |
| 12 | The open row shows its one line (b3look kept it off the highlighted row because the tray said it; there is no tray now) | |
| 13 | No "Primary" line; the name ribbon heads the list | A "Primary" line (costs a row on the Duo) |
| 14 | Monster letters A to E on strips and the plate (on the scene for short and upright screens) | No letters |
| 15 | Upright: scene 2:1, then plate, party row, Combos, the list as a sheet; iPhone upright cards 2 x 2 | 16:9 scene |
| 16 | Rose Mode opens with the recommended move highlighted | The Basic |
| 17 | End panel title "You win!" (said once, on the panel) | |
| 18 | Tapping a family card that cannot be aimed at opens All details | Nothing happens |
| 19 | The game's field stands on the party row and fills the width it can (centred); the backdrop fills the whole screen | The field pinned to the screen's bottom (the party row would cover the lower members' legs) |
| 20 | Short sideways screens keep the bar left of the family even with a boss, so it covers part of the boss, face included | Open the bar on the family's far side on short screens (it then sits right of the acting member) |

## 9. Weak spots, said plainly

| # | Fact |
|---|---|
| 1 | With a boss (drawn 2.5 times by the game) the lane on the Duo is about 165 px, so the bar lies over the boss's right edge: on The Big One its lure and coin. Its face stays clear (tested). |
| 2 | On short sideways screens (Duo folded 678 x 445, iPhone 852 x 393) the field is small: the bar covers part of a boss, its face included, and shows the open move plus 1 or 2 rows; the rest scroll with "More below". Call 20 is the other way. |
| 3 | With five monsters the game stands them in two columns; a strip under one lies over the head of the one below it, as the game's meters do today. The monsters are about 100 px tall on the Duo. |
| 4 | The family stands in an overlapping diagonal; aiming at a body can pick the wrong one, so the cards are the sure way. |
| 5 | Details on lengthens every row: the list scrolls on every phone size. |
| 6 | Upright, the field in a 2:1 scene is small (The Big One about 110 px tall on the iPhone). |

## 10. Build cards (made in this push; models by claude/handoff-rules.md)

| Card | Does | Model, effort |
|---|---|---|
| t-b3story-decide | Tom picks: build as shown, build and make the menu follow, or change something first | Tom (decide) |
| c-b3story1 | The storybook screen in the game, Battle 3 only (`#battle.v3`): the overlay layout of section 1 at every size (container queries like b3-deck.css), the bar left of the family group at the acting member's shoulder, the acting member's one step (the scene draws it), the plate home, strips, turn bar marks, Combos, party row, caption, end panel, All details, the upright sheet; the look in CSS with Fraunces in `fonts/`; new words into `data/b3-ux-words.js`. Purges the old deck and tray layout. Rewrites `tools/b3_layout_test.py` with this plan's checks and the parts of `tools/b3_test.py` that drive the deck. May split into 1a (sideways) and 1b (upright and tests). | Sonnet 5.5, high (row C: the design is written, the code path is not, several engine files) |
| c-b3story2 | Scene marks and switches: aim ring and arrow, floor glow and label, wind-up banner, Flustered stars, letters on short screens, Rose Mode pictures and Try this, keys; retires card t-battleuxplay (the screen it tested is gone); the purge rule at the top of this plan (the mock, the prototype, their tests and buttons) | Sonnet 5.5, medium (row B: steps written by c-b3story1) |
| c-b3story-menu | Only if Tom picks the menu: section 5's table | Sonnet 5.5, medium (row B: one CSS table and a font) |
| t-b3storyplay | Tom plays three Battle Lab fights on the Duo and one on the iPhone, after c-b3story2 (look and feel only) | Tom (play) |

Not changed by any of them: where the party and the monsters stand (the game's field), rules, numbers, moves, monsters, the simulator, battle 2, battle animations (Tom's rule of 11-19).

## Exact to the mockup (b3storyx, 2026-11-28; this section wins over sections 1 to 10 where they differ)

Card c-b3story-exact, build b3storyx. Tom, 11-27 23:28, on the mock that build b3story made: "It looks nothing like the mockup. ... identify a way to mock this exactly as it is in the mockup. You just have to tap the ability a second time after it's focused to execute it." Still a proposal: no rule, number or engine file of the battle changed. Tom decides on card t-b3storyx-decide, which blocks the build card c-b3story1.

What was compared: Tom's mockup (`claude/battleux-mock2/tom-mockup-2026-11-27.jpg`, and at the Duo's width `tom-mockup-at-duo-width-951.jpg`) against the b3story mock at 951 x 648, state "Aimed at one monster" (his two screenshots of 11-27 23:29). The side by side picture of the result is `claude/battleux-mock2/compare-exact.jpg` (a copy is on the site: `battle-story/compare-exact.jpg`).

Fact about the two shapes: the mockup is a 4:3 picture, 951 x 713 at the Duo's width; the Duo unfolded sideways is 951 x 648. The 65 px that do not fit are sky. Rule used: the turn bar and the tools keep their distance from the top of the screen; everything else keeps its distance from the bottom. In the tables below, "On the Duo" is the mockup's own measurement moved by that rule, and nothing else.

How to read a position: left, top, right, bottom in screen px at 951 wide. "Kept from the picture" names the edges that must stay within 12 px of the "On the Duo" column (all, or l, t, r, b, cx for the centre across). The test reads this table: every edge within 12 px of "Now", and every kept edge within 12 px of "On the Duo".

### E1. Where each thing is and how big (measured in px)

| # | Thing | In the mockup (951 x 713) | On the Duo (951 x 648) | b3story had | Now | Kept from the picture | Why any difference from the picture |
|---|---|---|---|---|---|---|---|
| P1 | Turn bar: the scroll | 12,13,525,77 | 12,13,525,77 | 16,11,449,57 | 12,13,525,77 | all | |
| P2 | Turn bar: the big face of who is up | 30,15,90,75 | 30,15,90,75 | 36,10,84,58 | 30,15,90,75 | all | |
| P3 | Turn bar: the red Round ribbon | 282,17,331,81 | 282,17,331,81 | not drawn in this state | 281,17,331,81 | all | |
| P4 | Turn bar: the big face where the acting member lands | 442,15,502,75 | 442,15,502,75 | 347,15,385,53 (small, dashed) | 439,15,499,75 | all | |
| P5 | Tools: the 1x tag | 766,19,798,44 | 766,19,798,44 | 831,6,881,50 | 724,17,762,47 | t, b | The three tags are 1.2 times bigger for 13.5 px words. The row keeps its right end at 929, so this tag sits 42 px further left. |
| P6 | Tools: the Details tag | 806,19,884,44 | 806,19,884,44 | 706,6,824,50 | 773,17,877,47 | t, r, b | Same reason; its left end is 33 px further left. |
| P7 | Tools: the Exit tag | 892,19,929,44 | 892,19,929,44 | 888,6,943,50 | 885,17,929,47 | all | |
| P8 | The name over the list (Grace) | 459,193,544,222 | 459,128,544,157 | 371,60,465,90 (a brown ribbon) | 404,130,509,164 | t, b | It starts where the list starts, and the list is wider (P12). |
| P9 | The Basic card (tilted 2.8 degrees) | 455,235,684,296 | 455,170,684,231 | 387,100,603,163 (the first row of the list) | 395,171,681,235 | t, r, b | 1.25 times wider, as the list. |
| P10 | The BASIC ATTACK plaque | 520,229,617,254 | 520,164,617,189 | a small Basic tab on the row | 475,164,603,192 | t, b | Centred on the wider card; capitals at 12.5 px. |
| P11 | The tab with the Vibe's name | 468,314,584,337 | 468,249,584,272 | none | 407,240,558,264 | t, b | Starts where the list starts; 13.5 px words. |
| P12 | The list's frame | 456,329,683,517 | 456,264,683,452 | 377,72,613,570 (one tall bar) | 396,260,680,481 | t, r | 284 wide instead of 227 and 221 tall instead of 188: rows of 44 px with 13.5 px names and 12.5 px small words need it. It grows to the left and down; the right edge stays at the family, the top stays. |
| P13 | The first row of the list | 468,346,666,384 | 468,281,666,319 | 387,165,603,209 | 408,266,668,312 | r, b | 46 tall (the picture's is 38). |
| P14 | The gold banner (the piece as cut, tails included) | 438,380,697,434 | 438,315,697,369 | 375,213,615,390 (a box with Use inside) | 378,310,698,371 | t, r, b | Wider with the list. |
| P15 | The note with the move's one line | 472,427,664,460 | 472,362,664,395 | inside the gold box | 412,366,664,412 | t, r | Two lines of 13 px. |
| P16 | The Big One | 48,195,385,512 | 48,130,385,447 | 86,93,475,475 | 52,130,376,447 | all | The game's own picture of it has a slightly different outline. |
| P17 | The damage ring on the monster | 181,341,261,421 | 181,276,261,356 | 288,513,344,569 (on the plate) | 170,266,270,366 | all | Same centre; 1.2 times bigger so the word under the number is 12.5 px. |
| P18 | The first chip beside the ring | 237,394,320,413 | 237,329,320,348 | a tag on the plate | 239,333,358,355 | l, t, b | 12.5 px capitals. |
| P19 | The monster's plate | 119,531,328,622 | 119,466,328,557 | 8,490,358,639 | 96,466,351,590 | t, cx | 1.22 times wider (12.5 px words), and one line taller: the statuses the monster carries (Muffin-Tin Crown). |
| P20 | The Combo plaque | 585,551,714,579 | 585,486,714,514 | 627,66,943,112 (a box at the top right) | 592,483,708,515 | all | |
| P21 | The Combo gauge (the piece as cut, with its 7 px clear edge) | 440,552,860,616 | 440,487,860,551 | 748,74,929,88 (a thin track) | 440,487,860,551 | all | |
| P22 | The 50% mark under the gauge | 546,606,640,628 | 546,541,640,563 | words in the box | 508,541,661,564 | t, b, cx | 12.5 px capitals, and the game's name Double Team. |
| P23 | The 100% mark under the gauge | 657,607,790,628 | 657,542,790,563 | words in the box | 666,541,838,564 | l, t, b | 12.5 px capitals. |
| P24 | Grace's card (raised: her turn) | 434,637,528,688 | 434,572,528,623 | 364,576,542,640 | 430,570,534,631 | all | |
| P25 | Tom's card | 538,648,637,695 | 538,583,637,630 | 548,576,675,640 | 540,576,644,637 | all | |
| P26 | Rose's card | 648,648,748,695 | 648,583,748,630 | 682,576,809,640 | 650,576,754,637 | all | |
| P27 | Deedee's card | 758,648,858,695 | 758,583,858,630 | 815,576,943,640 | 760,576,864,637 | all | |
| P28 | The Pep pill under the acting card | 443,686,520,703 | 443,621,520,638 | none (5 to 1 inside the card) | 442,628,522,647 | all | |
| P29 | Grace | 682,328,748,497 | 682,263,748,432 | 618,238,700,436 | 680,263,750,432 | all | |
| P30 | Tom | 735,343,802,525 | 735,278,802,460 | 700,262,777,479 | 735,278,801,460 | all | |
| P31 | Rose | 810,414,850,540 | 810,349,850,475 | 766,374,818,523 | 808,349,852,475 | all | |
| P32 | Deedee | 850,397,908,566 | 850,332,908,501 | 808,354,883,562 | 849,332,909,501 | all | |

### E2. The look: frames, fonts, colors, ribbons, the banner, the ring

A nine-slice is one small picture of a frame cut into nine parts: the four corners keep their size, the four edges and the middle stretch, so one painted frame fits any box.

| # | Part | b3story had | The mockup shows | Now |
|---|---|---|---|---|
| L1 | Frames | One parchment panel drawn in CSS on everything: ink edge, double gold rule, brass diamonds | Each thing in its own painted frame | Each frame is cut out of the mockup picture and stretched as a nine-slice, with live text on top (table E4) |
| L2 | Turn bar | A box with two bars at its ends; faces 38 and 48; the landing face small and dashed; the words "pushed back" | A paper scroll with rolled ends; faces 38 and 60 in a gold ring; the red stitched Round ribbon; a dashed arrow to a big landing face | As the mockup. The bar ends at the landing face when it lies past the ribbon. A pushed monster's face moves back with a coral ring and no words (the chip on the monster says it) |
| L3 | Tools | Three boxes 44 tall: Details, 1x, Exit | Three small tags hanging on strings from the top edge: 1x, Details, Exit; a dark switch with a gold knob | As the mockup; each tag's painted part is 30 tall inside a 44 px tap area |
| L4 | The name | Cream letters on a brown ribbon, Fraunces 19 px | Big gold serif letters with a brown outline, straight on the scene, about 33 px | Fraunces 34 px, gold from light to deep, brown outline and shadow. The one place words sit on the scene, as in the picture; the outline carries it on any background |
| L5 | The Basic | The first row of the list with a tab "Basic" | Its own card over the list, tilted, with a BASIC ATTACK plaque and a green +2 PEP pill hanging over its right end | As the mockup |
| L6 | The list | One bar from top to bottom of the lane with a tail and a shade behind it | A maroon framed panel, the Vibe's name on a tab, three rows in view | As the mockup. No tail, no shade. The second Vibe's moves follow in the same list under a line; "More below" sits on the bottom edge |
| L7 | A row | Name, and under it the flavor word, the Pet Peeve tag and the price | Picture, name, price pill at the top right; under the name the flavor word and kind, then the Pet Peeve tag | As the mockup |
| L8 | The highlighted move | A gold box with notched ends that grows to 177 px tall with the line and the ink Use pill inside | A gold ribbon banner with folded tails, as tall as one row, hanging over both sides of the frame; the line on a paper note under it | As the mockup. No Use pill |
| L9 | A move that costs too much | Purple price pill, dimmed, "needs 2 more Pep" on a fourth line | Coral price pill, dimmed | Coral pill, dimmed, and "needs 2 more Pep" in place of the kind line |
| L10 | The forecast | A dark ring on the plate, tags under it | On the monster: a dark disc in two gold rings with four gold points, and dark chips with a gold edge beside it | As the mockup, on any monster at least 190 px tall. A small monster keeps the ring on its plate (the ring would hide it) |
| L11 | The plate | A wide panel in the bottom left corner, Fraunces name, letter in an ink disc | A gold filigree plate centred under the monster: crest, bold name, HP bar, coins, Pet Peeves as outlined chips | As the mockup. The crest holds the monster's letter. Pet Peeves are outlined purple chips that keep their flavor picture |
| L12 | Combos | A small box at the top right: "Combos 30%", a thin track | A wide ornate gauge over the party cards with a crown, a plaque "COMBO 65%", two marks under it, the reached one lit | As the mockup. The lit mark is how a Combo is used (E3) |
| L13 | Party cards | The acting card 178 wide with an ink ring, the others 127; Fraunces names; Pep only on the acting card | Four equal cards, the face in a gold ring on the corner, name, HP, Pep coins on every card; the acting card raised with a pill under it | As the mockup: 104 wide each, 10 Pep coins on every card, the pill shows the highlighted move's result ("4 → 0 Pep") |
| L14 | Fonts | Fraunces for every name, heading and number; Figtree for the rest | A serif only for the name over the list; a bold sans everywhere else | Fraunces for the name over the list (and the end panel's title); Figtree for everything else: names 800, moves 700 at 13.5 px, small words 500 at 12.5 px |
| L15 | Colors | Parchment #F7EDD3, ink #2B1A10, plum pills, gold #F2B632 | Warmer parchment, maroon frame, deeper gold, dark brown chips | Parchment rgb(238,221,186) sampled from the picture; maroon and gold come with the cut frames; price pill plum #6D4470, coral #B4503F, green #2F7D4A with a gold edge; chips #5B4630 with edge #C9A35F and words #F6E2AD |
| L16 | Where everyone stands | The game's 576 x 324 field: the family in a diagonal, The Big One drawn 2.5 times | The Big One fills the left third; the family stands in a row on the right | From the picture (P16, P29 to P32). Nobody steps forward and there is no ring under the acting member: the name over the list, the raised card and the big face say who is up |
| L17 | Aim marks | A gold arrow over and a ring under the aimed monster, always | None (one monster) | Arrow and ring only when more than one monster stands |

### E3. The interaction

| Tap | What happens |
|---|---|
| A move that is not highlighted | It becomes the gold banner, its one line shows on the note under it, the forecast moves to it. Nothing is used |
| The highlighted move (the banner, its note, or the Basic card when it is highlighted) | It is used. There is no Use button anywhere (the test fails if one exists) |
| A monster | Aims at it |
| A lit mark under the Combo gauge | Highlights that Combo: the mark gets a dark ring and the Combo shows as the banner at the top of the list with who it is with. A second tap on the mark or the banner uses it |
| Keys | Up and down move the highlight, left and right step the aim, Enter uses |

### E4. The pieces cut from the mockup, and what the Art Library would make later

Cut by `python3 -I claude/battleux-mock2/src/cut_ui.py` (pillow, numpy, OpenCV; no outside image tool) into `battle-story/ui/`, with the painted words painted out; the rules are in `claude/battleux-mock2/src/ui.css`. For this mock only. Each piece in the left column would later be one Art Library entry, painted flat, without words, on a plain background, with its corners kept clear for a nine-slice.

| # | Piece cut from the picture | File | Used for |
|---|---|---|---|
| 1 | The scroll: two rolled ends and the paper band | scroll.webp | Turn bar |
| 2 | The red stitched ribbon | ribbon.webp | Round marker |
| 3 | A hanging tag, and its string | tag.webp, string.webp | Tools |
| 4 | The Basic card's frame | basic.webp | Basic card |
| 5 | The plaque | plaque.webp | BASIC ATTACK |
| 6 | The maroon list frame | panel.webp | The list, the end panel, All details |
| 7 | The gold banner with folded tails | banner.webp | The highlighted move |
| 8 | The gold filigree plate | plate.webp | The monster's plate |
| 9 | The Combo plaque with its curls | comboplaque.webp | COMBO 65% |
| 10 | The gauge: ornate left end, dark channel, crown | gauge.webp | Combo bar |
| 11 | The gold fill | fill.webp | Combo bar |

Drawn in the page for now (CSS or SVG), and painted later as Art Library entries too: the damage ring (the picture's own ring is half under its chips), the crest, the Composure coin (full and empty), the Pep coin (kept, spent, gained), the gold face ring, the Vibe tab, the row's thin frame, the paper note, the party card, the dark and lit chips, the price pills, the switch.

### E5. The rules that were kept, and where the picture could not be matched without breaking one

| Rule | Kept? | One line |
|---|---|---|
| Text at least 12.5 px on a phone | Kept at 951 x 648 and on every smaller size | The picture's small words are 9 to 11.5 px at the Duo's width, so the list, the plate, the tags, the chips and the cards are bigger than in the picture (the "Why" column of E1). On a screen a little narrower than 951 (Firefox on the Duo shows 867 x 669) the whole design is shown scaled down to fit, so 12.5 px words measure 11.4 px there: scaling keeps the picture's arrangement, the other way lays the list over the monster's forecast |
| Tap targets of 44 px | Kept | The tags and the Combo marks are painted smaller than 44 px, as in the picture; their tap area is 44 px or more |
| Every picture with its word | Kept | The picture's two picture-only tabs are not drawn, the crest holds the monster's letter, the dumpling picture is the Support flavor picture with its word. The crown on the gauge is part of the gauge's painting, not a button |
| No tabs hiding moves | Kept | The picture's three tabs would hide four of Grace's seven moves. One tab names the Primary Vibe; the Secondary Vibe's moves follow in the same list |
| Every fact shown once | Kept | Not copied from the picture: "(+2 PEP)" a second time in the pill, "115 / 115 HP" (max HP stays behind Details), "pushes foe back 30%" beside "30% PUSH" |
| The game's words | Kept | Composure for the picture's "Shield" (a shield is another thing in the rules), "damage" for "Dmg", "Pushed back" for "30% PUSH" (a push halves when repeated, so a fixed number would be wrong), "Double Team" for "DOUBLE!", 10 Pep coins for the picture's 8 and 4 |

Not from the picture because the game's art is the game's: The Big One and the family are the game's own still pictures (for this page only), the backdrop is the game's pond, the faces are cut from those stills.

### E6. Calls Claude made that Tom can overrule

| # | Call | The other way |
|---|---|---|
| X1 | A turn opens with the Basic highlighted (as approved 11-21), so one tap on the Basic uses it | A turn opens with nothing highlighted: every move takes two taps |
| X2 | No words "tap again" on the screen, as in the picture | A small hint on the note under the banner |
| X3 | A Combo is used from its lit mark under the gauge (the picture lights "50% DOUBLE!" at 65%); it is not a row of the list until it is highlighted | Combos as the first rows of the list, as b3story |
| X4 | The forecast ring sits on the monster only when the monster is at least 190 px tall | Always on the monster |
| X5 | The plate keeps what b3story put on it and the picture lacks: the HP number and the statuses by name (Muffin-Tin Crown changes what you pick) | The picture's four lines only |
| X6 | With two to five monsters they share The Big One's ground: Front row nearer the family, Back row behind on the left, a small parchment plate under each; the full plate moves under the turn bar if monsters stand on its place | Another arrangement (the picture draws one monster) |
| X7 | The 65 px that the Duo lacks are taken from the sky | Squeezing the whole picture (everything 9% smaller) |
| X8 | While a move plays, the caption sits where the list was, low, above the Combo bar | At the top |
| X9 | "More below" sits on the list's bottom edge | An arrow |

### E7. The other sizes, the states, the check

| Thing | Fact |
|---|---|
| States | All 18 are kept (the list on the page). "As in Tom's mockup: aimed at one monster" is the picture's own state; the page opens on it. Combos 65% and 100% now show the lit marks |
| Desktop (1440 x 900) and any bigger screen | The same design scaled up as one piece; extra width goes between the monsters and the list, extra height to the sky |
| Short sideways screens (Duo folded 678 x 445, iPhone 852 x 393) | The same pieces, packed tighter: scene smaller, the list between the monsters and the family, the plate over the monster's feet, the Combo bar as a parchment box left of the cards. Weak spot as before: the plate and the list cover part of a boss |
| Upright (466 x 657, 393 x 852) | The scene on top, then the plate, the cards, the Combo box, and the list docked under them with the name beside the Basic card |
| Check | `python3 tools/b3story_test.py`: everything it checked before, plus every row of E1 at 951 x 648 read from this table (12 px), no Use button in any state, first tap highlights, second tap uses, one tap uses the pre-highlighted Basic, a tap on a lit Combo mark, a tap on a monster aims |
| Build | `python3 -I claude/battleux-mock2/src/cut_ui.py` (only when a frame changes), then `python3 -I claude/battleux-mock2/src/build.py` |

### E8. Cards (these replace section 10)

| Card | Does | Model, effort |
|---|---|---|
| t-b3storyx-decide | Tom looks at the mock beside his mockup and picks: build it in the game with these frames, make the frames in the Art Library first, or change something first | Tom (decide) |
| c-b3story1 (rewritten) | Builds this version into the game's new battle (Battle 3 only): the arrangement of E1 at 951 x 648 and its scaled and packed forms, the look of E2, the taps of E3; purges the old deck and tray; rewrites `tools/b3_layout_test.py` with this plan's checks. Where the party and the monsters stand in a fight changes to the picture's arrangement (E1 P16, P29 to P32), which is the one thing here that touches `engine/b3-play.js` | Sonnet 5.5, high (row C) |
| c-b3story2 | Scene marks, Rose Mode, keys; retires t-battleuxplay; the purge rule at the top of this plan, which now also covers `battle-story/ui/`, `battle-story/compare-exact.jpg`, `cut_ui.py` and `ui.css` if the game has its own copies of the frames | Sonnet 5.5, medium (row B) |
| t-b3storyplay | Tom plays three fights on the Duo and one on the iPhone, after c-b3story2 | Tom (play) |

## Fine tune 2 (b3storyf, 2026-11-29; this section wins over "Exact to the mockup" where they differ)

Card c-b3story-fine, build b3storyf. Tom, 11-29 23:28, with a new comp: "Tom's updated comp is attached to this message. It replaces claude/battleux-mock2/tom-mockup-2026-11-27.jpg as the target." Then 23:42, with a second version of it: "Removed the pet peeve banner over the enemy and changed the style of the pushed back." The 23:42 version is the target and is the file `claude/battleux-mock2/tom-mockup-2026-11-29.jpg` (951 px wide: `tom-mockup-2026-11-29-at-duo-width-951.jpg`, made as the 11-27 one: Lanczos, JPEG 90). The two versions differ only on the monster's chips; everything else was measured on both and is the same within 2 px. Still a proposal: no rule, number or engine file of the battle changed.

What was compared: the 11-27 picture, the new comp and the mock that build b3storyx made, at 951 x 648, state aim_one (the other states the comp shows are the same state). The side by side picture of the result is `claude/battleux-mock2/compare-fine.jpg` (a copy is on the site: `battle-story/compare-fine.jpg`). It replaces `compare-exact.jpg` of section E (both copies deleted).

How to read: positions are left, top, right, bottom in screen px at 951 wide. The comp is 951 x 713; the Duo is 951 x 648; as before, the turn bar and the tools keep their distance from the top and everything else from the bottom (65 px of sky go). "Off" is the largest distance of a held edge from the comp, before this build and now. "Held" names the edges the test holds within 12 px of the comp (all, or l, t, r, b, cx). `tools/b3story_test.py` reads this table. Rows are sorted by how far the mock was from the comp, new pieces first.

### F1. Where each thing is and how big (measured in px)

| # | Thing | Comp (951 x 713) | Comp on the Duo (951 x 648) | Mock before (b3storyx) | Mock now (b3storyf) | Off before → now | Kind | Held | Left to, and notes |
|---|---|---|---|---|---|---|---|---|---|
| F1 | Combo medallion (65%) | 220,611,277,667 | 220,546,277,602 | none | 220,546,277,602 | new → 0 | new piece; drawn in the page | all | done. The percentage moves off the plaque into a gold disc. |
| F2 | Plaque on the note (flavor word) | 730,273,807,291 | 730,208,807,226 | none | 719,210,818,230 | new → 4 | new piece to cut (nplaque.webp); change of text | t,b,cx | retired 11-30 (b3storyu): the note and the band's tail became one ribbon |
| F3 | Pet Peeve chip on the monster | none | none | 239,333,358,355 | none | gone → gone | removed | - | done. Tom 11-29 23:42 took it out. The fact stays once: Weak! 1.5x on the row. |
| F4 | Vibe 2 banner (2, picture, Craft Artist) | 370,390,420,515 | 370,325,420,450 | none | 367,321,420,467 | new → 17 | new piece to cut (vban2.webp, vban2-art.webp) | all | c-b3story-fine1. Replaces the line "Secondary: Craft Artist" in the list. |
| F5 | Rail between Basic and Vibe 1 | 374,233,656,249 | 374,168,656,184 | none | 370,169,657,179 | new → 5 | new piece to cut (rail.webp) | all | done |
| F6 | First Vibe 2 row (Open-String Violin Screech) | 423,393,637,435 | 423,328,637,370 | none | 423,321,637,365 | new → 7 | position | all | done. Was below the fold of the scroll. |
| F7 | Last row (Masterpiece Portrait Makeover) | 423,478,637,517 | 423,413,637,452 | none | 423,409,637,467 | new → 15 | position | all | c-b3story-fine1. Was below the fold. |
| F8 | Tool: Mock states (mock only) | 627,18,720,45 | 627,18,720,45 | none | none | new → not checked | change of style | - | -. Drawn as a tag, as the comp. Not checked: the test opens the page without it. |
| F9 | Monster plate (frame, name, HP number) | none | none | 96,466,351,590 | none | gone → gone | removed | - | done. Under one monster on a wide screen the comp has no plate. With several monsters, and on short and upright screens, the plate stays (nothing in the comp says otherwise). |
| F10 | Combo gauge (track, gold fill, two pins) | 35,657,372,680 | 35,592,372,615 | 440,487,860,551 | 35,592,372,615 | 488 → 0 | position and size; drawn in the page | all | done. Moved from over the party cards to the bottom left, under the monster. |
| F11 | Combo ribbon (COMBO) | 107,620,302,655 | 107,555,302,590 | 592,483,708,515 | 107,555,302,590 | 485 → 0 | new piece to cut (cribbon.webp) | all | done. The cream ribbon with curled tails replaces the dark plaque; COMBO in the serif. |
| F12 | Family Ruckus mark | 306,685,422,707 | 306,620,422,642 | 666,541,838,564 | 306,620,425,641 | 416 → 3 | position; change of text | all | done. Same. |
| F13 | Double Team mark | 151,685,260,707 | 151,620,260,642 | 508,541,661,564 | 151,620,258,641 | 401 → 2 | position; change of text | all | done. Cream pill, the name only ("50% ·" dropped: the pin on the gauge shows where). |
| F14 | Note with the move's line | 673,276,864,336 | 673,211,864,271 | 412,366,664,412 | 673,212,864,272 | 261 → 1 | new piece to cut (note.webp); position | all | retired 11-30 (b3storyu): the note and the band's tail became one ribbon |
| F15 | BASIC badge on the spine | 369,197,420,232 | 369,132,420,167 | 475,164,603,192 | 368,127,422,167 | 183 → 5 | new piece to cut (badge.webp) | all | done. Replaces the BASIC ATTACK plaque and the tilted card. |
| F16 | Gold band of the highlighted move, with its tail | 419,290,880,330 | 419,225,880,265 | 378,310,698,371 | 419,226,880,264 | 182 → 1 | new piece to cut (band.webp) | all | retired 11-30 (b3storyu): the note and the band's tail became one ribbon |
| F17 | Damage forecast on the monster | 262,178,336,258 | 262,113,336,193 | 170,266,270,366 | 258,110,338,194 | 173 → 4 | new piece; drawn in the page; change of text | all | done. The ring becomes a comic burst, 21 DAMAGE, at the top right of the head. |
| F18 | List frame (wood, spine, rails) | 373,182,653,527 | 373,117,653,462 | 396,260,680,481 | 373,117,653,471 | 143 → 9 | new piece to cut (wood.webp, rail.webp); position and size | all | done. One frame for all seven moves; no tab, no scroll at 951 x 648. |
| F19 | Vibe 1 banner (1, picture, Squishy Collector) | 370,247,420,368 | 370,182,420,303 | 407,240,558,264 | 367,179,420,311 | 138 → 8 | new piece to cut (vban1.webp, vban1-art.webp) | all | done. Replaces the Vibe tab. The picture is cut too (Grace only; others get a star). |
| F20 | Pet Peeve pictures | 127,581,203,602 | 127,516,203,537 | 108,560,318,580 | 127,520,365,541 | 115 → 4 | cannot match (picture with word) | l,t,b | done. Each picture keeps its word: Pet Peeves, Razzle, Racket. The comp has the pictures only. |
| F21 | First Vibe 1 row (NeeDoh Stretch Pass) | 423,248,637,283 | 423,183,637,218 | 408,266,668,312 | 423,179,637,223 | 94 → 5 | position and size; change of text | all | done. Price as Pep coins; no kind line. |
| F22 | Turn bar: the scroll | 12,15,458,78 | 12,15,458,78 | 12,13,525,77 | 12,15,458,78 | 67 → 0 | size | all | done. Shorter: four faces before the ribbon. |
| F23 | Basic row | 423,198,637,234 | 423,133,637,169 | 395,171,681,235 | 423,125,637,169 | 66 → 8 | position and size; change of text | all | done. A plain row in the frame, price "↑ Pep" in green. |
| F24 | Turn bar: Round ribbon | 229,20,268,76 | 229,20,268,76 | 281,17,331,81 | 230,20,269,76 | 63 → 1 | position and size | all | done; warm parchment on wide screens since b3storyt2 |
| F25 | Turn bar: landing face | 377,17,437,77 | 377,17,437,77 | 439,15,499,75 | 377,17,437,77 | 62 → 0 | position | all | done |
| F26 | Name over the list | 380,145,483,173 | 380,80,483,108 | 404,130,509,164 | 380,76,485,110 | 56 → 4 | position | all | done. The letters; the element is 34 px tall around them. |
| F27 | Composure coins | 127,561,222,574 | 127,496,222,509 | 180,515,276,529 | 127,499,223,512 | 54 → 3 | position | all | done |
| F28 | Pushed back! on the monster | 223,383,350,472 | 223,318,350,407 | 239,333,358,355 | 223,315,348,409 | 52 → 3 | change of style; drawn in the page | all | done. Tom 11-29 23:42: a starburst, tilted, on the belly. Any other forecast word (cancels, knocks out, Composure break) uses the same burst. |
| F29 | The Big One | 50,213,327,517 | 50,148,327,452 | 52,130,376,447 | 33,148,344,452 | 49 → 0 | cannot match (the game's own picture) | t,b,cx | done. Same height and centre; the game's picture is wider than the comp's drawing. |
| F30 | Pep pill under the acting card | 479,696,556,710 | 479,631,556,645 | 442,628,522,647 | 472,626,558,644 | 37 → 7 | position | all | done |
| F31 | Grace's card (acting, gold) | 460,630,570,700 | 460,565,570,635 | 430,570,534,631 | 460,565,570,635 | 36 → 0 | position and size | all | done. Gold frame and glow, face inside, a pointer on top. |
| F32 | Tom's card | 570,644,675,700 | 570,579,675,635 | 540,576,644,637 | 575,579,678,635 | 31 → 5 | position | all | done |
| F33 | Deedee's card | 789,644,895,700 | 789,579,895,635 | 760,576,864,637 | 792,579,895,635 | 31 → 3 | position | all | done |
| F34 | Rose's card | 680,644,784,700 | 680,579,784,635 | 650,576,754,637 | 683,579,787,635 | 30 → 3 | position | all | done |
| F35 | Monster HP bar | 127,538,260,556 | 127,473,260,491 | 148,500,281,508 | 127,473,260,491 | 27 → 0 | position and size | all | done. 18 px tall, dark edge. The number shows with Details on. |
| F36 | Grace | 680,345,740,500 | 680,280,740,435 | 680,263,750,432 | 678,280,742,435 | 17 → 2 | size | all | done. The family is about 7% smaller. |
| F37 | Rose | 807,430,847,547 | 807,365,847,482 | 808,349,852,475 | 807,365,847,482 | 16 → 0 | size | all | done |
| F38 | Deedee | 847,410,907,569 | 847,345,907,504 | 849,332,909,501 | 848,345,906,504 | 13 → 1 | size | all | done |
| F39 | Tom | 735,355,797,530 | 735,290,797,465 | 735,278,801,460 | 735,290,797,465 | 12 → 0 | size | all | done |
| F40 | Tool: 1x | 733,18,771,45 | 733,18,771,45 | 724,17,762,47 | 728,17,762,45 | 9 → 9 | position | all | done |
| F41 | Tool: Details | 782,18,882,45 | 782,18,882,45 | 773,17,877,47 | 777,17,879,45 | 9 → 5 | position | all | done |
| F42 | Tool: Exit | 890,18,933,45 | 890,18,933,45 | 885,17,929,47 | 890,17,932,45 | 5 → 1 | position | all | done |
| F43 | Turn bar: first small face | 95,28,135,68 | 95,28,135,68 | 98,26,136,64 | 95,27,135,67 | 4 → 1 | size | all | done. 40 px faces. |
| F44 | Turn bar: big face of who is up | 30,17,90,77 | 30,17,90,77 | 30,15,90,75 | 30,17,90,77 | 2 → 0 | none | all | done |

### F2. What the words say (change of text)

| # | Was | Comp, and now |
|---|---|---|
| W1 | A price pill "3 Pep" | Pep coins and the word Pep: gold coins for Pep Grace has, empty rings for Pep she lacks (coral when she cannot pay), rings on the gold band |
| W2 | The Basic's "+2 PEP" pill | A green up arrow and Pep. How much shows in the pill under her card ("4 → 6 Pep") |
| W3 | A Pet Peeve tag and a kind line ("Racket skill") under each name | "Weak! ♥ 1.5x" in red under the price when the move hits a Pet Peeve; no kind line (the flavor word is on the note's plaque, and on every row with Details on) |
| W4 | "needs 2 more Pep" on the row | The empty coins say it; the note adds "Needs 2 more Pep." when that move is highlighted |
| W5 | The move's line under the gold banner | On the paper note beside the list, under a dark plaque with the flavor picture and word (RACKET) |
| W6 | COMBO 65% on one plaque | COMBO on the cream ribbon, 65% in the gold medallion |
| W7 | "50% · DOUBLE TEAM", "100% · FAMILY RUCKUS" | DOUBLE TEAM, FAMILY RUCKUS (the pins on the gauge mark 50% and 100%) |
| W8 | The ring "21 damage" and chips "1.5X PET PEEVE", "PUSHED BACK" | The burst 21 DAMAGE; one starburst PUSHED BACK! (Tom 23:42 removed the Pet Peeve chip) |
| W9 | The plate: name, HP number, Composure, Pet Peeves | No plate under one monster: the HP bar, the coins, the Pet Peeves (the HP number with Details on) |
| W10 | Five faces before the ribbon | Four faces, the ribbon, the dashed arrow, the landing face |
| W11 | Tom 132 HP | The 23:42 comp also says 132 (the 23:28 one said 152) |

### F3. Where the comp could not be matched without breaking a rule

| Rule | Where | One line |
|---|---|---|
| Text at least 12.5 px on a phone | Names in the list | The comp's letters are narrower than Figtree at 13 px, so names it shows on one line take two (the price and the Weak! line float right, so the second line runs beside them). One name, Masterpiece Portrait Makeover, takes three: rows F4 and F7, left to card c-b3story-fine1 |
| Tap targets of 44 px | Rows | The comp's rows are 36 to 41 px apart; the mock's are 44 (the painted row is 38 inside its 44 px tap area), so the frame is 9 px taller |
| Every picture with its word | Pet Peeves under the monster (F row "Pet Peeve pictures") | The comp shows three pictures with no words; each keeps its word |
| Every picture with its word | The flavor picture on each row | Call X10 below: the comp drops the word from the rows; the word is on the note's plaque for the highlighted move and on every row with Details on |
| The game's own pictures | The Big One | Same height and centre as the comp; the game's picture is wider than the comp's drawing (and has no splash) |
| No tabs hiding moves | | Kept, and easier: the comp has no tabs at all, all seven moves show in one frame |
| Every fact shown once | | Kept, and easier: the Pet Peeve is now said once on the row (W8) |

### F4. The pieces cut from the comp (`python3 -I claude/battleux-mock2/src/cut_fine.py`, into `battle-story/ui/`, rules in `ui2.css`)

| Piece | File | Used for |
|---|---|---|
| The wooden frame with its spine | wood.webp | The list |
| The rail with bolts | rail.webp | Between sections |
| The green badge | badge.webp | BASIC (and COMBO, ANYONE, FREE when those sections show) |
| The gold and maroon banners with the number medallions | drawn in `callouts.css` since b3storyu2 (the cut pieces vban1.webp and vban2.webp are deleted) | Vibe 1 and Vibe 2 |
| The dumpling and the brush pictures | vban1-art.webp, vban2-art.webp | Grace's two Vibes (other members get a star until the Art Library makes theirs) |
| The gold band with the folded tail | band.webp | The highlighted move |
| The paper note with rolled ends, and its dark plaque | note.webp, nplaque.webp | The move's line, the flavor word |
| The cream ribbon | cribbon.webp | COMBO |

Drawn in the page: the damage burst, the starburst, the Combo medallion, gauge and pins, the cream marks, the HP bar, the gold acting card. Purged (the 11-29 comp replaced them; their cut code is gone from cut_ui.py): basic.webp, plaque.webp, banner.webp, comboplaque.webp, gauge.webp. Each piece would later be one Art Library entry, as section E4 says.

### F5. Calls Claude made that Tom can overrule

| # | Call | The other way |
|---|---|---|
| X10 | Rows show the flavor picture without its word (as the comp); the word is on the note's plaque and on every row with Details on | A short flavor word under each name (rows grow, the list scrolls) |
| X11 | The note sits beside the highlighted row even when that row is low in the list, over the family | The note stays at one height above the family's heads, the band's tail bending to it |
| X12 | With several monsters, and on short and upright screens, the old plate stays (the comp shows one monster at 951 only) | The plateless look everywhere |
| X13 | Muffin-Tin Crown (a status the monster carries) shows beside the coins; the comp has none | Statuses only with Details on |
| X14 | When the list cannot fit beside the note (a Combo or Pick-Me-Up section added), the note goes back under the row and the list scrolls | Keep the note beside and let the frame grow down over the field |

### F6. The other sizes

The comp is drawn at 951 only. The five other sizes use the same new pieces (the frame, spine, banners, coins, Weak! line) and keep their own arrangement from section E7: the Combo box, the plate and the inline note. They were checked for the rules (text size, taps, nothing cut, nothing off screen), not against the comp.

Weak spot, left to card c-b3story-fine1: with five monsters (state five) the full plate of the aimed monster had to move above the Combo bar, which now sits under the monsters, and there it covers Log Lump's small plate.

### F7. Cards

| Card | Does | Model, effort |
|---|---|---|
| t-b3storyf-decide | Tom looks at compare-fine.jpg and the mock on the Duo and answers: finish the last rows, make the frames in the Art Library first, or change something first. Blocks c-b3story-fine1 | Tom (decide) |
| c-b3story-fine1 | Batch 1 of 1 of the rows left over: F4 and F7 (the name on three lines), and the five-monster plate (F6). Then the test passes with no failure and the known_fail flag goes | Sonnet 5.5, high |
| t-b3storyf-play | After c-b3story-fine1: Tom plays the mock on the Duo beside his comp; All good starts the build in the game. Blocks c-b3story1 | Tom (play) |
| c-b3story1 | Builds the 11-29 version in the game (Fine tune 2 wins over E1 to E8); waits on t-b3storyf-play | Sonnet 5.5, high |
| t-b3storyx-decide | Retired: it asked about the 11-27 version | |

### F8. After the hit, and the review of 11-30 (build b3storyh)

- Tom 11-30 09:20: the damage burst (F17) and Pushed back! (F28) are what a hit did. They are drawn only when the hit lands and go when the next turn opens. The test measures both in the state "A move playing", where the hit is held still.
- Rows F4 and F7 are closed: move names are 12.5 px with tighter letters, so no name takes more than two lines and the list ends where the comp's does.
- The Basic's price shows the Pep it gives as coins. Coins on the highlighted row are filled like every other row. A move that cannot be afforded shows no "Needs n more Pep" sentence.
- Still open (card c-b3story-fine1): the big plate in the five-monster state covers Log Lump's small plate.

### F9. Second review list, 11-30 (build b3storyq)

- Tom's review list asked for a list 36 to 44 px wider than his comp. It is 40 px wider, to the left, only beside one monster (`D.bar.wider` in app.js). The test's `WIDER` and `moved` shift the comp's left edge for rows F4 to F7, F15, F16, F18, F19, F21, F23 and F26; the F1 table keeps the comp's own numbers.
- The note (F14) is centred on its row and 5 px taller at the bottom; the test allows its bottom edge 10 px lower than the comp.
- Party cards are 5 px taller (D.cards y 560, h 75). Preview pills stay inside their card.
- New mock state `lowpep` (Grace with 2 Pep).

### F10. Third review list, 11-30 (build b3storyr)

- The list follows the acting member on wide screens: right edge 24 px from the member, at least its home spot, at most screen width less 16 less 227 (the note and band tail). A 180 ms slide on a turn change. A pointer (`.beak`) on the frame's right edge at shoulder height.
- This lets the list cover members standing left of the acting one. The old rule "the list never covers a waiting member's face" now holds only for members to the right. Tom accepted that on 11-30 12:09.
- The gold band fills its row. Shortfall coins are coral rings beside muted gold coins. Cards: D.cards y 554, h 78.

### F11. Fourth review list, 11-30 (build b3storys)

- Tom approved the list covering members to the left of the acting one. A covered member is aimed at from her party card.
- The list's room to the right is shared evenly over the party's places (0, 18, 37, 55 px on the Duo with four members).
- What a hit shows is drawn in `#fx`, above every plate. `nudgeStrips` moves a small plate up when the big plate would cover it.
- Open: with five monsters the nudged small plates sit on Log Lump and Bog Toad. A tidier five-monster arrangement is not designed yet.

## Port to the game (b3portplan, 2026-11-30; this section says HOW the approved mock is built into Battle 3)

Tom, 11-30 14:41, on the mock at build b3storys after four review rounds: "good - go ahead and close the play card and build this storybook look into the game's battle screen. Feel free to create cards or tasks that we can assign to lesser models to deliver this, while ensuring that we meet the same level of quality as we've just spent iterating for quite a while". He added: keep the five-monster plates as they are and make a separate follow-up card; check at all six sizes that the Pep pill under the acting card never leaves the screen; and make sure an early Vibe with only 1 or 2 moves keeps a clean plaque.

The old single card c-b3story1 is retired. Five cards carry the build, in order, each small enough to follow written steps: c-b3port1 to c-b3port5. Then c-b3story2 (marks, Rose Mode, the purge of the mock) and Tom's one play card. c-b3story-five is the later five-monster pass.

### G1. What "the same quality" means: the mock is the measure

The mock (`battle-story.html`, source `claude/battleux-mock2/src/app.js`, `app.css`, `ui.css`, `ui2.css`) is the spec for the look, the sizes and the behaviour. Sections E, F and F8 to F11 of this plan say why each thing is the way it is. Nobody redesigns anything during the port. Where the game cannot do what the mock does, the session stops and writes the reason on its card instead of inventing a variant.

Every port card passes these gates before it pushes:

| Gate | What it is |
|---|---|
| Parity check | `python3 tools/b3port_test.py --stage <n>` (built by c-b3port1, section G3). It opens the mock and the game side by side in the same state and fails when a row of that stage's table is more than 6 px from the mock at 951 x 648, or when a computed style named in the row (font size, weight, colour, border picture) differs. Stages already shipped stay in the run, so a later card cannot undo an earlier one. |
| The review list | Every line of G4 that the card's part touches is checked by a test, not by eye. A line with no test yet gets one in `tools/b3port_test.py` in the same push. |
| Pictures | The session makes `claude/battleux-mock2/port/stage<n>.jpg`: the mock on the left, the game on the right, at 951 x 648 in the stage's states, and looks at it before pushing. It also looks at the game at the other five sizes and the rotated iPhone. |
| No rule changes | `node tools/b3-sim.js check` passes unchanged. `python3 tools/b3_test.py` and `python3 tools/smoke.py` pass. Every number on the screen comes from `b3Preview` and `b3Matchups`. New words go in `data/b3-ux-words.js` only. |
| Purge | What the card's part replaces is deleted in the same push (CSS, helpers, words), and a grep for the old names finds nothing. |
| Stop-loss | Two misses the same way: stop, write "ended without shipping" with the reason on the card. Do not weaken a gate to pass it. A gate changes only by Tom's word. |

### G2. How the game's screen is put together now, and what changes

Facts (read on 2026-11-30):

| Thing | Where | Fact |
|---|---|---|
| The page | `index.html` line 1320, `#battle` > `#b3-app` | Children: `#b3-bar` (turn ticks `#b3-ticks`, tools `#b3-tools`), `#b3-tray`, `#b3-side` (`#b3-party`, `#b3-deck` with `#b3-dh` and `#b3-rows`), `#b3-sheet`, `#b3-msg`. |
| The layout | `b3-deck.css`, scoped to `#battle.v3` | A grid: bar, scene, side strip, tray. The canvas sits in the scene cell. This grid is what the storybook look replaces. |
| The list | `engine/b3-deck.js` | `B3.deck` (built by `b3DeckBuild`: each entry has `id`, `S`, `name`, `grp` basic, main, pocket, any or ruckus, `can`, `cost`, `opts`, `rec`), highlighted entry `B3.sel`, aim `B3.aimK`. `b3RenderDeck` writes the rows, `b3RenderParty` the cards, `b3RenderTray` the tray, `b3Select`, `b3Use`, `b3Pick`, `b3TapUnit` are the taps. `b3PvCompute` and `b3FcChips` hold the forecast. |
| The turn bar | `engine/b3-ui.js` `b3RenderBar` | Draws the ticks. |
| Who stands where | `engine/b3-play.js` | The family and the monsters are drawn on the canvas `#battle-canvas` (1152 x 648 px, drawn in 576 x 324 units: `btCanvasPt` in `engine/bt-shell.js`). The family: `b3PartyHome` from `BATTLE_POS1` to `BATTLE_POS4` (`engine/battle-state.js`), times 3. Monsters: `b3LayoutFoes` (tables `fx`, `fy`, `bx`, `by`, `B3_GAP_SPOTS`). `b3Spot(key)` and `b3FoeBox(key)` give a unit's place; `btCanvasPt` turns a screen point into a canvas point. |
| Hits | `engine/b3-play.js` `b3Show`, `b3Pop` | A hit's numbers are canvas pops today. |

What the port does to that structure:

1. The canvas fills the whole battle screen (cover, pinned to the bottom, as the mock's backdrop does), and everything else lies over it. The grid goes.
2. One function in a new file `engine/b3-book.js` (loaded after `engine/b3-deck.js`) is the game's copy of the mock's `geo()`: from the battle box's width and height it returns the mode (`wide`, `short`, `up`), the scale `z`, and the boxes of the turn bar, tools, list, plate, Combo bar and cards, with the same constants `D` as the mock. `b3StoryPlace()` writes them as CSS variables and classes on `#b3-app` and runs on every render and resize. The rotated stage needs nothing extra: it rotates `#battle`, so the box it measures is already the turned one.
3. The canvas spots of the family and of one monster move so that, on the Duo, they land where the mock's `SLOT`, `FAM_H`, `FOE_ONE`, `FOE_F` and `FOE_B` tables put them. The sum: screen x = canvas x times k minus crop, where k = max(W / 576, H / 324) and crop = (576 k minus W) / 2; screen y = H minus (324 minus canvas y) times k. On the Duo k is 2 and crop is 100.5. So a mock x of 710 is canvas x 405.25, and a mock ground line of 435 is canvas y 217.5. Today the family stands at canvas x 417 to 516, ground 240 to 318, which is why the spots must move. Check the sum against a screenshot before changing every table. Change the numbers in `BATTLE_POS1` to `BATTLE_POS4` only through a Battle 3 table of their own in `engine/b3-play.js` (battle 2 keeps its spots).
4. New DOM uses the mock's own class names inside `#b3-app`, so the mock's CSS carries over with only its id prefixes changed: the list is `#b3-list` (the mock's `#bar`: `.pnl`, `.scr`, `.sec`, `.row`, `.vb`, `.bdg`, `.rl`, `.dsc`, `.nplq`, `.beak`, `.ttl`), the turn bar `#b3-turns` (`#turns`), tools `#b3-tools` (`#tools`), cards `#b3-cards` (`#cards .pc`), Combo bar `#b3-combo` (`#combo`), the big plate `#b3-plate` (`#plate`), small plates `#b3-strips` (`#strips .ms`), hit layer `#b3-fx` (`#fx`), caption `#b3-cap`. The new CSS file is `b3-book.css`, scoped `#battle.v3`; `b3-deck.css` shrinks as its parts are replaced and is deleted when empty.
5. The cut frames are copied once from `battle-story/ui/` to `art/ui/battle/` (c-b3port1), and Fraunces to `fonts/`. No picture is generated.

### G3. The parity check (`tools/b3port_test.py`, built by c-b3port1)

- It serves the repo, opens the mock in one page and the game in another at the same size, and puts both in the same state. Mock states are `?st=` ids. Game states: Battle Lab NEW BATTLE fight NEW 6 (The Big One, index 5) for the one-monster states, NEW 1 (index 0) for two monsters, NEW 10 (index 9) for long names, opened the way `tools/b3_layout_test.py` opens them (same seed), with the party's Pep and the highlighted move set through `window.__LE` hooks that c-b3port1 adds (`__LE.b3Set({pep:{grace:4}, sel:'crunchy_sugar_cube_pop'})`).
- One table `ROWS` per stage: a key, the mock selector, the game selector, the edges to compare, the styles to compare, the states and sizes. It starts as the `ROWS` of `tools/b3story_test.py` with the selector prefixes of G2 point 4.
- Tolerance: 6 px per compared edge at 951 x 648; at the other sizes the checks are the ones `tools/b3story_test.py` makes (nothing off the screen, nothing cut, no overlap that the mock does not have).
- It prints one line per failed row with both rectangles, and `ALL PASS` at the end. It gets a row in `tools/night/tests.json`.
- It dies with the mock: c-b3story2 turns its measurements into fixed numbers in `tools/b3_layout_test.py` before deleting the mock.

### G4. The review list: what Tom's four rounds settled (builds b3storyh, b3storyq, b3storyr, b3storys)

| No. | What must be true in the game | Card |
|---|---|---|
| R1 | The damage burst and the Pushed back! starburst show only when the hit lands, stay about 1.5 seconds, and are gone when the next turn opens. Nothing sits on a monster while a move is chosen. | 4 |
| R2 | Bursts are drawn above every plate. | 4 |
| R3 | The Basic's price is its Pep gain as gold coins, then the green arrow and "Pep". | 2 |
| R4 | Move names are 12.5 px, never more than two lines. Beside one monster the list is 40 px wider than the comp and names like Soup-Dumpling Squeeze take one line, with at least 12 px between a name and its price. With several monsters the list keeps its home width and the small gap. | 2 |
| R5 | Each row has a bronze outline (1.5 px, #a9834a). | 2 |
| R6 | The highlighted row's gold band fills the row from divider to divider and runs unbroken to the note. Its coins are filled when she has the Pep, with a cream ring and a dark edge. | 2 |
| R7 | The note is centred on its row (4 px high of centre), with 27 px under its last line and 15 px at the sides, and never leaves the screen. | 2 |
| R8 | A Vibe's name sits inside its plaque's trim. A Vibe with 1 or 2 moves still has a clean plaque: the crest and the name fit, nothing is squeezed or cut (Tom 11-30 14:41). If a section is shorter than the crest and name need, the section gets that least height. | 2 |
| R9 | A move she cannot pay for: the name dimmed, the Pep she has as muted gold coins with a soft border, the Pep she is short as bright coral rings (2.3 px). No "Needs n more Pep" sentence. | 2 |
| R10 | The list steps right for each member in turn, sharing the room it has (0, 18, 37, 55 px on the Duo with four), slides 180 ms on a turn change, never covers the acting member or anyone to the right, and may cover members to the left (approved 11-30 12:09). | 2 |
| R11 | A walnut and brass pointer on the list's right edge sits at the acting member's shoulder height, and hides where the gold band meets it. | 2 |
| R12 | Party cards: the Pep row ends 5 px above the card's bottom edge, the tenth dot is clear of the right border, the preview pills stay inside their own card's width, stacked. | 3 |
| R13 | The acting member's Pep pill hangs 8 px under her Pep row and is fully on the screen at all six sizes and on the rotated iPhone (Tom 11-30 14:41). | 3 |
| R14 | A tap on a party card aims an ally move at that member, also when the list covers her on the field. | 3 |
| R15 | The big plate covers no small plate (the small plate moves up, clear of it). Kept as it is until c-b3story-five. | 3 |
| R16 | The red Round ribbon shows on the turn bar only when the highlighted move's landing spot is in the next round. | 1 |
| R17 | A tap highlights a move, a tap on the highlighted move uses it, the Basic opens highlighted so one tap uses it, there is no Use button. | 2 |

### G5. The five port cards

| Card | Build | What it builds | Mock states it must match | Model and effort |
|---|---|---|---|---|
| c-b3port1 | b3port1 | The frame: full-screen canvas, `engine/b3-book.js` with the game's `geo`, the standing spots (G2 point 3), the cut frames and the font copied, the turn bar and tools in the storybook look (R16), the `__LE.b3Set` hooks, and `tools/b3port_test.py` with stage 1's rows. The old list, tray and cards still work, laid over the new frame in their old look. | start, tom, five | Sonnet 5.5, high (the engine path is not written and crosses several files) |
| c-b3port2 | b3port2 | The list: `#b3-list` replaces `#b3-deck` (frame, BASIC badge, Vibe sections and plaques, rows, prices, Weak! tag, gold band, note, pointer, the steps per member, the taps). R3 to R11, R17. Purges the old deck rows, the Use bar and their CSS. | start, lowpep, tom, rose, deedee, aim_one, aim_mem, ko, free, combo65, nara | Sonnet 5.5, medium |
| c-b3port3 | b3port3 | The party cards, the Combo bar with its marks, the monster info under one monster, the big plate and small plates with the nudge. R12 to R15. Purges the old party strip and the Combos meter. | start, aim_mem, aim_fam, five, aim_all, combo65, combo100, status, windup | Sonnet 5.5, medium |
| c-b3port4 | b3port4 | What a turn shows: the hit layer (R1, R2), the caption box, the Details table, All details, the end panel. Purges the tray and what is left of the old CSS; deletes `b3-deck.css` if empty. | playing, aim_one (tap to hit), aim_all (tap to hit), end, details on | Sonnet 5.5, medium |
| c-b3port5 | b3port5 | The packed forms for short sideways and upright screens (plan E7, F6), the rotated iPhone, `tools/b3_layout_test.py` rewritten on the new screen, the parts of `tools/b3_test.py` that drive the deck, `claude/battleux-mock2/compare-game.jpg` (NEW 6 beside Tom's 11-29 comp), and a Built section at the end of this plan. | every state at the six sizes | Sonnet 5.5, medium |

Order and waiting: each card waits on the one before it; c-b3story2 waits on c-b3port5. Cards 2 to 5 start by themselves when the card before ships. Tom has nothing to do until the play card that c-b3story2 writes.

Battle animations are out of scope (standing rule). The standing spots move, so c-b3port1 runs `python3 tools/battle_guide_test.py` and the clip tests, keeps every seam working, retunes nothing, and writes one card in the Battle Animations theme listing any move that no longer lines up.

### G6. The five-monster pass (card c-b3story-five, later)

Tom, 11-30 14:41: "Keep what you have for now so we don't block the build, and create a separate follow-up card for a cleaner 5-monster helper-plate pass later." Today the nudged small plates of Log Lump and Bog Toad sit on those monsters. The card works out a tidier arrangement in the game after the port ships and hands Tom one play card.

## H. Two more mock passes before the game build (b3storyt, 2026-11-30)

Tom, 11-30 16:08: "We are locking the remaining Battle 3 (v11) UI/UX edge cases and floating combat callout choreography in the standalone mock BEFORE porting anything into the live game engine." The game build (G, cards c-b3port1 to c-b3port5) is on hold until he signs off pass 2. Pass 1 is build b3storyt, pass 2 will be b3storyu (Ranks 1 to 3, a 3-member party, KO and Pick-Me-Up, Casual Mode, the chapter 20 Tag-In). Both passes are for the Duo unfolded sideways and the desktop only; the short and upright layouts keep what they had and get nothing new.

Correction to G2: the new engine file was named `engine/b3-story.js`, which already exists (Battle 3 in the story, stage 15). It is `engine/b3-book.js` and `b3-book.css` now, in every line of G.

After pass 2 is signed off, G4 (the review list) and the five port cards get the lines of H1 to H4 added before c-b3port1 starts.

### H1. Formations (wide screens, more than one monster)

| Thing | Rule | Where |
|---|---|---|
| Columns | A Front column near the centre and a Back column to the left, a little higher and at 90% size. A boss (role boss) stands between them. Nobody stands above y 205, so the upper-left lane is free. Spots: `FORM` in app.js. | `foePos` |
| Full plate | Only a boss, or an elite with 4 or more Composure pips (`bossOf`). Pinned under the turn bar at the left (x 12, y 86). With one monster the 11-29 comp's layout stays (HP, Composure and Pet Peeves on the ground under it). | `renderPlate`, `placePlate` |
| Foot pill | Every other monster: a brass-rimmed pill 8 px under its feet with its letter, HP bar, up to two Pet Peeve pictures (one in the Back row) and a BACK tag for the Back row. An aimed pill also shows the name. No pill or plate may lie on a monster (tested with each monster's box drawn in by 10%). | `renderStrips`, class `fp` |
| Text size | The letter and BACK are 12.5 px (BACK is squeezed to 82% width), because the mock's rule is no text under 12.5 px. Tom asked for a tiny micro-badge; this is the smallest that keeps the rule. | callouts.css |
| Presets | 1 Boss, 3 Mixed (2 Front, 1 Back), 5 Boss + Helpers, Bog Toad + 4 Pack. | `FORMS` in callouts.js |

### H2. Callouts: four looks in one top layer (`#co`), and what goes where

| Look | What it is | Words |
|---|---|---|
| A, on the torso | The number: Fraunces, walnut outline, tinted by the move's flavor (Clobber brick, Sizzle tangerine, Drench cerulean, Razzle marigold, Racket berry, Support and heals emerald). A crit or a Pet Peeve hit is 1.35 times the size on a sunburst, with a small cracked heart on a Pet Peeve. Smaller on a small monster. | n, n!, +n. Under it at 0.8 size, pewter: RESIST, SHIELD TOOK n. Instead of it, a tilted chalk stamp: MISS, DODGE. |
| B, stamp over the head (slot 1) | Angled comic badge, no scroll curls. Gold-amber for disruption, slate-ivory for guts, blocks and intercepts. | Gold: PUSHED BACK!, PULLED UP, UP NEXT, INTERRUPTED!, LOST IT!, STUNNED!, FROZEN!, SLIPPED!, STUCK!, MARKED!. Slate: SHIELD BROKE, NOT TODAY, NO (status), HELD ON!, STEPS IN, AMPHORA TOOK IT, REDIRECTED TO TOM, BRACED HIT, GUARD UP, GUARD DOWN. |
| B, gag word | A cream speech burst with a tail, 250 ms before the number, gone when the stamp comes. | A move's own words (`do:'words'`): BOOP!, TACKLED!, NOT ON THE LIST, PBBBBBT!, LOCKED ON, NOTHING PERSONAL, PLEASE WAIT TO BE CALLED. |
| C, pill over the head (slot 2) | 20 px parchment and brass tag with an ink dot. Prime: filled in its flavor's colour. Debuff: plum-crimson. Buff or shield: brass-emerald. Info: walnut and cream. | Primes TOASTY, DRENCHED, DAZZLED (always shown). Every status name of `data/b3-status.js`. Info: TO THE BACK, TO THE FRONT, IN!, LOST (x), CLEARED (x), CRACKED, FORESEEN, NEXT: (attack), FRAMED, STILL: -n PEP, SLOW, FREE SKILL!, BACK UP!, ANSWER, SHIELD +n, FIRED GLAZE, ALL BETTER, passive names. |
| D, stage ribbon | Hung under the turn bar in the middle of the screen, right of the boss plate when there is one. Quiet parchment ribbon, or a gilded plaque. | Quiet: ROUND n (the red pennant in the turn bar is gone on wide screens), PHASE 2, PHASE 3, lens swaps, a hazard placed (WET FLOOR, GRAND AMPHORA, GLUE TRAP), a wide move's name. Plaque: BREAK!, the six Detonations, a Tombo's name, (hazard) BREAKS!, YOU WIN!, KNOCKED OUT. Twists: REDACTED (red rubber stamp), STILL FRAME (viewfinder flash and brass plaque), ICE SHELL, RUN!. |

Never over a monster:

| News | Goes to |
|---|---|
| PET PEEVE | Cut. The row's Weak! 1.5x and the cracked heart on the number say it. |
| RUCKUS +n%, MIX! | A spark and the words on the Combo bar, at the fill's edge. |
| +n PEP, -n PEP | A pulse on the member's Pep dots and a small coin with the number over the card. |
| -n PIPS, COMPOSURE BACK | The boss's own pips: they crack and pop out, or shimmer gold on a refill. At zero the tray reads Flustered in cracked brass. |
| !! (a wind-up) | A pulsing amber pennant "!! CHARGING: (move)" docked to the monster's plate or pill until it fires or is interrupted. |
| MARKED | The stamp once, then a crimson crosshair wax seal on that member's party card. |
| A status the three overhead icons already show | No word, except the three Primes. |

### H3. Timing (`CO_T` in callouts.js)

| Rule | Value |
|---|---|
| Gag word before the number | 250 ms |
| Number and ribbon | 0 ms |
| Stamp | +160 ms |
| First pill | +320 ms; with a stamp there is one slot left, so a second pill follows when the first leaves |
| At most over one head at once | 2 |
| Three or more statuses at once | The first (a Prime first) and "+N more" |
| A hit on several | Left to right, 60 ms apart |
| Sideways limits | Never off the left edge; never over the open list |

### H4. The test bar

A small "Test" pill in the bottom right corner on wide screens (not in the clean `?bare=1` view). Its panel has the four formations and five previews: Kitchen-Sink Single Hit, 5-Target AoE Sweep, Break & Interrupt, Stage Banner Sampler, and Monster turn: Marked (added so MARKED, the wax seal, a slate stamp and +1 Pep can be seen). The panel folds away when a preview starts, and every preview starts from a fresh fight.

### H5. Calls, and what pass 1 does not do

- The ordinary tap-to-use turn keeps the b3storys burst ("21 DAMAGE" on a dark disc, from the 11-29 comp). The new number look A plays only in the previews. Tom decides which one the game gets.
- The Tombo plaque in the sampler says "Family Ruckus!" (the mock has no Tombo data).
- The pill sits 8 px under the feet. The mock draws no shadow ellipse under a monster, so "6 px under the shadow" has nothing to measure from.
- The 56 status words are not each previewed. Their look follows from their kind (H2, look C); the previews show a Prime and a debuff.

### H6. Pass 1 fixes (b3storyt2, Tom's review of 11-30 17:18)

- The big-screen page (the viewer) carries the Formation and Callout preview buttons; states switch inside the frame.
- With every monster aimed at, the pinned plate stays and pills stay compact. A pill shows its monster's name only when it alone is aimed at.
- The note beside the list is lifted clear of the family (`lift`, the gold strip `.brg`); a lift of 14 px or less is left alone so the 11-29 comp's row stays as painted.
- The Round divider is back in the turn bar on wide screens, in warm parchment (F24 is measured again).
- The aim ring's class is `rdash`. The class `dash` belongs to the turn bar's arrow.

## I. Pass 2 (b3storyu)

### I1. Part a (b3storyua, 11-30): the ribbon

Tom, 11-30 17:52: "Replace the 3-mode Ability Note / Vertical Gold Strip with ONE Continuous Left-to-Right Unrolling Ribbon". This replaces the note of the 11-29 comp (rows F2, F14, F16), the lifted note of H6 and the folded line on wide screens.

| Thing | Rule |
|---|---|
| What | One strip per highlighted move, `.ability-ribbon`, drawn over the list by `placeRibbon`: a copy of the row (picture, name, price, Weak!), a dashed brass seam on the frame's right border, the flavor pill (never the word Skill), the move's line, a swallowtail end. |
| Size | Its row's height plus 4 px above and below. As wide as its words need, never past the screen's right edge less 8 px. With Details on it grows taller rather than cut words. |
| Motion | Unrolls left to right in 220 ms (cubic-bezier .22, 1, .36, 1) with a 10 px curl on the leading edge, only when another move is highlighted. |
| Known cost | On middle and lower rows it crosses the family at their height. |
| Other sizes | Short and upright screens keep the folded line under the row. |

Also in part a: the big page's side column scrolls. Not changed, with the reason in docs/CHANGES.md: The Big One's pips (6 on the screen) and Rose's Vibe name (Candy Crusher is the current one).

### I2. Part b (b3storyu, 11-30): the five cases and three ribbon fixes

Tom, 11-30 18:49: "go - build the five Pass 2 cases (Ranks, 3-member party, KO, Casual Mode, Tag-In)." Mock only, Duo unfolded and desktop. Each case is a button in the Test bar's "Pass 2 cases" group and in the big page's "Pass 2 cases" group, and has a check in `tools/b3story_test.py` (`pass2_check`).

| Case | What the mock shows | Where the rule comes from |
|---|---|---|
| Ranks 1, 2, 3 | `S.rank`: Rank 1 has the Basic and Skill 1 of each Vibe, Rank 2 adds Skill 2, Rank 3 adds no row (Quirk A is a passive) and changes the Subtitle. A dark tag under the name reads "Rank 3: Dumpling Squeezer"; five small dots on each crest show the Rank. A crest keeps its height with one row, so the name and dots stay inside it. | `B3_RULES.rankUnlock`, `subtitleRank` |
| A party of three | State `three` (Grace, Tom, Rose): three spots, three cards, the list steps right once per place. | `SLOT[3]` |
| Knock-out and Pick-Me-Up | State `ko` (as before) plus the preview `ko`: the monster's hit, "Knocked out!" (slate stamp), the figure lies grey, the card greys; then the quiet banner "Pick-Me-Up", Tom's card pays 4 Pep, "+29" in green and "Back up!" (gold stamp). | `B3_RULES.pickMeUp` (4 Pep, 25% HP) |
| Casual Mode | State `casual`: tag "Casual Mode" under the name; the chosen Basic, then two Secondary Vibes as crests 1 and 2 (Craft Artist, Stage Performer). No row for a Vibe of her own. | `B3_RULES.casual` (the Freelancer) |
| The last fight: pick your four | No rule in the repo is called "Tag-In"; the chapter 20 rule is spec 2.1 "the player picks the 4 again at each phase change" (game: `engine/b3-repick.js`). State `tagin` and preview `tag`: a panel "Pick your four" with eight tiles (face, name, IN NOW or FRESH, HP, Pep), a tick on the chosen four, Continue (or "Pick 2 more"). A newcomer takes the spot of someone who left, arrives at full HP with 4 Pep and waits at the back of the turn bar; the others keep HP and Pep. The banner "Amy and Boppy tag in!" plays with the list folded, then the turn is handed back. The Big One stands in for the last boss; Amy, Boppy and Justin were cut from their start pictures for this (`cut.py amy boppy justin`). |

Ribbon fixes (Tom's three notes):

| Note | Fix |
|---|---|
| Raw `{a}` and `{p}` in the Combo ribbons | The ribbon's line is filled with the acting member's and the partner's names (`rowHtml`). |
| Details on: words clipped at the notch, tall ribbon over the neighbour rows | With Details on the ribbon is 12 px longer before the notch (the words end at least 24 px before the right edge). When the words need more height than the row, the highlighted row gets a margin above and below, so the neighbours move apart and nothing lies under the ribbon; the list scrolls so the whole ribbon stays in its window. "More below" sits above the ribbon. |
| Ribbon truncated after a screen tab switch | The frame draws again when its size changes (ResizeObserver) and once the fonts are ready. |

Carry to the port (review list G4): R18 ranks tag and dots; R19 three-member spots; R20 knock-out order of callouts; R21 Casual Mode crests; R22 pick-your-four panel in the storybook look; R23 ribbon row growth with Details on.

### I3. Signed off, and what the game build takes from H and I (2026-11-30 19:48)

Tom, 11-30 19:48: "pass 2 good - start the game build." Sections H and I were settled after G was written. Where they differ from G they win. The review list G4 gains these lines; each port card tests the lines with its number.

| No. | What must be true in the game | Card |
|---|---|---|
| R18 | The highlighted move is ONE gold ribbon that unrolls from its row out past the frame (I1). This replaces the note and the band-to-note of R6 and R7. With Details on the row grows so no neighbour row is covered, the list scrolls to keep the ribbon in its window, the words end at least 24 px before the right edge, and the ribbon is drawn again when the screen changes size. | 2 |
| R19 | The ribbon's words have 6 px more right padding than the mock has (Tom 11-30 19:48), so no word reaches the inner point of the 14 px notch at mid-height. His two cases: Tom's Lounge Pass Flex in a party of three at 1440 x 900 ("Eyes On" lost its n), Deedee's Windex Spritz with Details on at 951 x 648 ("Drenched, and" touched the point). Test both. | 2 |
| R20 | A Combo's ribbon and row name the acting member and the partner; no `{a}` or `{p}` is ever shown. | 2 |
| R21 | The list shows only the Skills the Vibe's Rank has opened (`B3_RULES.rankUnlock`). A crest keeps its height with one or two rows. Each crest shows five dots lit to the Vibe's Rank, and a dark tag under the name reads "Rank n: Subtitle". In the game these always show (the Rank is real there); the parity check with the mock's pass 1 states leaves the dots and the tag out of its rows. | 2 |
| R22 | Casual Mode: the tag reads "Casual Mode", the chosen Basic, then the two Secondary Vibes as crests 1 and 2. | 2 |
| R23 | A party of three: three spots (`SLOT[3]`), three cards, the list steps right once per place. A party of two and of one use `SLOT[2]` and `SLOT[1]`. | 1 (spots), 2 (steps), 3 (cards) |
| R24 | More than one monster: the formations of H1 (Front and Back columns, the boss between them, the boss's full plate pinned under the turn bar, a foot pill under every other monster, BACK tags). This replaces R15 and the small plates with the nudge. | 3 |
| R25 | Callouts are the four looks of H2 in one top layer with the timing of H3: number, stamp, status pills (at most two, then +N MORE), stage banners; the charging pennant; the Marked seal on the card; Pep changes on the card's coins, Combo gain on the Combo bar, Composure on the boss's pips. No Pet Peeve popup. The quiet Round banner shows at the start of a round. | 4 |
| R26 | A knock-out plays in this order: the number, "Knocked out!" (slate), the card greys; Pick-Me-Up heads the list under Anyone; on use the banner, the Pep paid on the card, the green number, "Back up!" (gold). The figure on the field stays what the game draws today (battle animations are out of scope; the mock's grey lying still is not ported). | 4 |
| R27 | The last fight's pick-your-four page (`engine/b3-repick.js`) gets the panel of I2: eight tiles (face, name, IN NOW, BENCH or FRESH, HP, Pep), a tick on the chosen, Continue or "Pick n more", then the tag-in banner with the list folded. Rules untouched (`b3Repick`). The bench faces are loaded before the panel opens, so no tile circle is blank on first paint (Tom 11-30 19:48). | 4 |

Not ported: the Test pill, the big page and its buttons (mock only). Card c-b3story-five is retired: H1 is the five-monster pass, and card 3 builds it.

### I4. The crests are drawn, not cut (b3storyu2, 11-30 20:29)

Tom: "the crests are cut off on the elft side, the craft artist cresit background color is all strange". Two faults, both older than pass 2: the list's scrolling window clipped 9 px off the left of the crests and the BASIC badge, and the banner pieces cut from the comp carried a smeared strip (brown stripes on the maroon one) where the comp's words had been painted out. Now the window reaches 12 px further left, and each banner is an SVG picture in `callouts.css` (gold for crest 1, maroon for crest 2, a cream medallion with the number), sharp at every size.

| No. | What must be true in the game | Card |
|---|---|---|
| R28 | The two Vibe crests are the drawn banners of `callouts.css` (block b3storyu2), never a cut picture, and the crests and the BASIC badge are whole on their left side. With Rank dots a crest is at least 124 px tall with a slightly smaller picture, so the dots sit above its point and two one-row Vibes still fit without scrolling on the Duo. | 2 |
### Built: c-b3port1 (b3port1, 2026-11-30): what the next card must know

- **File name.** The game's copy of `geo()` is `engine/b3-book.js` (not `engine/b3-story.js`, which is the stage 15 story-fight file). CSS is `b3-book.css` as planned. Load order: `b3-book.js` before `b3-play.js`. Cards 2 to 5 say `b3-book.js` now.
- **What is in it.** `B3SB` (state: `on`, `g` the geometry, `cv` the canvas box, `fam`, `ratio`), `B3SB_D` (the mock's `D`), `b3StoryGeo(RW,RH,sf)` (the mock's `geo()`: `wide`, `short`, `up`, with `g.z`, `g.W`, `g.H`, `g.turns`, `g.tools`, `g.bar`, `g.list`, `g.plate`, `g.mi`, `g.combo`, `g.cards`, `g.sxL/sxR/syB`), `b3StoryPlace()` (called at the start of every `b3Render` and on a resize: sizes `#b3-bar` as the scaled design layer, places the canvas, `#b3-tools`, `#b3-side` and `#b3-tray`, and the spots), `b3StoryHome`, `b3Sp(u)`, `b3StoryFoes()`, `__LE.b3Set`.
- **The layer.** `#b3-bar` is now an absolutely placed layer of the design size `g.W x g.H`, scaled by `g.z` (1 on the Duo). Everything the mock draws in design pixels (turn bar, tools, and the next cards' list, cards, Combo bar, plates) goes inside it with the mock's own numbers; do not scale a second time.
- **The old parts.** Only in `wide` mode (`B3SB.stage` true) `#b3-side` (party, deck) is absolutely placed full height at the right of the monster zone (right edge 44 design px left of the family's first column, 205 to 400 px wide) and `#b3-tray` along the bottom to its left (12 px from the left, at least 150 px high, at most half the screen), both inside the grid's whole area (`grid-area:1/1/-1/-1`: an absolute grid child otherwise measures from its own cell, which put them 52 px and 763 px off) and over the canvas (z-index 21). `short` and `up` keep the old grid, the old canvas box and the old standing spots; card 5 gives them their packed forms (the CSS for the laid-over side and tray is `.sb-wide` only). Card 2 replaces `#b3-side`'s deck with `#b3-list`; card 3 the party strip and the Combos meter; card 4 the tray. A fight that changes between wide and short while running (the window is resized) leaves the monsters' spots from the earlier mode until the next fight.
- **Standing spots, the family (replaced 2026-12-02, build fix-rowcol1-play).** `B3SB_SLOT` and the Gate Change step below are gone: the family's spots are `b3StoryFormation` (`B3SB_LINE`, engine/b3-book.js), one slanted line per row; test `node tools/b3_lineup_test.js`.
- **Standing spots.** (Wide mode only.) The canvas stays 576 x 324 units at k = max(W/576, H/324), cover, pinned to the bottom. The family: `B3SB_SLOT` by party size and `u.slot`; a Gate Change step of 14 units. Each member's pictures are scaled by `b3Sp(u)` (`B3SB.fam[key].fs`) so the visible idle figure (video idle if loaded, else the painted frame, rows below the feet not counted) is `B3SB_FAM_H` design px tall; the figure height is re-measured when an idle video finishes loading. The monsters: `b3StoryFoes()` rewrites `px`, `py`, `sc` of every non-add monster after `b3LayoutFoes`; adds keep their old spots (not in the comp). One monster: `FOE_W` (The Big One 311) or 150, a boss capped at 311; several: 104 Front, 96 Back, times the monster's own relative size (`shrink`, boss 2.5). `B3P.at[key]` now also has `top`.
- **Turn bar.** `b3RenderBar` builds tokens like the mock's `renderTurns`: wide with a landing face = four faces, the ribbon only if a round starts before the landing face, the dashed arrow, the landing face; otherwise the faces up to `max` (7 wide, 6 short, 5 up). The classes `bt-tk`, `now`, `ghost`, `b3-moved`, `b3-pvm`, `b3-flus`, `bt-int` and `data-k` are kept so `tools/b3_test.py` reads it as before. The Round word is `B3_FORECAST.round`.
- **Limits found.** (a) The comp has no five-monster fight in the game yet: the check builds a test-only formation (`__five`) in the page. (b) Monster boxes match the mock within 6 px, but a sprite whose picture is not the mock's shape (the Skeeter) differs by up to 5 px in height. (c) `short` and `up` modes keep the old grid, canvas and spots (only the turn bar and tools are new); card 5 gives them their own packed forms. (d) Adds (monsters called in mid-fight) keep their old spots.
- **After sign-off (I3).** The mock is build b3storyu. R23 holds: `B3SB_SLOT` has the three, two and one tables and the check compares the states three, nara, two and one (spots only). The Round divider on wide is parchment (`.sb-wide #b3-turns .rnd`). The mock's wide formations of several monsters changed (a Front column, a Back column, the boss between them: R24, card 3): this stage still stands monsters on `FOE_F`/`FOE_B`, and the check skips the five state's monsters on purpose. Card 3 replaces `b3StoryFoes` for several monsters and removes that skip. Files: `engine/b3-book.js`, `b3-book.css`. On a short or upright screen the turn bar uses the room up to the tools (more faces than the mock's 6 and 5), because the old party cards and the boss's wind-up badge must stay on screen until card 5.
- **Checks.** `python3 tools/b3port_test.py --stage 1` (add `--quick` for the Duo only, `--picture` to write `claude/battleux-mock2/port/stage<n>.jpg`). Later stages add rows to `ROWS` and `STYLES` and may widen the states.


### Built: c-b3port2 (b3port2, 2026-11-30): what the next card must know

- **Where it is.** `b3RenderList` and `blSections`, `b3PlaceRibbon`, `b3ListHome` at the end of `engine/b3-book.js`; CSS at the end of `b3-book.css` (the mock's #bar rules with `#b3-list`). `b3Render` calls `b3RenderHead()` (the old Pep and Combos meters, `#b3-dh`, in `b3-deck.js`) then `b3RenderList()`. On `wide` the list is a child of `#b3-bar` (design px, `g.bar`, stepped per member, `g.act` the shoulder point); on `short` and `up` it is a child of `#b3-side` and keeps the old grid until card 5. In `wide` mode `#b3-side` now holds only the old party strip and the deck header, placed where the mock's cards go (`g.cards`, 46 px taller): card 3 replaces both.
- **Rank.** The game shows only the Skills the Rank has opened; the parity check puts the mock at `S.rank=2` (the game's Lab fight is Rank 2) so rows, dots and the "Rank n: Subtitle" tag line up. The mock's own words file is shared: `battle-story.html` reads `data/b3-ux-words.js`, so `needMore` and `group` stay in it for the mock's `whyNot`.
- **Combo line (R20).** The mock's Combo ribbon says "Double Team WITH DEEDEE": the partner is named, the acting member is the plaque's owner and is not repeated. The game follows the mock; the test checks the partner and that no `{a}` or `{p}` shows.
- **Borders.** Chrome reports a 1.5 px border as 1 px; the tests read the stylesheet rule for the widths (R5 1.5 px, R9 2.3 px) and the computed colour.
- **Hooks.** `__LE.b3Set({ko:[ids], ruckus:n, free:{maxPep,free}})` set the states for the Anyone, Combo and Free sections. `RANK_FIGHT` in `tools/b3port_test.py` opens a fight at a given Rank (`b3LabReset(rank)`), which is how the one-move and two-move Vibe states are made.
- **Limits.** The five-monster list is checked for width (280) and its crests and text, not row for row against the mock (the mock's five state has no Rank). Short and upright sizes show the list in the old side column: tested to stay on screen and clear of the turn bar, tools and tray only.
- **Checks.** `python3 tools/b3port_test.py --stage 2` (`--quick` for the Duo only, `--picture` writes `claude/battleux-mock2/port/stage2.jpg`).

### I5. The selected move and its details (b3storyv, 12-01)

Tom, 12-01 01:35, with the picture `claude/battleux-mock2/comp/comp-1201-select.jpg`: "I have a change to the way to show details, and the selected ability state... the position of the ability frame, which is critical to this and how it always appears to the left of the character whose turn it is, and that there's an arrow pointer". And 01:40: "it should say DD's turn, Tom's turn, Grace's turn, etc, and it should always be followed by an exclamation point. In the same font, but much smaller, underneath... instructional text that says Choose an ability". This replaces the unrolling ribbon (I1, R18 and R19) and the shared steps of the list (F10). Wide screens only.

| No. | What must be true in the game | Card |
|---|---|---|
| R29 | The list sits directly LEFT of the member whose turn it is: its right edge 24 px from their figure (never left of its home spot, x 373 + width). It may cover the members further left, never the acting member. A brass pointer on the frame's right edge, at the acting member's shoulder height, always shows. A turn change still slides the list (180 ms). | 2b |
| R30 | The title reads "<Name>'s turn!" (28 px, the title font) and under it "Choose an ability" in the same font at 14 px. The Rank or Casual Mode tag sits under that. | 2b |
| R31 | The highlighted row is the gold band with small sparkles and a bold brown name. Its price is not drawn on the row; its name wraps beside the scroll and is never cut. | 2b |
| R32 | A parchment scroll hangs from the highlighted row's right end, its right side 7 px inside the frame's right edge, its top at the row's top: the price coins with the number (or the Combo's %), the Weak! line, a dark flavor pill, the move's line centred (the full rules with Details on), a gold Use button 44 px tall, and a rolled bottom edge. 108 px wide; 132 px with Details on in the full-width list. It drops open in 200 ms when another move is highlighted. | 2b |
| R33 | The scroll may hang below the frame. It never lies on a party card and never leaves the screen: when it would, it slides up along the frame's edge. The list never grows or pushes rows apart for it (the row growth of R18 is gone). | 2b |
| R34 | Use plays the highlighted move (or starts aiming), the same as a second tap on the row. For a move the member cannot pay for it is grey and does nothing. | 2b |
| R35 | Every price shows its number after the coins: "3 Pep", "5 Pep". The Basic keeps its coins and up arrow. | 2b |

The Combo names of R20, the Rank rows of R21, Casual Mode (R22) and the drawn crests (R28) stand. The mock's checks: `pass1_check` (the scroll on every row of eight states with Details off and on; Use; title; position and pointer per member) in `tools/b3story_test.py`.

### Built: c-b3port2b (b3port2b, 2026-12-01): the selected move and its detail scroll in the game

- **Where it is.** `b3PlaceScroll` (replaces `b3PlaceRibbon`) and the title lines in `b3RenderList`, `engine/b3-book.js`; the geometry in `b3StoryGeo` (R29 and the 25 percent of fix-b3storyv-play); CSS block `b3port2b` in `b3-book.css` (the mock's block b3storyv with `#b3-list`); words `turnOf`, `choose`, `use` in `B3_FORECAST` (`data/b3-ux-words.js`).
- **The 25 percent.** Tom's fix card on the mock (fix-b3storyv-play, "the frame should be increased by 25%") made the list beside one monster 400 px wide (320 times 1.25, right edge unchanged). The game now does the same; with several monsters it stays 280.
- **Use.** The scroll's Use button carries the row's `data-i`, so the game's own click handler plays it (`b3Pick` on the highlighted row, then `b3Use`); a move the member cannot pay for has the button `disabled`.
- **Purged.** `b3PlaceRibbon`, the ribbon CSS and keyframes, the row growth (`dataset.grown`), the pointer's `hid` class, the shared steps of the list (R10, R23 as written for the steps) and the ribbon tests. The rows of stage 2 are strict again (the WAITING wrapper is gone).
- **Checks.** `python3 tools/b3port_test.py --stage 2`: parity rows for the list, the scroll, Use and Choose an ability; `check_scroll` (R29 to R35, every member, top, middle and bottom row, Details off and on, at 951 x 648 and 1440 x 900); `check_use_button` (R34).


### Built: c-b3port3 (b3port3, 2026-12-01): what the next card must know

- **Where it is.** `b3RenderCards`, `b3RenderCombo`, `b3RenderPlates`, `bcPlacePlate`, `bcNudge` and their helpers (`bc*`) at the end of `engine/b3-book.js`; CSS at the end of `b3-book.css` (the mock's rules, generated from app.css and callouts.css with `#cards`, `#combo`, `#plate`, `#strips` as `#b3-cards`, `#b3-combo`, `#b3-plate`, `#b3-strips`). The four layers are in `#b3-bar` (index.html). `b3Render` calls the three renderers then `bcAppClasses()` (the `keys` and `det` classes the old header set).
- **Renamed classes.** The mock's `.tgt` is `.aimd`, `.fc` (the damage ring box) is `.fcr`, `.lab` in a plate is `.plb`, and the card's status container is `.sts` (each status is `.sc.st`): the old tray CSS owns `.tgt`, `.fc` and `.lab`.
- **Formations.** `B3SB_FORM` (H1) and `b3StoryFoes` stand several monsters as the mock does, each as wide as the mock draws it (no per-monster size factor); one monster keeps `B3SB_FOE_ONE`. Letters on plates and pills are `A`, `B`... by order in the fight (`bcLetter`).
- **The tray.** Until card 4 replaces it, the old tray is hidden while a move is chosen (CSS `:not(.log):not(.done):not(.note)`) and is a band beside the turn bar (wide) or over the scene's bottom (other screens). Card 4 deletes it. The Combo bar and the cards are not hidden at the end of the fight yet (the mock hides them under its end panel: card 4).
- **Short and upright.** Cards, Combo bar and plate use the mock's packed forms (`#b3-app.sb-short`, `.sb-up` rules); the list is docked where `g.sheet` (upright) or `g.bar` (short) says. Card 5 checks these at every size and rewrites `tools/b3_layout_test.py` (its list checks still report the stage 2 ribbon: those failures are older than this card).
- **Tests.** `python3 tools/b3port_test.py --stage 3` (add `--quick`, `--picture`). States: start, tom, five, three, nara, two, one, combo65, combo100, windup, status, aim_mem, aim_all; the game's fight is reset to the mock's fresh monsters first (`RESET_FOES`). The mock's own `status` state has a plate that reaches two monsters, so the "nothing on a monster" check runs on five and aim_all. `tools/b3_test.py` follows the cards (`#b3-cards .pc`, `#b3-combo`).

### Built: c-b3port4 part a (b3port4a, 2026-12-01): what the next session (part b) must know

- **Where it is.** The last block of `engine/b3-book.js` ("What a turn shows"): `BF` (the hit layer's state: `hits` by monster key, `hold` for tests), `b3FxHit(key,dmg,tags)`, `b3FxTag(key,cls,text)`, `b3FxExpire`, `b3FxClear`, `b3RenderFx`, `b3FxTagsOf` (the tags of a hit beat), `b3RenderCap`, `b3RenderEnd`, `b3RenderSheet`. `b3Render` (engine/b3-ui.js) calls `b3RenderCap(); b3RenderEnd(); b3RenderSheet(); b3RenderFx()` where it called the tray. The markup is in `#b3-bar` (index.html): `#b3-cap`, `#b3-end`, `#b3-sheet`, `#b3-fx` after `#b3-cards`. CSS at the end of `b3-book.css` (blocks "b3port4"). Words: `endWin`, `endEnd`, `pipsWord`, `rowWord`, `frontRow`, `none`, `repick*`, `fullHp2` in `B3_FORECAST`.
- **Hit layer.** `b3Show` 'hit' on a monster calls `b3FxHit`; 'push' on a monster calls `b3FxTag(..., '', 'Pushed back')`. A hit refreshes the 1.5 s timer; the `turn` beat and `b3OpenDeck` clear the layer. The tags a hit adds are `b3FxTagsOf` (Resists, Knocks it out). The H2 look A (the number tinted by flavor, the 1.35 times crit, the sunburst) is NOT built: the number is the b3storys burst of the 11-29 comp (the mock keeps it for an ordinary turn, H5 first bullet). If part b builds look A it replaces `b3RenderFx`'s burst.
- **What part b still has.** (1) R25: the four looks of H2 in one top layer (`#co` in the mock, `callouts.js` and `callouts.css`): stamps over the head (slot 1, `PUSHED BACK` as the gold stamp replaces the chip's text only if Tom's call in H5 says so), status pills (slot 2, at most two then +N MORE), the stage ribbon (quiet Round banner, plaques for BREAK!, Detonations, Tombo names, YOU WIN!, KNOCKED OUT), the charging pennant, the Marked seal, Pep changes on the card's coins, Combo gain on the Combo bar, Composure on the boss's pips; the canvas pops that remain in `b3Show` (STATUS, SHIELD TOOK, HELD ON!, LOST IT, INTERRUPTED, STEPS IN, FIRED GLAZE, FREE SKILL!, MIX!, family numbers and so on) are what it replaces; the timing is `CO_T`. (2) R26: the order number, "Knocked out!", the card greys; Pick-Me-Up under Anyone; on use the banner, the Pep paid, the green number, "Back up!". (3) R27's last part: after Continue on Pick your four, the banner "Amy and Boppy tag in!" with the list folded (`b3RepickPlay` plays the swap beats; the banner is part of the callout layer).
- **Tray gone.** `B3.note` is now the caption's line while the player picks. A tap on a family card that the move cannot aim at opens All details (`B3.sheet`); `B3.look` is only a monster now. The grid names in `b3-deck.css` (`"rest side"`, `--bx-restmin`) are the old tray row, kept empty until c-b3port5 packs the short and upright screens.
- **Tests.** `python3 tools/b3port_test.py --stage 4` (the whole run is long: stage 3's rows plus six sizes, about 25 minutes; `--only4` about 2 minutes, `--only4 --sizes` about 4). `check_hit_parity`, `check_repick`, `check_end_sheet_parity`, `check_real_turn`, `check_stage4`, `check_size4`. A held hit for a parity state is `__LE.BF.hold=true` plus `__LE.b3FxHit(...)`; no rule runs.

### Built: c-b3port4b (b3port4b, 2026-12-02): what the next session (4c) must know

- **What the card really was.** Part a (b3port4a) had already built the caption, the end panel, All details and Pick your four, and purged the tray. So 4b built R25 (the callouts) and 4c's prompt now holds only R26, the tag-in banner of R27, the end-panel check against the new layer and the stage4c picture. `b3-deck.css` still holds the grid of the short and upright screens: it goes with c-b3port5, not 4c.
- **Where it is.** The last block of `engine/b3-book.js` ("The callouts"): `B3CO` (state and `log`, which tests read; the name `CO` is taken by `engine/battle2-kind.js`), `CO_T` (H3 timing), `coNum`, `coStamp(key,text,'gold'|'slate')`, `coPill`, `coStatus(key,text,kind,flavor)` (collects statuses, at most two then "+N more"), `coRibbon(text,kind)`, `coCombo`, `coPep`, `coPips`, `coPop` and `coWord` (the routers behind `b3Pop` and `b3Word`), `coClear` (called by `b3OpenDeck` and `b3PlayReset`). The layer is `#b3-co` in `#b3-bar` (index.html); CSS is the last block of `b3-book.css` (`#b3-app .co...`, keyframes `b3c-co*`). Positions are design px: `coUnit(key)` (a monster from `bcFoePos`, a family member from `b3Spot` through the canvas box `B3SB.cv`).
- **For R26.** A knock-out has no callout yet: add the slate stamp "Knocked out!" after the number (`coStamp(key,'Knocked out!','slate')` in the `hit` beat when a family member's hp reaches 0), grey the card (it already reads `ko`), and on the `revive` beat the existing `b3Pop(...,'BACK UP!')` is already a gold stamp; add the green number (`coNum(key,hp,{heal:true})`), the Pep paid on the card (`coPep`) and the banner (`coRibbon(B3_SKILLS.pick_me_up.name,'quiet')`). Pick-Me-Up under Anyone is the list's order (`blSections`).
- **For R27.** After Continue in `engine/b3-repick.js`, the banner "Amy and Boppy tag in!" is `coRibbon(text,'herald')` with the list folded; `b3RepickPlay` plays the swap beats.
- **Tests.** `python3 tools/b3port_test.py --stage 4` (`--only4 --sizes` about 5 minutes). `check_callouts` is the pattern: call the functions on a held fight and sample `#b3-co` every 50 ms. Entrances grow from 1.9 times, so position checks wait 400 ms.

### Built: c-b3port5 (b3port5, 2026-12-02): the small screens, R26 and R27, the tests; the port is finished (what c-b3story2 must know)

- **What it did.** Short sideways screens (678 x 445, 852 x 393), upright screens (466 x 657, 393 x 852) and the rotated iPhone now stand on the storybook screen like the wide ones: the canvas is the scene (the whole screen on a short one, the mock's 2 to 1 row under the top edge on an upright one), the family and the monsters stand on the mock's tables scaled by `g.ks`, and the old grid is gone (`b3-deck.css` keeps only the base type size, the story's victory card look and the scene's background; its grid, `--bx-*`, the paper side column and the `#b3-lw` border are purged). `B3SB.stage` is gone (every size is the stage). Files: `engine/b3-book.js` (`b3StoryPlace`, `b3StoryBox`, `b3StoryFoes`), `engine/b3-ui.js` (`b3RenderBar`), `b3-book.css`, `b3-deck.css`.
- **Several monsters on short and upright screens** stand where the mock's `foePos` puts them (`B3SB_FOE_F`, `B3SB_FOE_B`, 104 and 96 wide); the H1 formations are wide-screen only, as in the mock, and the mock's clamp to the list's plaques applies on wide screens only.
- **Turn bar.** The mock's own counts (7 wide, 6 short, 5 upright faces), the bar ends at the landing face when it lies past the ribbon, and after drawing it a face that does not fit the room up to the tools (the game keeps the Speed, Win now and Exit tags the mock leaves off an upright screen) is left off, never the one who is up and never the landing face.
- **Fixed on the way.** Details on shows a member's statuses hanging over the card on short and upright screens (they grew the cards over the Combo bar); text under 12.5 px (the order number on a card face, the push and BREAK badges, the letters on faces) is 12.5 px; the empty side column no longer takes taps.
- **R26 and R27 were built here.** Card 4b handed them to 4c and 4c was retired as already built, so nothing held them. R26: a family knock-out is the number, the slate "Knocked out!" stamp (`B3_FORECAST.koStamp`), the card greys; a revive is the Pick-Me-Up banner, the green number, the gold "Back up!" stamp (the Pep paid is the existing `pep` beat). R27: after Continue on Pick your four the herald banner "Amy and Boppy tag in!" or "Amy tags in!" (`tagIn`, `tagIn1`, `sameFour`), with the swap beats playing and the list not open. Tests `check_r26`, `check_r27`.
- **Tests.** `python3 tools/b3port_test.py --stage 5` (`--only5` the other-size parity alone, about 3 minutes; `--only5 --r` R26 and R27): the family, the monsters, the cards, the Combo bar, the plate and the small plates against the mock at 1440 x 900, 466 x 657, 678 x 445, 393 x 852 and 852 x 393 in seven states, 6 px (scaled with the screen on a desktop). `python3 tools/b3_layout_test.py [size]` is rewritten on the new screen with the checks of `tools/b3story_test.py` (highlighted move on the screen and inside the list, no name cut, no text under 12.5 px, no tap under 44 px, every panel inside the screen and clear of the others, the list clear of a monster's face and of a waiting member, family and monsters on the screen, one Use button at most, Rose Mode, the end panel) at the six sizes and the rotated iPhone, three fights, Details off and on. `tools/b3_test.py` was already on the new screen (its deck-driving parts follow `#b3-list`, `#b3-cards`, `#b3-combo`).
- **For c-b3story2.** The mock (`battle-story.html`, `claude/battleux-mock2/src/`) can be deleted only after `tools/b3port_test.py`'s measurements are turned into fixed numbers (G3: "It dies with the mock"); `check_stage5` compares the other sizes with the mock row by row, so those rows need fixed numbers too. Pictures: `claude/battleux-mock2/compare-game.jpg` (Tom's 11-29 comp left, NEW 6 at 951 x 648 right), `claude/battleux-mock2/port/stage5.jpg` (mock left, game right) and `port/stage5-sizes.jpg` (the five other sizes, mock left, game right).
- **Two older faults found by the stage 5 run.** (1) `b3RenderList`: the `else` that cleared the list's width and top belonged to the slide check, so a render during the 180 ms slide (or a fight restarted on the same page) left the list at the screen's corner; fixed. (2) The list rows of `tools/b3port_test.py` had failed since deckfit1 removed the Rank line (the mock still drew it): the test now hides the mock's `.tsub`, as Tom's deckfit1 decision says. The rotated iPhone's scroll-into-view of the highlighted row used screen rectangles and so scrolled wrong; it uses layout offsets now.
- **Limits.** The Skeeter's sprite differs from the mock's by a few px in height; on a desktop the tolerance grows with the screen. An upright screen shows the Speed, Win now and Exit tags in a row the mock leaves empty, so its turn bar has two faces fewer than the mock's. `tools/b3port_test.py --stage 5` is a long run (about 40 minutes with all sizes).

### Built: c-b3story2 (b3story2, 2026-12-02): scene marks and the purge of the mock (the port is closed)

- **Marks.** `b3RenderMarks` (`engine/b3-book.js`, layer `#b3-marks` in `index.html`, rules at the end of `b3-book.css`, called from `b3Render` in `engine/b3-ui.js`) draws what table E2 L17 and the mock's `renderUnits` drew: ring and arrow on the aimed monster only when more than one stands, ring (arrow for one member who is not acting) on an aimed family member, the floor glow and its "<move> goes here" label for a `field` move, the red wind-up banner on short and upright screens, and the monster letters (with the damage when several are aimed) on upright screens and on short ones with several monsters. The canvas arrows are gone. The Flustered stars stay on the canvas (`b3Stars`). Rose Mode pictures, Try this and the keys hint were built by c-b3port2.
- **The mock is gone** (with its source, its cut frames, its prototype and its tests). Its numbers are `tools/b3_golden.json`, keyed by a hash of (size, the steps that put the mock in a state, the measuring script); `tools/b3_golden_test.py` replays them through `MockPage`, so every `open_mock` of the old test still names a state. To add a state, a new mock cannot be recorded any more: add a fixed number in `tools/b3_layout_test.py` instead.
- **Departures from the mock the test knows** (Tom's later decisions): nothing is highlighted when a turn opens (deckfit2), no caption box (nocaption1), no Details switch (deckfit2), no Rank line or Rank dots (deckfit1), a placeholder row at the end of a Vibe section, a Basic card 14 px taller. The list rows are compared by width and height; vertical places follow the game.
- **For c-b3story-five or any later screen card:** a game fact the mock did not show can only be tested against the game's own numbers now.
