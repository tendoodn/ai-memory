# REPORT A8 — CW1 P1 integrated Web/Lite/PWA và Add-on

## Exact source bàn giao A3/A8

| Surface | Baseline | Integrated commit | Integrated tree |
| --- | --- | --- | --- |
| Web/Lite/PWA | `c9086cfaaa6587132eddc7033b9851c745c2be52` | `c447fb68386aa524a3a0bd7b9b4873401427cb0b` | `c3f49f66e0d7a41056ec9d69ead74b344a2ae5e4` |
| Add-on | `9b3a151e8c35af2c4515484b73f67c6525b29a2f` | `e951cb22370abbf7cc7682389a8d7fed5f6a540c` | `1a6a3b4a15934b4c44eb4143ada2e8c88a3473d6` |

Add-on giữ BC đã PASS độc lập trên tree `932d13f0ebb784df37dc619b3710a6abca1fe333` theo A3 `20e6fbd9e1a1c54d5fb895a10c3ab7714d45dde8`. Commit tích hợp có đúng một parent là commit review BC. Không replay patch BC hay các ca đã PASS độc lập. P0 đã được Owner nghiệm thu.

AI Memory lúc bắt đầu `20e6fbd9e1a1c54d5fb895a10c3ab7714d45dde8` / tree `dd974a49321a1e4d93e619d1d31f953d2db677a0`, mới nhất đã đọc `e132c4e94112b2ee18a87f54a0243d5ccaf39eb8` / tree `fac01d28329051367c035fdae336dcdd787ae796`. Project AGENTS `84b72a5234e22d89fee392d1b42323cbbf671643`, CHECKPOINT `56742379c00513ea8bd2a2a90bc12c351ef3a433`, ACTIVE-TEAM `19fc8b83fbbe0331c3001a2d847f18cc0556e96d`, root routing `ee12c9497c936c86df1fe6d4735a2ce194df5e65`. Dùng AutoTax regression-guard, atomic-engine và invoice-integrity đã đọc ở lượt chuẩn bị, cùng Cloud Runtime. Gói chứng cứ A3 có 29/29 inner SHA xác minh cục bộ.

## Inventory

| Patch | Surface | Quyết định |
| --- | --- | --- |
| A1 password-toggle | Add-on | Tích hợp đúng preimage SHA256 `c27a83addb21e025dd5a24c0e16545bd24acc8a6f9790ddd2b569a819e36619e` và postimage `a986c811d7542aa1d70dfad082cf75188cd7ab8b94c8c90acab6916100d442f7`. |
| A1 datepicker và Web password-toggle | Web/Add-on | KEEP_CURRENT vì khác implementation. Lịch hiện hành giữ nguyên byte. |
| A4 Filter / Capacity | Web | Tích hợp hai patch đã qua review, postimage trùng bản đã kiểm thử 224/224 và 1044/1044 synthetic. |
| A4 Profile V6 | Web | HOLD. RED-A4-V6-01 vẫn mở. A4 đã đăng ký writer riêng `docs/mst-sync.js` tại `e132c4e9`. CW1 giữ cả ba preimage V6. A3 nghiệm thu fix trước khi đưa vào cây tích hợp. |
| A7 date formatter, sort keys, RED01 | Web/Add-on | Tích hợp đúng hai module mỗi surface. Tất cả năm module trong mỗi fixture đã nghiệm thu trùng byte với cây tích hợp. Giữ `xlsx.js` và worker script hiện hành. |
| A2 Announcement V5, Tendoo combined display, serializer, Prefix B/detailExtra E và prototype đã REJECT | Cả hai | KEEP_CURRENT. |
| Cache refs CW1 | Web/Lite/PWA | Một revision `20261203-p1-final1` cho public entry → lazy loader → hai module XLSX và entry → shell → iframe → customer/MST. Bump static cache Root v314, Lite v306. Giữ vòng đời cache hiện có và các revision Auth đã duyệt. |

Các patch thành phần, patch tổng, bundle nguồn và SHA256 nằm cùng báo cáo. Giữ bundle BC tại evidence `6efb6aa076ea1249635226a5a4aee4c54ff4d923` làm prerequisite. Patch tổng từng surface đã apply → write-tree → reverse khớp exact tree. Hai bundle được phục hồi và kiểm tra từ repository riêng. Tệp `*-source.txt` là inventory path và exact source. Web build production-mode cục bộ tạo 320 tệp, gate 79/79. Không chạy bộ đóng gói Add-on.

## Regression và provenance

- Chromium 156 với Web PC và Lite màn hình điện thoại giả lập, server loopback. **2/2** ca chọn đúng iframe và script revision, cập nhật cache, đọc shell version mới offline, rollback lại cache cũ, giữ session và dữ liệu giả lập. Trên từng route worker XLSX thật trả kết quả ở ca bình thường. Ca structured clone lỗi đi fallback, bộ đếm 2 worker được tạo/2 được đóng, 0 timer tồn. SHA của 6 mục trong workbook giữa hai đường chạy trùng.
- Add-on **9/9** ca giao diện Chromium fixture gồm header V13, side panel, Mini, floating, dark/light. **12/12** ca lịch/theme gồm popup lịch ở 280/320/500, bàn phím, cancel/apply và reduced motion. A1 password parity **8/8** mỗi bản. Fixture thực thi đúng mã/DOM trong phạm vi kiểm tra với Chrome API giả lập. Manifest khai báo toolbar mở side panel `index.html`, không khai báo popup extension riêng. Chính sách `ExtensionInstallBlocklist=["*"]` chặn MV3 cho ID AutoTax. Native toolbar popup, installed MV3 và thiết bị thật chưa được kiểm thử.
- Auth provenance khớp từng hash A3 của Owner / R15 UI / BC / cây tích hợp. `license.js` đã có owner/epoch fence trong R15. `web-auth-sync.js` đã có generation fence và xác nhận ACK logout trước V13. Đoạn authority trong `background.js` giống R15 theo byte. Khi so với Owner, phần thêm thuộc Tendoo journal/fencing và hàm sender native được chuyển vị trí với nội dung nguyên byte. Logic protected không đổi giữa BC và P1. Manifest giữ key gốc, ID `mkiaplokedmdchiblhfgjgopbfnibhij`, numeric `1.3.0.28`, display `1.3.0.4.18`, externally_connectable đúng domain.
- Lượt này harness dùng cả file content relay lẫn worker từ đúng Add-on được ghép. Web tích hợp + Add-on tích hợp **3/3** case logout legacy/canonical và khác owner. Web tích hợp + Owner Add-on **3/3** cùng case. Hai bộ dùng loopback Auth và Chrome storage giả lập. Các bản trước chỉ đổi worker và dùng chung content script Owner trong harness. Live login/token rotation, real MV3, dữ liệu thật và full independent QA trên cặp mới chưa được xác nhận. Những lần thử PWA fixture ban đầu sai cách chờ Promise và thiếu columns trong workbook mẫu, log gốc được giữ trong `regression-log.txt`. Không sửa mã sản phẩm theo các lỗi fixture.
- Syntax 11/11 file JS đổi. Web Auth/SQL/PDF/XLSX serializer và Add-on Auth/PDF/XML/Tendoo còn nguyên so với baseline tương ứng. BC không quay lại. Packager cũ còn contract `web/tendoo-import.js` và `needsDetailRefresh`. Chỉ A2 xử lý sau A8 khóa nguồn, giữ integrity và không phục hồi module BC.
- Cloudflare canonical hiện vẫn là `c9086cfaaa6587132eddc7033b9851c745c2be52` tại deployment `7566d61c-7a4f-4de2-af12-f6d0509af147`. Cặp integrated đã sẵn sàng gửi A3 nhưng chưa có kết quả nghiệm thu độc lập và A8 lock. Không deploy, không giao A2 build, không đổi Automation, không GitHub Actions.

## SESSION RECOVERY

Đọc AI Memory mới nhất, A3 `20e6fbd9`, A4 scope `e132c4e9` và báo cáo này. Phục hồi Web bằng exact c9086cfa rồi fetch ref `refs/heads/review/cw1-final-p1-web` từ bundle. Phục hồi Add-on theo chuỗi bundle V13 e92a7495, BC 9b3a151 (đã PASS) rồi bundle này ở ref `refs/heads/review/cw1-final-p1-addon`. Kiểm tra `SHA256SUMS` và hai commit/tree trước thử nghiệm. A3 chạy phần mới trên exact pair, A8 xác minh và khóa từng surface, A4 giữ độc quyền phần rekey cho tới QA độc lập. Nếu A8 khóa Add-on thì A2 mới tiếp nhận đóng gói. Web áp dụng luật Owner `656f21fb` sau khi qua release gate. AUTOMATION OFF / NO GITHUB ACTIONS / PDF HARD LOCK / A3 VETO.
