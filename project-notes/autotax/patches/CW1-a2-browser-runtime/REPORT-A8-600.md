# REPORT A8 — A2 Chromium 600-second follow-up

2026-12-03 ICT. Completes the optional long pair started in the primary evidence commit `b21ceb4a84ee8e352bc94106b936c38be5abb4be`. Same exact source, fixture, Xvfb display, sandboxed Chromium 156.0.8078.79 and Playwright CDP attachment configuration. The primary receipt contains runner provenance, source trees, artifact/patch SHA256 and the 14/14 mock-service regression results.

Status before `IN_PROGRESS`; final `MEASURED` with 2/2 valid trials. Hidden time 600.014 s and 600.013 s. Both trials recorded real top-level and iframe transitions and resumed polling. Hidden HTTP requests and mock auth/list/history calls stayed 0 → 0. Background timer wakes were 32 → 0. Browser runtime count across both evidence packages is 8/8 valid trials.

| Metric | Baseline → prototype |
| --- | --- |
| Browser main CPU (s) | 1.51 → 1.71 |
| Renderer CPU (s) | 0.35 → 0.35 |
| End JS heap (bytes) | 3,235,716 → 3,224,288 |
| End process RSS (MiB) | 603.94 → 604.21 |
| Sampled peak RSS (MiB) | 615.68 → 620.52 |
| Post-resume process RSS (MiB) | 612.39 → 611.35 |
| Driver-observed resume (ms) | 48.4 → 42.7 |
| JS listeners, start → end | 64 → 64 in both trials |
| DOM nodes, start → end | 81 → 65 in both trials |

Main browser CPU and sampled peak RSS were higher on the prototype in this pair. Each trial gained an on-device-model utility process, and the prototype also had an observed transient Unzipper process. Aggregate all-process CPU is unavailable for a stable-set comparison. The CPU results above are for stable main-browser and renderer sets. RSS peak is a five-second sampled maximum and summed RSS can count shared pages more than once. True retained memory and Chromium IPC volume remain unmeasured. One long AB pair is a lab observation with limited repeatability evidence.

The final runner was also tested with a deliberately nonexistent executable. It emitted raw JSON `ERROR` with 0 samples and returned exit 1. Playwright emitted a connection cleanup warning on this negative-control path. Raw Chromium stderr has only the temporary, private CDP endpoint redacted.

## Session recovery and direct A3/A2 handoff

The primary artifact includes the ordinary Xvfb setup, reproducible code and the three 65s pairs. The supplemental artifact includes both raw 600s trials, process snapshots, paired metrics, failure-path exit control and logs. Reproduce from the existing input archive SHA256 `18c2c3645f7ba996184edc6a850ce9ee1e7ee958d9db4799330e5c12914a4478`. Use prior `REPRODUCE.md`, `browser-qa-native.py` and the two tool patches. A3 independently reviews both artifacts. A2 can examine the utility-process variance and CPU/RSS tradeoffs. A8 decides integration. FREE ONLY / LOCAL BUILD ONLY / NO GITHUB ACTIONS / PDF HARD LOCK / TEST-NO-GO / A3 VETO.
