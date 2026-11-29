# AutoTax — rà soát quyền Cloud phía máy chủ — 29/11/2026

Trạng thái: **TEST / NO-GO**. Không sửa mã sản phẩm, không ghi dữ liệu Supabase/D1/R2, không deploy/merge/phát hành, không GitHub Actions.

## Mốc (chép từ ghi chú trước, CHƯA xác minh lại trong phiên này)
- Web hddv/main và Cloudflare Pages: 271bc769427cc624b9463da6420ba9197845ff14
- Add-on candidate: 0b228e1c211d965ef7f11f27070212c0e68f642b, branch fix/unified-addon-excel46-20261129

## Blocker
- Gắn repo tendoodn/tax (quyền push) vào phiên bị bộ kiểm tra quyền từ chối (Unauthorized Access). Không thử lại, không lấy mã bằng đường khác.
- Vì vậy CHƯA làm: chạy lại test, chẩn đoán 10 file test FAIL, xử lý docs/version.json 1.3.0.1 lệch manifest 1.3.0.28.

## Đã kiểm tra (đọc định nghĩa/mã đang chạy, chỉ đọc; không phải nghiệm thu bằng tài khoản thật)

### Supabase lggtdlxztweyyzdcjkbg
- autotax_cloud_status_v1: state là never_enrolled / grace / active / ineligible / revoked / expired. Trả null khi phiên không hợp lệ hoặc p_msts null hay quá 20 MST; trả [] khi không MST nào đúng định dạng. expiresAt/deleteAt là epoch **mili giây**. anon không có quyền execute.
- Quyền trả phí tính theo **tài khoản** (expires_at lớn nhất của mọi entitlement còn active). Từng MST còn phải qua personal_allowed: không phải MST được chia sẻ, nằm trong số slot MST trả phí. paid_snapshot cùng logic.
- Hệ quả cần owner xác nhận: một entitlement của MST A bị tắt vẫn có thể active nhờ entitlement của MST B trong cùng tài khoản.
- Định dạng MST: 10/12/13 chữ số, không dấu "-". addon_mst_assignments: 12/12 dòng khớp.

### Worker production
- autotax-xml-grants-production: yêu cầu read/write gọi lại paid_snapshot; không đủ quyền thì từ chối. Shared grant không bật ở production.
- autotax-xml-sync-production: gọi grants trước khi đọc/ghi, kiểm tra lại quyền trước khi trả dữ liệu.
- Gia hạn: D1 trigger cloud_paid_entitlement_renewal cập nhật cloud_grants.expires_at khi payment_version tăng.
- Kết luận theo mã: máy chủ tự chặn quyền hết hạn/chia sẻ, không dựa vào cache của Add-on. Bản sửa client ở 0b228e1c là lớp phòng thủ thêm.

## Rủi ro mới: hạn mức bị trừ trước khi xác thực
- autotax-xml-sync-production trừ cloud_resource_usage (theo tháng UTC) TRƯỚC khi kiểm tra Authorization, kể cả yêu cầu không có token.
- /v1/eligibility trừ cloud_eligibility_budget (128 lượt/ngày) khi header chỉ cần đúng dạng "Bearer x", trước khi token được xác minh.
- Với giới hạn D1 hiện tại: khoảng 2.202 yêu cầu PUT /v1/xml (21 MiB work_bytes mỗi yêu cầu, giới hạn 48.500.000.000) là hết hạn mức cả tháng; sau đó tải lên / tải XML Cloud nhận 429 cho mọi người dùng đến tháng UTC sau.
- Sử dụng 2026-11 lúc đọc: requests 1.449/200.000; work_bytes 8.234.991.616/48.500.000.000 (khoảng 17%).
- **CHƯA xác minh người ngoài có tới được Worker hay không**: còn phụ thuộc proxy functions/api/cloud-xml.js (repo hddv, chưa đọc) và route của Worker. Không gửi thử vào production.
- Hướng sửa đề xuất (chưa làm): từ chối token thiếu/sai trước khi trừ hạn mức lớn; chỉ trừ chi phí đầy đủ sau khi authorize; giới hạn tần suất theo nguồn gọi. Không bỏ hạn mức.

## Biên nhận phiên
- File thay đổi: chỉ ghi chú này và CHECKPOINT.md trong ai-memory.
- Test sản phẩm: không chạy test nào. Số 2.202 là phép tính từ hệ số trong mã và giới hạn D1, không phải test tải.
- Release: không có ZIP/CRX, không merge, không deploy.
- CHECKPOINT trong repo tax: không cập nhật vì chưa có quyền truy cập.

## Chưa kiểm tra
SHA deploy Pages, SHA web main, mã proxy, quyền Cloud bằng tài khoản thật paid/unpaid, Tendoo thật, Web/PWA trên điện thoại, XLSX so mẫu cuối, PDF.zip, đóng gói ZIP/CRX.

## Prompt cho agent tiếp theo
Đọc AGENTS.md, CHECKPOINT.md, ghi chú này và SESSION-HANDOFF-20261129-LOCAL-RECOVERY.md. NO GITHUB ACTIONS / LOCAL BUILD ONLY. Cần owner cho phép rõ ràng việc truy cập repo tax (và hddv nếu đọc proxy). Tiếp tục đúng candidate 0b228e1c, không dùng tax/main. (1) Chạy toàn bộ regression, chẩn đoán lỗi, không nới test. (2) Đối chiếu test quyền Cloud với state thật của máy chủ: chỉ active được dùng Cloud; null/[]/state khác bị từ chối; expiresAt là mili giây. (3) Đọc functions/api/cloud-xml.js để xác định yêu cầu không token có tới Worker không; nếu có, đề xuất bản sửa hạn mức cho owner duyệt trước khi deploy. (4) Xử lý lệch docs/version.json có kiểm chứng. (5) Làm tiếp các mục nghiệm thu trong ghi chú local recovery. Giữ nguyên các chính sách PDF, Tendoo, ID/khóa ký.
