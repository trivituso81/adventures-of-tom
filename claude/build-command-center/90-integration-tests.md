# Build Command Center: integration checks (the spec's acceptance criteria, mapped to tests)

Run in P4 (c-bcc7). Each line names the check in `tools/buildlog_test.py` that proves it; P1 to P4 add the checks, P4 confirms each line has one.

| # | Spec acceptance criterion | Check |
|---|---|---|
| 1 | Live and device versions visible without navigation | B17 (header on every tab, B18 item 7) |
| 2 | Deployment status verified against authoritative data | B17, B8 (publishing from the pushed list) |
| 3 | Build changes appear automatically without game reload | B17 (new build marked, no reload) |
| 4 | Offline and reconnect states work | B17 (offline, back to live) |
| 5 | Active development visible on Overview | B18 |
| 6 | Test actions accessible in one tap from Overview | B18 item 4, B20 |
| 7 | Related Kanban cards accessible directly | B18, B19, B20, B22 (hrefs) |
| 8 | Counts reconcile with their defined scopes | B18 item 2, B19 item 2 |
| 9 | Search works across history | B21, existing search checks |
| 10 | Existing build records, release notes and test outcomes retained | B1 to B13 unchanged in substance; the data files are not changed by any package |
| 11 | Mobile and desktop layouts function | B22, B23 |
| 12 | Existing gameplay, save, approval and deployment workflows unaffected | Full `tools/smoke.py` passes; `python3 tools/board_check.py`; no file outside `engine/build-history.js`, `build-history.css`, `builds.html`, tests, docs, claude notes and the board is changed by any package |
