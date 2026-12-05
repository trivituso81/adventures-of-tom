# Studio by the API (studioapi1, 2026-12-04, card c-studioapi1)

The Animation Studio's fal run (claude/animation-studio.md) without the fal chat. Tom taps one button per step on a studio card of the board; the `studio-gen` Action makes that step's jobs with the repo's own fal key; a Claude session downloads the results and checks them (section 6 of the studio file) before Tom judges anything.

## Parts

| Part | File |
|---|---|
| The numbered jobs of every batch | `data/studio-requests.json` (written by the Claude session of a batch, after Tom approved the plan and the earlier step was checked) |
| The checks of that file and of a card's `studio` field (no dependencies; `tools/board_check.py` and the runner use them) | `tools/art-library/studiocheck.py` |
| The runner | `tools/art-library/studiogen.py` (queue code is `falq.py`, git helper is `artgen.Repo`, spend is `tools/costlog.py`) |
| The Action | `.github/workflows/studio-gen.yml` (repo secret `FAL_KEY`) |
| The board buttons | `board.html` (`studioHtml`, `studioTap`, `loadStudio`) |
| The results | branch `studiogen` (never merge it): `index.json` and `results/<batch>/<name>.<ext>` |
| Tests | `python3 tools/art-library/studiogen_test.py`, `python3 tools/board_studio_test.py` |

## A studio card

A Tom card (ask `setup`) with `studio: {batch, steps: ["pictures","clips","matte"], cap?, done_when_made?}`. A step's button shows only when the batch has jobs of that step. Price first, two taps; the second saves `studio.want` with the commit `board: studio <card id> <step>`, which starts the Action. The Action writes `studio.run` and `studio.jobs` on the card, and with `done_when_made` it closes the card when every job of its steps is made (which unblocks the Claude card that waits on it).

## The three steps (settings are fixed in `LOCKED` in `studiogen.py`)

| Step | Endpoint | Settings | Price booked |
|---|---|---|---|
| pictures | `google/nano-banana-2.1/edit` | 1K, 9:16, PNG, 1 image, seed (default 1), `image_urls` from repo links or earlier outputs | $0.04 a picture |
| clips | `minimax/h3-max/image-to-video` | 768P, prompt expansion disabled, first and last frame (two different pictures), `duration` (float seconds; may run about 0.7 s longer), seed 1. No audio or aspect setting exists: the clip follows the first picture | $0.08 a second |
| matte | `bria/video/background-removal` | background Transparent, WebM VP9 (alpha), no audio. A black or colored background, or no alpha channel, is a FAILED job (checked with ffmpeg: the four corners must be fully transparent and at least a fifth of the frame see-through) | $0.14 a second (fal's page; the pilot assumed $0.05) |

fal reports no charge, so the charge written is an estimate: the higher of the planned price and fal's own unit price (read free before the first send) times what was made.

## Rules the runner keeps

1. Nothing is sent until the preflight passes: the key (a free price call per endpoint), ffmpeg, ffprobe and the VP9 decoder, pillow, the two pushes (main and `studiogen`), and every repo source (it is in the repo AND its public raw link serves the same bytes as main).
2. Jobs run in number order, once each. A job made at its `rev` is never made again; a job fal accepted and then failed is held until a session raises its `rev` (so nothing is paid twice by accident); a job fal turned down before taking it is tried again on the next tap; a job whose source did not finish is skipped, and so is everything made from it.
3. A request fal accepted is saved as `pending` at once; the next tap finishes it with no second send and no second charge.
4. The card is marked running (want false) on main BEFORE the first send, so a second tap cannot pay twice. The cap is checked before each send.
5. The key is never printed. The runner's own commits start with `board: studio-gen` (no space), which cannot start the Action again.

## How a session uses it

1. After Tom approves a plan and a step is checked: write the batch's jobs (numbered, with `est` and `max` from `studiocheck.estimate`) into `data/studio-requests.json`, add the Tom card with its `studio` field, run `python3 tools/art-library/studiogen.py --check`.
2. Tom taps. The Action runs.
3. `python3 -I tools/art-library/studiogen.py --pull --out <folder>` fetches branch `studiogen` and lists every job with its link, seed and charge. Download the files, check them by section 6, post the contact sheet.
4. To make a held or failed job again after looking at it: raise its `rev` (one change), push, Tom taps again. A session never runs a paid job itself.
