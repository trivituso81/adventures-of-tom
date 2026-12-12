# Tom keyframe brief: Pick-Me-Up and Victory (3 pictures)

Dec 10, 2026 · for the two shared Tom animations that still borrow another video: Pick-Me-Up (card c-pickmeup1) and Victory (card c-victory-pilot).

Same rules as the Gamer Geek and Star Baker brief (claude/studio/keyframe-brief.md, "Rules for every keyframe"). Every picture is an edit of Tom's standing picture `art/raw/stage/studio-tom-idle-grey.png`, 720 x 1280 PNG, flat solid grey #808080 to every edge, no floor or shadow, same height, same centre, feet on the same row as the anchor (soles near y 1090), whole body in frame, facing the viewer's left. Keep his face, head size, hair, beard, navy tee with the small NES controller print, grey jeans, white sneakers and black wristwatch exactly. Near hand = the one closest to the viewer, on the picture's right, wearing the wristwatch. Far hand = the other. No motion lines, blur, sparkle, glow or any prop in either picture (the sparkle is a separate game picture).

Anchor: the one base anchor above for both. Tom has one battle look, so both videos serve every fight and every Vibe and are never remade per Vibe.

| File | Pose | Hands and prop | Face | Mouth | Used by |
| --- | --- | --- | --- | --- | --- |
| `pmu-A.png` | Standing as the anchor, head tilted down toward the fallen ally on the picture's left, weight unchanged | Near hand held out in front of him toward the left, palm up, fingers open, forearm roughly level; far hand relaxed at his side; nothing in either hand | Brows soft and slightly raised, eyes looking down and left, a gentle warm smile | Closed | Bridge PMU: last frame. Also the closed mouth picture during the spoken line |
| `pmu-Aopen.png` | Same as pmu-A | Same | Same | Open, a natural "You've got this!" oval. Only the mouth and jaw differ from pmu-A, every other pixel identical | Not a bridge picture: the game swaps it with pmu-A while the line plays (0.6 to 1.8 s) |
| `vic-A.png` | Standing tall, shoulders back, chin lifted a little | Arms folded across his chest: the far hand (no wristwatch) tucked under the elbow of the near arm, the near hand (wristwatch) resting on the far upper arm; nothing else | One brow slightly raised, eyes half closed looking toward the left edge, a calm satisfied smile | Closed | Bridge VIC: last frame |

| Bridge | First picture | Last picture | The one action | On screen |
| --- | --- | --- | --- | --- |
| PMU | the grey anchor (`studio-tom-idle-grey.png`) | `pmu-A.png` | He looks down with a gentle smile and lifts his near hand out, palm up, then holds it | 3.0 s as made, shown 0.0 to 3.0 s. The game then plays this same clip backward (free) to lower the hand, 3.0 to 3.9 s |
| VIC | the grey anchor | `vic-A.png` | He folds his arms and lifts his chin, then settles and holds | 2.0 s as made, shown 0.0 to 2.0 s, then the game holds the last picture. Played backward (free) as the lead-in to his level-up |

Prop picture (not for you to paint): the magic sparkle is Art Library entry `stage-tom-sparkle`, a stage object on flat #808080 that Tom generates with one press.

Delivery: put the three PNGs in `art/raw/keyframes/tom-shared/` on branch `main` under exactly these names, then say "Keyframes are up for Pick-Me-Up and Victory". Claude checks them against the anchor before anything is paid.
