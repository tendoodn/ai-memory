# REPORT A8 — CW1 / A2 Chromium follow-up

2026-12-03 ICT. AI Memory main `0a98e1e4e62e0ad1984034cc36f91ae743c8321e`, tree `f8be305556d13b881da75612fda5e198ed7ce3c6`. Prior CW1 blocker `056e2b5cb7263dabc5d420f30f76c0c3804861e7` and A3 independent review `470dc750034b0a663652165406cb0a0b31b448d9`.

## Browser status

Chromium 156.0.8078.79, Python 3.12.14, Playwright 1.62.0, normal loopback. An isolated authenticated Xorg dummy display using installed packages provided a real Chromium GUI process. Variant code and throttling options were unchanged from the existing probe. No synthetic visibility, event injection or browser policy change.

| GUI probe | Completed (UTC) | First tab and iframe at start | First tab and iframe after switch and wait | Visibility events |
| --- | --- | --- | --- | --- |
| Playwright creates control page | 2026-12-03T05:35:27Z | visible | visible | 0 |
| Chromium opens control tab by clicking a fixture link | 2026-12-03T05:36:06Z | visible | visible | 0 |

Completion timestamps come from result file mtimes; visibility transition timestamps were unavailable because no transition occurred. The second probe confirmed both pages had the same Chromium window ID, and the control tab was visible. Both probes emitted `Frame.wait_for_function: Timeout 8000ms exceeded.` Raw JSON status `ERROR`; browser visibility prerequisite classified as **BLOCKED**. Both runner processes exit 0 on JSON error. No conclusion about product behavior or other Chromium environments.

| Ordered pair | Baseline valid hidden seconds | Prototype valid hidden seconds | Status |
| --- | --- | --- | --- |
| 1 AB | — | — | NOT_RUN |
| 2 BA | — | — | NOT_RUN |
| 3 AB | — | — | NOT_RUN |

0/6 qualified trials and 0/390 qualified seconds. Actual browser metrics for timer, requests/IPC, CPU, heap/RSS, recovery latency and sample-to-sample variation are NOT_RUN. Prior A3 VM results remain MOCK, 12/12 per variant and virtual 600 s timer wakes 60 → 0, hidden auth/list RPC 0 → 0. No rerun of that suite.

## P1 isolated source verification and rollback

Archive SHA256 `18c2c3645f7ba996184edc6a850ce9ee1e7ee958d9db4799330e5c12914a4478`, 6/6 fixture manifest entries rechecked. `input-SHA256SUMS` records before/after source and proposal patch SHA256. Only `docs/web/chat-friends-v1.js` differs in isolated proposal trees. Candidate checkouts and primary indexes stayed clean. Applied once into each temporary Git index, matched proposal bytes, reversed once, and compared the entire restored tree SHA and preimage bytes.

| Candidate commit | Baseline and restored tree | Isolated prototype tree | Rollback |
| --- | --- | --- | --- |
| R14 `80bdf9bc3b15e7ccc5509ac2f496c4a88cd391cc` | `4c9312f98babbaf1bab3236148a6af21dfcc5e5e` | `890d744c498bc3b882944a8bd01a9c31e711bd58` | PASS |
| R15 `bbca8db9eb5f1c15fb25c88024da064d0fd41586` | `05309182363f2991c592fadc8bc8e54f62aee7c6` | `2c7b069e47759d404cedbdc1bf2350b94469cc13` | PASS |

`python verify-rollback.py <extracted-fixture-dir> <R14-Git-checkout> <R15-Git-checkout>`. Raw `rollback.log`.

## Before and after against the 12 acceptance criteria

| Criterion | Before this follow-up | After |
| --- | --- | --- |
| Visibility | BLOCKED (headless) | BLOCKED (headful) |
| Hidden timer | NOT_RUN (browser) | NOT_RUN (browser) |
| Redundant requests | NOT_RUN (browser) | NOT_RUN (browser) |
| Poll recovery | NOT_RUN (browser) | NOT_RUN (browser) |
| Duplicate timers | NOT_RUN (browser) | NOT_RUN (browser) |
| Fresh data | NOT_RUN (browser) | NOT_RUN (browser) |
| Logout | NOT_RUN (browser) | NOT_RUN (browser) |
| Account switching | NOT_RUN (browser) | NOT_RUN (browser) |
| Permission revocation | NOT_RUN (browser) | NOT_RUN (browser) |
| Manual refresh | NOT_RUN (browser) | NOT_RUN (browser) |
| CPU/RAM regression | NOT_RUN (browser) | NOT_RUN (browser) |
| Exact rollback | NOT_RUN on both trees by CW1 | PASS (Git) |

Totals this follow-up: PASS 1, FAIL 0, NOT_RUN 10, BLOCKED 1. Overall 1/12 criteria met (8.3%), browser pass rate N/A with no qualified trials. The two diagnostic timeouts describe the blocked browser prerequisite; they do not count as product failures.

## Reproduction and session recovery

Original fixture and runner are from authorized Drive ZIP `1m_itUSljqFOPgxtwwAAzlVXtkUFlIxw2`. Extract in isolation. Reconstruct `browser-qa-headless-cw1.py` with the previous evidence `visibility-probe.patch`. Review and apply the two diagnostic patch files in order against copies to reconstruct GUI probes. The first changes launch mode to headful, the second adds a fixture link and reports both Chromium window IDs. Resulting file SHA256 values:

- `browser-qa-headful-probe.py` `128e9a16ba69c0e9c1847121be6eb76ac0026bb12fe82b2013ad4531ae495ff2`
- `browser-qa-gui-tab-probe.py` `255281ff41c005a391bceeaf809c70638c62eeb8a075e9ba7e40fb2a713e942f`

Xorg used the included config, `-noreset -nolisten tcp`, and a private Xauthority file. Use an authorized display and keep existing browser policy. From the extracted fixture directory, using that display:
```sh
python browser-qa-headful-probe.py --browser /usr/bin/chromium --probe --output cw1-gui-probe.json
python browser-qa-gui-tab-probe.py --browser /usr/bin/chromium --probe --output cw1-gui-tab-probe.json
```

A2 first needs an authorized display and normal foreground changes that emit actual top-level and iframe visibility events. After a successful probe, use the same in-window tab switch for the full runner, timestamp actual transitions, and retain per-PID CPU/RSS endpoints, IPC evidence and separate mock request/authority results. Run AB/BA/AB for at least 65 seconds hidden each. A3 reviews independently and A8 decides integration. No P0/V130 integration. FREE ONLY / LOCAL BUILD ONLY / TEST-NO-GO / A3 VETO / NO PRODUCTION MUTATION.
