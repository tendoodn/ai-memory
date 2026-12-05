# REPORT A8 + CC1 · Review độc lập AutoTax · 05-12-2026

**Disposition: SQL r2 qua replay trong phạm vi đã chạy. HOLD tích hợp cuối · TEST-NO-GO.** Baseline dispatch `a1f6fced532793072831f30ac5c19fa9abc67904`. Review giữ đúng quyền writer của CC1 và CW1.

## Nguồn đã xác minh

- A4 `69984ccef15043fc7798e1abcada389c474328e0` khớp 25/25, ACL `d0a6389c0cb249e42aef8bd826162e0cedb363d2` trùng byte với bản CC1 gửi. Handoff CC1 r2 `34b9feb37f129b1c06e19af812a2e90a9bd6abe8` khớp 41/41. Áp ACL rồi ba delta sequence, rollback role và TRUNCATE/epoch một lần. Inventory file ứng viên khớp 29/29 với manifest SHA256 `b296fce08fa11e5bfb61bb5b355423260518813b020a63f76e9ccabd76a24413`.
- Cặp CW1 giữ nguyên theo `915ae021f1042dd195facfac03ca8323831dc6f7`. Web `cd2870ca0007679a1cb815e5ce2fe06dba0ede6f` / tree `779154d97f8467f7b946e8e7ceb3776c02319938`. Add-on `51429508ef9c022df633bec549f6569ad2d20dbb` / tree `2ffdbcadb73e3587655e571d6d8deef470a90215`. Giữ kết quả Auto Vault Unlock và Web/Cloud/XML đã bàn giao.

## Kết quả độc lập

Chạy PostgreSQL 17.12 Debian bằng Unix socket riêng, không có TCP listener. Hai tên fixture production/staging chỉ chỉ ra catalog mô phỏng tương ứng. CC1 dùng PostgreSQL 17.11 Windows. Candidate SQL và fixture gốc được giữ nguyên trong replay chính.

| Hạng mục | Kết quả | Cơ sở |
|---|---|---|
| RAW self-check catalog | **113/113 production, 108/108 staging** | So fingerprint, ACL, cột, constraint, policy và tập PUBLIC EXECUTE với dữ liệu catalog đã thu. |
| Replay ledger CC1 | **260 PASS, 0 FAIL, 6 NOT_RUN** | Khớp từng định danh ca với 266 dòng trong JSON gốc. Sáu ca thuộc G1/T0/T22 trên hai fixture là quan sát lịch sử trên trạng thái thiếu guard hoặc đã tháo guard. Kết quả 266/266 giữ nguyên là số CC1 báo cáo. |
| F1 sequence ACL gate | **PASS cả hai fixture** | Gate qua với catalog đúng. Cấp quyền trên sequence thử khiến gate từ chối như thiết kế. Thu hồi fixture sequence rồi gate qua lại. |
| F2 rollback role, forward lại | **PASS cả hai fixture** | Chạy trọn chuỗi gồm guard, Trial và before-use rollback. Broker role thực sự biến mất, dữ liệu legacy giữ nguyên và vòng forward thứ hai tái tạo catalog. Rollback trong cụm có dependency ngoài DB chưa được kiểm chứng. |
| F4 TRUNCATE, epoch, owner và FK | **PASS trong fixture** | Guard từ chối thao tác ngoài quy tắc. Đối chứng upgrade hợp lệ, rotate, update phi epoch và FK cascade xóa tài khoản qua. Guard kiểm đúng loại thao tác và enabled mode `O` thông thường. |
| F3 residual ACL | **PASS đúng diff fixture, chờ A8 quyết định** | Giữ ACL hẹp trên 2 hàm ở production fixture và 6 ở staging fixture. Thân hàm giữ fingerprint. Staging hard-delete giữ scope postgres/service_role. Các role gọi hợp lệ phải được đối chiếu trước khi chọn chính sách rollback. |
| All-writer đã chạy | **PASS từng luồng kiểm thử, HOLD toàn phạm vi** | V2 và legacy row writer, broker owner lock, v115 với v129 trên cùng owner và grant/revoke hợp lệ đã chạy. A4 v128 owner-lock chỉ được kiểm ở ma trận review-only. Trial khởi tạo 1 MST/100 hóa đơn, mặc định MST, từ chối thử lần hai trong ADAPTED fixture có quan hệ liên quan bổ sung. |
| Worker broker với r2 | **PASS cả hai fixture, ADAPTED** | Chạy chính Worker source qua Node, PostgreSQL thực cho RPC. Đã enroll envelope và recover tới khóa RSA nhận. JWT nội bộ/ES256 là fixture, Auth upstream, issuer grant và PostgREST được mô phỏng. |
| Ceremony store và hạ tầng thật | **BLOCKED** | Ứng viên SQL r2 chỉ có broker check/issue/consume/save/rewrap. Worker cần private binding cho sáu thao tác ceremony. Route trả 404 trong kiểm tra khi binding vắng. Chưa có atomic consume/CAS trên credential/counter và recheck challenge, epoch, session trong một giao dịch của store thật. |

## RED và quyết định còn mở

- **CC1 · all-writer.** Cặp source CW1 vẫn có caller consent v128 ở Web và Add-on. v128 gốc đọc danh sách trước khi có khóa theo owner, trong khi v115 nhận toàn bộ danh sách và v129 khóa owner trước khi đọc. Delta v128 nằm trong review-only và chưa được chọn. Cần bản xử lý nhất quán cho các writer còn lại, kiểm tra admin/Edge/Worker và các caller legacy bằng đúng hợp đồng hiện tại. Chứng minh cặp v115/v129 serialize không khép điểm rủi ro ghi lại danh sách từ snapshot cũ.
- **CC1 · ceremony và pháp lý.** Giao SQL/store có đủ `pendingBinding`, `trustedCredentials`, `credential`, `issue`, `read`, `consumeAuthorized`. `consumeAuthorized` cần atomically kiểm owner/session/epoch/expiry và challenge, xác nhận revision/counter của credential rồi tiêu thụ ticket và cập nhật counter. Giao legal patch rebased và review độc lập cặp CW1 mới. Không kế thừa trạng thái PASS của fixture cho store chưa có.
- **A8 · maintenance, F3 và khóa nguồn.** Chốt cấm TRUNCATE lúc vận hành, rà các job bảo trì/FK, role có quyền quản trị PostgreSQL hoặc điều khiển trigger và phụ thuộc role ở DB khác. Trên fixture service_role/authenticator không có SET cho `session_replication_role`; quyền Supabase thật chưa kiểm. Xác nhận giữ F3 hẹp sau rollback, issuer/JWT/AAL2 thật, cổng MV3/PWA/Free. Duy trì TEST-NO-GO.

## Chuẩn bị rebase pháp lý

Xác minh SHA256 A6 rồi lập inventory theo blob. Web có 6 exact, 15 file mới, 7 preimage drift. Add-on có 2 exact, 1 file mới, 1 drift. Kiểm tra context nguyên khối Web không qua. Add-on qua context, nhưng blob `index.html` khác preimage. Chi tiết từng file trong `legal-preimage.tsv`.

Ở Web, giữ nguyên passkey metadata Root/Lite, các bản Vault script, cache Root/Lite và ràng buộc online/no-store. Chỉ rebase các hunk hợp đồng pháp lý lên 7 file drift sau khi CC1 giao patch. Ở Add-on, giữ bootstrap Vault transport và revision hiện tại trong `index.html`, rồi thêm phần hợp pháp đã review. SQL pháp lý prototype giữ ở phạm vi review. Cổng tích hợp vẫn cần kiểm schema/RPC, receipt/consent, checkout phục hồi và rollback theo từng target. Chưa có legal delta mới của CC1 trên nhánh handoff tại thời điểm review.

Bàn giao qua AI Memory cho A8 + CC1. Product commits giữ nguyên. Không SQL live, merge, deploy hoặc build ZIP TEST. FREE ONLY / AUTOMATION OFF / NO GITHUB ACTIONS / TEST-NO-GO.
