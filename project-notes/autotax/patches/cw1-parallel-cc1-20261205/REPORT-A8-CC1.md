# REPORT A8 + CC1 · Parallel support · 05-12-2026

Latest observed AI Memory main `98b3bb2a3c9d7f99685be5fd7e2d7ba42ecc20e8`. Newest verified CC1 receipt `66f65e5fc8a650023777d20ba6d35ef6dbc49f82`. CW1 core parent `bffdf1c197517e5a380b780ec481d9fba4ecfae6` and its 13 checksums verified. No later CC1 migration was available on the observed handoff refs. TEAM3 writer custody and product baselines stay in place. **TEST-NO-GO**.

## Independent acceptance tests

| Gate | Verified outcome |
|---|---|
| Expiry after owner-lock wait | **FAIL 2/2** on the unchanged CC1 05 SQL. A legitimate metadata read was queued before session expiry, then returned stale binding metadata when resumed after expiry. No grant issuance or key release was attempted in this test. |
| Reference remedy | **PASS 2/2** on an isolated one-line proposal. Refresh the DB clock immediately after acquiring the owner lock. Separate reference patch `CC1-REFERENCE-expiry-after-lock.patch`. Source and adapted bytes pinned in the log. CC1 owns the actual migration change. |
| Credential/envelope preservation | **CONTROL_PASS 2/2** on test-only operational suspend/re-enable of the documented RPC. Chromium WebAuthn with a virtual authenticator enrolled, the same credential and envelope fingerprints survived the stop, access was suspended, and the same passkey and recipient-bound key recovered after re-enable. |
| Exact CC1 non-destructive rollback and atomic discard | **NOT_RUN**. The last verified CC1 handoff has six store actions, no atomic discard and no preserving operational stop/re-forward scripts. The next-mode runner requires three source SHA256 values before running exact forward, stop and re-forward SQL. It asserts two concurrent valid discards produce exactly one success, preserve another outstanding ticket and leave the credential record/counter unchanged. |
| Worker, issuer, WebAuthn cancellation | **PASS 7/7** route/client fixture tests, **PASS 1/1** Chromium native abort with virtual authenticator and intercepted issuer. Three affected existing issuer assertions also pass. |

## Independent Worker increment

The isolated Web proposal adds a capability-advertised cancellation for a browser verification that ends before completion. The issuer rechecks provider session, owner, epoch and bound live ticket, then calls the atomic store discard. Cancellation carries a ticket only and issues no grant. The browser verifies its current authority and avoids retrying a completion whose network outcome is uncertain. A begin request that crosses the deadline no longer returns WebAuthn options. The capability remains disabled until the reviewed CC1 store supports it. Previous six-action stores retain TTL cleanup.

The proposal changes three owned core files. Exact parent, proposal tree, incremental patch and bundle are in this handoff. Keep the published product pair from `bffdf1c19` as the integration baseline. Add-on and A8 UI assets have no source changes in this lane.

## Legal compatibility fixture

The exact CC1 rebased helper bytes from both surfaces are identical. Each runs against the same PostgreSQL prototype and captured RPC bodies on synthetic data. Four checks passed. Web accepted a fresh quote/confirm, Add-on with an explicitly copied test journal recovered the same receipt without a second order, a replacement session was blocked by the client boundary, and inactive policy failed before checkout mutation. PostgREST transport and journal handoff are adapted. Test setup uses isolated PG17 pgcrypto under the captured fixture's extensions schema.

Separate Web/Add-on journals still obtained distinct quote IDs in the same session. The test did not confirm those two independent quotes. Cross-client automatic recovery, duplicate-order policy, real API/legacy access and legal activation remain open. Fixture orders and bank configuration are synthetic. Neither product nor legal source was changed.

## Parallel lanes and next receipt

- **CC1** can independently validate the expiry reference, then finish the atomic discard and preserving stop/re-forward on its own SQL path. CW1's `next` runner is ready for that exact handoff. Backend legal owns caller and session policy for an authoritative outstanding-quote/receipt lookup.
- **CW1** can review the exact SQL delta as it arrives and integrate the optional cancellation after independent cross-review. The issuer, browser cancellation and legal client compatibility test work is complete in isolation.
- **A8** can separately review the operational stop policy, authorized device enrollment and scoped issuer infrastructure and continue the existing UI/MV3 custody work. Final activation waits for exact candidate lock and independent checks.

Raw logs use synthetic data and disposable PostgreSQL sockets. FREE ONLY / AUTOMATION OFF / NO GITHUB ACTIONS / TEST-NO-GO. No live migration, production change, deployment or merge. Publication is a handoff via AI Memory, with direct ACK pending.
