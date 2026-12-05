# AutoTax P1 — exact candidate, production target

Candidate receipt 29e1942132ca65fa6d3467a4bdfb436e090f9c43. A8 dispatch e6e17e3b021dd585714c86c8ccc55684b00f6fdd. **Frozen in CW1 / TEST-NO-GO**. A8 owns final release custody and packaging. No product delta in this round. The www redirect is Owner-accepted under A8 evidence 5fb79c2b, with the apex extension manifest retained.

| Payload | Commit | Git tree |
|---|---|---|
| Web | 488ede640c5afd971bb4f9f1d808dd0dbf511152 | 588d91c3fedb0d6c0253ede8ac7a3332c9ca0a73 |
| Add-on | b5498cb1d483cd5b0e5b35a1b0adde9a2613c3c3 | 26d93cf3b745d4adfc478514ab7eee9fbe98fbc6 |
| Packager | f6c58e4951ca32b0108e9a80bcc878e3f0b8398a | 203e166bae3b26b373da6ea89104adca26828a4d for tools/local-packager |

Full snapshots contain all 642 Web and 136 Add-on Git entries, including deploy/build inputs and packager source. Reconstruction from archive bytes proves both trees and verifies original Git commit objects without requiring Git parents. The Add-on packaging allowlist contains 134 files. Existing Web production output is locked by the 348-file manifest. Existing build evidence includes two identical builds. This round hashes the output files and validates the extracted Add-on package source in check mode.

## New evidence

- **Legacy Vault 6/6 PASS.** Actual production Web source c9086cf and exact Owner-pinned older Add-on ZIP 14aeb0d1… supplied three legacy modules. The final Web modules, exact legacy modules and exact production-shaped SQL through 02/03/Trial/04/06/07/10 ran on PostgreSQL 17.12 via Unix socket. Adapter simulates PostgREST HTTP/auth context and one missing-RPC response, with in-memory IndexedDB keys. No hosted Auth, PostgREST or MV3 claim. Old REST works for unsealed owner. Once V2 is sealed, older REST saves, deletes and identity writes get HTTP 409 with the same stored snapshot. Older V2-aware Add-on on a fresh realm works with V2. Its cached key fails after rekey and normal unlock with the new TEST password restores compatibility. The Web-only legacy writer requires the current client after sealing.
- **Mixed asset static 8/8 PASS.** Root/Lite final compiled HTML and SW agree on query controls CSS/JS, date picker and theme URLs. Assets changed from the old exact source use different URL revisions. Full mixed-deploy and rollback browser flow remains open with A1/A5 and A3. Existing Chromium offline and cache allowlist results remain under the original candidate scope.
- **Dependencies verified.** Node 24.22.3, npm 11.19.1, Python 3.12.14, Git, POSIX tar/gzip. Four npm packages used by the production build are available as a restricted portable cache from public registry entries. npm packed all four from only that cache in offline mode and matched the original tarball SHA256. PostgreSQL 17.12 Linux amd64 retains the verified A4 runtime receipt and checksum. Secret/state files are outside delivery.

## TEAM8 and release gate

A1/A5 use the extracted production output for actual update, mixed assets and rollback QA. A2/A6/A7 use the candidate and existing indexed delta cases from 29e19421. A4 independently rehearses SQL and reviews the old-writer cutover. A3 independently accepts the exact pair and retains VETO. A8 manages the packaging and cutover, including restore readiness and a read-only preimage/lock check. Plan to have a V2-compatible Web client available before the first V2 write and validate the behavior of older installed clients. Rollback after a sealed write requires a fence-compatible client and retained encrypted data. OBS-1 and audit retention remain Owner decisions. P2 and Legal checkout activation remain on HOLD.

[Candidate custody and previous QA](https://github.com/tendoodn/ai-memory/commit/29e1942132ca65fa6d3467a4bdfb436e090f9c43) · [A8 dispatch](https://github.com/tendoodn/ai-memory/commit/e6e17e3b021dd585714c86c8ccc55684b00f6fdd)

## Verified delivery and later QA intake

Five archives are available in Owner's existing Autotax backup folder. Drive metadata readback matched local bytes, SHA256, parent and private sharing state 5/5. See DRIVE-RECEIPT.tsv for the exact links and file hashes. Full binaries are in the private folder.

A6 subsequently reported **53/53 scoped ADAPTED** on the exact frozen Add-on. CW1 verified the SHA256 and ZIP CRC of the archive at the evidence commit, without repeating the suite. A3 and A8 retain native and final approval gates. No new product defect was confirmed within the executed subset.

[A6 independent receipt](https://github.com/tendoodn/ai-memory/commit/3a36583daea3b410bf0b969a863a8e2ff5d17c22)
