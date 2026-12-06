# REPORT A8 / A3 / CC1 — HD01 PDF gốc NCC

Bàn giao đầu vào CW1 R3-V3 `22a666701265eda7f3e6715072eba46d8d77fda6`. CC1 `f8892de2e82f34f4859355f79a598467d9b31a9f` đã kiểm tra thực tế 9/9 tệp qua PDF Thuế fallback và 0 PDF gốc NCC. Owner xác nhận NH30 đã hoàn thành khi Owner tự bấm trên Tendoo. Luồng này không thay đổi trong delta.

| Hạng mục | Trước | Sau |
| --- | --- | --- |
| Adapter NCC thực tế | BLOCKED, 0/49 | BLOCKED, 0/49. Thiếu một mẫu và đường tải chính thức có quyền sử dụng kèm tệp tham chiếu. |
| Xác minh định danh, nguồn, byte và đóng ZIP Web/Add-on | Chưa có bằng chứng cho đầu nhận PDF gốc | PASS 19/19, Chromium 156 dùng fixture giả lập, 0 request ngoài loopback. |
| PDF Thuế, QR và ZIP hồi quy có liên quan | Giữ bằng chứng R3-V3 | PASS Web 23/23, Add-on 19/19, Chromium dùng fixture. |
| Root/Lite partial install, CSS503, offline, update và rollback | Có bằng chứng R3-V3 | PASS 6/6 Chromium. |
| Windows MV3, Android/iPhone và PWA cài đặt | Gate của delta mới | NOT_RUN. |
| Build local | Có bản R3-V3 | PASS Web production-mode với Cloud XML mặc định và checkout OFF. Packager Add-on chính thức 138 payload, giữ MV3, 1.3.1.0, Extension ID và manifest.key. |

Cùng một chính sách PDF trên Web và Add-on. PDF gốc bất biến khi đóng ZIP và chỉ được chọn khi khóa yêu cầu, định danh đọc từ PDF, phạm vi xuất và nguồn trả về cùng khớp. Hai hóa đơn cùng số và khác MST người bán giữ hai mục riêng. Chỉ chế độ PDF gốc dùng thứ tự NCC → PDF Thuế → PDF dựng. Khi thiếu bằng chứng, hệ thống loại kết quả đó rồi tiếp tục fallback. Xác minh bằng parser cục bộ đã có, giới hạn 12 MiB và 100 trang. Các bố cục chưa nhận diện hoặc chỉ có ảnh chưa đủ điều kiện đếm là PDF gốc.

A8 chọn một NCC và hóa đơn đã được phép. CC1 xác minh đường tải chính thức, đối chiếu định danh và giữ byte tải trực tiếp để tính SHA256 trong kênh bàn giao riêng. A3 kiểm chứng độc lập byte/ZIP, các ca âm và native trên exact tree. MISA có tài liệu tích hợp chính thức để đối chiếu khi đã có quyền sử dụng. [Tài liệu MISA](https://developer.misa.vn/products-openapi/MEINVOICE?item=019f92e2-dbf0-75de-8484-8cba3ece8ee7)

Bản TEST/NO-GO, chờ A3 và A8. Không có adapter bật mới, deploy, staging, giao dịch hay truy cập hóa đơn khách hàng trong đợt này. Đầu vào PDF gốc, browser native và benchmark scanner được giữ ở trạng thái chờ xác minh thực tế. Delta chỉ gồm PDF provenance, ZIP và revision cache liên quan. Renderer, mẫu, watermark và chữ ký giữ nguyên.
