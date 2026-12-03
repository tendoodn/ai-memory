# REPORT A8 — CW1 khôi phục luồng đăng nhập và đăng xuất

Ngày 03/12/2026 ICT. Owner báo Web có thể văng sau 1–2 phút, điện thoại treo trắng và sự cố nặng thêm khi cài Add-on. Phạm vi phiên là sự cố Auth P0. AI Memory đọc đến `fc2786ca33de903b31c519c9d74733adf1986fd6`, gồm A3 `833095a` và A5 `fc2786c`. VETO của A3 giữ nguyên. Không nối patch vào candidate tích hợp `e2f47d46`. W06 restart RED của candidate Add-on cũ vẫn mở riêng.

## Nguồn và bản sửa

- Web preimage `7b57ce3f1fc5700f6f0ea3d94105dab78af2f8f6`, tree `82d38368f82aabadee3c25cb71853b71a5fa73a5`. Web candidate `84680c9532438734e893da61daf6ee9ff443bd1f`, tree `b437d01251d16d656c86b211ee954869f8312ae9`, tiếp nối `ba53873cd75a350c0191f571c54b4369d09b6387` và thay phần giao diện phục hồi của bản đó.
- SHA256 patch `cbe47206dc136a5ef1fbe5578347b3a9cbf427fe6c7ebc4fa323e8b67fc0e168`. Apply/reverse qua index tạo đúng hai tree. Local staging build 320 tệp, R28 integrity PASS. SHA256 manifest output `be49eb0c3cf2706b9c19632edc5f82a0bd8c2a2b22bee7a2047e882ec698816f`.
- ZIP Owner mới `398bd2b8e1111f6e94032650d1dbfec50761b3533ad809dfbddba202807c8ea0`. ZIP baseline trước `14aeb0d1d5131dd627de06053905dbf524ea3d9059d8be4b9fe7bd337a14fe60`. Cả hai ZIP CRC PASS. Sau khi bỏ thư mục bọc, 132/132 đường dẫn và nội dung giống nhau. Không sửa Add-on, manifest.key, Extension ID hoặc bộ dựng PDF. Không đóng gói phát hành.
- Đăng nhập bằng form cũ, bỏ thông báo tiến trình xác thực và liên kết/màn phục hồi riêng. Startup không phục hồi được phiên thì đi thẳng tới form thường. Root/Lite, form và iframe dùng bản SDK Supabase JS 2.76.1 cùng origin, nguyên byte của npm, được build kiểm SHA256; giảm phụ thuộc CDN ngoài. Xác minh quyền từ máy chủ và thay token vẫn do Auth SDK thực hiện.
- Đăng xuất trong iframe gửi qua bridge ở trang chính, nơi Add-on gốc cài content script. Khi Add-on có authority đã kích hoạt, lệnh dùng đúng owner, epoch và revision. Add-on cũ ở chế độ legacy vẫn nhận lệnh legacy. Lệnh cũ tới sau đăng nhập mới và case tài khoản khác không xóa phiên mới. Snapshot trùng token không phát lại chỉ vì timestamp thay đổi. Server logout scope local dùng keepalive, rồi UI về form thường. Kiểm tra entitlement và thanh toán giữ nguyên cổng quyền.
- Production `hddv/main` vẫn là `7b57ce3f`; không deploy hay thay đổi Supabase Auth reuse settings. Aggregate project-wide lúc 15:14–15:25 ICT có 7 password grant thành công, 15 GET 200, 16 GET 403 `session_not_found` và một refresh POST 400 `refresh_token_not_found`. Các số này không quy về tài khoản Owner. Nguyên nhân cho từng phiên production và lỗi đơ máy chưa xác minh.

## Trước và sau

| Nhóm | Trước | Sau | Phạm vi |
|---|---:|---:|---|
| Luồng Web/Lite trên Chromium | 5 PASS / 7 FAIL | 12 PASS / 0 FAIL | Chromium 156.0.8078.79, provider Auth loopback, mobile viewport. Fixture bấm submit web; ca iframe kích nút logout hiện có bằng DOM. |
| Iframe và Add-on gốc | 2 PASS / 1 FAIL | 3 PASS / 0 FAIL | Web Chromium thật, content script Add-on gốc trong trang chính và đoạn worker gốc trong Node. Chrome runtime/storage mô phỏng. Canonical baseline trả `upgrade_required` và giữ Add-on đăng nhập. |
| Giữ phiên qua 125 giây | NOT_RUN | 1 PASS / 0 FAIL; Root 125,10 s, Lite 125,11 s | Hai context Root và Lite mobile, token ngắn hạn, từng phiên đổi token và xác minh lại user. |
| Source tests Auth đã chọn | NOT_RUN | 6 PASS / 0 FAIL | Unit/static được chọn theo Auth; full raw UI trước 5/10, sau 6/10. Bốn ca UI cũ còn FAIL (menu, màu, hàng liên kết, logo), không sửa trong hotfix. |
| Build local | NOT_RUN | PASS | R28 pinned integrity giữ nguyên; apply/reverse exact PASS. |
| Runtime điện thoại vật lý, đăng nhập production và đo đơ máy | NOT_RUN | NOT_RUN | Không có tài khoản thử duyệt và thiết bị của Owner trong phiên. |
| Add-on MV3 thực tế | BLOCKED | BLOCKED | Chromium chính sách quản trị từ chối tải Add-on unpacked. Không vượt chính sách. |

### 13 hạng mục P0 trong phạm vi phiên

| # | Hạng mục | Trước → sau |
|---|---|---|
| 1 | Logo V13 | NOT_RUN → NOT_RUN |
| 2 | Dọn nguồn/DATA365 | NOT_RUN → NOT_RUN |
| 3 | Đăng nhập, đăng xuất và một tài khoản | FAIL → PASS với Auth loopback; production NOT_RUN |
| 4 | Phiên, token, đa tab và MV3 | FAIL → PASS với race và relay mô phỏng; MV3 thực tế BLOCKED |
| 5 | XML cache và Cloud | NOT_RUN → NOT_RUN |
| 6 | MST hàng loạt | NOT_RUN → NOT_RUN |
| 7 | Phân quyền và quota 1GB | NOT_RUN → NOT_RUN cho nghiệm thu quota |
| 8 | Web/Lite/PWA, RAM và hiệu năng | FAIL → PASS cho đường dẫn Auth Root/Lite loopback; offline/lifecycle PWA, RAM và điện thoại thực tế NOT_RUN |
| 9 | Tendoo Import | NOT_RUN → NOT_RUN |
| 10 | PDF.zip | NOT_RUN → NOT_RUN |
| 11 | Excel42/46/62 | NOT_RUN → NOT_RUN |
| 12 | Regression | FAIL → PASS cho các ca Auth mới; raw UI còn bốn FAIL và raw 141/154 trước đó giữ nguyên |
| 13 | Tích hợp và build | NOT_RUN → PASS local cho Web Auth candidate; nghiệm thu tích hợp P0 NOT_RUN |

## SESSION RECOVERY

A3 chạy độc lập candidate `84680c95` với ZIP Add-on Owner đúng SHA256, xác nhận logout từ menu tài khoản Web ở cả Root và Lite trên môi trường cho phép tải MV3, dùng tài khoản QA được duyệt. Đo trên điện thoại thực qua mốc hai phút và kiểm tra đúng phiên sau khi token đổi. A8 đối chiếu 403 production với request của tài khoản test được phép và giữ quyền quyết định rollout sau A3. Không dùng thí nghiệm worker systemwide cũ để phát hành bản này. Dùng `tree.log`, `web-simple-auth.patch`, `addon-provenance.json`, raw log và hai fixture trong ZIP. Giữ FREE ONLY / LOCAL BUILD ONLY / NO GITHUB ACTIONS / PDF HARD LOCK / TEST-NO-GO / A3 VETO.
