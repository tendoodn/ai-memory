# AutoTax Smooth Engine — v2.0 / ROUND10
Owner approval 02/12/2026: implement all six supplemental skills and route to current agents + single Codex. Existing PE-01..07 @431086bf3033ce193f6b86b58a51b2f33c6497bf, single Codex @b467b2931aec9b68d268b28c1e175e06fea11761 and original Skill Pack @5c141251d797bf318484bef625c3fa57bbb290a0 remain basis. No new round, no schedule or writer transfer. Implement skills now, actual product optimization remains scoped and benchmark-gated.
SE-01 Render: A5 actual UI; CW1 invoice prototype only. Reuse page10/20/30 and authorized buffered PA3/PA1 benchmark, DOM diff, rAF and compositor parity.
SE-02 Memory: A5 Web, A2 Add-on own resource lifetimes; byte-budget LRU, release transient objects, worker buffers, heap/soak checks, preserve persistent data.
SE-03 Scheduler: CW1 prototype and A5/A2 bounded production-path proposals, feature-detected yielding, adaptive queue, user input priority with auth/quota/ACK mandatory, no increased CQT concurrency.
SE-04 Network: A2/A5 existing single-flight and cancellation, A4 authority review; no duplicate checks but retain v118 and all permissions.
SE-05 Storage: A5 cache/IDB and Root/Lite public static scope, no data deletion or production migration.
SE-06 Runtime: A3 independent metrics and regressions; A8 reviews. Targets: near60 FPS on60Hz, visible input response <=100ms, INP<=200ms where validly measured, reduce >50ms long tasks, RAM25–35% lower, low idle CPU, 100 settings cycles without retained-growth regression, 8h soak without uncontrolled growth, 50k synthetic invoices responsive. All targets proposed, not PASS. Distinguish actual field INP/lab proxy, browser metrics/mock, CacheStorage bytes/RAM, accelerated/actual duration. Preserve approved effects, account/permissions, quota, original PDF/XML, Excel42/46/62, K, protected routes. 
Priority SE-01/02/03, SE-04/05 proceed in existing PE lanes; SE-06 across all, no waiting on CW1 for unrelated work. Existing raw failures and P0 VETO retained. Reuse current implementation, no second runtime engine. Review exact scope/path and baseline before edits, A3 QA and A8 acceptance. FREE ONLY, TEST/NO-GO, NO GITHUB ACTIONS / LOCAL BUILD ONLY. No actual product patch/build/benchmark from skill authoring.
## Smooth Engine v2.0 — task routing
Six supplemental skills, not six new product engines:
- A2: autotax-network-engine (Auth/relay), autotax-memory-guard and autotax-task-scheduler only for existing Add-on tasks.
- A3: autotax-runtime-profiler plus applicable render/memory/network/storage/scheduler skills for independent QA; no writer.
- A4: autotax-network-engine for RPC/authorization review; retain atomic scope, no DB mutation.
- A5: autotax-render-engine, autotax-memory-guard, autotax-task-scheduler, autotax-network-engine, autotax-storage-engine according to PE-01..05 and existing writer gates.
- A8: autotax-runtime-profiler and relevant specialist review, keep sole coordination.
- Codex Web CW1: autotax-render-engine, autotax-task-scheduler, autotax-runtime-profiler for Phase1 invoice replay, autotax-memory-guard for compute/worker and Rust Phase2; no Auth/PWA/SQL implementation. One session, no competing A5 prototype.
- A1/A7 WAIT; load relevant skills only for explicitly assigned read-only support. A6 recovery-only HOLD; no new task, no optimization until existing gate.
Select only relevant skills, read exact files at one immutable current pack snapshot; record commit/blob/read and use existing tools. Proposed targets and scenarios in SMOOTH-ENGINE-ROADMAP.md, not measured results.
