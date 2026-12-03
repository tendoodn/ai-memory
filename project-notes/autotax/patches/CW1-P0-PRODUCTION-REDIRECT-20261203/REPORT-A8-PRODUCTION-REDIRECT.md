# REPORT A8 — production Auth bounce và màn hình trắng

Owner báo desktop quay lại trang đăng nhập và điện thoại treo trắng, kể cả sau khi gỡ Add-on. Tiếp tục trong phiên CW1 hiện có. Kiểm tra 15:03–15:14 ICT ngày 2026-12-03. Root, Lite, signin, bridge và auth controller public GET HTTP 200. Blob production đang phục vụ trùng `hddv/main` tại `7b57ce3f1fc5700f6f0ea3d94105dab78af2f8f6` trên các tệp Auth kiểm tra. Controller thực tế là `docs/signin/signin-auth-v1.js?v=20261203-auth-fresh-login`, không phải R28 đang lưu để kiểm tra integrity. Candidate systemwide `e2f47d46` và patch Add-on cũ chưa có mặt trong asset phục vụ.

## Auth production, chỉ đọc

Supabase project ACTIVE_HEALTHY. Aggregate 13:00–15:04 ICT ghi 35 password HTTP 200, 38/39 refresh lỗi (30 already_used, 7 not_found, 1 unexpected_failure) và 104 GET `session_not_found`. Trong 14:35–15:05 ICT có 10 password HTTP 200 và 43 GET 403 `session_not_found`, cửa sổ kế tiếp 15:05–15:14 có một password HTTP 200 và một GET HTTP 200. Các số liệu là request project-wide, không ghép vào tài khoản hoặc phiên cá nhân. PostgreSQL SELECT aggregate ghi nhận 27 session còn tồn tại được tạo trong hai giờ trước thời điểm đọc. Chưa xác nhận vì sao từng access token bị server từ chối hoặc tỷ lệ hiện tại đã ổn định. `production-auth-aggregate.json` chỉ có số liệu aggregate.

## Tái hiện và patch

Loopback Chromium chạy chính source live trước/sau, cùng UMD Supabase 2.76.1. Password và GET user do fixture cấp. Trên preimage, hai đường race tái hiện độc lập: phản hồi lỗi refresh cũ và phản hồi GET user cũ đều xóa session mới của tab kia; handoff mất phiên chuyển hướng về signin không nêu lý do; Lite đợi phục hồi trong khi vùng làm việc bị ẩn và không có link sign-in. Trước 3 PASS / 4 FAIL; sau 7 PASS / 0 FAIL.

Candidate:
- Stage password/username và OTP xác minh tài khoản trong SDK không lưu session. Kiểm tra từ server rồi chuyển vào SDK chính trong khóa, với điều kiện snapshot và dấu thao tác Auth còn hợp lệ. Probe phiên cũ dùng SDK cô lập, vì SDK mặc định có thể xóa phiên local khi GET user trả `session_not_found`.
- Refresh dùng SDK transport đã pin. Giữ khóa SDK và so token snapshot khi ghi/xóa, gồm trường hợp grant mới đến ngoài khóa. Không tiếp tục với token bị server từ chối.
- Handoff thất bại chuyển về form ở manual mode và hiện lý do thay vì tự đăng nhập lại. Lite và Root có lối đăng nhập thường hiển thị khi workspace còn gated. Startup chậm có deadline 8 giây; không thêm màn hình phục hồi và không mở dữ liệu được bảo vệ.
- Local build PASS 318 tệp; giữ nguyên R28 pinned assets và tên cache, dùng query version riêng cho local cohort. Các candidate Web/Add-on systemwide trước vẫn tách riêng.

Preimage `7b57ce3f1fc5700f6f0ea3d94105dab78af2f8f6`, tree `82d38368f82aabadee3c25cb71853b71a5fa73a5`.
Candidate `ba53873cd75a350c0191f571c54b4369d09b6387`, tree `459c9df1730bda0208154b2be06c4be724e7a27a`.
Patch SHA256 `607ce7c4f7c59955475110fb8857f47ba2eff0e0d0a34443bdad3b22eb696f70`.
Manifest output local SHA256 `726fbc7c5789277982188bc58cbbb6bd41d8222daecd7fdc82ffdefcb61734fd`.
Apply/reverse exact Git tree PASS. Không sửa DB, Auth settings, token reuse, Automation, hoặc production. Không HAR/Performance.

## Release gate

Cần A3 xác nhận candidate bằng QA độc lập và A8 xác minh đợt 403 sớm sau password 200 trên tài khoản test được phép; so thời điểm phát hành JWT/session với truy vấn session trong cùng lần đăng nhập bằng phương thức hỗ trợ an toàn. Kết quả loopback chứng minh sửa các lỗi client tái hiện được, còn phục hồi production chưa xác minh. TEST/NO-GO / A3 VETO.
