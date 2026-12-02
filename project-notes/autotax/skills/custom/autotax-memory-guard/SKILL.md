---
name: autotax-memory-guard
description: "Identify and prevent memory leaks and retained resources in AutoTax Web, Lite, PWA and Add-on."
---
# autotax-memory-guard

## Procedure
- Establish baseline and retention graph: JS heap, worker/WASM linear memory, DOM/listeners, timers/observers, iframe lifetime, maps, buffers, canvas, object URLs; separate disk/CacheStorage from actual RAM. Use synthetic data, never collect customer tokens or invoice content in traces.
- Reuse the existing invoice-cache-v120.js LRU, pending maps and existing worker/loader. Measure retained bytes, not item count alone. Add byte+count budget to existing transient memory cache, protect active operations, evict safely and account for shared backing buffers and copies. Never evict persistent original XML or delete user data to improve metrics.
- Release transient references on close, Stop, logout/owner change and job completion with generation fencing; abort only cancellable operations, disconnect observers, remove owned listeners, terminate idle worker after pending work settles, revoke object URLs when no longer used, release canvas/iframe resources without losing drafts or live export. No blanket global cleanup, GC forcing in production, or cleanup that breaks ACK/commit semantics.
- Compare 20 and 100 open/close cycles, repeated searches/account switches, idle periods and an eight-hour soak where authorized/feasible. Measure peak and retained heap/RSS where available including workers; record heap snapshots after equivalent idle intervals and meaningful retained-object trends. Report actual before/after, device/runtime, PASS/FAIL/NOT_RUN, leak reproducer and rollback. A5/A2 implement in own scope, A3 independently verifies. No mock count as real heap.

## Scope and evidence guard
Read current AGENTS.md, CHECKPOINT.md, ACTIVE-TEAM, PE roadmap and latest A8 dispatch. This is an extension of autotax-performance-engine, not a new runtime module, writer, session or approval. Use only the applicable techniques after feature detection and measurement. Preserve all accepted evidence, A3 VETO, exact source locks, PDF/Excel/XML, protected routes and user data. FREE ONLY / NO GITHUB ACTIONS / LOCAL BUILD ONLY in authorized isolated workspace / TEST-NO-GO. No live DB/API mutations, merge/deploy, packaging/signing or paid tools. REPORT A8 and SESSION RECOVERY with exact source, patch/log SHA256 and actual blockers.
