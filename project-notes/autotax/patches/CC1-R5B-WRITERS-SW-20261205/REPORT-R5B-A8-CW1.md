# CC1 · R5b: kiểm writer bắc cầu bằng trigger live + đo vòng đời service worker MV3 · REPORT cho A8 và CW1

- Người viết: CC1 (Claude Code Desktop, Windows), TEAM3.
- Trạng thái bàn giao: **PUBLISHED_FOR_CW1**. CC1 không ghi nhận và không tuyên bố ACK nào.
- Chế độ: P0 RETAINED · P1/P2 HOLD · FREE ONLY · LOCAL BUILD ONLY · AUTOMATION OFF · NO GITHUB ACTIONS · TEST-NO-GO.
- Những việc **không** làm: không SQL live, không merge, không deploy, không đổi production, không mở P3–P5.
- Phạm vi chỉnh sửa: không sửa mã nguồn shared của CW1, không sửa UI của A8.
- Môi trường chạy: PostgreSQL 17.11 cô lập, dữ liệu tổng hợp; Chromium 159 chạy trên TEST profile mới, không đăng nhập.

## 0. Neo và phạm vi

- R5 (đã công bố): `d9e6628113b6aa3dbc04b930a6fcc5955a21b9db`, tree `055ae73d`, nhánh `evidence/cc1-a4-pg17-20261205`. Commit này là cha của R5b.
- A8 FINAL P1 CLOSEOUT: main `9c31cf1e`.
- Catalog trigger read-only của A8: `e2df6c21`, blob `7ecdc577`, sha256 `681a17ee…0841`.
- Catalog grace-lock của A8: `2f1e1d3c`, sha256 `299efb9d…447d`.

R5b hoàn tất hai mục mà dispatch R5 còn để ngỏ:

1. **III.4 (kiểm toàn bộ writer):** GAP-1 đã được A8 đóng bằng catalog trigger. Vì vậy CC1 thay stub bằng body thật để kiểm writer bắc cầu.
2. **IV (browser recovery / service worker thật):** đo theo tiêu chí mới của A8, thay predicate cũ "STOPPED liên tục 3 giây".

R5b không chạy lại những suite đã PASS ở R5.

**Route bị loại trừ:** theo AGENTS.md (`3b396933`/`cf072c99`), các route `/hddt`, `/pdf`, `/tp`, `/baogia`, `/mst`, `/k`, `/ms` được đánh dấu **EXCLUDED_BY_OWNER**. Hai case W6-pdf và W6-baogia của run4 vẫn được giữ nguyên trong lịch sử, nhưng không được tính là PASS trong phạm vi đã sửa. R5b không chạy lại case nào trên các route này.

## 1. Writer bắc cầu với body trigger live: `tools/r5_writers.py` (`runs/r5-writers`, 60/69)

### 1.1 Cách dựng

**RAW-BODY:** các body sau được nạp byte-exact từ catalog A8, và md5 tái tạo đúng trên **cả production lẫn staging**:

| Hàm | md5 |
|---|---|
| track_mst_grace | `b7019ff7` |
| grace_lock | `61ead0de` |
| apply_package_validity_v118 | `4d172610` |
| combo_companion_lot_v118 | `a575be71` |
| combo_suspend_companion_v118 | `ad8dbb79` |
| allocate_mst_renewal_v120 | `0ac117aa` |
| v32 | `ca4a72c9` |
| v127 (chỉ production) | `577f1f4b` |
| addon_is_admin | `d1d72be9` |

- **ACL live:** áp lại đúng ACL live; quyền EXECUTE hiệu lực của anon, authenticated và service_role khớp catalog (T1a).
- **Trigger:** 5 định nghĩa trigger và trạng thái enabled khớp từng byte (T0-triggers).
- **Hard delete:** v211 là bản capture exact `b16b8756` (S0).

**SRC-DDL:** shape bảng lấy từ nguồn:

- Combo, revocation, renewal-allocation và các cột của `addon_orders`: tax `docs/security/staging-baseline-20261115` (001/002/004/005/006).
- `mst_grace` và `paid_entitlements`: hddv migration `20261127170000` + `20261128090000` và `cloud-paid-entitlement.sql`.

**ADAPTED:**

- `autotax_cloud_claim_purges_v2`, `fence_v2`, `mark_purged_v2` lấy từ nguồn hddv `20261128090000`. Body live **chưa** được chụp.
- `addon_admin_adjust_package_lot_v32` (admin revoke/restore) lấy từ tax staging baseline 20261115. Body live **chưa** được chụp.
- Các bảng Tendoo và bảng phụ của v211 là stub không có dữ liệu.
- Một số cột của `addon_orders` để nullable.

**Đo write-set:** dùng trigger probe theo row trên mọi bảng. `reset()` chạy ở chế độ `session_replication_role=replica` để phần instrumentation không bao giờ kích hoạt trigger đang được kiểm.

### 1.2 PASS

**ACL (T1b–T1f):**

- `grace_lock`: authenticated bị từ chối.
- `track_mst_grace`: anon không có USAGE trên schema. Authenticated có USAGE và EXECUTE mặc định, nhưng đây là hàm chỉ dùng làm trigger, nên **không gọi được như RPC**.
- 4 hàm trigger của lot: anon và authenticated bị từ chối.
- Claim, fence, mark: chỉ service_role gọi được.

**Write-set gián tiếp của v127 (production):**

- W1, MST1: `{lots INSERT, audit INSERT, assignments UPDATE}`. Trigger validity giữ 365 ngày; trigger renewal và combo không ghi gì.
- W2, COMBO1: trigger ghi thêm companion invoice lot (gift, 50, 30 ngày) và **links INSERT**. Capacity chỉ đếm family `mst`.
- W3: khi vượt capacity, primary, companion do trigger tạo, link và audit đều rollback nguyên tử.

**Grace:**

- W5: sau khi purge claim (đã đến hạn), admin cấp lại không còn hủy lịch xóa, đúng luật race của v2.
- L1/L2: v127 và purge claim trên **một** MST được tuần tự hóa qua `grace_lock` theo cả hai thứ tự, không deadlock.

**Revoke/restore combo (R0–R2, SRC-BODY):**

- Revoke: tạo row suspension, link bị cascade, companion bị đưa về 0.
- Restore: giữ đúng id và hạn ban đầu, khôi phục companion, tạo lại link.
- Đạt trên cả hai target.

**Lock order:** L4, admin revoke (lock `774219` rồi lock owner) chạy song song với v127, không deadlock.

**Xóa tài khoản hợp lệ khi không có combo:**

- S1a: v211 với người dùng đã enroll Cloud, có MST được cấp, lot thường và grace đang chờ → xóa sạch.
- S2a: xóa thẳng `auth.users` → xóa sạch.
- Cả hai đều không còn row nào mang user id. Ràng buộc FK của grace **không** chặn cascade.

**Vault:** không bảng Vault nào bị ghi (V1).

### 1.3 RED / phát hiện mới

Tất cả đều là hành vi của body live đang chạy, **không** phải delta của CC1. Đều tái hiện trên cả production và staging (trừ L3, chỉ có production vì v127 vắng mặt trên staging).

**RED-2: xóa tài khoản bị chặn khi người dùng có lot combo (S1b, S1c, S2b)**

- Cả v211 (đường xóa của admin) và lệnh xóa thẳng `auth.users` (đường của Auth) đều thất bại với lỗi:
  `ERROR: tuple to be updated was already modified by an operation triggered by the current command`
  `HINT: Consider using an AFTER trigger instead of a BEFORE trigger`.
- Nguyên nhân: trigger BEFORE DELETE `autotax_combo_suspend_companion_v118` UPDATE companion lot, mà chính lệnh `DELETE FROM addon_package_lots WHERE user_id=…` sắp xóa row đó.
- Hậu quả: toàn bộ giao dịch rollback (không xóa dở, không mất dữ liệu), nhưng **không thể xóa** một tài khoản có combo.
- Khi không có combo thì xóa được (S1a, S2a).
- Nếu thứ tự quét heap khác đi, tức companion bị xóa trước primary, thì trigger sẽ không gặp companion. Đây là lỗi **phụ thuộc thứ tự**.
- Hướng sửa (để A8/CW1 quyết định, CC1 không tự áp):
  - Trong v211, xóa `autotax_combo_lot_links_v118` và companion lot của người dùng **trước khi** xóa primary; hoặc
  - Trigger suspend bỏ qua khi đang xóa toàn bộ tài khoản.
- Reproducer: `runs/r5-writers/r5-writers.log` và `r5-writers-results.json` (S1b, S1c, S2b).

**RED-3: restore một lot gia hạn "duration" đã trả tiền làm gia hạn lần hai và làm mất lot (R3b)**

- Kịch bản:
  1. Đơn `duration` qty 2 đã paid gia hạn lot cũ thêm 365 ngày (1 allocation) và chèn lot phần dư 1 slot (R3a PASS).
  2. Admin revoke rồi restore lot phần dư.
- Khi restore, trigger renewal `v120` coi row INSERT là một lần mua mới: nó gia hạn lot cũ **thêm 365 ngày nữa** (allocation thành 2) rồi `return null`, nên **lot được restore không được chèn lại**.
- Trong khi đó row revocation vẫn ghi `restored`.
- Kết quả: khách mất 1 slot MST nhưng một slot khác được cộng thêm 1 năm.
- Phần RAW-BODY là trigger renewal live. Phần SRC-BODY là `adjust_package_lot_v32` lấy từ staging baseline 20261115; **cần A8 chụp read-only body live** để xác nhận.
- Hướng sửa: trigger renewal bỏ qua khi `exists(addon_package_revocations where lot_id=new.id and restored_at is null)`, giống cách trigger validity đang làm.

**FINDING-L3: deadlock giữa v127 cấp nhiều MST và purge claim (thấp)**

- Hai bên lấy `grace_lock` theo thứ tự ngược nhau:
  - UPDATE `mst_allowed` của v127 lấy theo thứ tự row.
  - Claim lấy theo thứ tự `delete_at`.
- Postgres phát hiện deadlock và hủy một giao dịch (lần chạy này hủy v127). Không hỏng dữ liệu, nhưng admin nhận lỗi và phải thử lại.
- Biến thể ngược thứ tự thì không deadlock.
- ADAPTED: timing được ghim bằng cách lấy trước lock đầu tiên của claim; đó chính là lock claim tự lấy ở vòng lặp đầu tiên.
- Hướng sửa: claim lấy lock theo thứ tự `(user_id, mst)`, hoặc dùng `pg_try_advisory_xact_lock` rồi bỏ qua row.

**OBS-1b (bổ sung cho OBS-1, A8 quyết định chính sách), W4:**

- Chủ MST từ chối qua v129 → `track_mst_grace` lên lịch xóa dữ liệu Cloud (`grant_revoked`, 7 ngày).
- Admin v127 cấp lại → trigger grace **âm thầm xóa lịch xóa đó**, trong khi row consent vẫn là `false`.
- Như vậy lựa chọn "không" của chủ MST bị ghi đè ở cả hai tầng: quyền dùng và dữ liệu Cloud.
- CC1 khuyến nghị giữ nguyên lựa chọn từ chối tường minh (như A8 đã nêu). CC1 không tự đổi chính sách.

**Quan sát (không tính là FAIL):** admin revoke một lot MST không điều chỉnh `mst_allowed`, nên số MST được cấp có thể tạm vượt capacity cho đến khi luồng khác tính lại. Đây là hành vi đã có sẵn từ trước.

## 2. Service worker MV3 đo thật: `qa-sw-idle.cjs` (`runs/chromium-qa/run5-sw-idle`)

### 2.1 Cách đo

**Harness:**

- Khởi chạy trực tiếp `chrome.exe` 159.0.8154.6 với `--remote-debugging-port=0`, trên TEST profile mới (`profile-test-r1e` cho run5, `profile-test-r1f` cho run6).
- Dùng đúng add-on candidate và cùng cờ chặn mạng như R5.
- **Không dùng Playwright persistent context**, vì Playwright tự gắn (auto-attach) vào SW.
- Trạng thái SW được quan sát **thụ động** bằng `Target.setDiscoverTargets`: sự kiện `targetCreated` và `targetDestroyed` của `background.js`. Khi đang đo, harness không gắn debugger vào SW và không nạp lại trang nào.
- Chỉ gắn vào SW trong thời gian ngắn để đặt marker và đọc trạng thái khôi phục, rồi tách ra ngay, trước pha đo.

**Đo tài nguyên:**

- CPU và RAM của từng process con của trình duyệt, qua `Win32_Process` và `Get-Process`.
- Alarms, tài liệu offscreen và context lấy từ chính SW.

**Phân tích tĩnh `background.js` của candidate:**

- Có listener top-level `tabs.onActivated`, `tabs.onUpdated` (2), `tabs.onRemoved`, `runtime.onMessage`, `onMessageExternal`, `permissions.*`.
- Không dùng `setInterval`. Các `setTimeout` chỉ nằm trong luồng tải xuống hoặc timeout của trang.
- Không có quyền `alarms`.

### 2.2 Kết quả

Run6 đạt **8/8 PASS**. Run5 đạt 7/8, được giữ nguyên làm bằng chứng: R1j FAIL do harness, vì "kích hoạt tab viewer" không phát sinh sự kiện khi tab đó vốn đã active.

| ID | Kết quả run6 | Số đo |
|---|---|---|
| R1e | PASS | Không có client extension, không có sự kiện, không gắn debugger → SW **tự dừng** sau 24,7 s kể từ khi tách debugger (run5: 24,0 s; luật idle của Chrome là 30 s kể từ sự kiện cuối) |
| R1f | PASS | Đã dừng thì giữ dừng 30 s: **0 instance mới** (không tự thức) |
| R1i | PASS | Tổng CPU của **mọi** process Chromium trong 30 s khi SW đã dừng: **0,142 s** (run5: 0,158 s). Không có alarms (thiếu quyền), không có offscreen, không có interval giữ SW sống |
| R1h | PASS | Đánh thức bằng sự kiện (mở tab) → **instance mới**: marker trên global scope là `null`. Marker `storage.session` và `local` còn nguyên, cấu hình side panel còn nguyên |
| R1g | PASS | Sự kiện đánh thức đã xác định: mở hoặc cập nhật tab đánh thức sau 113 ms (`tabs.onUpdated`); kích hoạt tab, 49 ms (`tabs.onActivated`); mở hoặc nạp lại `chrome://serviceworker-internals`, 99/103 ms. Nhóm đối chứng im lặng: 0 lần thức. Sau mỗi lần thức, SW lại tự dừng sau 30,0 / 30,1 / 30,5 / 29,2 s |
| R1j | PASS | Khi side panel đang mở, SW vẫn tự dừng (29,5 s). Panel giữ **cùng một target** qua lần SW dừng và lần SW thức lại. Instance mới thấy đúng 1 context SIDE_PANEL |
| R1k | ANALYSIS | **Nguyên nhân FAIL R1b/R1d của R5:** harness cũ nạp lại `chrome://serviceworker-internals` mỗi lần đọc trạng thái. Đó là một sự kiện `tabs.onUpdated`, đủ để đánh thức SW trong khoảng 100 ms. Vì vậy predicate "STOPPED liên tục 3 s" không thể đạt được do chính cách đo. FAIL gốc **được giữ nguyên, không đổi thành PASS hồi tố** |

- **Mạng:** net-log của run5 và run6 không có TCP nào tới địa chỉ ngoài loopback. UDP duy nhất là probe `[2001:4860:4860::8888]:443` với 0 byte payload.
- **Profile Owner:** mtime và số mục của `G:\AutoTax\tools\chrome-profile` không đổi qua cả hai run.

**Giới hạn:**

- Chrome 159 không gắn cờ `--extension-process` lên process renderer, nên không tách riêng được CPU của process extension. Vì vậy R1i báo **tổng CPU của toàn trình duyệt**.
- Chưa đo trạng thái đã đăng nhập (TEST-NO-GO).

## 3. Phân loại tổng hợp

| Nhóm | Kết quả |
|---|---|
| Writer bắc cầu (RAW-BODY trên fixture, một phần ADAPTED) | 60/69 PASS. 9 FAIL là các phát hiện thật: RED-2 (6 case: S1b, S1c, S2b × 2 target), RED-3 (2 case), FINDING-L3 (1 case) |
| SW MV3 đo thật (RAW) | run6 8/8 PASS. Run5 7/8, có 1 FAIL harness được giữ nguyên |
| R1b/R1d cũ của R5 | Giữ nguyên **FAIL**. Nguyên nhân đã xác định (R1k); tiêu chí mới được A8 dùng thay thế |
| W6-pdf / W6-baogia cũ | **EXCLUDED_BY_OWNER** (không tính) |
| ADAPTED còn lại | Claim/fence/mark v2 và `adjust_package_lot_v32` chưa có body live. A8 cần chụp read-only để chốt RED-3 |
| BLOCKED | Đăng nhập/đăng xuất, cô lập tài khoản và stale callback qua UI: cần danh tính TEST được cấp riêng (TEST-NO-GO). atomic-discard qua Worker: vẫn là RED-1 của R5 |
| NOT_RUN | Android Lite trên thiết bị; review CW1 P1 core. A8 đã giao việc review này trong dispatch FINAL P1 CLOSEOUT, nhưng nó **không nằm trong dispatch R5 mà Owner gửi lần này**, nên chưa làm |

**Việc cần A8/CW1:**

1. Quyết định cách sửa RED-2 (đường xóa tài khoản có combo). Đây là chặn P1 cho quyền xóa tài khoản hợp lệ.
2. Chụp read-only body live của `addon_admin_adjust_package_lot_v32` và các hàm purge v2 để chốt RED-3 và FINDING-L3.
3. Quyết định chính sách cho OBS-1/OBS-1b.

## 4. Bằng chứng

**Gói:** `project-notes/autotax/patches/CC1-R5B-WRITERS-SW-20261205/`

**Tools:**

- `r5_writers.py` (cùng `ceremony_tests.py` và `repro-v211-stubs.sql`).
- `chromium-qa/qa-sw-idle.cjs` và `netlog-summary.cjs`.
- `pack_r5b.ps1`.

**Runs:**

- `r5-writers`: hai catalog A8 nằm cạnh kết quả; có log thô và results.
- `r5-writers-run1-harness-staging-isadmin`: run 1, giữ nguyên. Staging chưa nạp `addon_is_admin` live nên admin bị từ chối; đây là lỗi harness, đã sửa.
- `chromium-qa/run5-sw-idle`: console, log, timeline, results, screenshot, `netlog-summary.json`. Raw net-log không đưa vào gói.

**Khác:** `SESSION-RECOVERY.md` đã cập nhật; `SHA256SUMS`.
