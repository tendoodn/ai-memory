# A4 Skill v2 — review-only revision/ledger SQL and concurrency gate
A4-R10-SQL-PREP-01, SE-04. Pack e46fb9438b54568e51d16025710ab0d7c7eed2b1. Actual preimages @eaab99e3868730fa36d428779a9c4f2947d3cbfa, v118 and lock-family review @caa7e0d427bc83664e0b1002168af933921e8a77. All statements in this document are design-only, never execute on hosted staging or production. No full patch approval; do not remove abort guard.
## Concrete additive schema proposal (review only; no DDL executed)
```sql
BEGIN;
DO $stop$ BEGIN RAISE EXCEPTION 'REVIEW_ONLY_A8_A3_GATE_CLOSED'; END $stop$;
CREATE TABLE autotax_cloud_private.mst_permission_revision_v1 (
  user_id uuid PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  revision bigint NOT NULL DEFAULT 0 CHECK (revision >= 0)
);
CREATE TABLE autotax_cloud_private.mst_permission_request_v1 (
  user_id uuid NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  request_id uuid NOT NULL,
  expected_revision bigint NOT NULL CHECK (expected_revision >= 0),
  canonical_payload jsonb NOT NULL,
  terminal_result jsonb NOT NULL,
  created_at timestamptz NOT NULL DEFAULT pg_catalog.now(),
  PRIMARY KEY (user_id,request_id)
);
ALTER TABLE autotax_cloud_private.mst_permission_revision_v1 ENABLE ROW LEVEL SECURITY;
ALTER TABLE autotax_cloud_private.mst_permission_request_v1 ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON autotax_cloud_private.mst_permission_revision_v1, autotax_cloud_private.mst_permission_request_v1 FROM PUBLIC, anon, authenticated, service_role;
ROLLBACK;
```
Proposed private schema already used by existing code; exact schema privileges, role inheritance, default ACL, auth cascade and ownership must be verified before approved form. No new direct table API access; least privilege explicit RPC execution and auth.uid ownership, empty search_path, qualified identifiers. Ledger retains normalized request data; no passwords/tokens. Retention is undecided: deleting ledger too early permits late retry; resolve terminal retention, bounded payload, safe tombstone before production. No cleanup job proposed now.
## Exact transaction contract (not runnable SQL function yet)
Input: expected_revision bigint, request_id uuid, grant text[], revoke text[]. Reject NULL items/invalid MST, overlap, duplicate normalization, payload bound <=10000 distinct MST, invalid revision, absent auth.uid. Derive owner from verified JWT; never accept arbitrary owner argument. Auth epoch remains A2/A5 fence and must not be assumed server-proven by fixture.
Normalize canonical JSON with sorted distinct sets and revision, compare structurally (no hash collision dependence). Acquire reviewed transaction advisory locks in common order before reads; no HTTP, sleep, or network while held. Current lock evidence has quota774219->owner0 vs trial-email->trial-mst->owner; consent->owner; tentative order quota->owner->consent->trial-email->sorted MST->row locks, NOT approved, all payment/admin/trigger/cascade paths still need review. No new RPC may acquire owner then quota if legacy admin does opposite.
Within same transaction, consult ledger under owner lock; identical request returns historical terminal response before CAS even if revision now changed, payload mismatch rejects. Historical result is not current permission; client must refresh separately and fence owner/epoch. Insert revision row if absent under same lock only after rollout backfill strategy reviewed. Read revision; if differs record deterministic conflict result; do not auto-rebase. Read current assignment/consent/active lots; compute final target as existing minus revoke plus grant, require existing owned saved MST, exclude shared-only modifications, validate cap and trial registry exactly (not count visible page). Do not invent grants from absent saved profiles. Enforce policy for explicit revoke and automatic register with A8 decision; v128/v129 behavior preserved unless approved. Apply semantic changes, consent and audit, increment revision exactly once per semantic write. Any other writer affecting effective permissions must serialize and update revision or use verified equivalent snapshot policy; expiry by time needs authoritative recheck even without revision. Insert terminal result atomically, return; rollback all changes on unexpected exception. Terminal business reject stored only if no side effects, retry same ID returns same; unexpected transaction rollback not known terminal, do not blind retry with a new ID.
SQL skeleton cannot safely replace v115/v128/v129/register until full writer closure, exact cap/consent semantics and compatibility decision; keep legacy behavior unchanged now. v115 full-list without revision is fundamentally ambiguous, choose explicit client upgrade or fail-closed legacy write gate only with owner/A8 approval, no silent grants-only reinterpretation. No trigger-only fix that increments revision but lets stale snapshot restore revoked rights. No dropping service_role blanket permissions.
## Reverse proposal
Review-only rollback before any accepted writes: verify both new tables exact schema/owner/ACL, no ledger traffic, no new dependencies; restore exact function preimages/ACL if separately approved replacements exist; drop only new tables RESTRICT in reverse dependency order, no CASCADE. Once requests committed, cannot drop ledger/revision without replay and rights consequences; use compatibility rollback that retains records and locks until A8/A3 decide. No production rollback or user data deletion approved. Actual forward/reverse migration remains PARTIAL.
## Deterministic two-session plan for A3
Independent PG17 sessions A/B and observer in disposable synthetic clone; verify same DB and distinct pg_backend_pid, no external egress/cron/Edge/D1/R2/webhook, use synthetic account auth context; set lock_timeout/statement_timeout, observe pg_blocking_pids not sleeps. Never run on live project. Gate A3 exact patch and A8 execution first.
RED4: A captures revision 0 with A,B; B explicitly revokes A and commits revision1; A submits old grant/full-list attempt; assert conflict or authorized compatibility refusal, final A revoked, B unchanged, no duplicate audit. RED11: A/B capture rev0; A grants B and commits; B grants C from rev0, conflict, explicit user reconfirmation new request/revision1; final A,B,C. Cap2 variant rejects C, no over-cap. Lock barrier variant hold A transaction, observe B waits on intended lock, release A, verify B reads new revision. Test lost ACK replay after later revoke, payload mismatch, ABA, tenant/owner switch, grant/revoke shared, Free/Trial/Paid/expiry and direct legacy callers. Full PG27 and RED actual NOT_RUN.
## Model actual execution
Raw JS model @aef6377cbdd5dcd93778e55dea38515994b6a208 and log @94060da04359b6b8b575d2001bcc23ce483a12bb: 2 PASS,9 FAIL (structuredClone unavailable in V8 isolate). Adapted @7fee873de69fdf5a92a93cb8292277c9f0013ea3 and log @b00c90d7db7fedf9f514f270ff10af4753be2098: 11 PASS,0 FAIL after JSON clone only, all assertions retained. Serial interleaving model only, not real PostgreSQL concurrency, not a product test, not raw R8/R9 regression. No benchmark. R4 inner6 pending; no rerun catalog13/FK9/outer hash.
