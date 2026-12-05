# REPORT A8 / A3 · AutoTax candidate 1.3.1.0 · 05/12/2026

The P1 version-only candidate is ready for A8/A3 review. Owner T1/T2/T3 are retained as OWNER_REPORTED_PASS. CW1 did not rerun accepted gates. A3 version-delta acceptance and A8 release preflight remain open per [A8 decision](https://github.com/tendoodn/ai-memory/commit/0070293a619e8e779d03490d6c3eae83b339caaf).

| Source | Commit | Git tree |
|---|---|---|
| Web | e75341394010652ac79e40900ca5164ac8c87e2f | b7429755d4f42d45c35ddf070a5f59d6ff36401d |
| Add-on | 7f85b0898ed67eccb0b45064aab0794a4fa28b38 | 76ef007a3ffdd48449272a943cf4983dc3c059db |

Local Web production build PASS. Out of 348 delivered paths, 329 are byte-identical and the other 19 are the exact source metadata allowlist. Web/Lite/PWA release metadata and application-version declarations now agree. The exported release version in both shared contracts changed, along with their versioned HTML references where present. Cache worker revisions, logic, APIs, payload schemas and historical APK metadata retain their baseline.

The official local packager created a candidate ZIP. CW1 retained its bytes under the requested delivery name. The report records packaging mode and zero suite reruns. The ZIP is unsigned and has not been published to Chrome Web Store. ZIP CRC and exact path count 134/134 PASS. Comparison to the exact CC1 tested ZIP (SHA256 ee5c11766c22c667f1b1b8155d94dee410cf7a4c4cc179af861484ef1a94fa12) yielded 131 byte-identical entries. The only three diffs are version labels in manifest.json, the index.html title and autotax-contract.js metadata. Both Chrome manifest fields are now 1.3.1.0. The unchanged public manifest.key derives mkiaplokedmdchiblhfgjgopbfnibhij. Numeric upgrade ordering from 1.3.0.28 to 1.3.1.0 and package compatibility PASS. Native upgrade BLOCKED locally. Chromium only enumerated its PDF Viewer and never started the AutoTax worker. Earlier logs retain the timeout and blocked extension navigation. A8/A3 still need exact native-version correlation and the currently published version check at preflight.

ZIP SHA256 `b21277aa2910497a8fa9d64fc484fa0932b9044ad3f9e669da1f8a255c94cb7f`, 2,225,820 bytes. Drive readback matched. Manifest SHA256 `8b9af72fe9e62dc068ea10ac210bcbe2db4f0256455e0ba0dd081d0a369dff75`. [Download AutoTax.1.3.1.0.zip](https://drive.google.com/file/d/15FQRPt3MHzNrhqemDGz0wjEPTpJeQexQ/view)

## SESSION RECOVERY

Use each bundle on its exact parent listed in TREES.txt and verify the commit/tree after a local fetch. Both incremental patches were checked forward and reverse against their exact trees. The recovery path for the source is its parent commit. A native release rollback must use an A8-approved version that respects Chrome upgrade ordering. Validate ZIP bytes with SHA256SUMS and its 134 member bytes with PAYLOAD-SHA256SUMS. WEB-PRODUCTION-SHA256SUMS records the fresh local build. The attached upgrade script is for one authorized browser profile and synthetic storage values.

No deploy, merge, SQL live, signing, GitHub Actions or automation. CW1 stops at handoff.
