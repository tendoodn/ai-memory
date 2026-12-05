# Trial lịch sử — quyết định riêng của Owner

Patch chỉ đổi trigger tạo lot. Với lot Trial mới, thời hạn hợp lệ do RPC truyền vào được giữ đến tối đa 7 ngày. Luồng restore vẫn giữ trạng thái trước đó. Không có backfill hay thay đổi lot đã lưu trong patch.

A8 đã ghi nhận 6 MST1 Trial có thời hạn dài hơn 7 ngày, 6 T100 Trial không có thời hạn và 3 lot mỗi nhóm đã quá mốc 7 ngày còn số dư. Đây là số lot trong lần đọc catalog và aggregate tại 009d5094, chưa phải danh sách người dùng, số đã sử dụng, hoặc phép tính lại tại thời điểm cutover.

1. A8/A4 chụp snapshot chỉ đọc và đối chiếu provenance theo lot, khóa ảnh hưởng từ lịch sử restore/revoke, order, Combo, phân bổ renewal và audit cấp gói. Trả aggregate trong evidence. Tách các lot mơ hồ để giữ nguyên quyền lợi đến khi Owner có quyết định.
2. Với nhánh rõ nguồn Trial thực sự, lập phương án trình Owner cho mốc kết thúc, thông báo và thời gian chuyển tiếp. Không hồi tố quota đã tiêu hoặc sửa lot trả phí, companion, renewal và các lot từng restore khi provenance thiếu.
3. Sau phê duyệt riêng, QA độc lập trên dữ liệu mô phỏng production. Lưu preimage theo lot, dry run, các điều kiện khoá và ước lượng tác động. Đối chiếu số quyền lợi, snapshot phục hồi và phạm vi bảo toàn dữ liệu trước khi A8 quyết định áp dụng.

Rollback trigger khôi phục đúng định nghĩa cũ và giữ nguyên byte các lot đã sinh. Rollback code không phải quy trình phục hồi dữ liệu đã bị chỉnh trong một backfill riêng.
