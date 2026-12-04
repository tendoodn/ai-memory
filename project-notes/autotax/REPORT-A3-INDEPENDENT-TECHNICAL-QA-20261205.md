# REPORT A8 + CODEX CW1 + SESSION RECOVERY — A3 independent technical QA — 2026-12-05 ICT

Owner assignment: A8 sole leader; CW1 integration writer; A3 independent VETO; A5 read-only regression support. AUTOMATION OFF / NO GITHUB ACTIONS / no production or product mutation. Latest A8 dispatch read: 97b2e56cd24d991f9362b1a4421e681cdc94b372 (observed main); previous 4c99e69d48fe07dfcfb3f423e1c5cd276a92d221. Current project AGENTS blob 600a5a1ca164b1b99c5030f99405b29304e37849. CW1 handoff eb61437fdcac4c0eb87cbbee11b48078c2187c32. Full handoff report, recovery, inventory and hashes read; root policy and historical files not exhaustively reread.

## Custody
Web 898917a86a603d1210e5bea322fd5b2894a4e82f / tree 833da57328797dbc529cb2cda1840232853868bd / parent 5eb6858b08e52f6ea3e3aa3f098460da2381ce33.
Add-on 66e9c21c60a1f7f4123fcc7466bb94264937a607 / tree a6e4d2e782d2febb8693c9ffd32de23142ec0a7e / parent a6cfb211c6866eec4ccbb217ea1c82d46dc6ec46.
Packager f6c58e4951ca32b0108e9a80bcc878e3f0b8398a / tree 35e823148d9614bc4d75e4a84ad83979673165c7 / parent 517bb0df5ccbec333bdb17c1c892dc2c6da50b4d.
Independently recomputed 11/11 SHA256 from connector raw bytes; pack decompression 77/42/5 objects; all 3 commit SHA1/tree pointers/trailers MATCH. QA tar decompressed 191 entries; raw baseline/final writer logs checked. Complete parent-dependent checkout/tree closure NOT_RUN; candidate product SHA fetches returned 422. No claim of native git bundle verify or full checkout.

## Actual local tests
Node22.16.0, Chromium144.0.7559.96. 139/139 scoped groups: Worker 18/18 (real AES-GCM/RSA/ECDSA, simulated Auth/DB/issuer/transport), Excel 39/39, Web quick 8/8, bulk 35/35, Add-on grant 7/7, A2 adapter 32/32 synthetic. Four Worker module blobs exactly match postimage. Six A4 modules independently git-hashed to exact final postimages. Replay quick fixture query-controls replaced by exact final module; bulk harness blocks network; adapter uses exact final verifier. Assertions unchanged. Original three input archives internal 64/64 hash checks. Standalone license differs from final; Trial not executed. Stateles verifier repeated grant observation is NOT DB consume replay PASS. No real SQL/runtime/issuer inference.
Manifest exact 34ff2b4974887b7dfa142173b8829f21512c6567; ID mkiaplokedmdchiblhfgjgopbfnibhij; CSP/domain unchanged; 15 new Mini WAR paths confined to Tax origin. Version 1.3.0.28 / display 1.3.0.4.18. Actual Web PDF renderer reconstructed using 17 verified hunks: SHA256 58e955fa984374a8c5ac905594f1bca32c8f7b1c401e7a59171101e3511e1f75 matches lock. Add-on diff points to same renderer blob 90fefc9287c6b04215592f8df8dfb0a2a55b9e70, not independently reconstructed. 15/15 vendor file hashes computed from Add-on patch match packager pins. Full packager check-only and asset references NOT_RUN. Three tiers active; issuer deferred. No actual PDF.zip acceptance.

## SQL target — READ ONLY observation
Both PostgreSQL17.11, transaction_read_only on. Staging V2 3/3 MD5 match (6a8395aa90fb51abec901668806fad65 / e65e2e82f43b7914996a4b0a5442e838 / e64d995037a7dbdc86cf2b76d926e0af), guard O, epoch present; no new fence, broker role/envelope/challenge; no V129 found under queried names. Production V2/guard/epoch/fence/broker absent; legacy identity present; V129 function MD5 2e5b67e500b3ff1135f96f3fed07e068. Trial fingerprints staging 652c2bb968db650cf4bfdd663b5856c2, production f0640cc09f925b029db396c40719de6e. No data mutation. A4/CW1/A8 prerequisite and migration rehearsal; quota, isolated PostgreSQL, workerd, real issuer, scoped JWT, grants/rollback/concurrency and Cloudflare Free CPU NOT_RUN by A3. Local pg/workerd absent; network download blocked. Review concern for stale session after broker lock wait requires negative test, not confirmed RED.

## Historical 15 FAIL — CW1 raw logs, OPEN; no blanket baseline waiver
Repro on exact restored Web: node --test cloudflare/pages/cloud-xml-web.test.mjs cloudflare/pages/release-v1301.test.mjs. Not independently replayed this turn. Baseline test blob d61e69ec68ba5ff679ebd0d68414200accd13219 and release blob 8cd6a3c035160a78719eaf7b66254f24904b3c09. A3 inspected source/diffs and raw assertions. CW1 to fix confirmed bugs, A5 read-only compare fixture/contract, A3 retest.
- H01 cloud-xml-web:136 primeInvoiceXml denial/errors GET vs GET Tax: isolate verified 503 read-only fallback from denial/integrity/owner change.
- H02 :73 loadDetails Cloud XML GET vs GET Tax: real complete XML vs incomplete, distinguish detail enrichment.
- H03 :84 confirmed miss GET Tax PUT contract failed: count one XML fetch/upload; isolate detail.
- H04 :94 never enrolled GET Tax vs GET Tax Tax: separate detail and XML; no Cloud upload for ineligible.
- H05 :136 loadDetails denial GET vs GET Tax: separate 503 from denial, prevent stale write.
- H06 :152 local cached [] vs Tax: complete XML network-free.
- H07 :160 account-selected priority GET vs GET Tax: owner scope, complete XML.
- H08 :204 shared miss single-flight GET Tax PUT contract failed: one XML fetch/upload.
- H09 :218 shared failed lookup retry GET vs GET Tax: safe retry and no duplicate XML.
- H10 :390 package coverage assertion false: personal granted MST vs shared/ungranted/no package.
- H11 :420 foreground ordering undefined instead of kept seq11: real saveXml ordering, reject bad headers, valid fixture.
- H12 :739 purchase panel MST switch [] vs two offers: customer.js selector/event/schema and stale response.
- H13 release-v1301:18 sidebar order/Lite logo: compare approved markup and browser behavior.
- H14 :37 missing inset:2px!important: computed popup margin/viewport/theme, renderer lock separately.
- H15 :55 v1301 literal vs new v317: stale assertion literal identified, real SW update/cache/offline still unverified.
Fixture HDDT.fetchInvoice always records Tax; current loadDetails may call enrichment with verified localXml; actual HDDT reparse can return locally. Need real module test, not suppress assertions. H01/H05/H09 policy branches also require explicit negative controls. H12–14 unresolved. 15/15 raw failures remain open pending classification and replay; no new confirmed functional RED claim.

## Gate disposition
SOURCE_QA PARTIAL/HOLD: complete checkout, isolated SQL, full final Auth P0/owner/cache/offline/quota/Trial/XML/HTML/PDF/UI/Mini/floating/themes and packager checks outstanding. P0 Owner acceptance retained, not final paired regression PASS. ARTIFACT_QA NOT_RUN (no authorized final test package). OWNER_RUNTIME_QA OWNER_RUNTIME_PENDING: actual physical MV3 and real invoices only; do not use absence of devices as source QA blocker or send technical tasks to Owner. A8 alone locks and authorizes offline TEST. A3 VETO remains; NO RELEASE. A4/CW1/A8 own target and issuer blockers. A5 diagnostic support requested via this durable report, not direct ACK.

## Evidence + recovery
Library /AutoTax/A3-INDEPENDENT-TECHNICAL-QA-20261205.zip; file_0000000063d88209b356203f51e056c2; 127465 bytes; SHA256 f3ede2d9830d8610414a103817bf0674f928348577b7c7bc2222277831d0b4ea; ZIP CRC PASS, 46/46 inner SHA256 PASS; Library raw re-materialized byte-identical. Contains actual A3 harness, scoped module snapshots, raw local logs, manifest receipt, ledger, replay instructions. Not product artifact.
Recover exact parent chain from CW1 5a7e906ec1975594be80e87231195aab569db1be and eb61437f, verify bundles and complete tree; use same approved isolated environment to replay SQL/workerd, run 15 RED with real contracts and full paired regressions, then exact packager check-only. CW1 reports actual logs/patch/SHA, A3 independently validates changed scope. No reopen unrelated accepted work, no prototype parallel writer. A8 decides after technical evidence; physical Owner test later. No automation, deployment, SQL mutation, product commits or build performed this turn. Report only.
