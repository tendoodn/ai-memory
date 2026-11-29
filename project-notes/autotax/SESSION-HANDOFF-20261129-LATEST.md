# AUTOTAX — BÀN GIAO TỔNG HỢP 29/11/2026 — LATEST CHECKPOINT

## Nguồn chính xác, xác minh lại cuối phiên
| Thành phần | SHA | Trạng thái |
|---|---|---|
| Web hddv/main | 271bc769427cc624b9463da6420ba9197845ff14 | Đang production |
| Cloudflare Pages tracuuhoadon | 271bc769427cc624b9463da6420ba9197845ff14 | canonical deployment 720ac620-577c-4608-96fc-5687415d0c66; success 2026-11-29 14:21:36 ICT; 79/79 tests |
| Add-on tax/main | 517bb0df5ccbec333bdb17c1c892dc2c6da50b4d | Bản cũ, không dùng làm nền phát triển |
| Add-on ứng viên mới nhất | 1fda168368cf909681d7e08040eed3d31e58074a | fix/unified-addon-excel46-20261129; TEST/NO-GO; chưa merge/release |
| Add-on ứng viên trước hợp nhất | ae701b99195e210e3c9d822e189128117685c7e7 | fix/excel-tendoo-62-45-20261129; lịch sử tham chiếu |

GitHub main và Cloudflare canonical được đọc lại cuối phiên; không deploy thêm trong lượt bàn giao này.

## Web đã triển khai trong phiên
- Excel mua vào/bán ra chung schema mặc định 46, đầy đủ 62, tên/thứ tự/độ rộng theo mẫu owner, tùy chỉnh theo tài khoản. Đầu bảng xanh navy chữ trắng, freeze row 1, màu trạng thái hóa đơn cũ; giá trị XML gốc, không tự tính lại thay XML; phần tổng từ Tổng chiết khấu thương mại chỉ ghi dòng đầu mỗi hóa đơn.
- Popup chọn cột Excel và quản lý MST thu gọn. Ba nút quản lý MST đồng cỡ chữ Web. Cloud expiry trong popup kiểm tra dung lượng, không liệt kê dung lượng từng MST trong popup; bỏ nút Lưu trữ đám mây dưới bảng kết quả, dọn handler/CSS tương ứng. Row MST vẫn có thể hiển thị dung lượng riêng (không nhầm với popup).
- Hover Trang trước/Trang tiếp/Xóa lịch sử cùng theme; bỏ hover thanh xuất phiếu nhập kho MISA/Tendoo. Giữ nguyên chữ Lọc ngày hiển thị dưới dạng span tĩnh; nút Tất cả ngày vẫn hover. Không đảo lại hai yêu cầu này.
- Web/Lite/PWA dùng chung bản tài nguyên. Khôi phục phiên SDK, tránh coi lỗi mạng là đăng xuất; bỏ tự reload đang sử dụng do cập nhật SW; bỏ màn hình cảnh báo Chưa kết nối được AutoTax; giới hạn chờ mở kho MST 4s. Không lưu mật khẩu AutoTax thô, không bypass auth; phiên thực sự bị thu hồi/hết hiệu lực vẫn cần xác thực. Chưa có nghiệm thu điện thoại thực.
- Sự cố 007a2af71ec2167eefdc35bd980402f9ae0cf439 Excel build fail dù 79 test PASS do pin SHA R28 signin-auth-v1.js cũ. 9168d770fd928b1a2e01ce51f0a9dac217537851 sửa pin đúng blob cfa8a3fee7defeccdec8d06e5e6d4fd37df6c591, nhưng lúc đầu thiếu nhánh Excel. 271bc769 hợp nhất cả 11 file Excel và bản sửa auth, không xung đột; production success. Không dùng lại 007a2af hoặc 9168d770 làm bản phát hành cuối, không bỏ kiểm tra hash R28.

## Add-on: chỉ một bản 2 trong 1
- Build target duy nhất official/; official-no-cloud/ giữ tham chiếu/rollback, không phát hành bản riêng. Cả hai có manifest version 1.3.0.28/version_name 1.3.0.4.18 trước khi bump release; không tự đổi signing identity. ID mkiaplokedmdchiblhfgjgopbfnibhij, giữ manifest.key.
- Quyền Cloud server qua autotax_cloud_status_v1, per account/MST cache. Có gói: local cache hợp lệ -> Cloud XML -> Thuế khi thiếu; không gói: local -> Thuế, không gọi kho XML Cloud. Unknown/shared không mở quyền Cloud; xác minh backend/worker quyền thực tế. Không dùng Supabase làm kho XML.
- Excel 46/62 và projection theo Web, cả hai sheet; giữ xmlFields khi bổ sung detail. Đọc file UNIFIED-ADDON-EXCEL46-TENDOO-20261129.md cho chi tiết.
- Tendoo 4 tab Chưa nhập/Đã nhập/Đơn hủy/Bỏ qua; nhập lại rõ ràng, batch loại bỏ skip; nút Mở ticket/Hủy đơn/Bỏ qua; bỏ /showlove, dùng icon. Thiếu SKU KHÔNG chặn thao tác thủ công tạo NH; tự động chỉ đủ liên kết; thiếu SKU lưu nháp, lệch tiền lưu nháp unpaid, không tự nhập. Không dựng SKU/thuế giả; không VAT gate. Giữ xác minh account/store/ticket/PO, journal, một POST, đối soát server, không retry mù. Tendoo có thể tự từ chối POST thiếu SKU; chưa có receipt thật.
- Sáu file sửa trong commit 1fda1683: official/web/report.js, official/native-runner.js, official/index.html, official/web/cloud-xml-addon-v1.js, official/tendoo-direct-api.js, official/background.js; thêm official/UNIFIED-ADDON-CANDIDATE.md. Các thay đổi trước đó nằm trong chuỗi commit ứng viên ae701b99, không bỏ mất.
- Kiểm thử connector: 5 JS parse, 4 projection case x 2 sheet khớp Web, quyền Cloud active/cache/unpaid/shared; 6 mô phỏng aiCreateNH (manual partial 1 POST draft giả lập, automatic partial 0 POST, manual linked 1 POST, skip 0, journal 0, timeout 1 POST giữ UNCONFIRMED; lặp không tạo thêm POST). Không phải local build hay real browser/server acceptance.

## Blocker môi trường
Terminal từng báo Could not resolve host: github.com. Node v22.16.0 được ghi nhận trước đó. GitHub connector đọc private repo, file text/base64, ghi commit được; cây official/ tại 1fda1683 gồm 132 blob ~3.44MB. Connector GET zipball bị từ chối endpoint; fetch không trả binary archive. Drive tìm theo tên chưa thấy ZIP phù hợp, không kết luận Drive hoàn toàn không có. Không biết vì sao hạ tầng phiên trước khác; không đổ lỗi quyền owner hay gói Plus. Không yêu cầu owner đổi DNS, public repo, cấp lại quyền hoặc tải ZIP khi còn cách lấy nguồn hợp lệ. Tìm authorized checkout/export hoặc phục hồi file qua connector, kiểm SHA từng blob và build trong local sandbox. Không tạo CRX giả, không đưa source private sang dịch vụ công khai. Không có ZIP/CRX mới, không upload release Drive. NO GITHUB ACTIONS / LOCAL BUILD ONLY vĩnh viễn, theo AGENTS.md.

## Checklist tiếp tục theo thứ tự
1. Lấy đủ source pin SHA; giữ local isolated build, đọc AGENTS.md, XML-RECOVERY-RUNBOOK-20261129.md, VAT-PDF-SUMMARY-11-ROWS-20261129.md và QA15 policy.
2. Chạy regression local cho Add-on hợp nhất; kiểm thử quyền Cloud active/unpaid/expired/account-switch, local cache, Cloud fallback, upload original XML đúng scope.
3. Tendoo: thử thủ công thiếu SKU (cả 0 và một phần), xác nhận POST thật và đọc lại phiếu draft khi lệch tiền/thiếu SKU. Kiểm tra skip/retry/batch, cancel/resume, double-click, timeout, chống trùng. Không tự tạo phiếu thật không có quyền/fixture.
4. Xuất XLSX thực tế 46/62 mua và bán, đối chiếu mẫu cuối owner về header, thứ tự, width, format, giá trị, freeze, màu, tổng ghi một lần. Mẫu cuối 46 chưa được xác định trong file hiện có.
5. Nghiệm thu Android Web/PWA đóng/mở app, background/resume, mất mạng/reconnect, refresh token, đổi tài khoản, logout; kiểm tra không trắng trang, không văng sai. Không tự đánh dấu PASS nếu chưa có thiết bị.
6. Audit HTML/CSS/JS thừa theo dependency graph, đo cold/warm boot và thao tác thực tế. Không xóa thư viện dùng lazy/dynamic. Giữ Web production hiện tại nếu chưa có sửa đổi được nghiệm thu.
7. Chỉ một ZIP unpacked + CRX3 ký bằng khóa gốc khi có môi trường ký được phép; kiểm ZIP manifest root, ID, version, SHA-256; không đụng GitHub Actions. Nghiệm thu trước merge/release, cập nhật Drive theo quy tắc retention đã chốt.
8. PDF gốc issuer thay PDF dựng trong chính PDF.zip khi có, không lấy cả hai, không fallback PDF CQT, không gửi PDF Supabase; giữ mẫu dựng trừ ngoại lệ GTGT 11 dòng đã được owner cho phép. Nút PDF Gốc mở popup trực tiếp không mở viewer. Chỉ báo hoàn thành PDF gốc khi có PDF.zip từ máy người dùng.
9. Ghi receipt và prompt bàn giao tiếp theo vào ai-memory sau mỗi phiên. Không tuyên bố đã xong từ mock/build đơn lẻ.

## PROMPT DÁN CHO AGENT TIẾP THEO
Tiếp tục AutoTax từ Web production 271bc769427cc624b9463da6420ba9197845ff14 và Add-on candidate 1fda168368cf909681d7e08040eed3d31e58074a (branch fix/unified-addon-excel46-20261129). Đọc AGENTS.md, bản bàn giao này và UNIFIED-ADDON-EXCEL46-TENDOO-20261129.md. Không quay về tax/main cũ. Chỉ một Add-on 2 trong 1, quyền Cloud từ server; local cache -> Cloud nếu có quyền -> Thuế khi thiếu. Đồng nhất Excel 46/62 Web/Add-on mua/bán. Không chặn bấm tạo phiếu NH ở ticket khi thiếu SKU; phiếu thiếu SKU/lệch tiền lưu nháp, không tự nhập, không VAT gate, giữ chống trùng và readback. Hoàn tất checklist 1–9 bằng local build, kiểm thử và receipt thực; không GitHub Actions, không public repo, không sửa PDF ngoài ngoại lệ đã chốt, không deploy/merge/phát hành khi chưa đủ nghiệm thu và quyền. Khắc phục checkout bằng nguồn được cấp quyền, không đẩy việc sang owner nếu còn cách. Kết thúc cập nhật ai-memory với SHA, file đổi, kết quả thật, blockers, trạng thái release và prompt tiếp theo.


## Superseding checkpoint — local recovery
Continue from Add-on 0b228e1c211d965ef7f11f27070212c0e68f642b, not the older SHA in this historical handoff. Read [SESSION-HANDOFF-20261129-LOCAL-RECOVERY.md](SESSION-HANDOFF-20261129-LOCAL-RECOVERY.md) for exact tests, fixes and new prompt. All other standing policies remain.
