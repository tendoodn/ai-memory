# REPORT A8 + CC1 · TEAM3 · 05/12/2026

**Candidate CW1 sẵn cho CC1 review chéo và A8 kiểm chứng. TEST-NO-GO.** Các thay đổi kỹ thuật trong phiên đã chạy cục bộ. Gate issuer thật, SQL, pháp lý, review độc lập và nghiệm thu thiết bị vẫn mở.

| Thành phần | Parent | Commit | Exact tree |
| --- | --- | --- | --- |
| Web/Lite/PWA và Worker | `898917a86a603d1210e5bea322fd5b2894a4e82f` | `5c9b88bc7699f18f4456589b277fecc834f0547f` | `34752d7ae8e3290cd5935b340a4fe1d4502a6738` |
| Add-on | `66e9c21c60a1f7f4123fcc7466bb94264937a607` | `e68279aa1538e332f636ae29304c5c53a58bf002` | `bef184d114c70df4e40c4d396908009c9015a8a0` |
| Packager check-only | Evidence CW1 `eb61437f` | `f6c58e4951ca32b0108e9a80bcc878e3f0b8398a` | `35e823148d9614bc4d75e4a84ad83979673165c7` |

Nguồn pin từ evidence `eb61437fdcac4c0eb87cbbee11b48078c2187c32`. Git bundle có đúng parent và patch replay/rollback ra đúng tree. AI Memory intake `af4915c29`, readback mới `97d41fca3`. Owner `e9dfe19d1`, tiếp nhận tài liệu AGENTS, ACTIVE-TEAM, CHECKPOINT, 12 custom skill và lock 7 upstream. Căn cứ triển khai Cloud503, ledger A5 `3f646c41b`, A3 `67fc26f26`, A2 `5c63e8e67` + `98ca7dd88`, các custody TEAM3 cuối của A2/A3/A4/A5/A6/A7. Giữ 15 FAIL lịch sử trong log nguyên gốc.

## Kết quả và ledger A5

| Ca | Sau sửa | Ranh giới bằng chứng |
| --- | --- | --- |
| H01 / H05 / H09 | PASS Cloud-first 503/504/lỗi kết nối chỉ dùng XML local khớp identity và quyền hiện tại. Khi chưa có local, dừng và cho phép thử lại. Device-first chỉ gọi Thuế nếu xác nhận local thiếu, quyền MST cá nhân và phiên Thuế vẫn hợp lệ. | Fixture gọi mã thật. Thêm đối chứng 401/403/429, proxy404, 409, 500/502, sai digest và identity, change owner/MST/token, local mơ hồ, stale Tax callback, retry và chặn viết Cloud khi outage. |
| H02 / H03 / H04 / H06 / H07 / H08 / H10 | PASS | Fixture dùng XML có dòng hàng và đếm riêng parse local, Tax XML, Tax JSON và PUT. Giữ nguyên kiểm tra nguồn/owner/Cloud entitlement/single-flight. |
| H11 | PASS | Chromium thực chạy parser HDDT và IndexedDB. Giữ seq 11, hủy ghi khi scope thay đổi ở callback transaction, owner khác không đọc được. |
| H12 | PASS | Fixture dùng hàm thẻ gói thật và DOM mô phỏng, kiểm hai thẻ và callback cũ của MST khác. |
| H13 | PASS | Web/Lite giữ cùng markup sidebar. Logo là nút về workspace hiện tại, nhấp trên Lite không điều hướng sang bản Full. |
| H14 | PASS | Chromium PC/mobile. Giữ gutter hiện tại 5 px và desktop 75%. Popup chuyển sáng/tối, vẽ PDF một trang bằng PDF.js local và khớp byte. |
| H15 | PASS | Cache revision `20261205-team3-cloud1`, Root v318 và Lite v310. Trình duyệt thật kiểm tab cũ, asset offline và rollback với phiên vẫn hoạt động. |

- Raw Web trước **144/159 PASS, 15 FAIL**, sau **167/167 PASS**, gồm 8 ca mới. Cloud/XML **75/75**. Log trung gian ghi cả lỗi theme/selector và lỗi sidebar phát hiện trong lúc sửa.
- Chromium 156 với dữ liệu tổng hợp. UI/worker update **4/4**, parser/IndexedDB **1/1**. Auth relay paired **3/3** trên Chromium với nền Add-on/Chrome API adapted. PDF/ZIP **13 ca Web + 10 ca module Add-on adapted**. Chưa dùng PDF.zip của Owner, Chrome MV3 cài thật hoặc PWA vật lý.
- Local Pages build **340 tệp**, packager check-only **133 tệp** và đúng Extension ID `mkiaplokedmdchiblhfgjgopbfnibhij`. Packager source giữ nguyên vì đã kiểm được cây mới. PDF renderer cả hai cây vẫn SHA256 `58e955fa984374a8c5ac905594f1bca32c8f7b1c401e7a59171101e3511e1f75`. Auth bridge, P0 sign-in code, manifest.key, Logo V13, MST/Trial, PDF tier, Excel, Tendoo giữ đường gọi hiện có. Không phát hành ZIP TEST.

## Key Service, Device Proof và scoped JWT

- Áp A2 original theo hash `3f40d0e1f05194083710c0d46748c147f22a19de365945f67d5ea9ccf404cbd6`, rồi delta WebAuthn `883eaa3ef4e1017c15565796266363f3efe40720764c782ccb57c219a7573e1b`. Wrapper delta đúng postimage `2c8632e5fc82d806d786805dd3b27573a76edf91`. Adapter trình duyệt giữ nguyên byte A2. Pinned `@simplewebauthn/server@13.3.0` trong lockfile.
- Một Worker broker đối chiếu JWT role/iss/aud/sub/kid/thời hạn/chữ ký ES256 trước khi gọi RPC. Credential ngắn hạn lấy từ private binding của signer, dùng một lần lấy cho mỗi HTTP request. Supabase vẫn là nơi xác minh JWT có hiệu lực và quyền SQL. AAL2, owner/session/epoch, nonce một lần, credential độc lập, chữ ký WebAuthn và proof sở hữu RSA đều nằm trên các đường kiểm tra. Bảo toàn KEK version, authenticated envelope, compare-and-swap khi rewrap và rollback đọc phiên bản mới.
- Tuyến issuer Web dùng verifier thật và adapter A2, chỉ chấp nhận ceremony first-party. Source Web có hook top-level sau feature gate; marker không bật ở trang phân phối. Add-on dùng chung byte Vault engine và có điểm nhận Device Proof sẵn, nhưng vận chuyển tương tác WebAuthn first-party từ Chrome Extension chưa nghiệm thu và chưa kích hoạt.
- **PASS** 4/4 test tích hợp WebAuthn/scoped token với chữ ký thực và dữ liệu fixture. **PASS** workerd bundled, 13/13 broker + PostgreSQL 17 cô lập với Auth/issuer fixture, scoped role, rotation, replay, stale session và REST adapter. Tối đa 5 Supabase fetch/request trong fixture broker, cộng binding nội bộ lấy JWT. CPU và quota Workers Free trên edge vẫn NOT_RUN.

## Review CC1 và gate A8

- Bàn giao yêu cầu kho ceremony cho CC1 tại `cloudflare/vault-key-service/README.md`. Các hoạt động issue/consume phải nguyên tử trên owner/session/epoch, pending broker challenge, credential revision và counter. Cần bản SQL exact staging/production về V2, fence, ACL, privileged TRUNCATE/epoch/owner, v115/v128/v129, FK cascade, quota/Trial và rollback. Dùng PG17 đã chia sẻ `dd94c26e`. Bản A4 trước được kiểm tra manifest **25/25**, giữ đính chính ACL riêng `d0a6389c0`. Phiên này dùng SQL fixture broker của CW1 cho runtime, chưa chạy migration A4 hay bản CC1.
- A6 pháp lý từ `bbfdcd8ee` đã xác minh SHA256, CRC và nội dung **29/29**, apply/reverse Web/Add-on ra đúng hai cây A6 trên các parent cũ. Kết quả này chỉ xác minh custody và preimage. Chưa có patch CC1 trong các refs đã kiểm tra. Gate legal API/checkout, policy hash, journal/receipt, quyền Cloud và rebase lên cây mới còn mở.
- A8 và CC1 xác nhận approved enrollment, AAL2, store thực, JWT trust đúng Supabase, giữ thủ tục thay KEK và phục hồi dữ liệu cũ, gồm cả luồng Web trước và Add-on trước. Kiểm lại CA/label và thử profile Windows riêng. Giữ mở khóa dự phòng. A8 khóa exact source sau review chéo và khi có đủ bằng chứng, rồi mới cấp quyền build ZIP TEST. Owner nghiệm thu thiết bị với gói khớp exact source.
- Tình trạng bàn giao **PUBLISHED_FOR_A8_CC1** qua AI Memory. Chưa xác nhận CC1 đã đọc. Không có deploy, merge, SQL live, Actions hay thay đổi Automation.
