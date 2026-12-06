# SESSION RECOVERY — HD01 PDF gốc NCC

Dùng trees.tsv để phục hồi exact Web/Add-on. Gói Source có full source snapshot, incremental Git bundle dựa trên R3-V3 và patch forward/reverse. Kiểm SHA256 trước khi phục hồi và chạy `git bundle verify`. `patch-roundtrip.txt` chứng minh forward tạo đúng tree mới và reverse khôi phục đúng R3-V3. Rollback Web bằng bản build R3-V3 hoặc đảo patch từ đúng tree rồi build lại. Rollback Add-on bằng source/ZIP R3-V3 theo quy trình A8, với cùng manifest.key và version 1.3.1.0. Không dùng xóa cache dữ liệu người dùng để cập nhật.

Phép thử PDF gốc dùng các PDF tự tạo qua Chromium trên loopback. Sau build Web production-mode, chạy `NODE_PATH=<Playwright node_modules> node issuer-original.cjs <Pages build directory> <Add-on source root>`. Hồi quy PDF Thuế dùng runner `tax-archive-qr.cjs` từ evidence R3-V3. Hồi quy service worker dùng `legacy-css503.mjs fixed <Pages build directory>` và fixture cũ từ bàn giao Native Cache.

Tiếp tục với một NCC và bộ dữ liệu tham chiếu được phép. Giữ 0/49 adapter cho đến khi xác minh thành công đường tải chính thức và khớp byte trên exact candidate. Không tính PDF trống đồng hoặc PDF dựng vào PDF gốc. NH30 đã được Owner hoàn tất thủ công. Giữ A3 VETO và TEST/NO-GO.
