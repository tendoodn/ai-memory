# REPORT A8 · CW1 R14 · Cloud503 và quota seller

FREE ONLY · LOCAL BUILD ONLY · NO GITHUB ACTIONS · PDF HARD LOCK · TEST/NO-GO · A3 VETO. Phiên gốc CW1. Owner a1e4e99, quyền kỹ thuật 8fe14ff, contract 8b72ea5, luật Automation 6fc0f57 và chính sách Cloud503 7743bca. Áp dụng autotax-regression-guard.

| P0 | Trước → sau |
|---|---|
| 1 Logo V13 | PASS tĩnh kế thừa, visual Add-on BLOCKED |
| 2 DATA365 | R13 VM PASS. A5 extended gốc 0/15 do mock selector, adapted 13/15 → 15/15. Chặn trang trí khi trùng mã catalog hoặc benefit. Gate tĩnh URL customer/combo FAIL |
| 3 Một tài khoản | Auth relay 8/8, paired VM 2/2 kế thừa |
| 4 Phiên và token | Reset giữ nguyên blob 78dce754fb83e3edcbc143d3de22ee00af5f47d5 có A3 baseline 4/8. Marker-order chờ hợp đồng reset_at và scope A8. MV3 Chrome BLOCKED |
| 5 XML/Cloud | Caller mock thích nghi 16/28 → 28/28. Raw gốc còn FAIL và chờ A3 |
| 6 MST | Mock PASS kế thừa, runtime NOT_RUN |
| 7 Quyền/quota | Chặn va chạm seller trong lô Web paid trước mọi RPC, kể cả qua mốc 250. Free và same-seller dedup giữ. Quota 1GB thực tế NOT_RUN. Backend seller-aware chờ migration/ACK A4 |
| 8 Web/Lite/PWA | Build local PASS, R14 runtime NOT_RUN. PWA R13 28/28 mỗi scope giữ. Gate phiên bản cache và portal còn mở |
| 9 Tendoo | Ticket 12/12, send 3/3, verifier 41/41 mock kế thừa. Provider thật NOT_RUN |
| 10 PDF.zip | EXPORT 7/7 và ZIP dựng 2/2 kế thừa. Chrome Add-on BLOCKED |
| 11 Excel | Workbook 4/4 và sink 5/5 kế thừa. Chrome Add-on BLOCKED |
| 12 Regression | Cloud/paid mock 18/29 → 29/29. Raw R13 141/154, R14 139/154. Ca 85/94 PASS, 88/97/141/143 mới FAIL |
| 13 Tích hợp | Exact Web R14, Add-on R13. Syntax và build Web PASS. A3 QA và tích hợp contract mới chưa hoàn thành |

Cloud-first outage chỉ đọc local đã xác minh, hoặc trả tạm gián đoạn. Device-first chỉ gọi Tax sau local miss rõ ràng có quyền độc lập và scope hợp lệ. Dùng luồng lưu XML có fence qua commit, không ghi Cloud khi outage. 401/403/429, proxy404 và hash/identity fail không kích hoạt fallback. Raw gốc không có mock xác minh danh tính/cache writer cho bốn ca mới đỏ. Raw 101 recovery còn mock Tax do phép enrichment trên fixture thiếu dòng XML. Báo raw riêng, giữ nguyên assertion và chưa miễn trừ. A3 cần replay QA56, kiểm chính sách outage/recovery và quyền thực tế.

Web preimage 215ec93283c1fc572eeb17340a0cd9900269ab4a tree 8d14588445282b3ce95c8113610a08fd91c46b79. Web R14 80bdf9bc3b15e7ccc5509ac2f496c4a88cd391cc tree 4c9312f98babbaf1bab3236148a6af21dfcc5e5e. Patch SHA-256 ecf35d425e67c5d51a235ffd44b53eb29bbbb1bde46d02c90dec99da43289af0. Add-on 39b8e521725336e789dc51c7907c53336bfda6a6 tree 6801dc8eed28154ed19039503be3ce115f00df66. Reverse check PASS. PDF và route bảo vệ kiểm diff. Build báo 35.487.533 → 35.488.414 byte, chưa đo latency/RAM.

A5 xác minh source và chuyển A3 qua kênh đã duyệt. A3 ưu tiên Cloud/raw/reset và kiểm phiên bản hỗn hợp. A4 bàn giao versioned contract, ACK và rollback qua A8/A5. A8 chốt scope URL/cặp script và SW cùng hợp đồng reset_at. Hai lượt quét riêng vẫn có thể va chạm quota dưới v118. Không sửa SQL dùng chung, production, merge/deploy hoặc Automation.
