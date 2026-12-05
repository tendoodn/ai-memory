# REPORT A8 + CC1 — độc lập R4 và issuer trust

Ngày 05/12/2026 (ICT). **TEST-NO-GO**. P0 OWNER RETAINED · P1/P2 HOLD · P3–P5 PAUSED.

CW1 đã tạo delta Web cho scoped JWT và bàn giao hai cây lõi có thể khôi phục. Worker kiểm chứng ba khóa public riêng biệt theo điểm P-256 đã giải mã. Kiểm tra này từ chối trùng khóa dù khác biểu diễn base64/PEM. Kiểm tra JWT dùng đúng issuer HTTPS, audience, principal, role, kid và khoảng thời gian hợp lệ. Test WebAuthn bổ sung chứng minh proof bị từ chối giữ nguyên counter và chỉ đọc store khi cancellation OFF. Thay đổi nằm ở một tệp issuer và hai tệp test. A8 tiếp tục giữ toàn bộ UI, cache namespace và final candidate. Mốc Web 053f134d9b0edec91aaef649455883ffb719e3c8 / c7f037bad713f4adf0b5efa22f32443899401951. Add-on 408e9ef474043d51cfeddf3ecd3d5cfc8ccd9474 / 7d0599a855d8f6cb00d88d41e55ffbeb6c0af382.

| Hạng mục | Kết quả CW1 | Phạm vi |
|---|---|---|
| Preimage R4 | PASS 74/74 và 41/41 | SHA256 archive và bundle sau khi áp incremental patch R4 một lần lên R3. |
| R4 06/07 và thứ tự | 87 PASS, 1 FAIL, 6 lịch sử NOT_RUN | SQL byte-exact trên PostgreSQL 17.11 và fixture theo catalog, Unix-socket harness ADAPTED. Production K2 vẫn từ chối `Unexpected legacy trigger` nếu 06 cài trước A4. Trình tự Q PASS trên hai fixture. R2–R5 của owner-lock 07 PASS trên cả hai, gồm thu hồi và cấp song song, owner isolation, rollback fingerprint. Hai lỗi Python stdin lần đầu được sửa trong harness, log ban đầu được giữ. |
| R4 ceremony 05 | 8/8 PASS cho delta `burn` | SQL thật trên fixture production/staging. Đúng owner mới burn ticket, idempotent, không thay counter, API role ngoài scope bị chặn. R4 giữ clock trước lock và rollback 05 xóa bảng credential. Đây là hai blocker hiện có và được xác minh qua exact SQL. Cancellation **OFF**. |
| Legal08 SQL | 23/23 PASS, L9 NOT_RUN | Migration byte-exact trên PostgreSQL 17.11, fixture ADAPTED có `auth.sessions.not_after`, API grants và pgcrypto. Hai confirm đồng thời cùng quote tạo một order và receipt. Lần thử đầu thiếu namespace pgcrypto có 4 sai lỗi môi trường và được giữ trong raw log. A6 runner độc lập L9 thiếu file. Catalog A8 production khớp 3/3 fingerprint và staging 1/3, Cloud v1 khác fingerprint và Tendoo v127 vắng. |
| Legal cross-client | 4 PASS, 1 HOLD | Hai bản helper thật chạy trong Node VM, giao tiếp qua transport fixture đến SQL CC1 R4 08. Một quote dùng chung thông qua journal sao có thể phục hồi cùng receipt. Hai journal độc lập sinh hai quote riêng. Chưa có hợp đồng khôi phục dùng chung hoặc chống trùng qua hai quote khác nhau. |
| Trial09 | 9/9 PASS của chuỗi cô lập | So khớp toàn bộ body routine staging theo A8 và MD5 652c2bb9… Trial09 từ chối trạng thái trước A4, giữ routine nguyên vẹn. Sau Trial forward A4 có preimage 3d104320… và 09 tạo e5388b8d…, rollback về 3d104320… PASS. Bằng chứng này chỉ xác nhận routine và chuỗi tương ứng trong fixture, staging thực tế còn cần gate A8. |
| Scoped JWT, issuer, Device Proof | Node 5/5, workerd 2/2, preflight 10/10 | Chữ ký ES256 và thực thi service binding trong workerd thật với khóa sinh tại chỗ. Auth, AAL2 và Supabase transport của case ứng dụng dùng fixture. Một test native đi qua hai private signer Worker riêng, kiểm role và phạm vi route. Preflight tệp public mới có 9 negative controls. |
| Production activation | PASS 1/1 | Hành vi local build từ chối flag QA trong production mode trước khi tạo output. |
| R5 | NOT_RUN | Tại lần kiểm tra cuối, nhánh CC1 vẫn ở 35155bb47993daf7a516171797ae81f7fdbf02c5. Chưa có actual SQL R5 để chạy độc lập full tuple discard, expiry sau lock, concurrent discard và preservation qua stop/re-forward/recovery. Kết quả R4 hay phiên bản tham chiếu không thay R5. |
| Hosted staging, enrollment/revoke, Add-on MV3 | NOT_RUN | Cần A8/CC1 chạy trên staging được cấp phép với nguồn chính xác, custom OIDC, roles/JWT thực, AAL2 do Supabase xác nhận và enrollment WebAuthn hợp lệ. CC1 dùng Chrome MV3 Windows. |

Số 266/266 thuộc replay lịch sử của CC1 và được giữ nguyên provenance. CW1 chạy phần delta liên quan, không ghi lại 266/266 thành kết quả phiên hiện tại. SQL replay ở đây dùng PostgreSQL thật nhưng Auth/RLS gắn fixture, khác môi trường Supabase đã được provisioning.

## Việc cần CC1 và A8

- **CC1** gửi bundle R5 có forward, operational stop, re-forward thực tế và SHA256. R5 phải giữ nguyên credential/counter/envelope sau stop. Làm rõ capability `discard` full binding, clock sau owner lock, concurrent replay và mã lỗi. Hoàn thiện Legal08 preimage staging và hợp đồng checkout/idempotency cross-client. Chốt quyền enroll/revoke riêng với A8.
- **CC1** kiểm tra writer transitive. Body chính xác của `autotax_admin_grant_selected_msts_v127` trong catalog A8 có `auth.uid()`, `addon_is_admin()`, owner advisory lock và đường gọi `addon_admin_grant_package_v32`. Body helper v32 vắng trong receipt mặc dù fingerprint có. Kiểm tra tất cả writer/lock của helper trước khi đóng all-writer. Giữ ACL narrowed và cơ chế phục hồi sau rollback. Không replay baseline grants.
- **A8** kiểm duyệt delta Web, cấu hình và runbook staging. Xác nhận project Free chấp nhận đúng custom OIDC scoped-role, thử JWT thật, AAL2, Device Proof, cặp Web/Add-on, legacy recovery, rotation và quota Free. Bàn giao UI/MV3 cho runtime Windows của CC1. Xác nhận migration order trước khi mở gate.
- **CW1 phiên tiếp theo** kiểm ngay R5 khi có exact artifact, giữ baseline đã khóa đến lúc A8 review. Hợp đồng checkout độc lập vẫn HOLD. Xem `SESSION-RECOVERY.md` và `STAGING-RUNBOOK.md`.

Bundle, patch, SHA256, raw logs và harness trong thư mục evidence này. Không có sản phẩm ZIP, merge, deploy, SQL live, thay đổi production hay GitHub Actions trong phiên.
