# A3 FINAL P0 QA — independent final candidate / TEST-NO-GO
2026-11-30. A8 handoff. Owner performs real Chrome acceptance. NO GITHUB ACTIONS / LOCAL BUILD ONLY. No production source changes, no deploy, no package, no CHECKPOINT edit, no product ref writes. No deferred A4/A6/A7 source or test patches applied.

## Exact inputs and recovery
Read A2-R5-FINAL, A5-WEB-LEAD-P0-CONFIRMED, CHECKPOINT, A3 R4 and historical A8/A5 RED register. ai-memory observed main 41adf689342af35c64d062b16c79d128fc66e6e9. Git local DNS failed; isolated Vercel sandbox (no ports, network GitHub-only for inputs, deny-all before execution). Node v24.22.3 (not earlier Node22); raw baseline independently reproduced.
- tax unified HEAD 81e775b03172e8a09bf5ca0b85ab60339a2a728d: 696/696 exact path, mode, size, Git blob, actual write-tree f1d7b71c0237604af6e6171ba8702ba45a2abf0b.
- Web main HEAD bcce8d96230339c79bdb331b2159a11cdb21eea6: 562/562, tree f0473aaef19787c88b167af04e640dd62af821f8.
- Web paired HEAD 346de5e3af530a48598fe2cc8361133d2b5f9e50: 567/567, tree 628469ae7986a85d0ab13a13247ad29029fafb92. Total pristine 1825/1825. Initial API tree lookup by commit returned commit as sha; corrected by querying exact expected tree IDs before byte verification. Full export, not history clone.
- A2-R5-cumulative.patch SHA256 d8cf43a14939c59998fb867a83638db4cd2615b8ab021e4da872ab10930a2eba PASS. Apply check then apply ONCE to pristine tax. Nine paths, 3 product and 6 test files; resulting full tree 12077e19020c74f87f983fcefd32065c8eaa775e; 702/702 files verified after tests, no extra files.
- A5-P0-Web-unified-confirmed.patch SHA256 6ca77cad403f0fc13ebc58cb1c7cad257b94536f0859f778707a1dcd12eaeda3 PASS. Apply check then apply ONCE to pristine Web main, 11 paths; full tree feb1e53cc29371b1d95d05d7c7001b1b5d9fb7f2, 562/562 verified after tests, no extra files.
- Product diff check against baseline trees PASS; initial diff against unborn HEAD wrongly treated whole tree as new and emitted old whitespace; corrected to baseline tree and staged exact patch paths. No source fix made. JS syntax checks for bg/license/relay/bridge/vault/web/customer PASS. Expected actual hashes bg 08c7fa64f793a4415babb40ce78cda77c843003c, license 687f0fa03a5861f5c3620aba312dcea9e66a1f93, relay 21c83f262ab16f70ad871bd460f70ef9294ad954, bridge 7cf8dbf593e95320f64644f0e7d5bf125cc4cc27, vault 4fddb20fb5802bbc8b8b00728fbe67d0494bbe9b, Web query-controls 16b91b541f4544a94bdf5b4d751dd50ee096f975.

## Independent original 52-file regression
Run list from pristine tax/tests recursively matching *.test.mjs|cjs|js, exactly 52 files, node --test --test-reporter=tap, AUTOTAX_WEB_ROOT points to respective full Web roots.
- pristine tax + paired Web: 61 PASS / 18 FAIL of 79.
- pristine tax + pristine main Web: 61 PASS / 18 FAIL of 79.
- final tax + final Web: 60 PASS / 19 FAIL of 79.
Zero skip/cancel/todo. Exact not-ok identities match historical register 18/18, all 18 retained; extracted normalized first test stack frame and error signature same 18/18 (not byte-identical full TAP). Zero recovered, ONE new vs pristine. Preserve each old red:
1. addon-frontend-css-extraction.test.mjs
2. Chrome Add-on has independent user-selected theme, not system-driven
3. source metadata does not claim published signed APK/CRX or proven PDF.zip
4. addon-auth-console-mst-v134.test.mjs
5. addon-console-signup-mst-v133.test.mjs
6. addon-persistent-login-unified-mst-v135.test.mjs
7. captcha-lazy-v130.test.mjs
8. fastboot-coalescing-v145.test.mjs
9. gdt-scan-throughput.test.mjs
10. nov-admin-mst-pdf.test.mjs
11. portal-username-fast-login-v136.test.mjs
12. pwa-install-v132.test.mjs
13. recent-mst-fastboot-v144.test.mjs
14. speed-cache-stream-worker.test.mjs
15. surface-parity-v131.test.mjs
16. team-mst-password-mode-v122.test.mjs
17. ui-v1120a.test.mjs
18. web-export-layout.test.mjs
New vs pristine: tests/auth/session-logout-fence.test.cjs line113, explicit Web login -> Add-on login Add-on, actual null expected fixture-token-B, previous two scenarios pass. Independent R4 comparison using A2-P0-combined.patch SHA256 f1f69426926f806c1f998cada9c0948ff9deee320acb976d9461b17ed36bd6f5 applied to pristine also reproduces same line113. Thus already present R4, not newly introduced by R5, but absolutely new vs pristine unified. Fixture uses bundled old bridge, not current actual A5. Do not waive; actual mixed-version acceptance needed.

## P0 safety results (overlap; do not sum as release coverage)
- Original A2 three P0 files, R4 39/42 -> R5 40/42. R5 original unit15/15, legacy9/11, durable16/16. Same two legacy restart reds: auth observed ordering survives worker restart (late vs fake-access); MST observed ordering survives worker restart (1234567891 vs 1234567890). Native unversioned stale same-owner refresh gate fixed vs R4.
- Native verify-fix + verify-aba-integration 22/22, actual product source + mocked worker/Chrome/HTTP/storage.
- Actual final A5 Web bridge/vault/choose + final A2 worker/relay/credential handler joint 11/11; 100 passive callbacks zero auth/MST/authority writes and credential calls; retry/dedup/CAS/one lost ACK/restart/ABA/logout epoch gates pass. Fixture log label still says R4; actual argument tax-final is R5.
- Confirmed Web frames 21/21; hydration24/24, MST22/22, A5 R2 35/35; A1 contract9/9, W1 28/28. Mocked.
- Legacy A1 FU4 exact three producer blobs (bridge ee7947724df3ccd82d4bd4d959b391af63f8ee75, vault 6b8760baa2dce4f271ee15c0c7136fefe8358904, query-controls 16b91b541f4544a94bdf5b4d751dd50ee096f975) + final A2: CORE9/9, credential request2/2, actual handler7/7. Old FU4 diagnostic CORE9/9, scheduling4/4, mocked request0/2 remains, actual handler not executed in that old fixture. Also ran legacy handler fixture directly against final versioned Web before restoring its correct FU4 inputs: handler2/7 (5 FAIL), retain as protocol/fixture mismatch diagnostic, do not count as release PASS or assume invalid without review. Proper final actual joint suite above passes.
- New A3 independent native boundary fixture (test-only, no product edit): 2/2 guard assertions. Double lost ACK: exactly two identical messages, one durable write, no false refresh success; after flushing delayed storage event panel converged canonical fresh-panel. Native logout CAS conflict with concurrent Web MST update: one logout request, conflict, no restamp, worker still signed in, local null and error "chưa lưu đăng xuất"; after delayed storage flush panel restored current session and error message cleared. Guard test PASS is NOT logout UX/global logout acceptance; failed user intent/residual safety UX needs Owner/A8 disposition. No automatic rebase approval.
- Real Chrome 171 planned cases not run in this turn. Real SDK/IDB/Web Locks/cross-process/trusted click, actual credential cache and mixed version must be verified. No P0 release approval.

## Packaging inputs — NOT a built package
Only after A8/Owner approves a TEST package, recover exact pristine tax unified and exact main Web, verify both patch hashes, apply once, compare resulting trees listed above. Zip contents of tax-final/official only (132 verified files, manifest.json at root). Existing manifest numeric version 1.3.0.28 / version_name 1.3.0.4.18; entire manifest unchanged, retain key, no bump, no signing/CRX/APK claim. Check file-by-file Git blob and SHA256 before packaging; calculate ZIP SHA256 and inventory separately. Web source tree as separate test input, not live deployment. Do not use tax/main or production Web as proof of final pair. Owner needs approved matching Web test environment compatible with externally_connectable, no production writes or browser-policy bypass. No TEST ZIP built or delivered.
Chrome risk-based checklist, all NOT_RUN:
1. Verify TEST ZIP SHA, unpacked official root, Chrome extension ID and version; record Web candidate tree/tag, browser version/profile, clean vs existing data. Confirm bridge actually connected, not old cached Web/SW.
2. Existing login Web -> Add-on, Add-on -> Web, both logout directions, stale callback after logout, explicit relogin same owner, different owner A->B->A; refresh token rotation with side panel and two Web tabs. Real old-bundled Web login line113 regression.
3. Restart MV3 worker between accepted action and late replay; equal/stale auth/MST, new epoch after logout/relogin; reject old owner/token/migration downgrade; no extra writes from 100 passive callbacks.
4. MST trusted mouse/keyboard selection, cancelled/untrusted/passive change, same MST failure retry, successful/in-flight dedup across tabs, dropped send/ACK/restart and two ACKs lost; verify actual credential cache read counts vs requests, no secrets logged.
5. Two native panels with Web Locks available/unavailable; concurrent token rotation, old HTTP response, explicit logout CAS conflict and storage flush. Confirm no UI falsely reports global logout; record restored session and retry/recovery.
6. Owner/account switch and logout during hydration or credential fetch/save, RLS fallback after final await, shared/denied/removed MST, TRACUU/free and paid quota, no stale cross-account rows/credentials; real SDK and IndexedDB/OPFS. Preserve legacy reds and all deferred release gates; record PASS/FAIL/NOT_RUN for each case, redacted screenshots/logs.
Stop on any cross-owner disclosure, stale session resurrection, unexpected credential retrieval or unconfirmed logout. A8 decides scope; no product code edit by A3.

## Evidence limitations
Actual raw TAP/logs and JSON inventories were generated, SHA256 archive evidence.tar.gz 6b178284ec4d930c5ed56150a7103647c3996b87bfd66b34e15b0aefe00382fc, Git blob 538e7514a573835afa3dafb370a4c450c848dcef (local only); extracted red-comparison.json SHA256 62b66a492a79cd2b5503e563ec56188af8c02ed17d89ae479c8922c96775d572; addon-test-input.json 95ced5658f8519b0e2e68565b289dcef28d51a80716d2c8029ab1080a24a06c5; web-test-input.json 6bc1f0589906691e7246b208a5b50fde077eb1df0a33cbff60710735e9a359cf; boundary fixture 9cc7d0d36cbea23f46bd2a54f5b8b4d33beff76da34c8fc88c24557ee467979b. Sandbox expired (410 sandbox_stopped) during raw evidence transfer; read tool truncated bytes and chunk transfer hit tool-call maximum. Archive/inventory bytes NOT durably published; checksums are observed local outputs, not verified remote files. This is an evidence-retention blocker; this handoff is a report of actual command results, not raw-log replacement. No claim of retained runnable workspace or package. Fresh replay from exact pinned sources is required for durable full logs. No processes running, no CI. A8 alone decides next action; keep TEST/NO-GO.
