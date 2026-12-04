# REPORT A8 · CW1 P1–P2 · 05/12/2026

**Candidate tích hợp sẵn cho A3 QA độc lập. TEST-NO-GO.** Chưa đạt `SOURCE_COMPLETE` cho tự động phục hồi bằng nhà cung cấp thật. A8 là Leader. A3 giữ VETO. Không có thay đổi production, dịch vụ trả phí, cấu hình Automation hoặc GitHub Actions.

## Nguồn và phạm vi

| Phạm vi | Commit | Tree |
| --- | --- | --- |
| Web/Lite/PWA và Worker | `898917a86a603d1210e5bea322fd5b2894a4e82f` | `833da57328797dbc529cb2cda1840232853868bd` |
| Add-on | `66e9c21c60a1f7f4123fcc7466bb94264937a607` | `a6e4d2e782d2febb8693c9ffd32de23142ec0a7e` |
| Packager check-only | `f6c58e4951ca32b0108e9a80bcc878e3f0b8398a` | `35e823148d9614bc4d75e4a84ad83979673165c7` |

- Web và Add-on nối đúng hai commit nền do Owner pin. Bundle phụ thuộc đúng parent, từng patch apply và reverse ra đúng tree. `TREES.tsv`, `PATCH-INVENTORY.txt` và `SHA256SUMS` là danh mục bàn giao.
- Đã đọc quy tắc dự án, Skill Pack liên quan và bản A8/A2 hiện hành. A4 Excel `ef1207fa`, A4 MST `efc52e60`, A4 cache `948331f1`, A7 cumulative `f079e4db`, companion `1059b871`, A3 `50ffb1a8`, Owner PDF `0164fe45`, CW1 Vault `5a7e906e`, A8 catalog `3fbe99d5`, A2 adapter `bebf72fa`, Owner Worker `2c08def1` và A8 dispatch `b09d0de6`.
- A4 được áp theo thứ tự Excel, bulk/default grant, Trial và cache/help. Với `license.js`, kiểm lại A4 nguyên gốc `2a632c6266…` → `b017c0f5e7…`, rồi ghép một hunk Trial lên bản có Vault `9caf373…` → `9e57606d…`. Giữ v129, owner/session ACK, quota, shared MST và thao tác thu hồi. Trial mặc định MST cho tài khoản chưa có lựa chọn, trả lại chế độ có hiệu lực khi người dùng đã chọn trước đó. Staging và production dùng preimage riêng, kèm rollback nguyên định nghĩa.
- A7 được áp một lần trên các preimage đã khóa, rồi ghép companion. PDF theo thứ tự AutoTax dựng → dựng từ dữ liệu Thuế → PDF Thuế, gồm HTML Thuế chuyển cục bộ có ghi rõ nguồn. Đã chặn liên kết nhà phát hành trong hộp PDF nguồn, dùng cùng resolver để xác minh PDF Thuế cho nút xem, giới hạn ZIP chỉ Thuế vào đúng nhóm và giữ tài nguyên HTML đã qua bộ lọc. Hash bộ dựng chính thức trên cả hai cây `58e955fa984374a8c5ac905594f1bca32c8f7b1c401e7a59171101e3511e1f75`. Các byte parser/worker PDF.js khớp npm, QR chỉ đổi CommonJS sang ESM và giữ giấy phép.
- Revision mới `20261204-p1p2-final1` phủ tài nguyên đổi trên Root, Lite, PWA và entry Add-on. Danh sách tài nguyên Mini giới hạn đúng origin Thuế, giữ manifest.key, Extension ID và CSP. Check packager từ chối byte bộ dựng/worker bị sửa hoặc WAR bị mở rộng.
- Auth P0, relay, engine Vault V2, chỗ lưu khóa Add-on, Logo V13 và theme Add-on qua so sánh nội dung đúng baseline. BC đã hợp nhất được giữ; không áp A7 cũ, prototype bị loại hoặc P3–P5.

## Cloudflare Key Service

Worker duy nhất dùng cùng broker, verifier và contract `wrap/unwrap` tại `/api/autotax-vault-broker-v1`. AES-256-GCM với IV 96 bit và AAD ràng buộc định dạng, môi trường, KEK version, owner và Vault epoch. Giữ nonce dùng một lần, AAL2 sống, proof độc lập và khóa RSA của thiết bị. Đọc được nhiều phiên bản, chỉ nâng phiên bản khi phục hồi hợp lệ và ghi có điều kiện theo envelope trước đó. Rollback active version vẫn đọc được envelope mới khi giữ đủ read key. Không có API giải mã chung. Google adapter lưu lại làm tham chiếu; entry Deno cũ đã được bỏ khỏi nguồn candidate.

Worker chỉ dùng JWT PostgREST role `autotax_vault_broker`, không dùng `service_role` hoặc khóa ký JWT của dự án. Role có EXECUTE đúng RPC, không đăng nhập DB, không có quyền trực tiếp lên bảng envelope/challenge. Báo cáo catalog trước đó cho thấy cả hai target chưa có broker và production chưa có V2 prerequisite. Kiểm quyền và ký JWT thật trên target thuộc gate tiếp theo. Adapter A2 được dùng nguyên byte trong kiểm thử cô lập. Cần issuer thật, trusted enrollment và AAL2 hợp lệ để gắn adapter vào luồng chạy thực.

## Trước và sau

| Phạm vi | Trước | Sau |
| --- | --- | --- |
| Web build gate | PASS 79/79 | PASS 79/79. Local Pages 338 tệp |
| Web suite mở rộng | 144 PASS / 15 FAIL | 144 PASS / 15 FAIL, trùng đúng 15 ca gốc. Lượt trung gian 137/159 giữ assertion PDF cũ. Đã cập nhật bảy assertion theo policy Owner và xác minh 7/7. Giữ log thô ba lượt |
| Excel quick + Bulk MST/ACK | Chưa tích hợp trên cặp nền | Chromium fixture 39/39 Excel và 35/35 bulk. Mock 8/8 Web quick, 7/7 Add-on grant, 4/4 Trial callback |
| Trial SQL | Kiểm tra biến đổi tĩnh A4 | PASS PostgreSQL 17 cô lập cho từng fingerprint. Kiểm default, lựa chọn cũ, quota, 7 ngày, audit, cross-target/double apply và rollback |
| PDF nguồn/Mini | Evidence A7 theo module | Mock resolver Web 21/21, Mini 25/25, định danh 21/21. Chromium với hóa đơn mô phỏng 13 ca Web, 10 ca module Add-on adapted. Đọc PDF chữ, dựng tạo PDF, raster nội bộ, PDF+XML và các ZIP, dữ liệu HTML, trùng số khác người bán, chặn đổi owner và không mở tab/print |
| Vault local và cache | P0 nghiệm thu, Vault KMS trên fixture | Chromium 4/4 gồm Root/Lite đăng nhập bằng mật khẩu và phục hồi local, relay đơn độc khóa đúng, Add-on lưu mã hóa adapted. Cache 2/2 Root/Lite gồm tab cũ, offline tài nguyên và rollback |
| Worker/rotation | Chưa có Worker | workerd 2/2 nhóm assertion. Node + PostgreSQL 13/13 với Auth/issuer mô phỏng, A2 adapter đúng byte, WebCrypto thật, rotation/CAS/rollback và replay. Adapter A2 độc lập 32/32 synthetic |
| Manifest/packager | Check lỗi yêu cầu file BC nghỉ dùng | PASS 133 tệp. 95 tệp JS/MJS parse. 3 negative controls PASS |
| Chrome MV3 cài thật, Add-on login trước và Web trước với issuer thật, PWA trên thiết bị thật | BLOCKED/NOT_RUN | MV3 BLOCKED theo chính sách Chromium. Các luồng issuer thật, Owner PDF.zip và kiểm thử thiết bị vật lý NOT_RUN |
| Worker Free thật và scoped identity thật | NOT_RUN | BLOCKED phần xác minh live. Chưa có issuer độc lập, credential scope được provision hoặc số liệu edge CPU |

Giới hạn tham chiếu Workers Free là 100.000 request/tài khoản/ngày, 10 ms CPU/request, 50 subrequest/request. Cô lập quan sát tối đa 5 lượt gọi Supabase cho một request có rotation. Fixture workerd chạy 12 cặp ở mỗi kích thước 1/100/180 dòng, tổng thời gian lần lượt 36/50/58 ms gồm crypto phía client. CPU toàn tiến trình 0,283 giây user và 0,115 giây system; đây không phải CPU do edge đo theo request. Hành vi lỗi upstream 429 được mô phỏng và fail closed. Gate cần kiểm đúng gói Free, 1027 và CPU trên tài khoản được phép.

## Trách nhiệm bàn giao

- **A2 và A8** xác nhận nguồn issuer và chính sách trusted enrollment, AAL2, xác minh WebAuthn đủ mạnh, hai thứ tự đăng nhập và cách phát hành scoped JWT. Phối hợp qua AI Memory; trạng thái PUBLISHED_FOR_TEAM, chưa có ACK.
- **A8 và A4** xác minh V2 prerequisite cho production, v129 staging, quyền PUBLIC và khả năng replay dữ liệu cũ trên bản sao cô lập. Ưu tiên giữ các chốt owner và quota trước khi xem xét bất kỳ thay đổi live.
- **A3** nghiệm thu độc lập exact pair, Worker cùng issuer thật khi đủ quyền, legacy và mixed cache, nguồn PDF Owner, cửa sổ Mini/popup/side panel/floating và cả hai theme trên MV3 thật. Quyết định release vẫn thuộc các gate đã giao. A2 chờ A8 khóa candidate và quyền build.
