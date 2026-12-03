# REPORT A8 — CW1 / A3–A2 Chromium runtime

2026-12-03 ICT. Bounded P1 support in the existing CW1 workspace. AI Memory main read at `b6c102f8542f81e5f97891f09cabfa5d2c6a295b` (tree `179961a3ea214eefd8850f0e761b0c700c83d5f5`). Owner request `b56022d75cbdcecb461bac72504fa3679f78a0b7`, CW1 headless `056e2b5cb7263dabc5d420f30f76c0c3804861e7`, independent A3 `470dc750034b0a663652165406cb0a0b31b448d9`, headful rollback/probe `a0a67f89f64d0a54d862aeac524fff36b245c21b`.

## Browser blocker resolved

Prior Playwright-managed launches recorded both tabs as visible. The installed Playwright 1.62.0 source sends `Emulation.setFocusEmulationEnabled({enabled:true})` on its default managed path. Standalone Chromium 156.0.8078.79 with privately authenticated Xvfb and CDP attachment using `no_defaults=True` emitted genuine hidden and visible events for the top-level page and its iframe. The fixture attached and made its initial list call. The browser launched with ordinary sandbox and throttling defaults, and all trial transitions used normal tab selection. Python 3.12.14, psutil 7.2.2. The first Xvfb attempt captured the transition but failed on a temporary-profile cleanup race, returned exit 1 and was corrected by graceful browser shutdown. The rerun returned `PROBE_PASS` with exit 0. The raw error and corrected probe are included.

## 65-second benchmark — MEASUREMENT COMPLETE

Three AB/BA/AB pairs, six valid trials, 390.076 seconds of measured hidden window. Top-level and iframe reported `visible → hidden → visible` with timestamped events in 6/6. There were 17 → 0 periodic callbacks and 0 → 0 hidden HTTP requests or mock session/list/history calls. All six resumed successfully. End-of-hidden JS heap used was about 3.22–3.23 MiB. Every trial recorded 64 → 64 JS listeners and 81 → 65 DOM nodes during the window.

| Pair | Browser main CPU (s) | Aggregate renderer CPU (s) | End JS heap (bytes) | End RSS (MiB) | Sampled peak RSS (MiB) | Wake count | Driver-observed resume (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.76 → 0.51 | 0.18 → 0.17 | 3,386,544 → 3,378,908 | 586.1 → 568.4 | 586.1 → 570.2 | 6 → 0 | 36.0 → 33.1 |
| 2 | 0.57 → 0.54 | 0.16 → 0.17 | 3,379,844 → 3,378,920 | 568.5 → 557.0 | 570.1 → 581.8 | 5 → 0 | 25.1 → 37.1 |
| 3 | 0.67 → 0.72 | 0.21 → 0.18 | 3,386,544 → 3,378,908 | 589.3 → 584.7 | 589.3 → 584.7 | 6 → 0 | 38.7 → 31.6 |

Whole browser-process-set CPU could be compared only in pair 1 (1.15 → 0.80 CPU seconds). A Chromium Unzipper utility process entered, left or appeared transiently in three of six trials. Main browser and renderer sets stayed consistent in all six; their CPU results remain available. Pair 2 had higher renderer CPU, higher sampled peak RSS and slower driver-observed resume on the prototype. Pair 3 had higher main-browser CPU. Results quantify this fixture only; they do not establish an overall browser CPU or RAM reduction. RSS sums can double-count shared pages. Peak RSS was sampled every five seconds. Post-resume snapshots are recorded separately; GC-confirmed retained memory and Chromium IPC volume were not measured. Mock list invocation followed the iframe visible event by 0.1–0.3 ms; driver timing includes tab switch and observation latency.

## Regression — Chromium execution with mock service responses

Seven controls passed on each variant (14/14). Coverage: sign-in/sign-out, account switch, simulated role revocation, forced hidden refresh via parent message, delayed old-account response, five rapid normal tab switches, and no duplicate periodic timer. Account, role and RPC assertions are MOCK. Actual visibility transitions, timer behavior, DOM updates and loopback HTTP observation are Chromium runtime. No live business RPC. A3's earlier VM suite was not rerun.

Before: 65s runtime BLOCKED, 0/6 valid; browser-service fixture regression NOT_RUN. After: 6/6 measurement trials valid; 14/14 browser regression controls PASS, 0 FAIL. Optional 600s AB running when this receipt was recorded. Integration remains gated by A3 and A8.

## Source and recovery

Input archive SHA256 `18c2c3645f7ba996184edc6a850ce9ee1e7ee958d9db4799330e5c12914a4478`. The six exact input hashes are included in `input-SHA256SUMS`. Before source SHA256 `dc5a026466a11ba27334394f3e756c39537030ec077040420f1bf2f722992aa4`; after `003fc6fd723a630b7f1d2a96c91e352e209c4bfbc7814599da94c63574cc83e5`; proposal patch `47e6507ac46e2813ab3bd59a79c80456368647e044ab72492299d06a2ea44919`. Exact baseline R14 tree `4c9312f98babbaf1bab3236148a6af21dfcc5e5e`; isolated proposal tree `890d744c498bc3b882944a8bd01a9c31e711bd58`. R15 baseline and rollback provenance are in the prior follow-up commit. See `REPRODUCE.md`, paired metrics, execution logs and the archive manifest for exact outputs and test-only scripts. A3 independently reviews, A2 can reproduce with the recorded runner and investigate CPU/RSS variance, A8 retains integration authority. FREE ONLY / LOCAL BUILD ONLY / PDF HARD LOCK / NO GITHUB ACTIONS / TEST-NO-GO / A3 VETO.
