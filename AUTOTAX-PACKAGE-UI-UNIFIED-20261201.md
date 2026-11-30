# AutoTax Web — Unified package UI — 2026-12-01

Owner request: hợp nhất cụm HTML/CSS/render Mua gói sử dụng. Scope: package UI only; do not change checkout, price authorization, MST entitlements, QR or production database.
Status: TEST/NO-GO. No GitHub Actions, no deploy, no main merge. Independent Vercel Sandbox sin1 used for local Node checks and stopped.

Base tendoodn/hddv: 78269681aa5e55910c3fdaf0862dc0263a98f336.
Branch: fix/autotax-unified-package-ui-20261201
Candidate head: dc7c3368b4859f2f491b5d944d695dbcb07a7cdb
Source commit: c75c2871e60c6b3540313ea067495732d51403f2

Changes:
- docs/web/account-embedded.html: one packageList grid including TENDOO365 and Cloud XML; status and initial hidden/aria-busy; existing Cloud feature flag untouched (meta absent in baseline HTML). Iframe retained.
- docs/web/account-packages-v1.css: move package-grid layout from inline HTML; scoped responsive grid, hidden behavior, full-width cloud card.
- docs/customer.js: Promise.allSettled coordinator for first paint, parallel catalog requests, owner epoch guard, slow/error status, cloud in-flight sharing and latest-scope wait; existing billing logic intact.
- docs/tendoo365-checkout-v126.js: expose deduplicated catalog promise for coordinator; checkout unchanged.
- tests/package-ui-unified.test.cjs: seven model/contract tests.

Evidence: Node --check both JS PASS. Node --test package-ui.test.cjs PASS 7/7, zero failures: ordering, optional failure, standard failure, account switch, logout, markup and cloud feature flag, scope dedupe. Test harness extracts actual coordinator from repository files and uses mock DOM/promises; NOT browser E2E. Full regression, PC/mobile production visual and payment E2E NOT_RUN. Local container GitHub DNS fails; used isolated sandbox with sources fetched from GitHub connector. No test against live Supabase or real payment.
SHA256:
9744718ddf7ec6da4d95a3a969fe4d9bacf730cfdefecc70a42b26894face05a docs/customer.js
d185389777e6589fdf6015ffdfbbbcfb1568e68d8ce8aa28454b70c734fb481c docs/tendoo365-checkout-v126.js
acfb253d098a5fdff07eade09e106be4a0c33c88d78c01e54ab7b39c8776d17f docs/web/account-embedded.html
16595a8da670a268e551fe47847e0fd7f77ed8d092d4833d7e92563110d48279 docs/web/account-packages-v1.css
dafa92b393b5ade7d67cafd4a757ff604b7fec3fbb0666b6fc9c4a5fd94a3a1c tests/package-ui-unified.test.cjs

Before release: coordinate isolated Share MST redesign (shared account-embedded HTML), reconcile latest HEAD, check cache/SW, validate real browser slow network/theme/mobile, Cloud feature gating and all checkout flows in test environment. Do not overwrite concurrent agent work; coordinator alone owns cache bump. Do not claim live or complete release until verified.
