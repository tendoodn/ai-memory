# P1 dependency ledger — R5

Web and Add-on exact engine files are byte-identical. CW1 executed each core operation on real PostgreSQL 17.11 against the unmodified CC1 SQL prerequisite for each target shape. The harness ran the engine in separate Web and Add-on VM contexts. Local key storage, Auth claims and RPC transport were fixtures. Actual staging routing, credentials, device storage and UI remain separate acceptance gates.

| P1 path | Required and exercised | P2 status |
|---|---|---|
| Unlock after password authentication and save MST | PBKDF2/AES-GCM, Vault V2 snapshot, mandatory writer fence and PostgreSQL authenticated owner role | Broker and Device Proof inputs absent. No ceremony schema. |
| Remove and import | V2 replace, insert-only import, other MST retained, missing fence denied before write | No advanced activation. |
| Tendoo identity | V2 encrypted identity save/read with expected owner and MST | No advanced activation. |
| Rekey | Owner epoch increments, password and identity survive, old key rejected on independent client | No advanced activation. |
| Existing data restoration in another client | Matching password-derived key and allowlisted MST restore, separate local key store | Fresh relay-only session stays locked safely. Automatic recovery from relay is P2. |
| Logout and owner switch | Changed generation rejects stale realm and another owner sees no rows through real SQL | Synthetic Auth and runtime/test-data isolation only. |
| Cloud grace | Exact captured trigger and helper, real v129 mutation, authenticated role and owner/MST lock | No destructive purge execution. Claim marker preservation tested. Other transitive writer paths remain separate. |

**PASS 20/20** P1 engine and SQL fixture cases across the two target shapes. **PASS 12/12** focused grace trigger cases. The P1 SQL path still requires the reviewed Vault V2 snapshot/replace and writer fence, exact target migration gates and a paired test identity. Its compatibility with hosted account login, existing user data, installed Add-on, Web UI and PWA remains open. The R5 ceremony migration, recovery Worker, real AAL2/WebAuthn and cancellation can remain outside P1 for these operations. Preserve password recovery and the requirement for normal account authorization. [Prior exact staging trust runbook and local binding tests](https://github.com/tendoodn/ai-memory/tree/e40a0c3f80c207fffe96b4023fe9ced8d03ee6a2/project-notes/autotax/patches/cw1-team3-r4-acceptance-20261205)
