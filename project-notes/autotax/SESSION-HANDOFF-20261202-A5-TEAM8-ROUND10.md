# A5 — TEAM8 ROUND10 / POST-RESET — 2026-12-02
TEST/NO-GO; AUTO OFF (A5 did not create/enable any automation; no claim other agents' schedules were independently inspected). NO GITHUB ACTIONS / LOCAL BUILD ONLY. A8 sole coordinator; A1/A7 WAIT. Do not use earlier rejected Dec2 results. Keep Dec1 receipts; no new product delta assigned; no product edits, commits, refs, merge, deploy, release, production or data changes. A5 inherits Web, sole shared HTML/customer.js/SW/cache writer; only A8 updates CHECKPOINT.
## Inputs and actual heads
Read AGENTS.md, CHECKPOINT.md, TEAM-SPLIT-20261201-SIX-AGENTS.md, SESSION-HANDOFF-20261201-A5-TEAM6-ROUND9.md, A3/A7 R9 receipts @d1ac8354843cd896f30bbc06b1e3054350c9b71f, and A8-TEAM8-ROUND10-ORDERED-20261202.md @f22611d5cb560245b21cc05c373b368598713b2b. Actual Web main 485f5380020d711b4a4b1b9ababd24e907cad73f; Git data API exact tree de9acfd4a319cf100dc1e7a53ef6811dba9d049b, 593 blobs, 50417192 source bytes, recursive response not truncated. Actual Tax main 517bb0df5ccbec333bdb17c1c892dc2c6da50b4d (read-only). AI Memory prewrite e7a7be682eb5bcbca43834b5db9c739fcc5a2bf5. PDF tag is the asset query version 20261201-pdfnotice2, not a verified Git tag; all 4 source HTML/SW references present. Git commit lookup by that label returned 422. No independent live production probe.
## Fresh post-reset verification
Recovered original R9 P0 patch and evidence from existing Dec1 private Drive Doc 1LFkQkzWzB4OzM_k5KI3YG8ghcGCTJr3GH5CEGBiatTQ. The other old Doc 1ng38JUf-Vuj2zp21O-MMKcl3xTXN-pPT4CayQyBxMzU contains R8 xz 24280B SHA256 1d1a1bce733cb879ea287a406fce21689b82c6490ae277eb471ed544a873bde8, NOT R9; discarded from R9 inputs, used correct 26340B archive instead. R9 retirement chunks read from ai-memory exact ref 43489a4fe4d0539be6d9ce3389003d0fdf35cc5a; both gzip and raw patch SHA256 match R9. R9 evidence SHA and 13/13 inner checks PASS.
Local Git 2.47.3, Node22.16.0. With GitHub API exact production index and R9 archive indices, git update-index --index-info + git write-tree --missing-ok gave production593 de9acfd4a319cf100dc1e7a53ef6811dba9d049b, P0 Web597 cdab02a316cf37586dc6df7a7b457fcfe898e4ae, detached597 646dbcdd30397d06379aefe66257a37714e50757. INDEX-ONLY proof, not physical full tree. Candidate tree API lookups 422 (not remotely registered); no product refs created. Production->P0 22 changed paths 575 unchanged by index; P0->detached 13 changed paths 584 unchanged by index. All /mst 26, /pdf 7, /tp 28 entries unchanged in all three indices.
New physical partial custody: 29 exact base blobs (all existing preimages of both patches plus PDF renderer/loader and two A7 modules). Connector base64 transferred via four new private owner Drive Docs; raw bytes + Git object hashes checked locally against production index. Applied cumulative R9 P0 once using git apply --check --index then git apply --index, all 33/597 physical output blobs matched P0 index. Saved separate P0 physical files; applied R9 retirement incremental once to separate scratch, 33/597 exact detached physical blobs matched. All four HTML/SW tags physically verified in both candidates. PDF.js d22bd9b7df8fab3d384d43f3165ce73f3ecf73c4 and pdf-stack-v1.js 3b21be78118e70789584df5c71f0adcf1c11955b exact; stock-cache.js de17d62e6dbe575dfb0d26f928ad8e86f43e6d24 and tendoo-import.js 81b2acc07926f814f86bd4f624022692c303f55e untouched in A5 detached, A7 final Web596 d6297b129f4db37c7ef8119cb8dc558f1a4ecc01 is distinct final module-deleted tree, no repeat removal. No new product patch.
## Durable custody / limitations
Original immutable R9 patches/evidence: project-notes/autotax/patches/A5-team6-round9-20261201/ @43489a4fe4d0539be6d9ce3389003d0fdf35cc5a. Concatenate lexical .b64 parts, strip whitespace, decode. New private Drive transfer Docs (no sharing change), exact bytes read back via materialization:
- Retirement patch & production index: https://docs.google.com/document/d/1t8a2WYfcGDxaIY0zynDzVoFy09UbDD3KvdGlkE3jxfw/edit (JSON parts + index).
- Production base64 blob batches: https://docs.google.com/document/d/1QXauDufQFUWJMrfgp4vBlK2Mx_HfmU5GVCNlfi17fdU/edit ; https://docs.google.com/document/d/1e3iJOQzMaqgdwz1R8oWIcu6e5al1JgQ-xye8v7nX2Dw/edit ; https://docs.google.com/document/d/1qfBNwz6aUVi3wCWwEWoGu6yXy41JYJ2xQssgE8NATqM/edit ; https://docs.google.com/document/d/18oR6Fgkw25jOHVSFLjLCyKoV_Dun7Y2iV3RCZBT80A8/edit . JSON path -> {sha,mode,b64}; verify each against production index. These Docs are private source transfer artifacts, not release. No other files modified.
Local partial archive A5-ROUND10-PARTIAL-CUSTODY.tar.gz SHA256 43e3145b41c0ebc8add51aecc681d21c6f871b586ae873c6c36537db14e68971. Local download in current conversation only, not uploaded as a new Drive archive; durable inputs above. Contains 33 physical paths each, all indices, raw missing-list (same 564 missing paths per candidate SHA256 76e172bbd5f197475d69f4c7e3491ab047fa3722ec9c120c770ea7526e879e53), original compressed patches and evidence, current log. Not a full checkout/build. A3's historical 548/597 sparse source is a different prior receipt; do not add counts, or claim this run supplies missing49. Prior R8/R9 Library archive IDs not visible in current session, materialize unresolved. Local git ls-remote fails DNS github.com; Vercel connector not installed, no authorized full archive in visible Drive folders; API metadata available but complete physical transfer not completed (50MB base, 564 remaining). Four OCR packs absent npm cache, exact expected SHA in R9 evidence: tesseract.js 5.1.1, tesseract.js-core 5.1.1, tesseract.js-data-eng 1.0.0, tesseract.js-data-vie 1.0.0. Dependency gate NOT_RUN. No full52, build, actual Chrome, PDF.zip or real API/DB tests this round. Original R9 61/61 mocks and build319 each historical only; A7 raw9/10 adapted10/10 build317 historical only; A3 R8 raw18/68, R9 delta0/10 RED unchanged per receipt, do not waive. P0 VETO.
## Fresh verification log
SHA256 of standalone UTF-8 log (including final LF): 58a9f88ae5a98ff3ce89ebe28734cfe30cbc5badb866a80444e3b1a7ddd4cefe
```
A5 ROUND10 post-reset verification; isolated local partial checkout only
git version 2.47.3
v22.16.0
8f31ff95e3394fff5eab955e86abbb1706d79d261a4b945345d5ece90083f0a2 53846 A5-R9-P0.patch.gz
c2853a7c77b1e648e7bf755d75930fc0f62e2950783aefbdb8be3b4ba50a2596 207152 A5-R9-P0.patch
9f369cedf9451e0bbdf8cb79671f61c589c05acc6775785fb31728a95b88a1b3 21974 A5-R9-retirement.patch.gz
e0859c21189ec2694fd65207f5f65d5683be09bbb8b0b750041294adaf4ab798 91100 A5-R9-retirement.patch
8f145f208e252a35e9de6e37b2570850502d86d1b07c72aa330d2182559b5d32 26340 A5-R9-evidence.tar.xz
3b620ead3e3f01078f4f374fc90d6a18afb6497e33ab063a7eefdc2debdcc07c 50481 production-index.txt
4a0df05c6de71919a991bac8df82346d5c7ee5207cdd38d6bdd0f597b3cf9f73 50854 p0-index.txt
7ce1b76e1b724a398dadadc3c7711f2138b5a1705e7dc347c588aa8e5ae87957 50854 retire-index.txt
f0b80ff48f594edf6f853135535d9f08b3bcd9ce6c0fc4697be0faea6a254d51 379 ocr-deps.sha256
INDEX_ONLY production de9acfd4a319cf100dc1e7a53ef6811dba9d049b 593
INDEX_ONLY p0 cdab02a316cf37586dc6df7a7b457fcfe898e4ae 597
INDEX_ONLY retire 646dbcdd30397d06379aefe66257a37714e50757 597
PHYSICAL p0 33 / 597 missing 564 all available raw-byte Git hashes PASS
PDF_TAG p0 docs/index.html PASS
PDF_TAG p0 docs/lite/index.html PASS
PDF_TAG p0 docs/sw.js PASS
PDF_TAG p0 docs/lite/sw.js PASS
PHYSICAL retire 33 / 597 missing 564 all available raw-byte Git hashes PASS
PDF_TAG retire docs/index.html PASS
PDF_TAG retire docs/lite/index.html PASS
PDF_TAG retire docs/sw.js PASS
PDF_TAG retire docs/lite/sw.js PASS
Git apply --check --index then git apply --index: both patches PASS in earlier same-session partial recovery; physical production 29/593, P0 33/597, detached 33/597.
Local git ls-remote: Could not resolve host: github.com; Vercel connector unavailable; no full checkout. Four OCR packs absent in npm cache; full dependency gate NOT_RUN. No product tests/build/real browser/deploy/CI executed. No product writes. Original R9 logs not rerun.
```
## Gate / next action
PASS: HEAD, authoritative production index, three index-only tree hashes, R9 compressed/raw patches, evidence13/13, partial physical apply and all33 each, PDF tag and preservation, scope. FAIL/BLOCKED: complete physical source transfer; NOT_RUN full physical tree, deps, builds/QA. A3 WAIT_FULL_SOURCE until A8 verifies both inputs and actual custody. A8 may provide an authorized complete immutable Web485f archive or isolated approved local runtime (Vercel if connected), then verify base tree and apply cumulative once -> Web597; do not apply retirement on A3 P0 input. Separate detached/A7 QA path only. Recheck current HEAD, preserve 01/12 results, do not repeat completed tests or edit code absent an A8 confirmed delta. A5 HOLD product code, READY_CUSTODY only. P1/P2 after P0. Report to A8 and recover from this actual immutable handoff; exact self-commit supplied after readback in chat. NO GITHUB ACTIONS / LOCAL BUILD ONLY.
