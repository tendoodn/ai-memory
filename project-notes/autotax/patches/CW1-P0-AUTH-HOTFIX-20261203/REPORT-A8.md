# REPORT A8 — CW1 / hotfix P0 Auth relay và refresh

2026-12-03 ICT. Đọc AI Memory main `c95cd6f2bfa163ffab444a0abb100cc5bd253aec` và A8 Claude intake `886068fdb5a04325a743b7681f94ee1aae713ec9`. Nhận đủ ZIP Claude 11.799 byte SHA256 `cb5697e93c5dd87b2c70fc87e8b7f093719f752b860c1afa5261c06ac8d52ccc`, CRC 3/3 và manifest nội bộ 3/3. Chỉ dùng original patch để chạy đối chứng. Đã đọc và áp dụng kỹ thuật phù hợp từ Supabase Auth cùng các skill AutoTax Network Engine, Regression Guard và Clean Code tại AI Memory main trên. Đọc changelog và hướng dẫn Supabase về session/reuse detection. SDK UMD dùng trong kiểm thử là đúng asset được pin 2.76.1, SHA256 `947e9ef844df4cf7127af3562e9b55e70441391e184279649f21ab39a5e865de`.

## Source và hai lỗi đã tái hiện

Web main và preimage `485f5380020d711b4a4b1b9ababd24e907cad73f`, tree `de9acfd4a319cf100dc1e7a53ef6811dba9d049b`. Đọc tĩnh asset công khai xác nhận đúng bytes của bridge cho URL version Root/Lite/PWA và iframe, cùng hai caller customer/Tendoo checkout. Blob và SHA256 đầy đủ trong `provenance.log` và `exact-tree.log`. Không dùng thông tin từ tài khoản đã đăng nhập.

1. Relay logout cũ vào nhánh authoritative trước kiểm tra cũ/mới. Nó xoá phiên Web mới, kể cả khi một snapshot phát lại có timestamp đồng bộ mới. Negative controls trên baseline thực sự FAIL.
2. Patch Claude suy ra có thể bỏ refresh từ tuổi token hoặc hạn cục bộ. Hai phản ví dụ A8 đều tái hiện: token mới phát hành hoặc còn sống dài nhưng vẫn chính là access token bị từ chối. Bản vá Claude giữ HOLD.

## Hotfix candidate

Local commit `57d1e0b823f9068306b32c57e37a25713b27ebfa`, tree `309919ad775bd1eed3ed76252b6b1e28e3d3da05`. Ba path thay đổi: `docs/auth-extension-bridge.js`, `docs/customer.js`, `docs/tendoo365-checkout-v126.js`. Patch SHA256 `0304e501880cdd531080b4859b2bfe5b069dbd8a8e0ed1cb2188684b54dfa7a0`. Apply và reverse trên index tạm khớp toàn bộ tree. R15 và repo Add-on giữ riêng.

- Relay dùng mốc login chủ động tách khỏi đồng bộ thụ động và lấy `logoutAt` gốc khi producer có gửi. Mốc bền vững phân biệt sự kiện sở hữu phiên, khóa SDK ngăn tác vụ đã xếp hàng đụng phiên mới và kiểm tra cuối bảo vệ phiên đăng nhập khi phản hồi logout đến muộn. Logout chủ động hiện hành vẫn huỷ phiên đích. Snapshot thụ động và logout lặp bị bỏ qua.
- Một helper recovery trung tâm dùng owner, JWT `session_id` làm danh tính phiên cục bộ và epoch hành động. Quyết định cấp quyền vẫn do server. Kiểm tra scope trước và sau khi lấy khóa native SDK, đọc lại credential thực tế, tái sử dụng access token đã thay thế của đúng phiên. Khi token lỗi vẫn là token hiện tại, gọi transport refresh một lần từ tầng ứng dụng; phân loại lỗi và ghi/xoá phiên sau khi scope và credential còn khớp. Giữ cách backoff của SDK. Một phản hồi đến muộn không được ghi đè hay xoá owner khác. Dùng các hook thực thi nội bộ được kiểm tra trên UMD 2.76.1 đã pin; cần nghiệm thu lại nếu đổi SDK.
- Bảo toàn getUser kiểm tra từ server, RPC quyền và checkout payload. Thanh toán chỉ thử lại có giới hạn sau 401 đủ điều kiện và xác nhận scope vẫn là phiên ban đầu. 403, 503, huỷ checkout, mất phiên và đổi scope dừng trước lần POST tiếp theo.

## Kết quả

| Phép kiểm | Trước | Sau | Phân loại |
| --- | --- | --- | --- |
| Cùng bộ đối chứng relay | 2 PASS, 2 FAIL | 4 PASS, 0 FAIL | Chromium thật + SDK thật + server loopback giả lập |
| Recovery, overlap SDK, owner/epoch, late reply và denied session | NOT_RUN trên Web gốc | 15 PASS, 0 FAIL | Chromium thật, luồng refresh giả lập |
| Caller thanh toán Customer và Tendoo | NOT_RUN | 16 PASS, 0 FAIL | Node VM trên hàm production, fake fetch |
| Original Claude | 1 PASS, 2 FAIL tái hiện | HOLD | Node VM, helper trích nguyên văn |
| Syntax và forward/reverse exact tree | — | PASS 3/3 và PASS | Kiểm tra cục bộ |

Tổng Chromium candidate 19 PASS, 0 FAIL. Bài đồng thời gọi recovery tại ba context cùng origin đại diện Root, iframe và PWA chỉ gửi một refresh HTTP tới loopback. Bài chồng lấn với `auth.refreshSession()` thực của SDK cũng chỉ gửi một lần. PWA fixture là trang cùng origin, chưa chạy lifecycle của SW/PWA cài đặt. Kiểm thử khoản thanh toán dùng endpoint giả lập. Supabase thật, Add-on đã cài cùng Web, quyền trên dữ liệu thật và thanh toán thật đều NOT_RUN.

## Lỗi tồn tại và bàn giao

Add-on main `517bb0df5ccbec333bdb17c1c892dc2c6da50b4d`, tree `2d66f1d865ada83313aa24d5890cd58ddcce2136`, manifest 1.3.0.28. Đọc source tĩnh xác nhận `official/license.js` tự gọi endpoint refresh và `official/background.js` dùng writer riêng; Web Lock cùng origin của SDK không điều phối đường Add-on. Chưa xác minh bytes bản Add-on người dùng đang chạy hoặc quy nguồn production `refresh_token_already_used` cho từng bề mặt. Relay legacy hiện dựa vào thứ tự giữa timestamp hành động; chưa có owner/epoch trong payload logout để xử lý mọi trường hợp đồng hồ không đồng bộ. Cần A3 chạy QA độc lập trên exact tree và cặp Add-on/Web, gồm điều kiện hot reload và PWA/SW asset mixed-version. A5 hỗ trợ xác minh Add-on đang phát hành và kế hoạch phân phối asset khi A8/Owner duyệt. Giữ vùng cấm Performance/HAR và reuse-detection/reuse-interval production.

Handoff cho A3 và A8 qua AI Memory. TEST-NO-GO / A3 VETO.
