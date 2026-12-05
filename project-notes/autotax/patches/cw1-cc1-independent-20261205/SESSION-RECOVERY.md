# SESSION RECOVERY · Review độc lập CC1 r2

Xác minh `SHA256SUMS` trước khi mở evidence. Khôi phục ba nguồn pin trong `REPORT-A8-CC1.md`. Từ A4 copy bundle gốc vào thư mục candidate, kiểm 25 SHA. Áp patch ACL d0a6389c0 một lần. Áp đúng thứ tự `cc1-broker-sequence-gate.patch`, `cc1-rollback-broker-role.patch`, `cc1-truncate-epoch-guard.patch`. Khôi phục file review-only ACL trong inventory và kiểm 29 SHA của `CANDIDATE-BUNDLE-SHA256SUMS` từ handoff CC1. Đây là fixture dựng từ catalog, chỉ chạy trong PG17 cô lập.

Giải nén `review-evidence.tar.gz` dưới thư mục review. `input/cc1` chứa nội dung pin từ AI Memory trong lần replay này. Dùng runtime PG17 đã được bàn giao tại `dd94c26edeac9b64383a7910a45d3dd6666f679f`. Linux cần đặt `LD_LIBRARY_PATH` tới lib tương ứng của runtime trong phiên chạy.

- `python3 qa/adapt_runner.py input/cc1/tools/run_a4.py qa/run_cc1_local.py`.
- Chạy `python3 -u qa/run_cc1_local.py <pg-bin> <candidate> <fixture> <output>`. Cùng bốn đối số cho `qa/supplemental.py` và `qa/business-writers.py`. Worker dùng `CW1_WEB` trỏ tới exact Web từ 915ae021 nếu workspace đổi đường dẫn.
- `qa/reconcile.py` so kết quả đã chạy với ledger CC1. Sáu ca lịch sử giữ trạng thái NOT_RUN. Kiểm tra fixture/role, rollback đầy đủ, Worker và luồng Trial nằm trong log riêng. Các lệnh cố định đường dẫn workspace chỉ cần đổi root khi di chuyển môi trường.

Theo dõi RED all-writer, hợp đồng ceremony atomic, legal A6/CC1 và CC1 review cặp CW1. Cần A8 chọn maintenance/F3 và khóa nguồn trước khi đóng gói. Kết quả review không đổi quyền triển khai.
