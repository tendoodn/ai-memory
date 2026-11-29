# AUTOTAX — PERMANENT BUILD POLICY (2026-11-28)

Owner's explicit directive: "không đụng đến github action vĩnh viễn ... tự tạo môi trường riêng build".

Scope: AutoTax Web (tendoodn/hddv), Add-on (tendoodn/tax), related AutoTax packages and all subsequent development/handoff sessions (ChatGPT, Codex, Claude). This is a standing project rule with no expiry. It supersedes every earlier QA15 or other handoff instruction to use GitHub Actions/CI.

- NEVER use GitHub Actions for AutoTax. No creating, editing or restoring workflows, no dispatch, re-run, reading/polling Actions runs as a build/test method, no Actions runners (including self-hosted), no Actions-based build/package/deploy. Do not substitute another hosted CI pipeline by default. Do not use GitHub Actions as a fallback when local DNS, checkout, dependencies or tooling fail.
- GitHub remains source control only: source retrieval, branches, commits, reviews, exact SHA and handoffs. Before pushing, avoid triggering existing workflows (use [skip ci] where applicable; if not demonstrably safe, stop and report). Leave existing historical workflows and repository-wide settings alone unless the owner explicitly authorizes changes. The sole cleanup authorized in this correction is removing the newly introduced QA15 candidate workflow; removal commit d327c309c9052a2e29a6fb1bf25be06a0b34b56e. Do not restore it.
- Each agent must create its own isolated local/sandbox build environment (local checkout or authorized source export pinned to exact SHA, separate working directory, pinned Node/toolchain/dependencies, temporary test data). Run syntax checks, tests, build, package, SHA-256 verification locally. Use browser tests in authorized Chrome/Coc Coc environments; never bypass browser policies. Keep build receipts with exact source SHA, commands, runtime versions, real output, and artifact hashes.
- If a complete authorized checkout or local build is unavailable, report the precise blocker and retain TEST / NO-GO. Never fabricate a PASS, silently use old main, deploy, or fall back to Actions.
- Existing Cloudflare hosting/approved production deployment is a separate concern, not a substitute for local build or QA. Do not modify production, staging bindings, release, or data without the existing explicit acceptance and rollout approvals. No change to other QA15 acceptance rules (PDF original/fallback, vault, Cloud XML, Mini, Tendoo, CSS, manifest key/ID and Drive retention).
- Every subsequent AutoTax handoff must explicitly carry forward this permanent NO GITHUB ACTIONS / LOCAL BUILD ONLY rule. Prior FOLLOWUP-6 CI diagnosis instructions are superseded: do not diagnose or rerun its historical Actions job.

- Every AutoTax development session must end with an updated AI Memory handoff, including an explicit next-agent prompt, exact source hashes, changed files, test results, limitations, release status and permanent no-Actions rule. Do not claim unverified completion. Update the candidate CHECKPOINT when safe without triggering deployment; otherwise record why it was not updated.

## Permanent Tendoo AI ticket / NH policy (owner 2026-11-28)

- NEVER reintroduce AutoTax VAT/GTGT checks, rate comparison, inferred VAT values, automatic VAT selection or update-extract-product/rate-list calls in AI ticket and purchase-order (NH) creation, resume, verification, save-draft or import flows. Remove obsolete planner, imports, hooks, flags and user-facing VAT gate messages; do not merely hide or disable them. This applies to future AutoTax Web/Add-on development and handoffs.
- Ticket checks linked SKU counts and authentic ticket/account/store identity, not VAT. Financial decision is the verified original invoice total versus Tendoo's server-calculated final VND total: equal permits import with existing safety prerequisites; any nonzero difference saves an unpaid draft. Missing/unreliable total cannot be accepted. Draft needs a verified final total and actual persisted NH state, not per-line VAT evidence. Preserve identity, real linked SKU/UOM, supplier, permissions, payment/stock safeguards, idempotency/journal and actual server readback; never mark success from a click alone.
- Do not delete original invoice VAT/XML/PDF or modify tax amounts computed by Tendoo. Keep supplied tax fields as provider transport only when available; omit missing fields rather than manufacture zero/default rates. No changes to PDF rendering or non-AI accounting reports as part of this rule.
- Followup-11 is TEST/NO-GO. Do not roll out or change main/official source until existing acceptance and explicit rollout approval. Later releases must inherit this policy, not restore old VAT code.

This rule is project-specific, not a directive for the upstream ai-memory software itself.

## XML recovery backup and narrow PDF exception (owner 29/11/2026)

- Before investigating XML regressions, read `XML-RECOVERY-RUNBOOK-20261129.md`. Preserve known rollback anchors and test evidence; do not repeat speculative broad ports or clear customer data. Treat gateway 429 as unproven until diagnosed, and never bypass entitlements or rate limits.
- Owner explicitly permits the eleven-row GTGT rebuilt PDF summary only (see `VAT-PDF-SUMMARY-11-ROWS-20261129.md`). Preserve other template elements, non-GTGT and issuer PDFs. Do not couple this feature to XML/Cloud or modify Tendoo tax policy.

## Unified Add-on and manual Tendoo ticket (owner 2026-11-29)

- Ship ONE Add-on only, from official/. Cloud-enabled users: valid local cache first, paid authorized XML Cloud next, existing Tax fallback on miss; users without Cloud: local storage and Tax, no XML Cloud reads/uploads. Determine entitlement from server and MST/account scope, not edition name or rollout metadata. Preserve existing storage and signing ID. Historical official-no-cloud/ is rollback/reference only, never a second release target.
- Both purchase/sale detail sheets use the same owner Excel 46 default / 62 full contract and widths as Web 271bc769; preserve XML values and existing invoice colors and first-row-only totals. No changes to PDF or retrieval semantics beyond entitlement gating.
- A trusted manual Create NH click on an identified ticket must not be vetoed for missing linked SKU count. Automatic create still requires complete linkage. Incomplete SKU is draft-only safety; actual amount mismatch uses existing draft policy. Preserve verified invoice/PO/store identity, no VAT gate, journal, one POST and readback. A skipped invoice must not auto-create or join bulk import; explicitly resume it via Nhập hàng lại.
