---
name: autotax-network-engine
description: "Reduce duplicate AutoTax requests and storage IPC while preserving authoritative auth, quota and safe retries."
---
# autotax-network-engine

## Procedure
- Read actual A2/A5 relay, sidebar and gateway call graph, A4 authorization review and latest exact source. Build request inventory by endpoint, owner, MST, operation, trigger, generation, bytes, latency and side effect. Differentiate mock storage reads, runtime messages and actual network requests.
- Reuse existing single-flight/in-flight map with owner/session generation/MST/operation and arguments; share only semantically safe reads, dirty trailing refresh, no cached identity as permission. Preserve forced password, consent, share, quota, v118, GDT session, one connected account/linked logout, independent MST/Admin. Do not suppress true credential update even same timestamp or drop revocation, ACK or restart/reconnect. Fence late callbacks and clear scope on logout.
- AbortController only for cancellable reads/obsolete UI; shared-flight cancellation cannot invalidate other consumers, and aborting a mutation cannot prove it did not commit. Honor rate limits/Retry-After, bounded retries only for verified safe/idempotent operations, preserve current CQT paging/MTT captcha and quota batching. No blind retries/retargeting for unknown Tendoo/POST/claim outcomes. Avoid duplicate prefetch, use conditional static requests only where supported, no auth/private response caching.
- Compare same replay including burst, sequential, hidden/visible, two tabs, stale replies and delayed ACK; measure request/IPC count, bytes, p50/p95 and exact results. Targets credential redundant reads -70–90%, bootstrap duplicates >=50% fewer are proposed, not achieved. A2/A5 write within scopes, A4 reviews authorization/charging and A3 verifies. No production traffic or mutations for benchmarks.

## Scope and evidence guard
Read current AGENTS.md, CHECKPOINT.md, ACTIVE-TEAM, PE roadmap and latest A8 dispatch. This is an extension of autotax-performance-engine, not a new runtime module, writer, session or approval. Use only the applicable techniques after feature detection and measurement. Preserve all accepted evidence, A3 VETO, exact source locks, PDF/Excel/XML, protected routes and user data. FREE ONLY / NO GITHUB ACTIONS / LOCAL BUILD ONLY in authorized isolated workspace / TEST-NO-GO. No live DB/API mutations, merge/deploy, packaging/signing or paid tools. REPORT A8 and SESSION RECOVERY with exact source, patch/log SHA256 and actual blockers.
