# AUTOTAX — A4 / SESSION RECOVERY & FINAL P1 QA — 2026-12-05

Status: RECOVERED / STATIC REVIEW ONLY / P1 HOLD / TEST-NO-GO.
Owner re-authorized A4 in replacement conversation. Scope independent backend QA, production-target only; A8 sole Leader, A3 independent QA/VETO, CC1 SQL writer, CW1 integration writer. No product source edits, staging, SQL live, deploy, GitHub Actions, automation, paid resources or release.

## Recovery anchors
- AI Memory main observed: 5f6b037f08f363e3575e89a82802b028dc3b3f8f.
- Coordination: 6cf1d1265232998fe9a51e17ee964ea97ef3f1f9.
- CC1 R5b: fbf73fb57036185303840e29ca3211367c6afa4f.
- Exact SQL A8: 88c365d19ac4e00187e474fe6383bda56f58f8a6.
- CW1 candidate: 28a47e80495b8808006345d2bcd0e8340fde3674.
- Retrieved AGENTS.md, ACTIVE-TEAM, CHECKPOINT, relevant Atomic/Regression/Network Skill Pack material, previous A4 handoff, 24-case harness and previous raw log. Preserve earlier evidence; do not rerun already accepted work without an identified regression.
- All four named commit references were retrieved; this verifies reference availability only, not runtime acceptance.

## Static delta review
- RED-2: hard-delete bulk package-lot deletion is consistent with the Combo trigger conflict previously reported by CC1. HOLD pending fixed exact source and independent runtime evidence.
- RED-3: restore inserts the lot before setting restored_at; no check of the actual inserted row count identified in reviewed routine. HOLD, not runtime PASS.
- L3: purge claim ordering by delete_at may conflict with the MST grant path's lock ordering. HOLD, not runtime PASS.
- Additional review question, not a new confirmed defect: addon_admin_adjust_package_lot_v32 restore locks the revocation row before owner advisory lock, while revoke acquires owner advisory lock first. CC1/A3 should check concurrent lock-order evidence before disposition.
- MST / Combo / quota / capacity / expiry / restore: prior harness recovered. No new runtime verdict.
- Rollback: NOT_RUN for a new fix; requires exact candidate plus forward/reverse evidence.

## Runtime blocker and boundaries
This session has not established a usable PostgreSQL 17 runtime with the required isolated schema and fixture. No SQL was executed against a live or staging database. No new native test runs, PASS counts, timing results, or rollback results are claimed. Static inspection is not a substitute for PostgreSQL execution. Existing raw evidence remains unchanged. Do not equate prior historical results with candidate acceptance.

## Handoff / next action
A8: recovery confirmed; P1 remains HOLD. Review this record and coordinate the exact post-fix candidate before any further runtime gate. A4's scope is independent SQL-contract review of RED-2/RED-3/L3 and MST/Combo/quota/expiry/rollback; CC1 fixes, A3 independently verifies and retains VETO. Reuse existing 24-case harness and raw logs to avoid duplicated execution; agree on evidence ownership before running only uncovered delta cases. Require exact source SHA, SQL patch and rollback, raw PostgreSQL logs, test-case classification, and explicit residual blockers. No permission to alter production or deploy. Publication here is not evidence of direct agent receipt.

## Session recovery state
A4 identity restored; reference retrieval and static review completed; new native QA and candidate acceptance not completed. FREE ONLY / AUTOMATION OFF / NO GITHUB ACTIONS / PRODUCTION-TARGET ONLY / TEST-NO-GO. This evidence branch does not merge to main and contains no product modifications.
