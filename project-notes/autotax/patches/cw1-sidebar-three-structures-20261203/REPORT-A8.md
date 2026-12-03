# REPORT A8 — Sidebar, Báo giá và Mua gói

Owner báo Chia sẻ MST và Danh mục tải quá một phút. Phạm vi là ba cấu trúc PC với ba biến thể responsive dùng cho điện thoại/PWA, trên Web và Lite. APK Lite dùng URL Web Lite. Add-on mở đường dẫn thiết lập Web tương ứng.

Nguồn trước `1be138b8ace16f0a167e1e8a2806e6091ad72ca4`, tree `a587ba1552e34b09d75381c24be04c2ece7d6d59`. Nguồn sửa `c9086cfaaa6587132eddc7033b9851c745c2be52`, tree `ec18e5a9082758edcd34a1bdee7d351698d8b206`. Patch thử lại từ đúng source trước, SHA256 `15aced6625fd5219f5b776e07aa239a416a6ceaac299eaabd307b1dcf848cd35`.

AI Memory lúc bắt đầu `792150cff7c0a815e901a758e1b45168ae9cbe14`. Luật Owner phát hành Web `656f21fb49c70e288d638e7725260ac0bd2dbd64`, blob AGENTS `84b72a5234e22d89fee392d1b42323cbbf671643`. Hướng dẫn dùng trong phiên gồm Cloud Environment Runtime, Web Performance và Supabase 0.1.2.

- Sidebar Web và Lite có markup giống từng byte. Dùng native details group thay một bộ lắng nghe toggle. Responsive dùng các breakpoint trong CSS chung.
- Các nút lọc Báo giá và lọc hóa đơn dùng cùng hàm dựng và CSS. Danh mục tĩnh hiển thị độc lập với bảng giá gói từ RPC. Bảng giá động vẫn tải khi chọn bộ lọc liên quan hoặc giỏ có gói đã lưu.
- Thẻ Mua gói thường, Tendoo và Cloud dùng cùng factory và lưới responsive. Gói thường hiển thị khi danh sách của nó sẵn sàng. Từng dịch vụ giữ trạng thái tải, xác minh báo giá và hành động mua hiện hành.
- Chia sẻ MST giữ kiểm tra quyền tài khoản. Chỉ gọi RPC dung lượng hẹp nếu snapshot toàn bộ trả chậm hoặc không có trường cần dùng. Dữ liệu hồ sơ MST chỉ lấy khi mở chỉnh quyền. Kết quả đến trễ của thao tác chỉnh quyền bị chặn nếu đã đổi ngữ cảnh.
- Ba nhóm menu, Bộ Báo giá độc lập, PDF, SQL, Functions, dữ liệu, DNS và thanh toán được xét theo diff. Chỉ cập nhật mã giao diện Web/Lite và resource Service Worker để nhận đúng bản.

Node chạy trước/sau cùng 93 ca. 88 PASS và cùng 5 FAIL có sẵn, tên ca nằm trong `node-before.log` và `node-after.log`. Gate cấu hình Cloudflare `node --test cloudflare/pages/build.test.mjs` thuộc nhóm PASS. Local build `AUTOTAX_CLOUD_XML_PRODUCTION=1 node cloudflare/pages/build.mjs --mode=production` tạo 320 tệp. Hash các tệp giao diện trong `production-assets.sha256`.

Chromium `156.0.8078.79` chạy mã thật và fixture loopback. Bốn môi trường gồm Web PC, Web điện thoại giả lập, Lite PC và Lite điện thoại giả lập. Ca Lite chờ worker thực sự kiểm soát trang. Bộ so sánh trước ghi 4 PASS (chuyển thẻ) và 16 FAIL (quyền trả chậm, danh sách nhóm chờ hồ sơ, Báo giá gọi thừa, Mua gói chờ Tendoo). Sau 20 PASS / 0 FAIL với đúng bản build. Sau khi bấm, các ca Danh mục hiện nội dung trong 115–848 ms, Chia sẻ MST trong 344–2.557 ms và Mua gói trong 732–2.587 ms trên fixture. Các số đo lấy từ một lượt cho mỗi tổ hợp, có chạy Chrome song song với bộ hồi quy. Đây là số đo tương tác trong môi trường QA.
 
Hồi quy đăng nhập và phân quyền đạt 11/12 trong lượt chạy song song. Ca Web chờ nút Chia sẻ MST timeout ở 2.700 ms. Chạy riêng trên cùng SHA và build đạt 1/1. Giữ log của cả hai lượt. Dữ liệu thật, tài khoản production và PWA trên máy vật lý NOT_RUN. Phép đo RAM/CPU toàn hệ thống nằm ngoài phạm vi của sửa lỗi này.

Cloudflare Pages tiếp nhận deployment `7566d61c-7a4f-4de2-af12-f6d0509af147`. Rollback production anchor `81b48caf-af6f-4f70-ba36-00e19ba223e8`. Main fast-forward tới `c9086cfa`. Pipeline GitHub Actions không được gọi.

Cloudflare canonical khớp deployment `7566d61c-7a4f-4de2-af12-f6d0509af147` và source `c9086cfa`, deploy success lúc 19:45:03 ICT ngày 03/12/2026. Trên tên miền chính, 15 URL trả HTTP 200. 11 URL tài nguyên JS/CSS/worker trùng byte và 4 URL HTML có đúng tham chiếu phát hành. Nút Đăng nhập hiển thị và khả dụng trên Chromium PC và Pixel 7 giả lập 2/2 khi chưa đăng nhập.

Tiếp nhận QA độc lập tại A3 có thể dùng fixture trong `sidebar-probe.py` theo đúng tree build production và kịch bản chậm, sau đó ghi nhận riêng kết quả trên tài khoản kiểm thử và thiết bị vật lý. A8 đối chiếu canonical ID và rollback anchor nếu nhận báo lỗi mới.
