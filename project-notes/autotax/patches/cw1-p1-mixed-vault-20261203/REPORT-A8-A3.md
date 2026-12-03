# REPORT A8 + A3 — CW1 / RED-P1-MIXED-VAULT-01

**HOLD / TEST-NO-GO.** CW1 tích hợp source Web, Add-on và migration cho A3 review. Chốt chặn writer cũ đạt trên PostgreSQL cô lập. Preimage DB thực chưa được chạy. Production, staging và Automation giữ nguyên. A3 VETO tiếp tục áp dụng.

## Trước và sau

| Hạng mục | Trước | Sau | Phạm vi |
| --- | --- | --- | --- |
| RED-A4-V6-01 cùng phiên bản | PASS 61/61 độc lập | Giữ kết quả A3 | Kết quả của source V6 được A3 nghiệm thu; không tính như nghiệm thu cặp mới |
| RED-P1-MIXED-VAULT-01 | FAIL 1/1 từ reproducer A3 chạy nguyên trạng | PASS 6/6 fixture tích hợp, gồm writer A3 cũ và mất phản hồi sau commit | Node WebCrypto thật, IndexedDB giả lập riêng từng realm, SQL transport cô lập, không Web Locks |
| Chốt server, cách ly owner, quyền thực thi, stale transaction | NOT_RUN | PASS 8/8 và 1/1 từ chối sai preimage | PostgreSQL 17.12 thật qua Unix socket; RPC nền và schema là fixture giả lập |
| Root PC và Lite/PWA worker, cache hỗn hợp, offline asset, rollback | NOT_RUN | PASS 2/2 | Chromium 156.0.8078.79 thật, mobile viewport giả lập, loopback Auth và REST fixture |
| Relay Auth của cặp tích hợp | PASS ở cặp cũ | PASS 3/3 delta | Chromium + fixture Supabase/Chrome API; không phải installed MV3 |
| Web build gate | PASS 79/79 | PASS 79/79; local production-mode build tạo 321 tệp | Không publish hoặc deploy |
| Preimage SQL V2 thực, PWA cài trên điện thoại, installed MV3 | NOT_RUN | BLOCKED đối với RPC thực do thiếu exact source để đối chiếu; PWA cài thật và installed MV3 NOT_RUN | Không suy rộng từ fixture hay viewport |

Reproducer nguyên trạng giữ raw FAIL có SHA256 `a594caa7ab5b2929d2bca16d628c86b1b1c10058e973effe534677f564903d28`. Kiểm thử tích hợp dùng bản cũ ngay trong artifact A3 để gửi POST REST. PostgreSQL trả PT409 khi tab cũ cố thêm ciphertext sau khi epoch đổi. Ghi trước lock làm snapshot CAS báo conflict; không ghi dở dữ liệu hoặc thay khóa. Ca mất phản hồi sau commit khôi phục bằng readback chính xác, không gửi lại POST. Tài khoản B, ciphertext MST và định danh Tendoo giả lập vẫn đọc được đúng sau chuyển phiên bản.

Môi trường PostgreSQL kiểm tra migration nguyên byte từ chối fixture trước khi ghi. Bản chạy dương chỉ đổi hai fingerprint sang giá trị fixture, giữ nguyên các câu lệnh còn lại. Tests kiểm tra cửa sổ giao dịch thật, legacy INSERT/UPDATE/DELETE trong và sau rekey, identity REST cũ, service role, owner khác, REPEATABLE READ, và cascade xóa user giả lập. Kết quả áp dụng trên preimage staging/production thực vẫn chưa có. Hai ca trình duyệt ở lượt đầu FAIL do assertion offline dùng marker ở nhầm mô-đun và cách mở thẻ mobile của fixture. Giữ log ban đầu; lần sau kiểm đúng asset, iframe, worker và phiên giả lập.

## Exact source và inventory

| Surface | Commit | Exact tree | Parent |
| --- | --- | --- | --- |
| Web/Lite/PWA + migration | `432ccffeb7905581e31dde9a29271ac210183f40` | `e24d31ce5b41e5d6a2c7118c3ecf57f0fc316eb0` | `c447fb68386aa524a3a0bd7b9b4873401427cb0b` |
| Add-on | `36e9e93a6610668e27a2b059c965b1cd0cf33af3` | `b4f7a6a3342ef1af6513b6dc5b7b7b4d8cb7d5ad` | `e951cb22370abbf7cc7682389a8d7fed5f6a540c` |

- A4 V6 `76fcce69f174afa4c1cdc6ff8b707bb6674303e408ed573522754daec14e2414`, tiếp theo A4 RED-A4-V6-01 incremental `9de1768ab269ba455b30882e3ec95e40ef23c7bdacbc5793b4440c5548e7ae61`. Ba blob ngay sau khi áp patch lần lượt là mst-sync `472f15b5a0f569a5ecf12d002ca1a1d5741e428f`, profile `c43fa7b574b6824cb2a445449501eb42a6b097ba` và bridge `ced80a9a9535997a30e3a749e78317b7fa806305`.
- CW1 dùng lại mô-đun vault V2 có sẵn của Add-on. Hai bản mô-đun trùng byte, SHA256 `61749c077dda9b8ddda61ad993dff66a3571a2cd0c0e38b780b2bad5615b9766`. Branch Web dùng guard trước khi gọi đổi mật khẩu từ Profile V6. Cả hai surface yêu cầu chốt server trước khi dispatch V2 mutation. Khóa mới được giữ theo epoch; chỉ dùng khi ciphertext đã xác nhận.
- Server reuse RPC V2 qua wrapper, giữ quyết định phân quyền của RPC nền. Snapshot CAS, marker phạm vi giao dịch và legacy REST triggers dùng cùng khoá từng owner. Chủ kho được niêm phong ở lần ghi V2 thành công đầu tiên. Tab cũ phải nâng cấp để ghi lại. Rollback asset có thể phục hồi UI/cache cũ; giữ fence phía server cho các owner đã chuyển epoch.
- Cache revision `20261203-vault-fence1` ở entry, worker và iframe; Root cache v315, Lite cache v307. Provenance bridge chỉ thêm khối profile được A4 bàn giao. Các file Auth runtime được kiểm tra ở Web và manifest/license/background/web-auth-sync của Add-on khớp parent. ID `mkiaplokedmdchiblhfgjgopbfnibhij`; Add-on version `1.3.0.28` / `1.3.0.4.18`.
- A1/A4 Filter/Capacity/A7 từ parent integrated giữ kết quả trước. BC review `9b3a151e8c35af2c4515484b73f67c6525b29a2f` nằm trong ancestry, BC patch không được áp lại. PDF HARD LOCK giữ nguyên. Patch tổng apply/reverse cho cả hai repo khớp exact tree. Bundle source không phải package phát hành Add-on.

SHA256 patch Web `ad91097e91a9d46e761433781c5a93c8ff0f6c56b0248cf8da149eab3068af6b`, Add-on `7db428bc3a51fc6b6da80587028e6071b6360ede98ee1161794cf40975e4e1ab`, migration `65166ad8d40539f7c76196fa119d18dc3db7ba99cd350ee87c8437126a72e5c4`. Kiểm tra toàn bộ SHA bằng `sha256sum -c SHA256SUMS`. Log và test tools nằm trong `qa-logs-and-tools.tar.gz`.

## Việc cần A4, A3 và A8

- **A4** bàn giao exact SQL snapshot/replace và DDL/trigger/role của hai bảng legacy. Catalog đã lưu fingerprint replace `6a8395aa90fb51abec901668806fad65` và snapshot `e65e2e82f43b7914996a4b0a5442e838`. Bằng chứng A4 ghi replace từng có ở staging và chưa thấy ở production. Preimage guard hiện sẽ dừng nếu hai RPC không tồn tại hoặc lệch fingerprint. Cần xác minh toàn bộ inbound writer, cả chức năng admin dọn MST và cascade trước khi khóa. Phạm vi QA hiện tại không cho chạy migration live.
- **A3** replay cặp exact trên, xác minh thêm password-change profile với SQL preimage chính xác, mixed cache và negative controls. Cặp này mới đạt CW1 local candidate, độc lập vẫn HOLD.
- **A8** kiểm tra quyền writer và chỉ khóa cặp sau A3. Giữ A2 chờ candidate lock trước đóng gói. Nếu tiến tới release cần rollout phù hợp thứ tự server/clients và đường rollback giữ nguyên cổng ghi đối với owner đã đổi epoch. Khả năng release production phụ thuộc preimage và A3.

## SESSION RECOVERY

Đọc AI Memory main `fef9ed316bb3f079d53ed266f697973dfa39a59d` và báo cáo này. Chạy kiểm SHA256 trong thư mục evidence. Phục hồi parent từ bundle CW1 trước tại evidence `a1f39d601a687d7e84bb2595954624d77de90a89`. Fetch `refs/heads/review/cw1-mixed-vault-web` từ `web-source.bundle` và `refs/heads/review/cw1-mixed-vault-addon` từ `addon-source.bundle`. Xác minh lại commit/tree theo bảng. Patch tổng là phương án khôi phục thay thế cho bundle; nếu dùng patch tổng thì không áp tiếp hai patch thành phần của A4.

Giải nén QA bundle cạnh hai worktree tên `web` và `addon`. Chạy `./qa/run-pg.sh` với PostgreSQL 17 cục bộ đã chuẩn bị; script tạo database riêng và bỏ toàn bộ biến kết nối có sẵn. Chạy `python3 qa/cache-browser.py --variant after --docs "$PWD/web/docs"` trong workspace đã chuẩn bị Chromium 156/Playwright và baseline `/workspace/cw1-p1-integrated/web/docs`. Chạy `node --test cloudflare/pages/build.test.mjs` và `node cloudflare/pages/build.mjs --mode=production` từ Web worktree để kiểm tra build cục bộ. Raw logs tách khỏi source. Automation OFF / NO GITHUB ACTIONS / TEST-NO-GO / A3 VETO.
