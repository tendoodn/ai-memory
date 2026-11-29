# AutoTax unified Add-on — 2026-11-29 — TEST / NO-GO

## Owner scope and anchors
Web main/last verified Cloudflare production 271bc769427cc624b9463da6420ba9197845ff14 (prior deployment 79/79, 14:21:36 ICT). Add-on main 517bb0df5ccbec333bdb17c1c892dc2c6da50b4d unchanged. Start from candidate ae701b99195e210e3c9d822e189128117685c7e7, NOT old main. New branch fix/unified-addon-excel46-20261129 at 1fda168368cf909681d7e08040eed3d31e58074a. No official release. One Add-on (official/) replaces planned two editions; keep old no-cloud source as rollback only.

## Changed files (official only)
web/report.js: exact canonical Web header, default/full order, widths, custom projection.
native-runner.js: full mode projection and xmlFields preservation for late detail fetch.
index.html: default 46 label.
web/cloud-xml-addon-v1.js: paid entitlement RPC autotax_cloud_status_v1 through License.rpcForOwner, per-owner/MST cache/coalescing; shared/nonactive/unknown denied cloud XML access; local→Cloud→Tax reader unchanged.
tendoo-direct-api.js: skip checks, do not wait for all SKU on manual click; retains forced draft on missing SKU, journal and one POST/readback. background.js: skip check for native ticket events, corrected comment.
UNIFIED-ADDON-CANDIDATE.md: scope/status.

## Actual evidence
Connector JS syntax parse of 5 changed JS files; 4 projection cases x purchase and sale compared against exact Web source, equal including widths, 46/62 counts. Mocked paid status active cache, never_enrolled denied, shared denied. Executed extracted actual aiCreateNH with injected mocked dependencies: manual partial (1 GET, 1 POST, forced draft simulated); automatic partial (4 GET, 0 POST); manual linked (1 POST, simulated imported); skipped (0 POST); existing journal (0 POST); unknown POST (1 POST, UNCONFIRMED), repeat attempts no duplicate POST. These are isolated connector tests, not a live Tendoo receipt, local Node suite or actual XLSX export. No claim of production mobile login success. Mounted templates available: older 45 and 62 files, not identified exact final 46/62 template revision; source parity checked, real workbook still pending.

## Blockers and remaining
Local Node v22.16.0 exists. git ls-remote https://github.com/tendoodn/tax.git HEAD failed: Could not resolve host: github.com. No complete authorized checkout; do not invent ZIP/CRX or use Actions. No live browser/Tendoo account acceptance performed. Need full local checkout and regression suite, real purchase/sale workbook export vs owner final template; validate skip/resume/batch/duplicate, exact partial-SKU create and actual draft readback; test active and unpaid Cloud and account switch; verify PWA login on Android; audit unused HTML/CSS/JS and measure Web performance with authenticated browser. Check backend Cloud status response and actual Worker authorization, unknown does not enable Cloud. Use existing signing key securely for CRX3, no new key; unpacked ZIP first. Preserve manifest.key and extension ID. Do not touch old no-cloud edition except authorized retirement after acceptance. No new Web production change this session. No live mutation or customer data changed. Do not remove tests or deploy based on mocks.

## Next-agent prompt
Read project AGENTS.md (permanent NO GITHUB ACTIONS / LOCAL BUILD ONLY), latest XML recovery runbook and prior QA15 rules. Checkout exact tax 1fda168368cf909681d7e08040eed3d31e58074a in isolated local sandbox. Complete the above checklist, retain one official/ release target, validate actual signed original XML/PDF fallback policies and no VAT AI gate; never use old tax main as base. Build locally and record commands, artifacts SHA-256 and real test results. Obtain acceptance before official rollout. Update AI Memory at session end; no background promises or fabricated success.

## Latest consolidated receipt
See [SESSION-HANDOFF-20261129-LATEST.md](SESSION-HANDOFF-20261129-LATEST.md) and [CHECKPOINT.md](CHECKPOINT.md). Connector binary file retrieval works as base64; zipball endpoint rejected. No new source changes, package, or official release after candidate 1fda1683.
