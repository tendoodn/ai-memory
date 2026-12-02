---
name: autotax-atomic-engine
description: "Review AutoTax auth/session concurrency, quota, MST atomic updates, CAS, SQL locking and Tendoo idempotency safely."
---
# autotax-atomic-engine

A4 owns SQL; A2 Add-on/background, A5 Web, A6 recovery-only until A8 releases gate. Read E01–09, all-writer graph, legacy v115/v128/v129/register/trial/admin, exact ACL/RLS/trigger/lock/preimage/rollback and latest A4 evidence. Apply supabase-postgres-best-practices for SQL review; no live DB writes. Preserve server auth/forced-password/rights, Free/Trial/Paid, shared read-only, quota, one connected account and linked logout, independent selected MST/Admin. Do not remove v118 authorization or infer stale full-list intent. Use owner+epoch+operation/MST single-flight only for safe reads, invalidate stale callbacks, preserve ACK and real credential updates; deterministic concurrent tests for lost updates, revoke/grant, cap, deadlock, replay and cancellation. For Tendoo, verified final total only, no VAT gate, no uncertain resend, atomic reservation and actual ACK, recovery contract before combined implementation. PostgreSQL execution only under existing isolated synthetic gate; otherwise NOT_RUN. Return proposed patch, SQL preimage/reverse, test logs and SHA; A3 review and A8 decision.

## Mandatory project constraints
Read the latest project policy and dispatch before acting. This skill grants no additional authority. FREE ONLY; no payment or paid-service activation. NO GITHUB ACTIONS / LOCAL BUILD ONLY (isolated workspace). No production, database mutation, merge/deploy or release without existing exact approval. No secrets or customer data in evidence. Do not bypass access restrictions. Record exact evidence, blockers, REPORT A8 and SESSION RECOVERY.
