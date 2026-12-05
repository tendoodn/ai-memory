# SESSION RECOVERY · Final native cache closeout

Verify the outer SHA256 in the GitHub receipt. Extract the tarball in a new test directory. It contains the exact local production Web output and two preimage workers for reconstructing the exact pre-fix output. Add-on source custody comes from the earlier CW1 three-RED handoff and A3 receipt. The archive is for local QA.

## Verify and replay

Use an existing authorized Chromium executable and Node with Playwright 1.62.0 available in normal module resolution. Set NODE_PATH if the approved module is outside the fixture directory. The runner uses standard Playwright execution with Chromium sandbox enabled and listens on an ephemeral loopback port. On Windows PowerShell use `$env:CW1_CHROMIUM` and `$env:NODE_PATH` if needed. A browser that returns `ERR_BLOCKED_BY_ADMINISTRATOR` during ordinary localhost navigation is BLOCKED. Preserve the error in the evidence and use an authorized QA runtime.

Run from the extracted root with Bash and GNU coreutils. The Node commands also work in PowerShell with equivalent file layout and environment variables.

```bash
set -euo pipefail
sha256sum -c handoff/FIXTURE-SHA256SUMS
(cd web/.cloudflare-pages-dist && sha256sum -c ../../handoff/WEB-PRODUCTION-SHA256SUMS)

cp -a web/.cloudflare-pages-dist before-output
cp -a input/baseline-workers/. before-output/
(cd before-output && sha256sum -c ../handoff/BASELINE-WEB-PRODUCTION-SHA256SUMS)

node qa/legacy-css503.mjs reproduce before-output 2>&1 | tee a3-before-css503.jsonl
node qa/legacy-css503.mjs fixed web/.cloudflare-pages-dist 2>&1 | tee a3-after-css503.jsonl
node qa/mixed-chromium.mjs 2>&1 | tee a3-cache-regression.jsonl
```

Before the fix expect two `DEFECT_REPRODUCED` verdicts. The runner exits zero for that expected reproduction only when its assertions match. After the fix expect six PASS statuses and zero failures, split evenly across Root and Lite. The existing cache suite reports 14 PASS statuses. Preserve output and browser version if an assertion or runtime fails. Browser actions are real. The fixture injects the CSS failure and keeps only relevant query code from both HTML versions. A3 should attach its own logs and artifact checksum to its decision.

For remaining physical QA, A8 correlates the candidate Web manifest and A8's exact installable Add-on artifact before authorizing native replay. Windows MV3 and installed Android PWA remain distinct from this browser test. Preserve A3's prior accepted gates and route only the outstanding native scope. A8 retains release authority.

## Restore exact source

In a Web repository containing parent `68d86e1617162dd001b8155c398f687cdfb4f334` from the previous three-RED handoff, fetch the bundled branch locally. The bundle adds only the cache delta. Verify `FETCH_HEAD` is `c996ed22f4edeac55857041dd5f0eb51ffd8a88b` and its tree is `83b0b8746659dccdebca99c105280b98767a877d`.

```bash
git bundle verify /path/to/handoff/web.bundle
git fetch /path/to/handoff/web.bundle refs/heads/cw1/final-native-cache-web
git rev-parse FETCH_HEAD 'FETCH_HEAD^{tree}'
```

Forward and reverse patch checks matched exact trees in an isolated index. To roll back this source delta in a clean copy, use the preimage commit or reverse the incremental patch. Keep local storage and IndexedDB. Reverting to the immediate pre-fix candidate restores its original CSS503 behavior. The browser rollback suite simulates a return to archived prior HTML/SW and checks both open tabs. Database, release and production rollback are outside this cache-only handoff.

`handoff/production-build.txt` records the local production build. `handoff/build-delta.txt` lists the two changed service workers. `handoff/source-verification.txt` has bundle and exact forward/reverse results. The previous Add-on manifest and SHA256 remain in `handoff/ADDON-SHA256SUMS` and REPORT A8 / A3. Artifact checksums cover these inputs.

PRODUCTION TARGET / LOCAL BUILD ONLY / NO STAGING / NO GITHUB ACTIONS / AUTOMATION OFF / TEST-NO-GO.
