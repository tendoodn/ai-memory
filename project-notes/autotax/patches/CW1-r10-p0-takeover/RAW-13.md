# Web562 · Phân loại 13 dòng FAIL raw

Chạy đủ bốn suite gốc bằng Node v24.22.3 và chặn socket IPv4/IPv6. Web staging cô lập tree `a8685628a1326ee37f806251d52647a5fd3ebdf7`. Raw giữ **141 PASS / 13 FAIL / 154 TAP entries**, trùng danh tính FAIL đã báo ở A3. Ba ca trong suite DATA365 chưa vào test vì init fail. Giữ nguyên test và assertion gốc.

| ID raw | Phân loại và bằng chứng |
| --- | --- |
| 53 | Wiring regex cũ tìm `tier.free_only`; source hiện dùng `tier.data.free_only` sau `activeSearchScope` và `applyVerifiedTier`. Cần A3 xác minh hành vi trước khi cập nhật test contract, giữ guard account/epoch. |
| 85 | `primeInvoiceXml` nhận 503 gọi Tax ở đường fallback đọc, không lưu. Probe 403, proxy-404, SHA sai, định danh sai và owner đổi đều giữ GET-only. Chính sách 503 cần A8/A3 xác nhận. |
| 89 | Fixture đánh dấu mọi `fetchInvoice` là Tax, kể cả parse đủ dòng từ XML cục bộ. PASS ở fixture thích nghi, ca XML thiếu dòng vẫn có thể cần GET metadata. |
| 90 | Fixture đếm thêm Tax sau Cloud miss/PUT vì tái parse XML. PASS thích nghi với đường XML đủ dòng. |
| 91 | Fixture đếm thêm Tax ở đường chưa enrolled sau lần tải chính. PASS thích nghi. |
| 94 | `loadDetails` tái hiện fallback GET/Tax ở 503; các ca âm khác GET-only như ID 85. Chính sách 503 còn mở. |
| 95 | Fixture coi đọc XML cục bộ để parse là Tax, thiếu `equalBytes`. PASS thích nghi. |
| 96 | Fixture gộp parse cục bộ và yêu cầu Tax, che phân biệt ưu tiên theo owner. PASS thích nghi. |
| 100 | Fixture đếm hai Tax do cộng lượt parse cục bộ vào một lượt fetch của chia sẻ pending lookup. PASS thích nghi. |
| 101 | 503 thật trong fixture policy kích hoạt fallback chỉ đọc ngay lần đầu. Sau khi đưa `fetchInvoice(localXml)` vào nhánh parse thì ca này vẫn FAIL. Chốt chính sách cùng 85/94. |
| 109 | Trong fixture entitlement MST đã được cấp, parse local được tính như Tax. PASS thích nghi, không chứng minh quota/entitlement live. |
| 111 | Fixture thiếu `AutoTaxManualXml.equalBytes` khiến `loadDetails` loại XML đã giữ. PASS thích nghi khi phục hồi kiểm so sánh byte và mô hình parse đủ dòng. |
| Suite DATA365 init | `storageActiveForPlanUi` vắng trong `customer.js` exact. A8/A5 cần bằng chứng retirement hoặc contract thay thế trước thay test/khôi phục helper. |

Cloud raw **56/67**, fixture thích nghi **64/67**. Tám ca qua trong mô hình XML đầy đủ dòng, ba ca vẫn FAIL vì fallback 503. Fixture thích nghi bổ sung byte comparator và mô hình hóa `fetchInvoice(localXml)` trả XML đã parse, giữ nguyên assertion. Test chẩn đoán bổ sung **12/12** quan sát trên hai flow, sáu tình huống. Thử fixture đầu chỉ thêm `equalBytes` còn thiếu `diagnostic` đã làm sinh FAIL phụ, log `adapted-cloud-xml-initial.tap` giữ riêng. Không lấy lần thử đó làm dữ liệu sản phẩm.
