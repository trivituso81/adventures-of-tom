# Grace Triple-Threat Encore Finale (tte) keyframes: prep record (2026-12-11, paused)

Card c-gracekftte1 (waits on t-ttealign). Source: Tom's zip `14d6bd09-tte.zip` (six Gemini files, names were not ours; matched by what they show in `tools/polish/tte_prep.py`) and the Stage Performer standing anchor `art/raw/keyframes/grace-stage-performer/gpf-idle.png`. Brief: `claude/studio/grace-keyframe-brief.md`, section Stage Performer, move tte (Capstone, 10.0 s). Spend $0.00.

## File map (zip name to our name)

| Zip file | Shows | Our name |
|---|---|---|
| `Gemini_Generated_Image_mjqyuomjqyuomjqy.jpeg` | standing, far arm out, bangle hand on chest, closed mouth | tte-A |
| `Gemini_Generated_Image_nn19m0nn19m0nn19.jpeg` | same pose, mouth open | tte-Aopen |
| `Gemini_Generated_Image_mjqyuomjqyuomjqy(1).jpeg` | deep lunge, arms flung wide | tte-B |
| `Gemini_Generated_Image_mjqyuomjqyuomjqy(2).jpeg` | stage curtsy, crossed feet | tte-C |
| `Gemini_Generated_Image_nn19m0nn19m0nn19(1).jpeg` | red velvet curtain, gold tie | tte-prop-curtain |
| `Gemini_Generated_Image_nn19m0nn19m0nn19(2).jpeg` | long-stemmed red rose | tte-prop-rose |

Reused prop: `srb-prop-spotlight.png` (Stage Performer Move 4), already in the folder.

## Measurements (figure mask: coloured pixels, opening 3x3; anchor feet row 1095, feet x-centre 369.5)

| Picture | Feet row | Feet x-centre | Shift needed | Verdict |
|---|---|---|---|---|
| anchor gpf-idle | 1095 | 369.5 | none | reference (top 344, height 752) |
| tte-A | 1086 | 362.5 | dy +9, dx +7 | over 6 px: stop |
| tte-B (wide lunge) | 1084 | not compared | dy +11 | over 6 px: stop |
| tte-C (crossed-foot curtsy) | 1090 | not compared | dy +5 | within 6 px |

The prep stopped at the first picture over the limit, as the brief says (pause and report, no redraw). No files were saved. tte-Aopen's mouth composite, the piccheck run, the contact sheet and the bridge quote are not done.

Note: the zip has no tte-Copen (the open-mouth twin of tte-C). The brief lists tte-C as closed-mouth only, so none is needed for this set.

## Decision on the board

t-ttealign asks Tom: apply the free shift as measured (recommended; pixel-exact, nothing redrawn), or ask Gemini to remake tte-A and tte-B.

## Next session, once Tom answers

1. Apply the shifts above to the six pictures (figure moved as one piece; background stays #808080).
2. Mouth-only composite of tte-Aopen onto tte-A; assert every pixel outside the mouth is identical.
3. `python3 -I tools/polish/piccheck.py --anchor art/raw/keyframes/grace-stage-performer/gpf-idle.png --feet 1095` on each figure.
4. Contact sheet `claude/studio/tte-keyframes-sheet.jpg`; write `claude/studio/tte-bridges.json`; post the exact fal.ai quote for one pass per bridge (minimax/h3-max/image-to-video, 768P, seed 1). No spend until Tom says Go.


## Post-shift result (12-11, after t-ttealign: Shift them as measured, approved)

| File | Shift | Top | Feet row | Height (px) | Feet x | piccheck |
|---|---|---|---|---|---|---|
| tte-A | +7 x, +9 y | 334 | 1095 | 762 | 369.5 | PASS |
| tte-Aopen | as tte-A, mouth only | 334 | 1095 | 762 | 369.5 | PASS |
| tte-B | +11 y | 334 | 1096 | 762 | 390.5 | PASS |
| tte-C | +5 y | 323 | 1095 | 773 | 324.5 | PASS |
| tte-prop-curtain | snapped only | 185 | n/a | n/a | n/a | ghost and bg PASS; feet check n/a for a prop |
| tte-prop-rose | snapped only | 180 | n/a | n/a | n/a | ghost and bg PASS; feet check n/a for a prop |

- Background: the grey outside each figure (plus a 4 px margin) is set to exact #808080, which cleared the speckle that failed the first piccheck run. Figure pixels are unchanged.
- Mouth composite: tte-Aopen's mouth is pasted onto tte-A; 2,524 mouth pixels changed; every pixel outside the mouth mask is identical to tte-A (asserted).
- Registration of tte-Aopen to tte-A: offset 0, 0.
- Open issue for Tom: tte-A and tte-C are 762 and 773 px tall against the 752 px anchor; not corrected (shifts only were approved).
- Contact sheet: claude/studio/tte-keyframes-sheet.jpg. Bridge specs and the fal quote: claude/studio/tte-bridges.json ($0.0736 x 4 = $0.2944, $0.00 spent).


## Fixed-factor rescale (12-11, Tom Option 3: no landmark detection)

| File | Factor | Anchor | Height after (px) | piccheck |
|---|---|---|---|---|
| tte-A | 752/762 = 0.9869 | scaled about feet centre (369.5, 1095) | 752 | PASS |
| tte-Aopen | same as tte-A | same | 752 | PASS |
| tte-B | 1.0 (unscaled) | feet row 1095 (mask bottom 1095) | 762 | PASS |
| tte-C | 742/773 = 0.9599 | scaled about feet centre (324.5, 1095) | 742 | PASS |

- Head measurement was not used. Tom's Option 3 sets fixed factors; scaling tte-C shrinks its whole figure, head included.
- piccheck reports tte-B's feet row as 1096 while the mask bottom is 1095; piccheck still passes it.
- Mouth-only: the composite was warped with tte-A using the same matrix; every pixel outside the mouth mask is identical (asserted; 917,835 pixels).
- Background: everything outside the figure plus a 4 px margin set to exact #808080 on all four figures.
