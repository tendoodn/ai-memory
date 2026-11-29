# Claude — QA13 fixes session — 2026-11-29 (VN) — CLAIMED / TEST / NO-GO

Permanent rules carried forward: NO GITHUB ACTIONS / LOCAL BUILD ONLY; Tendoo AI total-only, no GTGT/VAT checks; PDF original first, built PDF fallback, never PDF CQT; no secrets, tokens, invoice data in Git or notes; signing key used only in a temp dir, never committed.

Owner base: `AutoTax_1.3.0.4.18_R85_BATCH_QA13_MST_TEST.zip`, SHA-256 `80b70fea89f7334ae4acae8b0e4b0d1ce876683fd7f3bf60835132a34617ba9b`, 129 files, manifest 1.3.0.24 / 1.3.0.4.18. Imported byte-exact into `tendoodn/tax` branch `claude/qa13-fixes-20261129`, commit `6c96a053`, path `candidates/autotax-1.3.0.4.18-r85-batch/extension` (parent `origin/feat/autotax-r85-tested-baseline`). QA15 branches are not used as the base (owner said "kế thừa sửa bản R85 QA13").

Claimed scope (owner message 29/11 06:19):
1. Web (`tendoodn/hddv`) lookup broken: replace Web lookup handling with the Add-on QA13 approach.
2. Excel export: columns Tổng tiền chiết khấu thương mại, Tổng tiền phí, Tổng tiền thanh toán, Trạng thái hóa đơn, Hóa đơn liên quan, Thông tin liên quan, Kết quả kiểm tra hóa đơn, Link tra cứu, Mã tra cứu, Ghi chú XML, Thông tin thêm are written only on the first line row of each invoice (Add-on and Web).
3. Mini add-on on hoadondientu: `Cannot read properties of undefined (reading 'length')`.
4. Import: after manual SKU linking and pressing Tạo phiếu nhập, the ticket tab stalls and does not move to the NH while the order continues in the background.
5. Cloud storage flow broken; Cloud not integrated into the Add-on (Cloud and non-Cloud builds).
6. Package (minify, signed CRX), upload to Drive AutoTax Stagging, handoff here.

Status updates are appended below as work proceeds.

## Result — 29/11 (VN) — TEST / NO-GO release

Owner decisions this session (AskUserQuestion): Web lookup = fix the server gateway path only (do NOT route Web through the Add-on); Cloud = later, merge QA15 Cloud onto this branch when resumed; priority = Web XML download and XML reading.

Add-on `tendoodn/tax` branch `claude/qa13-fixes-20261129`, HEAD `b86b97e2` (base import `6c96a053`). Changed: `extension/web/report.js`, `hddt-mini-content.js`, `background.js`, `tendoo-ai-agent.js`, `tendoo-direct-api.js`, `tendoo-ai-core.js`, `manifest.json` (1.3.0.25 / 1.3.0.4.18-qa13c1), VAT removal port of QA15 `ffd422fe` (deletes `tendoo-ai-vat.js`), `scripts/package-local.mjs`, tests (`ticket-nh-follow.test.mjs`, `tendoo-total-only.test.cjs`, two `.check.cjs`; test 10 aligned to QA13 cancel mirroring). Local Node 22.23.5: `node --test --experimental-test-isolation=none tests/*.test.mjs tests/*.test.cjs` 29/29 on source and 29/29 on the minified build.
Packages (esbuild 0.28.2 minify, CRX3 signed with owner key, ID mkiaplokedmdchiblhfgjgopbfnibhij; key used from a temp dir and deleted): ZIP sha256 05f8d1571e27046c1469c8212a64be21f9922f0916c7d060804c419914c272b6 (Drive 1hQLKvOfkicfxNa4gWetVwlwACOfrIl9E), CRX sha256 0a27a65b8c74a0436095912c9ae8490598d1ac38853f1402dc1bedc1d514856b (Drive 1erI9V1KMe4ZKxPn2UTYvgHgxNB2-StF5), both in AutoTax Stagging.

Web `tendoodn/hddv` branch `claude/qa13-web-lookup-20261129`, HEAD `367a7615` (from main `aef96acd`), NOT merged, NOT deployed. Changes: `docs/web/report.js` (first-row-only columns; tolerate rows without `rates`), `docs/web/web.js` Tax-first XML (`taxFirstXml()`; Cloud-first only with `<meta name="autotax-xml-order" content="cloud-first">`; Cloud read only without a Tax session), asset/SW version bumps, tests. cloudflare/pages tests: same failure counts as main (cloud-xml-web 11 pre-existing), +5 new Tax-first cases pass, build.test 73/73.
Not fixed: Web list HTTP 429 root cause (no live evidence; live gateway v5 lacks Retry-After expose; Supabase edge logs show only 200/204/504). Needs owner diagnostic export or authenticated test.

Next-agent prompt: start from tax `b86b97e2` and hddv `367a7615`. Permanent NO GITHUB ACTIONS / LOCAL BUILD ONLY; Tendoo total-only/no-GTGT; PDF original first. (1) Ask owner for real Chrome/Tendoo result of QA13-C1 (manual link + Tạo phiếu nhập navigates to NH; Huỷ đơn; Excel; Mini). (2) Web: get owner approval to deploy hddv branch (Cloudflare Pages manual deployment, verify canonical SHA), then same-lot XML test; collect XML diagnostic JSON for any failure; investigate list 429 from gateway evidence, do not rotate regions blindly. (3) Cloud later: port QA15 Cloud files (web/cloud-xml-addon-v1.js, mst-vault-v2.js and the 13 differing files) onto this branch, build Cloud and non-Cloud variants with scripts/package-local.mjs, then fix Web Cloud and remove the Tax-first switch only when Cloud is verified.

## Production deploy — 29/11 06:50 (VN), owner approved ("có")

hddv main fast-forwarded aef96acd → b924b63b (= branch claude/qa13-web-lookup-20261129 + empty release commit without skip markers; no push-triggered workflow matches these paths; no Actions used). Cloudflare Pages built it; verified live: https://tracuuhoadon.top/sw.js CACHE `autotax-root-static-v295-taxfirst`, web.js?v=20261129-taxfirst1 contains `taxFirstXml`. Deployment ID not read (no Pages API tool this session). Rollback point: previous main aef96acd. Recovery NOT verified until the owner tests XML with a real Tax session after Ctrl+F5.

## Cloud repair + QA13-C2 — 29/11 07:xx (VN)

Owner confirmed Ajinomoto XML recovered on Web after b924b63b. Root cause of "Chưa đọc được dung lượng Cloud": production D1 `autotax-xml-production` (7db035a8…) daily cloud_operation_limits 512 reads/128 writes were exhausted on 2026-11-28 (512/512, 128/128); monthly cloud_resource_limits max_requests 4096 (1147 used by day 4). Changed in production D1 (owner asked to fix Cloud): operation limits -> reads 20000, writes 5000, r2_reads 20000, r2_writes 5000; resource limits -> requests 200000, auth_calls 800000, r2_reads 300000, r2_writes 100000, d1_calls 5000000 (work_bytes unchanged 48.5e9). Previous values recorded here for rollback.

Web hddv branch `claude/web-cloudfix-20261129` HEAD defdebb2 (NOT deployed; production push to main was blocked pending explicit owner approval): XML order device -> Cloud -> Tax, any Cloud error falls back to one Tax request saved on device, device originals never refetched; quick "Chọn" scan rows now carry tdlap/status/amounts from the Tax list (owner: only when no XML needed). Tests: build.test 73/73 (R103 literal updated), cloud-xml-web 56 pass / 11 pre-existing fails.

Add-on tax `claude/qa13-fixes-20261129` HEAD 371ea9ef: QA15 Cloud (378aab9b) merged on QA13-C1; Cloud failure falls back to Tax in web/hddt-api.js fetchInvoice; packager --no-cloud. 1.3.0.27 / 1.3.0.4.18-qa13c2. Source tests 81 + vault 15 pass; minified Tendoo 29/29 (QA15 Cloud tests slice source, source-only). Drive Stagging: Cloud ZIP 17dUXL5LiD-8TbRdlyyVGgjtoSXR0VZsF / CRX 18qD-hDEHUH3bj5e50pUZfRpw-Gut3v0I; KhongCloud ZIP 1kSUcG9PxoG36pdtVDcHk_JG6bjRQw5HO / CRX 1EcF0PCEHrFBzQ89v8Gpg4lUoE6f2WbFa (sha256 in candidate CHECKPOINT).

Next: owner approval to deploy hddv defdebb2 branch to main; owner Chrome tests of both Add-on variants; then official release (copy accepted candidate to official/, production Drive "autotax production"). Keep NO GITHUB ACTIONS.
