# CC1 session recovery: R3 LIVE FIX + P2 (06/12/2026, addendum 1)

## Code

- `G:\AutoTax\work\cc1-r3\r3-web`: local commit 865dccb4 = CW1 R3 + CC1.
- `r3-addon`: bc4fd05 = CW1 R3 exact, 14f655c = CC1 R3, 007da6a = R3b, **e706dab = R3c (tree f08e7049)**.
- Patches in `cc1-r3/patches`. Use **`CC1-R3-addon-on-cw1-r3.v3.patch`** + `CC1-R3-web-on-cw1-r3.patch`.

## TEST browser

- Chromium 159, profile `cc1-final/test-profile`, CDP 127.0.0.1:9333.
- `cc1-final/ext/addon` = R3+CC1 payload with R3b `panel.js` and R3c `tendoo-ai-agent.js`. The Owner reloaded the AutoTax card; running code verified with `Debugger.getScriptSource` (fc89af05).
- Backup of the R3+CC1 files: `ext/addon.r3cc1-backup`.
- Reloading the panel page does NOT reload content scripts. Only reloading the AutoTax card in chrome://extensions does (Owner action).
- Do not keep a Playwright `connect_over_cdp` client attached for long: it auto-attaches new tabs with waitForDebuggerOnStart and a stale client freezes Tendoo tabs. Use the plain-CDP Node scripts in `tests/cdp_*.mjs` for watchers.
- Git Bash: pass Tendoo paths with `MSYS_NO_PATHCONV=1`.

## Helpers

- No guard and no watcher running. Restart `cc1-final/tools/guard.py` (now survives page close) before any Tax run.
- The panel watcher (`cdp_panel_watch.mjs`) was stopped with a STOP file. Its private JSONL stays under `runs/live/private/tendoo-r3/panelwatch`.

## P2

- Inputs in `cc1-p2/r3p2/{a4,a5,a7,cw1}`, adapted tools in `cc1-p2/tools/r3p2`, logs in `cc1-p2/r3p2/logs`, `a4run/out`, `a6-history-r3`.
- The PG17 cluster was destroyed after the run. On Windows always set `PGCLIENTENCODING=UTF8`.

## Open

- OBS-NH30: Owner confirmed they clicked Nhập hàng by hand. Open for CW1: why the pricing total at send time differed (job intent DRAFT; manual link); suggest storing the send-time total in the job.
- A3/CW1: decide on a MOCK for the bare-404 case (Tendoo answers 200 + CANCELLED for a cancelled ticket).
- CW1: integrate patch v3. A3: re-gate.
