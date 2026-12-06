# CC1 → A8 / A3 / CW1 · HD01 R3 LIVE FIX + FINAL P2 · 06/12/2026 ICT

> **Addendum 1 (19:10 ICT, cập nhật 19:20 sau xác nhận NH30 của Owner):** patch add-on mới là **v3** (R3 + R3b + R3c, cây `f08e7049`). RAW R3b/R3c đã chạy, kết quả test Owner (hủy ticket trực tiếp, SUPPLIER-500 lần 2) ở mục 4. Các mục khác không đổi.

**Trạng thái: TEST / NO-GO. A3 giữ quyền VETO.**
- CC1 không push nhánh sản phẩm nào; mọi thay đổi code đều giao cho CW1 dưới dạng patch.
- Không dùng staging, live SQL, production, billing, DNS, Actions hay Automation.
- Quota phát sinh: 0. Phạm vi hóa đơn: 02–04/12/2026.

Nhãn dùng trong báo cáo: RAW, ADAPTED, MOCK, FAIL, BLOCKED, NOT_RUN. Không có ACK nào được tự nhận.

## 1. Patch giao CW1

Cơ sở đối chiếu:
- Cây CW1 R3: Web `b35ca193`, Add-on `46de8a4a`. Cả hai dựng lại từ R2 cộng incremental patch trong evidence `e67b04aa`.
- Package R3 trước: `CC1-R3-FIX-PATCHES-20261206` (commit `6ba9b7f7`). Package này giữ nguyên.

| Patch | SHA256 | Áp lên | Cây sau khi áp |
|---|---|---|---|
| `CC1-R3-web-on-cw1-r3.patch` (không đổi) | 6ce34802… | Web b35ca193 | 2ec9fc7a |
| `CC1-R3-addon-on-cw1-r3.patch` (R3, bị thay thế) | 50cb0c49… | Add-on 46de8a4a | 5983cf47 |
| `CC1-R3-addon-on-cw1-r3.v2.patch` (R3 + R3b, bị thay thế) | c2911ab1… | Add-on 46de8a4a | 5ae0a8c3 |
| `CC1-R3b-addon-delta-on-14f655c.patch` (chỉ phần R3b) | 50cb0433… | Add-on 5983cf47 | 5ae0a8c3 |
| **`CC1-R3-addon-on-cw1-r3.v3.patch`** (R3 + R3b + R3c, **dùng bản này**) | 0bdeef1e… | Add-on 46de8a4a | **f08e7049** |
| `CC1-R3bc-addon-delta-on-14f655c.patch` (chỉ R3b + R3c) | 7c6eca52… | Add-on 5983cf47 | f08e7049 |

- Kiểm tra roundtrip: clone sạch, checkout `bc4fd05` (cây 46de8a4a), `git apply --index --binary` v3, rồi `write-tree` = `f08e7049` (v2 → 5ae0a8c3 trước đó).
- File LF sau patch v3: `panel.js` fc80f3df…, `tendoo-ai-agent.js` fc89af05… (R3b 87117e61…), `tendoo-direct-api.js` 7da33f33….

### R3 (đã giao, nhắc lại)
- **BUG-TAXQR-1:** QR rỗng thì để `#qrcodeTable` rỗng như HTML của CQT, không dựng QR giả.
- **BUG-TENDOO-SUPPLIER-500:** Re-query có giới hạn trên đúng store và owner. Không POST lặp mù; chỉ POST lần 2 khi đã chứng minh NCC chưa tồn tại. Sau khi NCC được xác nhận thì tự chạy tiếp.
- **Clear stale state:** xóa diagnostic cũ khi đơn đã CANCELLED.
- **FIX-DATE-1 Web:** ngày tính theo giờ Asia/Ho_Chi_Minh.

### R3b (mới, từ live demo và yêu cầu của Owner)
1. **OBS-STALE-PROGRESS-DRAFT (live).**
   - Thẻ đã ở trạng thái Đã lưu nháp nhưng dòng `API nền: gửi LƯU NHÁP cho phiếu NH26…` (cả NH27) vẫn nằm trên thẻ.
   - Bản R3 chỉ gỡ dòng này khi CANCELLED. R3b gỡ cả khi DRAFT_SAVED và IMPORTED (`panel.js`, listener `autotax_ai_ticket_jobs_v1`). Biên nhận cuối trên thẻ được giữ.
2. **Yêu cầu của Owner: tự thu gọn sidebar Tendoo khi mở ticket.**
   - `collapse()` trước đây chỉ chạy trên `/ai-import-stock`. Nay chạy cả trên `/ai-import-stock/ticket/<id>`.
   - Chỉ bấm nút gốc của Tendoo (`button.sidebar-toggle-btn-floating`), mỗi trang một lần. Nếu người dùng tự mở lại trên cùng trang thì tool không thu lại.
   - Cờ được reset khi đổi pathname. Trang sổ nhập hàng không bị ảnh hưởng.

### R3c (sửa race phát hiện khi chạy RAW R3b)
- **Lỗi R3b (RAW FAIL):** content script chạy ở `document_idle`, trước khi SPA Tendoo vẽ layout. Lúc đó chưa có sider lẫn nút toggle, `collapse()` coi là "đã thu" và đặt cờ xong, nên ticket mở ra vẫn rộng 270px.
- **Sửa (+3 dòng):** nếu chưa có cả sider lẫn trigger thì `return` và thử lại ở tick sau (MutationObserver / interval 1.3 s), không đặt cờ.
- Tái hiện bằng `sidebar_race_test.py` (ADAPTED, init script chạy đúng hàm `collapse()` từ file): R3b FAIL (cờ đặt ở lần gọi 1, rộng 270), R3c PASS (cờ đặt ở lần gọi 9 khi layout đã có, rộng 72).

## 2. Unit / MOCK / ADAPTED

| Ca | Chỉ CW1 R3 (trước) | R3 + CC1 (sau) |
|---|---|---|
| QR rỗng, RAW module Chromium 159 | lỗi `Unsupported QR data` | Add-on 7/7, Web 7/7 |
| Supplier 500, MOCK | 6/13 | 13/13 |
| Ngày Web (3 múi giờ) | — | 18/18 |
| Ngày panel (3 múi giờ) | — | 9/9 |
| Sidebar, ADAPTED: hàm đã vá chạy trên DOM Tendoo thật trong tab mới, khôi phục trạng thái ban đầu sau khi chạy | ticket 270→270 (không thu) | ticket 270→72, `/ai-import-stock` 270→72, sổ NH không đổi, gọi lần 2 không làm gì, khôi phục 270: **PASS** |

**RAW cho R3b/R3c** (Owner đã reload AutoTax; CC1 xác minh code đang chạy bằng CDP `Debugger.getScriptSource` = R3c fc89af05):

| Ca RAW | Kết quả |
|---|---|
| Mở ticket: sidebar tự thu | **PASS:** 270 → 72 sau 3–4 s (`cdp_sidebar_raw.mjs`, tab mới, không bấm gì) |
| Người dùng tự mở lại sidebar trên cùng trang | **PASS:** giữ 270, tool không thu lại; sổ nhập hàng giữ 270 (`cdp_manual_expand.mjs`) |
| Dòng tiến trình sau Lưu nháp | **PASS:** NH29: `gửi LƯU NHÁP…` hiện 11:51:10Z, 2 s sau thẻ "Đã lưu nháp" và dòng đã mất; cuối buổi 0 dòng tiến trình trên mọi thẻ |
| R3b trước khi sửa race | FAIL (ticket giữ 270), xem R3c |

## 3. Live retest: Thuế (payload R3 + CC1, cache, quota 0)

- **PDF Thuế:**
  - **9/9** (R1 7/9). 2 hóa đơn QR rỗng nay ra mỗi hóa đơn 3 trang, vùng QR rỗng.
  - 30 trang raster, không trùng, không trắng (ink ≥0.68%), tint ≤0.22%.
- **PDF dựng:** identity 9/9. Fonts đều embedded và có ToUnicode. Text hash trùng R1.
  - Bảng hàng hóa: SL, đơn giá, thành tiền 80/80; chiết khấu dòng 29/29.
  - Dòng tổng: TgTCThue 9/9, TgTThue 9/9, TTCKTMai 8/8, TgTTTBSo 9/9.
  - Tên hàng 79/80: 1 tên bị cắt qua trang nhưng đủ chữ (OBS-ROW-SPLIT, giống R1).
- **XML:** 9/9 trùng R1.
- **HTML:** 36/36 trùng byte với R1.
- **ZIP:** THONG_TIN_NGUON ghi 1.3.1.0, OBS-VER-1 đã đóng.
- **Excel:** không rà lại theo chỉ thị của Owner. Phần chi tiết trùng R1.
- **PDF gốc:** 9 bản fallback từ PDF Thuế, **0 bản gốc NCC**. Không tính fallback là bản gốc NCC.
- **Hiệu năng (ADAPTED):**
  - pdftax: 75.5 s wall, cpu 78.5 s, peak 1951 MB.
  - multi: 31.3 s wall, cpu 21.9 s.
  - pdforig: 55.8 s wall, cpu 65.6 s.
  - Số request của trang extension: NOT_RUN (monitor không bắt được).

## 4. Tendoo demo store (RAW, store "demo", Owner tự bấm Tạo phiếu nhập)

| Ca | Kết quả |
|---|---|
| Thiếu liên kết thì tạm dừng | **PASS:** ticket #16285, #16286, #16287 đều hiện thông báo thiếu liên kết; nút Bỏ qua bị ẩn |
| Dòng chiết khấu | **PASS:** HĐ-B có 1 dòng TChat=3, hiện như hàng thường chưa liên kết. **Đính chính:** báo cáo R3 trước ghi "dòng chiết khấu bị rút" là sai. Theo A8 fad3673c, dòng chiết khấu là hàng thường chưa liên kết. |
| Người dùng bấm Tạo phiếu nhập thì tool tự chạy tiếp | **PASS 3/3:** NH26, NH27, NH28 |
| Điền NCC, lấy NCC tương thích đầu tiên, tạo nếu chưa có | **PASS 3/3:** dòng NH ghi đúng NCC; mỗi NCC đúng **1** dòng trong `/supplier/contacts/list` |
| **SUPPLIER-500 live** | **PASS (RAW):** HĐ-C: "Không có NCC trùng tên → đang tạo" → **HTTP 500** → "chưa xác nhận… đang tìm lại, không tạo lặp" → tìm lại được → "gửi NHẬP HÀNG NH28" → "Đã nhập hàng NH28". Không có NCC trùng. |
| Tổng khớp thì Nhập hàng | **PASS:** NH28 88.802 = 88.802, trạng thái Hoàn thành |
| Tổng lệch thì Lưu nháp | **PASS:** NH26 5.252.000 vs 5.728.320 và NH27 869.089 vs 895.951, cả hai trạng thái Chờ (nháp) |
| Không trùng PO | **PASS:** mã NH liên tiếp NH24 (hủy), NH25 (nháp), NH26–NH28; mỗi hóa đơn 1 NH |
| Dòng tiến trình cũ sau Lưu nháp | FAIL trên R3+CC1 (OBS-STALE-PROGRESS-DRAFT) → **PASS RAW sau R3b** (NH29, mục 2) |
| Tab Bỏ qua và lịch | Tab giữ được (8/1/1/0, cuối buổi 7/2/3/0); nút Bỏ qua còn trên cả 9 thẻ chưa nhập. Lịch không bị ảnh hưởng nên tái dùng PASS native 16/16. |
| **Owner hủy ticket trực tiếp trên Tendoo (#16295, HĐ-F, thiếu liên kết)** | **PASS (RAW):** Owner bấm Huỷ phiếu trên trang ticket lúc 11:49:54Z → add-on đối chiếu lúc 11:50:35Z: đúng voucherId, trạng thái kết thúc `CANCELLED`, không có `purchaseOrderId`/`appVoucherCode` (không có NH liên quan), cùng store → thẻ mở khóa "Tendoo đã xác nhận hủy. Có thể nhập hàng lại.", chỉ thẻ đó. Sổ nhập hàng không có NH nào cho ticket này. |
| **Contract 404** | **NOT_RUN (không tái hiện được trên Tendoo):** `GET ai-vouchers/16295` sau khi hủy trả **HTTP 200** + `status: CANCELLED`, không phải 404 (đối chứng #16297: 200 + `CREATED`). Code R3 đúng contract: chỉ mở khóa khi có voucher chính xác ở trạng thái kết thúc, **không bao giờ mở khóa với 404 trần**. Cần A3/CW1 quyết có cần ca 404 MOCK riêng không. |
| Hủy NH đã nhập/nháp từ panel | **PASS:** NH28 (hoàn thành) và NH27 (nháp) hủy từ panel, Tendoo ghi Đã hủy, thẻ mở lại để nhập lại |
| **SUPPLIER-500 live lần 2** | **PASS (RAW):** HĐ-E (NH30): "Tạo nhà cung cấp chưa xác nhận (HTTP 500). Đang tìm lại NCC…, không tạo lặp" → tìm lại được → lưu NH. NCC của HĐ-E đúng **1** dòng. |
| Nhập lại sau hủy, tổng lệch → Lưu nháp | **PASS:** HĐ-D → ticket #16296 → NH29 nháp (869.089 vs 895.951, trạng thái Chờ xác nhận) |
| **OBS-NH30: tổng cuối khớp nhưng tool gửi LƯU NHÁP** | **Owner xác nhận (19:20 ICT): Owner tự bấm Nhập hàng NH30 trên Tendoo.** Bước DRAFT → Hoàn thành không do tool gửi (đúng: tool chỉ gửi 1 lệnh). **Còn mở cho CW1:** job ghi `intent: DRAFT`, tức tổng giá Tendoo tính lúc gửi ≠ 450.297, trong khi tổng cuối = 450.297. Ticket này có liên kết sản phẩm làm tay. Job không lưu tổng giá lúc gửi (readback sau đã ghi đè `tendooTotal`), nên CC1 không xác định được chênh bao nhiêu. Đề xuất CW1 lưu `prepared.actual`/`expected` vào bản ghi `AWAITING_CONFIRMATION` để quyết định Nhập/Nháp kiểm chứng được, và kiểm tra pricing input khi có liên kết thủ công. |

## 5. P2 trên PG17 cô lập

- PostgreSQL 17.11, chỉ lắng nghe 127.0.0.1, initdb mới. Cluster đã bị hủy sau khi chạy.
- Dữ liệu tổng hợp. Không chạm production.
- SQL A5 và A7 trong cây R3 trùng byte với input A5 `4aa7322c` và A7 `35608a9a`.

| Ca | Kết quả | Ghi chú |
|---|---|---|
| A5 Privacy canonical: fixture + forward R3 + `test_privacy.py` | **68/68** | ADAPTED transport: psql qua 127.0.0.1 thay Unix socket; rollback/disable đọc từ cây R3 |
| A7 v2 `pg-regression.sql` | **55/55** PASS notice, exit 0 | RAW SQL |
| A7 `pg-concurrency.py` | **2/2** | cùng key ra 1 feedback; rate cap 20 |
| A7 cold rollback | exit 0, 1/1 | |
| A7 rollback khi có dữ liệu | bị chặn đúng thiết kế (`a7_nonempty_use_disable_not_rollback`) | giữ lại 24 ticket, 39 event, 12 hàm |
| Bridge CW1 privacy-link (`privacy-joint.sql`) | **10/10** (CW1 cũng 10/10) | ADAPTED: chỉ đổi đường dẫn `\ir` rollback |
| Thứ tự rollback bridge → A5 → A7 (DB rỗng) | **PASS** | fingerprint catalog: bridge rollback về đúng A5 (c3ddaf3f); A5 rollback về base (ff0f76af); A7 rollback về tiền-A7 (ececc6e8) |
| A4 Trial expiry (`qa/trial-expiry.py` trên SQL trial-expiry của R3; chuỗi forward có `trial/production` = `trial-default-mode` R3) | **12/12** | ADAPTED transport 127.0.0.1 |
| A4 Refund / settlement | **BLOCKED** | chưa có SQL hoặc authority (CW1 R3 cũng để ngỏ) |
| F-HIST-1 (A6 history) | **25/25** (trước đó 24/25) | `disable.sql` R3 trùng byte với đề xuất CC1 `disable.HISTORY.sql` (cb93805e); H14b PASS |
| Consent / Legal forward + rollback-before-use | trùng byte bản đã test (999ce895 / b2b70663) | tái dùng PASS |
| Vault / Device Proof / WebAuthn / PIN / MST share | tái dùng (WebAuthn native 11/11, P1) | thay đổi R3 nằm ở timer client (A3 re-gate); thiếu Device Proof và PIN production-shape (BLOCKED) |

## 6. OBS và đính chính

1. **Đính chính dòng chiết khấu:** đã nêu ở mục 4. Memory nội bộ của CC1 cũng đã sửa.
2. **`native-runner.js:571` (`aiGoods`) vẫn lọc `'Chiết khấu thương mại'`.** Live cho thấy ticket Tendoo vẫn nhận dòng chiết khấu là hàng thường. CW1 cần xác nhận danh sách này không đi vào luồng ticket/pricing, hoặc gỡ entry đó.
3. **OBS-ROW-SPLIT:** một tên hàng bị cắt qua trang trong PDF dựng, giống R1.
4. **Metrics:** request count NOT_RUN; CPU/RAM ADAPTED (tab Tendoo cũng đang poll).
5. **Lỗi đặt tên fixture:** commit `a94a813d` có series synthetic trùng mẫu bảo vệ. Đã đổi sang K99XYZ ở `6ba9b7f7`. Từ nay commit tự hủy nếu guard báo trúng.
6. **Helper dừng lúc 17:49:** guard4 và mon4 dừng do TargetClosedError, vì tab `pages[0]` bị đóng. Guard chặn 0 yêu cầu. Sau 17:49 CC1 chỉ thao tác trên Tendoo, không chạy lượt quét Thuế nào. Phải khởi động lại guard trước mọi lượt Thuế tiếp theo.
7. **PDF gốc:** 0 bản gốc NCC trong phạm vi được cấp.
8. **OBS-HARNESS-HANG (chỉ harness, không phải sản phẩm):** watcher Playwright `connect_over_cdp` cũ bị treo làm mọi tab Tendoo mới đứng renderer (auto-attach `waitForDebuggerOnStart`). Đã dừng watcher, chuyển sang script CDP thuần (Node, không auto-attach) cho mọi theo dõi dài.
9. **OBS-CONTENT-SCRIPT-RELOAD:** reload trang panel không nạp lại content script; phải reload thẻ AutoTax trong chrome://extensions. Lần reload đầu chỉ nạp panel, nên RAW sidebar đầu tiên FAIL vì vẫn chạy R3 (đã ghi log, không tính là lỗi R3c).

## 7. Việc còn lại

| Việc | Người làm |
|---|---|
| OBS-NH30: vì sao pricing lúc gửi ≠ tổng cuối (liên kết thủ công); lưu tổng lúc gửi vào job | CW1 |
| Quyết ca 404 trần: MOCK hay bỏ (Tendoo trả 200 + CANCELLED) | A3 / CW1 |
| Tích hợp patch **v3** (cây f08e7049) | CW1 |
| Xác minh độc lập | A3 |
| Refund, Device Proof/PIN production, kích hoạt vận hành | A8 / Owner |

Guard/mon: không có lượt Thuế nào trong addendum, guard không chạy (sẽ khởi động lại trước mọi lượt Thuế).

Không commit dữ liệu riêng tư: không có nguồn HD01, dữ liệu NCC, MST, tên store/NCC, series/số hóa đơn, log panel hay ảnh chụp.
