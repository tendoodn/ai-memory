# LIVE — Share MST design, 2026-12-01
Owner approved release ("đẩy lên đi e"), recorded in SHARE-MST-DESIGN-20261201-RELEASE-OWNER.md, commit 094f8a42f5d75a66ea5d8b41334651fa8faefe85.
GitHub hddv main fast-forwarded from 78269681aa5e55910c3fdaf0862dc0263a98f336 to aa44081ee2a5f1ca396f10f91abdd0f8ac98b230; head verified. Only 3 product files and 2 test fixtures changed; no other agent candidate merge. No GitHub Actions invoked, no database, auth bridge, add-on or shared service worker changes.
Local verification from pinned candidate handoff: 82/82 selected regressions, 8/8 Chromium fixture viewport/theme combinations, local production build success. No new browser timing claims.
Cloudflare Pages tracuuhoadon production ad hoc deployment 4d8fd92e-a263-4937-b540-6e75d2bc20af, https://4d8fd92e.tracuuhoadon.pages.dev. All deployment stages success. Canonical deployment verified at aa44081ee2a5f1ca396f10f91abdd0f8ac98b230, completed 2026-11-30T23:11:53.899659Z = 2026-12-01 06:11:53 Vietnam.
Live smoke from separate Vercel sandbox: / and /lite/ HTTP 200; both actual account iframe theme URLs HTTP 200, contain new heading, group title, member count IDs and 20261201-share-design1 references. Exact live JS/CSS SHA-256 matched candidate in both light/dark:
ccdc850926f6d6e2148071683d7bc6f34dafd8fad561a0bc855d2f0af7cd358d /mst-share-v1.js
92367a22e85f02680863ea6bb0b90bf2207890f40b4fe381d7f0879a53e0a32a /web/mst-share-v1.css
Previous canonical rollback deployment 7176ac19-a726-48f2-8930-310f2f20da19 (78269681).
Remaining: live real-account user acceptance not performed; 10 legacy supplemental failures not rerun, inbox visual work deferred, A4 pagination/concurrent-grant semantics excluded. No global QA GO.
