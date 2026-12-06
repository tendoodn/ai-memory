# CC1 session recovery: R3 LIVE FIX + P2 (06/12/2026)

## Code

R3 trees:
- `G:\AutoTax\work\cc1-r3\r3-web` (local commit 865dccb4 = CW1 R3 + CC1).
- `r3-addon` (local commits bc4fd05 = CW1 R3 exact, 14f655c = CC1 R3, 007da6a = CC1 R3b, tree 5ae0a8c3).

Patches are in `cc1-r3/patches`; use `CC1-R3-addon-on-cw1-r3.v2.patch` + `CC1-R3-web-on-cw1-r3.patch`.

## TEST browser

- Chromium 159, profile `cc1-final/test-profile`, CDP 127.0.0.1:9333.
- `cc1-final/ext/addon` holds the R3+CC1 payload, and the two R3b files (panel.js, tendoo-ai-agent.js) are already copied in.
- The backup of the R3+CC1 files is in `ext/addon.r3cc1-backup`.
- R3b runs live only after an add-on reload. That reload turns developer mode off and needs the Owner.

## Helpers

- guard4 and mon4 died at 17:49 (TargetClosedError when `pages[0]` closed). Restart guard before any Tax run.
- The Tendoo watcher runs until about 18:45, writing to `runs/live/private/tendoo-r3/watch/`.

## P2

- Inputs are extracted in `cc1-p2/r3p2/{a4,a5,a7,cw1}`.
- Adapted tools are in `cc1-p2/tools/r3p2`.
- Logs are in `cc1-p2/r3p2/logs`, `a4run/out` and `a6-history-r3`.
- The PG17 cluster was destroyed after the run.
- Psql gotcha on Windows: stdout to NUL counts as a tty, so client_encoding becomes WIN1252. Always set `PGCLIENTENCODING=UTF8`.

## Open

- Owner: delete a demo ticket in Tendoo to test the 404 contract.
- Owner: reload the add-on, then run R3b RAW (sidebar collapse on a ticket, no stale "gửi LƯU NHÁP" line).
- CW1: integrate patch v2.
- A3: re-gate.
