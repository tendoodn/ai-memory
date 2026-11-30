# Latest AutoTax checkpoint — 2026-11-29
Read [latest local recovery handoff](SESSION-HANDOFF-20261129-LOCAL-RECOVERY.md), [prior consolidated handoff](SESSION-HANDOFF-20261129-LATEST.md), [unified Add-on implementation](UNIFIED-ADDON-EXCEL46-TENDOO-20261129.md), [AGENTS policy](AGENTS.md).
Web main / verified Cloudflare production: 271bc769427cc624b9463da6420ba9197845ff14, deployment 720ac620-577c-4608-96fc-5687415d0c66 success.
Add-on main unchanged from prior checkpoint: 517bb0df5ccbec333bdb17c1c892dc2c6da50b4d. Latest candidate: 0b228e1c211d965ef7f11f27070212c0e68f642b, fix/unified-addon-excel46-20261129, TEST/NO-GO.
Official source reconstructed 132/132 locally, exact tree match, 90 JS syntax PASS, Cloud rights fix 5/5, focused suite 7/7, actual synthetic XLSX Web/Add-on equal 46/62. Historical test results 3/13 PASS; not full suite. DNS still blocked but source transfer solved. Packaging preflight version metadata stale. No ZIP/CRX or official release. Real Tendoo/mobile/Cloud/PDF.zip/final XLSX template acceptance pending. No GitHub Actions.

## Owner-approved PDF layout handoff (2026-11-29)
Read [9 bilingual layouts — resources, hashes, next-agent prompt](PDF-9-LAYOUTS-BILINGUAL-APPROVED-20261129.md). Layout approved; Web-base patch and 9 PDFs saved on owner Drive, CRC and all 9 PDF hashes verified. Candidate renderer is opt-in (referenceLayout), not yet integrated in Add-on/Web callers; receipt schema/JSON detail and full regression pending. Continue latest active candidate without resetting to the checkpoint SHA above; no Web or Add-on source commit or production change in this handoff. TEST/NO-GO release; no GitHub Actions.

## Superseding candidate checkpoint — bilingual PDF local integration
Latest Add-on candidate: ed6ae1bae9fac5d0cd8501fe08fef0523e105de0 on fix/unified-addon-excel46-20261129. Read [SESSION-HANDOFF-20261129-PDF-BILINGUAL-INTEGRATION.md](SESSION-HANDOFF-20261129-PDF-BILINGUAL-INTEGRATION.md). 8/9 XML layouts locally rendered; receipt schema and Web/Lite parity pending. Historical regression 10/13 PASS; focused Cloud 5/5; combined 15/18 PASS. QA unsigned ZIP in private staging. TEST/NO-GO official, no GitHub Actions, no deploy.

## Superseding checkpoint — scoped regression follow-up
Latest candidate 01a4eb0b2549d08713d43f7ebac2b5f27a95ded4 on fix/unified-addon-excel46-20261129; official subtree unchanged 1f1ed13f91aadfe2e827a5f3c131be0079f4e231. Only three named test files changed; 22/22 PASS across 11 recovered JS test files, full repo suite and real acceptance pending. Existing ZIP unchanged. Read [SESSION-HANDOFF-20261129-REGRESSION-FOLLOWUP.md](SESSION-HANDOFF-20261129-REGRESSION-FOLLOWUP.md). TEST/NO-GO. Follow root .cursorrules. NO GITHUB ACTIONS.

## Superseding QA checkpoint — expanded regression inventory
Candidate remains 01a4eb0b2549d08713d43f7ebac2b5f27a95ded4; official subtree unchanged. All 52 tests/ JS files executed, 39/72 PASS, 33 FAIL; other scoped results remain in prior receipts. 14/14 packager fixtures; Android isolated 4/4; historical Web/Lite 1/4; synthetic PDF renderer exit 0/16 PDFs. SQL/full real acceptance pending. No code/test changes. Read [SESSION-HANDOFF-20261129-EXPANDED-REGRESSION.md](SESSION-HANDOFF-20261129-EXPANDED-REGRESSION.md). TEST/NO-GO. Follow .cursorrules. NO GITHUB ACTIONS.

## Owner clarification — PDF dựng không cần verify chữ ký
Áp dụng quy tắc cố định trong AGENTS.md và PDF-9-LAYOUTS-BILINGUAL-APPROVED-20261129.md: tick xanh/Signature valid theo mẫu đã duyệt không phụ thuộc verify; giữ nguyên cảnh báo đỏ. Test verified-only cũ cần cập nhật theo phạm vi được giao, không coi là lỗi nghiệp vụ. Chỉ cập nhật tài liệu, không sửa renderer/test, không chạy lại QA. Candidate vẫn 01a4eb0b2549d08713d43f7ebac2b5f27a95ded4, TEST/NO-GO. NO GITHUB ACTIONS.

## Superseding candidate — permanent PDF signature policy
Candidate fd262dafb65bfa31cd10f1655ff2c63d5f3ad859, same branch. Two renderer files only changed; AI verify gate removed, actual XML signer CN/O then seller name, actual signing date. Local mapping 12/12 and PDF/PNG 10/10 PASS. Read [SESSION-HANDOFF-20261129-PDF-SIGNATURE-POLICY.md](SESSION-HANDOFF-20261129-PDF-SIGNATURE-POLICY.md). Prior ZIP not rebuilt. TEST/NO-GO. NO GITHUB ACTIONS.

## Separate performance P0 candidate — 2026-11-29
Read [SESSION-HANDOFF-20261129-PERF-P0.md](SESSION-HANDOFF-20261129-PERF-P0.md) before packaging or further performance work. Web `fix/perf-mst-loop-20261129` 5910792ed90b379996f14d560b1f845a76f15296; unified Add-on P0 branch of same name 195a333c92964d6584cf44a903ea2dcb5c8b662c (based on fd262dafb65bfa31cd10f1655ff2c63d5f3ad859). Local scoped VM harness 12/12 PASS, committed blocks readback matched; full browser/build/real acceptance pending, direct Git DNS blocked. Separate P0 candidate only, not production or official release. Preserve newer unified candidate work and cherry-pick P0 if needed. P1–P3 remain pending. NO GITHUB ACTIONS / LOCAL BUILD ONLY.

## Superseding candidate — DER metadata only / packaging paused
Candidate 5595203c2128674bf8cd50f8671086b33d444066, same branch. Two renderer files only, bounded DER CN/O fallback. 24/24 local PDF mapping PASS. No build/package until owner optimization prompt. Read [SESSION-HANDOFF-20261129-PDF-DER-METADATA.md](SESSION-HANDOFF-20261129-PDF-DER-METADATA.md). TEST/NO-GO. NO GITHUB ACTIONS.

## Unified Add-on P0 integration — 2026-11-29
Latest unified branch `fix/unified-addon-excel46-20261129` at `e2b74bf80c5a70a2072c4d403fcac889a1d53589`, parent `5595203c2128674bf8cd50f8671086b33d444066`; P0 integrated only two MST files, preserving latest DER/PDF/Excel work. Official subtree `ee6973396f2fd36d25f144021c531557c3634330`. Verified 132/132 source blobs; P0 VM 12/12 and local packager preflight PASS (130 eligible files); comparative JS suite 39/72 pass, same 33 failures before/after, Python PDF fixture fails same assertion both sides; extension serviceworker unavailable in Chromium sandbox. TEST / NO-GO; no ZIP/CRX or production deployment. See [SESSION-HANDOFF-20261129-PERF-P0-INTEGRATED.md](SESSION-HANDOFF-20261129-PERF-P0-INTEGRATED.md) for evidence and next-agent prompt. Paired Web P0 `5910792ed90b379996f14d560b1f845a76f15296` remains undeployed. NO GITHUB ACTIONS / LOCAL BUILD ONLY.

## Superseding candidate — Vietnamese receipt / red palette / PDF parity
Unified Add-on 10b9c15894359843cdd29de66016178367c833be, preserves concurrent P0 e2b74bf8 and DER. Web separate branch fix/pdf-receipt-parity-20261129 fa759da9649a26ab157f134e597e34adf7e553c7; main unchanged. Scoped 9/9 PDF parity, 18/18 parser, 4/4 PDF tests; 42/72 expanded JS on local pre-P0 base plus scoped changes, 30 remain. Read [SESSION-HANDOFF-20261129-PDF-RECEIPT-PARITY.md](SESSION-HANDOFF-20261129-PDF-RECEIPT-PARITY.md). Owner pauses build/package. TEST/NO-GO. NO GITHUB ACTIONS.

## Unified regression follow-up — 2026-11-29
Verified unified HEAD `b4e4a4db568cf413dfb4de45c84c3b1456383f64`, parent `10b9c15894359843cdd29de66016178367c833be`, same branch. Five test-only changes, official subtree unchanged `8f78a1bdc46f6ba92562893dac1655cb8a03c6a1`. Exact latest baseline 42/72; revised 47/72 PASS, 25 remain. Read [SESSION-HANDOFF-20261129-P0-REGRESSION-47.md](SESSION-HANDOFF-20261129-P0-REGRESSION-47.md). P0 real Chrome/operational acceptance pending, P1 not started. Unslop optional P2 design audit only, not installed/applied. TEST/NO-GO; no ZIP/CRX, deploy or GitHub Actions.

## Consolidated Web PDF/P0 and regression follow-up
Unified Add-on 3a4bce49fc7e7614adffb67f2e47e1213d1ccd64, official unchanged, preserves concurrent b4e4a4db fixes. Exact final local JS 47/72 PASS, 25 fail, no skips. Combined Web PDF+P0 branch fix/pdf-receipt-parity-20261129 be9b605866eb186c1609b94dc211bd840b5abf1b; 9/9 byte-identical PDF renderer parity, 17 synthetic outputs; no full site/real browser acceptance. Main unchanged. Read [SESSION-HANDOFF-20261129-PDF-P0-CONSOLIDATED.md](SESSION-HANDOFF-20261129-PDF-P0-CONSOLIDATED.md). Build paused, TEST/NO-GO, NO GITHUB ACTIONS.

## Unified regression continuation — 2026-11-29
Unified Add-on `ab1a1e7d134c5c049922365e26cb9a29763e9c51`, parent `3a4bce49fc7e7614adffb67f2e47e1213d1ccd64`; three test-only changes, official unchanged `8f78a1bdc46f6ba92562893dac1655cb8a03c6a1`. Local 50/72 PASS, 22 FAIL, 0 skipped; P0 VM 12/12. Paired Web consolidated `be9b605866eb186c1609b94dc211bd840b5abf1b`, confirmed bridge and cache refs; 5/5 synthetic actual ZIP writer tests, no real invoice PDF.zip acceptance. See [SESSION-HANDOFF-20261129-P0-REGRESSION-50.md](SESSION-HANDOFF-20261129-P0-REGRESSION-50.md) for exact receipts, 22 failure classifications and next prompt. Chromium timed out; real P0 acceptance pending, P1 not started. TEST/NO-GO; no product code change, no package, no deploy, NO GITHUB ACTIONS.

## Owner-approved A/B roadmap — source-level only
Read [PARALLEL-AB-DEVELOPMENT-20261129.md](PARALLEL-AB-DEVELOPMENT-20261129.md) for the new parallel development prompt. Verified Add-on baseline ab1a1e7d134c5c049922365e26cb9a29763e9c51, paired Web be9b605866eb186c1609b94dc211bd840b5abf1b. Last actual regression 50/72, 22 remain; P0 real acceptance pending. A stable, B optimized, compare per module then integrate one official/ candidate. No app branch created or modified in this documentation session; no test rerun/build/deploy. Build pause remains. TEST/NO-GO. NO GITHUB ACTIONS.

## A/B initialized — baseline only
Both tax dev/ab-stable-20261129 and dev/ab-optimized-20261129 created at ab1a1e7d134c5c049922365e26cb9a29763e9c51. Exact recovered official 132/132 and tests 53/53 each; A/B both 50/72 PASS, same 22 failures. Web be9b6058 kept local only (Cloudflare auto-preview all branches); partial 11 exact files each. No implementation change, no build/deploy. Read [SESSION-HANDOFF-20261129-AB-BASELINE.md](SESSION-HANDOFF-20261129-AB-BASELINE.md). TEST/NO-GO, NO GITHUB ACTIONS.

## A/B consent regression — A 51/72
A bee3928e638686fac7af01eb361047fbdd246495, one test only, official unchanged; 51/72 PASS, 21 FAIL. B unchanged ab1a1e7d134c5c049922365e26cb9a29763e9c51, new A test also passes against B, no optimization gain. Mock explicit unchecked new MST registration calls twice; investigate P1 only after real P0. Read [SESSION-HANDOFF-20261129-AB-CONSENT.md](SESSION-HANDOFF-20261129-AB-CONSENT.md). Scope closed. No build/deploy. TEST/NO-GO; NO GITHUB ACTIONS.

## A/B stable regression — A 52/72
A `50ecd6040856ac5797adfb44d7029f7d19617838`, preserves concurrent consent test at bee3928e; only issuer bridge regression test changed, official unchanged `8f78a1bdc46f6ba92562893dac1655cb8a03c6a1`. Local 52/72 PASS, 20 FAIL, 0 skipped using verified paired Web via AUTOTAX_WEB_ROOT; P0 VM 12/12. Browser explicitly ERR_BLOCKED_BY_ADMINISTRATOR for extension management and local fixture origin; no bypass. See [SESSION-HANDOFF-20261129-AB-REGRESSION-52.md](SESSION-HANDOFF-20261129-AB-REGRESSION-52.md). B/unified not modified by this session. P0 acceptance pending; P1–P3 not implemented. TEST/NO-GO, no package/deploy, NO GITHUB ACTIONS.

## Owner PDF-only production priority — BLOCKED / NO-GO
Owner requested production rollout of approved PDF layouts before P0–P3. Isolated candidate `fa759da9649a26ab157f134e597e34adf7e553c7` (7 files only, excludes P0), main and Cloudflare canonical verified unchanged `271bc769427cc624b9463da6420ba9197845ff14`, deployment `720ac620-577c-4608-96fc-5687415d0c66`. Fresh 9/9 Web-default/Add-on explicit renderer byte parity, syntax/cache consistency PASS; legacy cross-surface differences disclosed. Full checkout and local build blocked (Git/npm DNS, npm offline ENOTCACHED tesseract.js@5.1.1); no main write/deploy. See [SESSION-HANDOFF-20261129-PDF-ONLY-PRODUCTION-GATE.md](SESSION-HANDOFF-20261129-PDF-ONLY-PRODUCTION-GATE.md). Prior A/B state unchanged by this session. No GitHub Actions.

## Scoped PDF production rollout — owner 29/11/2026
Owner excludes `/mst`, `/hddt`, `/baogia`, `/tp`, `/pdf` from AutoTax; preserve independent apps. Permanent AGENTS updated 04bbf37369adaa749af1c579a8dc5bcaed6cadcb. PDF-only main fast-forward verified `fa759da9649a26ab157f134e597e34adf7e553c7`, rollback anchor `271bc769427cc624b9463da6420ba9197845ff14`, Cloudflare ad_hoc production deployment `7c5e4f5c-a974-4f16-b687-e2e256744450`. Latest API result: {
  "id": "7c5e4f5c-a974-4f16-b687-e2e256744450",
  "latest_stage": {
    "name": "deploy",
    "started_on": "2026-11-29T16:28:35.02458Z",
    "ended_on": "2026-11-29T16:28:41.801036Z",
    "status": "success"
  },
  "stages": [
    {
      "name": "queued",
      "started_on": "2026-11-29T16:28:11.375432Z",
      "ended_on": "2026-11-29T16:28:11.380131Z",
      "status": "success"
    },
    {
      "name": "initialize",
      "started_on": "2026-11-29T16:28:11.380131Z",
      "ended_on": "2026-11-29T16:28:15.050172Z",
      "status": "success"
    },
    {
      "name": "clone_repo",
      "started_on": "2026-11-29T16:28:15.050172Z",
      "ended_on": "2026-11-29T16:28:17.768583Z",
      "status": "success"
    },
    {
      "name": "build",
      "started_on": "2026-11-29T16:28:17.768583Z",
      "ended_on": "2026-11-29T16:28:35.02458Z",
      "status": "success"
    },
    {
      "name": "deploy",
      "started_on": "2026-11-29T16:28:35.02458Z",
      "ended_on": "2026-11-29T16:28:41.801036Z",
      "status": "success"
    }
  ],
  "canonical": "7c5e4f5c-a974-4f16-b687-e2e256744450",
  "canonical_sha": "fa759da9649a26ab157f134e597e34adf7e553c7"
}. Scoped local legacy checks 3/3 (text except approved signature metadata, page count/dimensions); prior 9/9 synthetic renderer parity. Full local shared-site build unavailable, independent apps outside scope, real user PDF.zip still pending. No P0–P3 or Add-on rollout. See [SESSION-HANDOFF-20261129-PDF-ONLY-ROLLOUT.md](SESSION-HANDOFF-20261129-PDF-ONLY-ROLLOUT.md). NO GITHUB ACTIONS.

## Shared invoice runtime candidate — canonical hddv
Web 00545b2280b2eb009ba3b0e5b98bbf032142eeeb, Add-on scoped candidate 44624d343bd9a0d5754ca14231237655eb1dcf1f; source canonical in hddv shared/invoice-runtime; no repo merge. Both independent parent and item values incl zero; unchanged 42/46/62. Local 52/72 same 20 failures, 9/9 PDF parity, XLSX byte equality, 4/4 tax scope. Read [SESSION-HANDOFF-20261129-SHARED-INVOICE-RUNTIME.md](SESSION-HANDOFF-20261129-SHARED-INVOICE-RUNTIME.md). A/B unchanged, no build/deploy; Web main advanced externally, cache ref update pending. TEST/NO-GO; NO GITHUB ACTIONS.

## XML-only follow-up — 18/18 scoped PASS
Web bb92851be84f41f91827c9a9044594bd95b3651b, Add-on d492e9d703b3fc475b3724cf02f964fee6f2ea94. Reproduced and corrected BOM-less UTF16 and mixed-prefix sibling index. 11/18 ->18/18 scoped local tests (2 real input files, no live export); generated 10/10 locks; same full JS 52/72, 20 FAIL. Excel and PDF source bytes unchanged, Excel 42/46/62 freeze; PDF reserved for other agent. Main/A/B unchanged. Read [SESSION-HANDOFF-20261129-XML-ENCODING-INDEX.md](SESSION-HANDOFF-20261129-XML-ENCODING-INDEX.md). No package/deploy, TEST/NO-GO, NO GITHUB ACTIONS.

## PDF pagination hotfix — canonical production confirmed
Web `00b8b423512afdb5d6606c287f14cc0164d8ae59`, Cloudflare canonical deployment `61684689-09fd-4088-afe1-29e7d4b39817` successful at 2026-11-29T16:48:36.978905Z. Rollback `fa759da9649a26ab157f134e597e34adf7e553c7`. Add-on unified `ee93db4652ed7396f09d62ba04754f0a5a9580da`, A `1d4ccdb4d4c05c521086f32e06bdd957ace5fb6c`, B `8fced69c2175a50349dd0afe29c5f78a9ca7f12d`; official tree `f81ede012c6918a92b5ee4ef3e96d2e3680b590c`. One spacer max, flowing totals, short MTT 4/5 goods one page in synthetic fixtures. 56 invoice scenarios prior to final bold wrap/receipt label correction + 5 final cases PASS; full final matrix and actual owner invoice pending. Paired Web `00545b2280b2eb009ba3b0e5b98bbf032142eeeb` intentionally untouched: shared runtime manifest pins obsolete PDF offsets/blobs; reconcile before next merge. Read [SESSION-HANDOFF-20261129-PDF-PAGINATION.md](SESSION-HANDOFF-20261129-PDF-PAGINATION.md). AGENTS records permanent pagination and excluded routes. No full Add-on release, no P1–P3, NO GITHUB ACTIONS.

## PDF dựng — COMPLETE / OWNER APPROVED; shared runtime reconciled
Owner confirms corrected display. Freeze production PDF `00b8b423512afdb5d6606c287f14cc0164d8ae59`, no further design changes without new request/defect. Shared Web `d001f81a76f7184172be9a4118557ff4394300e4`, shared Add-on `eebf75d08961cdb4858d0479d846267b0962e7cb`, exact approved renderer locks and XML/report preserved. Fresh local deterministic 10/10 generated locks, 2/2 rejection tests, XML 3/3 + 4/4, Excel 42/46/62 exact synthetic parity, PDF 9/9 byte parity, P0 VM 12/12. Full 72 suite not rerun; prior 52/72, 20 pending. Real exported ZIP and operational acceptance separate. No new deploy/package. Continue XML/P0 from [SESSION-HANDOFF-20261129-PDF-OWNER-APPROVED-SHARED.md](SESSION-HANDOFF-20261129-PDF-OWNER-APPROVED-SHARED.md). A/B and unified unchanged in this session. NO GITHUB ACTIONS.

## PDF + Excel Web/Lite production confirmed — 30/11/2026 ICT
Main bcce8d96230339c79bdb331b2159a11cdb21eea6, canonical deployment 601b86ef-597c-489e-a382-eb16ebcbbff5 success 00:01:39 ICT. Approved PDF unchanged, only report path-index/namespace fix and version/cache refs (6 files); 12/12 local XLSX on exact production parser. No XML/Cloud/P0–P3 or Add-on release. XML cache follow-up paused at 15/19 (4 BOM-less UTF16 failures), no source edit. Read [SESSION-HANDOFF-20261130-PDF-EXCEL-PRODUCTION.md](SESSION-HANDOFF-20261130-PDF-EXCEL-PRODUCTION.md). Resume from latest shared PDF-reconciled candidate. Real user exports still pending. NO GITHUB ACTIONS.

## Shared XML/report integrated — 30/11/2026 ICT
Web candidate `346de5e3af530a48598fe2cc8361133d2b5f9e50`; Add-on unified `7aa7d0b3c1fcac23d0dd28f9ed0b0aaf1ad68ff7`, A `dec3f7e1d9a163e8f8ce3af4cbe83dbb118b8113`, B `ec5693799036110f52bcd0b10dac7b816c6086f6`; all three and shared branch have identical full tree `649e3520944642dfd9363c07a1f49742364893e1`. 132 official + 54 test blobs verified. Fresh common regression 52/72, same 20 FAIL, 0 skipped; XML synthetic 16/16, generator 10/10, P0 VM 12/12. Web cache root v308/Lite v300, approved PDF unchanged. Production observed bcce8d96 unchanged by this session. Strict XML local cache decoder remains separate pending work, no P1 implementation or actual operational acceptance. See [SESSION-HANDOFF-20261130-SHARED-AB-INTEGRATED.md](SESSION-HANDOFF-20261130-SHARED-AB-INTEGRATED.md). No Add-on package, no deploy, NO GITHUB ACTIONS.


## A8 — điều phối A1–A7 — 30/11/2026, TEST / NO-GO
HEAD verified through GitHub API: Web main bcce8d96230339c79bdb331b2159a11cdb21eea6, paired 346de5e3af530a48598fe2cc8361133d2b5f9e50; tax unified 81e775b03172e8a09bf5ca0b85ab60339a2a728d, A dec3f7e1d9a163e8f8ce3af4cbe83dbb118b8113, B ec5693799036110f52bcd0b10dac7b816c6086f6. Unified has four test-only changes since 7aa7d0b3; A/B not yet equal to unified full tree. Web branches diverged (API compare 5 ahead/2 behind, 18 three-dot file entries; not direct two-tree diff); never merge whole candidate over main. No production verification beyond prior receipt; A8 no deployment.
Baseline 61/79, 18 FAIL supplied by owner is historical only (52 test files; no complete log received/rerun by A8). Earlier 52/72 is separate older run. No summed fixture scores. W1 28/28 VM, R6/R7 scoped tests per receipts; none constitutes P0 operational acceptance. P9 read-only.
- A3: harness commit f3c38638587286b32de54ea0e13241eb47d35e5c; [handoff](SESSION-HANDOFF-20261130-A3.md). Browser preflight BLOCKED (policy extension blocklist), 0/44 executed, not PASS/FAIL. A8 verified copied [log](patches/A3-baseline.log) git blob 72c0e901722b1fe4c48e15c6369bc484bea5a01e and SHA256 c88d2343c474d39eaeae64dd5ad000a2d58732753163674505356e78aa8db7e2. No actual browser acceptance.
- A7: [handoff](SESSION-HANDOFF-20261130-A7.md), review only; local excerpt probe 4 PASS/4 FAIL per receipt, no product patch, exclusive decoder scope needs owner clearance. Actual parser/restore and 19-case baseline not rerun.
- Pending receipt at pinned c3036182d5562e4a28a8b8572abc8e359e322b9c: A1, A2, A4, A5, A6. No additional A1/A2/A4/A5/A6 receipt at this pin.
- [Owner decisions and red ledger](patches/A8-OWNER-DECISIONS-20261130.md) saved; only A3 raw log available and independently hash-verified, no inferred patch bytes. Full list of 18 individual failing assertions pending exact suite log.
- DNS confirmed local git ls-remote exit 128; GitHub API works. Recover pinned tree/blob via API, verify git hash-object and label partial checkout. Browser policy must be respected. No GitHub Actions/CI, packaging, Web remote branch, product/staging/production/Supabase writes. Three repos public verified; private restoration by owner and secret scan pending.
- Gate: owner approves decisions AND real P0 mixed-version acceptance before sequential integration. A1 -> A5/other Web patches -> single root/Lite cache bump; A2/A4/A6/A7 -> unified -> same A/B tree -> full 52-file regression using pinned paired Web. Preserve approved PDF/Excel/Tendoo/Cloud/local→Cloud→Tax. No new FAIL. No deploy or package.

## A8 follow-up — 30/11/2026 — TEST / NO-GO
Owner requested API checkout fallback, shorthand “check tiến độ và bàn giao”, and mandatory every-session agent/roadmap reporting. Canonical project AGENTS amended at 86baa7330835b2427ad34876fb66320099df7972 and 961be6222fc2da2e134b17014bc434193df7daa8. Latest source refs rechecked unchanged: Web main bcce8d96230339c79bdb331b2159a11cdb21eea6 / paired 346de5e3af530a48598fe2cc8361133d2b5f9e50; tax unified 81e775b03172e8a09bf5ca0b85ab60339a2a728d / A dec3f7e1d9a163e8f8ce3af4cbe83dbb118b8113 / B ec5693799036110f52bcd0b10dac7b816c6086f6. Tax recursive API tree f1d7b71c0237604af6e6171ba8702ba45a2abf0b returned nontruncated 696 blobs, 132 official, 72 tests (all file types); full byte recovery/build still not performed.
- A1 receipt 0b74f3b109caa62259721259a903bfd7e2d3df0d: patch d68875792a07cbfe4011408d7095b0a2d545697de52b63cf16e5bbc415689831, 28/28 VM + 32/32 mixed V8 reported (includes baseline reproductions), eight path hashes matched via partial recovery, object-only local commit 79e800fa expected tree 433dfce4; not ready to merge. Next: exact complete checkout/application, coordinate A2 retry/order contract, full regression, real browser.
- A2 receipt 427e3b131d671fa23cf76f2f9658944a6a44b827: W2 patch dcf735479f45c79136da44aa2f04ecd3e72898d04b94e57bc9937755f9e7f447, unit 9/15 -> 15/15; mixed VM 10/14, 4 failures: explicit same-MST credential retry on both Web refs and delayed auth/MST revisions after identical no-op. NO-GO. Next: resolve retry/ordering contract with A1/owner, preserve idempotence and fences; rerun.
- A3 existing receipt: 0/44 real browser cases executed due managed extension blocklist, not failures. Harness in /harness; verify authorized environment, improve offline inputs/patch matrix and static checks only if still blocked; no policy bypass.
- A4 receipt 03cb236ad40e2eb707fac1db9b3daaeefffdfb43: draft ebaffcb0d796dd89214a03a9d0c40ab2a0bb34e1575723b452bd0c34e6a2e512, six tests syntax 6/6, actual test blocked by ENOENT incomplete checkout, PDF VM not run; not merge-ready. Next: recover exact full sources and R4 if available, prove every changed assertion, run six and full suite; don't mask real bugs.
- A5: registered scope, no handoff at 961be6222fc2da2e134b17014bc434193df7daa8, not presumed finished; no new overlapping assignment.
- A6 receipt 8ca4de7401b0c0a826964da7aacd139806cec786: detached candidate ffb100e6edf9528706f4595375900e0be519d5b0, three authorized files, VM 14/14 + QR 4/4 reported. Tendoo visible/hidden/idle 1246/1246/92 -> 239/0/93, OTP 60/60/120 -> 0/0/0 fixture only. Next: exact complete checkout, real scheduling/transaction tests, no merge before gate.
- A7 existing receipt: 4 PASS/4 FAIL probe only; no patch; owner has not expressly cleared exclusive strict decoder scope. Ask coordinator/owner to resolve before edits; may prepare exact fixture/checkouts meanwhile.
- 6/7 agent handoffs received, 1 missing; zero new operational P0 acceptance. All new reported patch hashes above are receipt values, not independently verified raw bytes by A8. Only prior A3 log independently verified in patches/. Agents must store actual unique patch/log bytes and verify SHA256 or document transfer blocker. Historical 61/79 PASS,18 FAIL, no fresh full run; do not add mock counts. Roadmap: approved Web PDF/Excel production scope complete, real export gate open; P0 A1/A2/A3 blocked; regression/XML A4/A7 in progress; P1 A5/A6 drafts only; P2 profiling/optimization not accepted; P3 infra optimization pending; integration and release blocked on owner + real P0 + full regression + actual exports/Cloud/Tendoo. NO GITHUB ACTIONS / LOCAL BUILD ONLY. No application edits/deploy/package.

## A8 — A5 receipt and targeted mode — 30/11/2026
A5 handoff blob c63cd7c571199e8acf6a7ad1bec12a9117b5c896; now 7/7 first-round handoffs received, not product acceptance. A5 local-only two files docs/web/web.js and docs/customer.js; paired base 346de5e3, three local patches, VM 9 PASS/19 FAIL -> 28 PASS/0 FAIL reported. A5 reports unchanged 52-file regression 61/79 PASS,18 FAIL before/after. A8 read both parsed Library log totals and all 18 identical not-ok lines, see patches/A8-A5-RED-REGISTER-20261130.md. Raw-byte materialization denied, no independent raw SHA-256 or A8 rerun; not full checkout. Patch raw files not found in Library search; agent must persist them and logs with exact checksums. Pending owner MST completed-scan persistence policy; real payment/owner/logout/late webhook/zero-cost activation, TRACUU and cross-tab checks; no cache bump by A5. A5 next work is artifact retention and local review/verification, not integration. Owner + real P0 gate remains. New scopes A1-R2/A2-R2/A3-ROUND2/A7 exist; read live scope before assignment. Owner clarification: named completion messages return only corresponding agent prompts; “check tiến độ và bàn giao” triggers full report and roadmap. Canonical rule committed 053c9ade3c427efe35e4ad3182920620a5747c47. No product edit, deploy, package, CI. TEST/NO-GO.
## A8 targeted follow-up — A2/A3/A6 round 2 (30/11/2026)
[Receipt](SESSION-HANDOFF-20261130-A8-FOLLOWUP-2.md). A2 15/15 unit, mixed 12/14, injected-intent 14/14 not actual A1, new 9/11 (2 restart FAIL), owner revision contract pending. A3 126 NOT_RUN due Chrome policy, static audit only. A6 14/14+4/4+5/5 mock; stale cross-route response FAIL in both baseline/candidate, separate scope approval needed. No new real P0 acceptance, A8 full regression or independent raw hashes. Current A1–A7 only; A8 coordinator. Missing retired stream notes not blocker. TEST/NO-GO.

## A8 — A7 round 2 accepted within scope / integration queue — 30/11/2026
A7 CLOSED, SCOPED PASS, QUEUED (not merged). Supersedes prior review-only/open scope status. [A7 receipt](SESSION-HANDOFF-20261130-A7-R2.md); [A8 verification](SESSION-HANDOFF-20261130-A8-A7-ACCEPTANCE.md). A8 independently recomputed 9/9 SHA-256 of actual GitHub artifact bytes; raw XML baseline 15/19 -> 19/19, total 46/46; 52-file original regression 61/79 PASS,18 FAIL both, identical 18 not-ok lines. No new FAIL in A7's reported run, no A8 rerun, real Chrome/OPFS and full build NOT_RUN. Queue item A7 candidate 0c8500141067893b23918135e9c47d35778310e8, two commits on 81e775b0, exactly two paths, patch e73a46599fd9eb39121926ec74081f91c9ee1e8af585333381b37461e54c0763. Do not reopen decoder without new defect. Only integrate after owner approval + real P0, review latest unified and retest all original 52 + new 46 cases, actual OPFS; retain freezes and rollback. No product ref change, deploy, package or Actions. TEST/NO-GO.

## A8 — A4 round 2 received / independent review assigned (30/11/2026)
[A8 receipt](SESSION-HANDOFF-20261130-A8-A4-REVIEW.md). A4 reports full verified tree export and 52-file regression 61/79 -> 66/79 PASS, 18 -> 13 FAIL, no new failing case, five test-only recoveries; one of six v133 still red pending owner paging/bulk grant policy. A4-R2 patch SHA256 26c8bda3c813f13efac6a96a48b4dcab8ac0b64dc833a7d17bf5ef45ede45d33 per receipt, A8 has not independently verified bytes. A4 drafting closed, provisional queue pending independent review, owner and real P0; no automatic test rewrite. A7 gets short read-only independent A4 checksum/TAP/scope/assertion audit, separate from completed decoder; do not reopen decoder. A4 prepares v133 owner decision only, no source edits. No app change, CI, deployment or packaging. A1-R2/A5-R2 newly present but not fully audited this targeted turn. TEST/NO-GO.

## A8 full progress check — 30/11/2026 09:40 ICT
[Full report](SESSION-HANDOFF-20261130-A8-FOLLOWUP-3.md). 7/7 first-round handoffs; latest refs unchanged. A1 R3 6/9, three red; owner approved option A + narrow bridge/vault event scope, now active. A2 R3 active, latest 15/15,12/14,9/11; owner option A policy approved, own writer implementation scope/ACK/schema coordination required. A3 R3 active, 126 Chrome NOT_RUN policy. A4 audited 66/79,13 FAIL; A7 audit SHA 3/3 independently verified by A8; provisional due v133 bulk/page decision, v145 invoice-mode and hydration coverage, preview wording; R3 modeled importQuick stale whitelist race, not verified live. A5 R2 35/35 VM and 61/79 before/after, raw selected hashes 7/7 A8 verified, queue 4 patches conditional MST policy + P0; hydration read-only followup. A6 R4 owner-approved scope active, R3 red cross-route/opener; A8 acknowledges separate Tendoo hunk ownership vs A2 auth/MST, A2 acknowledgment still needed. A7 decoder closed/queued and audit done; optional small read-only parity audit, no decoder reopen. Roadmap PDF/Excel frozen -> P0 -> regression/XML + P1 scoped integration -> P2/P3 -> actual acceptance/release, current NO-GO. No fresh A8 tests/build, no product refs/deploy/package/CI.

## A8 live addendum — A3 R3 evidence arrived during progress check
Read harness/round3/round3.log, tree-audit.log and red-comparison.json at 8d2cab94a62e51ea06b56e1b9fdb05c026c41c07. A3 reports baseline, A2-R2 and actual combined A1-R2/A2-R2 each ran original 52 test files: 61/79 PASS,18 identical FAIL; zero new, matches A5 red register 18/18. A2 new separate tests 24/26 PASS, both restart gates red. Actual patches applied/syntax checked on hash-verified partial recovery (150/696 tax,10/567 paired Web,10/562 Web main), no full checkout. Harness expanded to 171 planned, all NOT_RUN in Chrome; managed extension policy unchanged, no bypass. These are A3 retained local records, not A8 rerun or independent SHA validation. R3 handoff also received at ace1ef7465a6e51a4bf0334a77c3d202fe17338a. Still no actual P0 acceptance or merged 66/79 + other patches suite. A1/A2 newer owner-approved contract implementation not tested by this run. TEST/NO-GO.

## Owner-approved decisions and approval-first handoff — 30/11/2026
[Approval record](OWNER-DECISIONS-20261130-APPROVED.md). Six policies approved and canonical AGENTS updated: 10 MST rows, cross-page safe bulk grant, auto-login both modes with guards, successful completed lookup only, IDB/OPFS behavioral parity, clear not-original preview. Rebuilt PDF complete/frozen, omit routine reminders. Ask owner for remaining necessary decisions before issuing prompts; do not re-ask these six. A1 R3 implemented receipt: 9/9 contract,28/28 W1,9/9 producer core, two A2 request gates FAIL, original 61/79 unchanged; local candidate 1f4f01e1, joint writer pending. Evidence reported not newly verified by A8. A4/A5/A7/A3 revised tasks in approval record, no new scope or live DB changes inferred. TEST/NO-GO.

## A8 — owner-approved streamlined P0 and seven latest handoffs
[Streamlined P0 intake](SESSION-HANDOFF-20261130-A8-P0-STREAMLINED.md). All seven latest tasks handed off at d640fc4b, not all accepted. A1 FU4 added 4/4, core9/contract9/W1 28, 61/79 unchanged per receipt. A2 R3 reported credential 2/2+7/7, restart 9/11 still red; raw patch/log lost on sandbox expiry, no no-new-FAIL verification; rebuild/persist before joint verification. A3 R4 full-tree 2516/2516 reported, waiting A2, 171 NOT_RUN; risk-based actual Chrome subset with full safety coverage and deferred list, no bypass. A4 R4 16/19, 3 red, R2 66/79 historical. A5 R3 20/24 hydration and 17/22 recent MST; cross-owner RLS late response joins P0 safety gate. A6 corrective 22/22+16/16, 61/79 unchanged reported, late skip/revoke pre-POST unresolved P1/release risk; don't use R4 alone. A7 decoder closed/queued, cache review closed C01–C30 NOT_RUN. Owner approval-first: no new implementation prompt until minimal durable A2 contract/scope and A5 scope approved; separate non-P0 work not required to close P0 but safety release gates remain. No redundant tests, one A3 joint full comparative run plus scoped safety, actual Chrome mandatory. No new A8 tests/build/independent verification of all latest artifacts. TEST/NO-GO.

## A8 — P0 three decisions approved / execution routing
Owner approved A2 durable revision, A5 web.js repair and deferral of outside-P0 work. [A2 R4 scope](WORK-SCOPE-20261130-A2-R4-APPROVED.md), [A5 R4 scope](WORK-SCOPE-20261130-A5-R4-APPROVED.md). A2 R2 handoff at ff58a76e and artifact directory at 88cbac0c read successfully; R2 combined patch blob 494b072ae7209339bf354ea9fe62d651978db4a9 exists with 14 receipt files. R3 raw patch/log remain unavailable; no false recovery claim. A2/A5 run in parallel, A1 coordinates final wire and waits for actual patch to retest; A3 waits for exact combined candidate then one final regression and authorized risk-based Chrome acceptance. A4/A6/A7 paused unrelated work; retain all open release risks, no waived gates. Latest source refs last checked unchanged at 96dac706; no fresh code execution or raw checksum rerun here. TEST/NO-GO.
