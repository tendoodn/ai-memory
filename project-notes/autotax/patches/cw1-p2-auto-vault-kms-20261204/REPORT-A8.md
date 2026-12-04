# REPORT A8 / CW1 — P2 Auto Vault Unlock — 04/12/2026 ICT

**KMS option selected by Owner. Candidate verified locally. TEST-NO-GO for release.** Password login restores owned MST credentials into existing encrypted local stores. The KMS broker and a cold relay device completed recovery in isolation using real PostgreSQL and WebCrypto, a synthetic Auth/device issuer and a synthetic KMS. Real KMS and device-issuer integration remain unverified.

## Exact source and custody

| Surface | Source commit | Exact tree | Base |
| --- | --- | --- | --- |
| Web, Lite, PWA, broker SQL/Edge | `5eb6858b08e52f6ea3e3aa3f098460da2381ce33` | `33c3f86de260686d2050da6772733015e10415bc` | `3b62640afb75a20aea5631fb8b810d39fa1b361e` |
| Add-on | `a6cfb211c6866eec4ccbb217ea1c82d46dc6ec46` | `f8373d1560bda4575b25f6cb8bbdf707d4a2aea1` | `36e9e93a6610668e27a2b059c965b1cd0cf33af3` |

A4 intake `ef1207fac237ed9f43bd5da66de11caa8d15dc6b`; latest AI Memory main checked `efc52e600b4d9dc576313126dcbb0399ed6fbc01`. A3 P1 V2 rollout gate at `50ffb1a8f433597a0de0fb10d7ddb6e5119554e5`; P1 candidate exact source baseline from `ef76bbfa178715280b62acba45f8a87dd7f7bdc3`. Used Supabase skill and AutoTax atomic/regression constraints. No A4 bulk/Excel/trial patch or A7/PDF patch was applied. CW1 owns the Vault client, broker, secure-store and cache-revision integration. A4's isolated proposal overlaps `license.js` in the trial action and the affected cache manifests. Its later integration needs a single CW1 writer and one final cache revision. A2 provides independent native/device-proof integration support without reworking P0 Auth.

Patch Web SHA256 `2f98d067ebc9a4f1d3c77c22be183daa5b4a8913fabc8e02ea22f9d423838ad0`; Add-on `0a1e3803aa22b1cf5cfc972098ddd13fb3bbd7608469b52273dc89e228f39c5a`; broker migration `0d55eb5d9e5fd27a7edfbd4acb3ccd3afef52910ea9d63cd27082ee41889c201`. Both bundles and patch forward/reverse exact trees verified. Read `SHA256SUMS` for all delivered files.

## Implementation

- Web password sign-in stages a non-extractable key and a local AES-GCM envelope for up to 120 seconds, bound to owner and Auth session ID. Password bytes are transient, with no network Vault request before navigation. Workspace verifies ciphertext before promotion. Root, Lite and Add-on reuse their encrypted device stores, insert missing personal entries atomically, retain existing entries and exclude shared profiles. Device-key creation is serialized inside IndexedDB.
- The Vault key remains compatible with current PBKDF2/AES-GCM material. V1 legacy data can be recovered from an ordinary verified password login. Vault V2 checks owner and epoch both before and after network and local writes. No ciphertext is deleted to force enrollment. An empty sealed epoch cannot promote an unrelated key. If a prior password reset made legacy ciphertext unreadable and that epoch was never enrolled, retain the previous reachable key or recovery path.
- Broker wraps key material only for a verified matching V2 snapshot. Google Cloud KMS is an adapter choice. The test uses a local KMS emulator. Broker requires active owner-bound AAL2 Auth plus an independent signed device grant. The device proves possession of its RSA private key using a single-use nonce; recovery response is encrypted to that verified device. Auth token is an authorization input. Envelope storage is private, keyed by owner/epoch, and old challenges/envelopes cannot release an old key after rekey.
- Auth relay payload, Web session bridge, auth bootstrap and Add-on manifest/background/content relay keep their accepted bytes. No provider request was added to P0 sign-in completion. Web asset revision `20261204-vault-login1`, Root v316, Lite v308. When A8 selects A4's independent cache proposal, consolidate the version graph before QA of the merged pair.

## Before and after

| Test surface | Before | After |
| --- | --- | --- |
| Password login on new Web/Lite device and encrypted offline restore | No key handoff from active `/signin` to workspace | Chromium real + loopback provider PASS for V1 Root and V2 Lite |
| Relay-only new device | Auth succeeds, vault stays locked | PASS safe deny without approved device grant; PASS auto recovery with signed device proof and enrolled KMS envelope in isolated system |
| Key lifetime, wrong key, owner change, token binding, forced password reset | P2 NOT_RUN | 8/8 candidate client tests with real WebCrypto and mock storage/transport |
| KMS broker, replay, loss of KMS, enroll, rekey and logout | NOT_RUN | 10/10 broker fixtures, exact local PostgreSQL migration and real WebCrypto; mock Auth, device issuer and KMS |
| Google KMS adapter | NOT_RUN | 3/3 local mock HTTP/signature/context checks; real Google Cloud KMS NOT_RUN |
| Add-on secure store | Candidate NOT_RUN | Chromium encrypted IndexedDB concurrent write fixture PASS, included in **4/4** Chromium browser total |
| Root/Lite/PWA worker cache and rollback | Previous P1 PASS | 2/2 Chromium loopback. Initial Root fixture lacked canonical SW HTTP cache headers. Preserved raw 1/2. Retest used actual header policy |
| P1 mixed-version guard and P0 relay | P1 61/61 same-version and accepted P0 retained | Local P1 SQL writer guards 9/9 and mixed 6/6; Chromium + mocked Chrome API relay 3/3 |
| Build and installed devices | Previous build PASS | Web gate 79/79 and local build 321 files. Managed installed MV3 BLOCKED. Physical installed PWA and real device-provider recovery NOT_RUN |

Staging metadata read-only confirmed `auth.sessions.id`, `user_id`, `aal` and `not_after` types. Executed the new broker migration only on disposable PostgreSQL 17 using the previously verified staging V2 functions and synthetic rows. Device crypto tests verified an AAL2 bearer and even a correct RSA nonce cannot recover without the exact independently signed device grant. The Google provider credentials were never obtained, used or created. The Edge handler and modules were syntax checked; deployment to Deno/Supabase Edge runtime was NOT_RUN.

## Release blockers and ownership

- **A8/A4** confirm the P1 V2 fence prerequisites for the target. Production preimage reported by A3 lacks the V2 prerequisite. Authorize a staging-only test and the exact KMS key/service identity only when available under the existing budget/infra rules. No live migration, secret or deployment in this run.
- **A8/A2** supply the independent device verifier and wire its signed proof into `AutoTaxVaultDeviceProof` on Web and Add-on before vault initialization. The production verifier must check actual device trust independently of the relayed bearer; its public signing key and issuer are explicit broker configuration. Candidate fail-closes with no configured producer or no current AAL2 session. Existing P0 flows do not silently mint AAL2. The test issuer is only a synthetic fixture.
- **A3** replay this exact pair independently with both login orders, the real authorized device issuer and KMS, and mixed assets. Remove manual vault recovery only after those paths and the recovery path for legacy data pass. Keep A3 VETO, Automation OFF, NO GITHUB ACTIONS and PDF HARD LOCK. No authorization to deploy inferred.

## SESSION RECOVERY

Check all artifacts with `sha256sum -c SHA256SUMS`. Recover the P1 bases at `ef76bbfa178715280b62acba45f8a87dd7f7bdc3`, then fetch `refs/heads/review/cw1-p2-vault-kms-web` and `refs/heads/review/cw1-p2-vault-kms-addon` from the corresponding source bundles. Alternatively apply each verified patch once to its base. The bundles are source deltas, without any signed or packaged Add-on.

Extract QA archive at the parent containing worktrees `web` and `addon`. In `qa/exact-rpc`, create relative symlinks `web -> ../../web` and `addon -> ../../addon`. Verify and unpack the A3 baseline from the previous evidence to `qa/exact-rpc/a3` before replaying the mixed stage test. `qa/exact-rpc/run-exact.sh broker` needs only PostgreSQL 17 (see script for executable tree) and Node 24. `qa/exact-rpc/run-exact.sh stage` replays legacy/mixed independently. Run `node qa/vault-login.cjs`, `node qa/kms-adapter.mjs`, and `python3 qa/browser-login.py --variant after --docs "$PWD/web/docs"` from the code worktree parent. No credentials from live environments are needed. First unfinished action is A8 sponsorship of the exact P1 target and verified device issuer / KMS integration for A3's independent QA.
