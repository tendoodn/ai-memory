# REPORT A8 — CW1 / A2 hidden-poll browser QA

2026-12-03 ICT. Bounded Owner request A3 → CW1. Intake `3579cf0d984ff4fca4be2c08d927ed9fd2f928de`. Direct request read at AI Memory main `b56022d75cbdcecb461bac72504fa3679f78a0b7`. Prior A3 evidence `d325598f30d09fb33adddc918575d79eb727f010` and `3ebe979a3501fa98c72a997cdf4d916163184a7b`.

## Status

| Check | Before CW1 | After CW1 |
| --- | --- | --- |
| Drive archive integrity | A3 PASS | PASS, 15,736 bytes, exact SHA256, CRC and 6/6 manifest entries |
| Installed Chromium on ordinary loopback | A3 prior environment blocked | PASS, Chromium 156.0.8078.79 in this workspace |
| Original runner readiness | NOT_RUN in CW1 | FAIL, waits 8,000 ms for visible empty fixture element `#atChatSupportPane` |
| Browser tab actual visibility | NOT_RUN in CW1 | BLOCKED, first tab and fixture iframe stayed `visible`, zero `visibilitychange` events |
| 65 s × 3 paired browser trials | NOT_RUN | NOT_RUN, 0/6 samples |
| Optional matched 600 s browser trials | NOT_RUN | NOT_RUN, 0 samples |

The original runner returned JSON `ERROR` with `Locator.wait_for: Timeout 8000ms exceeded.` The isolated diagnostic copy checked the fixture element's attachment and used ordinary Playwright tab creation and foreground selection. The active second tab reported `visible`. The first tab and iframe reported `visible` before, immediately after and 8,000 ms after the switch. The copy returned JSON `ERROR` with `Frame.wait_for_function: Timeout 8000ms exceeded.` CW1 classifies the required browser transition as **BLOCKED**. The runner's process exit code is 0 on these error paths. The raw JSON records the exceptions and sample counts.

No browser timer-throttling data, hidden list/auth deltas, resume latency, CPU delta, JS heap, RSS, peak/retained memory or process churn measurements were collected. A3's previously reported mock QA is 12/12 for each variant, 600 s virtual wakes 60 → 0 and hidden auth/RPC 0 → 0. Those counts remain mock evidence. The browser fixture used the actual module with synthetic DOM/auth/RPC on loopback.

## Provenance and commands

Drive file `A3-A2-headless-probe-evidence.zip`, ID `1m_itUSljqFOPgxtwwAAzlVXtkUFlIxw2`, existing AutoTax Stagging folder. Archive SHA256 `18c2c3645f7ba996184edc6a850ce9ee1e7ee958d9db4799330e5c12914a4478`. See `input-SHA256SUMS` for R14 preimage, proposal, patch, original runner and the other bundle members. Original runner SHA256 `c3d30c700727e87b3a13b15eb2b928d40fd985634c6eeb318dd85ba7aaa78a1a`. Diagnostic runner SHA256 `87e6d3c7c89dcd0601b443e1be890296c096545296ddfbf939c058d066d78236`, reproducible with `visibility-probe.patch`.

Python 3.12.14, Playwright 1.62.0 and installed `/usr/bin/chromium` 156.0.8078.79. psutil 7.2.2 was installed. Working directory for the first command was the extracted `input` directory, for the second it was the QA parent directory.

```sh
python browser-qa-headless.py --browser /usr/bin/chromium --probe --output ../evidence/cw1-probe.json > ../evidence/cw1-probe.log 2>&1
python input/browser-qa-headless-cw1.py --browser /usr/bin/chromium --probe --output ../evidence/cw1-visibility-probe.json > evidence/cw1-visibility-probe.log 2>&1
```

## Session recovery

A3 can independently review the raw browser evidence and unchanged mock provenance. A2 needs an authorized Chromium environment where a normal tab switch naturally produces `visible → hidden → visible`. The first unfinished action there is to confirm that transition, then run three matched 65 s pairs with fixture attachment readiness corrected. Record per-snapshot process IDs if using aggregate process CPU/RSS. Proposal remains isolated from P0. FREE ONLY / LOCAL BUILD ONLY / PDF HARD LOCK / TEST-NO-GO / A3 VETO.
