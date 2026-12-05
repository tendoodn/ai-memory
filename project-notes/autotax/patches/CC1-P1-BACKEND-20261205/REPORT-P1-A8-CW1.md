# REPORT A8 + CW1 — CC1 FINAL P1 PRODUCTION CLOSEOUT (2026-12-05)

Trạng thái: **PUBLISHED_FOR_CW1** (chưa có ACK). TEST-NO-GO · FREE ONLY · LOCAL BUILD ONLY · AUTOMATION OFF · NO GITHUB ACTIONS.
Không SQL live, không merge, không deploy, không đổi production, không mở P3–P5, không PIN kho MST.

Mệnh lệnh A8: `6cf1d1265232998fe9a51e17ee964ea97ef3f1f9`. Exact SQL A8: `88c365d19ac4e00187e474fe6383bda56f58f8a6`
(`red2-red3-l3-catalog-readonly.json`, blob `6c4ba1ef`). Baseline CC1 R5b `fbf73fb57036185303840e29ca3211367c6afa4f`.
Cặp nguồn: Web `1822ccd3ec92defdc294763ca60c12d4dc192220` (tree `93086b3a…`), Add-on `a9b5c020b83fee8993eb06167510b799ff2a1c33` (tree `d6a60636…`).

Nhãn: RAW = chạy thật trên body/nguồn exact; ADAPTED = harness có điều chỉnh (ghi rõ); MOCK; BLOCKED; NOT_RUN; EXCLUDED_BY_OWNER.

## 1. Backend RED-2 / RED-3 / L3 — `cc1/10-p1-backend-red2-red3-l3.sql`

Mục tiêu **production** (preimage = body production đúng byte từ A8 e2df6c21 + 2f1e1d3c + 88c365d1). Chạy trên PostgreSQL 17 cô lập, production-shape, dữ liệu TEST.

| Tệp | SHA256 |
|---|---|
| `cc1/10-p1-backend-red2-red3-l3.sql` (forward) | `c3a29fd6dc2fc79bccc368bd8b38cba473ea3f29b7c4e90f4b9478ea689bb9de` |
| `cc1/10-p1-backend-red2-red3-l3-rollback.sql` | `2f788baab0daacb688db6a2c6a1bd5feaebbeb558c885e7cc3a7bd1f444b87ee` |
| `patch/cc1-p1-bundle-forward.patch` (bundle-r5 → bundle-p1) | `9880f9df5bfdf253eab64bdfa04aebf0343b4723e4b3f7036eb5a0a01bc156a6` |
| `patch/cc1-p1-bundle-rollback.patch` (bundle-p1 → bundle-r5) | `20f82ef9b414178cf06a6ff8919e3af776429f262e7b86caee400a5fd75109bd` |

Hai patch đã kiểm hai chiều: `git apply -p2 --binary` lên bản sao bundle-r5 → giống hệt bundle-p1; rollback → giống hệt bundle-r5.

### Nguyên nhân gốc và sửa

- **RED-2 (xóa tài khoản có Combo).** BEFORE DELETE `autotax_combo_suspend_companion_v118` UPDATE lô companion mà chính lệnh DELETE sẽ xóa → `tuple to be updated was already modified by an operation triggered by the current command`.
  - Admin (`autotax_admin_hard_delete_v211`): xóa lô companion (qua `autotax_combo_lot_links_v118.companion_lot_id`) **trước**, sau đó suspensions và lô còn lại.
  - Auth cascade: trigger suspend trả `OLD` khi hàng `auth.users` đã mất (đang xóa tài khoản), không tạo suspension.
  - Thêm FK **NOT VALID** `cc1_p1_suspensions_user_fk`, `cc1_p1_revocations_user_fk` → `auth.users ON DELETE CASCADE` để không còn hàng mồ côi; NOT VALID nên không quét lại dữ liệu cũ.
- **RED-3 (mất slot khi restore).** Restore lô đã thu hồi chạy lại trigger renewal (`order_id`, paid, duration) → gia hạn lô khác, `RETURN NULL`, lô được restore biến mất. Sửa: renewal bỏ qua khi còn revocation mở (`restored_at is null`) cho `new.id`.
- **L3 (deadlock).** v127 nhiều MST lấy grace lock theo thứ tự hàng; purge claim lấy theo `delete_at` → chu trình khóa. Sửa: helper mới `autotax_cloud_private.grace_try_lock` (chỉ postgres, giống ACL `grace_lock`), claim dùng `continue when not grace_try_lock(...)`: hàng bận được bỏ qua, lượt claim sau sẽ lấy. Không còn chờ khóa trong claim nên không còn chu trình.

Bảo vệ khi áp: một transaction, `lock_timeout 5s`, cổng preimage md5 (`CC1_P1_PREIMAGE_MISMATCH`), chống áp hai lần (`CC1_P1_ALREADY_APPLIED`), cổng postimage (`CC1_P1_POSTIMAGE_MISMATCH`). Rollback: cổng postimage → khôi phục **đúng body live** → bỏ helper + 2 FK → cổng preimage.

Postimage md5: suspend `fd51fc1a…`, renewal `9b0c8a6b…`, v211 `65ed68b6…`, claim `1578b27e…`, grace_try_lock `855fd972…`. Không đổi: adjust v32 `15d588d2…`, grace_lock `61ead0de…`. Owner postgres, SECURITY DEFINER và `search_path=''` được giữ nguyên.

### Kết quả (`runs/p1-backend/p1-backend-results.json`, log `p1-backend.log`)

| Pha | Kết quả | Ghi chú |
|---|---|---|
| pre (body live) | 38/44 | 6 FAIL là **tái hiện lỗi**: R3b (RED-3), S1b/S1c (RED-2 admin), S2b/S2c (RED-2 Auth), L3 (deadlock) |
| gate | 1/1 | G1: preimage lệch → từ chối, không đổi gì |
| forward | 2/2 | F1 áp đúng; F2 owner/secdef/search_path giữ, try_lock từ chối authenticated |
| post | 34/34 | cả 6 lỗi trên PASS; ACL T1a–f, revoke/restore R0–R2, consent/capacity W1–W5, v211 gates V211-neg, L3c, Vault V1 |
| rollback | 2/2 | RB1 khôi phục md5 live; RB2 áp lại đúng postimage, áp lần hai bị từ chối |

Pass 1 (trước khi có cổng postimage) giữ ở `runs/p1-backend-pass1`.
L3 có nhãn **ADAPTED timing pin**: thứ tự khóa được ghim bằng `pg_sleep`/advisory để tái hiện chắc chắn.
Post-L1: ý nghĩa đổi theo thiết kế — claim không chờ nữa (`CLAIM_WAITS=False`), hàng đang được cấp lại bị bỏ qua.

Quan sát cần quyết định (không sửa):
- **S2d (A8/Owner):** xóa qua Auth vẫn giữ `addon_audit_logs.target_user_id` (UUID người bị xóa). Đây là chính sách lưu audit, CC1 không thêm cascade.
- **OBS-1 / OBS-1b HOLD (Owner):** admin v127 cấp lại có thể ghi đè trạng thái người dùng đã từ chối rõ ràng (W4 ghi nhận hành vi, không phán quyết).

## 2. A4 — nghiệm thu backend độc lập (RED-2, RED-3, L3)

CC1 không tự nhận ACK của A4. Cách chạy lại độc lập (PG17 cô lập, không mạng ngoài):

```
python -I tools/p1_backend.py <pg_bin> <bundle-p1> <fixture> <web_root> <out> \
  in/live-trigger-catalog-readonly.json in/grace-lock-catalog-readonly.json <live_json> <tax_root> \
  in/red2-red3-l3-catalog-readonly.json
```

A4 cần đối chiếu: (a) pre phải FAIL đúng 6 mục tái hiện; (b) post 34/34; (c) rollback trả md5 live; (d) SHA256 hai tệp SQL ở trên. Đầu vào catalog đúng blob A8 (88c365d1, e2df6c21, 2f1e1d3c) nằm trong `runs/p1-backend/`.

## 3. Review cặp nguồn CW1 (28a47e80)

- SHA256SUMS của CW1 khớp 8/8 tệp; bundle Web `e0ff1dec…`, Add-on `fcb6bdef…`.
- Bundle cần preimage: Web `053f134d` lấy từ CW1 evidence 2b0a56e8 (`CW1-web-core-source.bundle` + `CW1-web-issuer-trust.bundle`); Add-on `408e9ef4` đã có sẵn.
- Commit và tree: Web `1822ccd3` có tree `93086b3a`, cha `053f134d`. Add-on `a9b5c020` có tree `d6a60636`, cha `408e9ef4`. Cả hai khớp TREES.tsv.
- Patch CW1 áp lên preimage cho ra đúng hai tree trên (`write-tree` khớp). Web patch có 1 cảnh báo whitespace (dòng trống cuối tệp), vô hại.
- Manifest Add-on 134/134 khớp A8 `71149adb…`. Hai tệp `.md` ghi chú ứng viên nằm ngoài manifest, tổng 136 tệp trong tree.

Nhận xét theo trọng tâm:
- **Backend/ACL/RLS:** cặp này không đổi SQL, RPC, Supabase hay luồng ghi. Không có REST write fallback mới, không có `service_role` hay `rest/v1` trong diff. V2 writer fence không bị chạm.
- **Đăng nhập/owner switch:** `login`, `signin`, `account-embedded` chỉ đổi cache tag `mst-sync.js?v=20261205-final-core1`. Nội dung `mst-sync.js` không đổi, chỉ bust cache.
- **Revision/cache Root/Lite:**
  - Root `sw.js` lên v320, Lite `sw.js` lên v312 (`final-core1`). Hai danh sách STATIC đồng bộ, có thêm `date-range-picker-v1.js`.
  - Khi activate, chỉ xóa cache cùng tiền tố, nên không đụng cache hóa đơn/API.
- **Build guard (2 thay đổi):**
  1. Kiểm token LED được thay bằng pin SHA256 của `sidebar-avatar-v24.css` (`157ea34c…`), chặt hơn trước. Mọi đổi CSS sau này buộc phải cập nhật pin.
  2. Kiểm rail đổi từ `rgba(234,179,8,1)` sang regex `#atSideLogout::after` trên khối COPY. Vẫn giữ kiểm logout/export.
  - Có thêm assert nút u447 xuất hiện đúng 1 lần mỗi trang. Không nới lỏng guard bảo mật nào.
- **date-range-picker-v1.js (mới):** `innerHTML` chỉ dùng markup tĩnh và hằng `WEEKDAYS`, không chèn dữ liệu người dùng. Không có `fetch`, storage hay `postMessage`.
- **Add-on `background.js` (đúng 2 thay đổi so với 408e9ef4):**
  1. Bỏ `configureGlobalSidePanel()` chạy ở top-level mỗi lần SW thức. Cấu hình vẫn chạy ở `onInstalled`/`onStartup`, mặc định do manifest cấp.
  2. `autotaxWebBridgeOpen` mở theo `windowId` của tab gửi (có kiểm `>=0`) thay vì `tabId`.
  - Kiểm nguồn gửi `autotaxWebBridgeSender` (origin `https://tracuuhoadon.top`) giữ nguyên.
- **Add-on UI:** bỏ nút giao diện sáng/tối trong panel cùng handler trong `addon-theme.js` (theo UI A8 R2), đổi nhãn “Mua gói”/“Chia sẻ”, và đặt lại vị trí datepicker. Không phát hiện vấn đề bảo mật.

Kết luận review: **không có RED mới từ CC1** cho cặp này. RED-1 (CW1 `canCancel`) vẫn mở như trước.

## 4. Windows MV3 thật — Add-on a9b5c020 (+ Web 1822ccd3 local)

Môi trường: Chromium 159.0.8154.6 (Playwright 1.65.2), Windows 11, profile TEST mới mỗi lần chạy, Owner profile không đụng tới.
- Kill-switch mạng: mọi host trả NOTFOUND, riêng `tracuuhoadon.top` trỏ về fixture HTTPS `127.0.0.1:8443` phục vụ đúng `docs/` của 1822ccd3. Fixture chặn các route bị loại (451).
- Harness: `tools/chromium-qa/qa-p1-sidepanel.cjs`.

**run3: 25/25 PASS (RAW)**

| ID | Kiểm tra |
|---|---|
| E1–E4 | ID `mkiaplokedmdchiblhfgjgopbfnibhij`; 136/136 tệp Chromium phục vụ giống byte tree (background.js đúng R2, không phải R1 stale `223c4997`); manifest 1.3.0.28; `onInstalled` cấu hình panel |
| S0 | Web `/signin/` ping Add-on qua externally_connectable (logged-out: authenticated=false) |
| S1–S2b | Click thật trên Web → bridge mở Side Panel theo **cửa sổ** (ui=sidepanel), đúng 1 panel, render được; không mở tab fallback hay trình xem hóa đơn |
| S3 | Panel giữ nguyên document qua 8 lần đổi tab (Web, Lite, blank, tab Web thứ 2) |
| S4a–c | Cửa sổ mới không thừa hưởng panel; bridge ở cửa sổ 2 mở panel riêng; đổi focus giữa hai cửa sổ giữ cả hai |
| S5a–b | Đóng panel cửa sổ 1 (cửa sổ 2 không bị ảnh hưởng); mở lại qua bridge cho document mới |
| R1–R4 | SW dừng thật (CDP runningStatus RUNNING → STOPPED và giữ nguyên). Click Web đánh thức **instance mới** (marker mất, timeOrigin mới). Cấu hình panel còn nguyên dù không còn `configureGlobalSidePanel()` lúc thức. Session/local storage giữ. Panel đang mở sống sót. Mở nguội (panel đóng + SW dừng) vẫn mở đúng cửa sổ, giữ được user gesture |
| B1–B4 | Restart êm: cùng ID, local giữ, session xóa, `onStartup` cấu hình; bridge mở panel. Crash (taskkill cây tiến trình) rồi mở lại: trạng thái giữ, bridge mở panel |
| N1, N2, P1 | Không có TCP ra ngoài loopback; không request route bị loại; Owner profile không đổi |

Lịch sử giữ nguyên, không xóa:
- run1 19/25 và run2 22/25 là **FAIL do harness**, không phải lỗi Add-on.
- Chrome 159 báo `windowId:-1` cho ngữ cảnh SIDE_PANEL theo cửa sổ. Harness đã sửa để đọc cửa sổ từ chính document của panel.
- Worker Playwright không phát `close` khi SW dừng, nên harness chuyển sang theo dõi runningStatus qua CDP.
- run2 chọn nhầm tab Lite (redirect `/signin/?next=/lite/`) làm “cửa sổ 2”. Harness đã sửa để lấy trang từ sự kiện `page`.
- Kết quả R5b 8/8 SW của bản trước vẫn giữ theo đúng hash đã đo.

Raw net-log (chứa địa chỉ máy) không đưa vào gói. `netlog-summary.json` giữ SHA256 của chúng.

## 5. Còn mở

- RED-1 (CW1: `canCancel` + route hủy).
- OBS-1/OBS-1b HOLD (Owner).
- S2d chính sách audit (A8/Owner).
- Đăng nhập/cách ly tài khoản thật **BLOCKED** (TEST-NO-GO, cần tài khoản TEST và staging do A8 cấp; Owner yêu cầu production-target only).
- Mục A8 xếp hàng “legal durable quote-receipt / pending_existing” **NOT_RUN**: không có trong dispatch Owner lần này.
- Áp dụng production: chờ A8/Owner. CC1 không chạy SQL live.

## 6. Cách phục hồi

Gói này: `project-notes/autotax/patches/CC1-P1-BACKEND-20261205/` trên nhánh `evidence/cc1-a4-pg17-20261205` (cha R5b `fbf73fb5`). Xem `SESSION-RECOVERY.md` và `SHA256SUMS`.
