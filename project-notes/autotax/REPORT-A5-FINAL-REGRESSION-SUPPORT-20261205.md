# REPORT A5 — FINAL REGRESSION SUPPORT — 2026-12-05

TO A8 (Leader), CODEX CW1 (sole product writer), A3 (independent QA). STATUS: A5 DIAGNOSTIC HANDOFF COMPLETE / STOP. Product release NOT PASS ALL; A3 VETO remains. No shared source changes, no P0 reopen, no build/deploy/merge, no GitHub Actions invoked, no Automation changes. No direct recipient ACK claimed.

## 1. Custody
AI Memory intake main 7a2cb7d295e3b7521332704fdcff0278764f525c. Current project AGENTS blob 600a5a1ca164b1b99c5030f99405b29304e37849; ACTIVE-TEAM 8ea9e98f190b14960ca6b3db021a5eb456861404; CHECKPOINT observed unchanged 56742379c00513ea8bd2a2a90bc12c351ef3a433. Relevant clauses inspected, not a fresh exhaustive root/project historical reread. Regression skill read (2249e9ca2b822d5c3c69f4756a812e41612a34e9). A3 report read: project-notes/autotax/REPORT-A3-INDEPENDENT-TECHNICAL-QA-20261205.md, blob 037a40ec50d5c93acf1fbb6a6eda0a4ff9bd0f7a; A3 11/11 integrity and 139/139 scoped groups not rerun. A3 15 raw FAIL inspection retained, not independently replayed by A3.

CW1 evidence eb61437fdcac4c0eb87cbbee11b48078c2187c32, project-notes/autotax/patches/cw1-p1p2-worker-20261205/.
Baseline commit 5eb6858b08e52f6ea3e3aa3f098460da2381ce33, tree 33c3f86de260686d2050da6772733015e10415bc.
Candidate commit 898917a86a603d1210e5bea322fd5b2894a4e82f, tree 833da57328797dbc529cb2cda1840232853868bd.
A3 verified bundle SHA256 220a532360718e7e52493c303d4b98f1a17ad8010a36846eab91311823b6551b; web.patch SHA256 7c845f2062e1229019dd056a2ce61c7ccbe175dbf7233033a4ffbcfee83b5a72 (blob 298b4b9265eac8a67bc6c6245924a6fe865c159f). Full product commits not directly accessible on remote. A5 reconstructed targeted file bytes via actual base and ordered patches, checking hunk preimages and Git blob SHA1; initial 3 replay mismatches caused by EOF newline were corrected using exact no-newline output. 13/13 targeted files matched expected blobs on both sides; no claim of native complete checkout or full tree verification.

Raw archive qa-evidence.tar.gz: 354915 bytes, independently recomputed SHA256 4f4b8de7edb704886302225b6bc7156f7dc8bf82997c3c550e3bb5829edefad1 MATCH; gzip/tar decoded to 1443840 bytes in isolated JS, SHA256 abc known-vector PASS.
- logs/web-gate-baseline.log: 58098 bytes; ad98dd0ce1d116d93a5c643eaabfdc0ad58c44a6b8718b10b548d3c0adb53ade; 159/144 PASS/15 FAIL.
- logs/web-gate-final.log: 60491 bytes; 8b8c2552860caa3e8c574b6df8f669ea0924de7b3785c34ce0fcfa60376d880f; 159/144 PASS/15 FAIL.
- logs/web-gate-inherited-pdf-policy.log: 65787 bytes; d80d6ecbbcfaf8d48e01869d3fb291ab627a10bccd8df2398fbeab18b54bd3ce; 159/137 PASS/22 FAIL; separate seven policy-related assertions preserved. Identical ordered 15 failing names and locations between baseline/final; not a waiver.

## 2. Exact source lock
Path | baseline Git blob | candidate Git blob
---|---|---
docs/web/web.js | 72a995c0b8389f3404732977e70d74d718bb716e | cb0198a5a524489d2402999bb47694f6f9394ab1
docs/web/hddt-api.js | 2f3fd77803183f5a7f2ea4e604302aa63c46235c | b6f05a0baa3187881e294a4dc52089c6ded28423
docs/customer.js | ede3ce9ebd678197af22faa946b342e0a525be8d | same
docs/web/cloud-xml-sync.js | 94b754a12593e9ab458416abee3a36968beaa461 | same
docs/web/theme-unified-v12.css | 93a1fd2651a249f50c6523eb2851c75753ee32a2 | same
docs/web/pdf-viewer-center-r45.css | 03b2051992bcf495a89efc6aaf6f86ffe4daaf8c | same
docs/web/pdf-preview-v120a.js | aaefc7c036d363d65c0b5cc9dadbeca44cffadfc | 4e4a058cf750eb49c0be33c691bb0c68e1b0ab38
docs/index.html | 0fe5b908c18cf3bec169c2016bcfc8f79148e168 | 339ddd4abe01da6c7fcf89b5f2058ff376da83e3
docs/lite/index.html | 40a6a38abce29018f97c365f9e06901d60c50ade | fcdd5f08db0cec7182c57f0456372c1d6eac6491
docs/sw.js | 988364e05b1fd3afd88af2a9ede1f1022a308078 | 26b2672fff09f8e6c0930e34daae29b2d7c883f8
docs/lite/sw.js | dea70b5a501209ebaa54b389a8cc81583f0f3333 | 0aa7bbdee77bf822a03e16e0d031561938f545cb
cloudflare/pages/cloud-xml-web.test.mjs | d61e69ec68ba5ff679ebd0d68414200accd13219 | same
cloudflare/pages/release-v1301.test.mjs | 8cd6a3c035160a78719eaf7b66254f24904b3c09 | same

Reconstruction base hddv c9086cfaaa6587132eddc7033b9851c745c2be52 (tree ec18e5a9082758edcd34a1bdee7d351698d8b206), ordered evidence patches under project-notes/autotax/patches/:
1. a1f39d601a687d7e84bb2595954624d77de90a89 / cw1-p1-integrated-source-20261203/web-integrated.patch → c447fb68386aa524a3a0bd7b9b4873401427cb0b.
2. ef76bbfa178715280b62acba45f8a87dd7f7bdc3 / cw1-p1-final-staging-preimage-20261204/web-integrated.patch → 3b62640afb75a20aea5631fb8b810d39fa1b361e.
3. 5a7e906ec1975594be80e87231195aab569db1be / cw1-p2-auto-vault-kms-20261204/web.patch → baseline.
4. eb61437fdcac4c0eb87cbbee11b48078c2187c32 / cw1-p1p2-worker-20261205/web.patch → candidate.
Never apply again to a tree already containing those changes.

## 3. Case classification (primary category; all 15 existed in baseline)
C = cloud-xml-web.test.mjs, R = release-v1301.test.mjs. Raw traces abbreviated; complete original logs above.

|ID|Test/ assertion line|Raw result|Primary classification and CW1 action|
|---|---|---|---|
|H01|C136/148 prime denial/errors/hash/identity|GET Tax vs GET|FUNCTIONAL baseline: cloud-first 503 wrongly contacts Tax. Fix policy branch, preserve every denial negative.|
|H02|C73/80 verified Cloud restore|GET Tax vs GET|HARNESS: fake parser lacks lines; fake fetch logs all calls as Tax including local XML reparse. Add real complete invoice fixture, separate XML/JSON HTTP from local parsing.|
|H03|C84/91 confirmed miss|GET Tax PUT Tax vs GET Tax PUT|HARNESS: same enrichment miscount. Retain exactly one provider XML request and upload.|
|H04|C94/102 never-enrolled|GET Tax Tax vs GET Tax|HARNESS: same enrichment; cover never-enrolled, staging denial, history and changed Tax session separately. No PUT for never-enrolled.|
|H05|C136/148 loadDetails denial/errors/hash/identity|GET Tax vs GET|FUNCTIONAL baseline: same 503 policy violation; broader device-first catch also swallows denial.|
|H06|C152/155 scoped local XML|Tax vs empty|HARNESS: incomplete XML fake calls enrichment. Complete local XML must avoid network.|
|H07|C160/164 account-selected Cloud priority|GET Tax vs GET|HARNESS: local reparse counted as network. Keep owner/current entitlement isolation; active GET, other owner no Cloud.|
|H08|C204/212 shared concurrent restore/miss|GET Tax PUT Tax vs GET Tax PUT|HARNESS: adapted concurrent exact caller gave GET Tax PUT, saved once, both versions. Keep pending-key owner/MST/epoch/identity isolation.|
|H09|C218/222 shared 503 then retry|GET Tax vs GET|FUNCTIONAL baseline: same cloud-first 503 bug. Correct retry after in-flight cleanup, no Tax on first failure.|
|H10|C390/400 coverage of granted personal MST|false vs true no Tax on covered MST|HARNESS: complete Cloud-hit fixture avoids Tax. Keep other purchased MST coverage and shared/ungranted negative controls.|
|H11|C420/434 cache keeps seq11|undefined vs kept object|HARNESS: kept fixture Uint8Array.of(1), missing lines and ManualXml equality stub. Use valid same-identity XML, compare real cache ordering and retained reference.|
|H12|C739/768 Cloud package cards|[] vs two offers|HARNESS: missing packageCard and DOM append; adapted actual helper renders 30/365 days and rejects stale MST callback.|
|H13|R18/23 sidebar actions/Lite logo|old download ID missing|BASELINE OPEN: old extensionHeaderDownloadBtn stale; manual theme still present. Lite sidebar logo href="/" conflicts with later assertion; no explicit current Owner authority found for waiving that navigation condition. Check actual intended behavior and current markup in browser before resolving.|
|H14|R37/40 PDF popup|missing inset:2px!important|STALE ASSERTION: geometry delegated to pdf-viewer-center-r45.css (5px gutter, desktop 75% rule), shared preview/export resolver; verify actual geometry, theme, one renderer and PDF bytes, not literal CSS or old caller.|
|H15|R55 SW cache naming|old v1301 regex|STALE ASSERTION: Root v316→v317, Lite v308→v309; test real cache activation/invalidation, offline reload and rollback on current revisions. Never restore old cache namespace for a green regex.|

Counts: 3 functional cases (one common root defect), 9 harness, 1 mixed baseline open, 2 stale assertions, 0 environment as evidenced root cause. Raw 15 remain red until corrected candidate + A3 independent QA. H13 remains unresolved; H14/H15 behavioral acceptance NOT_RUN.

## 4. Technical findings and narrow fix contract
Owner Cloud503 policy: project-notes/autotax/automation/CLOUD503-P0-POLICY-20261203.md blob ad893e26095ac0090201e0d1c9c9f605fd8b142c. Cloud-first 503/504/transport permits verified entitled local only; no Tax fallback. Device-first fallback requires independently current scope/authority, confirmed unambiguous local miss, valid Tax session and invoice identity; no Cloud writes; denial/rate/integrity/conflict/ambiguous/wrong owner must not fall through.
Exact candidate web.js syncCloudXml ~1454–1478: taxFirstXml() true means DEVICE-first, yet error handling throws in device-first and permits unavailable >=500 fallback to Tax in CLOUD-first. primeInvoiceXml outer catch and loadDetails ~1693–1699 broadly fall through device-first errors. CW1 narrow change: shared error classification with explicit allowlist and current-scope recheck; cloud-first unavailable return verified local or temporary unavailable without Tax; device-first only qualifying unavailable; fail closed 401/403/429/proxy404/hash/identity/conflict/stale context. No loosening assertion or authorization, no P0 scope expansion. Preserve local/Cloud write ordering and pending cleanup.

web.js needsOriginalEnrichment ~1632 and enrich ~1683–1688 pass localXml and localScope to HDDT. hddt-api.js fetchInvoiceRemote ~961–981 reparses existing local XML; verified lines/metadataOnly avoid downloading XML again, incomplete may legitimately need JSON detail. C fixture line15 has minimal XML with no invoice lines, line58 logs every fake HDDT.fetchInvoice call as Tax. Separate local parsing, XML HTTP, JSON HTTP, and explicit upload. Test both complete and incomplete XML, exact-byte checks via real ManualXml interface, denied/stale negative controls. H11 use valid XML with kept seq11 vs incoming seq10; retain compare/integrity logic. 
customer.js packageCard ~440–448, refreshCloudOffers ~610–681, offers.append(packageCard(...).card) ~650–651. Fixture lacks helper/append. Raw synthetic: 2 requests, stale0, current [], error shown. Adapted actual helper with mock DOM: 2 requests, stale0, current 2 cards (30 days 10000, 365 days 79000), status hidden, old card after MST switch causes 0 buys. No shared source change.
H13 exact final root theme id at ~306 and Lite ~390; Lite sidebar brand link href="/" ~363; top logo ~443 no href. Newer Settings submenu commit c429b673d47ffa34f603fd96983b350969874b1d and manual theme v15 7ebb1b8320fa9c344048ee2a7aaf283f2e466449 explain stale structure, do not establish permission to waive sidebar link. A8 resolve intent if needed.
H14 geometry change commit 393aa4232acd3767907ef9eb2822c16534416f21 and d4e663d830f5c7e403444270ef6bafe77c2724bf. A7 shared viewer handoff REPORT-A7-UNIFIED-VIEWER-CLEANUP-20261204.md blob 042fbbbf6246f0919e66825dfc917a1cccdca70f. Keep canonical shared renderedPdf flow and hard lock. H15 current revision 20261204-p1p2-final1; both SW delete only old matching cache prefixes; activation claims clients. Behavioral tests must check real update/rollback.

## 5. Reproducers (no full suite rerun)
On exact CW1 recovered checkout, verify HEAD and tree, git hash-object the files above. Preserve raw test files unchanged:
```sh
git rev-parse HEAD HEAD^{tree}
node --test cloudflare/pages/cloud-xml-web.test.mjs cloudflare/pages/release-v1301.test.mjs
```
For H01–H12 run C only; for H13–H15 run R only; use --test-name-pattern with exact name from raw log when isolating a single case. Run original assertion then a separate diagnostic fixture, never overwrite raw outcome. Full suite and real browser NOT_RUN by A5. No duplicate A3 139/139 groups.

Actual isolated V8 diagnostic runs (exact reconstructed caller slices, synthetic XML/Cloud/Tax/DOM; not real HTTP/provider/browser):
- Complete XML Cloud hit GET; confirmed miss GET Tax PUT; never-enrolled GET Tax (no PUT); local complete []; active selected GET, other owner []; granted coverage GET, shared/ungranted Tax only; retained seq11 object identity preserved. Mock results not substitute for actual cache or entitlement integration.
- Owner change GET, 0 saves. Cloud-first 401/403/429/proxy404/integrity/conflict GET only. Device-first loadDetails for those six error classes GET Tax + 1 local save each. Separate negative controls, do not add them to 15 count.
- Initial diagnostic H01/H08/H09 had incomplete ManualXml.diagnostic mock (TypeError); corrected fixture diagnostic:()=>null, markFailure:()=>null, matches/equalBytes synthetic; rerun outcomes below on BOTH baseline and candidate.
  H01: prime cloud-first 503, local miss → GET Tax, saved 0 (policy FAIL).
  H08: concurrent prime + load cloud-first confirmed miss → GET Tax PUT, saved 1 (single-flight mock PASS).
  H09: concurrent prime + load cloud-first 503 → GET Tax, saved 0 (policy FAIL). Explicit diagnostic retry cleared in-memory details only and changed mock Cloud to hit → cumulative GET Tax GET, saved 1; retry cleanup demonstrated, first failure NOT waived.
  Extra control: prime device-first 403 → GET Tax, saved 1 (policy FAIL).
- Reproduce adapted fixture by extracting exact web.js slice from const pendingDetails= to async function saveFile(, instantiate isolated context with fixture owner/MST/current epoch, Cloud active/staging, document cloud-first meta present for cloud-first and absent for device-first; local lookup state missing, current synthetic Tax session; Cloud restore records GET and returns null (confirmed miss), valid same-identity XML (hit), or throws with xmlState cloud_unavailable/status 503 or cloud_denied/status 403; fake HDDT fetch logs Tax only for actual simulated network, returns localXml directly when provided; cache save records calls; Cloud upload records PUT. Invoke primeInvoiceXml([row],scope) and/or loadDetails([row],{quiet:true}); H08/H09 concurrent Promise.all. For H09 explicitly clear detail memory and switch mock to hit for retry. Do not use fake matches for real acceptance.

## 6. Disposition
A5 diagnostic classification 15/15, one case H13 open pending authority/behavior, three functional red cases remain; no new product patch/commit/build/deploy. A5 STOP. CW1 implement narrow authorized policy correction and test-fixture updates, preserve raw log, do not overwrite unrelated accepted P0/shared files. A3 independently validate exact candidate including denial/identity/owner negatives, actual cache/parser/network accounting, H13 UI, H14 geometry/renderer and H15 SW behavior; A8 decide H13 intended navigation if unclear and release only with required independent evidence. Published to AI Memory for A8/CW1/A3; no direct ACK.
