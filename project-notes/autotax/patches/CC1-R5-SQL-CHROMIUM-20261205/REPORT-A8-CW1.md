# CC1 · FINAL R5 + REAL CHROMIUM QA · REPORT cho A8 và CW1

- Người viết: CC1 (Claude Code Desktop, Windows), TEAM3.
- Leader: A8. Người ghi tích hợp cuối: CW1.
- Trạng thái bàn giao: **PUBLISHED_FOR_CW1**. CC1 không ghi nhận và không tuyên bố ACK nào.
- Chế độ: P0 RETAINED · P1/P2 HOLD đến khi A8 nghiệm thu · FREE ONLY · LOCAL BUILD ONLY · AUTOMATION OFF · NO GITHUB ACTIONS · TEST-NO-GO.
- Những việc **không** làm: không SQL live, không merge, không deploy, không thay đổi production, không mở P3–P5, không triển khai PIN kho MST.
- Phạm vi chỉnh sửa: không sửa mã nguồn shared của CW1, không sửa UI của A8. Mọi chạy thử đều trên PostgreSQL 17.11 cô lập với dữ liệu tổng hợp, hoặc Chromium với TEST profile riêng.

## 0. Neo

- Commit cha: CC1 R4 `35155bb4`, nhánh `evidence/cc1-a4-pg17-20261205`.
- ACTIVE-TEAM `4de07e48`.
- CW1 core `bffdf1c1`:
  - Web `4c1d279a`, tree `a87d6519`.
  - Add-on `408e9ef4`, tree `7d0599a8`.
- CW1 independent review `635c24ec`.
- A8 review `5844c420`.
- Catalog live read-only `2ad13741`.

## 1. Tóm tắt nhãn

| Nhóm | RAW | ADAPTED | MOCK | BLOCKED | NOT_RUN |
|---|---|---|---|---|---|
| SQL R5 (III.1–8) | Mục 2.1–2.3 và 2.8: ceremony 82/82, legal r5 20/20, hồi quy A6 24/24 | Mục 2.4 (admin v127, 35/35, có stub) và Trial09 (byte live trên fixture) | – | – | Những test R4 không bị delta ảnh hưởng (không chạy lại) |
| CW1 lifecycle, Chromium 159 thật | – | 4/4 PASS (2 target × 2 case); 4 dòng Windows trong harness CW1 | – | atomic-discard qua Worker (2 target) | – |
| Add-on MV3 + Web/Lite/PWA | Mục 3.2: 17 case RAW, trong đó R1 PASS một phần | Mục 3.2: 10 case ADAPTED | – | Login/logout, cô lập tài khoản, workspace đăng nhập, stale callback qua UI | Android Lite trên thiết bị; click icon trên toolbar |

Nhãn được dùng như sau:

- **RAW**: chạy byte exact candidate, không sửa harness hay đầu vào.
- **ADAPTED**: dùng byte thật, nhưng môi trường hoặc harness có điều chỉnh đã ghi rõ.
- **MOCK**: không dùng.

## 2. SQL R5 (dispatch III)

SHA256 của bundle-r5 (đủ 44 tệp) nằm trong `patches/CANDIDATE-BUNDLE-R5-SHA256SUMS`. Các tệp đổi so với R4:

| Tệp | SHA256 |
|---|---|
| cc1/05-vault-ceremony-store.sql (r3) | `d1944ba1639146870f72d0ee90d9146114188cc5cfc88d6a8c24a46a0d5ff333` |
| cc1/05-vault-ceremony-store-operational-stop.sql (mới) | `50abf85085cf1b97bc1a480a2efab0537288cbf899d189652954f08f5673bd54` |
| cc1/05-vault-ceremony-store-reforward.sql (mới) | `ab81f235aa13cc0cb0efc84b26a2fd45d91c9652a386187b253337ed70a53652` |
| cc1/05-vault-ceremony-store-rollback-before-use.sql (đổi tên + guard) | `38385512daa132c64a3b7aecb143a9ea87dc46b609dffcf9c8b61cbaf046d16f` |
| cc1/08-legal-consent-backend.sql (production r5) | `d929c2244ba7c2dbb36b40e9fe7f83dcef2d70216df4cea92574e4d31f4bc7e6` |
| cc1/08-legal-consent-backend-staging.sql (mới) | `c7feb5e8a22920d1a70f8788d51ecfc906237c9f851f52ba1c443bde4c4b0e36` |
| cc1/08-legal-consent-backend-rollback-before-use.sql | `b2b7066306cba1ac7efc4cd7183d0f5bbd5d42de08b77caa89695c1fbfceb79a` |
| cc1/08-legal-consent-backend-disable.sql | `895ed98e1c321ca425ba7141b3de585eb853e99bfd5d22e03edd2327bd7ada1e` |
| cc1/09-* | không đổi (xem mục 2.6) |

Patch r4→r5: `patches/bundle-r4-to-r5.patch` (forward) và `patches/bundle-r5-to-r4-reverse.patch` (rollback). Đã kiểm byte-exact hai chiều, 0 lệch. Lệnh: `git -c core.autocrlf=false apply -p2 --binary`.

**SHA pin cho CW1 next runner:**

```
CW1_TARGET_SQL_SHA256='d1944ba1639146870f72d0ee90d9146114188cc5cfc88d6a8c24a46a0d5ff333 50abf85085cf1b97bc1a480a2efab0537288cbf899d189652954f08f5673bd54 ab81f235aa13cc0cb0efc84b26a2fd45d91c9652a386187b253337ed70a53652'
```

### 2.1 Discard nguyên tử theo full binding (RAW)

**Thay đổi trong 05 r3:**

- Op `discard [{ticket, binding}]` chỉ xóa khi khớp đủ 6 trường: ticket, owner, session, epoch, purpose, challenge, cộng với publicKeyHash.
- Trả về `true` chỉ khi ticket tồn tại và chưa hết hạn.
- Op `burn` (chỉ dựa trên owner) đã bị **xóa**.
- Fingerprint hàm r3: `b6baf9b250e6b9cff6d600c0643be370`.

**Test D0–D9 (`runs/r5-ceremony`):**

- Lệch một trường bất kỳ → `false`, ticket còn nguyên.
- Đúng binding → `true` rồi `false` (idempotent).
- Hai discard đồng thời → đúng một `true`.
- Không làm thay đổi credential, counter hay revision.
- Ticket khác của cùng owner không bị đụng tới.
- Các vai trò anon, authenticated, service_role, broker không gọi được.
- Sau logout, chính binding đó vẫn tự dọn được ticket của mình.

**IT1–IT5c:** chạy issuer thật của CW1 (Web `4c1d279a`) với `AUTOTAX_VAULT_CEREMONY_DISCARD=1` trên store SQL.

### 2.2 Kiểm hạn sau khi lấy owner lock (RAW)

**Thay đổi:** `v_now := clock_timestamp()` được tính **sau** `pg_advisory_xact_lock('mst-vault:'||owner)`.

**Kết quả:**

- E0 (RAW, 05 r4): tái hiện đúng phát hiện của CW1. Lời gọi xếp hàng trước khi hết hạn trả về metadata cũ.
- E1 (05 r3): trả về `null`.
- CW1 lifecycle `session-expiry-after-lock` (Chromium thật) cho **PASS** trên cả production và staging (mục 3.1). Ở baseline-control r4, chính case này của CW1 là FAIL.

### 2.3 Operational stop / rollback / re-forward giữ credential và envelope (RAW)

**Các tệp:**

- `05-…-operational-stop.sql`:
  - Kiểm preimage.
  - `lock table … share row exclusive`.
  - Thu hồi EXECUTE của `autotax_vault_ceremony` và xóa ticket đang treo.
  - Postimage: không API role nào có EXECUTE, bảng credential được giữ.
- `05-…-reforward.sql`:
  - Gate: store đang dừng và fingerprint bằng đúng r3 `b6baf9b2…`.
  - Cấp lại EXECUTE.
- `05-…-rollback-before-use.sql`: từ chối (`CC1_CEREMONY_ROLLBACK_REFUSED_IN_USE`) khi đã có bất kỳ credential nào.

**Test:**

- S1–S10:
  - Stop/re-forward giữ md5 của row credential và byte envelope.
  - Sau re-forward, cùng credential làm ceremony mới được (counter 5→6).
  - Drift trong lúc dừng → re-forward bị từ chối.
  - S10: xóa tài khoản hợp lệ cascade sạch.
- RB1–RB3: before-use rollback khôi phục đúng digest.
- CW1 lifecycle `forward-enroll-stop-reforward-recover`: **PASS** với Chromium thật trên cả hai target (mục 3.1).

### 2.4 Kiểm toàn bộ writer, đặc biệt admin grant v127 (ADAPTED, 35/35)

Tool: `tools/r5_admin.py`. Kết quả: `runs/r5-admin`.

**Byte live (RAW):** các body nạp từ byte A8 đã chụp, hoặc từ nguồn Git, đều tái tạo đúng fingerprint live:

| Hàm | Fingerprint | Nguồn |
|---|---|---|
| v127 | `577f1f4b` | byte A8 chụp |
| addon_is_admin | `d1d72be9` | byte A8 chụp |
| v32 | `ca4a72c9` | Git: `tax@8ef1a1a6 docs/migration-supabase/005_functions_batch_01.sql`, đã tìm bằng `fp_hunt.py` |

**Phần ADAPTED:** fixture catalog thiếu các bảng `addon_admins`, các cột của catalog gói, `autotax_tendoo_plans_v125` và `autotax_tendoo_entitlements_v125`. Các bảng này được dựng stub theo shape mà body tham chiếu. ACL live của v127 chưa được chụp, nên giả định default của Supabase.

**Kết quả:**

- **Cổng vai trò.** Non-admin, anon, và service_role không có JWT admin đều nhận `admin_required`. Gọi thẳng v32 cũng bị chặn.
- **MST chưa liên kết** → `mst_not_linked_to_user`. Vượt capacity → `mst_capacity_reached`, đồng thời lot gift và audit của v32 **rollback nguyên tử**.
- **Write-set đo bằng probe trigger theo row trên mọi bảng:**
  - Gói MST: `{lots INSERT, audit INSERT, addon_mst_assignments UPDATE}`.
  - Gói hóa đơn: `{lots, audit}`.
  - TENDOO365: `{entitlements INSERT, audit INSERT}`.
  - **Không đụng bảng Vault nào** (`addon_mst_password_v118`, `autotax_private.*`).
- **Lock order:**
  - v127 chỉ lấy owner lock `hashtextextended(p_user_id::text,0)`.
  - v128 (sau cc1/07) và v129 lấy consent lock rồi mới đến owner lock.
  - L1–L3: hai bên chờ nhau đúng thứ tự, không deadlock.
  - L4: stress 36 giao dịch v127/v128/v129 xen kẽ trên 4 worker. Không deadlock, bất biến `allowed ≤ capacity` giữ nguyên.
  - Run đầu của L4 bị FAIL do harness: tin lỗi bị cắt ở 160 ký tự nên không phân loại được. Đã nới phần chụp lỗi rồi chạy lại. Kết quả run đầu bị ghi đè; CC1 không khẳng định nội dung tin lỗi đó.
- **Ma trận writer tĩnh** (`r5-admin-writer-matrix.json`): writer duy nhất của `addon_mst_assignments` không lấy owner lock trước lần ghi đầu là v128 **trước cc1/07** (bản trong fixture). cc1/07 đã vá.

**OBS-1 (A8 quyết định chính sách):**

- Chủ MST thu hồi quyền qua v129 (`choice=false`).
- Admin v127 sau đó đặt lại `mst_allowed=true` mà không đụng bảng consent.
- Từ đó v128 status báo `allowed=true`.
- Đây là hành vi của body live, không phải delta của CC1. A8 cần quyết định admin grant có phải tôn trọng lựa chọn "không" đã ghi của chủ MST hay không.

**GAP-1 (A8 chụp read-only):** catalog chưa có body và fingerprint của các trigger trên `addon_package_lots`:

- `autotax_apply_package_validity_v118`
- `autotax_combo_companion_lot_v118`
- `autotax_combo_suspend_companion_v118`
- `autotax_allocate_mst_renewal_v120`

Cũng chưa có `autotax_cloud_private.track_mst_grace`. Fixture đang dùng stub cho các hàm này, nên write-set gián tiếp qua trigger **chưa được chứng minh**.

### 2.5 Legal 08: rebase theo fingerprint môi trường thật (RAW, 20/20 và hồi quy 24/24)

**Gate production:** v200 `3c66f785`, cloud `7e0d1c52`, v127 `cd1849f2`.

**Gate staging:** v200, cùng cloud `b689fcc4`. G0 tái tạo fingerprint này từ nguồn `hddv@0c73ee86 cloud-checkout.staging.sql`. v127 phải **vắng mặt**; Tendoo qua đường legal bị từ chối với `tendoo_sale_not_ready`.

**Các gate giữ nguyên:**

- G1: bản 08 production từ chối target dạng staging.
- G8: bản 08 staging từ chối target dạng production.
- Không bỏ gate nào, không thay hash nào.

**Rollback:** G6/G7 rollback staging rồi apply lại được.

### 2.6 Trial09 (ADAPTED: byte live trên fixture PG17, 12/12)

**Chuỗi chạy:**

1. Staging live `652c2bb9` chính là preimage của `trial/staging/forward.sql` (A4); chạy forward này cho ra `3d104320`.
2. cc1/09 với gate `3d104320` cho ra `e5388b8d`, trùng với postimage Trial của production.

**Về nhận xét "preimage khác" của A8:** đây là đọc nhầm thứ tự. 09 chạy **sau** A4 trial forward (T3–T6). SQL không đổi.

**Production Trial:** 09 tự từ chối khi chạy trên production (T4).

### 2.7 ACL, RLS, TRUNCATE, cascade, xóa tài khoản

Chỉ kiểm lại những phần delta R5 chạm tới:

- **05 stop/rollback:** S-series kiểm role, ACL và bảng credential.
- **Xóa tài khoản hợp lệ:** S10.
- **Hàm pending của 08:**
  - X3: owner thấy pending, owner khác không thấy, anon bị chặn, session hết hạn bị từ chối.
  - X10: disable thu hồi cả hàm pending.

Những kết quả R4 không bị ảnh hưởng (TRUNCATE O/K/Q, hồi quy 266, maint audit) **không chạy lại**.

### 2.8 Chặn checkout trùng giữa Web và Add-on (RAW)

**Cơ chế:**

- Confirm được tuần tự hóa theo owner bằng lock `AT_LEGAL_CHECKOUT:'||u`.
- Guard so khớp toàn bộ scope của request, trừ `replace_order_id`.
- Khi đã có receipt pending → trả `{replayed:true, pending_existing:true}`.
- Hàm mới: `public.autotax_legal_checkout_pending_v1()`.

**Test X0–X10:**

- Hai session Web và Add-on cùng scope → chỉ một order.
- Hai confirm đồng thời → chỉ một order.
- QR pending hết hạn → được tạo order mới.
- `replace_order_id` tường minh không bị chặn sớm.
- Tendoo v127 qua hai session → chỉ một order.
- Client cũ (legacy v200) vẫn chạy.
- Disable thu hồi hàm pending.

## 3. Chromium QA thật (dispatch IV)

### 3.0 Môi trường và candidate

**Môi trường:**

- Tái sử dụng `G:\AutoTax\tools\playwright`, không tải lại:
  - Playwright 1.65.2.
  - Chromium (Chrome for Testing) **159.0.8154.6** (`chromium-1255`).
  - node v26.13.0.
- **Profile Owner** `G:\AutoTax\tools\chrome-profile`: không mở, không đọc token, không xóa. P1 PASS: mtime và số mục của thư mục không đổi.
- Mọi phép thử chạy trên **TEST profile riêng**, mới tạo, trong `G:\AutoTax\work\cc1-r5\chromium-qa\`. Không đăng nhập tài khoản nào.

**Candidate Add-on:**

- Gồm addon-test (A8 R2) + `mst-sync.js@408e9ef4` + `A8-addon-cache-revision.patch`, tức đúng overlay intake hai đường của A8.
- Bản Owner đang cài **khác candidate**: thiếu `mst-sync.js` của CW1 core. Vì vậy profile Owner được giữ nguyên và candidate được nạp vào TEST profile.
- Extension ID tính từ `key` trong manifest là `mkiaplokedmdchiblhfgjgopbfnibhij`, khớp giá trị CW1 kỳ vọng và ID runtime (E1).
- 134 tệp do extension đã nạp phục vụ đều trùng SHA256 với đĩa (E2).
- Bảng băm: `candidate/CANDIDATE-ADDON-SHA256SUMS`.

**Candidate Web:**

- Web `4c1d279a` + `A8-web-cache-revision.patch` (SW v319→v320, `mst-sync.js?v=20261205-final-core1`).
- Bảng băm: `candidate/CANDIDATE-WEB-DOCS-SHA256SUMS`.

**Mạng:**

- `--host-resolver-rules` trả NOTFOUND cho **mọi** host. Ngoại lệ duy nhất là `tracuuhoadon.top`, được trỏ về fixture HTTPS cục bộ phục vụ đúng byte Web.
- Chứng chỉ test dùng một lần được tin cậy chỉ qua SPKI.
- N1: net-log không có kết nối TCP nào tới địa chỉ ngoài loopback. Supabase và production không thể chạm tới.
- N2: các UDP phi-loopback chỉ là probe route `connect()` của Chromium tới `[2001:4860:4860::8888]:443` (kiểm IPv6), 0 byte payload.
- Net-log thô **không đưa vào gói** vì chứa địa chỉ của máy. Gói chỉ có `netlog-summary.json` kèm SHA256 của từng net-log.

**Bản Web dùng để phục vụ (ADAPTED):**

- Build production đầy đủ (`cloudflare/pages/build.mjs`) đòi `npm pack tesseract.js`, tức phải tải từ registry, nên không chạy.
- Thay vào đó phục vụ `docs/` cộng icon PWA v17 sinh bằng chính `scripts/build-brand-icons-v17.mjs` của repo, không cần mạng.
- Run3 phục vụ `docs/` thô nên icon v17 trả 404, dẫn tới `no-acceptable-icon`. Đây là lỗi của fixture, không phải lỗi sản phẩm.

### 3.1 CW1 lifecycle: WebAuthn virtual authenticator + Vault recovery, chế độ `next`, Chromium 159 thật (ADAPTED)

Chạy `qa/run-lifecycle.py` và `qa/lifecycle-worker.mjs` của CW1 với 3 SHA pin ở mục 2.

Trên Windows có 4 dòng ADAPTED (`patches/cw1-qa-windows-adapted.patch`):

1. Assert socket so với lab, thay vì `/workspace/`.
2. Dùng Chromium bundle của Playwright, thay vì `/usr/bin/chromium`.
3. `unix_socket_directories` viết bằng dấu `/`.
4. `mkdir` không dùng 0o700. Trên Windows, Python 3.14 biến mode này thành ACL chỉ owner, và token của postmaster không ghi được.

Dependency `@simplewebauthn/server` 13.3.0 được nối từ bộ deps pin của CW1, có lock byte-exact, không tải gì.

| Target | forward-enroll-stop-reforward-recover | session-expiry-after-lock | atomic-discard |
|---|---|---|---|
| production | **PASS** | **PASS** (`decision: closed`) | **BLOCKED** (RED-1) |
| staging | **PASS** | **PASS** (`decision: closed`) | **BLOCKED** (RED-1) |

Nội dung của các case PASS:

- Cùng một WebAuthn credential (virtual authenticator, ctap2, internal, UV).
- Fingerprint đầy đủ của credential và envelope không đổi qua stop/re-forward.
- Recover trả về đúng key.
- Sau recover, counter tăng đúng 1.

Run1 (`runs/cw1-lifecycle-chromium159/run1-discard-blocked-canCancel`) chạy worker chưa gate: forward-enroll-stop-reforward-recover PASS, rồi dừng ở assert `canCancel`. Run2 gate riêng bước discard (`CC1_SKIP_DISCARD=1`, ghi BLOCKED).

### 3.2 Add-on MV3 + Web/Lite/PWA (run4: 24/25; R1 tách riêng)

| ID | Nhãn | Kết quả | Nội dung |
|---|---|---|---|
| E1 | RAW | PASS | Chromium 159 nạp service worker MV3 của candidate; ID khớp |
| E2 | RAW | PASS | 134/134 tệp extension đang phục vụ trùng SHA256 với candidate |
| E3 | RAW | PASS | Manifest runtime: MV3 1.3.0.28, side_panel `index.html`, SW `background.js`, có key |
| E4 | RAW | PASS | Side panel global: path `index.html`, enabled, `openPanelOnActionClick` |
| S1 | RAW | PASS | `chrome.sidePanel.open` từ một click thật mở đúng 1 panel |
| S2 | RAW | PASS | Panel có nội dung, chụp màn hình qua CDP |
| S3 | RAW | PASS | Panel tồn tại qua 6 lần kích hoạt tab thật: cùng documentId và timeOrigin, không reload |
| W0 | ADAPTED | PASS | Khi đăng xuất, `/` chuyển sang `/signin/` trước khi `pwa-install` chạy |
| W1 | ADAPTED | PASS | Web 4c1d: root sw.js cài và activate, cache v319 |
| W2 | ADAPTED | PASS | Trang được SW điều khiển; content script `web-auth-sync` post state |
| W3 | ADAPTED | PASS | Cập nhật SW lên candidate: worker mới activate, có v320, đã xóa v319 |
| W4 | ADAPTED | PASS | `/signin/` của candidate nạp `mst-sync.js?v=20261205-final-core1` |
| W5 | ADAPTED | PASS | Lite sw.js cài trong scope `/lite/`, cache v312 |
| W6-pdf / W6-baogia | RAW (luồng trang) | PASS | `pwa-install` đăng ký SW; Chromium báo không có lỗi installability |
| W7 | ADAPTED | PASS | Origin offline: SW trả trang offline 503 có chữ AutoTax |
| W8 | ADAPTED | PASS | Có mạng lại: trang tải bình thường dưới SW candidate |
| R1 | RAW | xem dưới | SW stop → wake → khôi phục |
| B1 | RAW | PASS | Khởi động lại trình duyệt: cùng ID, local giữ, session xóa, panel được cấu hình lúc startup |
| B2 | ADAPTED | PASS | Sau restart, đăng ký SW Web/Lite và cache vẫn còn |
| B3 | RAW | PASS | Kill cứng cây tiến trình (crash) rồi chạy lại: cùng ID, state local trước đó còn, panel được cấu hình |
| B4 | RAW | PASS | Sau crash, panel mở và render được |
| N1 / N2 / P1 | RAW | PASS | Mạng và profile Owner như mô tả ở 3.0 |

Với W1/W3/W5, harness tự gọi `navigator.serviceWorker.register` với đúng script URL, scope và `updateViaCache` của `pwa-install-v120.js`. Lý do: khi đăng xuất, workspace chuyển hướng trước khi trình duyệt kịp đăng ký SW.

**R1, SW stop/wake (RAW, PASS một phần):**

**Đã chứng minh:**

- CDP `ServiceWorker.stopWorker` thật sự dừng worker. `chrome://serviceworker-internals` ghi **Running Status: STOPPED** (ảnh `run4/screenshots/R1-serviceworker-internals.png`), và STARTING ngay sau stop trong `run4-r1b`.
- Sự kiện kế tiếp đánh thức một **instance mới**: marker trên global scope biến mất (`instanceAfter: null`).
- R1c PASS:
  - `chrome.storage.session` và `local` còn nguyên.
  - Cấu hình panel còn nguyên.
  - Side panel đang mở **sống sót** qua lần restart SW (cùng documentId).

**Chưa chứng minh:**

- Predicate chặt R1b/R1d ("quan sát STOPPED **và giữ STOPPED** 3 giây") FAIL. Chromium khởi động lại worker trong vài trăm mili giây, kể cả khi không còn client extension nào.
- Run4 dùng predicate theo object Worker của Playwright: Playwright tái dùng object, không phát `close`.
- `run4-r1b-run3` có lỗi harness: CDP gắn với tab đã đóng.
- Nguyên nhân worker bị đánh thức lại **chưa xác định**. Không quy thành lỗi sản phẩm; MV3 vốn khởi động SW theo sự kiện.

### 3.3 BLOCKED / NOT_RUN

**BLOCKED:**

- **Login/logout và cô lập tài khoản; vòng đời workspace root/Lite khi đã đăng nhập; stale callback/epoch/session qua UI.** Cần tài khoản TEST và auth thật (Supabase staging), trong khi TEST-NO-GO và không có tài khoản TEST nào được cấp. Ở tầng SQL đã có: epoch/session/expiry (E1, S-series, CW1 `session-expiry-after-lock`) và discard sau logout (D9).
- **atomic-discard qua Worker:** xem RED-1.

**NOT_RUN:**

- **Android Lite (TWA)** trên thiết bị thật.
- **Click icon trên toolbar:** Playwright không bấm được UI trình duyệt. Thay bằng `chrome.sidePanel.open` từ một click thật; đây là cùng API, và `openPanelOnActionClick` đã xác nhận ở E4.

## 4. RED và phát hiện

**RED-1 (CW1, chặn atomic-discard qua Worker):**

- `qa/lifecycle-worker.mjs:200-202` (CW1 core `bffdf1c1`) yêu cầu `begin` trả về `canCancel` và có route `{action:'cancel'}`.
- Không commit Web nào đã công bố có hai thứ này: `4c1d279a`, `cd2870ca`, `5c9b88bc`, `898917a8`, `5eb6858b`, `3b62640a`, `c447fb68` và `main c9086cfa` đều không có `canCancel` (`git log -S canCancel --all` rỗng).
- `cloudflare/vault-key-service/issuer/device-route.mjs:32` (Web `4c1d279a`) chỉ bật op `discard` qua `AUTOTAX_VAULT_CEREMONY_DISCARD`.
- Reproducer: `runs/cw1-lifecycle-chromium159/run1-discard-blocked-canCancel/` (AssertionError `actual: undefined, expected: true`).
- Cần CW1 công bố delta Web tương ứng. Phía SQL, discard đã được chứng minh ở D0–D9 và IT.

**OBS-1:** admin v127 ghi đè lựa chọn "không" mà chủ MST đã ghi qua v129. Đây là quyết định chính sách cho A8 (mục 2.4).

**GAP-1:** cần A8 chụp read-only body và fingerprint của 5 hàm trigger (mục 2.4).

**Không có RED nào thuộc UI A8.** Trong run3, `no-acceptable-icon` trên `/pdf/` và `/baogia/` là do fixture phục vụ `docs/` chưa build; `build.mjs` mới là bước sinh icon v17.

## 5. Bằng chứng

**Gói:** `project-notes/autotax/patches/CC1-R5-SQL-CHROMIUM-20261205/`

**Patches:**

- `patches/sql/cc1/*` và `patches/sql/review-only/*`.
- `bundle-r4-to-r5.patch` và `bundle-r5-to-r4-reverse.patch`.
- `cw1-qa-windows-adapted.patch`.
- `CANDIDATE-BUNDLE-R5-SHA256SUMS`.

**Candidate:**

- `candidate/CANDIDATE-ADDON-SHA256SUMS` và `candidate/CANDIDATE-WEB-DOCS-SHA256SUMS`.
- Hai patch cache-revision của A8.

**Tools:**

- `r5_*.py`, `fp_hunt.py`, `build_legal_migration_r5.py`, `ceremony-issuer-it-r5.mjs`.
- `chromium-qa/qa-chromium.cjs`, `qa-sw-restart.cjs`, `netlog-summary.cjs`, `local-test.crt`. Private key **không** có trong gói.
- `pack_r5.ps1`.

**Runs:**

- `r5-ceremony` (82/82), `r5-trial09` (12/12), `r5-legal` (20/20), `r5-legal-regression` (24/24), `r5-admin` (35/35), `r5-legal-fp`.
- Run hỏng do harness được giữ nguyên làm bằng chứng:
  - `*-run1-harness-bug`.
  - `r5-legal-regression-run1-guard-too-broad`: lỗi thật ở guard, đã sửa sang full scope.
- `cw1-lifecycle-chromium159/`.
- `chromium-qa/` gồm:
  - `run1-harness-signin-redirect`, `run2-harness-sw-cert`, `run3-harness-predicates`.
  - **`run4`**.
  - `run4-r1b*`.
- Địa chỉ IPv6 của máy, xuất hiện trong log run3, đã được che thành `LOCAL-IPV6-REDACTED`.

**Khác:** `SESSION-RECOVERY.md`, `SHA256SUMS`.
