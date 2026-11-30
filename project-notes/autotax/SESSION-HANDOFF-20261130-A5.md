# A5 — 30/11/2026 — TEST / NO-GO
Scope closed for local drafting. Owner and real P0 acceptance mandatory before integration. NO GITHUB ACTIONS / LOCAL BUILD ONLY. No deploy/package/remote Web branch/DB/RPC/migration/production/staging/TP Office/CHECKPOINT/HTML/SW/cache changes; preserve PDF/Excel/Tendoo/Cloud.
## Anchors
ai-memory initial 7d33d8cfe11b0926b04fcaf1237a894554fefafc; scope registration f9ab4e8e3ef50649a10bd777e630f94205840bac (expected-parent 1e40113140fba37c75ac8a0cd7624fccf4c9ee90). Handoff preserves concurrent changes. A8 owns CHECKPOINT.
hddv main bcce8d96230339c79bdb331b2159a11cdb21eea6; paired 346de5e3af530a48598fe2cc8361133d2b5f9e50; tax unified 81e775b03172e8a09bf5ca0b85ab60339a2a728d. All unchanged at final check. A dec3f7e1d9a163e8f8ce3af4cbe83dbb118b8113; B ec5693799036110f52bcd0b10dac7b816c6086f6. tax/main 517bb0df5ccbec333bdb17c1c892dc2c6da50b4d read-only. Manifest 1.3.0.28/1.3.0.4.18, ID mkiaplokedmdchiblhfgjgopbfnibhij verified from public key, untouched.
Read available AGENTS (root/project), .cursorrules, CHECKPOINT, W1/R6/R7/P9/SHARED-AB-INTEGRATED/PDF-EXCEL-PRODUCTION handoffs and scopes. W2/QA3/R4/R5/P8/X10 and WORK-SPLIT-A-STREAMS absent at observed HEAD. A4/A6/A8 disjoint. No real P0 receipt.
## Local source and patches
git ls-remote https://github.com/tendoodn/hddv.git HEAD exit 128 DNS failure. Checkout một phần via authorized GitHub API exact base64 blobs, verified git hash-object. Private temporary Drive transport docs trashed, no sharing edits. Paired Web 2 product files + 7 dependencies; tax 52 tests + 84 dependencies, 7 old paths absent. Node v22.16.0/git 2.47.3. Synthetic local base cbb0c2bb330c1b8a52ba42d9784870bce5f5fc53 not remote SHA.
docs/web/web.js 3a5e3a767bd31e9f360c34d2351dbf88d7aee1ce -> 8e5a553233a9c774ba344046901352a0f457153e; docs/customer.js ed675001d5145aa0d79b1a2fed14f9883a555c4f -> 489fb58ab468d1d5d9b1994b04b52d2b45d8c485.
- 8ac98d04853d8eef041ac8e7bb1a5c145395fc84: remember MST once only current complete scan, no stop/skip/quota/XML error/unsaved; separate from existing scanCompleted UI marker. Ordinary cached incomplete list excluded; owner must confirm persistence policy.
- 7fa8ae04658784025f6f2d678d1d26a291aa8685: TRACUU fail closed for same owner on error/missing, explicit free_only bool and current owner/epoch only; search entry/active-scope guards. Preserve single-flight, parallel RPCs, shared profiles, server MST/quota validation and post-search refresh. No durable cache or RPC reduction.
- a436245173c76d2ec7b29b5d54c12094347c2a0a: per-order statusPromise; session owner binding, stale QR/order/owner/Realtime/balance guard; confirmed cross-tab logout/different owner closes, same owner stays. Preserves polling 6/15/10s, late webhook and channel lifecycle. Extra auth session read, not entitlement/TRACUU RPC.
2 files +51/-14; local commits [skip ci] [CF-Pages-Skip]. Rollback revert individual commits in reverse order, no remote reset. git diff --check cbb0c2b HEAD and node --check both JS exit 0. Sequential git apply --check + git apply all patches on pristine bytes PASS; exact final blob hashes match.
## Actual test receipts
Same VM fixture actual extracted functions with mocked UI/transport, no real browser or live bank.
node /mnt/data/a5-results/fixture.mjs /mnt/data/a5-base -> exit 1, 9 PASS 19 FAIL.
node /mnt/data/a5-results/fixture.mjs /mnt/data/a5-work -> exit 0, 28 PASS 0 FAIL.
Covers scan complete/error/stop/owner/skipped/incomplete/XML/late TRACUU; tier error/missing/paid/free; payment pending/paid/close/replacement/expiry/late webhook/disconnect/reconnect/logout explicit & cross-tab/owner/out-of-order; actual buy and old channel callback.
From /mnt/data/a5-regression Bash:
mapfile -t tests < <(find tests -type f \( -name '*.test.mjs' -o -name '*.test.cjs' \) | sort)
AUTOTAX_WEB_ROOT=/mnt/data/a5-base node --test "${tests[@]}" > /mnt/data/a5-results/regression-before.log 2>&1
AUTOTAX_WEB_ROOT=/mnt/data/a5-work node --test "${tests[@]}" > /mnt/data/a5-results/regression-after.log 2>&1
52 files each, both exit 1: 79 cases, 61 PASS 18 FAIL, no cancelled/skipped/todo. diff -u regression-before.log.failures regression-after.log.failures exit 0 identical failures. Initial missing-font dependency recovered exactly; intermediate one new VM FAIL corrected in product code, final rerun no new FAIL. No tests edited.
## SHA-256 receipts (download from A5 chat; paths session-local)
A5-01-recent-mst.patch 2a7f043d0ae79ed2f26eb21edb62614f1f31a1cf97ae2589626b33553f81c47d
A5-02-tracuu.patch 82bcf3e4145648a833b4af8ce3d87ef28f08a35c6d11a71956ade9dcb9f3dcf6
A5-03-payment.patch e28190afd6404e1b2cb6bfb98853d266713f78fc2905bd820211aba3d2d3ba0f
fixture.mjs 6a3358a94f7cd331bf4ac2fbfd4784ea6471126b01096d489344e1c3102ff728
before.log d7c43627902bfca3f5d4eea6e3613f1dd05ce3b32658ed88cf928fbe3e91fcf3
after.log d41dbac5afcafe2b97d8713a3a843dafb032b9c77f45dc1b8fa4774af1f07e1d
regression-before.log d0b03eb9d046fc667a0165c7ddb6fc18ad0ddc77de6303335e2580ff3309680c
regression-after.log 16e3de04d1c2be70902785d7a6d22aa4b38177bf240eaa5739eae696e4c34f08
## Remaining and next agent
18 baseline FAIL remain, recent-mst-fastboot-v144 Add-on regex outside scope. Full checkout/real browser acceptance not done. Mocked refresh/transport not proof of all races; zero-cost activation popup on owner change not independently tested. No production metrics measured, no attribution of cumulative stats. Cần bump cache by A1 owner only. Any server work outside scope.
Next agent: read latest docs/scopes and verify true HEAD. Download patches/fixture/logs from A5 chat, verify SHA-256. Owner confirm MST persistence policy and approve each patch, obtain real P0 acceptance before applying to compatible current paired base; do not merge divergent whole branch. A1 handles cache bump. Real mixed-version browser tests payment/owner/logout/late webhook and MST; rerun unchanged 52 tests, resolve baseline failures with owners. NO-GO until real acceptance. NO GITHUB ACTIONS / LOCAL BUILD ONLY.
