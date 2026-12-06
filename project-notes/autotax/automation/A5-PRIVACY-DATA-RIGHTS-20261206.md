# A5 / PRIVACY & DATA RIGHTS — 06/12/2026

A8 dispatch: b0b2c860bfa6fadf68f7cffe5640fb6a1e1af3fb.
Status PROPOSAL_IMPLEMENTED / SYNTHETIC_PG_PASS / INTEGRATION_AND_RETENTION_HOLD / TEST-NO-GO.
Exact frozen Web 1a47856933d2f917757cfec917d114fdeef40694 tree 4721b43e97101aea84037ed39bd6f26c182c9915; Add-on 4211cbd3f8f12f2addd9c5f1dc6e54e1440dfe28 tree 0a1766479d9a7d8a66bdf1175522e286a0c3a381. Both actual recovered trees verified. Web local synthetic commit cd0c470d56a1e5c738ebc661935c41935fde7c91 (not original commit). A8 navigation patch not applied. Relevant dispatch, policy, skill pack and storage/regression/atomic skills read; no complete fresh AGENTS reread claim.

## Artifact
A5-PRIVACY-DATA-RIGHTS-20261206.zip
Library ID libfile_6149273826248191b2294a969c61104c; file_id file_000000009f8c820994343acd38e7d2a1.
SHA256 07d9f07da340fa6c99f4ffe2618ca4cc2349eda82c6d27b23a7de08bf7003401; 34524 bytes; ZIP CRC verified. Contains REPORT-A8-A3.md, DATA-INVENTORY.md, OPERATIONS.md, forward/disable/rollback SQL, forward/reverse patches, fixture, tests, logs and SHA256SUMS.
Forward patch 5a94d142e39a41e2020598cbe42220481cdbe2ef1c4d43d3907669cc55724316
Reverse patch cdec3707c8078d8369cf9e5eb3f2230883dd1f36d3222a12f9e8862df8c6aa0e
Test log 24adac0439b635238a7a9b9c82ff3b71d804294656383be6cffbdbe121c13444
Backup/rollback log bb74fe9ad8c578c1d367ad8fb89fda88aa67ed1cca407d4d70e7f030475ad511

## Implementation and evidence
Only additive proposal supabase/privacy-rights/{forward,disable,rollback}.sql; no main push, no live migration. Six owner-bound RPCs: submit, my_requests, admin_queue, admin_transition, export_page, deletion_preflight; 7 rights types, private RLS ledger, canonical existing feedback inbox/reply, nonce idempotency, session and AAL2 verification, stale owner/revision, opaque evidence refs, independent review, 6 allowlisted partial export sections; deletion preflight can_execute=false. No UI or adapter wiring, no deletion execution, no new scheduler/dependency.
PG17.12 isolated synthetic fixture with modeled production columns and feedback contracts, not complete production snapshot: 42/42 PASS. Synthetic dump/restore PASS (2 requests, 8 events, 2 paid orders, 4 users, disabled ACL retained); empty rollback PASS; nonempty rollback refused. Local PG stopped. Production catalog only READ ONLY, no customer rows/mutations. No actual Supabase/PostgREST integration, real browser/device, full rights fulfillment, backup production/restore or SLA tests. Native NOT_RUN.
Source evidence retention: ordinary local invoice cache 365d, durable XML expiresAt=0; issuer PDF cache 2h/24 entries; Cloud XML grace source 7d, purge claim/fence; chat migration source 7d, live execution unverified. No universal retention time chosen. Acknowledgment 24h; internal review 10/15/20-day targets proposed, not statutory deadline engine.

## Critical gate
Live catalog confirms current v211/v213 hard-delete path deletes paid order/payment/audit records. Fingerprints v211 b16b8756d459269e5832b79f8322891f, v213 c7a9406b24478f24c93119b9993b713f; feedback submit 31ded8530feb71ea45610ae733fb0b27, admin reply a1243239f20afb4712f6172800afbf9b. Do not invoke old delete from privacy flow; existing path not modified. New FK RESTRICT may block privacy ticket/account removal pending retention; CW1 must reconcile legacy UI/cascade and legal hold before activation. No actual correction/restriction/withdrawal enforcement outside existing paths, no full statutory export, no evidence registry/refusal/withdrawal handling yet. Opaque refs and reviewed state are attestations only, execution_confirmed always false. AAL2 fallback/alternate verified intake and staffing for independent review need approval. Owner decides per-category retention, backup provider inventory, RPO/RTO, expiry, evidence access and applicable legal requirements. No compliance certification.

## Next prompt
A8: review artifact, assign retention decisions and hard-delete guard (do not reopen unrelated P1). CW1 sole integration writer: wire existing account/inbox with A1/A7, verify preimages and role/grant compatibility, A2/A4 reuse actual bound profile/auth/revoke paths; implement safe legal hold, approved erase/restore plan and actual completion evidence. A3 independent QA: actual PostgREST/session/AAL2, old client and feedback FK, scoped export and real rights outcome, no cross-owner/credential leaks, exact retention/restore drill, VETO until ready. No live customer data, no deploy/merge/Actions, no staging, FREE ONLY, AUTOMATION OFF. No agent ACK claimed.
