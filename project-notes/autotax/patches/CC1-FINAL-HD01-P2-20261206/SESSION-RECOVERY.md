# CC1 session recovery — FINAL HD01 + P2 (2026-12-06)

## Workspace

Everything lives under `G:\AutoTax\work\cc1-final`.

- **Candidate reconstruction.** `ext/addon` is Add-on `bb49884d` and `ext/web` is Web `cfbc9f33`.
  - Rebuilt from ai-memory `fde00057` patches applied to cw1cand `34db38b8` / `e2906445`.
  - Use `git apply --index --binary` and `-c core.autocrlf=false archive`.
  - The original `panel.js` is saved as `runs/fix/panel.js.bb49884d.orig` (`cd07d04a…`). It was replaced by the FIX build `e7ff7a8e…` after the Tendoo tests.
- **Fix work tree.** `fix/addon` is a git repo: base is the exact payload, HEAD holds the uncommitted FIX-DATE-1. The patch is `runs/fix/CC1-FIX-DATE-1-panel.patch`.
- **TEST browser.**
  - Chromium 159 with `--user-data-dir=test-profile`, `--load-extension=ext/addon`, and CDP on 127.0.0.1:9333.
  - Developer mode was enabled in this TEST profile after `runtime.reload()`.
  - Do not delete the profile without the Owner.
- **Helpers.**
  - `tools/monitor.py` writes to `runs/live/mon2`. `tools/guard.py` v2 writes to `runs/live/guard3`; `ARMED` blocks gateway CAPTCHA and sco-query.
  - Create a `STOP` file in each directory to end them.
  - Both have no-op dialog listeners. Without those, Playwright auto-dismisses `confirm()`.
- **Private data** (never commit): `runs/live/private` holds output ZIPs, panel logs, Tendoo traces, screenshots and raster pages.

## Running things

- Drive a scan: `tools/drive_run.py <out> <label> <fmts>`, then `tools/collect_dl.py <out>/out <label>`. Downloads go to Playwright artifact directories.
- Tendoo: `tools/tendoo_scan.py`, then `tools/tendoo_act.py <out> <label> "<series / number>" "<button>" <secs>`.

## Open items

- BUG-TAXQR-1 (CW1).
- BUG-TENDOO-SUPPLIER-500: automatic retry and the stale progress text.
- OBS-TAXPDF-DRUM: decision for A8/Owner.
- `tendoo-ai-agent.js:969`: review against the discount-removal notice.
- Live tests not yet run: equal-total import, discount invoice, cancel from Tendoo plus 404, and the duplicate-supplier check.
- P2 A4/A5/A7: blocked on ZIP `0ab73acf`.
