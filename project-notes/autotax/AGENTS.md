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

This rule is project-specific, not a directive for the upstream ai-memory software itself.
