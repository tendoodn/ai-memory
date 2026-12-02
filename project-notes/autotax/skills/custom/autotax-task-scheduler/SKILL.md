---
name: autotax-task-scheduler
description: "Improve responsiveness by yielding, bounded queues and workload-aware scheduling without changing AutoTax authorization or transaction semantics."
---
# autotax-task-scheduler

## Procedure
- Inspect existing loops, worker lifecycle, timers and scheduling; improve current owners rather than introduce a global second scheduler. CW1 handles invoice replay/compute prototype only; A5 and A2 own actual paths.
- Distinguish user-visible interactions (click, scroll, popup, theme, immediate private UI lock on logout), mandatory authorization/ACK/revocation/transaction work, ordinary scan/XML/export, and optional prefetch/cleanup. Never defer safety-critical work, retries with uncertain side effects, or quota admission merely to improve frame timing.
- Break CPU-heavy pure computation into bounded slices; feature-detect scheduler.yield/postTask and provide supported yielding fallback (task boundary, not endless microtasks), use requestAnimationFrame only for visual writes. Consider worker for measured hotspots, transferable buffers only when ownership is safe. Bound queue bytes/items and concurrency with backpressure; avoid unbounded Promise.all, avoid starvation with aging/fairness, do not increase CQT concurrency or change MTT/captcha/rate-limit behavior.
- Hidden-tab suspension applies only to nonessential tasks; browser rAF/idle callbacks can pause, so never rely on them to complete auth, storage commits, quota or cancellation. Carry owner/session/MST/epoch, stop/cancel and stale callback fences; flush final state exactly once. Preserve existing export and claim semantics, no extra RPCs.
- Replay equal 100/1k/10k/50k synthetic invoices, interaction during scan, stop/logout/reconnect/hidden-tab transitions. Measure queue high-water mark, wait, throughput, p50/p95 response, long tasks, memory and exact final results. Select bounded safe policy, retain fallback, provide test/log/patch SHA and rollback.

## Scope and evidence guard
Read current AGENTS.md, CHECKPOINT.md, ACTIVE-TEAM, PE roadmap and latest A8 dispatch. This is an extension of autotax-performance-engine, not a new runtime module, writer, session or approval. Use only the applicable techniques after feature detection and measurement. Preserve all accepted evidence, A3 VETO, exact source locks, PDF/Excel/XML, protected routes and user data. FREE ONLY / NO GITHUB ACTIONS / LOCAL BUILD ONLY in authorized isolated workspace / TEST-NO-GO. No live DB/API mutations, merge/deploy, packaging/signing or paid tools. REPORT A8 and SESSION RECOVERY with exact source, patch/log SHA256 and actual blockers.
