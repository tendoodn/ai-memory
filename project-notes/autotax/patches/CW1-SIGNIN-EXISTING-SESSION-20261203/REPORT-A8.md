# REPORT A8 và SESSION RECOVERY — /signin với phiên Web hiện có

Owner báo Web đang có phiên nhưng mở /signin lại thấy form đăng nhập. Chỉ xử lý luồng này, giữ sửa lỗi khóa Auth của phiên trước.

## Quan sát và tái hiện

- Trong cửa sổ Auth production sau 16:34:30 ICT, có 2 password grant 200 và 7 GET user 200, 2 GET user 403. Truy vấn aggregate theo phiên thấy phiên Android và desktop có GET user cùng REST bảo vệ thành công, không có logout endpoint trong cửa sổ kiểm tra. Không suy diễn danh tính Owner hoặc kết luận hai HTTP 403 của cùng tài khoản.
- Chromium 156 với fixture Auth loopback tái hiện được Web có phiên, mở /signin, GET xác minh bổ sung trả 403 và form hiện ra dù credential đang lưu còn nguyên. Trước 2/3, sau 3/3, bao gồm giữ nguyên token và truy cập RPC bảo vệ giả lập sau chuyển về Lite, giữ luồng đổi mật khẩu và chặn vòng lặp khi workspace chủ động quay về form.
- Với phiên đã lưu, khởi chạy /signin chỉ đọc trạng thái để điều hướng đến Root/Lite, không gọi lại Auth SDK ở trang này. Workspace vẫn sở hữu phục hồi phiên và kiểm soát quyền như trước. Luồng recovery, OTP, lỗi callback và trạng thái quay về form từ workspace vẫn giữ form phù hợp. Không thêm đường dẫn ra ngoài origin. Tiếp tục chuyển đích đúng sau khi xác minh một lần đăng nhập mới.

## Source và triển khai

- Preimage `b772ce6b4dc07f5de4f1d9475bf1c586a21b4fb5`; live `822edbff556e087c6ff143fbfd4d34e6404ad102`, tree `3b439bc5cbb0983c3000f96e4ab0d2645f34628a`. Patch SHA256 `4e237d73dba2d5f3f52dc6d71b5c163fdb4bf02ac1b5570982e9ba230af77564`; exact apply/reverse PASS. Production build 320 tệp, 79/79 test build; manifest SHA256 `c80245aa1d5dbf97f1ceadd221a5b116570d073b2f3c67204538d2dc7269fc3c`. Không sửa R28 khóa, PDF/TP/MST, Add-on hoặc DB/DNS/Auth settings. NO GITHUB ACTIONS.
- Chromium regression bằng Auth fixture 2/2 cho khóa Auth từ phiên trước và 6/6 cho PWA/relay/mở form, gồm service worker cũ cập nhật rồi đăng nhập và đăng xuất. Chrome MV3 thật vẫn BLOCKED, không suy diễn từ fixture.
- Cloudflare Pages `bc3b046f-6919-42d7-8916-cb0333a7ed18` deploy success 16:45:31 ICT, canonical đúng commit. Public /signin HTTP 200 đúng version simple6; hai Auth JS và hai service worker trùng byte local. Chromium desktop và Pixel 7 mở form guest hoạt động. Chưa dùng credentials production hay kiểm phiên đang lỗi trên thiết bị Owner.

## Điểm tiếp theo

Trên tab đang đăng nhập ở trang tra cứu, truy cập trực tiếp /signin trong chính profile đó. Điểm cần xác nhận là quay lại workspace mà không bị mất phiên. Nếu vẫn hiện form, ghi thời điểm, URL cuối và liệu / hoặc /lite/ trong cùng profile có sử dụng được mà không đăng nhập lại. Không thu mật khẩu, token, HAR hay dữ liệu hóa đơn. A3 tiếp tục xác nhận độc lập; A8 giữ điều phối release và tình trạng QA.
