# A/B scoped work registration — 2026-11-29
Agent: ChatGPT, current session. A and B HEAD ab1a1e7d134c5c049922365e26cb9a29763e9c51. A only: tests/v32/admin-ux-mst-consent.test.mjs, investigate stale checkbox assertion and exercise actual native-auth consent behavior with mocks. No product edits. Preserve independent admin and form checks; leave failing cases if real defect found. B: read-only trace native-auth registration calls, no P1 implementation. Do not concurrently edit this test until follow-up receipt closes scope. NO GITHUB ACTIONS; no build/deploy.

CLOSED: SESSION-HANDOFF-20261129-AB-CONSENT.md; A commit bee3928e638686fac7af01eb361047fbdd246495; B read-only. No active file ownership from this session.

## Shared invoice runtime scope — owner 29/11/2026
Owner retains tax and hddv repos, centralizes only Excel/PDF/XML source of truth in hddv; latest compatible approved code wins. Agent ChatGPT: hddv fix/pdf-receipt-parity-20261129 be9b605866eb186c1609b94dc211bd840b5abf1b, new shared/invoice-runtime/ manifest, local sync utility, tests/docs only; no docs runtime changes. tax A baseline 50ecd6040856ac5797adfb44d7029f7d19617838, B/unified ab1a1e7d unchanged; generate isolated candidate for report.js and XML parser only; exact PDF legacy/font compatibility overlay, no transport/auth/Cloud/Tendoo/UI edits. Any candidate source commit separate from A/B; do not push failed code to main. No package/deploy; NO GITHUB ACTIONS. Review mismatches before adoption.

Scope extension: actual shared Excel defect reproduced by local multi-item XML test (second TThue explicit 81 fell back to 80; HHDVu regex matched DSHHDVu parent). Only docs/web/report.js exact item-segment lookup correction and namespace normalization; generated Add-on report/XML parser candidate on separate branch, no other application files. No cache/HTML/deploy change. Preserve source tax values, not Tendoo logic.

Owner clarification: retain parent invoice totals and child item values independently, no new Excel columns (42/46/62), preserve explicit zero. Scope additionally permits docs/web/hddt-api.js invoiceFromXml item tax metadata extraction only: direct item tax first, then same-item extra, preserve explicit 0; historical missing-value estimate remains flagged, no transport or Tendoo action change. Test discrepant totals and zero/missing. No PDF renderer changes. Current hddv main advanced to fa759da9; never reset main. Use paired candidate be9b6058 and separate tax candidate only.

CLOSED: SESSION-HANDOFF-20261129-SHARED-INVOICE-RUNTIME.md. Shared runtime candidate committed, A/B unaffected. No remaining active ownership by this session.

## XML-only follow-up, owner 29/11/2026 23:41 ICT
ChatGPT scope: hddv 00545b2280b2eb009ba3b0e5b98bbf032142eeeb and tax 44624d343bd9a0d5754ca14231237655eb1dcf1f. XML parser diagnostics and narrowly reproduced decoder/field-index defects only, docs/web/hddt-api.js, generated official/web/hddt-api.js, shared/invoice-runtime/manifest.json XML hash entries and new XML-only local regression test. No PDF changes (another agent owns PDF), no PDF rerender/test required for this scope, no Excel changes unless owner reopens; preserve approved 42/46/62. Do not modify lookup/issuer, transport, auth, cache, Cloud, Tendoo, main, deployment. Keep PDF generator locks unchanged; review newer PDF later. No package/deploy/GitHub Actions.

CLOSED XML-only scope: SESSION-HANDOFF-20261129-XML-ENCODING-INDEX.md; Web bb92851b, Add-on d492e9d7. PDF remains reserved for other agent, no active XML file ownership from this session.

## XML cache decoder follow-up — owner continuation
ChatGPT, pinned hddv bb92851be84f41f91827c9a9044594bd95b3651b / tax d492e9d703b3fc475b3724cf02f964fee6f2ea94. A/B/main advanced externally, do not touch. XML-only: reproduce Add-on strict local cache parser rejection of BOM-less UTF-16, retain identity/size/DOCTYPE checks, share canonical decoder via optional fatal mode and exported decodeXmlBytes. Designated files docs/web/hddt-api.js, shared/invoice-runtime/{manifest.json,sync-addon.py,test-xml-cache-local.py}, generated official/web/hddt-api.js and official/web/local-xml-v1.js. Cloud protocol/worker read-only review, no rights/storage/fallback/DB changes. PDF other agent, Excel freeze. No package/deploy, NO GITHUB ACTIONS.

CLOSED/PAUSED XML cache follow-up (15/19 baseline, no product changes); owner-interrupted release completed: SESSION-HANDOFF-20261130-PDF-EXCEL-PRODUCTION.md. No active file ownership from this session. Verify concurrent shared PDF integration HEAD before resuming.
