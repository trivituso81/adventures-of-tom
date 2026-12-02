# rosepace1: Rose's twelve moves, timing and screen layers (work order of 2026-12-02)

Card c-rosepace1. Tom (12-02 09:53) attached `rose_battle_lab_claude_spec.md` and approved full repo access. Cost $0 (no paid generation).

## What is measured now (the Battle Lab clock pill, portrait, 1x, build rosepace1a)

Real clocks, confirming press to the next turn, on the battle clock. They are NOT the spec's "baseline" numbers (the spec was written against an older build): several moves were already over or near target.

| Move | Tier | Target | Before this card | Note |
|---|---|---|---|---|
| Lollipop Whack | Basic | 4.0 | 4.80 | too long |
| Lamby Bop | Basic | 4.0 | 2.88 | |
| Sneaky Nose Boop | Basic | 4.0 | 3.18 | |
| Nerds Toss | Ability 1 | 5.0 | 5.50 | too long |
| Lamby Launch | Ability 1 | 5.0 | 3.50 | |
| Supersonic Raspberry | Ability 1 | 5.0 | 3.90 | |
| Chocolate Sharesies | Ability 2 | 7.0 | 7.45 | too long |
| Fort Lamby | Ability 2 | 7.0 | 6.03 | |
| Backup-Lamby Bait & Switch | Ability 2 | 3.0 + 7.0 | 3.15 (turn 1) | turn 2 not measured yet |
| Ice Cream Fling | Capstone | 1.0 + 10.0 | 1.5 in-move banner + 6.7 | |
| Lamby Group Hug | Capstone | 1.0 + 10.0 | 0.65 in-move ribbon + 5.4 | |
| Mega Whoopee-Cushion Trap | Capstone | 1.0 + 10.0 | 0.65 in-move ribbon + 6.2 | |

`python3 -I tools/rose_pace_test.py [move key ...]` (env `VP=portrait`, `OUT`, `FIGHT`) measures all twelve in a real fight and writes a frame strip per move.

## Where the spec and the repo disagree (read before building more)

- Painted poses in battle are banned (CLAUDE.md "No painted poses in battle"). The spec's new Rose poses (Nerds-box pose, sharing pose, fort-architect pose, smug-grin pose, cheering leap) are videos, not poses: each is a new paid Wan clip, so they are listed as blockers, not drawn.
- Rose's moves are parts timelines (docs/MOVE_FILES.md), not `approach_enemy` / `battle_idle` keys. Length is set by the parts, `approachSec`, `returnSec`, steps and the set piece `dur`.
- The spec's `$0` cap holds: everything below is move files and engine code.

## Pass 1 as built (rosepace1a)

- Banner on its own canvas `#b3-top` (z-index 5000) above the callout layer, letter pills and the Winding up banner (`b3TopLayer`, `b3gDrawCutins` in engine/b3-stage.js).
- Rose's three Capstones use the shared 1.0 s banner (`B3G_CAPBANNER`: `ROSE / <Move Name>`, bust `rose/proud`); their own in-move ribbons are removed and their timelines shifted earlier by the time those used (1.5 s, 0.65 s, 0.65 s).
- HUD safe box `coSafe` (engine/b3-book.js): every callout is moved clear of a Winding up banner (12 px under it) and the Turn Scroll (12 px left of it, else under it).
- Spotlight cone is six nested cones (soft edge) in `b3gDrawSpot`.
- Battle Lab only: `#b3-clock` pill beside the speed button, `1.0s + 10.0s` for a Capstone (`b3ClockShow`, engine/b3-ui.js).
