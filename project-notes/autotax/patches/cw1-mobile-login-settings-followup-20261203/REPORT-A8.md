# REPORT A8 — Đăng nhập Web/PWA và Chia sẻ MST

Candidate local `1be138b8ace16f0a167e1e8a2806e6091ad72ca4`, tree `a587ba1552e34b09d75381c24be04c2ece7d6d59`. Web production lúc đối chiếu là `822edbff556e087c6ff143fbfd4d34e6404ad102`, script signin công khai vẫn dùng `20261203-auth-simple6`. Candidate kế thừa bản sửa Thiết lập `4a676f31110c6fdd81cdd9e5ab5e9d8064e3c9c8`.

- Patch `from-production.patch` tái lập exact tree từ `822edbff`, SHA256 `7a4dd8a70ca82dcd76fe8113159314263e892744a8d6b7f96c2f21f3ec6388fd`. Patch `followup.patch` dùng từ `4a676f31`, SHA256 `6fe49fab7b8895df390e81db330f1588b447b0b636e00c3b80ee2686cf34b0dc`. Dùng đúng một patch theo preimage.
- AI Memory main `a4767c0efe255e63c920a1ad5ecc79fac63aad58`, báo cáo trước `fc4e3f2fb41a3460bd47fa24e809fb8a7c8ef0dc`. Đối chiếu runbook Auth, hợp đồng SQL quyền MST trong source và hướng dẫn Supabase 0.1.2.

## Thay đổi

- Tái hiện dòng “Đăng nhập chưa hoàn tất” trên source production khi khóa SDK của phiên trước bị giữ. Mã lưu phiên sau khi máy chủ xác minh mật khẩu, dưới khóa riêng chỉ giữ trong thời gian ghi. Khóa xoay token đi theo phiên hiện hành. Kết quả làm mới đến trễ đối chiếu hành động và token trước khi ghi/xóa. Root/Lite PWA và đường /login thống nhất revision tài nguyên.
- Xóa dòng báo khóa bận. Nút Đăng nhập luôn hiện và khả dụng, lần gửi trùng được chặn trong form. Vào workspace sau xác minh và lưu phiên. Bỏ chờ mở kho MST ở form đăng nhập. Kho đã mở vẫn dùng khóa cục bộ, thiết bị chưa mở dùng luồng Quản lý MST hiện có. Đăng xuất Web độc lập trở về form trước khi máy chủ trả lời. Kênh đăng xuất Add-on giữ xác nhận.
- Thẻ Thiết lập dùng một cấu trúc và iframe hiện có. Lấy số MST cá nhân hiệu lực từ lượt đọc quyền tài khoản chung. Sidebar và iframe Chia sẻ MST cùng tiêu thụ số lượng đã xác minh cho đúng owner. Phản hồi quyền được dùng khi đến, độc lập lượt tải hồ sơ chậm. Giữ quyền server và trường hợp gói Free. Giữ đích Chia sẻ MST khi đi qua đăng nhập.
- CSS, cấu trúc thẻ và kho MST giữ nguyên. Thay đổi HTML là phiên bản tài nguyên. PDF HARD LOCK, dữ liệu, cấu hình Supabase và SQL giữ nguyên.

## Kiểm thử

- Baseline Chromium 1 PASS / 4 FAIL trong 5 ca so sánh. Hai ca khóa cũ tái hiện cùng thông báo. Hai ca Chia sẻ MST không hiện khi RPC dung lượng riêng lỗi. Tư cách thành viên không mở quyền.
- Candidate local profile build production 320 tệp. Chromium 156.0.8078.79 với mã thật và máy chủ loopback giả lập 12 PASS / 0 FAIL. Web mobile/Lite worker đang chạy đăng nhập được từ lần bấm đầu với khóa cũ vẫn giữ. Nút giữ nguyên khi password grant chậm, hai lần bấm chỉ gửi một password grant. Không đọc kho MST khi đăng nhập. Đăng xuất mobile về form trong lúc máy chủ còn giữ phản hồi. Chia sẻ MST mở tới nội dung mà không gọi lặp endpoint dung lượng. Có ca không có quyền, gói Free, fallback hợp đồng cũ, refresh đến trễ và đường dẫn trực tiếp.
- Hồi quy Auth nguồn hợp nhất 6 PASS, relay Web–Add-on 3 PASS với API giả lập. Raw Node 89 PASS / 8 FAIL lịch sử. Runtime điện thoại vật lý, PWA vật lý và Add-on MV3 thật NOT_RUN trong phiên. Chưa xác minh lỗi trên phiên thật của Owner. Không thu HAR, mật khẩu hoặc token thật.
- A3 kiểm lại Android/PWA đã cài và Chia sẻ MST theo owner. A8 nhận exact tree trước quyết định rollout. LOCAL BUILD ONLY / NO GITHUB ACTIONS / TEST-NO-GO / A3 VETO. Không đổi production hoặc Automation.
