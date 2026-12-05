# Package P0 (card c-bcc1, build bcc1): live and this-phone header, sync, honest states. BUILT 2026-12-04

Spec sections: Persistent header, Synchronization. Architecture: D1 to D5.

## What it does

| Part | Where |
|---|---|
| Header lines: `Live now: <id>`, `This phone: <id>` with a word status (Up to date, Update available, Unknown), the sentence of newer and publishing counts, a sync line, publish failure and GitHub notes | `buildStatusHtml`, `buildLive`, `buildDeviceState`, `buildSyncHtml` |
| Sync states checking, live, stale, offline and their words | `buildSyncState` (35 s stale limit `BUILD_STALE`) |
| Site poll every 10 s while open and in view; reads at once on foreground, `online`, back-forward restore; `offline` event marks offline | `buildPollSite`, `buildAutoTick`, listeners, `BUILD_POLL` |
| A poll that changed nothing redraws only the header | `buildRenderSync`, `BUILDLOG.stHtml`, `BUILDLOG.freshSig` |
| New or newly live builds are marked 4 s (`bl-new`), respecting reduced motion | `buildNoteChanges`, `buildIsNew`, CSS `blnew` |
| The reload button is named UPDATE GAME | `buildStatusHtml` |
| Checks B17 (32 assertions across portrait and landscape) | `tools/buildlog_test.py` |

## What differs from the spec

| Spec | Built | Why |
|---|---|---|
| 1 to 2 s propagation | 10 s for LIVE and the phone's status; 60 s (token) or 300 s for PUBLISHING, board, tests | Static hosting has no push channel (D3) |
| "Authoritative live build ID" | Newest row of the site's own list, with the time of the read | The file only exists on the site after a publish (D1) |

## Not verified

Nobody has looked at it on a real phone (Tom plays once at the end, card t-bccplay). GitHub reads were tested against stubs only.
