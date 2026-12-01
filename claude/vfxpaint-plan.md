# Painted move effects (vfxpaint plan, 2026-11-28)

Card c-vfxpaint1 (tag vfxpaint1) wrote this plan. The repo copy is the original; the Project holds no copy.

## 1. What Tom asked for

Tom, 2026-11-28: "why do the sfx on moves look so bad". His brief for the card:

- The 37 library effects in `engine/vfx-library.js` are code-drawn flat shapes and look like clip art on the painted battle. Picture of the three proof effects as they are now: `docs/vfxpaint/before-code-drawn.jpg` (a comic star, blue dots, a flat beam wedge).
- Replace code drawing with painted art made in the Art Library: set pieces as painted pictures the engine moves; elemental effects (impact, fire, water, sparks, heal, shield) as short painted frame sequences drawn with glow and a ground shadow.
- Code keeps timing, placement and layers only.
- Step 1 (this card): this plan, and the Art Library entries for 3 proof effects only (clobber impact, drench splash, the Porsche set piece), with a Tom card to press Generate and Approve. The other 34 wait until Tom has judged the 3 in a real fight.

## 2. What I found (facts)

| Finding | Where |
|---|---|
| The library never meant code art. Its own `artAsset` field says painted: clobber "Procedural canvas/shader star + 3 gouache impact smear frames", drench "Hand-painted water fan sprites + glossy droplet particles (tintable)", Porsche "Hand-painted 2D side-3/4 Porsche SUV sprite + additive LED headlight cones". Code drawing was the placeholder that shipped (vfxlib1 to vfxlib3). | `art-factory/aot-stage2c-vfx-library-v11.json` |
| The painted effect sheets made before (138 `-fx-` sheets) came back as stickers: a flat yellow comic star, a flat white swoosh, a cartoon dust puff. Cause: their prompt (`fxHead`) said "painted as solid shapes with crisp edges, never faint haze" and "no cast shadow". That wording is what this plan reverses. | `tools/art-library/amy-prompts.js`, `art/raw/characters/amy-fx-kettlebell-swing-v1.png` |
| Those sheets were cut with a magenta key (`bake_amy_fx.py`). A soft glow keyed against magenta leaves a pink fringe, so the generator was told to avoid glow. | `tools/sprite-bake/bake_amy_fx.py` |
| Painted pictures are already drawn by one hook: `PROPART.draw(id,x,y,{h})` loads `art/props/<id>.webp` on first use. | `engine/prop-art.js`, `docs/PROP_ART.md` |
| An effect is `fn(g,x,y,u,z,p)`: `g` the canvas, `x,y` the middle of the unit it lands on, `u` 0 to 1 through the effect's own length, `z` the phone scale, `p` the params. Length, layer, target and lead time sit in tables (`P1_VFX_MS`, `P1_VFX_LAYER`, `P1_VFX_ON`, `P1_VFX_SELF`, `P1_VFX_LEAD`) and the Workbench Effects section reads them. | `engine/vfx-library.js`, `engine/b3-vfx.js` |
| The 37 split into 11 core primitives, 4 projectile engines and 22 set pieces. The three proofs cover the three kinds: clobber (38 moves use it, the most reused), drench (18 moves, tintable), the Porsche (1 move, Tom's Tarmac Porsche Transfer, a set piece that crosses the whole field). | same library file |
| A battle move with a painted pose is forbidden (standing rule 2026-11-20). This plan does not touch it: effects are not poses, and nothing here draws a person. | CLAUDE.md |

## 3. The design (my calls, one line each)

| # | Decision | Why |
|---|---|---|
| D1 | An elemental effect is one sheet of 8 frames (4 columns by 2 rows of equal squares) painted as light on flat pure black. | Black is transparency for light. The bake turns it into alpha by dividing each pixel by its brightest channel, so glow keeps its soft falloff and nothing is keyed out. A magenta key would pink-fringe every glow. |
| D2 | Opaque objects (the car, later every set piece) are painted on flat magenta like every other prop and keyed by the bake. | A black car on black would vanish. Magenta is the pipeline's existing key. |
| D3 | Blend mode is data, not code: `add` for fire, sparks, impact, heal (they glow), `normal` for water and solid pieces. | The painting is on the battle plate; additive light is what makes an ember read as light. |
| D4 | A sequence plays by `u`: frame = `u` times 8, with a cross-fade between neighbour frames. A multi-hit effect (clobber `hits` 1 to 7, `intervalMs`) replays the same 8 frames at each hit offset, as the code does today. | Keeps `P1_VFX_MS`, the specs and the Workbench sliders working unchanged. |
| D5 | The ground shadow is made by the bake, not the generator: a soft ellipse from the painted footprint, saved as its own picture, drawn first under `normal` blend. Flag per effect: Porsche yes, drench yes (pool where the water lands), clobber no (it lands in the air on the body). | A shadow painted on a flat key leaves a dirty halo. This is my reading of "drawn with glow and a ground shadow"; Tom judges it in the fight. |
| D6 | Drench is painted pale blue-white so `tintHex` can tint it (a multiply on an offscreen copy). | The library says drench is tintable (Windex blue, beige foam, cold brew, wine). |
| D7 | The prompt never says left or right. The bake turns the car and the beam to face right-to-left. | Amy's ability sheets learned the generator mixes sides up. |
| D8 | No brand name, badge, lettering or plate on the car. | The generator tends to print logos and garble them. |
| D9 | The prompt attaches one painted battle plate (`bgs/01-pond-town.webp`) and says to copy only its painting style, never its scene. | Matches the hand and the light; the story gates used the same trick. If the generator copies the scene, that is the first thing to change (a miss rule, section 7). |
| D10 | Code keeps timing, placement and layers only. A new `engine/vfx-paint.js` (`VFXPAINT.draw(id,g,x,y,u,z,opts)`), a data table `data/vfx-paint.js` (file, grid, frame count, blend, anchor, size, shadow flag) and the converted effect's function becomes one call into it. Params keep their names. | The engine seams stay; the tests and Workbench keep working. |
| D11 | No code fallback for a converted effect. Its drawer is deleted in the same change, and a fight preloads the pictures when it starts. Git history keeps the old drawer. | The purge rule (CLAUDE.md "Purge replaced files completely"). If Tom rejects the painted one, the old drawer is restored from git as a forward fix. |
| D12 | Group "Battle effects" in the Props tab; ids `prop-vfx-<effect>`. | Own section, found by one search. |

## 4. The three proofs: 4 pictures

Tom presses Generate on four Art Library entries (ADMIN > ART LIBRARY > Props > Battle effects). All four attach `bgs/01-pond-town.webp` for style. Prompts live in `tools/art-library/vfxpaint-prompts.js` (generic, nothing to fill in).

| Entry id | Picture | Frame or cell order the bake reads | Blend | Ground shadow |
|---|---|---|---|---|
| `prop-vfx-clobber-impact` | 8 frames on black, 2:1 | 1 flash point, 2 core and thin ring, 3 peak (core, wide ring, streaks, sparks), 4 ring wider, 5 faint ring, 6 ghost ring, 7 warm glow, 8 dying embers | add | no |
| `prop-vfx-drench-splash` | 8 frames on black, 2:1, pale blue-white water | 1 small burst, 2 fan, 3 peak crown with droplets and mist, 4 crown collapsing, 5 droplets arcing down, 6 falling plus ripple ring starts, 7 last drops, 8 faint ripples | normal, tinted | yes |
| `prop-vfx-porsche-car` | 1 car on magenta, 3:2 | one still, side three-quarter view, both wheels on one ground line | normal | yes |
| `prop-vfx-porsche-light` | 8 cells on black, 2:1 | cells 1 and 2 headlight beam (two shimmer states), 3 lens glare, 4 to 8 five frames of tire dust and wash rings | add (beam, glare), normal (dust) | no |

The Porsche is two pictures because a black car cannot sit on black and a beam cannot sit on magenta without a fringe. It is one effect in the game.

What Tom judges after the bake and wiring (step 2): the glow reads as light on the painted plate, nothing looks like a sticker, the frames flow, the water tints, the car belongs in the picture, the shadow sits right. He judges in a real fight, not on a sheet.

## 5. The other 34 (rough, firmed after the proofs)

| Kind | Effects | Treatment | Pictures (estimate) |
|---|---|---|---|
| Glow sequence | sizzle wave, razzle arc, racket rings, heal, shield ward, composure break, detonation pops (lettered pops: the generator paints the lettering) | 8 frames on black, like clobber | 7 to 9 |
| Floor decals | ground hazard mat (3 animated decals) | sequences with ground shadow | 3 |
| Icons | timeline chevrons, status badges | still sets on magenta (they are screen-rule icons: read in the fight first, may stay simple) | 2 |
| Projectiles | arc, boomerang, ally handoff | the painted props already exist (`art/props`); add glow trails only if the fight shows they need them | 0 to 3 |
| Set pieces | the other 21 (pod doors, controller, cake cart, dumpling, easel, spotlights, cushion fort, blanket castle, whoopee cushion, Sunday table, moon, tsunami, Rikers gates, Cattail Pier, ghost pepper, amphora, Waymo and Metro, eighth chair, jumbotron, Michael and the chopper, gym and crest) | one object picture each on magenta, plus a light or dust sheet where the effect glows | 25 to 35 |

About 45 to 55 pictures in all. Not firm: the count and the batches change once the proofs show what the generator can do.

## 6. Steps

| Step | Card | Who | Does |
|---|---|---|---|
| 1 | c-vfxpaint1 (this one) | Claude | This plan, the 4 entries, the Tom card below. Done when pushed. |
| 1b | t-vfxpaint-gen | Tom | Generate and Approve the 4 pictures in the Art Library. |
| 2 | c-vfxpaint2 | Claude | Bake script (`tools/sprite-bake/bake_vfx_paint.py`), `engine/vfx-paint.js`, `data/vfx-paint.js`, wire the three effects, delete their three code drawers, test, look at it in real fights in portrait and landscape. Hands Tom one play card. |
| 3 | Tom | Tom | Plays the three effects in a real fight and says keep or change. |
| 4 | per batch | Claude then Tom | Convert the other 34 in batches by kind. Each batch: entries, Tom card (the board's Generate button), bake, wire, delete the drawers, play card. |

Tests (step 2): `python3 -I tools/guide_timing_test.py`, `python3 -I tools/movebench/timing_test.py`, `python3 -I tools/movebench/fx_test.py`, `python3 tools/b3_vfx_test.py` (Chrome), a new `tools/vfx_paint_test.py` (the bake reproduces the repo files byte for byte, frame choice by `u`, cross-fade, multi-hit replay, tint, shadow, nothing throws when a picture is missing), `python3 tools/smoke.py`.

## 7. Miss rules and risks

| Risk | What to do |
|---|---|
| The generator paints a scene, sky or ground from the style picture. | Smallest change: add one line forbidding it; do not drop the picture unless it misses twice. |
| The black is not pure black (gradient or vignette). | The bake subtracts the measured black level and thresholds the corners. A real miss only if the frames have a visible box. |
| Frames not in equal cells or touching an edge. | The bake finds frames from the ink, as `bake_prop_sheets.py` does. Reject only if two frames merge. |
| The car comes out facing the wrong way. | Not a miss. The bake flips it (recorded as `flip` in `data/vfx-paint.js`). |
| A badge, logo or lettering on the car. | Reject with that note. |
| Glow still reads flat. | Tom's note decides. Do not swing: one change per try (CLAUDE.md "Fix a miss with the smallest change"). |
| Stop-loss. | Two rejects the same way on one entry: stop, write the handoff to `claude/next.md`, recommend the specific change (a reference picture from Tom, WAN already takes over after two xAI misses). |

Cost: the board's Generate button shows the estimate before it asks. A WAN picture is booked at $0.08 (`WAN_EST` in `tools/art-library/artgen.py`); I did not find an xAI per-picture price in the repo and will not guess one. No paid run happened in this session.

## 8. Built notes

Step 1 (vfxpaint1, 2026-11-28): this plan; `tools/art-library/vfxpaint-prompts.js` (4 entries, spliced into `data/art-prompts.json`, group "Battle effects"); `groups.js` knows `vfx`; `make-prompts.js` lists the module; `docs/vfxpaint/before-code-drawn.jpg`. Nothing generated, nothing baked, no engine change.

First pictures (2026-11-29, Tom asked for a first version of each; run 46290227405, xAI, $0.24, all four made, QA 14 to 16 of 15 or 16, nothing approved by the job). What the bake must know:

| Picture | What came back | Bake note |
|---|---|---|
| clobber impact | Good glow, 8 frames in the asked order, on black. A round firework ring with fine sparks (reads a little like a sparkler, not a thump). | Frames 3 and 4 are close; keep all 8. If Tom wants more thump in the game, the change is a thicker, lumpier ring, one change only. |
| drench splash | Good: crown splash, glassy droplets, ripple pool. The ripple pool is painted into every frame (a dark blue pool with bright rings), not only frames 6 to 8. | Black to alpha keeps the pool's bright rings; the bake adds no extra shadow for drench (drop the drench shadow flag). It is pale grey-blue, so tint works. |
| Porsche car | Clean black luxury SUV, side view, nose to the left (already the way the game needs). More photographic than painted (QA flagged the paint style). A dark magenta band under the wheels (the generator's shadow), and small wheel-hub badges. | Key magenta with a tolerance that also removes the dark magenta band. No flip needed. The bake adds the ground shadow. If Tom finds it too photographic, the change is one line asking for visible brush strokes. |
| Porsche beam, glare, dust | Cells 1 and 2 beam (cool white, warm white), 3 glare rays, 4 a grainy warm beam (not dust), 5 to 8 four dust swirl frames (not five). The beam is horizontal and widens to the right. | Cell map: beam 1, 2 and 4, glare 3, dust 5 to 8 (4 frames). The beam points the way the game needs (narrow end at the car's front, which faces left), so flip it. |

Step 2 (vfxpaint2, 2026-11-29): bake tool, engine/vfx-paint.js and the first ten approved effects (see docs/CHANGES.md "vfxpaint2").

Step 4 (vfxpaint3, 2026-11-30): Tom approved all 40 entries and asked for them all at once, before his look at the first ten (card t-vfxpaint-play, folded into t-vfxpaint3-play). Every entry is baked from its approved version (read from data/art-prompts.json) and every library effect but the three projectiles and Michael's sprint draws pictures. Rule used: the picture replaces what it shows; small screen-rule marks stay code. Object key: hue match to the measured background plus a border flood fill (enclosed patches count when nearly all background hue). Details and the reuse list: docs/CHANGES.md "vfxpaint3". Open: the SUV roof light keeps a faint pink halo; racket rings are big on Lounge Pass Flex (size unchanged since vfxpaint2). Both wait for Tom's look.
