# AutoTax — CW1 final three-RED closeout

**Production target / local QA complete / TEST-NO-GO.** Base 447688a3c353b88b7d800180bd5469f9930d1257. Dispatch ad7ca8a56c761311b59c6de9cbb9c498f32f6169; inventory 526258e14c588d2dd1e36c09a36e34976af7d730; checkpoint eb3c60c82aa5cab6bf4be4bee5aa05330f0e9e1c.

| Scope | Commit | Tree |
|---|---|---|
| Web | 68d86e1617162dd001b8155c398f687cdfb4f334 | 9f1de8973d2d10192b3289b76d7b23347095e097 |
| Add-on | f071ed25827cc46ea8bad2317b271d837084a606 | edfd32ab0f699f83747a036e903feb5df88a3bfe |
| Packager | f6c58e4951ca32b0108e9a80bcc878e3f0b8398a | 203e166bae3b26b373da6ea89104adca26828a4d for tools/local-packager |

- **Trial RED 01 — FAIL → PASS 12/12.** Exact validity trigger now preserves supplied Trial expiry up to seven days and refuses invalid or unbounded Trial. Restore precedence and the paid catalogue/order snapshot rules are retained. PostgreSQL 17.12 production-shaped fixture and captured exact routine bodies. Tested dual and MST-only Trial, duplicate, exact personal entitlement/verify/debit and debit replay, paid catalog semantics, Combo, renewal/restore, ACL, malformed Trial, rollback/reforward. RPC functions run inside PG with synthetic actor and data. Related schema dependencies are modeled locally. Leave historical lots for Owner review under the separate plan. SQL11 did not update existing data.
- **MST epoch RED 02 — L03 FAIL → PASS 9/9.** LoadMyMst keeps request owner, original local generation and original canonical epoch. Destructive history/credential cleanup uses the existing canonical worker queue. Pending logout and a stale epoch reject cleanup. This is a real module test with mocked Chrome/storage/RPC. **Windows installed MV3 BLOCKED in CW1 Linux environment.** A8 request that CC1 QA the exact pair if the authorized Owner runtime cannot cover it. Limit CC1 to Windows MV3 L03, pending logout, worker restart, Add-on panel and profile history/credential preservation. D11 remains an availability observation outside this fix.
- **Cache RED 03 — 6 transition FAIL → PASS.** Root/Lite built HTML carries the query JS, calendar JS and matching CSS. Older HTML uses its native date inputs during upgrade. The workers keep an exact compatibility cache URL for older HTML, reject a partial install when that required JS is missing, and bypass unknown revisions. Chromium 156.0.8078.79 on normal loopback ran 14/14, covering six reported classes, partial install, two open tabs and allowlist. Actual workers and scoped HTML/JS, synthetic account/DOM and unrelated scripts removed. Full production sign-in, Android/PWA device and Windows MV3 not run.
- **Production build and Add-on source.** The offline npm cache from 447688a3 was reused. Build PASS 348 files, with changes only in Root/Lite HTML/workers and query JS. Package source check PASS 134 files with four changed paths, original manifest/key and ID checked. No release package and no cutover.

Web manifest SHA256 a81084475b088e9cf62c88ce753da87b85b1fa8a76a37b9dd29e798bb350760e. Add-on manifest SHA256 a1e17e445c11d84ce1f62e04b2a60d9cab1dbdb13ac4a3c207579223401e998f. SQL11 forward SHA256 2edf45752b4c2aa558182dd2467acea78b421f66d535af2e97029b73dafd51a5 and rollback SHA256 13f5337690740c371aa9fe000ea0c068d2e7e5219277487a6b2fa836d5c23215. Source delta forward and reverse trees verified. The inherited SQL manifest self-hash was excluded from the new manifest; all 17 actual SQL hashes verify. See raw logs for run scope and the original failed harness/control runs.

A4 independently accepts Trial/SQL, A2 accepts epoch, A1/A5 accept transitions, A3 holds VETO. A8 owns exact cutover and packaging. No GitHub Actions, Automation, production deploy, live SQL, staging or P2 activation.

[Dispatch A8](https://github.com/tendoodn/ai-memory/commit/ad7ca8a56c761311b59c6de9cbb9c498f32f6169) · [Production Trial read-only](https://github.com/tendoodn/ai-memory/commit/009d5094cbd864353c7566878df0d33337753a89) · [Debit and entitlement receipt](https://github.com/tendoodn/ai-memory/commit/7eb999ad0c2646cbcc98e4164d4d8d9ea505a07c)

## Delivery verification

The source, production output and QA/SQL archives are in the existing private Autotax backup folder. Drive readback matched byte count, SHA256, parent and non-public sharing state for all three. The archive verification reproduced the expected Git trees, 348-file Web output, 134-file Add-on packaging input and all 17 SQL hashes. DRIVE-RECEIPT.tsv records the exact objects and links. Team access uses existing Drive permissions; no direct agent acknowledgement inferred.
