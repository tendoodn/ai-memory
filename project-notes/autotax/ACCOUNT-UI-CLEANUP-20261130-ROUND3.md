# Account UI cleanup — round 3, 2026-11-30

Owner request: dọn HTML/CSS after rounds 1–2 for Mua gói, Chia sẻ MST, Tin nhắn. TEST/NO-GO. NO GITHUB ACTIONS / LOCAL BUILD ONLY.
Scope registration: 0c7c697ee2843cc2725c69b27e96cf3a284a4c74, WORK-SCOPE-20261130-ACCOUNT-UI-CLEANUP.md.
Previous candidate b7e25437872420550960da55501e2653ada89543. Final candidate tendoodn/hddv branch test/account-ui-perf-20261130, HEAD 78269681aa5e55910c3fdaf0862dc0263a98f336. No main merge or deployment. No SQL, JS business logic, payment, authorization, root/lite shared shell or SW changes. A4 pagination scope remains separate.

## Changes
- docs/web/account-embedded.html: removed 44 retired selector arms/keyframes referencing absent legacy classes/IDs; removed two redundant resource declarations (duplicate Supabase preconnect and incorrect duplicate SVG favicon MIME). Kept HTML controls and JS unchanged; updated account-theme-v11.css cache URL to 20261130-account-clean3. 57,901 -> 52,577 UTF-8 bytes.
- docs/web/account-theme-v11.css: removed 3 unused class arms from :is() lists with unchanged maximum specificity. 13,244 -> 13,189 bytes.
- No exact duplicate whole rules were found by the parser. Do not claim wholesale cascade consolidation. Active CSS preserved, mst-share-v1.css unchanged. Total reduction 5,379 bytes (~7.6% of these two source files).

## Evidence
Fresh Vercel sandbox sin1; source from pinned codeload tarball, no CI. Checked retired identifiers against non-style account HTML and all docs JS. Parsed CSS with tinycss2; 284 remaining inline selector/declaration/context entries preserved exactly and in order. Non-style HTML identical except the two redundant resource declarations and version URL. Theme CSS changes limited to 3 absent :is arms.
Downloaded exact final candidate and compared local files byte-for-byte: 2/2. Reran build.test.mjs, account-ui-perf.test.mjs and account-ui-perf-round2.test.mjs: 82/82 PASS.
SHA-256:
0d291688d8d276497c079ae8261b2b102b955e1fe53f4f7576209b17ab31e35e docs/web/account-embedded.html
83695bf9f488169b3d9830447bd0497bdbc554396a6877201e8dbbc9ccf2d60f docs/web/account-theme-v11.css

## Browser fixture
Installed Chromium and missing OS libraries in disposable sandbox only. All network requests blocked except locally fulfilled test assets; scripts stripped and simulated DOM state populated with fixture data. Compared 20 computed properties, geometry and screenshot PNG SHA-256 for before/after. Verified 8 of 12 targeted width/theme/mode pairs: 1280/light account, share, share-dialog, payment; 390/dark account, share, share-dialog, payment. All eight matched. Four inbox-support/private pairs did not complete because Chromium closed during page.evaluate, including with fresh browser per scenario. This is a QA blocker, not evidence of matching or changed inbox UI. Full 36-case visual sweep incomplete. No live authentication, real account/payment, Android/PWA or production timing measured.
Prior supplemental 10 failures remain from round 2; supplemental suite not rerun for this CSS-only pass. No production GO. Need actual browser verification for inbox, full integration and owner authorization before release.
