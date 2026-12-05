# REPORT A8 + CW1 + CC1 — A3 FINAL P1 INDEPENDENT QA & VETO — 2026-12-05 ICT

Owner temporarily reactivated A3 for independent P1 QA only. A8 sole Leader; CC1 sole backend writer; CW1 final integration writer. Mandate 6cf1d1265232998fe9a51e17ee964ea97ef3f1f9. Read actual mandate, latest project AGENTS (blob 9c8697ee2b0ea058d80b120d16717e4204fbcc21), ACTIVE-TEAM dispatch, relevant CHECKPOINT, Skill Pack README 27615bbd57ff4589dd23f30a3ad97f9eee14c52d, upstream-lock e4808fb272cd17567e65394e6f3464bd45d97afa. Actual relevant custom skills read: regression-guard 2249e9ca2b822d5c3c69f4756a812e41612a34e9, atomic-engine 6f334281f1ad340e0040abfc99fb11eed91c7e13, invoice-integrity 2d652c854c553c33782d6b333532e2d24a8f9350, network-engine d82f72155f0e6d52ce5f7e5a7750a1beee85f04d, Supabase connector skill. Root AGENTS and project history fetched/relevant sections reviewed; output truncation means not an exhaustive fresh read of all lines or all 19 skills. Current Owner policy supersedes historical issuer PDF rules. No staging query/build/replay; no route-specific QA for /hddt /pdf /tp /baogia /mst /k /ms or descendants. EXCLUDED_BY_OWNER, not PASS. No source changes, migration, build, deploy, merge, GitHub Actions, or automation operation.

## Exact intake and independent checks
CW1 evidence 28a47e80495b8808006345d2bcd0e8340fde3674, directory project-notes/autotax/patches/cw1-p1-exact-pair-20261205/.
Web 1822ccd3ec92defdc294763ca60c12d4dc192220 / tree 93086b3a4b016ffc131e86853c5d612fb384777b / parent 053f134d9b0edec91aaef649455883ffb719e3c8.
Add-on a9b5c020b83fee8993eb06167510b799ff2a1c33 / tree d6a60636d1f86c27b8e37c9db941676ac4842d53 / parent 408e9ef474043d51cfeddf3ecd3d5cfc8ccd9474.
Independent raw byte SHA256 8/8:
- addon bundle fcb6bdefc96e01c20f1cca47059e3600efe712238c17ce35bfcd7df499913d49, 2294 bytes.
- addon patch 730e84245daea466e3d26f1f70e9a9488d5d10b49dea2f96b2c9268afeced2a3, 30165 bytes.
- web bundle e0ff1dec4c01ebf6a49adab50f6a67eb8f886bce159700ddb046892d0c4a9885, 12941 bytes.
- web patch 09a01761a33102c45497146b066db44681012453d5147b42b8dd4d689ac0b7ca, 82133 bytes.
- REPORT-A8-CC1.md 5b66fb3eba9177edfb12b8bfc4b83ae720c497dd0f9d3f38f7489add6e981115.
- TREES.tsv 6f7acfd09669465a73eb33f185af8aed2ec642b89f6ea3ff4ce450575c456e58.
- pair-local-evidence.tar.gz 3399117870bcf24067ab2988bb978b2d591524f5a36bb19ec19fafaf888bc36f, 9125 bytes; decompressed 40960 bytes, 11 tar entries including directory.
- verify-pair.py c259b62a04184a04ed087711342d47ba474e0e98e49211022439db4fbde31b83.
SHA256 and SHA1 abc known vector checks PASS. Independent pack parser decompresses 25 Web and 9 Add-on records, correct record size/end offsets and trailer SHA1; commit SHA1 recomputation 2/2, tree pointers 2/2 exact. Incremental REF_DELTA base objects needed (22 Web, 8 Add-on); not full Git worktree, not native git bundle verify. Direct exact product file fetch returns HTTP404 for both candidate refs. Local pg_config present but postgres/psql unavailable. No claim final worktree reconstruction or PG execution. Earlier native runtime evidence not used as actual local install.

New A3 deterministic source diff assertions 14/14 PASS: 9 new-revision HTML assets per Root/Lite present in corresponding changed SW declarations; new cache namespaces root v320/lite v312 with 20261205-final-core1; old replaced UI/MST revision absent in added lines; 22 changed paths none excluded routes or migration; no manifest delta; background Side Panel windowId and worker wake changes, approved CSS build guard pin. These are static diff assertions, not whole-source integrity, not browser behavior or production build. Raw log:
project-notes/autotax/patches/A3-FINAL-P1-PRODUCTION-QA-20261205/source-delta-and-historical-red.json @ ec1bedc268c2b6543b868caeac4ced019cabdf19, blob a1e5eb922230e21ea842cb203ff500f4d5d69597, SHA256 e681fb928275fe4c4cd746716313ac04fd9ab08bd6cab641b14b3acbf25376fd; immutable readback PASS. Includes production historical failing cases verbatim from CC1 JSON, explicitly NOT_RUN by A3.
CW1 tar original raw logs inspected: two failed build attempts (old LED marker and rail CSS assertion) then local mode=staging 343 files, Node24.22.3. Retained historical only. Writer reports 12/12 Web UI and Add-on134/134 manifest 71149adbc39324cfa3aa912c3a7c15a33be6319c72f0a4fbffe8b40520a41773, pair forward/reverse PASS, Side Panel9/9 MOCK. A3 has not rehashed all 134 files, run native MV3 or built production. Do not claim those results as new independent A3 PASS.

## Production compatibility — READ ONLY actual
BEGIN READ ONLY / SELECT pg_catalog metadata / ROLLBACK on production only, PG17.11, transaction_read_only=on. No routine invocation, account rows, credentials or mutation. Five exact A8 catalog bodies MD5 and ACL/owner/definer/effective execute fields match 5/5:
adjust_package_lot_v32 15d588d27c76871e0c1bf5c860ef3b9d; hard_delete_v211 b16b8756d459269e5832b79f8322891f; claim_purges_v2 b078caa46889d868185858bc0a72d83c; fence_purge_v2 93d32e7b42e4768dfab0e91f91cb7348; mark_purged_v2 bf506ed5218bc43648a0fd2c41e387d2.
Hard delete restricted postgres/service_role, anon/authenticated false. Combo suspend BEFORE DELETE ad8dbb798dfb8f41b808da556fd92ab7, renewal allocation BEFORE INSERT 0ac117aa032044907588c0ac943633b1, v127 577f1f4bce5beb7d3ef375189f987b04, v129 2e5b67e500b3ff1135f96f3fed07e068. Five relevant noninternal triggers enabled O. No Vault V2 snapshot/replace/guard or writer fence routine returned. P1 dependency ledger (2b0a56e87708ab5a85cb77dc71e4953f56e21d49, blob ecb0114bee00db5bf6640daa6e430018c9161f77) requires V2/fence even with P2 disabled. Production compatibility BLOCKED, not a newly run destructive test. A3 query and observed normalized raw catalog saved:
project-notes/autotax/patches/A3-FINAL-P1-PRODUCTION-QA-20261205/production-readonly.json @ 92ea886d05dd032039018310e24ef01c9b4a4f63, blob d2abc244b645e43dc4d32452b9b875856aa9e48b, SHA256 79eb3de5403a90ab4b8f5e1b4c07aefc1c08b738055df2d994b404d779682340. Readback PASS. First parser attempt failed matching explanatory boundary; corrected parser and repeated read-only query, no effect on target.

## RED and gate matrix
CC1 branch rechecked immediately before report: fbf73fb57036185303840e29ca3211367c6afa4f, no post-fix RED-2/RED-3/L3 handoff found; CW1 branch remains 28a47e80495b8808006345d2bcd0e8340fde3674. Prior CC1 r5-writers-results.json blob 5fcbf31d10b9ca14db23fec92ac08ef125326a8f, SHA256 ab51a91ecae92dc4ccf52d8153d69cb50db18ca3d7a3ea70a27f5aff2088a717, 39 production-shape cases (34 PASS, 5 FAIL) from earlier writer suite; not a fresh A3 run. Raw original remains in immutable CC1 evidence. No replay of excluded target/route cases. Historical failures:
- RED-2 S1b/S1c/S2b FAIL: combo companion BEFORE DELETE modifies row scheduled for same delete, admin/Auth cascade aborts; post-fix acceptance BLOCKED. Test both paths, orders, residuals and transactional rollback, preserve ordinary revoke.
- RED-3 R3b FAIL in historical mixed RAW/SRC fixture: paid duration remainder restore renews twice and loses slot with restored flag; exact production v32 now captured/matches, post-fix replay BLOCKED. Require same lot ID/expiry/capacity, allocation count unchanged, restoration atomic, rollback and repeated attempt.
- L3 FAIL in historical adapted timing pin: opposite grace locks multi-MST v127 vs purge claim, deadlock in one order; exact claim body now captured/matches. Require concurrent both orders, no deadlock or partial write, preserve claimed marker and quota, owner isolation. Post-fix BLOCKED.
OBS-1 Owner policy HOLD: do not silently override explicit denial.

| Gate | A3 disposition | Evidence boundary |
|---|---|---|
| Artifact SHA256 8/8, pack trailer and commit/tree pointers | PASS | independent byte checks |
| Source diff/cache references 14/14 | PASS | static only |
| Complete exact Web/Add-on checkout, full manifest integrity | BLOCKED | parent-dependent bundles, exact remote refs unavailable |
| RED-2/RED-3/L3 | BLOCKED | prior five FAIL, no CC1 post-fix handoff |
| Production preimage catalog/ACL 5/5 | PASS | actual READ ONLY |
| Production prerequisites V2/fence | BLOCKED | absent; no live migration |
| Hosted Auth both ways and late callback | NOT_RUN | exact paired runtime evidence absent |
| Owner isolation/quota/Trial/concurrent writers | NOT_RUN | new production-shape native regression after CC1 handoff |
| Rollback after candidate migration | BLOCKED | exact forward/reverse SQL delta absent; no data downgrade |
| Production local build | NOT_RUN | old staging build not accepted |
| Windows MV3/UI/PWA runtime | NOT_RUN | prior CC1 8/8 older version; current Side Panel MOCK9/9 |
| PDF/Excel/Tendoo exact affected delta | NOT_RUN | previous fixtures retained, not current pair PASS |
| ARTIFACT_QA | NOT_RUN | no approved TEST ZIP |
| OWNER_RUNTIME_QA | OWNER_RUNTIME_PENDING | matching authorized candidate only |
| Seven standalone routes | EXCLUDED_BY_OWNER | no route tests |

## Agent reconciliation (receipts, no promotion to new pair PASS)
A1 07f0289828525726f6bdba07b75bf2c8a44fc1e4 copy audit older pair, exact current Root/Lite UI calendar/theme/search/account report not found. A2 98ca7dd88cf795920ccb6d7b01a28755c1966eca WebAuthn policy22/22 synthetic, P2 HOLD, no current paired Auth report found. A4 7a2cb7d295e3b7521332704fdcff0278764f525c SQL review-only, PG17 earlier blocked; new independent RED replay not found. A5 3f646c41b17fffc311b07d959afc23ee74c962c2 15-case diagnostic H01/H05/H09 defects on older source; do not reopen verified fixes or promote old results; current Android/PWA cache/runtime missing. A6 8ce8cd57120059c417b4dfaf6a6df1f3663d011e isolated Legal candidate, P1 Tendoo affected delta not verified on current pair; Legal08 separate HOLD. A7 f079e4dbdc239e4cb8b5da8580cb6240e7f9e65d resolver source fixtures and identity checks historical, current XML/PDF.zip/Excel/renderer lock not independently rehashed. Main at start 6cf1d126; no fresh current-pair A1/A2/A4/A5/A6/A7 receipts observed in searched refs. No blanket old PASS. CW1 prior P1 engine20/20/grace12/12 on native SQL with fixture Auth/transport, dependency report states unchanged core; retain as writer receipt only. Historical P0 Owner COMPLETE retained, not reopen.

## Final disposition / next prerequisite
SOURCE_QA PARTIAL / VETO ACTIVE / P1 HOLD / TEST-NO-GO. CC1 provides exact production-shape forward/reverse patch with raw PG17 logs and targeted RED proofs, A4 independent replay and CW1 non-author review; CW1 integrates only approved change, pins new exact commit/tree/bundle/SHA256, builds production-target local only. A3 replay changed scope after handoff; A8 consolidates remaining exact-pair reports and decides TEST gate. No release on checksum, static, mock or old candidate alone. P2 automatic recovery and Legal activation HOLD; P3–P5 paused. No new scope, no product writes or staging activity. Publication for A8/CW1/CC1, direct ACK unverified. Automation remains OFF per Owner; no scheduler read or mutation.