# Account UI performance — handoff 2026-11-30

Status: TEST/NO-GO. Owner requested urgent fixes to Chia sẻ MST, Mua gói sử dụng and Tin nhắn on Web/Lite; requested ai-memory record. No GitHub Actions, merge, deploy, DB or payment/permission protocol changes.
Scope registration: 35092c23d0db81c6796755a0e2c8ca21d178372e (project-notes/autotax/WORK-SCOPE-20261130-ACCOUNT-UI-PERF.md).
Baseline Web main: 7e4b4893d9e55abf8a5da96dc4c853b21624b458.
Candidate: tendoodn/hddv branch test/account-ui-perf-20261130, HEAD feb93ba1c85c2e5a29f64b1a8883e6dd32970698. Candidate source commit 43d6e92cfc4d404da02ec4f02ece57168d9f41b9; added regression test at final HEAD.
Runtime: independent Vercel Sandbox sin1, codeload tarball of pinned baseline; each modified file verified against fetched Git blob SHA before writing. Tests run locally in sandbox (not CI). No production Supabase access.

## Findings and modifications
- docs/mst-share-v1.js: coalesce background account-ready/user-ready/auth refresh bursts and in-flight work; avoid rebuilding group controls for unchanged tier notifications; preserve pending share view and notices on identical refresh.
- docs/customer.js: skip identical package card DOM replacement keyed to owner and catalog; reuse same Cloud catalog scope across menu messages; invalidate presentation keys on confirmed logout. Existing server-side checkout and quota checks untouched.
- docs/customer-feedback.js: only schedule background support inbox requests when visible/active; coalesce event bursts, skip identical DOM rebuild for 240s while signed URLs valid; separate render generation from request sequence; discard stale image responses and clear inbox on account change/logout. Existing private-chat polling in chat-friends-v1.js already has visibility/in-flight guards; left unchanged.
- docs/tendoo365-checkout-v126.js: schedule catalog refresh on auth owner change and when account panel opens; suppress repeated same-owner auth-triggered reloads. Checkout and QR logic unchanged.
- docs/web/account-embedded.html: rename duplicate script ID; version four changed script URLs to 20261130-account-perf1. CSS layers not mass-deleted because exact safe equivalence not demonstrated. No root/lite HTML or SW edits; integration/cache bump remains A8 scope.
- cloudflare/pages/account-ui-perf.test.mjs: independent fixture comparing event burst and unchanged tier notifications. Baseline FAIL, candidate PASS; 75 triggers produce one capacity RPC in candidate, 25 unchanged tier messages preserve DOM button identity. Baseline fails unchanged tier identity assertion (not a measured 75x RPC reduction).

## Validation
- node --check: 4/4 JS files PASS. HTML duplicate ID check PASS.
- node --test cloudflare/pages/build.test.mjs: baseline 79/79 PASS; candidate 79/79 PASS.
- Four other test files package-catalog-budget, payment-polling, release-v1301, ux-mobile-account-v23: baseline 10/20 PASS, candidate 10/20 PASS, identical failure set; no new failures. Existing failures include catalog fixture extraction and stale UI/cache assertions; not waived for production.
- New runtime regression account-ui-perf.test.mjs: baseline 0/1, candidate 1/1.
- Not yet verified with browser performance profile, live user account, actual payment, multiple tabs or Android/PWA. No production claim; do not deploy without integration and live smoke tests.
- Deliberately excluded A4's ten-MST pagination/concurrent grant API; do not overwrite A4 or locked A1/A2/A5 candidates. No CSS redesign, no change to groups, grants, account/auth bridge or schema. A8 should review candidate and rebase/merge only after owner authorization.
