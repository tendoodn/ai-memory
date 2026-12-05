# REPORT A8 — CW1 P1 production target

**P1 HOLD / TEST-NO-GO.** CW1 đã tích hợp cặp nguồn và hoàn thành build production mode tại local. TEAM8 nhận đúng delta dưới đây để QA độc lập. A8 giữ quyền khóa candidate và đóng gói.

| Nguồn | Commit | Tree |
|---|---|---|
| Web | `488ede640c5afd971bb4f9f1d808dd0dbf511152` | `588d91c3fedb0d6c0253ede8ac7a3332c9ca0a73` |
| Add-on | `b5498cb1d483cd5b0e5b35a1b0adde9a2613c3c3` | `26d93cf3b745d4adfc478514ab7eee9fbe98fbc6` |

## Kết quả trước và sau

| Hạng mục | Trước theo receipt | Sau ở exact candidate |
|---|---|---|
| RED-2, RED-3, L3 | **FAIL** trong ledger R5b | **PASS** SQL10 với 34/34 ca sau sửa trên PostgreSQL 17.12. 66/66 toàn ledger gồm 14 fingerprint, preimage drift, orphan fixture, forward, Vault và rollback. Ca timing L3 có ADAPTED pin. |
| Vault V2 và writer fence | Chuỗi trước SQL10 có kết quả local. Kiểm phối hợp SQL10 **NOT_RUN**. | **PASS** 10/10 kiểm Vault phía SQL và 10/10 ca Web/Add-on JS qua RPC adapter tới đúng SQL đã nạp. Kiểm ACL broker, RLS qua owner isolation, TRUNCATE, sealed-writer rejection, rekey, P2 tắt. |
| XML `get/put/clear` | **FAIL** khi ABA cùng owner hoặc logout đang chờ | **PASS** 13/13 trên mã authority/bridge với I/O giả lập. Chromium thật kiểm tra OPFS, Web Locks, parse XML, abort/commit và giữ byte khi clear bị từ chối. Bản chạy Chromium dùng message authority giả lập. |
| Tendoo | **FAIL** 3 ca gửi voucher sau revoke, đổi owner hoặc thay journal | **PASS** 46/46 ADAPTED gồm bảo vệ epoch, permission, CAS, mất phản hồi, reply trễ và chống gửi lại. Nhà cung cấp và entitlement đều là fixture. |
| Xuất lịch sử, XML thiếu, PDF viewer | **FAIL** 3 ca A7 | **PASS** 18/18 ADAPTED. Lịch sử theo owner kể cả trùng MST, giữ lại dữ liệu legacy chưa gắn owner, báo số XML thiếu, chặn download PDF khi scope đã đổi. Output XML/PDF.zip/Excel42/46/62 được kiểm từ byte tạo ra. |
| Lite cache | **FAIL** tiếp nhận revision ngoài danh sách theo A5 | **PASS** 11/11 fixture, Chromium thật Root/Lite và ca allowlist 3/3. 90 cache keys trước và sau khi tải revision ngoài danh sách. |
| Build và package contract | Cặp nền đã PASS build. Cặp mới **NOT_RUN**. | **PASS** hai build Web trùng manifest 348 tệp. Add-on pass packager check 134 tệp, manifest V3 1.3.0.28 và ID `mkiaplokedmdchiblhfgjgopbfnibhij`. |
| Live production và nghiệm thu thiết bị | **NOT_RUN** trên các delta tích hợp | **NOT_RUN** final MV3 Windows, Android/PWA trên thiết bị thật, đăng nhập hai chiều bằng tài khoản TEST được cấp phép và cutover production. |

SQL10 lấy nguyên byte CC1. SHA256 forward `c3a29fd6dc2fc79bccc368bd8b38cba473ea3f29b7c4e90f4b9478ea689bb9de`, rollback `2f788baab0daacb688db6a2c6a1bd5feaebbeb558c885e7cc3a7bd1f444b87ee`. Manifest bundle CC1 đạt 46/46. Intake commit CC1 không có 9 tệp log được kê khai trong manifest Git. Evidence này lưu raw log độc lập từ lượt chạy mới.

Web manifest SHA256 `146e18bf96488512aaae123aadf42a332c73e00f7561c2c73ebe5a15f4bb4ee8`. Add-on manifest SHA256 `5cdebe433f0bc5d5b3db3d830a8a41a201876a6730411b9391cedf755d249cc4`. Git bundle, patch, QA archive và tài liệu rollback có SHA trong `SHA256SUMS`. SHA của PDF renderer `58e955fa984374a8c5ac905594f1bca32c8f7b1c401e7a59171101e3511e1f75`. Source verifier đối chiếu manifest, Auth publisher, authority, refresh và phần tạo PDF/Excel với baseline. Cloud XML production profile vẫn dùng revision nội dung đã duyệt. Git patch áp đi và về đúng tree.

## Gate chuyển TEAM8

- A4 kiểm độc lập SQL10 và điều kiện preimage, ACL, thứ tự migration, rollback và khả năng tương thích với writer đang chạy. Số orphan production và lịch lấy lock chờ A8 kiểm chỉ đọc. OBS-1 và việc giữ audit UUID sau Auth cascade chờ quyết định nghiệp vụ.
- A2/A3 kiểm XML, logout pending và ABA trên đúng bản MV3, cùng luồng Auth P0 bị ảnh hưởng. A5 kiểm cập nhật service worker trên Android/PWA. A6/A7 kiểm đúng delta Tendoo và xuất dữ liệu. A3 giữ VETO.
- A8 chốt đúng cặp commit/tree, phương án quay lui, gate đóng gói và runtime TEST của Owner. Phiên này chỉ có build local. P2 và Legal checkout mới tắt. Các tuyến độc lập bị loại theo Owner là `/hddt /pdf /tp /baogia /mst /k /ms`.

[Dispatch A8](https://github.com/tendoodn/ai-memory/commit/2e4f221a3cdc9b959826bcb23296bdafe3b189ec) · [Tổng hợp TEAM8](https://github.com/tendoodn/ai-memory/commit/7b012de5add1282fa9c922c78d34f2902db2182e) · [CC1 final](https://github.com/tendoodn/ai-memory/commit/5335f13c1122e6eef62841c49ffdd31a061d7421)
