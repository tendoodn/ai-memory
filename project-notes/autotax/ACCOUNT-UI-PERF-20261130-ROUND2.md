# Account UI performance — round 2, 2026-11-30

Owner request: continue urgent performance repair for Web/Lite Chia sẻ MST, Mua gói sử dụng, Tin nhắn. TEST/NO-GO. NO GITHUB ACTIONS / LOCAL BUILD ONLY.
Scope: WORK-SCOPE-20261130-ACCOUNT-UI-PERF.md. Round 1 handoff: ACCOUNT-UI-PERF-20261130-HANDOFF.md. Production main still 7e4b4893d9e55abf8a5da96dc4c853b21624b458 when checked before work.
Round 1 head feb93ba1c85c2e5a29f64b1a8883e6dd32970698. Round 2 candidate tendoodn/hddv branch test/account-ui-perf-20261130, HEAD b7e25437872420550960da55501e2653ada89543. No merge/deploy.

## Changes
- mst-share-v1.js: bounded trailing refresh after events arriving during in-flight fetch; immediate clearing of previous owner's groups, member rows, choices, invitations and open grant dialog; invalidate old response sequences.
- customer-feedback.js: trailing active inbox refresh, owner/session fence, explicit refresh and post-mutation force render/renew signed image URLs; unchanged automatic refresh keeps DOM.
- customer.js: Cloud offer UI catalog 30s TTL, coalesces same-scope requests; scope changes reject old responses; clear cache metadata at logout. Server checkout validation unchanged.
- tendoo365-checkout-v126.js: same-owner catalog fetch coalescing and 30s UI TTL; invalidate and disable stale catalog on owner change/signout; transient empty non-signout event does not clear owner; refresh on reopening same account panel. No payment protocol changes.
- account-embedded.html: four changed JS URLs account-perf2. No root/lite HTML, SW or SQL changes.
- cloudflare/pages/account-ui-perf-round2.test.mjs: two independent mocked runtime regressions: support inbox hidden/active, duplicate render/forced reload, stale account response; Cloud catalog coalescing/TTL and stale scope response.

## Evidence
Independent Vercel Sandbox sin1, local node tests, no CI. Candidate export verified byte-for-byte against local files before GitHub updates; downloaded exact final commit via codeload and cmp matched 6/6 files. Re-ran tests on downloaded commit:
- build.test.mjs + account-ui-perf.test.mjs + account-ui-perf-round2.test.mjs: 82/82 pass.
- New round 2 tests: round 1 0/2, round 2 2/2.
- Supplemental four files: 10/20 pass, identical failure names to initial baseline, zero new failures; not waived.
- node --check 4 modified JS files pass.
SHA-256 final files:
146cf14c6843276d6692ade63a00e5635661135e71d47ec4743d7c3b9c812a88  docs/mst-share-v1.js
4d72d74f9b234d1b0c4e422d9739acbc192694aeb7d9648e8e65bedc3aefec42  docs/customer-feedback.js
ddf5c2e271bfa156d1c39fa55ede584203018f76235b45a6ebf8e53328f79549  docs/customer.js
2ff4ae8ed59a435ea1f6620cf4851a9627faa167c83fff90b071cccb9dec77f9  docs/tendoo365-checkout-v126.js
f190220d33fa05ecbfbc17f0535644dd98caf7f809aa45e520dbc482e0bbb7fb  docs/web/account-embedded.html
60b6bd29d174db50d246fe5e592731322b1e522a19ef322f5925a53ef701905e  cloudflare/pages/account-ui-perf-round2.test.mjs

## Remaining gates
No actual Chrome binary available in this sandbox; no PC/Android/PWA profile, real user/account/payment or production timing measured. Ten existing supplemental failures remain. Broader CSS deduplication, A4 pagination/concurrent grant API and shared cache version changes deliberately excluded to protect existing scope and avoid visual regressions. Review and integrate via A8 only after owner authorizes; no production claim.
