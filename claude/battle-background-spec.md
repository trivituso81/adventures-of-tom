# Battle backgrounds: the HD set and the stage-zone rule (bghd1, 2026-12-02)

Replaces the October spec (1920 x 1080 pack, horizon 55% down, empty flat floor) and the prompt pack claude/battle-background-prompts.txt (deleted). Card c-bghd1; the install is card c-bghd-install.

Tom (12-01 23:54): "create all new assets for every battle background so that ... they align with the quality and resolution that I would expect to see on an iPhone duo unfolded landscape view, which is my primary viewport, and then my secondary viewport is desktop landscape ... logic in place for ... which part of the background is like land versus sky or water or areas that are walkable, so that way we can have a uniform set of rules in terms of likely characters are allowed to take up like, for example, 2/3 of the bottom of the screen".

## 1. What was wrong (facts, measured 12-02)

| Problem | Cause |
|---|---|
| Monsters stand in the pond (Tom's screenshot, Grump Hollow) | The old pictures put the ground line 55 to 60% down, but the storybook battle screen (b3story, Nov 30) puts feet from 46% to 81% down. The top half of the feet zone is water or wall in every old picture. |
| A big blank brown band under everyone | The old rule asked for a flat, empty, matte floor below 55%. At the new screen's size that band is 40% of the screen. |
| Soft on the Duo | The pictures are 1152 x 648. The Duo unfolded shows the battle at about 3340 device pixels across (cover fit, height 1878), so every picture is enlarged about 3 times. The canvas is also capped at 1920 wide (engine/battle-state.js battleFit). |
| Sides cut on the Duo | The canvas is 16:9 and fills the screen by cover, pinned to the bottom (engine/b3-book.js b3StoryPlace). The 867 x 669 Duo shows only x 14% to 86% of the picture; 951 x 648 shows 9% to 91%. |

## 2. The rule (data/battle-stage-zones.json is the source; this table is a copy)

Fractions of the picture, top and first edge = 0.

| Zone | Where | What it holds |
|---|---|---|
| Backdrop | top third (y 0 to 0.333) | Sky, water, walls, far scenery. Nobody stands here. |
| Top quiet band | y 0 to 0.10 | The turn bar and buttons sit here: calm sky or ceiling. |
| Ground line | y 0.333, one level line | Where the ground meets the backdrop. |
| Foot of the backdrop | y 0.28 to 0.40 | Low things against the backdrop (shore, fence, furniture at the wall). Behind every character. |
| Ground | bottom two thirds (y 0.333 to 1) | Solid, open, flat, walkable, evenly lit, mid brightness, gentle texture. Real ground (grass, earth, planks, tiles), not a blank colour. |
| Feet box | x 0.04 to 0.97, y 0.42 to 0.86 | Every foot of every fighter lands here at every supported size (measured 0.46 to 0.81). |
| Bodies band | y 0.12 to 0.86 | Heads and bodies stand in front of it (a boss head reaches 0.15). |
| Monster side, lane, family side | x 0.04 to 0.40, 0.40 to 0.62, 0.62 to 0.97 | Where each stands; attacks cross the lane. |
| Card strip | y 0.88 to 1 | Combo bar and family cards cover it: a slightly darker fringe of low ground cover. |
| Duo safe width | x 0.14 to 0.86 (prompt: "the middle 70 percent") | Every landmark and every painted word stays inside. |

`tools/battle_zones_test.py` fails when a Battle Lab fight at 951 x 648, 867 x 669, 1440 x 900 or 1920 x 1080 draws a foot outside the feet box or a head above the bodies band, when a background the game knows has no HD entry, or when a prompt drifts from the rule. `tools/battle-zones/overlay.py <picture>` draws the zones over a picture for checking by eye (gold = ground line, green = feet box, red = what the narrow Duo cuts off, blue = button and card strips).

A change to the battle screen layout that moves feet must change the zone file in the same push, and then the pictures are checked against it with the overlay.

## 3. Size

| Item | Value | Why |
|---|---|---|
| Generated | 2816 x 1584, 16:9, `res: '2k'` (measured on the 30 takes, 12-02; the prompts still say 2048 x 1152, which the generator ignores) | 2k is the most xAI's grok-imagine-image-2.0 makes. |
| Baked | bgs/hd/<file>.webp, 2816 x 1584, WebP quality 90, never shrunk | `tools/sprite-bake/bake_battle_bg.py`, run by the art-bake Action on approval. |
| Duo need | about 3340 x 1878 device px | 2816 is about 1.2x short: close to sharp, far better than 3x today. |
| Desktop | 1920 x 1080 or a 2880 wide Retina screen | at or above 1:1 |

## 4. The prompts

Source: `tools/art-library/battle-prompts.js` (30 entries `bghd-<file>`, groups Long Island, Los Angeles and Part 2 backgrounds). Each prompt is about 270 words (the old ones were about 1100): STYLE, CAMERA, LAYOUT in thirds, then the place's top third, top edge, foot of the backdrop, ground and fringe, and WORDS only for TONIGHT! (cafetorium) and STAGE 7 (backlot). Kept from Tom's rules: name only what should appear (no "no X" lists), never left or right (the light is "from high above", sides are "one side" and "the other"), no era or pixel words, no reference pictures, one complete prompt per picture. The old `bg-<file>` entries are in `retired-ids.json`; their approved pictures stay in art/raw/battle.

## 5. What Tom does

ADMIN > BOARD, card "Generate the 30 HD battle backgrounds": Generate all 30 pictures (or Generate and auto-approve what passes QA), then Approve or Reject each in the Art Library (Battle tab). Approve when the ground meets the backdrop about one third down and the bottom two thirds is open ground. Each approval is baked into bgs/hd by itself.

## 6. Places

| File | Game key (BG_FILES) | Used by |
|---|---|---|
| 01-pond-town | pond | Pond fights; every Long Island outdoor map and house interior without its own picture; Battle Lab |
| 02-griffith-park | griffith | Every Los Angeles outdoor map without its own picture |
| 03-school-classroom | classroom | School and school yard |
| 04-school-cafetorium | cafe | Cafetorium |
| 05-library-stacks, 06-library-reading-room | stacks, readroom | Hush Library |
| 07-moon-club, 08-moon-club-dome | club, dome | Moon Club |
| 09-car-barn, 10-boiler-room | barn, boiler | LA car barn |
| 11-terminal-zero, 12-gate-zero | term, gate | Airport |
| 13-studio-backlot, 14-soundstage | lot, stage | Studio |
| 15-oak-park, 16-inside-the-oak, 17-oak-crown-canopy | park, oak, canopy | The great oak |
| 18-dinner-table | dinner (added by data/ch15-battle.js) | Chapter 15 dining room fight |
| 19 to 22 glass tower | tower, towerarch, vault, pinnacle | Chapters 17, 18 |
| 23a, 23b forever engine | engine, engine_calm | Chapter 20 |
| 24-sorting-hall | sorting | Chapter 19 |
| 25-subway-tunnel, 26-subway-chamber | subway, chamber | Chapter 13 |
| 27-terminal-infinity, 28-flight-zero-cabin | infinity, cabin | Chapter 11 |
| 29-grump-hollow | hollow | Grump Hollow |

Not in this set (a later step, ask Tom first): the other Long Island outdoor areas (Square, Rivituso Row, Cattail Pier, Whispering Marsh, Sundial Hollow) still share Pond Town.

## 7. Install (card c-bghd-install, after Tom approves)

1. `engine/battle-draw.js`: read `bgs/hd/` and load ONLY the fight's picture when a fight starts (today all 30 load at boot; at 2816 x 1584 that is about 535 MB decoded, too much for a phone). Keep a dark fill while it loads. A place whose HD picture is not approved yet keeps its old picture until it is.
2. `engine/battle-state.js` battleFit: let the canvas follow the screen's device pixels up to about 3600 wide on the Duo (cap 1920 today), then measure frame time in a fight at 951 x 648 with device scale 3; if it drops, settle on the highest cap that holds.
3. Look at every approved picture with `tools/battle-zones/overlay.py` and in a real fight at 951 x 648, 867 x 669 and 1440 x 900; a picture whose ground line misses by more than about 5% of the height is named to Tom for a remake (the prompt is fixed by the smallest change).
4. Purge (Tom 11-05): the old bgs/*.webp, the old BG_FILES paths, the "65% down" comment in battle-draw.js, `CLIP_PREVIEW_BG` in engine/art-clips.js if it points at an old file; grep for every old name.
5. Tests: `python3 tools/battle_zones_test.py`, `python3 tools/b3_layout_test.py 951x648`, `python3 tools/smoke.py`.

## 8. First run (12-02, builds bghd1b and bghd1c)

| Step | Result |
|---|---|
| 30 made, $1.45 | 23 passed the zone check by eye. |
| 7 rejected, one fix each, $0.33 | 5 fixed (01, 14, 22, 27, 28). |
| 2 missed twice the same way | 29 Grump Hollow (pond water reaches 55% down), 18 dining room (sideboard reaches 56% down). Stop-loss: card c-bghd-two. |

What is going wrong with the two: the thing the place is about (the pond, the dinner) is painted on the floor in front of the backdrop at its natural depth, and the words "top third" or "along the ground line" do not hold it there. The generator also sets every ground line about 40 to 45% down, not 33%. Two word tweaks made it smaller but did not move it. The method for c-bghd-two: put the thing BEHIND something that forms the ground line itself, so it cannot come forward: Grump Hollow's pond seen beyond a low mossy bank that runs straight across the picture; the dinner table seen through a wide doorway in the back wall. One take each, on xAI (set `genreset` to now on both entries first, so the two rejects stop counting and the take does not go to WAN, which makes 1024 wide pictures).

## 9. The two remakes (12-02, card c-bghd-two, builds bghdtwo1a, 1b, 1)

| Picture | Take | Result |
|---|---|---|
| 29 Grump Hollow | low mossy bank across the picture, pond behind it | Pass: the nearest monsters stand on the bank. |
| 18 dining room | table seen through a doorway | Table fixed, but the back wall came down to 58%. |
| 18 dining room | baseboard named at one third | Same wall height (second miss the same way: stop-loss). |

The dining room's last take is kept: the bake cuts 23.6% off its top and trims the sides to 16:9 (`lift` in data/battle-stage-zones.json, read by bake_battle_bg.py), so its floor starts at about 45%. A future picture whose floor starts too low gets a lift instead of more tries (the most a lift may be is 0.30).

## 10. Installed (12-02, build bghdinst1)

Steps 1, 2, 4 and 5 done as written; step 2 settled on a cap of 2816 (3600 took 48 ms a frame against 17 to 19 ms, headless). Step 3: the ground line the generator paints is about 0.40 to 0.55, not 0.33, in most pictures; by eye on the overlay sheets the ones where furniture or wall base clearly comes down into the top of the feet box (0.42 to about 0.5) are 03 classroom, 04 cafetorium, 05 library stacks, 09 car barn, 08 moon club dome and 15 oak park. Tom approved all 30, so none is remade; a remake goes through a `lift` first (section 9). The approved raw pictures are 2048 x 1152 (the first run's note "2816" was wrong).

