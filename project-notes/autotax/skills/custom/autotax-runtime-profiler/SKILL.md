---
name: autotax-runtime-profiler
description: "Independently measure AutoTax responsiveness, CPU, memory, frame times, network and long-running stability with reproducible evidence."
---
# autotax-runtime-profiler

## Procedure
- A3 independent QA/VETO. Read actual candidate SHA/tree, approved fixture and existing evidence before any rerun. Compare same data, device, browser/Node version, viewport, refresh rate, build and cold/warm conditions. Use Chrome DevTools, Playwright, performance APIs and Lighthouse where authorized; no network/browser restriction bypass, no real account credentials.
- Capture time-to-first visual response and first authorized row, list completion, p50/p95 interaction and frame intervals, long tasks >50ms, CPU/idle CPU, peak/retained JS heap plus worker/WASM/process memory when available, DOM/listener/timer counts, actual network/IPC and cache bytes. INP field metric needs real field data; label synthetic lab interactions/INP proxy separately. FPS target is display-dependent. No mock/synthetic result represented as production metric.
- Scenario matrix: login/logout/settings, popup calendar, theme, scroll/filter/select, 100/1k/10k/50k invoices, export/XML, 100 settings open/close cycles and eight-hour soak if environment permits. Record sample count, warmups, repeats, throttling/device settings, raw traces and failures; do not claim long soak passed from accelerated test. Test old/new tabs, reconnect/cancel/owner switch, quotas and PDF/Excel regressions.
- Provisional goals: visible click response <=100ms; INP <=200ms when measured appropriately; reduce long tasks, near60FPS on60Hz, RAM25–35% less, low idle CPU and stable retention. Report actual deltas and tradeoffs, no fabricated percentages or weakened assertions. Provide exact commands/fixture hashes/log hashes, raw/adapted/mock/real and NOT_RUN, reproduction and regression disposition. A8 decides integration; no product writer or release authority.

## Scope and evidence guard
Read current AGENTS.md, CHECKPOINT.md, ACTIVE-TEAM, PE roadmap and latest A8 dispatch. This is an extension of autotax-performance-engine, not a new runtime module, writer, session or approval. Use only the applicable techniques after feature detection and measurement. Preserve all accepted evidence, A3 VETO, exact source locks, PDF/Excel/XML, protected routes and user data. FREE ONLY / NO GITHUB ACTIONS / LOCAL BUILD ONLY in authorized isolated workspace / TEST-NO-GO. No live DB/API mutations, merge/deploy, packaging/signing or paid tools. REPORT A8 and SESSION RECOVERY with exact source, patch/log SHA256 and actual blockers.
