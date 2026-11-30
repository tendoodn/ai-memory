# Share MST design — 2026-12-01
Owner requested a more professional and compact Share MST UI. Scope record WORK-SCOPE-20261201-SHARE-MST-UI.md (455e9aefa655c11a1c3b6d73b5e4e979de9b22ac). Base production 78269681aa5e55910c3fdaf0862dc0263a98f336. Candidate test/share-mst-design-20261201 HEAD aa44081ee2a5f1ca396f10f91abdd0f8ac98b230. TEST/NO-GO; no production release requested. No GitHub Actions invoked. 
Changes: compact title/refresh/create toolbar; responsive group cards with distinct owner/member role; selected group heading and member count; row-level green granted, amber pending, neutral not granted states from existing RPC data; exactly one existing gear per owner row; responsive desktop table / mobile 2-column cards; compact searchable grant popup and action footer. No new RPC, quota, auth, DB, password handling, grant/save or member privacy changes. Existing A4 pagination/concurrent grant API scope excluded. CSS/JS cache URL 20261201-share-design1. Only 3 product files and 2 test fixtures changed. Existing tests updated only DOM mock textContent behavior and expected CSS version, no removed assertions.
Local syntax check and selected regression 82/82; local production build 295 assets, 35,453,632 bytes. Downloaded exact candidate from GitHub, matched 5/5 modified files byte-for-byte, reran selected regression 82/82. Actual headless Chromium/Playwright used with mocked Supabase RPC and all external requests blocked. 8/8 combinations at 1280,768,390,320 px x light/dark. Verified no horizontal overflow, group grid 4/3/2/1 columns, green status visible, pending/empty text, one gear per owner row, member count, popup bounded, search filters, selected hidden checkboxes retained, mocked save sends expected three MSTs, member can only see allowed data, no owner controls. Chromium initially lacked NSS/fonts; installed dependencies in disposable sandbox, added flex sizing to grant label and final test passed. No real-user session or live performance measurement. Previous 10 supplemental failures not rerun; inbox remains deferred. No unrelated release.
SHA-256:
70bb81829b2c51434013671e4becbecd48fc25a07d5460b43dc2a5f59abb5f12 docs/web/account-embedded.html
ccdc850926f6d6e2148071683d7bc6f34dafd8fad561a0bc855d2f0af7cd358d docs/mst-share-v1.js
92367a22e85f02680863ea6bb0b90bf2207890f40b4fe381d7f0879a53e0a32a docs/web/mst-share-v1.css
c1f33f2b3fb5d9a3d12170e624d8ab3856ef25ae4486473a398afbffb2a431f2 cloudflare/pages/build.test.mjs
2ddc72322d69a0ac1047bdf110e0c823c7dfb72e3af2b1acfbdd53d12d7515fc cloudflare/pages/account-ui-perf.test.mjs
Browser screenshot hashes (disposable sandbox, images not yet persisted):
2ea1a0b06844330022bb6c75e63575ea56bc09593e78b7ced98c288795920e3b share-1280-dark.png
58676d0953128be24128262ce655a9b8112ae7b0216bf603506b5ba85146daa4 share-1280-light.png
51371f1cc223f55d007a7c41f108ef5a9628d8227531950f3a453631677e3da2 share-390-dark.png
0f248362b09fb65b7e2c8e3296528015f320318a55f86da5ef0582f9ec37e813 share-390-light.png
f8ceeff2b4bbca89ce6eaf8afabb9decd1a66f156cb3a21e9bcb6291610c3895 grant-390-light.png
