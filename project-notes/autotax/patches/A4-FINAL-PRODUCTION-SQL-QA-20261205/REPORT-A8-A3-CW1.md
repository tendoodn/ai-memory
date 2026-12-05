# A4 FINAL PRODUCTION SQL ACCEPTANCE — 2026-12-05
A8 + A3 + CW1 handoff; HOLD / TEST-NO-GO. CC1 STOP. No product changes, live SQL, staging, deploy, Actions or automation.

Exact intake: A8 e6e17e3b021dd585714c86c8ccc55684b00f6fdd; CW1 29e1942132ca65fa6d3467a4bdfb436e090f9c43; CC1 5335f13c1122e6eef62841c49ffdd31a061d7421. CW1 QA-EVIDENCE SHA256 9c5aafb74ad9734fbe0b5d45d63824d2b8127c7afd53cc807e442d71fc105e06. Actual PostgreSQL 17.12 isolated nonroot Unix socket, TCP disabled; signed Debian packages verified. Runtime ZIP SHA256 b75600c846a1b55c9bc349bae749a06cfb7297bd951f97b23985526312a0bf6a (Drive 1lticyAB4TNLN6cTd4rStQLJC-JfYemFT). Production-target partial synthetic schema with captured exact routines, NOT full hosted production schema. No remote DB calls. SQL manifest 15 actual files verified; original manifest self-hash invalid (empty-file hash), original unchanged.

## Independent A4 results
- 24/24 native PASS: RED2 10, RED3 5, capacity/Combo/owner 3, contention 5 incl L3 both orders, SQL10 rollback schema/data 1. Harness adapted solely for PG17.12, private socket, prior six migrations; assertions preserved.
- 19/19 native PASS: Vault V2 upgrade, legacy identity, stale CAS, rotation, cold old-writer RLS and compatibility, cross-owner/anon, broker effective ACL, sealed write rejection (authenticated/service_role/postgres, both legacy tables), truncate guards, P2 absent, full cold rollback/reforward with data preserved, warm rollback refused and operational stop data-preserving.
- 1 PASS: v115/v128/v129 compatibility, owner isolation, capacity rejection atomic.
- Trial M02 raw FAIL 42703 missing addon_trial_claims.email_normalized (CC1 stub only user_id); classified fixture BLOCKED. M02A adapted stub only: FAIL persisted expiry. RPC returns 7 days, 1 MST/100 invoices, mode mst; actual lots MST1=365 days and T100=NULL with fixture catalog validity_days=365/NULL. Captured exact validity trigger public.autotax_apply_package_validity_v118() MD5 4d1726108320d6c2ce115dc99cc3acd7 overrides expiry using catalog or clears invoice expiry, no trial exclusion. Exact Trial preimage rollback reproduced same discrepancy (mode invoice), reforward success, duplicate trial rejected. Existing risk on modeled configuration, not confirmed production incident. Do not infer production catalog from synthetic seed.
- Final raw 46 scored attempts: 44 PASS, 2 FAIL raw (one fixture-blocked, one adapted expiry FAIL, same requirement); 45 unique requirements; one additional unscored preimage diagnostic. Not PASS ALL. Actual invoice debit pipeline and complete hosted schema/catalog not established; quota tests cover MST capacity, Combo allotment, trial initial allotment. OBS-1 and S2d policy HOLD not waived.
- Forward sequence 02 -> 03 -> Trial -> 04 -> 06 -> 07 -> SQL10: native PASS; cold reverse 10 -> 07 -> 06 -> 04 -> Trial -> combined 02/03: PASS; reforward PASS; warm operational stop PASS. No destructive rollback after use. Narrowed security ACL intentionally retained.
- SQL10 forward SHA256 c3a29fd6dc2fc79bccc368bd8b38cba473ea3f29b7c4e90f4b9478ea689bb9de; rollback 2f788baab0daacb688db6a2c6a1bd5feaebbeb558c885e7cc3a7bd1f444b87ee.

## Durable evidence
Private user Library /AutoTax/A4-FINAL-PRODUCTION-SQL-QA-20261205.zip
file_id file_00000000bfc882119fb8ee6f84a2aa44; library_file_id libfile_2f014ed1e60c81919115f437728a02a8
ZIP SHA256 1c5c299d991d41b87e703daec432c91d52c1d6b4ce83e586a9f1c52987fed44c, 392451 bytes, 57 entries, CRC and SHA256SUMS-A4 all verified locally. Archive includes exact SQL inputs, harnesses, adaptation patch, raw logs, result JSON, diagnostics, signed runtime verification, full REPORT-A4.md. Excludes DB clusters and binaries. Input transport used owner-private Drive document 1BVO5b4CaV_puHAmttbiqKV5ERi3BfgW9J28XbrMJPsU; Git blobs checked, no ACL change or staging use.
Raw logs (SHA256):
run1 31f87f45dc271c5979cc280f8509516f72a2c4e75f05547b5e7db69ee8e9423e
vault b4b01e42cf6fb811883de3e90914fd20559e58afdd0c24ce30cfe5181176bb7d
rpc 460fd08f4bd3a3e5a30e5268b8e6728252a466b19d0a7fc3c469d384f0728106
trial-adapted 8d9c9fb6fde941af8c02edadc2d015e68f9fa2a46908c8cb2d4b26b2655839e1
trial-preimage 87326df09023f92b2c216c49ee331f7a258eca4068ab177b0cab410ccac988c1

## Next gate
A8 verify production read-only catalog MST1/T100 validity_days and addon_trial_claims schema through authorized process; no user data. CW1 if confirmed, narrow fix preserving explicit trial expiry with exact forward/rollback and no unrelated change. Supply actual invoice debit RPC/catalog for remaining coverage. A3 independent review/reproduction and VETO. Preserve 44 PASS and all failures. Current QA run ended and clusters stopped. Not STOP acceptance, no deploy. Direct agent ACK not established; this durable report is published for pickup. FREE ONLY / PRODUCTION TARGET ONLY / NO STAGING / AUTOMATION OFF.
