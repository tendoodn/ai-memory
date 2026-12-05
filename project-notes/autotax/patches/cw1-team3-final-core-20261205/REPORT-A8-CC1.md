# REPORT A8 + CC1 · TEAM3 Core · 05-12-2026

CW1 core increment verified on the exact `915ae021` pair. A8 UI stays in A8 custody. **TEST-NO-GO**. Dispatch `98b3bb2a3c9d7f99685be5fd7e2d7ba42ecc20e8`, CC1 SQL final `66f65e5fc8a650023777d20ba6d35ef6dbc49f82`, prior independent review `269222ff9564fbdb0622ff176df5046123f6a755`. Exact commits, trees and parents in `TREES.tsv`.

## RED disposition

| RED | Before | Verified state |
|---|---|---|
| WebAuthn activation marker | Present in previous production-mode build | **PASS** production-mode output omits the marker and rejects QA opt-in. Staging QA flag generates Root/Lite markers. Source UI/shared HTML remains byte-identical. |
| Broker harness abort built-ins | CC1 used runtime shims | **PASS 13/13** on isolated PG17 and native Node abort primitives. The harness patch injects its host's AbortController, AbortSignal and DOMException into its own VM context. Auth and proof grants in this older harness are synthetic. |
| Legacy REST writer | Web and Add-on had direct REST write fallbacks | **PASS 6/6** scoped dispatch tests. Mutations now require the existing fenced V2 RPC. Legacy ciphertext reads and local recovery remain. Remote sync writes fail closed until V2 and writer-fence prerequisites are ready. |
| Worker and ceremony interoperability | CC1 tested issuer with an assertion stub | **PASS 2/2 target fixtures** for native Chromium WebAuthn with a virtual authenticator, pinned SimpleWebAuthn verification, exact Worker/issuer/broker and CC1 PostgreSQL store. Enrollment and Auth/PostgREST transport are fixtures. Separate signed scoped JWT identity is used for the ceremony SQL role. |
| Failed pre-consume proof | Unused tickets persist until expiry | **PASS 3/3** targeted discard/identity tests with mock store. Current CC1 SQL has six ops. Full discard **BLOCKED** pending a binding-scoped atomic `discard` with no counter update. Keep the flag unset. Rejected proofs issue no grant and unused tickets expire. |
| RED-SEC-V211 | CC1 reported on an older staging preimage | **PASS catalog-only** on the full r2/CC1 staging fixture, with anon and authenticated EXECUTE false and service_role true. A8's latest readback also reports narrowed ACLs. Any additional ACL patch must match the intended preimage. No historical reproduction was needed. |

## Independent results

- CC1 final intake SHA256 **78/78**. Independent replay **104/104** PostgreSQL ceremony checks, including concurrency, revocation, epoch, rollback and issuer integration. The test adapter changes socket/platform handling. Issuer cases in that suite use the CC1 assertion stub. The separate 2/2 native WebAuthn fixture exercise uses actual WebAuthn assertions and exact SQL.
- Existing issuer tests **4/4**. Runtime workerd smoke **1/1** plus local bundle. Scoped recovery browser fixture **13/13** and extension-transport mock **5/5**. Real AAL2, real issuer/JWT target trust, enrollment policy and installed MV3/PWA lifecycle remain open. Chromium environment enforces an extension installation blocklist.
- Focused P0 login/refresh/stale-callback **4/4**, paired logout/cross-account **3/3**, using Chromium with synthetic Auth and adapted extension messaging. Existing P0 auth source, prior Web 167/167 and Cloud/XML 75/75 retained.
- Targeted XML VM regression **6/6**, real Chromium XML parse and IndexedDB **1/1**. Root/Lite service-worker update, old tab, offline assets and rollback **2/2** on the isolated A8 cache-hunk overlay. Previous harness assumptions about cache names and loading the Add-on transport slice were corrected in the QA copies.
- Local Pages builds **342 files** per mode. Add-on manifest check-only **134 files**, Manifest V3 1.3.0.28 and Extension ID `mkiaplokedmdchiblhfgjgopbfnibhij`. Product patches replay from exact parents into matching trees.

## A8 UI custody and legal ordering

Both attached ZIPs matched the reported SHA256 and CRC. Verified all six R2 postimages, cumulative/incremental patch hashes and manifest equality. Existing A8 Web/Add-on patches pass a dry-run on the core pair. No A8 patch or Add-on ZIP was substituted into the Git source. No shared UI files were changed in the commits. `A8-shared-preimages.tsv` and the two A8 cache revision patches identify shared hunk locations. If the A8 UI or legal cache version is already selected, merge the reference change into that one namespace. Keep A8's side panel/window behavior, theme, datepicker and hover bytes.

CC1 rebased legal patches passed forward context checks on both core trees. Integration remains gated on CC1 backend deployment readiness, checkout quote/confirm + consent, real authorization and paired rollback. A6 legal documents remain in review scope. CC1 owns backend and SQL; A8 owns UI integration and the final ZIP.

## CC1 and A8 release blockers

- **CC1** provides the atomic discard SQL contract. Static review also found that `05` captures its expiry clock before waiting on the owner lock. Refresh the time used in under-lock expiry decisions and test a queued operation across expiry. The broker has its separate live check. CW1 did not edit SQL.
- **CC1/A8** complete a data-preserving operational rollback. Running the provided destructive rollback on the isolated populated fixture removed credential enrollment while leaving the broker envelope. Restore/re-forward produced zero registered credentials. Until an approved backup/restore or operational stop preserves registrations, use neither destructive rollback after real enrollment nor a final release.
- **CC1** reviews this new pair. **A8** integrates shared cache hunks, consumes the pending legal gate and verifies actual permitted Chrome MV3 tab switching, installed PWA, genuine trust/enrollment, real target JWT/AAL2 and Workers Free budgets. Quota/Trial/TRUNCATE r2 results from `269222ff` carry forward for unchanged preimages; the 05 role and rollback were checked separately.
- Product patches exclude SQL, UI and PIN. PDF renderer, Excel, Logo V13, manifest and extension ID remain at the pinned parent bytes. No live SQL, merge, deploy, automation or final ZIP. FREE ONLY / LOCAL BUILD ONLY / NO GITHUB ACTIONS / TEST-NO-GO.
