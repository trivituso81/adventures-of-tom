# Batch 3: Gamer Geek, Tom's own six sheets (12-06)

Cards: t-polish6-pics (37 pictures, made 2026-12-06 18:08 to 18:25 UTC, $1.48 booked, run 47683354631), c-polishloop6 (this record, build polishloop6c), t-polish6-redo (24 pictures again), c-polish6-check2 (their check), t-polish6-clips (22 clips), c-pausehold1 (two engine changes for Hold On). Jobs: `data/studio-requests.json` batch-03. Process: claude/animation-studio.md sections 5 to 7, claude/studio/polish-loop.md.

## Pictures (jobs 1 to 37, Nano Banana 2.1 edit, 1K, seed 1)

Pulled with `studiogen.py --pull --batch batch-03 --out tools/shots/polish/batch-03/pull`. Every picture of Tom came back 768x1376.

**Fit (free).** `studio_fit.py pose <raw> art/raw/stage/studio-tom-idle-grey.png <out>`: shift 0,0 for all, feet row 1102 (the anchor's). The standing pictures with a prop low at his side (ct-S, cb-S, sg-S, cc-S, ho-S) use `--from 1060`: with the default 900 the leg lock cut the prop off at row 900 (the handheld showed the legs through it). The two Konami hop pictures change the legs, so they were fitted on the head band with no leg lock (scratch script, same region paste): the standing near foot lands on row 1090, the anchor's own near-foot row. Then a ghost cleanup: pixels within 16 of #808080 that touch the frame edge, above row 900, become flat 128 (the region paste carried pale smudges of the raw background around the hips; 1,868 to 17,283 pixels a picture; the jeans, 30 off grey, are untouched). Then `studio_fit.py talk` for every mouth picture onto its cleaned base (0 pixels differ outside each mouth box; ho-Aopen's box takes in the brows, a shout).

Filed: the passing pictures as `art/raw/stage/studio-tom-<id>.png` (the paths the clip jobs read), the 22 remade ones as `studio-tom-<id>-r1.png` (the record and the source of their own edit), the 8 raw props as `studio-prop-<name>.png`.

**Props, cropped and baked (free).** Each cropped to its solid pixels (corner colour, flood distance 70, 6 px margin; the magenta backgrounds have a gradient of up to 50 between corners) and baked with `bake_stage.py --kind prop --bg flatkey --tag polishloop6c` (couch and wave at `--px 640`). The button icons are one picture of three: baked as `tom/konamiup`, `tom/konamib`, `tom/konamia` (`--part n --of 3`), and the arrow turned 180, 90 and -90 degrees free as `tom/konamidown`, `tom/konamileft`, `tom/konamiright` (the engine's pop step cannot turn a picture). A magenta fringe on the rims (pixels within 3 px of the edge with red and blue over green by 40) was made transparent; not on the controller (it cut its purple strap) or the wave (real magenta strands). Registered in index.html: dustcloud, couch, partystar, pausedsign, floorpad and the six icons. The controller and the wave failed the critic and are not baked into the game; they are remade on t-polish6-redo.

**Critic** (a fresh general-purpose agent; brief, pages, `scores.json` and `notes.md` in `tools/shots/polish/batch-03/critic/`; it described each picture before scoring):

| id | Score | What it saw (start) | Smallest fix |
|---|---|---|---|
| ct-S | 6 | Head 3/4 left, level brows, eyes looking left, mouth closed with a slight downturn; wristwatch hand (picture right) holds a chunky red pad (D-pad, four round buttons, no  | Scale the red controller up to half his height. |
| ct-A | 3 | Head 3/4 left, brows knit, eyes turned to picture RIGHT (away from the monster), mouth closed frown; the WRISTWATCH is on the picture-left arm, whose open hand is raised; | Put the wristwatch back on the picture-right arm, the one holding the controller, as in ref-idle. |
| ct-B | 5 | Head 3/4 left, brows shot high, eyes huge and round looking left, mouth wide open in shock; the arm stretched forward-left at head height with an open empty hand wears th | Swap arms: the picture-right (watch) arm reaches forward-left with the open hand, the other arm hangs down. |
| ct-Bclosed | 5 | Same as ct-B with the mouth closed in a tight line; only the mouth area differs (pixel check); a faint grey ghost smudge sits left of the chin; inherits ct-B's watch on t | Remake as a mouth-only edit of the corrected ct-B. |
| prop-switchpad | 4 | A chunky bright red Pro-style pad with two grey analog sticks and small buttons; a thin GREY cord leaves its top and a grey loop hangs below; it does not match ct-S's red | Repaint as ct-S's controller: red, D-pad plus four round buttons, no sticks, red loop strap. |
| cb-S | 6 | Head 3/4 left, calm brows, eyes left, small closed smile; both hands hold a grey NES-style cartridge upright low in front, painted label to the viewer; watch on picture r | Scale the cartridge up to half his height. |
| cb-R | 5 | Head 3/4 left, brows knit, eyes turned to picture right, mouth closed frown; both hands hold the cartridge sideways at chest, label at the left end, the ribbed slot end p | Flip the cartridge end to end so the ribbed slot end points left at the monster. |
| cb-P | 3 | Head 3/4 left, brows knit DOWN (not up), eyes squeezed shut, one cheek puffed, lips puckered blowing; the cartridge stays at chest exactly as in cb-R, nowhere near his mo | Raise the cartridge so its slot end sits at his puckered lips. |
| cb-D | 8 | Head 3/4 left, brows pinched, eyes in a hard squint, mouth closed grimace; cartridge held sideways at chest just below the chin, mouth and chin fully clear; watch on pict |  |
| cb-Dtalk | 7 | cb-D with the mouth open in a cough; only the mouth area changed (pixel check); a faint light streak left of the chin. |  |
| prop-dustcloud | 8 | A big billowing grey cumulus cloud, soft sketchy shading, on pink. |  |
| sg-S | 5 | Head 3/4 left, calm brows, eyes left, small closed smile; a shut guide with neon tabs and GUIDE on the spine tucked under the picture-right (watch) arm at his hip; guide  | Scale the guide up to two thirds of his height. |
| sg-A | 7 | Head 3/4 left, chin a little forward, near brow knit and far brow raised (one brow high, moderate), eyes wide looking down at the book, mouth closed frown; a huge thick p |  |
| sg-Atalk | 7 | sg-A with the mouth open mid-word; only the mouth area changed (pixel check). |  |
| sg-B | 4 | Head and body unchanged from sg-A (no quarter turn), brows arched high, eyes wide looking DOWN at the book (not at the monster), big toothy grin; the guide is in the same | Turn the open guide so its inside spread (map and yellow block) faces the viewer, held out to the left. |
| sg-Bopen | 4 | sg-B with a huge open triumphant grin; only the mouth area changed; inherits sg-B's cover-forward book. | Remake as a mouth-only edit of the corrected sg-B. |
| cc-S | 5 | Head 3/4 left, level brows, eyes left, mouth closed slight frown; both hands hold a small grey NES-style controller low at the waist; controller about a fifth of his heig | Scale the controller up to half his height. |
| cc-A | 6 | Head 3/4 left, brows high, eyes wide, huge toothy grin with teeth together; both hands hold a chunky grey controller at chest (held, not lifted up); controller about a fi | Scale the controller up to half his height. |
| cc-Atalk | 6 | cc-A with the mouth open mid-shout; only the mouth area changed (pixel check); inherits the small controller. | Remake as a mouth-only edit of the corrected cc-A. |
| cc-B | 6 | Slight hunch, brows knit hard, eyes wide looking to picture right (not down at the controller), teeth clenched; both hands grip the controller at chest seen from its top  | Tip the controller face up toward the viewer so the thumbs read on the buttons. |
| cc-B2 | 3 | Face, hunch and hands are the same as cc-B; the thumbs sit in the same places (close-up check), so no different button press reads. | Move both thumbs onto clearly different buttons from cc-B. |
| cc-C | 7 | Head 3/4 left, brows high, eyes wide, huge toothy grin; both arms up, picture-left hand holds the grey controller high, picture-right (watch) hand a raised fist; controll |  |
| cc-Ctalk | 7 | cc-C with the mouth open shouting; only the mouth area changed (pixel check). |  |
| prop-couch | 9 | A long brown leather three-seat couch, square arms, tapered wooden legs, clean mid-century lines. |  |
| prop-partystar | 9 | A big five-point gold star, faceted, with white sparkle glints. |  |
| ho-S | 5 | Head 3/4 left, level brows, eyes left, mouth closed; watch hand holds a giant grey Game Boy-style handheld low at his side, face to the viewer with screen, D-pad and two  | Give the handheld ho-A's design: the single chunky red START button with its label. |
| ho-A | 6 | Head 3/4 left, near brow knit and far brow up (not both shot high), eyes wide, small closed frown; watch hand holds the handheld up, turned three quarters to the left, ch | Raise both brows high for urgent alarm. |
| ho-Aopen | 5 | Brows now pulled DOWN in a hard furrow, eyes wide, mouth a wide square scream; changes span brows to chin; reads furious rather than a frantic, earnest kid. | Keep the brows shot up high instead of furrowed down. |
| ho-B | 3 | Head 3/4 left, brows raised, eyes wide looking down at the handheld, small closed mouth; handheld in the same place as ho-A; the raised hand is gone and NO hand touches t | Put the other hand flat, pressing down on the red START button. |
| ho-Btalk | 3 | ho-B with the mouth open; only the mouth area changed (pixel check); inherits the missing slam. | Remake as a mouth-only edit of the corrected ho-B. |
| prop-pausedsign | 9 | A rounded dark-grey banner with a white outline and bold white PAUSED, on magenta. |  |
| kc-A | 4 | Head tilted left and down, brows relaxed, eyes HALF-LIDDED looking down, closed-mouth smirk; standing on the near foot, far leg lifted behind, both arms straight out, emp | Open the eyes wide with a big toothy geeky grin. |
| kc-A2 | 4 | Same half-lidded smirk as kc-A; standing knee bent more, far leg still lifted; arms at the same height as kc-A (not tipped). | Use kc-A's corrected wide-eyed grin on this picture. |
| kc-B | 9 | Head 3/4 left, brows high, eyes wide and bright, huge open beaming grin; both arms up and out with fists; watch on picture right. |  |
| prop-floorpad | 7 | A flat grey NES-style controller slab seen three quarters from above, raised D-pad at left, B and A round pads at right, clearly separated; B and A small next to the D-pa |  |
| prop-konamiicons | 9 | Three round painted buttons: grey with a white up arrow, red B, red A. |  |
| prop-staticwave | 6 | A curling wave of crayon-like rainbow strands on pink; reads as a rainbow wave, but there is no TV-static grain or snow in it. | Add fine black-and-white static speckle through the rainbow bands. |

Across the batch (its notes, short): the watch moved to the other arm in the Controller Toss wind-up and follow-through; the controller is three different objects (ct-S a pad, ct-A a remote, the prop a pad with sticks); ho-S's handheld is not ho-A's; most props are under half his height in at least one picture (E04); four action pictures repeat their base pose (cb-P, sg-B, ho-B, cc-B2); the Konami balance has half-closed eyes and a smirk (E54, E55); every mouth picture changes only the mouth.

## The redo (t-polish6-redo, jobs at rev 2, one change each, $0.96)

My calls, one line each:
- Kept under the bar: cb-S (6) and cb-R (5). The critic wanted the cartridge bigger in the standing picture and turned round in the chest picture; cb-D (8) and cb-Dtalk (7) passed with the same cartridge the same way round, so changing two of the four would make it grow or flip in the middle of the move. The dust is drawn by the game from his mouth toward the monster either way.
- Redone though they passed: cc-C (7) and cc-Ctalk (7). The controller is made twice as big in every other Couch Co-Op picture, so the victory pose must hold the same size or it would shrink in the pop clip.
- A job may only take its source from an earlier job, so the Controller Toss chain runs from the wind-up: ct-A is made from the standing picture (the controller twice as big, the watch kept on its wrist), and the standing picture, the follow-through and the thrown controller are made from it.
- Edits of a picture that was nearly right take the fitted r1 picture itself as the source, so everything the fix does not name stays the same pixels.

| Job | Name | Source | Prompt (start) |
|---|---|---|---|
| 1 | studio-tom-ct-A | art/raw/stage/studio-tom-ct-S-r1.png | He swings the same red controller, now twice as big, about half his height, up and back over the shoulder of the wristwatch arm, gripping it by one end like a sword handle, ready to slash; the wristwa |
| 2 | studio-tom-ct-B | job 1 | The same man just after a big sword swing: the wristwatch arm stretched forward toward the left edge and up at head height, that hand open and empty, the controller gone. The forward arm, the one with |
| 3 | studio-tom-ct-Bclosed | job 2 | Mouth closed, lips together. Nothing else changes. His legs, feet, clothes, pose and the flat grey background stay exactly as they are, with no shadow. |
| 5 | studio-tom-cb-P | job 4 | He lifts the same cartridge up to his face, still sideways in both hands, until its long top edge is right at his puckered lips, and blows hard across it: cheeks puffed out round, eyes shut tight, bro |
| 10 | studio-tom-sg-B | job 8 | He has turned his body a quarter toward the left edge and holds the same open guide out toward the left edge in both hands at chest height, the open book turned all the way round so the viewer sees th |
| 11 | studio-tom-sg-Bopen | job 10 | Mouth wide open in a huge triumphant grin, as if shouting. Nothing else changes. His legs, feet, clothes, pose and the flat grey background stay exactly as they are, with no shadow. |
| 12 | studio-tom-cc-A | art/raw/stage/studio-tom-cc-A-r1.png | The controller he holds is twice as big, about half his height, the same design, still held up in front of his chest in both hands. Nothing else changes. His legs, feet, clothes, pose and the flat gre |
| 13 | studio-tom-cc-Atalk | job 12 | Mouth open in a relaxed oval, as if mid-word. Nothing else changes. His legs, feet, clothes, pose and the flat grey background stay exactly as they are, with no shadow. |
| 14 | studio-tom-cc-B | art/raw/stage/studio-tom-cc-B-r1.png | The controller he holds is twice as big, about half his height, the same design, and tipped face up toward the viewer so both his thumbs show pressing its buttons. Nothing else changes. His legs, feet |
| 15 | studio-tom-cc-B2 | job 14 | His two thumbs move onto different buttons of the same controller: one thumb now presses the cross pad, the other a different round button than before, and his shoulders sit a little lower. Nothing el |
| 16 | studio-tom-cc-C | art/raw/stage/studio-tom-cc-C-r1.png | The controller in his raised hand is twice as big, about half his height, the same design. Nothing else changes. His legs, feet, clothes, pose and the flat grey background stay exactly as they are, wi |
| 17 | studio-tom-cc-Ctalk | job 16 | Mouth open in a relaxed oval, as if mid-word. Nothing else changes. His legs, feet, clothes, pose and the flat grey background stay exactly as they are, with no shadow. |
| 18 | studio-tom-ho-A | art/raw/stage/studio-tom-ho-A-r1.png | Both his eyebrows shoot up high on his forehead. Nothing else changes. His legs, feet, clothes, pose and the flat grey background stay exactly as they are, with no shadow. |
| 19 | studio-tom-ho-Aopen | job 18 | Mouth wide open in a frantic shout, both eyebrows still shot up high. Nothing else changes. His legs, feet, clothes, pose and the flat grey background stay exactly as they are, with no shadow. |
| 20 | studio-tom-ho-B | job 18 | The other hand, the one without the wristwatch, comes down and presses its palm flat onto the round red START button on the handheld's face, and he leans a little over the handheld toward the left edg |
| 21 | studio-tom-ho-Btalk | job 20 | Mouth open in a relaxed oval, as if mid-word. Nothing else changes. His legs, feet, clothes, pose and the flat grey background stay exactly as they are, with no shadow. |
| 22 | studio-tom-kc-A | art/raw/stage/studio-tom-kc-A-r1.png | His eyes open wide and bright, his brows lift, and his small smile becomes a big wide geeky grin showing his teeth. Nothing else changes. His legs, feet, clothes, pose and the flat grey background sta |
| 23 | studio-tom-kc-A2 | job 22 | The landing of a hop: the same standing leg, its knee bent a little more, the far leg still lifted, both arms out to the sides tipped slightly. Nothing else changes. His clothes and the flat grey back |
| 25 | studio-prop-switchpad | job 1 | Show only the red controller he holds, with its loose dangling wrist strap, alone and whole, the same design and colour, large and centred. No man, no hands. Plain flat bright magenta background (#FF0 |
| 32 | studio-prop-staticwave | art/raw/stage/studio-prop-staticwave.png | Add fine black-and-white TV static speckle all through the rainbow bands of the wave. Nothing else changes. Plain flat bright magenta background (#FF00FF) everywhere around it, no shadow, no other obj |
| 33 | studio-tom-ct-S | job 1 | He lowers the same controller to hang by one end from the same hand at his side, its loose wrist strap dangling, the other arm relaxed; a calm face looking toward the left edge, mouth closed. His legs |
| 35 | studio-tom-sg-S | art/raw/stage/studio-tom-sg-S-r1.png | The guide he holds is twice as big, about two thirds of his height, the same design with its neon tabs and GUIDE lettering, still shut and held upright against his side in the same hand. Nothing else  |
| 36 | studio-tom-cc-S | job 12 | He lowers the same controller to just in front of his belt, held in both hands, arms relaxed; a calm face looking toward the left edge, mouth closed. His legs, feet, clothes and the flat grey backgrou |
| 37 | studio-tom-ho-S | job 18 | He lowers the same handheld to hang at his side in the wristwatch hand, its red START button facing the viewer, the other arm relaxed; a calm face looking toward the left edge, mouth closed. His legs, |

## The clips (t-polish6-clips, jobs 38 to 59, H3 Max, 768P, seed 1, 1.5 s, $2.64, at most $3.96)

Every movement of his body in the six sheets' paid lists (rule E53): 22 clips. Each goes from one checked picture to another (first and last locked and different), prompt in the approved shape (locked camera, flat grey, feet planted unless he hops, timed beats, physical motion only, hands named by the wristwatch, ends settling into the exact final frame). A held prop is put in his hand by the 0.1 s flash on picture S (rule E58), so no clip makes one appear; the slip clip ends on the follow-through with the mouth closed (the hold then swaps the mouth on it, rule E56). The 13 sources that are remade on t-polish6-redo are read from their final paths, which do not exist until c-polish6-check2 files them, so an early tap sends nothing (the runner's preflight stops on a missing repo source).

Speed (rule E57: no part faster than about 4 times; a clip is made 1.625 s long). Lengthened inside Tom's seconds: Cartridge Blow's raise 0.3 to 0.5 s (his sheet's own beat), the guide's pivot 0.40 to 0.45 s (from the silent pause before it), Couch Co-Op's raise, hunch and pop 0.3 to 0.4 s each (so the first 0.25 s of Mario Party! and the first 0.3 s of I'm the Party Star! are said while the clip still plays, mouth closed), Hold On's slam 0.25 to 0.4 s (starting at 0.8 s, so it still lands on It's paused! at 1.2 s), the Konami hop onto the controller 0.3 to 0.4 s (starting at 0.5 s as the controller lands). The ten Konami hops stay at his 0.37 s a word, 4.4 times: each word is one play, forward and backward in turn, and his timing has no room to give. The counter Unpaused uses the slam clip once in 0.4 s (its flash puts him straight into the hand-up picture) and the down clip after the line.

| Job | Clip | First | Last | Plan |
|---|---|---|---|---|
| 38 | ct-up | ct-S | ct-A | on screen 0.60 s at its slowest play, about 2.7 times (made 1.625 s) |
| 39 | ct-slip | ct-A | ct-Bclosed | on screen 0.60 s at its slowest play, about 2.7 times (made 1.625 s) |
| 40 | ct-down | ct-Bclosed | idle-grey | on screen 0.90 s at its slowest play, about 1.8 times (made 1.625 s) |
| 41 | cb-up | cb-S | cb-R | on screen 0.50 s at its slowest play, about 3.2 times (made 1.625 s) |
| 42 | cb-blow | cb-R | cb-P | on screen 0.50 s at its slowest play, about 3.2 times (made 1.625 s) |
| 43 | cb-lower | cb-P | cb-D | on screen 0.80 s at its slowest play, about 2.0 times (made 1.625 s) |
| 44 | cb-down | cb-D | cb-S | on screen 0.70 s at its slowest play, about 2.3 times (made 1.625 s) |
| 45 | sg-up | sg-S | sg-A | on screen 0.50 s at its slowest play, about 3.2 times (made 1.625 s) |
| 46 | sg-pivot | sg-A | sg-B | on screen 0.45 s at its slowest play, about 3.6 times (made 1.625 s) |
| 47 | sg-stow | sg-B | sg-S | on screen 1.10 s at its slowest play, about 1.5 times (made 1.625 s) |
| 48 | cc-up | cc-S | cc-A | on screen 0.40 s at its slowest play, about 4.1 times (made 1.625 s) |
| 49 | cc-drop | cc-A | cc-B | on screen 0.40 s at its slowest play, about 4.1 times (made 1.625 s) |
| 50 | cc-mash | cc-B | cc-B2 | on screen 0.80 s at its slowest play, about 2.0 times (made 1.625 s) |
| 51 | cc-pop | cc-B | cc-C | on screen 0.40 s at its slowest play, about 4.1 times (made 1.625 s) |
| 52 | cc-down | cc-C | cc-S | on screen 0.70 s at its slowest play, about 2.3 times (made 1.625 s) |
| 53 | ho-up | ho-S | ho-A | on screen 0.40 s at its slowest play, about 4.1 times (made 1.625 s) |
| 54 | ho-slam | ho-A | ho-B | on screen 0.40 s at its slowest play, about 4.1 times (made 1.625 s) |
| 55 | ho-down | ho-B | ho-S | on screen 1.20 s at its slowest play, about 1.4 times (made 1.625 s) |
| 56 | kc-hopon | idle-grey | kc-A | on screen 0.40 s at its slowest play, about 4.1 times (made 1.625 s) |
| 57 | kc-hop | kc-A | kc-A2 | on screen 0.37 s at its slowest play, about 4.4 times (made 1.625 s) |
| 58 | kc-win | kc-A | kc-B | on screen 0.80 s at its slowest play, about 2.0 times (made 1.625 s) |
| 59 | kc-down | kc-B | idle-grey | on screen 1.05 s at its slowest play, about 1.5 times (made 1.625 s) |

## Open, noticed and not fixed here

- The Konami line is said over the hops, which are moving clips; a mouth there needs a talk copy of the hop clip or a Konami talk picture, and neither is in the paid list. Decide when the move is wired.
- Faint smudges beside the chin on three mouth pictures (critic note 9): cleaned on the remake; invisible at 200 px.

## Animatic round 3 with the stage pictures (polishloop6c)

Couch Co-Op and Konami Code were filmed again with the real couch, Party Star, floor controller and button icons (`record.py --animatic`, one capture each was not real time on the test machine and was filmed again twice; no page errors), each scored by a fresh critic (logs `claude/studio/polish/four_player_couch_co_op.md` and `konami_code.md`, animatic 3). Both STOPPED by the stop-loss, as expected with no body pictures or clips on screen; the layer lines the pink boxes broke now pass (Couch Co-Op L9 3 to 7, Konami L9 3 to 8, Konami L1 to 7). Free stage fixes the critics named, for the wiring session (one at a time, after the clips are in): Couch Co-Op, the couch slides out from 5.4 s and is gone by 6.2 s, the star fades by 5.6 s, the 3.4 s punch aims at the monster row so PARTY STAR! and Deedee stay in frame, a third burst on the fly swarm and each burst clear of its number, SENSORY OVERLOAD! away from the star. Konami, the floor controller about 1.4 times bigger (a pad as wide as a shoe), the hop lights on the arrows, the wave rolling from the controller over every monster, the icon rows clear of the camera punch and the turn bar, +30 LIVES about 40 px lower, the closing flash at 9.70 s.

## Round 2 check (c-polish6-check2, build polish6check2a, 2026-12-06): STOPPED by the stop-loss

The 24 rev 2 pictures were made by t-polish6-redo (run 47768357685, about $0.96 booked). Fitted as round 1 (`studio_fit.py pose`, `--from 1060` for the four standing pictures, the head-band fit for kc-A and kc-A2, the ghost cleanup, `talk` for the six mouth pictures; every foot on row 1102, 0 pixels changed below the leg lock, 0 outside each mouth box). Tom then asked (23:44) to try Buzzy, the connector he installed: six pictures were made again there on Nano Banana Pro (1K, his Buzzy credits; no price per picture is shown by the connector), project 6b16643bc0099722009d0a1d: cb-P (from cb-D, the smaller step to the lips), sg-S (from sg-S r2 with sg-A as a second reference), cc-B2 (from cc-B r2), ho-S (from ho-A r2), prop-switchpad (from ct-A r2). They are filed as `-bz`.

A fresh critic scored all 29 on one sheet with each move's passed pictures beside them (brief: claude/studio/batch-03-critic2-brief.md; scores below). 13 of 29 at 7 or more.

| id | Score | What it saw (start) | Smallest fix |
|---|---|---|---|
| ct-S | 5 | Standing, head three quarters left, pupils glancing right, flat brows, mouth closed in a flat line (reads cool, not joyful); red controller hangs from the wristwatch hand | Scale the controller up about 1.5x to its ct-A size, same grip point. |
| ct-A | 6 | Wristwatch hand above the shoulder gripping the controller's end stub like a sword handle, controller lying back over the head (about 0.62 of his height), strap hangs; ot | Turn the downturned mouth into a determined closed-mouth grin, keeping the knit brows. |
| ct-B | 6 | Wristwatch arm raised forward-left, elbow bent, open empty hand at head height; other hand loose at hip. Eyes wide, but brows are angled down into an angry V and the open | Raise both brows high and round, keeping eyes and mouth. |
| ct-Bclosed | 7 | Same as ct-B with the mouth closed as clenched bared teeth; nothing outside the mouth looks changed. Inherits ct-B's angry brows, so it must be remade from the fixed ct-B |  |
| prop-switchpad | 1 | Not a prop picture: it is the whole ct-A pose (Tom holding the controller over his shoulder) on magenta. Breaks 'no man, no hands'. | Discard; cut the controller alone (or use the fixed -bz). |
| prop-switchpad-bz | 6 | Red controller alone, front view, centred on magenta: d-pad, two pills, four round buttons, two shoulder bumpers, strap from the lower-left grip. Colour matches ct-A but  | Add ct-A's cylindrical grip stub at the strap end and stretch the body to ct-A's proportions. |
| cb-P | 3 | Cheeks puffed round, eyes squeezed shut, lips pursed blowing: good face. But the other hand holds a second small flat grey cartridge-like stick at his lips while the gian | Remove the small stick and raise the giant cartridge so its slot edge meets his lips. |
| cb-P-bz | 4 | Same strong blowing face; the giant cartridge stays at the chest (same size and position as cb-R) and a thin grey bar runs from its top-left corner up into his mouth like | Delete the grey bar and tilt the giant cartridge up so its slot edge meets his lips. |
| sg-S | 4 | Standing, soft small closed smile (E20), book shut under the wristwatch arm at his side. Book is a cream cover with black GUIDE lettering, about 0.28 of his height: a dif | Drop it; use sg-S-bz (its book already matches sg-A). |
| sg-S-bz | 5 | Same pose and small closed smile; the book now has sg-A's grey cover, embossed GUIDE and controller icon, with tabs. Book is about 0.28 of his height, smaller than sg-A's | Scale the book up about 1.4x to sg-A's page height (the small smile also needs to become a big grin). |
| sg-B | 5 | Head turned left, one brow cranked high, big toothy grin, pupils right; the book is in exactly sg-A's spot at his chest, not held out to the left, no pivot. Right half no | Move the open book out to the left at arm's length (wristwatch arm extended), keeping the face. |
| sg-Bopen | 7 | Same as sg-B with a big open grin, tongue visible; nothing outside the mouth looks changed. Must be remade from the fixed sg-B. |  |
| cc-S | 3 | Small closed smile with side glance (E20). Hands hold a small top-edge view of a controller at the chest, and directly under it hangs a large front view of a grey SNES-st | Repaint as one controller (cc-B's design) held low in both hands. |
| cc-A | 4 | Big toothy challenge grin, wide eyes (good face); body, hands and the stacked double controller are pixel-identical to cc-S, so the controller never rises and still reads | Repaint as one controller (cc-B's design) raised to the chest. |
| cc-Atalk | 6 | cc-A with the mouth opened to a round 'oh' that drops the grin; nothing outside the mouth looks changed. Inherits the double controller. | Open the mouth as a wide grin (corners up) instead of a round oh. |
| cc-B | 7 | Hunched slightly, brows in a hard V, eyes intense, teeth clenched. PlayStation-style grey controller, two sticks, tilted, about 0.42 of his height. Other hand's thumb res |  |
| cc-B2 | 5 | Same as cc-B except the wristwatch thumb now lies flat pointing left across the d-pad below the right stick. The other hand's thumb is unchanged from cc-B (still on the r | Move the other hand's thumb down onto a face button of the left cluster. |
| cc-B2-bz | 7 | Same face and controller as cc-B. Other hand now lies over the top of the left grip with the thumb pressed down on the upper button / left stick area; wristwatch thumb pr |  |
| cc-C | 6 | Arms up, other hand holds the controller high, wristwatch hand a fist; huge toothy grin, wide eyes: great face. Controller is a third design (d-pad, triangle and bar, fou | Repaint the raised controller as cc-B's design at the same size. |
| cc-Ctalk | 7 | cc-C with an open celebrating shout; nothing outside the mouth looks changed. Remake from the fixed cc-C. |  |
| ho-S | 2 | Flat neutral face, small closed mouth (E20). The giant handheld (START button facing viewer) floats in the air beside him: the wristwatch hand hangs at his side and the o | Drop it; use ho-S-bz (the wristwatch hand holds the device). |
| ho-S-bz | 6 | Wristwatch hand holds the device's lower right edge, other hand at his side; device identical in size, place and facing to ho-A. Face is small: brows slightly up, small c | Give the face a big expression: wide bright eyes and a big closed grin. |
| ho-A | 6 | Wristwatch hand holds the device, other hand raised high beside his head ready to slam; brows shot up, eyes wide. The mouth is partly open in a grimace (teeth showing), b | Close the mouth, keeping brows and eyes. |
| ho-Aopen | 8 | ho-A with a huge frantic open mouth, brows high, not angry; nothing outside the mouth looks changed (beard stretched with the jaw only). |  |
| ho-B | 6 | Wristwatch hand holds the device; other hand comes round from behind the device's left edge and curls its fingers over the START button from the side: a grip, not a flat  | Put the other palm flat on START from the front, arm in front of the device. |
| ho-Btalk | 7 | ho-B with an open 'oh' mouth; nothing outside the mouth looks changed. |  |
| kc-A | 8 | Balance on the near foot, other foot kicked up behind, arms straight out to the sides; wide eyes, big toothy geeky grin, mouth closed. Joyful, clean, no artefacts. |  |
| kc-A2 | 7 | Same as kc-A except the standing knee bends a little more; arms and face unchanged (arms not tipped). Small but readable landing dip; no artefacts. |  |
| prop-staticwave | 6 | A curling rainbow wave on deep pink-magenta, cut off at both edges. The 'static' is coarse black scribble hatching and white flecks, reading as marker strokes rather than | Lay fine-grain black-and-white noise over the rainbow bands only, and clear the specks off the background. |

Filed (score 7 or more, base and mouth both usable): `studio-tom-kc-A.png` (8), `studio-tom-kc-A2.png` (7), `studio-tom-cc-B.png` (7), `studio-tom-cc-B2.png` (the Buzzy cc-B2-bz, 7). The Konami Code's four clip sources now all exist. Every other round 2 picture is kept as `-r2` (the Buzzy ones as `-bz`, the wave as `studio-prop-staticwave-r2.png`) and is not read by any job. Not baked: the controller (best 6) and the wave (6). Clip prompts not changed: no clip's first or last picture changed except the four filed ones, whose prompts already match them.

Passing mouth pictures whose base failed (ct-Bclosed 7, sg-Bopen 7, cc-Ctalk 7, ho-Aopen 8, ho-Btalk 7) are not filed: a mouth picture is remade whenever its base changes.

**The stop-loss (same miss twice):** cb-P (the cartridge never reaches his lips: three tries on two models, each keeps it at his chest and adds a stick or bar at the mouth), ct-S (the controller smaller than in ct-A), sg-S (the shut guide smaller than sg-A's), sg-B (no quarter pivot, the book stays in sg-A's place), ho-B (no flat slam on START), the wave (no fine static).

**What is going wrong (my read of the frames):** an edit of a picture that already holds a prop keeps that prop where it is and adds the change as a new thing: cc-A kept the small round 1 controller and stacked the big one under it (cc-S and the whole cc chain inherited it), cb-P added a stick, round 2's ho-S kept the handheld in the air with no hand. When the change is a big move of a held prop (raise to the lips, pivot the book out), the model keeps the old pose. The chain also passes faults along (cc-S, cc-A, cc-C made from each other). Faces in the standing pictures stay as neutral as the idle (critic note: E20 strictly fails all four).

**Recommended next (needs Tom's word, card t-polish6-fix):** make each failed picture fresh from his grey idle anchor with the move's passed prop picture as a second reference (cc-B's controller for all of Couch Co-Op, sg-A for the guide, the Buzzy controller for Controller Toss, ho-A's handheld), never from a picture that already holds a smaller copy; and change the blow so he bends his head down to blow across the top edge of the cartridge held at his chest (his sheet says the cartridge comes to his mouth; three tries show a cartridge half his height cannot reach his lips without covering his face). Two thresholds for Tom from the critic: E04 says a prop is at least half his height, but most props in the passed pictures measure about 0.4 (the critic passed 0.4 when it matched the rest of the move); and whether a standing picture must keep the idle's calm face so the clip starts on it (the critic scored them against E20). Also seen: kc-B (passed in round 1) has a straight seam across both jean legs at about row 900 (E13).

## Round 3 (c-polish6-check2, build polish6check2b, 2026-12-07): Buzzy remakes, 10 filed, 13 of 22 clips ready

Tom (12-07 08:05): "Let's continue in this conversation" (t-polish6-fix unanswered on the board). My reading: its second choice, remake on Buzzy in this session (Nano Banana Pro, 1K, his Buzzy credits; 18 pictures, no price per picture shown), with the blow changed to a head bend down to the cartridge at his chest. Method: every pose picture made fresh from `studio-tom-idle-grey.png` with the move's passed prop picture as a second reference, or from a passed picture of the same move; face fixes made on Buzzy from the base and pasted with `studio_fit.py talk` (0 pixels changed outside the face box); ho-A's mouth pasted by hand (rows 505 to 620) because the fit took the brow change. All poses: feet on row 1102, 0 pixels changed below the leg lock.

A fresh critic scored the 18 (brief: claude/studio/batch-03-critic3-brief.md): 9 at 7 or more.

| id | Score | What it saw (start) | Smallest fix |
|---|---|---|---|
| ct-S | 6 | Standing, big toothy grin, wide eyes, brows up (joyful). Red controller hangs vertically from the wristwatch hand by a short top nub, strap dangling; other hand loose at  | Scale the controller up to about 0.42 of his height (same design, same grip), so it matches ct-A and the other moves. |
| ct-A | 5 | Wristwatch arm crosses the chest and grips the controller by a long red cylinder handle beside his head, body resting behind the head over the near shoulder; other hand o | Redraw the controller at prop-switchpad's proportions (grip to grip about 0.42 of his height, short nub, no long handle) |
| ct-B | 8 | Wristwatch arm stretched forward and up, open empty hand at head height, other hand at hip. Huge round eyes, brows arched high, mouth a big open O of shock. No prop, no s |  |
| ct-Bclosed | 7 | Same as ct-B with the jaw closed into a clenched-teeth grimace (lips apart, teeth together), reads as a nervous eek. Outside the mouth and jaw nothing differs that I can  |  |
| prop-switchpad | 6 | Red controller alone on pure magenta: d-pad in a circle on the left grip, two slanted dashes, four loose face buttons in a diamond on the right grip, two shoulder bumpers | Move the wrist strap to the face-button grip so it matches the controller he holds in ct-S and ct-A. |
| cb-P | 7 | Head dropped down and forward onto the cartridge, eyes squeezed fully shut, brows crunched, lips puckered right on the top edge, cheeks moderately puffed. The cartridge i |  |
| sg-S | 4 | Standing, closed guide tucked in the wristwatch hand at his side, coloured tabs sticking out, GUIDE on the spine. The book is about 170 px tall = 0.22 of his height, agai | Scale the closed guide up so its cover matches one cover of the open guide in sg-A (about 0.33 of his height tall), keep |
| sg-B | 3 | The book is in exactly the same place as sg-A, held at the chest in both hands (other hand on the left cover, wristwatch hand on the right cover); no quarter pivot, not h | Turn the open guide around and hold it out toward the left edge so the glowing spread faces the viewer. |
| cc-S | 6 | Standing, big toothy grin, wide eyes (joyful). Grey controller held low at the hips in both hands (other hand on the left grip, wristwatch hand on the right grip), same b | Scale the controller up to cc-B's size (about 0.42 of his height), same position and grip. |
| cc-A | 8 | Upright, controller pixel-identical in size and place to cc-B (about 0.42 of his height, at belly height rather than chest), other hand on the left grip, wristwatch thumb |  |
| cc-Atalk | 8 | cc-A with a big open laughing mouth, tongue showing. Nothing outside the mouth and jaw differs that I can see; the beard reaches lower only because the jaw dropped. The c |  |
| cc-C | 8 | Both arms up: the other hand lifts the controller overhead, turned so its button face shows (d-pad left, face buttons right, consistent with cc-B seen from the front); wr |  |
| cc-Ctalk | 8 | cc-C with a wide open shouting laugh, tongue showing. Nothing outside the mouth and jaw differs that I can see. Controller is far above the mouth. |  |
| ho-S | 8 | Standing, big toothy grin, wide eyes, brows up. The giant grey handheld (green screen, red START button with the word START, facing the viewer) is held by its lower right |  |
| ho-A | 7 | Same handheld in the same place in the wristwatch hand, START showing. The other arm is raised high above the handheld, palm open. Brows shot high, eyes wide, mouth a sma |  |
| ho-B | 4 | The hands are swapped against the plan and the watch is gone: the near arm (the one wearing the watch in ho-S and ho-A) now spreads its fingers over START with a bare wri | Keep the wristwatch hand holding the lower right corner as in ho-A and put the other (raised) hand flat on START. |
| ho-Btalk | 4 | ho-B with an open shouting mouth, which is fine and clear of the handheld; nothing outside the mouth and jaw differs that I can see. It carries ho-B's swapped hands and m | Remake from the fixed ho-B, mouth only, same open shape. |
| prop-staticwave | 6 | A curling rainbow wave crossing the frame edge to edge, the bands drawn as dense multicoloured grain with some white and dark flecks. It reads as glittery crayon, not bla | Lay a fine grey-white-black TV snow speckle through the bands so the static reads, keeping the wave shape. |

Filed to `art/raw/stage/studio-tom-<id>.png`: ct-B, ct-Bclosed, cb-P, cc-A, cc-Atalk, cc-C, cc-Ctalk, ho-S, ho-A, and round 2's ho-Aopen (it differs from the new ho-A only inside the mouth box, 265 to 434 by 477 to 623). The others are kept as `-r3`. Clip prompts changed (one change each, rev stays 1, no clip made): 42 cb-blow (he bends his head down to the cartridge, which stays put), 43 cb-lower (he lifts his head, the cartridge stays put), 53 ho-up and 55 ho-down (the handheld stays where it is; ho-S now holds it where ho-A does). The Cartridge Blow sheet's four lines about the blow now say the head bends down to the cartridge at his chest (beatsheet check passes).

Clips with both pictures: 13 of 22 (ct-down, all four of Cartridge Blow, cc-drop, cc-mash, cc-pop, ho-up, all four of Konami Code). Waiting: ct-up, ct-slip, the three guide clips, cc-up, cc-down, ho-slam, ho-down.

**Stop-loss (same miss twice):** sg-S (the shut guide small, three times), sg-B (no pivot, twice), ct-S (the controller smaller than in ct-A, twice), ho-B (no flat slam with the right hands, twice: a grip from behind, then the hands swapped and the watch gone), the wave (not black-and-white static, twice; this time coloured glitter).

**Found:** sg-A, passed in round 1, has three hands (one on each cover and a third pointing). The guide's design asks for two hands holding a giant open book and a third to point: the same kind of conflict as the blow. Also ct-A's controller is stretched with a long handle (round 2 kept it), and the critic sees ct-A, sg-A and sg-B as sly (E54).

**Recommended next (Tom's word, card t-polish6-fix2):** the guide held open on the wristwatch forearm, cradled against his chest, so the other hand is free to point (sg-A, sg-Atalk, sg-B remade; sg-S shut in the same arm). For sizes, words like "the same size as the reference" are ignored; the next prompts give the prop's size against his body (from his shoulder to his hip). ho-B made from ho-A by moving only the other hand. The controller: one canonical picture first (the strap at the end he grips), then ct-S and ct-A from it.

## Round 4 (c-polish6-check2, build polish6check2e, 2026-12-07): the guide in one arm, 3 filed, 15 of 22 clips ready

Tom (09:38): "ok next round" (t-polish6-fix2 Go). The guide sheet changed to the one-arm hold first (polish6check2d). 15 Buzzy pictures (Nano Banana Pro, his Buzzy credits): the controller with its strap moved to the end he grips; cc-S from the passed cc-A (lowered a little); ho-B from the filed ho-A moving only the other hand; sg-A fresh from the idle with sg-A r1 as a reference, then made giant by an edit with its size given against his body; sg-B, sg-S, sg-Atalk from it; ct-S and ct-A fresh from the idle with the new controller as a reference and sizes against his body; ho-Btalk; the wave fresh from words (text only). The wave missed a third time (coarse dots), so its static was added in code (fine black and white noise at 38 percent over every colour band, the background set to pure magenta).

A fresh critic scored the 11 (brief: claude/studio/batch-03-critic4-brief.md): 3 at 7 or more.

| id | Score | What it saw (start) | Smallest fix |
|---|---|---|---|
| ct-S | 5 | Big joyful grin, wide eyes, brows up. Wristwatch hand at his side holds the red controller by its top grip, strap dangling loose; other hand relaxed open by the thigh; tw | Scale the controller up to about 0.45 of his height (the size ct-A's controller is brought down to), same grip, same str |
| ct-A | 4 | Knit brows, wide eyes turned up toward the controller, teeth-together grin (mouth closed). Wristwatch hand raised beside his head grips the controller; other hand open at | Redraw the controller with prop-switchpad's proportions (no extra handle stub), at the same size as ct-S's, gripped by o |
| prop-switchpad | 8 | Red gamepad alone on magenta, centred and large: D-pad, two pill buttons, four round buttons in a diamond, two shoulder bumps, grey strap looped on the right grip. Clean  |  |
| sg-S | 5 | Big eager toothy grin, wide eyes, brows raised. The shut grey guide (GUIDE on its face, magenta and green tabs) is tucked upright under the wristwatch arm, that hand unde | Make the shut guide about 0.4 of his height tall so it matches sg-A's book, tucked the same way. |
| sg-A | 6 | The open guide (spread about 0.73 of his height wide) rests on the wristwatch forearm against his chest, that hand under it; the other hand's index finger jabs the left p | Face only: replace the small smirk with a big closed-teeth eager grin and lift one brow high. |
| sg-Atalk | 6 | Mouth only: wide open with the upper teeth and tongue showing, corners pulled down. Under sg-A's V brows it reads as an angry shout, not an excited quote. Nothing outside | Lift the mouth corners into an excited open grin (and remake it from sg-A once sg-A's face is fixed). |
| sg-B | 4 | Same pose, book position and pointing finger as sg-A, with both pages tinted glowing yellow and a yellow glow round his face. Big toothy grin, one brow arched high, eyes  | Hold the open guide out toward the left edge, tipped up so its glowing page faces the viewer, with the other hand pointi |
| cc-S | 7 | Big toothy grin, wide eyes, brows up: joyful. Both hands on the grey controller (wristwatch hand on the right grip with its thumb on the stick, other hand on the left gri |  |
| ho-B | 4 | Wristwatch hand holds the grey handheld at its right edge as in ho-S and ho-A (about 0.39 of his height, same object). The other hand lies flat on START, but no forearm r | Paint the other forearm crossing in front of the handheld from his near shoulder to the hand on START, so the hand is at |
| ho-Btalk | 6 | Mouth only: wide open, upper teeth and tongue showing, corners down; with the base's lowered brow it reads as an angry yell more than frantic. Nothing outside the mouth a | Round the open mouth into a frantic O with level corners (and remake it from ho-B once the hand is fixed). |
| prop-staticwave | 7 | A curling rainbow wave on magenta (two stacked sets of red, orange, yellow, green, blue, purple bands), crest curling at the top right, fine black and white speckle plus  |  |

Filed: `studio-tom-cc-S.png` (7; the same body pixels as cc-A, so clip 48 now keeps the controller where it is and he leans in a little), `studio-prop-switchpad.png` (8), `studio-prop-staticwave.png` (7). Both props cropped to their solid pixels and baked (`bake_stage.py --kind prop --bg flatkey --tag polish6check2e`, the wave at `--px 640`), the 3 px pink rim made transparent (the strap is black now and the wave has no magenta in it), registered in index.html as `tom/switchpad` and `tom/staticwave`. The rest kept as `-r4`. sg-A also filed after a face-only fix (a fresh critic: 7, the sly look gone, nothing outside the face changed); round 1's sg-A (three hands) and sg-Atalk kept as `-r1`, and sg-Atalk is remade from the new sg-A next round. Clips with both pictures: 15 of 22; waiting: ct-up, ct-slip, sg-up, sg-pivot, sg-stow, ho-slam, ho-down.

**Stop-loss:** ct-S and ct-A (the controller 0.30 against 0.68, and ct-A's becomes a long paddle with a handle stub: three rounds), sg-B (no pivot: three rounds), sg-S (the shut guide smaller than the open one: four rounds), ho-B (the slam: three rounds, this time the arm grows out of the screen).

**What is going wrong:** Nano Banana Pro on Buzzy keeps a held prop's size only when the prop stays where it is (the blow, cc-S from cc-A, every face fix); when the prop must move, change hands or turn (the controller to the shoulder, the book out to the left, a shut book under the arm, a hand coming round to the front), it redraws the prop at a size of its own or loses an arm. Size words against his body worked once (the giant guide) and failed twice (both controllers).

**Recommended next (Tom card t-polish6-fix3):** a different picture model for the three moving-prop pictures (ct-A, sg-B, ho-B), gpt-image-2 on Buzzy, given the filed picture before and after the move as two references; and the two standing size misses (ct-S, sg-S) fixed for free by the tool: the prop cut out and scaled about the hand that holds it to its size in the next picture.

## Round 5 (c-polish6-check2, build polish6check2f, 2026-12-07): a second picture model, 2 filed, 15 of 22 clips ready

Tom (10:28): "ok, i approve. but id like to view whats been done so far" (t-polish6-fix3 Go). A page of every Gamer Geek picture so far was published for him (claude.ai artifact "Gamer Geek pictures", rows per move, filed or being remade, the baked props). 8 Buzzy pictures: ct-A (twice), sg-B (twice) and ho-B on gpt-image-2; sg-Atalk and ho-Btalk on Nano Banana Pro (face only). gpt-image-2 draws him at its own size and place, so its pictures were fitted by a scale search (`fitscale.py`: scale about the feet, feet on row 1102, x by the head band or by the feet), keeping their own legs. ct-S's controller was enlarged for free about the hand that grips it (`scaleprop.py`, the red of the controller only, the hand pasted back on top) to 296 px long, the most that keeps it above his feet: a controller half his height hanging from his hand would touch the floor, which the sheet asks for.

A fresh critic scored the 5 (brief: claude/studio/batch-03-critic5-brief.md):

| id | Score | What it saw (start) | Smallest fix |
|---|---|---|---|
| ct-S | 7 | Head a quarter turn left, brows high, eyes wide, big toothy grin. The other hand hangs open at his side. The wristwatch hand holds the red controller by its right grip, w |  |
| ct-A | 4 | Wide sword stance. The other hand reaches forward with the palm open. The wristwatch hand holds the controller up behind his head by its right grip, so it reads more as h | Rebuild it from ct-S's parts. Use ct-S's head at its size, redrawn with knit brows, eyes fixed left at the target and a  |
| sg-Atalk | 8 | Same as the PASSED sg-A except the mouth, which is now a big open laughing grin with upper teeth and tongue. The beard and chin drop a little with the jaw, which is natur |  |
| ho-B | 5 | He leans a little forward and left. Brows high, eyes very wide, closed mouth in a small flat worried line. The wristwatch hand grips the right side of the handheld, the s | Paint the other arm's upper arm and elbow running from his far shoulder down across the front of the handheld, over the  |
| ho-Btalk | 8 | Same as ho-B except the mouth, which is now a wide open shocked yell with teeth and tongue showing, and the beard drops with the jaw. Everything outside the mouth matches | No change to the mouth. Remake it from ho-B once ho-B's arm is fixed. |

Filed: `studio-tom-ct-S.png` (7), `studio-tom-sg-Atalk.png` (8). ho-Btalk (8 on its mouth) is not filed: its base ho-B fails. The rest kept as `-r5`. sg-B's two gpt tries: the book ran 85 px off the left edge (sliding him would move his feet), then he faced right in a polo shirt. sg-S was not tried: the free scale works only on the red controller.

**Stop-loss on both models:** ct-A (his head 0.27 of his height against 0.32, the controller boxier and strapless; before that, a paddle), ho-B (the arm grows out of the handheld, again), sg-B (no turn, or the wrong way), sg-S (the shut book too small). 15 of 22 clips have both pictures.

**What is going wrong:** whenever a held prop has to travel (to the shoulder, out to the side, shut under the arm) or an arm has to cross in front of a prop, both models redraw the prop or the arm. Every picture that passed kept its prop where it already was.

**Recommended next (Tom's word, card t-polish6-fix4):** change the four pictures so the prop stays still, the one thing that works: the guide reveal stays in the reading pose with his head snapped to the monster and the page glowing (the game draws the glare); the guide standing holds the book open low at his waist on the same forearm; the slam is a big thumb jab on START by the wristwatch hand that holds the handheld, the other hand up in a stop gesture; the Controller Toss wind-up is a low backswing, the controller swung back behind his hip, then the underhand swing lets it slip.

## Tom's verdict (2026-12-07 11:44, build polish6check2g): every picture fails

After viewing the page of every picture: "everything fails. the expressions are so outlandishly cartoonish and sometimes scary that's disturing and loses the look and feel of the game. controller toss - its a red controller it doesnt look like a nitendo switch controller. cartridge blow - the catridge blow is waaay to big and hes just holding it in his arms and looks like hes kissing or blowing on its side instead the part where you used to blow in. strategy guide looks like an encylopedia dn tom looks maniachal! 4 playeyer cop ops is ok but his expressions are terrible. hold on its paused - is he playing a gameboy with one button it and looking at the back of it? konami code looks ok but i can see the floor pad prompt isnt orietned correctly for him to jump on"

Added the same day to Tom's eye: E65 (faces natural, never cartoonish, manic or scary; the bar is the hero picture and Reserve Card Flex), E66 (held props the real object at a holdable size), E67 (props look like the real thing: a Nintendo Switch controller, a game strategy guide, a Game Boy), E68 (used the real way: the cartridge blown into its open end, the screen toward his face), E69 (the floor pad flat on the ground). E04 and E55 reworded to point at E66 and E65.

**Why the loop passed what Tom fails:** the six sheets asked for "big, exaggerated caricature" faces and props "at least half his height" (E55 and E04 as written), and the critic scored against those words with no picture of the game's look beside it. The filed pictures stay as the record; none is used for a clip. Next: t-polish6-reset (rewrite the sheets' faces and props by E65 to E69, remake, show Tom the set on his page before any clip; the critic compares with art-factory/refs/tom-hero.png).

**Spent on Gamer Geek pictures so far:** fal $1.48 (37 pictures, round 1) and $0.96 (24, the redo), both booked estimates in data/costs.json; Buzzy 46 pictures on his Buzzy credits (5 on 12-06 night, 18 in round 3, 16 in round 4, 7 in round 5; no price shown by the connector); a share of $0.42 of xAI Art Library prop pictures on 12-02 shared with five other Vibes. No clip was made.

## Cartridge Blow, 2026-12-07 afternoon (handoff)

Best so far: claude/studio/batch-03-wip/studio-tom-cb-P9d.png (with the pose cb-P9 and the cartridge pictures cart2 and cart_level beside it). Built in parts per E70: Buzzy pose (raw cb-P9, from the idle anchor plus the cartridge picture turned level by code), the approved cartridge label pasted exactly (label crop 366,173 to 696,458 of the level cartridge, pasted at 219,538 to 272,576), eyes only edited and pasted back (box 270,440 to 410,505, feather 5). Tom 13:58: gently closed eyes are fine while blowing (E74). Open faults from the critics: action reads a little like kissing because the near hand hides the open end; cartridge slightly small and flat lit (looks pasted). The shirt patch is correct (half under his wrist). Cartridge pictures on Buzzy: alone https://res-prod.buzzy.now/file-service/75a663b8-8e70-4445-8831-a6a8b0455679.png, level https://res-prod.buzzy.now/file-service/3aae9b5a-e38a-4f44-9a56-f0aae29966b8.png. Process: claude/studio/polish-loop.md 5a (piccheck, bgnorm, two critics, whole picture first). Tom lifted the three-try limit for that conversation only.

## This session (c-polish6-check2, build polish6check2o, 2026-12-07 evening): the 5a process, props alone first

Tom (14:09): "Finish Cartridge Blow from claude/studio/batch-03-wip/studio-tom-cb-P9d.png using the 5a process (piccheck, two fresh critics, whole picture first, nothing failed reaches me); closed eyes are fine while blowing. Then fix the Hold On Game Boy screen to face him, then make the remaining Gamer Geek pictures the same way, each prop made alone first. Use Buzzy for pictures."

New free tools: `tools/polish/picbrief.py` (the critic's packet for one picture: runs piccheck, copies the full and zoom views, the grey anchor, the failed and passed versions, writes the brief with Tom's words and every line of Tom's eye as a yes or no, eight scored lines P1 to P8), `tools/polish/fithead.py` (fits a picture whose legs change by the head band, no leg lock), `piccheck.py --feet 1090` (a one-foot balance stands on the anchor's near foot, row 1090).

25 Buzzy pictures (Nano Banana Pro, 1K, his Buzzy credits; project 6b172f9df7482c91085c37ac; the connector shows no price). Every picture below went through 5a: bgnorm, the fit, piccheck, then two fresh critics each with the whole picture first. Nothing that a critic failed is on Tom's page.

| Picture | Tries | Result | What the critics saw |
|---|---|---|---|
| prop: Game Boy (front) | 1 | PASS, PASS (filed `studio-prop-gameboy.png`) | the 1989 brick, no words |
| prop: classic grey controller | 1 | PASS, PASS (filed `studio-prop-nespad.png`) | |
| prop: red Switch controller | 1 + 3 free fixes | PASS, PASS (filed `studio-prop-joycon.png`) | mirrored so the light is upper left, its plus repainted as a left controller's minus, the rail patch repainted |
| prop: strategy guide, shut | 2 + 2 free fixes | PASS, PASS (filed `studio-prop-guide.png`) | the blank yellow box became a painted crest with no letters; drop shadow removed keeping the page block |
| kc-A one-foot balance | 2 (mouth-only edit) | PASS, PASS (filed) | first try showed teeth where the sheet says mouth closed |
| kc-A2 hop landing | 1 | PASS, PASS (filed) | |
| kc-B victory | 1 | PASS, PASS (filed) | |
| ct-B empty-handed shock | 1 | PASS, PASS (filed) | |
| cb-P the blow | 3 | STOPPED (5a step 4) | see below |
| ho-A Game Boy up | 2 | STOPPED (stop-loss) | see below |
| cc-A ready to play | 2 | PASS and FAIL | the controller about twice real size (the first try three times) |
| ct-S standing with the controller | 2 | FAIL, FAIL | mouth open with teeth (sheet: closed), the strap a broken grey stroke, one critic: controller twice real size; the first try held it in the wrong hand |
| sg-S standing with the guide | 2 | FAIL (both tries the same way) | the guide turned sideways under his arm, so it reads as an art book |

Filed pictures replace the ones Tom failed at 11:44; those are kept as `-tf` (kc-A, kc-A2, kc-B, ct-B). The clip jobs read the new files; no clip was made.

**Cartridge Blow (cb-P), stopped after three tries.** Try 1 (free plus one face edit from P9d: both eyes closed, one cheek puffed, the cartridge shaded): both critics FAIL, one reads it as a kiss (lips pursed on the top corner, the wristwatch hand over the contacts), both say the cartridge is too long and flat for an NES cartridge (1.4 to 1, the real one near square) and the label looks pasted. Try 2 (P9d with the true cartridge turned on its side as a second reference: cart2 rotated by code, contacts toward his mouth): the face is right at last (lips in a small O off the slot, both cheeks puffed, eyes closed) but the model laid the cartridge with its contacts along the bottom again. Try 3 (that picture with the true cartridge laid over it, asking the model to remove the old one and repaint the hands): it drew a copied Mario-style label, contacts at the bottom. Free composites of the true cartridge into try 2 (fingers pasted back on top) left visible pieces of the old cartridge and broken fingers, so none went to a critic. Kept in `claude/studio/batch-03-wip/`: cb-P11, cb-P12 (the good face), cb-P14, and `cart_side_cut.png` (the true cartridge on its side, cut out).

**Hold On (ho-A), stopped (the same miss twice).** The Game Boy alone passed. Try 1 (the idle plus the Game Boy turned three quarters): the screen faces the viewer again and the Game Boy is about a third of his height. Try 2 (a plain magenta stand-in slab, to paste the Game Boy into by code): the slab came back clipboard-size and facing the viewer too.

**What is going wrong (the same thing in both, and in sg-S).** The picture model paints a held object in its showroom position (an NES cartridge label upright with the contacts at the bottom, a Game Boy screen toward the viewer, a book turned to show itself) at a size of its own, whatever the reference picture and the words say. Every picture that passed today holds its prop the way it is usually shown (a controller in both hands, buttons out) or holds nothing.

**Recommended next (Tom's word, card t-polish6-fix5).** A stand-in placed where the model already put the prop: for the blow, P9d edited so its cartridge becomes a flat magenta block of the same size and place (the model drew the level hold at the right size in P9d; only the label direction was wrong), then the true cartridge from `cart_side_cut.png` pasted into the block by code, the fingers kept because magenta keys cleanly. For Hold On, a staging change only Tom can make: the screen toward his face means the viewer sees the Game Boy's grey back, and he presses START with his thumb (a real player's hold); or the screen toward the viewer with his eyes on the monster, like aiming a remote at it.

### Continued after Tom's answer (same conversation, 2026-12-07 15:46 to evening, build polish6check2p)

Tom (15:44): "The game boy is fine as is, yes to the cartridge"; (15:46): "Can't you continue here". 12 more Buzzy pictures.

| Picture | Result |
|---|---|
| ct-Bclosed (oops, mouth shut) | 2 tries (the first a teeth grimace); PASS, PASS, filed |
| cb-P the blow, magenta block method | 3 tries, STOPPED. The block method worked for the cartridge itself: P9d's cartridge became a magenta block by one edit, the true cartridge (`cart_side_cut.png`) went in by code (`batch-03-wip/cb-magenta-paste.py`), and one touch-up edit made it painted, kept only inside the cartridge box (the touch-up had also turned his forearms into sleeves). Critics then failed it three ways in turn: a kissing read (lips on the corner, cheeks flat), then balloon cheeks and the contacts drawn as a window on the label face, then a drawn slot line that looks pasted. Every critic said the same root fault: held level and seen from the front, the open end is edge-on, so at phone size the blow into it cannot show and it reads as a kiss. Kept: cb-Pmagenta, cb-P23, cb-P25. |
| ho-A Game Boy up, screen to the viewer | 3 tries, stopped. Size accepted by Tom's 15:44 answer (critics told so). Faults left: bug-eyed eyes (white all round, irises crossing) and the raised hand hovers over the top edge, not over START; the hand edit did not move the hand. Kept: ho-A3, ho-A4. |
| ct-S standing with the controller | 3 tries, stopped: the third has a solid strap and closed mouth, but one critic sees no thumbstick on the controller, the other a sly smirk. |
| sg-S standing with the guide | 3 tries, stopped: the guide is turned sideways under his arm every time (the third try was a reworded prompt; it should not have been sent). |

Recommended next (Tom card t-polish6-fix6): hold the cartridge upright under his mouth with the open end up (his own 13:23 words, "the blown in end should be facing up"), made by the same block method, so the slot faces up and shows; the game sends the dust out of its far end toward the monster.

## Round 3 (polish6check2s, 2026-12-07)
- Passed: cb-R (face-only Buzzy edit, then the face region pasted onto the filed cb-P by `batch-03-wip/facepaste.py`; both critics PASS).
- Learned: the model keeps the cartridge's size and design only for a tiny pose change (an 18 px lowering kept it 133 wide). A bigger change shrinks it to 95 to 102 px or breaks the arms. Pasting a cartridge over the model's own leaves halos. A face-only edit plus a code paste of the face keeps all else identical.
- cb-D stopped (3 tries): hard squint = scrunched or snarl with teeth; mild wince = sly or smug (P2 3, P8 4 from both critics). Next: a gently closed-eyes face (E74), or the face from a passed picture. Last candidate: `batch-03-wip/studio-tom-cb-D-stopped.png`.
- cb-S stopped (3 tries): cartridge 102 px wide, ghost 475 in piccheck. Next: small steps from cb-R, or a magenta stand-in at exactly 133x147. Last candidate: `batch-03-wip/studio-tom-cb-S-stopped.png`. Scripts: `cartpaste.py`, `mkcritics.sh`.
- Not started: all Hold On pictures, the redos cc-A, ct-S, sg-S and their dependents.

- Tom (12-07 18:30): "Stop retrying phrases that are no good for image generators." Eye rule E76. The squint wording for cb-D is dropped for good (it failed in four wordings); the next session describes plain shapes only (eyes closed, mouth closed) and never rewords a failed mood phrase.

- The word 'dusty' never goes in a picture prompt: dust is a cloud the game draws (Tom 18:31: "Why would an image prompt use dusty eyes that's idiotic"). Beat-sheet words describe the move, not the picture; picture prompts get plain shapes only.

## Round 4 (polish6check2w, 2026-12-07 late evening): 6 filed, Buzzy out of credit

16 Buzzy pictures (Nano Banana Pro, 1k, 9:16), then the 17th came back "insufficient credit". Every picture below went through 5a (bgnorm, fit, piccheck, two fresh critics on the whole picture first).

| Picture | Tries | Result | How, or what the critics saw |
|---|---|---|---|
| cb-D | 2 | PASS, PASS, filed | Try 1: a face-only edit of cb-R (eyes closed, small calm smile) pasted by box (`boxpaste.py`); both critics: the cartridge still touches his beard, reads as nuzzling. Try 2: one small edit moved hands and cartridge down by about a chin height; the cartridge kept its size (116 px wide, the same as cb-R). |
| cb-Dtalk | 1 | PASS, PASS, filed | mouth-only edit, `studio_fit.py talk` (0 px outside the mouth box) |
| cb-S | 3 | STOPPED | Try 1 and 2: cb-S-stopped with its cartridge painted magenta at 133x147, one edit repainted the hands on the block, the true cartridge keyed in (`magkey.py`, `defringe.py`). Critics: a green and magenta fringe (fixed), then "the cartridge sits too high, not at the belt" and "same as the failed one". Try 3: the idle anchor with a magenta block lower (middle at the belt), one edit painted the arms to it, cartridge keyed in, holes filled from the anchor (`HOLEFROM`). Both critics pass pose, face, prop size (P1 to P6, P8) and fail only P7: the cartridge edge is crisper than the painting and a pale rim shows at its right and bottom right (E13). Kept: `batch-03-wip/studio-tom-cb-S-stopped2.png`, `studio-tom-cb-S-magenta-low.png`. |
| ho-A | 3 | STOPPED | Eyes: two face edits barely changed them; the idle anchor's eyes pasted by code (same place, same size) fixed them (both critics P2 7). Hand: lifted 45 px by code (`armlift.py`); both critics read it as a salute and want the palm over START on the front. Two edits (a magenta oval over START, then the hand pasted there with a magenta forearm) both came back with the hand lying on the Game Boy, holding it. Kept: `batch-03-wip/studio-tom-ho-A5.png`. Tom card t-polish6-fix7. |
| cc-A | 2 | PASS, PASS, filed | cc-A-e2 (real-size controller); one critic failed the cord ending in the air; one edit made it hang down and pass behind his leg. |
| cc-Atalk | 1 | PASS, PASS, filed | |
| cc-S | 1 | PASS, PASS, filed | one edit from cc-A: controller lowered to the belt, calm face to the left |
| cc-C | 2 | PASS, PASS, filed | try 1 failed one critic on the eyes (white below the irises); an eyes-only edit pasted by box |
| cc-B | 2 | FAIL, FAIL | pose right; face read angry (deep V brows), then sad (brows up in the middle, corners down). Kept: `studio-tom-cc-B-t1.png`, `-t2.png`. |
| ct-S | 2 edits, no critic | missed by eye | mouth made even (`studio-tom-ct-S-e4.png`); two hand edits kept the hand over the top of the Joy-Con (the first also turned it into a gamepad). The magenta stand-in (`studio-tom-ct-S-magenta.png`) was not sent: out of credit. |

Clip prompts changed (rev stays 1, no clip made): 43 cb-lower (eyes stay closed, the cartridge comes down to his upper chest), 44 cb-down (he lifts his head and opens his eyes), 48 cc-up (the controller comes up from the belt to his stomach). 9 of 22 clips now have both pictures passed in the new style (Konami Code 4, Cartridge Blow 2, Couch Co-Op 2, Controller Toss 1).

Learned: a face that will not change by edit is fixed by pasting the same face part from a passed picture or the anchor (cb-R, ho-A). A pose the model will not draw is reached with a magenta block placed by code at the exact size, the model painting only the limbs to it. A picture that failed only one thing must be named as such to the next critics, or they fail the new one for looking like it.

## Round 4b (2026-12-08, 00:58): Tom "Just go until it's finished"

Three-try stop dropped for this card; Hold On staging taken as recommended (hand raised above the Game Boy). Buzzy still refused ("insufficient credit"). Two free tries, both FAIL from both critics: cb-S with the edge softened by code (`studio-tom-cb-S-stopped3.png`; only P7, the edge reads cut out, a dark block at the upper left corner and a notch on the right), ho-A5 with the raised-hand staging (the hand sits at his forehead like a salute; a seam band shows in the lifted arm). Both need one model repaint: cb-S its cartridge outline only, ho-A the raised arm with the palm a hand's width above the Game Boy's top edge.

## Round 5 (2026-12-08): fal, with Tom's go-ahead (00:13)

Buzzy kept answering "insufficient credit"; the Acedata Midjourney edit returned the input picture unchanged as a 2x2 grid twice, so it was dropped. Tom (00:13): "You can also use Fal.ain connector as well, whatever will get you better results". Every picture below went through 5a (bgnorm, `studio_fit.py pose`, `--from 1060` for standing, `talk` or a boxed paste for mouths and faces, piccheck, two fresh critics).

| Picture | Made how | Result |
|---|---|---|
| ho-A | magenta forearm stand-in with the real hand pasted, Nano Banana Pro paints the arm | PASS, PASS |
| cb-S | cartridge repaint, warm-tan recolour, a slight warm shift so piccheck stops reading flat grey plastic as a ghost | PASS, PASS |
| cc-B, cc-Ctalk, ho-S, ho-Aopen | face or mouth edits from the passed pictures | PASS, PASS |
| cc-B2 | thumbs moved; two red glow smudges replaced with cc-B pixels; then the other thumb moved onto SELECT/START so the loop changes | PASS, PASS on the third |
| ct-S | the controller hangs from its strap (thumbstick shows), then a mouth edit for an even smile | PASS, PASS on the second |
| ct-A | made from ct-S: raised beside his head to throw, other arm reaching left; face edit with ct-S as the face model | PASS, PASS on the second |
| sg-S | from the idle with sg-A as the book reference, carried at his side; cover repainted twice (a mirrored title and barcode, then a star with eyes), final cover a world map, no characters or words | PASS, PASS on the third |
| sg-B | sg-A with the head turned to the left edge and a pleased closed smile (the reveal stays in the reading pose; the game draws the glow) | PASS, PASS |
| sg-Bopen | sg-B with the mouth open | PASS, PASS |
| sg-A | from the idle: a real magazine-size guide, wristwatch hand holding it, finger on the page; six face and eye tries | stopped: the critics split every time (one passes, one fails the eyes as too heavy or too wide) |
| ho-B | Nano Banana Pro from ho-A (arm wraps under or around), magenta stand-ins (the model redraws the whole arm around the Game Boy), FLUX Fill in a mask (a good bent arm, but the critics read the elbow out to the side as wrapping round) | stopped after ten tries |

The Joy-Con prop alone on magenta was made once (`w/fal/joycon.png` in the scratch folder) and not filed: the page's existing Switch controller prop already matches.

**Next (card c-polish6-check2):** ho-B: try the forearm coming down from above in front of the Game Boy's screen side (FLUX Fill with the mask over the screen's left edge), or ask Tom to change the slam to a thumb jab by the wristwatch hand. sg-A: tell both critics the face rule they disagree on (E65 against E22) and run once more; then sg-Atalk from the passed sg-A (mouth box only). ho-Btalk from ho-B.

## Round 6 (polish6check2y, 2026-12-08 morning): no paid route open, one free critic round

Tom pasted the card's older prompt ("Use Buzzy ... Pay for nothing outside Buzzy"); the card's own `next` (four pictures left: ho-B, ho-Btalk, sg-A, sg-Atalk) was followed. Buzzy answered "insufficient credit" on the first picture (08:31). A fal upload was refused by the session's permission check, because the pasted prompt says to pay for nothing outside Buzzy; the 00:13 fal go-ahead is older than that prompt, so nothing was sent to fal. Nothing was paid.

| Picture | What was done (free) | Result |
|---|---|---|
| ho-B | ho-A with its raised arm erased by code (the pixels where ho-S is background, `studio-tom-ho-B-noarm.png`), then a rough tan arm drawn by code where the slam goes: the elbow raised beside his head left of the Game Boy's top corner, the forearm coming down in front of the Game Boy's left edge, the hand palm-flat over START and SELECT below the cross pad (`studio-tom-ho-B-armguide.png`). Meant for ONE Nano Banana Pro repaint of the rough arm only (prompt below), then a box paste of the arm region onto the guide so every other pixel stays ho-A's. | Not sent: no credit on Buzzy, fal not allowed by the prompt. |
| sg-A | The last fal face try of round 5 (request 01a254e8, image 2: eyes and brows edited toward the idle's resting height) downloaded free from the fal history, bgnorm, `studio_fit.py pose --from 1060` (0 px below the leg lock), piccheck PASS, two fresh critics told that the earlier tries failed only on the eyes and that the critics split. | Split again: critic 1 PASS (P2 7); critic 2 FAIL (P2 4, P8 5): reads a sideways glance and a lopsided half smile. Both say the eyes land on the right page, not on the fingertip on the left page. Not filed. Kept: `studio-tom-sg-A-split7.png`. A free code shift of both irises down and left doubled the catch-lights, so it went to no critic. |
| ho-Btalk, sg-Atalk | wait on their bases | not started |

The ho-B repaint prompt, revised once (E77), ready for the next session (first picture the arm guide, second ho-A as the arm reference): "Edit the first picture. Repaint only the rough flat tan arm shape into his real right arm, in the same warm painted style, skin, arm hair and ink outline as his other arm in the second picture. Keep the arm's shape and place: the upper arm rises from his shoulder to the elbow, which is raised beside his head, left of the handheld's top corner; the forearm comes down from the elbow in front of the left edge of the handheld; the hand presses palm flat on the front of the handheld just below the cross pad, over the small START and SELECT buttons, back of the hand toward the viewer, fingers together pointing down and to the right. Everything else stays exactly as it is in the first picture: his face, the grey handheld with its screen toward the viewer, the wristwatch hand holding the handheld's right side, his shirt, legs, feet, and the flat grey background with no shadow."

The sg-A fix both critics point to (one face edit of `studio-tom-sg-A-split7.png`, pasted back by `boxpaste.py`): "Edit only the eyes. Eyelids at a relaxed, normal opening resting on the top of each iris, no white above or below the irises. Both irises at the bottom of the eyes, aimed down and to the left at the fingertip on the left page. Mouth closed with both corners level. Brows, face, hair, beard, hands, the open book, clothes, painted style and flat grey background stay exactly the same." Then sg-Atalk (mouth only, `studio_fit.py talk`), and ho-Btalk from ho-B.

Waits on Tom card t-polish6-fix8: which paid route (fal now, or Buzzy after a top-up).

## Round 7 (polish6check2-r7, 2026-12-08 10:00): fal, stopped by the stop-loss

Tom (09:41) made fal the only paid route and asked to be told when a move passes $2; both moves were already over. Every request is in `claude/studio/fal-spend.json`.

| Picture | Tries (each 2 pictures, Nano Banana Pro) | Critics |
|---|---|---|
| ho-B | the Round 6 repaint of `studio-tom-ho-B-armguide.png` (best kept as `studio-tom-ho-B-r7-overtop.png`: arm over the top, hand flat on the lower front); ho-A with the critic's own fix (arm from below the Game Boy): the hand went under or behind it | FAIL, FAIL (P5 3): the arm over the top reads as wrapping; both ask for the arm from in front of his body, which the model draws as a wrap every time |
| sg-A | two eyes-only edits of `studio-tom-sg-A-split7.png` (down and left; straight down), best kept as `studio-tom-sg-A-r7-down.png` | FAIL, FAIL both times on the eyes, the two critics asking for opposite fixes (lids lowered or not; pupils left or centred) |

Spend after this round: Hold On $3.30, Strategy Guide $3.60. Stopped: two misses the same way after many earlier ones. Tom card t-polish6-fix9 asks how to finish: (recommended) the slam as a thumb press on START by the hand that holds the Game Boy while the other hand stays raised flat (one small edit of ho-A), and file split7, which one critic passed.

## Round 8 (2026-12-08 10:11 to 10:35): Tom's notes on cb-P and the Controller Toss surprise

| Picture | Tries | Result |
|---|---|---|
| cb-P | 1: from cb-R, cartridge upright below his chin, cheeks puffed, eyes closed | filed (PASS, PASS after E71 was reworded to Tom's 12-07 16:04 upright hold) |
| ct-B | 1 the staring face (Tom: scary); 2 eyes from ct-S (Tom 10:20: not even normal, let alone surprised); 3 eyes slightly wider (critics: irises shrank); 4 irises normal, eyes slightly wider (`studio-tom-ct-B-try4.png`) | try 4 split (PASS, FAIL on eye-opening shape); its mouth-shut twin `studio-tom-ct-Bclosed-try4.png` PASS, PASS. Shown to Tom on the page (Stuck pictures), waits on his look. Not filed: the filed ct-B and ct-Bclosed are still try 2. |

fal after this round: Controller Toss $1.95, Cartridge Blow $0.60.

## Round 9 (polish6check2, 2026-12-08 11:00 to 11:20): the slam as a thumb press, every picture made

Tom (t-polish6-fix9, 10:58): "Thumb press on START, other hand stays raised". His pasted prompt still named the Round 6 arm-guide repaint; his card answer is newer and replaced it. Every try is an edit of `art/raw/stage/studio-tom-ho-A.png` on fal Nano Banana Pro (1K, 9:16, 2 pictures, $0.30 each), then bgnorm, `studio_fit.py pose --from 1060`, and `boxpaste.py` of the hand box (195, 615, 400, 800) onto ho-A, so every other pixel is ho-A's.

| Try | Asked for | Result |
|---|---|---|
| 6 | the wristwatch hand's thumb across the front onto START | the index finger points at the cross pad; not sent to critics |
| 7 | hand at the bottom corner, thumb across (`hoB-t2a-box.png`) | FAIL, FAIL (P5 3 and 6, P8 3 and 6): fingers across the front read as a grip, no thumb on START |
| 8, 9 | fingers behind, only the thumb on the front (`hoB-t3a-box.png`); then also the hand lower | the thumb lands beside the cross pad, a thumb's width above START, both times; not sent to critics |
| 10 | the try 8 hand bent 12 degrees down at the wrist by code (`rothand.py`, guide `studio-tom-ho-B-thumbguide.png`), then one clean repaint of the guide with ho-A as the style reference (`hoB-t5b.png`, image 2) | PASS, PASS (all lines 7 or more; told the earlier try failed only on the press). Filed as `art/raw/stage/studio-tom-ho-B.png` |
| ho-Btalk | free: the mouth box (266, 492, 426, 611) of the passed `studio-tom-ho-Aopen.png` copied onto ho-B (ho-B is ho-A's pixels there, 0 pixels changed outside the box) | PASS, PASS. Filed |

Clip prompts fixed to the pictures (rev stays 1): ho-slam (the raised hand stays; the wristwatch hand's thumb presses START), ho-down (the thumb lifts, the raised hand drops, the Game Boy stays at his chest as in ho-S), sg-up (the guide opens in front of his waist, finger on the left page), sg-pivot (his eyes glance to the right edge, as in sg-B). Every one of the 22 clips has both pictures; t-polish6-clips moved to Up next. fal: Hold On $4.80 after this round ($1.50 here), Strategy Guide $3.60.

Lesson: when the model keeps a hand in the right shape but the wrong place, move it by code (a wrist bend about the watch) and have the model only clean the guide. It took one try after four misses.

## The clips checked (c-polishloop6, build polishloop6d, 2026-12-08)

t-polish6-clips made all 22 (run 48151659324, booked $2.86, 1.625 s each). Pulled with `studiogen.py --pull --batch batch-03 --out tools/shots/polish/batch-03/clips`, every frame extracted (39 a clip, 768x1344, 24 a second). The pictures map onto a clip frame scaled by 768/720 and cropped 10 rows top and bottom (found by search on ct-up frame 0: scale 1.07, offset 0,0); the anchor's foot row 1102 is clip row 1164. Measured per clip (section 6): first frame against the first picture and last against the last differ in 0.9 to 1.9 percent of pixels (compression); the foot row holds at 1163 to 1167 in every frame but the hops; the background corners sit at 124 to 125 in every clip (the generator's grey, even, no blotches; the one border flag is ct-slip frame 17, the controller leaving the top); the 20 joins between clips that share a picture differ in under 0.5 percent. Contact sheet pages and every frame for the critic: `tools/shots/polish/batch-03/clipcritic/` (brief, pages 1 to 6, `detail-<clip>.png`, `card-filled.json`).

My read of the frames (written before the critic's card) is the fourth column. A fresh general-purpose critic scored the 22 on the contact sheet against the sheets' words: 12 at 7 or 8, 10 under. The Konami hop (5, "two bounces at 4.4 times") is one take-off and one landing between still holds at both ends, so it is played from frames 4 to 31 only (28 frames, 3.2 times, the ends within 0.97 of the pictures in outline); a second fresh critic scored that recut 7 (`clipcritic2/`).

| Job | Clip | Measured | What I saw | Critic | Verdict |
|---|---|---|---|---|---|
| 38 | ct-up | feet 1164 to 1164, top 150, first 1.3%, last 1.3% | f0 = ct-S (Joy-Con hanging from the wristwatch hand). f9 to f10 the controller smears into a red blur across his belly, then across his forehead (peak f10). f11 to f16 the controller is tossed up above his head, strap trailing, while the empty wristwatch hand waves open; f16 to f17 he catches it beside his head. f19 on ct-A, held to the end. | 3: The prop leaves the hand and comes back: it is tossed up and caught (f11 to f16), with a red smear over the face at f9 to f10 | rev 2 on t-polish6-clipfix: Motion words: replace the 0.2 to 1.0 s sentence with 'his fingers keep their grip on the controller the whole time; he bends the wristwatch arm at the elbow and |
| 39 | ct-slip | feet 1164 to 1165, top 166, first 1.4%, last 1.2% | f0 = ct-A. f8 to f13 the arm comes forward and down with the controller (strap visible); f14 to f15 the arm swings back up past his head, face hidden behind the arm at f15; f16 to f17 the controller flies up off the top of the frame; f18 on the empty shocked follow-through, held. Gone from f18. | 4: The throw goes backward and underhand first (f6 to f14), the head turns away and blurs at f15, and the release happens with the arm across his face going up (f16), not at full forward reach at head height | rev 2 on t-polish6-clipfix: Motion words: 'the wristwatch arm swings straight forward from beside his head in one overhand arc toward the left edge, never down or behind him; his head and  |
| 40 | ct-down | feet 1163 to 1165, top 348, first 1.2%, last 1.5% | f0 = ct-Bclosed. The empty arm lowers f6 to f16, a blink at f12, idle from about f20. | 8: pass | passes; cut-out job 60 |
| 41 | cb-up | feet 1164 to 1165, top 347, first 1.5%, last 1.1% | f0 = cb-S. The upright cartridge rises in both hands to his chest, eyes closed f6 to f12 then open looking down, cb-R from about f18. Same cartridge all the way. | 8: pass | passes; cut-out job 61 |
| 42 | cb-blow | feet 1164 to 1165, top 346, first 1.1%, last 1.1% | f0 = cb-R. Head bends down from f12, cheeks puff and eyes close by f16, lips over the open end. From f18 to f27 a faint grey puff of smoke drifts out to the left of the cartridge, then fades. End cb-P. | 5: The video makes its own effect: a grey smoke or dust puff appears at f17 and drifts left until f29 | rev 2 on t-polish6-clipfix: Motion words: replace 'and his eyes close as he blows into it' with 'his eyes close and his cheeks puff out round; the air around him stays plain empty grey'. |
| 43 | cb-lower | feet 1164 to 1165, top 348, first 1.0%, last 1.0% | f0 = cb-P. Cheeks flatten, small smile, eyes stay closed, cartridge lowered to the upper chest, cb-D from about f19. | 7: pass | passes; cut-out job 62 |
| 44 | cb-down | feet 1164 to 1165, top 347, first 1.1%, last 1.4% | f0 = cb-D. Cartridge lowered to belt height, head lifts and eyes open by f15, cb-S from about f20. | 8: pass | passes; cut-out job 63 |
| 45 | sg-up | feet 1164 to 1165, top 347, first 1.5%, last 1.8% | f0 = sg-S. The shut guide comes up in front of his waist f9 to f13, opens f15 to f19, the other hand comes in and points at the left page from f22. Same book (world-map cover, tabs). Ends sg-A. | 8: pass | passes; cut-out job 64 |
| 46 | sg-pivot | feet 1164 to 1164, top 344, first 1.8%, last 1.7% | f0 = sg-A. Book and finger stay; a blink at f12, the head turns to the viewer with a closed smile and brows up from f15. Ends sg-B. | 4: No pivot and no reveal: the guide stays flat at the waist with its pages facing up, never turned toward the viewer or the monster (E62), so nothing reads as 'look, page 47' at a glance (E22) | its last picture has no turn: Tom decides on t-polish6-pivot |
| 47 | sg-stow | feet 1164 to 1165, top 347, first 1.9%, last 1.4% | f0 = sg-B. The book closes f9 to f13 and goes down to his side under the wristwatch hand by f20. Ends sg-S. | 8: pass | passes; held with sg-pivot (made from sg-B), t-polish6-pivot |
| 48 | cc-up | feet 1164 to 1165, top 348, first 1.2%, last 1.2% | f0 = cc-S. Controller rises a little, a blink f6 to f12, smile to the viewer. Ends cc-A. Small motion. | 7: pass | passes; cut-out job 65 |
| 49 | cc-drop | feet 1164 to 1164, top 348, first 1.3%, last 1.3% | f0 = cc-A. He hunches over the controller from f9, eyes down. Ends cc-B. | 7: pass | passes; cut-out job 66 |
| 50 | cc-mash | feet 1164 to 1165, top 369, first 1.3%, last 1.4% | f0 = cc-B. Head and hands nearly still; thumbs change on the buttons a little; no shoulder jiggle reads at strip size. Ends cc-B2. | 6: The mash barely shows: frame to frame change stays under about 5 percent of the figure, so at 951 x 648 played back and forth it reads as a held pose with a jitter, not a furious button mash (sheet beat 2) | rev 2 on t-polish6-clipfix: Motion words: replace the 0.2 to 1.0 s sentence with 'both thumbs hammer up and down hard on the controller's buttons four times, the controller jolting in his  |
| 51 | cc-pop | feet 1163 to 1167, top 294, first 1.4%, last 1.3% | f0 = cc-B. f2 to f6 a deep crouch (anticipation), f7 one smeared frame (the controller and arm blur), f8 controller held upright at his face, f9 blur around the head, f10 on the victory V. Held to the end. | 5: The controller vanishes in a smear at f7 and comes back upright at f8, with blurred arms at f9 (E30, E58) | rev 2 on t-polish6-clipfix: Motion words: replace 'he springs up tall' with 'without bending down first, he rises straight up tall, both hands keeping hold of the controller until it is be |
| 52 | cc-down | feet 1164 to 1165, top 347, first 1.3%, last 1.2% | f0 = cc-C. Arms come down f10 to f15, controller to the belt by f16, cord continuous. Ends cc-S. | 6: The controller smears into a blur at f13 to f14 while it flips from upright in one hand to flat in both; a quick visible pop of the prop (E30) | rev 2 on t-polish6-clipfix: Motion words: replace the 0.2 to 1.0 s sentence with 'both arms come down; the raised controller hand brings the controller down in front of his chest, the othe |
| 53 | ho-up | feet 1164 to 1165, top 348, first 1.2%, last 1.2% | f0 = ho-S. The free arm swings out wide to the left (f9), up high (f12), then comes down flat over the Game Boy's top (f18); the face turns worried from about f24. Ends ho-A. | 5: The free arm takes a wide out and up detour that reads as a friendly wave (f9 to f15, closed-eyes smile) before it settles over the handheld; the move goes out and comes back | rev 2 on t-polish6-clipfix: Motion words: replace 'the other hand rises and holds flat' with 'the other hand comes straight up in front of his chest, close to his body, and holds flat'. |
| 54 | ho-slam | feet 1164 to 1165, top 348, first 1.2%, last 1.2% | f0 = ho-A. The raised flat hand stays; the wristwatch hand slides down and its thumb comes onto START from about f14. Ends ho-B. Small motion. | 4: Nothing reads as 'PAUSED!': the raised hand stays put and the thumb press on START is too small to see at 951 x 648 (change under 2 percent of the figure across the clip) | rev 2 on t-polish6-clipfix: Last picture ho-B: the flat hand pressed down on the front of the handheld over the START button, palm flat, fingers spread; the wristwatch hand still gripping  |
| 55 | ho-down | feet 1164 to 1165, top 348, first 1.2%, last 1.2% | f0 = ho-B. Raised hand swings up and out (f15 to f21) and drops to his side by f24, face relaxes to a calm smile. Ends ho-S. | 7: pass | passes; cut-out job 67 |
| 56 | kc-hopon | feet 1069 to 1165, top 259, first 1.5%, last 1.0% | f0 = idle. Crouch f6 to f12, hop up f15 to f21 (top 89 px above standing, feet 96 px off the floor), lands on the near foot by f24 with arms out. Ends kc-A. | 8: pass | passes; cut-out job 68 |
| 57 | kc-hop | feet 1111 to 1153, top 256, first 0.9%, last 0.9% | f0 = kc-A. A small hop f12 to f24 (feet up to 42 px), lands with the knee bent. Ends kc-A2. | 5: Two bounces in one clip: a full hop (f8 to f21) and then a second crouch and rise (f22 to f29) | recut to frames 4 to 31 (free), second fresh critic 7: passes; cut-out job 71 |
| 58 | kc-win | feet 1153 to 1164, top 340, first 1.0%, last 1.2% | f0 = kc-A. Foot down and fists up into the V by f12, eyes close for one beat, big grin. Ends kc-B. | 8: pass | passes; cut-out job 69 |
| 59 | kc-down | feet 1163 to 1165, top 346, first 1.2%, last 1.4% | f0 = kc-B. Arms come down f9 to f15, idle by f18. | 8: pass | passes; cut-out job 70 |

Critic notes across the batch: a 5 to 8 frame blink on almost every head-down move (harmless at these speeds); the Hold On faces from ho-A and ho-B read worried rather than surprised (passed pictures, not changed here); the Game Boy about twice real size (Tom 12-07 15:44: fine as is).

My calls, one line each:
- The 8 motion misses keep both pictures (Clip pictures rule 1: each first and last picture shows the right start and end; the fault is the path between) and get one change to the motion words each, rev 2, on ONE card t-polish6-clipfix (about $0.96 planned, cap $1.50).
- Hold On's slam stays Tom's thumb press (t-polish6-fix9); the critic's flat-hand fix is not taken; the change makes the press big (thumb lifts high, jabs down, the Game Boy dips).
- sg-pivot (4) fails on its last picture, which keeps the book in the reading pose after seven failed turn tries; that is a change from Tom's sheet, so it is his decision on t-polish6-pivot. sg-stow (passes) starts on the same sg-B, so its cut-out waits with it.
- Cut-outs now only for clips whose pictures are settled: 12 Bria jobs 60 to 71 (whole clip, 1.625 s as made), ONE card t-polish6-matte (about $2.76 planned, cap $4.00). Konami Code has all four and is wired first after that tap; the hop is baked from frames 4 to 31.
- Rejected: recutting the blow before its smoke (frame 16 is 0.93 in outline against the next clip's first frame, under the 0.95 join rule) and dropping the smeared frames of the pop and the down (the prop would jump).

Paid in this session: nothing.

## The second clip check, the cut-outs and Konami Code wired (c-polishloop6, build polishloop6e, 2026-12-08)

Tom (15:13): "Ok I did all 3". t-polish6-matte made the 12 cut-outs (jobs 60 to 71, run 48184279183, booked $2.73), t-polish6-clipfix the 8 clips at rev 2 (same run, booked $1.04), and on t-polish6-pivot he chose "Keep the reveal in the reading pose; the glare and camera punch sell it".

**The 8 clips at rev 2.** Pulled (`--out tools/shots/polish/batch-03/clips2`), every frame extracted and measured as in the first check (all 1.625 s, 39 frames; first and last frames within 1.0 to 1.4 percent of their pictures; feet on rows 1163 to 1165). My read below was written before the critic's card; the critic was a fresh general-purpose agent with the earlier fault and the one change named under each clip (`tools/shots/polish/batch-03/clipcritic3/`).

| Job | Clip | Measured | What I saw | Critic | Verdict |
|---|---|---|---|---|---|
| 38 | ct-up | feet 1163 to 1164, first 1.2%, last 1.3% | f0 = ct-S. f11 to f13 the controller drops from the hand and smears red across his arm and face; f14 to f16 it is in the air above an empty raised fist; f17 caught beside his head. Ends ct-A. | 2: Same fault as before, worse: the controller leaves the hand and is caught again (free in the air f14 to f16), with red smears f11 to f12 and a smeared face under the arm at f13 | stop-loss (second toss and catch): dropped; the move's opening white flash cuts from idle to the ct-A hold and ct-slip's own wind-up carries the throw (free) |
| 39 | ct-slip | feet 1164 to 1165, first 1.4%, last 1.2% | f0 = ct-A. The reaching arm lowers f8 to f12; f15 to f16 the throwing arm comes forward over his head, the controller and strap across his face; f17 it flies off to the left; gone from f18. Ends ct-Bclosed. | 7 | passes; cut-out job 72 |
| 42 | cb-blow | feet 1163 to 1165, first 1.1%, last 1.0% | f0 = cb-R. Head dips and cheeks puff by f14; from f16 a pale grey puff leaves his lips at the cartridge's top edge and drifts left until about f28. Ends cb-P. | 4: The video still makes its own smoke: a grey puff appears at f15 and drifts left until about f29 (f17 to f24 clearest) | stop-loss (second miss, smoke): played from frames 0 to 15 only, before the puff, the join to cb-lower (0.94 in outline) under the game's dust burst (free); cut-out job 73 |
| 50 | cc-mash | feet 1164 to 1165, first 1.4%, last 1.4% | f0 = cc-B. The controller and forearms bob up and down about four times (f4 to f33), cable swaying; thumbs too small to read. Ends cc-B2. | 7 | passes; cut-out job 76 |
| 51 | cc-pop | feet 1163 to 1165, first 1.4%, last 1.3% | f0 = cc-B. A crouch f1 to f9, the controller turns edge on at f9, blurs out at f10 and is back high in one hand at f11 in the V. Ends cc-C. | 3: Same fault as rev 1: he crouches first (f1 to f9) although the words say not to, then the controller vanishes in a blur at f10 and pops back up at f11 (E30, E58) | stop-loss (second blur at the spring): rev 3 made in reverse, cc-C to cc-B, played backward; on t-polish6-cut2 |
| 52 | cc-down | feet 1164 to 1165, first 1.4%, last 1.2% | f0 = cc-C. Arms come down f9 to f12, the controller turns edge on at the shoulder (f12 to f14), the free hand meets it at f15, flat at the belt by f19. Ends cc-S. | 7 | passes; cut-out job 77 |
| 53 | ho-up | feet 1164 to 1165, first 1.2%, last 1.2% | f0 = ho-S. The free arm swings out wide to the left (f5 to f9), up beside his head like a wave (f10 to f15), then down flat over the handheld (f16 to f18). Ends ho-A. | 3: Same fault as rev 1: the free arm swings out wide and up into a wave (f6 to f15, eyes closed smile) before coming over the handheld, so the move goes out and comes back | stop-loss (second wave): rev 3 made in reverse, ho-A to ho-S, played backward; on t-polish6-cut2 |
| 54 | ho-slam | feet 1164 to 1165, first 1.2%, last 1.2% | f0 = ho-A. Almost still: the wristwatch hand shifts down the handheld in small steps (f5 to f9, f19 to f26); no thumb lift or jab. Ends ho-B. | 3: The press on START still does not read: the whole clip changes about 3 percent of the figure, the thumb never visibly lifts or jabs and the handheld does not dip (f19 to f26 is the only motion) | stop-loss (second too small): dropped; the ho-A hold cuts to the ho-B hold under the PAUSED sign's flash (free) |

Five clips missed the same way twice with motion words, so the stop-loss holds: no third word change. Three are fixed free by how the game plays them, two by a new method (made in reverse, played backward, the way cc-down and ho-down already pass) on ONE priced card, t-polish6-cut2 (2 clips about $0.24, 6 cut-outs about $1.38). The tries so far, for the three-fails rule (each has 2 fails; a third goes on the Gamer Geek Pictures page with all of them):

| Clip | Try 1 (rev 1) | Why it failed | Try 2 (rev 2) | Why it failed | Plan now |
|---|---|---|---|---|---|
| ct-up | ct-S to ct-A, "raises the controller up beside his head" | tossed and caught (critic 3) | "his fingers keep their grip ... carries it straight up" | tossed and caught again (2) | dropped: the opening flash cuts to the ct-A hold (free) |
| cb-blow | "eyes close as he blows into it" | video smoke (5) | "the air around him stays plain empty grey" | video smoke again (4) | frames 0 to 15 only, before the smoke (free) |
| cc-pop | "springs up tall, arms shoot up into a wide V" | crouch, controller blurred out (5) | "without bending down first, rises straight up" | crouch, blur again (3) | rev 3 in reverse, cc-C to cc-B, played backward |
| ho-up | "the other hand rises and holds flat above the handheld" | waved out wide (5) | "comes straight up in front of his chest, close to his body" | waved again (3) | rev 3 in reverse, ho-A to ho-S, played backward |
| ho-slam | "thumb presses down on START" | too small to see (4) | "thumb lifts high and jabs down hard" | too small again (3) | dropped: the ho-A hold cuts to ho-B under the PAUSED flash (free) |

Critic notes across the 8: the Hold On faces from ho-A and ho-B read sad and worried, not alarmed (E79; passed pictures, not changed); cc-mash's face is a soft smile.

**The 12 cut-outs.** Konami Code's four (jobs 68, 71, 69, 70) were checked by section 6: corners fully transparent in every frame, 0 to 9 enclosed hole pixels filled (studio_matte.py repair), the grey jeans solid (under 12 percent partial alpha at the edges, all at the outline), on light and dark at 1x and 3x with no fringe. The other eight wait for their moves' wiring.

**Konami Code wired** (section 13, spec `data/moves/move-konami-code.json` rev 4, test `tools/movebench/konami_test.py`): stand (idle 0.6 s), hop on (`tom_kc_hopon`, frames 4 to 31 at 3.89x, 0.30 s), ten hops (`tom_kc_hop`, frames 4 to 31 at 3.15x, 0.37 s each, every second one played backward), breath and wave hold (`tom_kc_balance`, the hop's own first picture held 0.40 and 0.95 s), victory (`tom_kc_victory`, frames 0 to 22 at 1.20x, 0.80 s), lives (`tom_kc_lives`, the victory clip's last picture held 1.80 s), down (`tom_kc_down`, 1.63x, 1.00 s), home (idle 0.20 s): 9.75 s after the 1.5 s banner. The mouth: `tom_kc_hop_talk`, the hop's own 28 pictures with the open grin of the victory clip's last frame pasted on the mouth, following the face (free, cv2 template match on the eyes and nose band); ten windows, one per word, the A! longest. Joins 0.96 to 0.99 in outline. The free stage fixes of animatic round 3: the floor controller 1.4 times bigger (h 0.84), the icon rows 24 px lower, B and A moved left so +30 LIVES clears them (and off the monster's face, found on the recording), a gold flash on the ten icons at 4.6 s, the closing flash at 9.70 s. Lights `select` (there is no sound `click`), the paint lights at h 0.2 (the schema's floor).

Engine (found while recording): a move made of parts waited at most 2.5 s for its clips and then played without them; Konami's seven clips took longer on the test machine, so it played plain and its banner was skipped. Now `B3C.waitAsm` (8 s) for a move made of parts, the banner's wait the same. A words step takes `dx`/`dy`. The schema allows 24 parts (was 6) and `windows` on a part's talk. record.py waits 90 s for the move to start.

**Critique round 1** (`tools/shots/polish/konami_code/r1`, both fights real time, banner shown): STOP by the stop-loss on L2 (6 then 5) and L8 (4 then 4), counted from animatic 3. Scores: L1 7, L2 5, L3 7, L4 6, L5 4, L6 7, L7 7, L8 4, L9 6, L10 6, L11 3, L12 5, L13 6, L14 6 (log `claude/studio/polish/konami_code.md`). What is going wrong and what changes next:

| Line | Going wrong | The change (a different method) | Cost |
|---|---|---|---|
| L8 placement | his landing foot is on the controller's rim or the grass; the hop spots are guessed step-out pixels and the pad a guessed offset; his reaching hand crosses Grace | measure the D-pad, B and A centres on the pad picture and set each hop's step-out and the pad's rest from them; the pad left so his arm clears Grace | free |
| L2, L9, L10, L14 the wave | drawn over the family, it hides his spring for 2 s and covers the monsters | the wave in the back layer (`under: true`, engine polishloop7c), from the controller's far edge toward the monsters only, 0.8 s of cover | free |
| L11 the wave's edges | a hard rectangle with grain | feather the stage picture's alpha into a wave shape by code | free |
| L5 faces | the hop video closes his eyes on most hop frames | a hop clip made again with eyes open on the controller, or Tom's word that it reads fine | about $0.35 (clip and cut-out), only if the free round still flags it |
| L11 controller style | a grey pencil sketch beside the painted scene | a repaint of the floor controller by the 5a process | about $0.05 to $0.15 |

Not done: the old Konami set piece (`tom_konami`, the fireball, star beam and meteor pictures) stays in the move file for now: `tools/movebench/lasting_test.py` tests the Workbench's set piece editor on it and it is the last move with a set piece; the purge goes with that test's change.

Paid in this session: nothing.

## Konami Code, critique rounds 2 to 4 (c-polishloop6, build polishloop6f, 2026-12-08)

All free. Every round recorded at 951 x 648 in both fights, scored by a fresh critic that had not seen the plan.

| Round | Lowest | What was changed | Why it still failed | Plan after it |
|---|---|---|---|---|
| 1 | 4 | first real round from the four cut-outs | his feet on the controller's rim or the grass (L8 4); the wave over the family | measure each button and land his foot on it; the wave behind the family |
| 2 | 5 | feet on each button (step-out `px` and new `py`), controller 0.60, wave behind the family, feathered | eyes shut in half the hop frames (L5 5), the mouth barely opens (L4 5), icons over the monster, victory 1.3 s late | a new method for the face (paste the clip's own open eyes, drop the jaw); icons to the top; spring at 5.2 s with fist pumps |
| 3 | 4 | open eyes and open mouth pasted (free), icons in a top row, spring 5.2 s, fist pumps, yellow wash removed | the wave read as a carpet under the monsters (L9 6); icons cropped by the camera punch; he slid home after the flash (L12 4) | wave mirrored and drawn over the monsters; icons gone before the punch; home under the flash |
| 4 | 5 | wave mirrored over the monsters, icons with the words and gone at 5.0 s, two slower pumps, arms down at 8.0 s, home under the flash | 6 of 14 pass. Under: face 6 and mouth 6 (the hop pictures have narrowed eyes), the controller's sketch look 6, the wave 1.1 not 1.6 of Tom 6, the B icon pops before his foot reaches B 6, the cheer held 6, the return 5 | STOP (round 4 is the last). What is left needs paid pictures (the hop pictures with bright open eyes, the controller painted) or Tom's eye on the reel |

Round 4 scores: L1 8, L2 7, L3 7, L4 6, L5 6, L6 6, L7 6, L8 6, L9 8, L10 8, L11 6, L12 5, L13 7, L14 6.

## Paid runs from the chat, and the two reverse clips (polishloop6g, 2026-12-09)

Tom 12-09 08:34: "I don't want to go to the board to tap anything anymore for this vibe"; in chat he chose "Yes, for all of Gamer Geek". The session dispatches studio-gen itself after a dry run.

Every try of the two clips that failed three times (the three-fails rule):

| Clip | Try | What was tried | Why it failed | Plan after it |
|---|---|---|---|---|
| cc-pop | rev 1 | spring from the hunch to the V, motion words | critic 5: the controller blurred out at the spring | name the hand holding it, one change to the words |
| cc-pop | rev 2 | the same with the controller held in the raised hand | critic 3: the controller blurred out again (same miss twice, stop-loss) | new method: make it in reverse (arms coming down) and play it backward |
| cc-pop | rev 3 | made in reverse from cc-C to cc-B | critic 5: the controller goes see-through for sources 15 to 13 and the spring is a jump | free: play only sources 12 to 0 (the arms finishing their rise into the V) and hide the jump from the hunch behind a game-drawn flash; no fourth paid try |
| ho-up | rev 1 | free hand comes up over the handheld, motion words | critic 5: the free arm swung out wide like a wave | one change to the words (straight up, close to the body) |
| ho-up | rev 2 | the same with "close to his chest" | critic 3: it still waved out wide (same miss twice, stop-loss) | new method: make it in reverse (a lowering arm) and play it backward |
| ho-up | rev 3 | made in reverse from ho-A to ho-S | critic 3: the arm still swings out wide (sources 12 to 6) | free: play only sources 6 to 0 (the hand settling flat over the top) after a cut under the PAUSED flash, as the slam does; no fourth paid try |

## The four moves wired, and their critique rounds (polishloop6h, 2026-12-09)

All free after the last two cut-outs (jobs 78 and 79, $0.46). Frame picks: tools/clip-bake/ct_frames.py, cb_frames.py, sg_frames.py, cc_frames.py; mouths: mouthpaste.py.

| Move | Round | Lowest | What changed | What still failed |
|---|---|---|---|---|
| Controller Toss | 1 | 3 | first real round | his arms land on Grace; no swing on screen; a generic pad flies |
| Controller Toss | 2 | 4 | steps out of the line; the whole swing; the painted Joy-Con | the Joy-Con starts at his belly; the arm held 2 s |
| Controller Toss | 3 | 5 | arm comes down at 2.2 s, finishing the line on a mouth-open settle | the Joy-Con still at his belly (the `hand` point was the old clip's) |
| Controller Toss | 4 | 4 | the Joy-Con leaves his real hand (`reach`); slide out; full burst | STOP. Wind-up picture reads as a throw; no embarrassed face; burst faint |
| Cartridge Blow | 1 | 4 | first real round | cloud from mid-air; number on PFFFFT; wisp on his face; magenta fringe |
| Cartridge Blow | 2 | 3 | PFFFFT and wisp moved, cloud small at the cartridge, feathered | blow too short to see; one frozen chest hold |
| Cartridge Blow | 3 | 4 | blow held to 1.3 s; line finished on a mouth-open settle | STOP. Eyes shut in a calm smile (pictures D); shirt changes in the settle (pictures R, P, D lack the controller tee) |
| Couch Co-Op | 1 | 5 | first real round | V held 3.4 s; party lights a flat tint; star under the combo banner |
| Couch Co-Op | 2 | 5 | arms down from 5.4 s; spotlight lights; star moved right | star cut at the right edge; the mash looks calm |
| Couch Co-Op | 3 | 6 | three quicker mash passes; star back in | STOP. Controller at his belt for the first line (picture A); the combo banner still meets the star |
| Strategy Guide | 1 | 3 | first real round | glare starts on the monster, not the page; one pose 3.7 s |
| Strategy Guide | 2 | 4 | glare starts on the page; stow from 3.3 s | STOP. No gesture on "this!"; the glare does not cross the gap |

What is left on all four is in their pictures (a paid repaint and the clip remade), or is Tom's to judge on the reel.
