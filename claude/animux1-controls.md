# animux1: every control of the Move Workbench and where it goes (2026-11-29)

Written before the build, checked after it against the page (a dump of every button, input and select of the open workbench, old layout against new: nothing lost, see "Check" at the end). Layout is section 2 of `claude/animux-plan.md`: one stage, one timeline, one section at a time, a rail of tabs. deskedit1 (2026-11-30): the wide dashboard layout of movebench16 is deleted; this layout is used at every size, the takes are a tab of their own (Takes) and the Video tab is named Setup (docs/BATTLE_GUIDE.md).

## Where things are now

| Area | Holds |
|---|---|
| Top bar | Back, move name and sub line, status chip, Undo, Reset, Save draft, Finished (and Not yet while it asks), the message line |
| Stage | the preview picture, the Preview the whole move start button, the Watch corner button |
| Transport (under the stage) | Play or Pause, step back, step forward, speeds, Loop, Mute, Whole move or Body only |
| Clock row | the clock, Then a monster answers, the frame slider (Body only) |
| Timeline | lanes Video, Stage, Effects, Sound, the HIT mark, the playhead, trim handles, filmstrip. A tap on a lane opens its tab |
| Rail | seven tabs: Video, Timing, Stage, Effects, Sound, Saves, Note. Badges show a count |

## Table

| Control (today's section) | Goes to |
|---|---|
| Back | Top bar |
| Status chip, message and confirm line | Top bar (chip), message strip under it |
| Undo, Reset, Save draft, Finished, Not yet (old bottom bar) | Top bar. The bottom bar is gone |
| Preview the whole move | Stage |
| Play and Pause, step, speeds 1x 1/2 1/4, Loop, Mute | Transport |
| Timeline (new, upright only, on the small player) | Brings the big stage and timeline back after a tab was tapped |
| Whole move and Body only (new switch) | Transport. Body only moves the body player into the stage |
| Body player Play, its speeds, its slider | Hidden duplicates; the transport and the clock row drive them |
| Then a monster answers | Clock row |
| Video: Make a video, Make another, takes with Use this one, Delete, start picture, Holds, Wears, Room for a reaching arm | Rail tab Video |
| Video: the prompt, What should change, Update the prompt | Rail tab Video, behind the Prompt and notes button |
| Timing: The hit lands, Freeze on the hit, Screen shake, Gap between hits, Run in and the other timing buttons | Rail tab Timing |
| Stage and objects: Add a step, each step with Change, the object form | Rail tab Stage |
| Set piece (old Lasts chip) | Rail tab Stage, sub tab Set piece |
| Effects: each effect with Change, Add an effect, effect parameters | Rail tab Effects |
| Lasting effects (old Lasts chip) | Rail tab Effects, sub tab Lasts |
| Answers (old chip) | Rail tab Effects, sub tab Answers |
| Sound: lines, hit sound, intro | Rail tab Sound |
| Earlier versions | Rail tab Saves |
| Send Claude a note | Rail tab Note |
| Details (Mani) | Rail tab Note, sub tab Details |
| Jump chips (old row of section chips) | The rail (same words, one open at a time) |

## Check (after the build)

A dump of every button, input, select and textarea of the open workbench, old page against new: nothing lost. The old Lasts and Answers chips became the sub tabs above and the old bottom bar buttons are the same buttons in the top bar. Added: Whole move, Body only, the Note tab, Prompt and notes and (upright only) Timeline.
