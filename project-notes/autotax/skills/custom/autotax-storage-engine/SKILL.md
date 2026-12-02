---
name: autotax-storage-engine
description: "Optimize AutoTax local IndexedDB, CacheStorage and static PWA assets without altering user data retention or offline guarantees."
---
# autotax-storage-engine

## Procedure
- Inspect current invoice-cache, durable XML stores, key scopes, schema/version, transactions, service-worker registration and Root/Lite public-static inventory. Separate memory cache, persistent invoice data, and service-worker static assets; disk bytes do not equal RAM. Do not access real customer data for experiments.
- Preserve account+MST scoping, original XML byte integrity, authorized retention rules, complete-vs-partial search snapshots, index/transaction correctness, existing offline and cross-version behavior. Use targeted index/cursor and bounded chunks, avoid getAll/unbounded copies, batch writes only if transaction/abort/commit semantics remain exact. No new migration, compaction, retention reduction or persistent deletion without scope review.
- For public static assets use essential shell and lazy heavy assets, exact version/URL allowlist, bounded runtime entries and bytes; coordinate Root/Lite shared assets only after scope/version/cache key proof. Never newly cache private API/auth/XML/PDF, never blanket caches.delete, IndexedDB/OPFS/localStorage reset, or remove active-version assets. Obsolete app-owned public-static cleanup only with verified version/rollback and existing scope approval; no production SW rollout.
- Test cold/warm, offline/online, update/rollback, old+new tabs, partial failure, quota exceeded, owner switch and logout; compare actual CacheStorage bytes/entries and IDB latency when supported, preserve originals by SHA and complete list semantics. Target PWA static reduction30–50% only where feasible; use existing asset inventory as payload estimate, not real storage. A5 owner/A3 QA; A2 Add-on scope only, no separate storage engine implementation.

## Scope and evidence guard
Read current AGENTS.md, CHECKPOINT.md, ACTIVE-TEAM, PE roadmap and latest A8 dispatch. This is an extension of autotax-performance-engine, not a new runtime module, writer, session or approval. Use only the applicable techniques after feature detection and measurement. Preserve all accepted evidence, A3 VETO, exact source locks, PDF/Excel/XML, protected routes and user data. FREE ONLY / NO GITHUB ACTIONS / LOCAL BUILD ONLY in authorized isolated workspace / TEST-NO-GO. No live DB/API mutations, merge/deploy, packaging/signing or paid tools. REPORT A8 and SESSION RECOVERY with exact source, patch/log SHA256 and actual blockers.
