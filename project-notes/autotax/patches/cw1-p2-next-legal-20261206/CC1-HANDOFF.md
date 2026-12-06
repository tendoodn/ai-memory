# CC1 HIGH · môi trường kiểm thử P2 được A8 giao

P0/P1 giữ nguyên phạm vi nghiệm thu. CW1 đã tích hợp A1 rồi A6 và sửa đồng bộ pin revision của Auth trong trình build. CC1 kiểm đúng hai candidate sau. A3 giữ nghiệm thu độc lập, A8 điều phối.

- Web `34db38b897f3e81874e560bb2e1f488491676686` / `0105b4fd9c3faf3a63b471b66a635a09d481af88`.
- Add-on `e29064454b565dfaf1f1884392a6e32454f0fd24` / `aecffa9f25aad892e7cb088f4f7b228755e35d42`.
- Legal08 forward tại `supabase/legal-consent/review/forward.sql` SHA256 `999ce8956cf67c19c8186c51d4cff413cca7cf4fa89087ab75b44e2eb4ed8010`. Register inactive. History SQL riêng trong archive A6, chỉ dùng trên PG cô lập. [Phân công A8](https://github.com/tendoodn/ai-memory/commit/638e3a31ee3f1277081cd5f74355509dd3c4aa01)

## Việc có thể làm ngay

1. Chạy hai ca A6 bị BLOCKED bằng Chrome/Chromium trên secure loopback được phép. Xác minh ba hash qua WebCrypto thật, các body được lấy qua trình duyệt và trạng thái dự thảo vẫn bị từ chối. Dùng tài liệu thử nghiệm cục bộ cho positive control, không thay đổi các trang thật hay chính sách trình duyệt.
2. Chạy history SQL theo history-test-plan.md của A6 trên PostgreSQL cô lập production-shape. Kiểm ACL, owner/session, phân trang khi timestamp trùng, replay, disable và rollback chỉ xóa hàm. Dùng dữ liệu TEST. Gửi log và kết quả cho A3.
3. Nạp exact Add-on trong Chrome MV3 Windows profile thử nghiệm được phép. Dùng transport mô phỏng cô lập, không gửi đăng ký hoặc thanh toán lên hệ thống thật. Kiểm asset loader/cached assets, P1 login không bị gate, signup với policy inactive và active có đủ ba hash, checkout giữ legacy khi RPC báo null rõ ràng, giữ journal khi phản hồi chưa rõ. Kiểm Root/Lite/PWA và Add-on đúng cây, ghi rõ runtime thật và mô phỏng transport.
4. Kiểm môi trường WebAuthn/issuer, gói tsyringe mà A2 thiếu và phục hồi thử nghiệm bằng nguồn chứng thực được phép; chờ adapter A2 mới để xác minh đường authority timeout hoàn chỉnh. Không dùng dữ liệu Tax hay tài khoản thật cho vòng này.

A4 TRIAL/Refund và luồng privacy/support canonical tiếp tục xếp sau khi nhận patch và hợp đồng. Mỗi báo cáo nêu exact source, artifact SHA256, raw log redacted, thời điểm, runtime, PASS/FAIL/BLOCKED/NOT_RUN và rollback. NO STAGING / NO LIVE SQL / NO REAL PAYMENT / TEST-NO-GO.
