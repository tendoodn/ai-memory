# REPORT A8 + CC1 · CW1 Auto Vault Unlock · 05-12-2026

Scope and writer baseline from AI Memory `234874143005bf433dffa050c8f388574dd80e9b`. A8 dispatch `9e32825f3d21d791a81d2f6970d66dd02b8e6b23` remains in force through `e5e2f8851` and Owner checkpoint `45d5a4d3d`. Auto Vault Unlock CW1 source delta is ready for independent review. **P1/P2 HOLD · TEST-NO-GO**.

## Source delivered

- Web Root/Lite/PWA and Add-on use the same Vault V2 code. The Add-on launches native WebAuthn on the dedicated first-party page only when it obtains a broker challenge for an eligible AAL2 session. The page reads the existing P0 Auth relay and returns only the signed grant over the new channel. The extension checks the exact HTTPS route, tab, frame and document, plus the existing P0 owner, session and logout fence. Broker challenge, recipient, nonce, Vault epoch, signed grant and recovery key handling remain with the existing issuer and broker. Legacy access stays available.
- Root/Lite service workers use a new Vault asset revision. Ceremony code runs online. The shared candidate uses the enrolled credential and recovery envelope without another Vault password. AAL1, independently enrolled credential unavailable, cross-account Web, and unavailable issuer fail closed. Login and account rendering stay on the existing path.
- An in-progress recovery is shared across concurrent requests in the same client. Logout invalidation and committed local rekey cancel affected pending proofs. Add-on state is in session storage so pending requests survive a service worker restart. The dedicated tab has a bounded lifetime and reads P0 without writing a login session.
- P0 relay and sign-in source, Add-on manifest and key, worker and SQL migrations, protected PDF source, XML and packager were unchanged. New code was checked only in isolated fixtures and local builds.

## Results

| Scope | Before | After | Provenance |
|---|---|---|---|
| Web regression and Cloud/XML | PASS 167/167 and 75/75, carried from 23487414 | Baseline retained, NOT_RUN this turn | Previous exact source and logs |
| First-party transport | Source missing, NOT_RUN | PASS 5/5 suites | Exact Add-on source with simulated Chrome APIs, including origin/tab/frame/document negatives, TTL, stale callback, duplicate completion, explicit cancel, navigation and worker restart |
| Vault recovery and encrypted storage | NOT_RUN for this delta | PASS 13/13 | Chromium 156.0.8078.79 with native WebAuthn and a virtual CTAP2 authenticator. Exact client/issuer/broker. Auth, ceremony store and DB synthetic, Chrome messaging adapted. Web-first/Add-on-first/relay-only are seeded starting-state fixtures |
| Issuer and scoped identity | Baseline PASS 4/4 | PASS 4/4 | Local actual ES256 verification, signed grant, UV, origin/RP, replay, epoch and scoped identity. Atomic storage simulated |
| Local builds | Web 340 files, Add-on 133 check-only | Web 342 files, Add-on 134 files check-only | Both ceremony files are in the Pages output. Manifest V3 1.3.0.28 and ID `mkiaplokedmdchiblhfgjgopbfnibhij` verified |
| Patch/tree | Prior pair 23487414 | PASS 2/2 | Both binary-capable patches reapplied in a separate Git index and matched candidate trees |
| Physical Chrome Add-on and installed PWA | BLOCKED / NOT_RUN | BLOCKED / NOT_RUN | Managed extension blocklist applies. Installed PWA lifecycle and physical device verification remain open |
| Real AAL2, issuer/RPC and Free limits | BLOCKED | BLOCKED | A8 read-only check e5e2f8851 found broker role/RPC missing in both targets, no Vault Worker in observed inventory, and billing-read unavailable. No production issuer or AAL2 verification |

Browser fixture shows four eligible entry states recovered one authorized row apiece, plus encrypted IndexedDB write/read, no cross-owner read, and no replacement of existing local data. Logout and epoch change wrote no row. No production metric is inferred. Combined suites are kept separate from historical PASS counts and release acceptance.

## Open items and cross-review

- **CC1** owns isolated target writer fence, TRUNCATE/ACL, authoritative ceremony storage and its transactional contract. Supply the exact prerequisite evidence, current legal delta and independent review of both Vault source trees. Rebase/check legal work against these trees. The historical A6 patches still fail exact preimage checks. See raw preimage logs. No historical patch was applied.
- **A8** confirms approved provider, AAL2 enrollment and scoped JWT configuration, Workers Free quotas, controlled route exposure and source lock. Review on a permitted physical Chrome Add-on and installed PWA before authorizing a TEST build. Legacy owner records and old recovery envelopes must remain readable under the approved migration and rollback.
- Existing Web configuration selects WebAuthn on the local Root/Lite candidate. Production route and data remain untouched. PIN proposal at `45d5a4d3d` remains backlog. Proof of delivery is this evidence commit, with no agent ACK asserted.

Exact commits and trees are in `TREES.tsv`. Patches, incremental Git bundles, runtime logs, syntax/build results, SHA256 and recovery commands accompany this report.
