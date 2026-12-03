# REPORT A8 — CW1 / P0 Auth toàn hệ thống

2026-12-03 ICT. Thực thi Owner dispatch `39d2e1ba2d23151c6202e1acbbdb0003d927eb86`, checkpoint `0cdaf8b62915ba21b212896a039eac71acac7094`. Phiên CW1 hiện tại, sole writer. Exact Owner Add-on ZIP 1.707.628 byte, CRC PASS, SHA256 `6af4aaa534544612cfa1e250a61b91ccf9bfc9b7970b420fa555245c02189a51`. Web preimage `485f5380020d711b4a4b1b9ababd24e907cad73f`, tree `de9acfd4a319cf100dc1e7a53ef6811dba9d049b`. Giữ riêng hotfix cũ `57d1e0b823f9068306b32c57e37a25713b27ebfa`. Tích hợp có chọn lọc staged signin, authority/ACK và logout caller từ nguồn Web R15 `bbca8db9eb5f1c15fb25c88024da064d0fd41586` với phần recovery CW1. Artifact A8 AUTH ONLY được checkpoint xác nhận local-only. Candidate ở đây có tree đầy đủ và patch riêng.

## Ưu tiên Owner và thay đổi nguồn

1. **Đăng nhập.** Web dùng ticket và SDK tạm để xác minh password, username hoặc OTP trước khi ghi SDK persistent. Cặp Add-on/Web xác nhận epoch, owner, revision và action ID qua worker. Add-on đã từng xuất hiện không còn khóa lần login server mới khi trình duyệt xác minh đã vắng peer, và phiên standalone mới tách khỏi mirror cũ. Iframe tài khoản cùng origin dùng chung SDK/bridge từ trang cha. Mobile/Lite chạy standalone.
2. **Refresh, relay và màn hình.** Tập trung network refresh của phiên paired vào worker Add-on. Web SDK và native Add-on gọi cùng writer; worker gộp theo credential và epoch, kiểm tra trước/sau network và CAS khi ghi. Snapshot Web bị phát lại hoặc đóng dấu thời gian mới không tự tạo authority. Cùng giữ logout chủ động, owner/epoch và auth server. Gỡ khỏi nguồn overlay, timer, observer và nút reset session cũ; giữ workspace gate và OTP/password recovery nghiệp vụ. Asset Auth nhất quán query version cho local candidate để tránh trộn bridge/handler cũ; tên cache SW giữ nguyên.
3. **UI Add-on.** Căn cứ đúng ZIP Owner. Chỉ ba tệp Auth JS thay đổi; 129/132 tệp giữ nguyên từng byte, gồm manifest, CSS, HTML, logo và icon. Giữ R15 package HOLD. Phần đổi mật khẩu native dùng password proof trong phạm vi request đó, giữ canonical session và điều kiện owner.
4. **Regression trước packaging.** Web local staging build thành công, 318 tệp. Không tạo gói Add-on phát hành hay APK mới. Chứng cứ ZIP chỉ gồm patch, log, harness và manifest.

## Exact candidate

| Phạm vi | Commit local | Git tree |
| --- | --- | --- |
| Web | `e2f47d460ab40a6561b75fc9b1b4194951e1abed` | `befc7ab51d73714ed359eba6fb5d1e7e0bb19aaf` |
| Owner Add-on baseline nhập vào Git | `d8f398f508f6b6e1f7ae2543f1635e5bda282afb` | `0d3d06c156119c0e44bbbca97df39b928cf3ad93` |
| Add-on ứng viên | `a5818cbba1f62ca24bc02ff5328739679a293dcf` | `ebf9eaabb437ca82bc557aa07c7f8705490cee85` |

Patch Web SHA256 `87b35d454be810cea46dbe3053effddefc9996ab4db1fd6262595bb89afad6f1`. Patch Add-on SHA256 `ff3fce160ee92f6951a61b98a56f156195d67984f89859ee0894b12173341eda`. Cả hai kiểm tra apply và reverse exact tree PASS. Manifest đầu ra Web SHA256 `1de760e9742fbba0a7565dd5b27d55f2d7c3bb2780b462767dbb6f350ce72f38`.

## Trước / sau

| Kiểm tra | Trước | Sau |
| --- | --- | --- |
| Password Root, warm reload, Lite/SW cũ, OTP độc lập | NOT_RUN bộ mới | 3 PASS Chromium thật, Auth provider giả lập |
| Login lặp lại, refresh dùng chung, logout thật theo giao thức và stale replay, login độc lập sau khi peer vắng | Worker cũ/Web unversioned `upgrade_required`, 2 RED restamped của hotfix cũ theo A8 | 4 PASS Chromium thật + worker Auth source chạy với Chrome storage giả lập |
| Worker native đồng thời/epoch/denial/late response | NOT_RUN bộ mới | 8 PASS Node VM |
| Checkout retry/idempotency | 16 PASS bộ CW1 trước | 16 PASS Node VM |
| Raw Android/mobile/payment cũ | 10 PASS / 5 FAIL có sẵn | 9 PASS / 6 FAIL raw, gồm assertion yêu cầu màn hình reset bị Owner loại bỏ |
| Bộ trên sau cập nhật đúng yêu cầu bỏ màn hình | — | 10 PASS / 5 FAIL cũ, giữ đủ log raw |
| Add-on nội dung và syntax | Owner ZIP 132 paths | 129 tài nguyên byte-identical, auth khác đúng 3 tệp, 90/90 JS syntax |
| MV3 Add-on đã cài | NOT_RUN | BLOCKED: Chromium administrator policy chặn unpacked extension |
| APK trên thiết bị, production Supabase, dữ liệu thật | NOT_RUN | NOT_RUN |

Các kiểm thử browser dùng Chromium 156.0.8078.79, SDK UMD Supabase 2.76.1 thật, loopback và identity provider giả lập. Ca PWA chạy Chromium giả lập mobile với service worker thực của Web gốc và asset Auth cũ đã nằm trong cache. Ca “native” trong browser test là Chromium Web gọi vào chính worker Auth source trong VM, không phải MV3 đã cài.

## Release gate

Chưa có ứng viên đủ điều kiện rollout. Cặp Web/Add-on cần A3 QA độc lập trên Chrome được phép, gồm bản production đang dùng, repeat-login sau mở panel, cold/warm/restart, logout App/Web, quyền và APK thật. Hotfix Web-only cũ là tham chiếu hẹp, giữ HOLD cho 2 ca restamped đỏ đã ghi tại checkpoint; thay riêng Web chưa giải quyết quyền sở hữu refresh với Add-on cũ. Không thay production, cài đặt reuse-detection/reuse-interval, Automation, hay thu Performance/HAR. A5 hỗ trợ custody môi trường và bytes native. A3 VETO, A8 quyết định rollout. TEST/NO-GO.
