# animux: edit a clip yourself, and a clearer animation screen on the Duo held sideways

Card c-animux-plan (design only, 2026-11-29). Tom (19:53): "Design a feature in the animation area where I can do this all myself. Also refactor the current UI and UX for iPhone Duo landscape as right now it's cluttered and hard to use and navigate and the preview animation is hard to see". "This" is what he asked in the same chat at 15:28: trim a clip, change how long parts of it last, speed parts up.

Drawings (951 x 648, the Duo unfolded sideways): `claude/animux-mock/animux-1-workbench.png`, `animux-2-edit-clip.png`, `animux-3-watch.png`. The screen today: `now-951x648.png`. Source of the drawings: `mock.html` (frames of Tom's own 8 second clip; not game code).

## 1. What is wrong today (measured on main 919d878 at 951 x 648, move:lounge_pass_flex)

| Fact | Number |
|---|---|
| Preview of the whole move | 489 x 274 px, 22 percent of the screen |
| A second player (Body video) beside it | 384 x 285 px; two players compete, neither is big |
| Right pane | one scroll of 6,156 px, about 11 screens, 12 sections |
| Buttons on the page | 82 |
| Section chips at the top | 5 show, the rest are off the edge; they only scroll the same long pane |
| Space under the preview | about 150 px empty |
| Bottom bar | 60 px for four buttons and a status line that repeats the top chip |

## 2. The layout (build animux1)

One stage, one timeline, one section at a time.

| Piece | Size at 951 x 648 | What it holds |
|---|---|---|
| Top bar | 44 px | Back, move name and target length, one status (Saved, Not saved, Changed since you finished it), Undo, Save draft, Finished. The bottom bar is removed. |
| Stage | 623 x 350 (16:9, the game field's shape), 35 percent of the screen | ONE player. A switch `Whole move / Body only` replaces the second player. The corner button opens Watch. |
| Transport | 52 px | Play, step back and forward one picture, 1x half quarter, Loop, Sound, the switch. Buttons 44 px tall. |
| Timeline | the rest of the left column, about 190 px | Rows: Body video as a filmstrip, Effects, Sound, with the HIT line and the playhead. Dragging the playhead scrubs the stage. Tapping a marker opens its section with that item selected. |
| Section rail | 74 px | Video, Edit clip, Timing, Stage, Effects, Sound, Versions, Note. Icon and word, 60 px each, a count badge where the section has items. Lasting things and When it answers move inside Effects as two sub tabs (they are empty for most moves). |
| Section panel | 238 px | Only the chosen section. Each section is rewritten to fit one screen where it can; a longer one scrolls alone. Prompt text, What should change and the take history open as a sheet over the panel from `Prompt and notes`, not inline. |
| Watch | whole screen, stage 951 x 535 | Stage, transport, a thin filmstrip. Close returns to where he was. |

Rules for the build:
- Text 13 px or more, taps 44 px, nothing cut off, no sideways scroll, at the four Duo sizes of docs/BATTLE_GUIDE.md "Layouts" and at 867 x 669 (Firefox on the Duo, docs/CHANGES.md b3storyx).
- Folded sizes (466 x 657, 678 x 445): the stage on top at full width, the rail becomes a row of the same eight tabs under the transport, the panel under it. Same parts, same order.
- The wide layout of movebench16 (1589 px pane of the dashboard) keeps its three columns; it gains the single stage and the timeline.
- No section loses a control. Before the build, list every control of today's 12 sections and where it goes (a table in the build's notes); after, `tools/movebench/page_test.py` and the section tests pass unchanged in meaning.
- Nothing in the game changes: `battle-guide.html` and its tests only (the Battle Guide rule: no full game test).

## 3. Edit clip (build animux2)

Where: the rail's `Edit clip`, and `Edit this clip` on any take in Video (a generated take, or one he uploaded with Upload my own video). The stage switches to Body only and plays the edit as he makes it.

| He can | How |
|---|---|
| Trim the start and the end | Drag the two yellow handles on the filmstrip. What is cut off stays visible, dimmed. |
| Split into parts | Put the playhead where a part should end, `Split`. Parts can be named (Pull, Flash, Snooty pose). |
| Speed a part up or slow it | Tap the part, pick half, three quarters, 1x, one and a half, 2x, 3x. |
| Hold a pose | `Hold the last picture` of a part: none, quarter, half, 1 second. Shown as a striped block. |
| Remove a part from the middle | `Delete` on the part. |
| Set the hit | `Hit lands here` on the playhead. |
| Compare | `Before / after` plays the untouched take, then the edit. |
| Keep it | `Save as take N (free)`. The original take is never changed. The new take says "your edit of take 9". Then `Use take N` as today. |

It always shows: length before, length now, and the move's target length with how far over or under.

Honest limits, said on the screen where they apply: slower than three quarters repeats pictures and looks choppy; a hold freezes him completely; a deleted middle part jumps unless the poses match. The editor cannot change the acting.

How it is stored and cut (proposal for the build session to verify against `tools/clip-bake/bake_clip.py` and `tools/guidegen/use_take.py` before writing code):
- An edit is a small recipe on the take's row: `parts: [{from, to, speed, hold, name}]` in pictures of the source video, plus `hit`. No video is re-encoded in the browser.
- The preview plays the recipe from the pictures the take already has in the page, so every change shows at once.
- `Save as take N` adds a queue row (`route: edit`, `of: <take>`, the recipe, cost 0) through the same store as an upload. The worker turns the recipe into the ordered list of video pictures to keep (a faster part skips pictures, a slower part and a hold repeat them), runs the same free checks as an uploaded video, and keeps it on branch `guidegen`. `Use this one` cuts it as any take.
- The Pipeline Lock's "no playback multiplier" covers the art-factory files only; this is Tom's own edit of one take, asked for in his words above. The cut stamp says the take was edited by him and lists the parts.

Tests to write: recipe to picture list (unit, every control), the editor at the four Duo sizes, save against a stand-in GitHub writes one row and touches nothing else, an edited take passes through the worker's own-video checks, the original take's files are byte for byte unchanged.

## 4. Order and size

1. animux1, the layout (Sonnet 5.5, high: a large rework of one page with no written steps per section).
2. animux2, Edit clip, inside the new layout (Sonnet 5.5, high: a new tool).
Each ends with its page tests and pictures at every size in docs/CHANGES.md. Tom tries each on the Duo once (a look and feel card, `where: phone`).

## 5. Not in this design

Choosing the video model or the length of a generated take (Tom, 15:28: "Let's not go there yet"). Sound editing. Editing two takes into one.
