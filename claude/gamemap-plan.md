# Game Map: the big-picture view above the board (card c-gamemap1)

Tom, 2026-12-07 13:12: "the Kanban board, although very useful for moving work along, doesn't quite cover another need I have, which is for me to kind of see what are the bigger topics that I have going on ... a dashboard that tells me like what level of progress I have on each as compared to completion. And then the ability to see which specific tasks are kind of like waiting in kind of my backlog, which are the ones that I'm currently working on, because I'm losing track of meta items. Like right now, for example, I'm working on Tom's Gamer Geek and Star Baker in parallel, but now I've lost the thread that contains the Star Baker ... I don't even necessarily need the system to automatically move these cards ... It just, it can't be as granular as the types of tasks I currently have on the Kanban board."

## 1. The structure (decided in this chat; Claude's recommendation, Tom asked for advice)

Four levels. Only the third is a card Tom moves.

| Level | Name on screen | What it is | Example | Who sets it |
|---|---|---|---|---|
| 1 | Pillar | A whole part of the game. Fixed list of 7. | Battle | Fixed |
| 2 | Part | A piece of a pillar that has its own "done". | Battle > Animations | Fixed, Claude adds when scope grows |
| 3 | Thread | One piece of work Tom thinks of as a unit, a few days to a few weeks. This is the card on the Game Map. | Tom: Star Baker | Tom (status and stage); Claude seeds |
| 4 | Task | A card on the existing board. | c-polishloop7 | Sessions, as now |

Each board card gets one new field `thread` (a thread id). That is the only link. Board cards stay as granular as they are.

### Pillars and parts (seed)

| Pillar | Parts | Threads in each part (seed; the full scope, so the % is honest) |
|---|---|---|
| Story | Core (premise, themes, moral, arcs); Structure (Part 1 and Part 2 chapter map); Chapters | One thread per chapter 1 to 20 plus Nine Scoops; Core and Structure are one thread each |
| Battle | Rules (spec v12.1: timeline, Vibes and Ranks, Bonds and combos, statuses, balance); Screen design (art style, deck and radial menu, HUD, turn bar, victory and level-up card); Animations | Rules and Screen: one thread per sub-item named. Animations: one thread per person per Vibe (10 people x 3 Vibes) plus Standard poses and Victory stances per person |
| Cast | One part per character | Thread per character: hero, walk, feelings, talk, battle anchor, voice |
| World | Long Island areas; Los Angeles areas; Rooms; Monsters | Thread per area, per room group, per monster family |
| Sound | Voice; Music; Sound effects | Thread per chapter of voice, per music track group |
| Game Shell | Menus; Saves and title; Onboarding (Chester) | One thread each |
| Tools (no %) | Board, Dashboard, Battle Guide, Script Studio, Art Library, night shift | Shown in a strip at the bottom without a completion %: tools are how the game gets made, not the game |

### Progress: a five-step ladder per thread, set by Tom

Every thread has a stage 0 to 4. Each part names its own five steps so they read in its words; the % is the same: 0, 25, 50, 75, 100.

| Part type | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Story chapter (Script Studio stages) | Not started | Outlined (Story Break, Step Outline) | Scripted (Script Draft, Polish) | Built in the game | Played and final |
| Battle animations (one Vibe) | Not started | Sheets approved | Pictures and clips made | Wired, polish loop passed | On Tom's reel, final |
| Rules, screen, shell, world, cast, sound | Not started | Designed | Built | Polished | Final |

Part % = average of its threads. Pillar % = average of its parts. Planned threads count at 0, so the bar compares against the whole game, not only what is started. Stage is Tom's tap (he asked for manual); the page may show a hint ("all its board cards are Done") but never changes the stage itself.

### Thread status: a small kanban, with a limit

| Column | Meaning |
|---|---|
| Backlog | Not started, or parked |
| Active | Tom is working on it now. Limit 4: a fifth asks which one to pause. The limit is what stops threads getting lost. |
| Paused | Started, set aside on purpose |
| Done | Stage 4 |

Every thread card shows, worked out from its board cards (nothing to maintain):
- Next step: the newest open board card's `next`, first line, with its link.
- Waiting on: you / Claude / a service, and the card.
- Last touched: newest `changed` of its board cards.
- Quiet flag: Active and no board card changed for 48 hours, or one of its cards is Stuck twice. This is the flag that would have caught Star Baker (Active, its card c-polishloop7 stuck twice since 12-06, nothing waiting on Tom).

## 2. Build (card c-gamemap1)

- Data: `data/gamemap.json` (pillars, parts, threads with `status`, `stage`, `steps` labels per part). Tom's taps write it with the same save path as `board.html` (`ghBoard` pattern, blob fallback over 1 MiB).
- Page: `gamemap.html`, ADMIN > GAME MAP, linked from the top of `board.html` and as a pane choice in `dashboard.html`. Phone first (iPhone Duo portrait and sideways), works at 951 x 648.
  - Top: seven pillar bars with %; tap a pillar to open its parts and threads as a tree with bars.
  - Below: the thread kanban (Backlog, Active, Paused, Done), each card as above, tap opens the thread with its board cards grouped by column.
- Board link: field `thread` on board cards; `board_check.py` accepts it and refuses an unknown thread id. `handoff-rules.md` and `CLAUDE.md`: a session that adds a board card sets `thread` when one fits.
- Seed: every open board card gets a `thread` (Tools cards to Tools threads); every Done card of the last 7 days too. Every thread's starting stage is Claude's estimate from the repo (ledger in claude/animation-studio.md section 8, claude/build-plan.md, script and art state), listed in the build's CHANGES entry so Tom can correct any by a tap.
- Tests: a new `tools/gamemap_test.py` (rollup maths, quiet flag, limit 4, unknown thread refused, page renders at 951 x 648 and portrait with screenshots). Board tests still pass.
