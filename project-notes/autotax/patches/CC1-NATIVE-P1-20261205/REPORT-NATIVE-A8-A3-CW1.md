# REPORT A8 + A3 + CW1 — CC1 FINAL P1 NATIVE RUNTIME ACCEPTANCE (2026-12-05)

CC1 nghiệm thu độc lập. Không sửa nguồn sản phẩm, không SQL live, không deploy/merge, không staging, không Automation/GitHub Actions. A3 giữ quyền VETO; A8 điều phối phát hành; Owner duyệt production. Chỉ bàn giao, không tự nhận ACK.

Nhãn: RAW = chạy thật · ADAPTED · BLOCKED · NOT_RUN.

## 1. Custody (byte thực tế)

| Mục | Giá trị | Kết quả |
|---|---|---|
| Artifact native cache | `AUTOTAX-CW1-FINAL-NATIVE-CACHE-20261205.tar.gz` 20.676.685 B, SHA256 `b30c586e2dc715483c096065a6985ce5f14181714d946801a8559ef6b7136dca` | Khớp, tính lại từ byte do Owner tải |
| Archive nguồn exact (three-RED) | `AutoTax-CW1-THREE-RED-EXACT-SOURCE.tar.gz` 22.229.082 B, SHA256 `fd58ffedd4e1fef75c54b28d61233cc4a71716203ac21e1e4e57bece7143c2b6` | Khớp |
| Fixture / Web production / baseline | FIXTURE 16/16 · WEB-PRODUCTION 348/348 · BASELINE 348/348 | PASS |
| Web preimage | `68d86e16`, tree `9f1de8973d2d10192b3289b76d7b23347095e097` (`web.commit` hash ra đúng `68d86e16`) | Khớp |
| Web final | `c996ed22f4edeac55857041dd5f0eb51ffd8a88b`, tree `83b0b8746659dccdebca99c105280b98767a877d` (preimage + `web.patch` CW1) | Khớp |
| Add-on | `f071ed25827cc46ea8bad2317b271d837084a606`, tree `edfd32ab0f699f83747a036e903feb5df88a3bfe` | Khớp |
| Add-on preimage (reverse `addon.patch`) | tree `26d93cf3b745d4adfc478514ab7eee9fbe98fbc6` | Khớp với số A3 |

Ghi chú Windows:
- `check-source-lock.py` báo lệch tree Web chỉ vì tar trên Windows mất bit `+x` của `cloudflare/xml-sync/deploy-production.sh` và `verify-local.sh`.
- Khi đặt lại mode 100755 trong index (không đổi byte), tree khớp chính xác. Không phải lỗi nguồn.

## 2. Nhiệm vụ 1 — Native Chromium (harness CW1 nguyên bản)

Môi trường:
- Windows 11 Pro 24H2 (10.0.26100).
- Chromium 159.0.8154.6 (bản Playwright cài cục bộ), Playwright 1.65.2, Node 24.
- Harness có SHA256 khớp FIXTURE-SHA256SUMS:
  - `legacy-css503.mjs` `16ab91fa…`
  - `mixed-chromium.mjs` `fe41a7af…`
- Không sửa assertion. Không bypass chính sách trình duyệt; localhost điều hướng bình thường, không gặp `ERR_BLOCKED_BY_ADMINISTRATOR`.

| Bộ | Kỳ vọng | Kết quả | Log SHA256 |
|---|---|---|---|
| Before CSS503 (preimage dựng lại từ baseline workers) | 2 DEFECT_REPRODUCED | **2/2 DEFECT_REPRODUCED**, exit 0 | `8ffe1d49…` |
| After CSS503 (Root + Lite: partial install, retry offline 2 tab cũ/mới, rollback) | 6/6 PASS | **6/6 PASS**, exit 0 | `68d72a17…` |
| Cache regression (Root/Lite, update, rollback, offline, partial install, old/new tabs, localStorage) | 14/14 PASS | **14/14 PASS**, exit 0 | `9d666b1b…` |

Nhãn **RAW**, phụ chú ADAPTED về runtime: CW1 dùng Playwright 1.62.0 + Chromium 156 trên Linux; CC1 chạy độc lập trên Windows với bản Playwright/Chromium sẵn có.

## 3. Nhiệm vụ 2 — Windows MV3 thực tế

TEST package bằng packager chính thức (`packager/tools/local-packager/packager.py --mode zip`; A8 chưa cấp ZIP):

| Mục | Giá trị |
|---|---|
| Gói | `AutoTax.1.3.0.28-LOCAL.zip`, 2.229.759 B |
| ZIP SHA256 | `ee5c11766c22c667f1b1b8155d94dee410cf7a4c4cc179af861484ef1a94fa12` |
| Packager report SHA256 | `c7f5fd46…` (`tests_run 0`, preview ZIP, `uploaded false`, `production_changed false`) |
| Payload | 134 tệp, khớp `ADDON-SHA256SUMS` 134/134 |
| Manifest | MV3 1.3.0.28, `manifest.key` ổn định, ID `mkiaplokedmdchiblhfgjgopbfnibhij` |

Mỗi lần chạy dùng một profile TEST mới. Owner profile không bị đụng tới (P1 PASS).
- Kill-switch mạng: chỉ `tracuuhoadon.top` trỏ về fixture HTTPS local phục vụ đúng bản build production c996ed22.
- Không có kết nối TCP ra ngoài máy (N1).

**MV3 Side Panel / SW: 25/25 PASS (RAW).** Harness `qa-p1-sidepanel.cjs`.
- Một số mô tả ca còn ghi chuỗi commit cũ do harness hard-code; byte được so là payload f071ed25 và Web c996ed22.

| Nhóm | Kết quả |
|---|---|
| E1–E4 | Extension ID; 134/134 byte Chromium phục vụ = payload; manifest; `onInstalled` cấu hình panel |
| S0–S5 | Web bridge mở Side Panel theo cửa sổ; giữ qua 8 lần đổi tab; hai cửa sổ; đóng/mở lại |
| R1–R4 | SW dừng thật (CDP STOPPED) → event đánh thức instance mới; cấu hình panel + storage giữ; panel sống sót; mở nguội |
| B1–B4 | Restart êm và crash (taskkill) → cùng ID, dữ liệu giữ, panel mở lại |

**Update / rollback Add-on: 5/5 PASS (RAW).** Harness `qa-addon-update.cjs`.
- Cùng profile TEST: preimage Add-on (tree `26d93cf3`) → candidate f071ed25 → quay lại preimage.
- ID không đổi; `background.js` mới chạy; mọi khóa `storage.local` (dữ liệu tổng hợp) được giữ khi update và khi rollback; panel vẫn cấu hình.

**BLOCKED (không giả lập):**
- Web ↔ Add-on login/logout, L03 original owner/epoch, ABA A→B→A, pending logout, callback cũ.
- Credential, invoice history, profile MST, Vault, XML isolation.

Các ca này cần TEST identity do Owner cấp và backend Auth thật. Dispatch giữ TEST-NO-GO, không có tài khoản TEST được ủy quyền, và kill-switch chặn backend. Bằng chứng hiện có ở mức module/mock (A2 17/17, A3 L03 9/9) vẫn giữ nguyên; CC1 không nâng chúng thành PASS native.

## 4. Nhiệm vụ 3 — Android PWA: **NOT_RUN**

Không có thiết bị Android được kết nối: `adb devices` rỗng (adb 1.0.32). Không có môi trường phục vụ exact candidate cho thiết bị mà không cần deploy, nên không tự deploy.

Hướng dẫn ngắn cho Owner (thiết bị thật, tài khoản TEST):
1. Bật USB debugging rồi cắm máy vào PC QA.
2. Chạy `adb reverse tcp:8443 tcp:8443`. Phục vụ đúng `web/.cloudflare-pages-dist` của artifact `b30c586e…` qua HTTPS local, dùng hostname được Owner duyệt.
3. Cài PWA Root (`/`) và Lite (`/lite/`). Kiểm cold start và warm start, datepicker và query controls.
4. Bật offline (máy bay) rồi online lại. Kiểm phiên đăng nhập và dữ liệu trước/sau.
5. Update: thay SW mới và mở lại. Rollback: phục vụ lại baseline workers. Chụp màn hình và ghi version/cache tại `chrome://inspect`.

## 5. Kết luận native acceptance

Phạm vi CC1 đã chạy thật trên Windows: **PASS**
- Cache CSS503 2/2 → 6/6, cache 14/14.
- MV3 Side Panel/SW 25/25.
- Add-on update/rollback 5/5.

Không phát hiện FAIL nên không có reproducer gửi CW1.

Blocker thật còn tồn tại:
1. Các ca MV3 cần TEST identity và Auth thật (login/logout, L03, ABA, pending logout, callback, credential/Vault/XML): BLOCKED vì TEST-NO-GO.
2. Android PWA thật: NOT_RUN, cần thiết bị.
3. Theo A3: production read-only preconditions, backup/restore và cửa sổ khóa trước cutover.

A3 quyết định gỡ VETO. CC1 STOP.

PRODUCTION ONLY / LOCAL QA / NO STAGING / FREE ONLY / AUTOMATION OFF / NO GITHUB ACTIONS / TEST-NO-GO.
