# A3 — Independent UI-only production release gate — 2026-12-05 ICT
REPORT A8 + A1 + A5 + CW1. UI-only PREPARE/HOLD (not READY); P1 CORE VETO retained separately. Owner dispatch 985ac983bde13cd96b32d7211ee20adf6ed20e44 actual main at intake and recheck. A8 owns release; CW1 sole product integration writer. A1/A5 proposals/QA. No staging, no product edits, no live SQL, no deploy/merge, no Actions invocation, no Automation change. No new tests on seven excluded standalone routes. No claim of agent ACK.

## Actual production read-only anchor
Cloudflare API GET /accounts and GET /accounts/{account_id}/pages/projects (only filtered target metadata retained): tracuuhoadon, domains tracuuhoadon.top and www.tracuuhoadon.top and tracuuhoadon.pages.dev; production branch main; canonical deployment 7566d61c-7a4f-4de2-af12-f6d0509af147; environment production; ad_hoc; metadata commit c9086cfaaa6587132eddc7033b9851c745c2be52, commit_dirty false, deploy success ended 2026-12-03T12:45:03.431681Z (19:45 ICT). GitHub exact commit read succeeded. Metadata is not independent hash of served payload. This is rollback anchor, no rollback executed or tested. Recheck canonical pointer just before authorized cutover. No Cloudflare writes.

## Actual 16-path preimage audit of OLD combined CW1 patch
Read immutable 28a47e80495b8808006345d2bcd0e8340fde3674 CW1-P1-web.patch, Git blob 0518e71b3246cc753a45d90b166d816d54ca6761, historical independently verified SHA256 09a01761a33102c45497146b066db44681012453d5147b42b8dd4d689ac0b7ca (not recomputed this turn). Extracted index pre/post prefixes from each diff; queried GitHub exact production source file metadata. 5 existing preimages match, 10 mismatch, 1 new file absent at baseline (404). Table (path | old patch preimage | postimage | actual prod blob):
cloudflare/pages/build.mjs | 6889a4a7 | 1999f728 | a368a50bddc5771ece2c4b305f18322ad024aeee
docs/index.html | 836eb029 | 569dc8c4 | 98142a9c83fe3a41ff2dead626a3bd1e5222bf3c
docs/lite/index.html | d28ac8b3 | 2e8f5cb1 | 47f1509a72f1d9258291eebadce697b9a66bbc8a
docs/lite/sw.js | bd25ca1f | 8cc0fddd | 6e190838bc6ea5260d00cb82f5a7ccadbf511f53
docs/login/index.html | 3341277b | e685d291 | 6c4109b350491c9e2b59893a68d36fe64372cf18
docs/signin/index.html | b016a0da | e4520814 | f0387f0756b2c7ee5a5d02f617bbccead7834804
docs/sw.js | 7ddea55c | 6c3f2d40 | e9b794c40991644a026e6735d371cc01f9cb7871
docs/theme-browser-v13.js | f3b31f56 | 3fa9f1ef | f3b31f5689184d03ff79cb0364ee4d1c43838d4d
docs/web/account-embedded.html | 75af0b12 | dc0c5fb7 | 8e57ef96f151e9127fe518150fcf50b488206061
docs/web/date-range-picker-v1.js | 00000000 | e1c5c539 | absent (404)
docs/web/interactive-hover-v1.css | 6c5453ae | 8b327b37 | 6c5453aecdec8d9dbe3e30bbafd4ac26798ff8bf
docs/web/query-controls-v1.css | 5c915f41 | 89e1bf99 | 8722fb182e40842590dfbe3af62a2572eb041ed0
docs/web/query-controls-v1.js | b69fcbf9 | d45e7aad | 16b91b541f4544a94bdf5b4d751dd50ee096f975
docs/web/r138-layout-v1.css | 85d60790 | 2f77723d | 85d60790d9e2d5fff624e07de226c88e320751fb
docs/web/sidebar-avatar-v24.css | 1d277c55 | fe0f0497 | 1d277c551e07fa069ca0edde0b82e67fdd182c8c
docs/web/theme-unified-v12.css | 93a1fd26 | 0a32f6f1 | 93a1fd2651a249f50c6523eb2851c75753ee32a2
Reject blind apply of old integrated patch as UI-only. Changed script revision references to mst-sync in Root, Lite, login, signin, account embedded; SW context includes P1/P2 PDF and Vault V2 assets. This does not prove the as-yet-unreceived UI-only proposal has these faults. No patch applied this turn.
A8 original approved Web R1 receipt 314d12604cfe314e29f28185e2b6f8a85e78dbcc uses parent cd2870ca, 12 paths, patch SHA256 5fe660b14af741d3b5c424a79a693e484a5d1be528449f6d46b0a6a9c4ce768e (reported, not independently rehashed this turn). Library A8 evidence ZIP file_00000000067c8211a0a8ce3e37a68dd3 materialization denied (no authorized raw path), so do not claim new byte verification of R1. No alternative main substituted.

## Protected source anchor (actual GitHub production blob metadata, nine sample paths, not full inventory)
docs/auth-extension-bridge.js b42d4a3e3d6d51737f27e59642ba60bb68340f5d
docs/signin/r28/signin-auth-v1.js cfa8a3fee7defeccdec8d06e5e6d4fd37df6c591
docs/customer.js 3b395ad676320b2354358733d59309310e7dc360
docs/mst-sync.js 622c96dd838260eb16d36ba41f7d464b34e1f378
docs/mst-share-v1.js 0ee954fd2071cdb08c34d6b2329d7fbd66a102b7
docs/web/pdf.js d22bd9b7df8fab3d384d43f3165ce73f3ecf73c4
docs/web/web.js 998c132133572ca3f5720df31c83aca95e221165
docs/tendoo365-checkout-v126.js 8fb6da0cd43a2b34e3df49f3366c2b0b5a5b891a
docs/web/premium-shell-v2.js ab06dca30899e62c36b5a24f0c2011495ffbf0e5
Preserve core behavior, default exact-byte protection unless explicit scoped UI-only hunk reviewed. Full candidate diff still required.

## Candidate intake and remaining gates
Recent main commits checked twice; latest dispatch 985ac983; no new A1/A5 UI-only candidate receipt found. AI Memory branch search "ui" empty; hddv UI branch search historical branches, no identified new handoff; recent Library listing shows older A1 integrated QA and A5 PWA evidence only, not a proof of exhaustive absence. A1 cd800785 115/115 component, A5 47cf0fe6 22/23 mock, CW1 0f9e33da production build on P1 Web b071ea67, none transfers to new UI-only release. No UI-only candidate tree, patch SHA256, build manifest, rollback patch or raw tests available at intake. New candidate gate BLOCKED, not a FAIL of absent artifact. No runtime or build attempted on unspecified candidate.
A1 handoff: exact baseline above, minimal UI-only changed paths/hunks, source tree and forward/reverse patch SHA256, full manifest. A5: local production build deterministic manifest, compare against same baseline build and prove no unrelated output/core or endpoint/dependency changes, Root/Lite asset URLs and SW declarations consistent, preserve cache scope and no private response cache; old/new client compatibility, offline/online, rollback and reforward, raw logs. A2 targeted Auth smoke if shared HTML changed. A3 checks changed-scope approved UI, protected blobs and whole-tree path diff, compatibility with existing production Add-on/backend, reverse patch exact tree, mixed cache lifecycle, and approval separately; no need to close unrelated P1 RED if independence demonstrated. Keep Add-on out of initial Web/Lite release, no P1/Vault/Legal/backend changes. A8/CW1 coordinate integration and ensure production pointer remains same. A8 owns approved cutover and rollback, Owner direct Chrome acceptance. No claim actual deployment or complete UI acceptance. P1 core VETO retained; UI-only HOLD on missing evidence, not automatically vetoed by core.
