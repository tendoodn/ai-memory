# AutoTax — Claude Code technical onboarding
Owner selects A8 (Leader), Claude Code and Codex CW1 (technical executors). Current authority: project AGENTS at 68cbe772acbbf9b223fcb266d04f67a1968168fe; check latest main/ACTIVE-TEAM before starting. No ordinary Claude chat, no new scheduled tasks. Equal skill/tool/resource authorization, actual access preflight required.

## Install and study
Canonical source: tendoodn/ai-memory/project-notes/autotax/skills. Immutable skill content snapshot 8ce8cd57120059c417b4dfaf6a6df1f3663d011e; installer Claude Code support b11b869a5b38fcb679da1d2ac4e2d019a578bb83. From trusted checked-out ai-memory, use Python 3:
```sh
python3 /path/to/ai-memory/project-notes/autotax/skills/install.py --client claude-code --workspace "$PWD"
```
Windows PowerShell: use python with the actual ai-memory script path and --workspace "$PWD". Default client codex remains .agents/skills. Claude Code installs to .claude/skills/<name>/SKILL.md. For offline use --custom-only; seven upstream skills then remain NOT_INSTALLED unless independently recovered from verified pinned sources. Read actual relevant instructions/references even if native discovery unavailable. Do not overwrite different installed skill folders, change unrelated settings or commit installed copies into product repos. Preserve upstream licenses; installer does not execute upstream scripts. Installer readback verified, execution in Claude Code not yet verified.

## Inventory — 12 custom skills
- autotax-atomic-engine: owner/session/epoch, concurrency, SQL locks, quota, ACK, Tendoo idempotency; blob 6f334281f1ad340e0040abfc99fb11eed91c7e13
- autotax-clean-code: dependency graph, safe removal duplicate HTML/CSS/JS and listeners; d3c9ab75e377af08cb6d054ceba34ed46f66d534
- autotax-invoice-integrity: invoice/XML/PDF/Excel/Tendoo fidelity, current Owner policy overrides old PDF text; 2d652c854c553c33782d6b333532e2d24a8f9350
- autotax-memory-guard: byte/count budgets, lifecycle, retained heap and workers; 0c16821af992b5aeb5b78b743785eea58a35f888
- autotax-network-engine: safe single-flight, authority, retry, IPC, owner cancellation; d82f72155f0e6d52ce5f7e5a7750a1beee85f04d
- autotax-performance-engine: measured baseline/CPU/RAM/worker/WASM, no speculative second engine; 3f4eb5567e89c82372cc69242e915876408f45f6
- autotax-regression-guard: exact tree/evidence/raw-adapted-real QA, no self-approval; 2249e9ca2b822d5c3c69f4756a812e41612a34e9
- autotax-render-engine: DOM/layout/paint, bounded visual updates and approved UI; 19b9c715c03d49263a82f6335d9665e08be63d8c
- autotax-runtime-profiler: p50/p95, long tasks, CPU/RAM, actual measurement; 94ea27e0d36035fa79944fb361ed17e90acbce56
- autotax-storage-engine: IndexedDB/CacheStorage, offline and owner/MST scoping; 89f38d81dcbc142770baa816c9053a68e1740d6a
- autotax-task-scheduler: bounded queues, yielding, backpressure, cancellation/ACK; 217247eabf59c8cd8823f766aabfc4e7fdad9cc8 (product scheduling, NOT enabling Automation)
- autotax-team-orchestrator: exact handoff, no writer conflict, A8 sole Leader; d91d21b687364bec9e3d6769b673bdf58bf96230

## Seven upstream skills
Exact repository/ref/path/blob in upstream-lock.json e4808fb272cd17567e65394e6f3464bd45d97afa.
OpenAI: playwright, security-best-practices, skill-creator.
Cloudflare: web-perf, workers-best-practices, workers-profiling.
Supabase: supabase-postgres-best-practices.
Study atomic/security/Postgres/Worker/regression first; network/storage/invoice-integrity next; clean-code/render/memory/performance/profiler/task-scheduler when addressing affected scope; orchestrator and skill-creator for consistent evidence/reusable knowledge. All available equally. Legacy role labels are historical, latest project policy controls. Performance goals not results. PDF override 0164fe455be5ffd928af3c26dd4dbd44bea4e135: issuer deferred, three active tiers, official renderer unchanged.

## Current exact work and handoffs
CW1 integrated candidate eb61437fdcac4c0eb87cbbee11b48078c2187c32 (Web898917a86a603d1210e5bea322fd5b2894a4e82f/tree833da57328797dbc529cb2cda1840232853868bd; Add-on66e9c21c60a1f7f4123fcc7466bb94264937a607/treea6e4d2e782d2febb8693c9ffd32de23142ec0a7e; packager f6c58e4951ca32b0108e9a80bcc878e3f0b8398a/tree35e823148d9614bc4d75e4a84ad83979673165c7). Recover complete parent chain, not product main substitution.
A4 SQL base69984ccef15043fc7798e1abcada389c474328e0, ACL review delta d0a6389c0cb249e42aef8bd826162e0cedb363d2, partial handoff7a2cb7d295e3b7521332704fdcff0278764f525c; native PG17 runtime files at dd94c26edeac9b64383a7910a45d3dd6666f679f project-notes/autotax/patches/cw1-a4-pg17-runtime-20261205/ (verify bytes/provenance/smoke; publication not local execution).
A2 issuer proposal5c63e8e67547fb47c08cc8fbbcb8b2902e5ceadd + wrapper delta98ca7dd88cf795920ccb6d7b01a28755c1966eca.
A3 technical QA bbaa63a580277e2d5934fac50b671ddaf8c26a7f + 67fc26f26a638748ca67918785b7c7b32e174e0a.
A5 15-case ledger3f646c41b17fffc311b07d959afc23ee74c962c2: H01/H05/H09 real policy issue, 9 fixture, H13 open, H14/H15 stale literals need behavioral test; no blanket waiver.
A6 legal rebase8ce8cd57120059c417b4dfaf6a6df1f3663d011e, archive SHA256 e09fba4af3a97892cba6db2cd9eb2bef0fdc5f3e2f3c6c3f59634d1ccb4c0e9d, https://drive.google.com/file/d/1kyyz4YvO-h4UMgtSrTrnJVFbAk6k5gu6/view . Old legal handoff487697cfc1408240173d87ea8badc6fcd072ade6. Do not blindly apply original patch over rebase.
Claude Code primary: actual isolated PG17 SQL/prerequisites/ACL/fences/legacy all-writer/rollback, legal source/API/checkout and independent review CW1. CW1 primary: XML fallback/15 regression, Vault Worker/issuer/WebAuthn/scoped JWT, final integration/packager. Both cross-review non-author exact changes; A8 final gate; preserve A3 outstanding findings/VETO. Owner physical devices and actual invoice/ZIP after TEST package. No self-approval, shared path collisions, production migration, deploy, payment, secrets or policy bypass. FREE ONLY / NO GITHUB ACTIONS / AUTOMATION OFF / TEST-NO-GO.

## Receipt
Report actual access, skill count/read/installed statuses, tools and versions, verified runtime and exact baseline, proposed file ownership, actual patch/tests/SHA and blockers to A8/CW1. No assumption of tool/account parity or actual Claude Code installation. Continue feasible technical work in authorized workspace. 


## OWNER CLARIFICATION — Claude Code Web ONLY (05-12-2026)
The selected specialist is **Claude Code Web at https://claude.ai/code**, running in its cloud workspace, not local CLI, desktop, IDE or ordinary Claude Chat. A8 + Claude Code Web + Codex Web CW1 remain the trio. No local Windows installation, Owner terminal commands, or local computer dependency. Official cloud setup reference: https://code.claude.com/docs/en/claude-code-on-the-web . Owner connects approved GitHub repositories (tendoodn/ai-memory, tendoodn/hddv, tendoodn/tax) using supported account UI if not already connected; do not assume ChatGPT connectors or credentials automatically carry across platforms. Cloud access/plan/network/tool availability must be verified in actual session, not promised as unlimited free. Use existing authorized plan, no new purchase or paid infrastructure. Claude Code Web should discover the actual workspace, recover verified AI Memory main and exact candidate parent chain, run the existing Python installer **inside the cloud VM** with actual paths, --client claude-code and explicit workspace. If network or multi-repo access is limited, recover pinned skill files and runtime from approved accessible repository/artifact paths; use --custom-only if necessary and record the seven upstream statuses separately. Read instructions directly if native skill registration is unavailable; verify installed files and actual discovery instead of claiming installation. Persist reproducible source/skill/runtime recipes and evidence in approved private shared resources; do not assume ephemeral cloud filesystem survives sessions. No scheduled tasks, no auto-fix automation, no permission bypass, no forced merge, no CI. A8 coordinates exact scope, cross-review, final gates; existing P0/P1/P2, legal, PDF and Owner runtime acceptance policy unchanged.


## FINAL OWNER OVERRIDE — CC1 LOCAL WINDOWS DESKTOP
The former Claude Code Web-only section is historical. CC1 is Claude Code Desktop, selected environment "Máy tính này", on Owner's Windows PC. Use actual chosen workspace (recommended C:\AutoTax), inspect before cloning/reusing ai-memory, hddv and tax as separate repositories. Keep local changes and unrelated configuration. Run the existing installer from actual ai-memory checkout using Python in PowerShell, e.g. `python .\ai-memory\project-notes\autotax\skills\install.py --client claude-code --workspace "$PWD"` when PWD is the common workspace. Verify skill discovery in actual selected workspace; if working from child repo, ensure the relevant project skill path is available, no silent overwrite. Read all 12 custom and seven pinned upstream SKILL.md and necessary references; installed/read/applied statuses are separate. Recover missing tools with approved free sources and verified versions. Native Windows PG17 or verified WSL Linux runtime where available; Linux amd64 archive cannot run natively on Windows. Don't install WSL or make system-wide/admin changes without appropriate permission. Keep test Chrome profile separate. No direct local machine control by A8, no assumption that GitHub/Supabase/Cloudflare connectors are shared. Use supported existing authentication; request Owner only when login/approval is technically needed. No secret in Git or transcript. Commit/push review branches and evidence when safe under NO GITHUB ACTIONS; no product main merge/deploy. See latest AGENTS and ACTIVE-TEAM for task split and gates.
