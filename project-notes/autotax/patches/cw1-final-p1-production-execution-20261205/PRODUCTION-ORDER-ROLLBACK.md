# Thứ tự migration production và rollback

Trạng thái **TEST-NO-GO**. Toàn bộ chuỗi được kiểm trên PostgreSQL 17.12 cô lập qua Unix socket, dùng dữ liệu TEST và DDL mô phỏng production. Đối chiếu SHA trong `production-sql/SHA256SUMS`.

| Thứ tự đã kiểm | Tệp |
|---|---|
| 1 | `production/02-v2-and-fence-atomic.sql` |
| 2 | `production/03-broker-acl-review.sql` |
| 3 | `trial/production/forward.sql` |
| 4 | `cc1/04-truncate-epoch-guard.sql` |
| 5 | `cc1/06-vault-truncate-restriction.sql` |
| 6 | `cc1/07-v128-owner-lock.sql` |
| 7 | `cc1/10-p1-backend-red2-red3-l3.sql` |

Migration 02 gộp prerequisite và writer fence. Giữ thứ tự 02 trước 06 và so preimage cho từng bước. Chuỗi local nạp lại đúng các function body đã lưu từ catalog vào fixture, gồm phần quản trị gói, xóa tài khoản và Cloud purge. SQL10 dùng transaction, lock timeout 5 giây, kiểm tra fingerprint đầu/cuối. Hai FK mới dùng `ON DELETE CASCADE NOT VALID`. Ca đếm orphan trả 0 ở fixture.

Trước cutover, A8 và QA đối chiếu fingerprint, ACL, constraint hiện hữu và số orphan của hai bảng production theo quyền chỉ đọc, kiểm tra tải và thời điểm lấy lock, xác định snapshot phục hồi, phiên bản Web/Add-on tương thích và phiên TEST được duyệt. Nếu có drift hoặc orphan, giữ gate và chốt cách xử lý riêng. Giữ Device Proof và Legal checkout mới ở trạng thái tắt. Giữ OBS-1 và việc giữ audit row sau Auth cascade ở trạng thái HOLD để Owner quyết định.

Khi cần rollback chỉ Web/Add-on, phục hồi cặp trước đã xác minh tương thích với Vault fence đang bật. Khi cần rollback SQL10, quiesce các writer liên quan, đối chiếu postimage rồi dùng `cc1/10-p1-backend-red2-red3-l3-rollback.sql`. Local rollback đã khôi phục fingerprint và bỏ hai FK cùng helper, rồi forward lại đúng fingerprint. Rollback migration chỉ đổi mã và constraint. Dữ liệu đã xóa cần phục hồi từ snapshot được duyệt nếu nghiệp vụ yêu cầu. Với Vault V2 sau khi đã có dữ liệu sealed, giữ ciphertext, epoch, khóa và bản sao tương thích, dùng operational stop theo điều kiện trong tệp. Xem xét rollback Vault V2 trước sử dụng riêng theo preimage và điều kiện dữ liệu lạnh.

[CC1 SQL10 và handoff](https://github.com/tendoodn/ai-memory/commit/5335f13c1122e6eef62841c49ffdd31a061d7421)
