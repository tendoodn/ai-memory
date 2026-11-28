# Web QA13 XML original follow-up — 2026-11-28 — TEST / NO-GO

Standing policy: read AGENTS.md. Permanent NO GITHUB ACTIONS; isolated local build/test only. Retain Tendoo total-only financial decision, no GTGT checking or automatic VAT selection. Keep invoice accounting data and PDF source/fallback rules unchanged. No release or deployment until actual acceptance and explicit approval.

Source receipts: Web main 23c72e3d6106927185f3021e1d4559392599bb03 and QA15 candidate 378aab9b425f656eba59360cab3fb33773aa6489 verified unchanged. Detached Web commit fa4f0180e6232ecbfb6cb0ae9e1cdf3fdfb312e6, tree 816c356df0046f0858d907f01daa4598af8e2942, parent 5b301dc00e165d706217f80aca3e91b4ac1248db. Verified readback. No ref update. This note is the checkpoint.

Changed blobs:
- docs/web/web.js 6172692c0fe0ee395479c3b42dee5587aaa0dd69
- docs/index.html 07696aebd423fb3d0ec55963a9346b8078ea6149
- docs/lite/index.html dbc70b573afebfd8030ae5726c2ad0c78e006ce5
- docs/sw.js af62ae162f00f8cd8876ecbcaa1f12c2fe35d30c
- docs/lite/sw.js 2c5146382ed95406d83ca3959799a09f5d5bb258
- tests/xml-serial-jobs.test.cjs 3146888947015bc56a995bdc1daf592060962aa7
- tests/xml-metadata-reader.test.cjs 16c61147ca0cc1c0e8874daa88ca160128d23609

Implementation: prime XML with metadataOnly, including option propagation for fresh authorized Cloud miss; requireXml option for explicit XML export rejects JSON-only cache, preserves original cache and filters output to actual original bytes. Export uses selected det.xml once per row, not archive siblings; supports manual XML without files map. Preserve full-detail mode default, sequential Tax FIFO, existing permissions, cache and Cloud checks. SW root v289/Lite v281. No parser, PDF, Tendoo or Add-on changes.

Local Node 22.16.0: isolated subset baseline 43/43, patched 53/53 (10 new), no failures/skips. Exact jobs fragment 9551dc6292a142878afaa571c4d96d9552c28c17 and reader fragment f222cc5f7c33e021d2ff3e1f081268a590d84efb; test blobs matched. Log SHA256 7b520ad41a58e56d3fc168d4ff2b041e4af842e3c1d426075dadb531d3ee9834. Syntax checks passed for fragments; full changed scripts parsed in connector. Real Response and ZIP, simulated parser/cache/Cloud/session. Full Git checkout blocked by DNS. No browser or live API test. Prior QA13 archive reopened and compared exact source files.

Open limitations: shared Cloud flight still uses first caller retrieval mode; mixed detail/XML pending keys may cause extra sequential reads. Test full detail enrichment of cached empty-line XML and actual Cloud option propagation. No actual same-lot Ajinomoto result, no full build, no release. All-MST/closed-panel Cloud deferred in owner's specified order.

Next-agent prompt: read AGENTS.md and prior WEB-QA13-SEQUENTIAL, WEB-XML-GATEWAY-TRACE and QA15 FOLLOWUP-11 handoffs. Verify current heads, start detached fa4f0180e6232ecbfb6cb0ae9e1cdf3fdfb312e6, reconcile with latest main preserving unrelated changes. Use isolated full authorized source checkout; no GitHub Actions. Run native browser same-lot QA13/Web acceptance and sanitized XML diagnostics, confirm cache versus network, verify exact original export/manual XML, full detail enrichment and shared flight behavior. Keep current authorization and conflict checks. Then resume generation-aware Cloud snapshots/bridge, all-MST and closed-panel scheduling, actual R2/Vault/Tendoo/PDF/Mini and packaging acceptance. Preserve all permanent rules and update AI Memory with exact receipts each session.