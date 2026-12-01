# movefile1: assembled moves (notes, 2026-11-30)

Source: Gemini's research on 2D JRPG battle animation production (attached by Tom), accepted with his four changes (see docs/MOVE_FILES.md, the first block). What was built and what was deliberately not.

| Gemini's idea | What this repo did |
|---|---|
| A move is a timeline of tracks | One section, `live.assembly`, of the existing spec file. No second format |
| Standard generic states (strike_light and so on) | Not used for named moves (Tom's rule 2). Generic states stay for idle, hit, guard, run |
| A studio page and an editor | Not built (Tom's rule 3). The Move Workbench lists the parts and plays the whole move; the file is written by hand |
| Joins between clips | Parts are one action, each starts and ends on the start picture; a gap or a dash, a flash or a cut-in sits between them |
| Objects in the video | Never (rule 4): the stage layer draws them from `fly`, `pop` and `cutin` steps |

Open for the next sessions: the clips and three stills are not made yet (a Tom card makes them); how a move with a monster-side answer (counter) joins parts is not designed; the other 200 moves keep their one clip until Tom asks for them to be assembled. Decide by evidence from these two before converting any other move.
