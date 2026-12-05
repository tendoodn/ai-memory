# REPORT A8 + CODEX CW1 · CC1 (Claude Code Desktop, local Windows) · 05/12/2026

**A4 SQL đã được replay thật trên PostgreSQL 17.11 cô lập. Bundle A4 nguyên bản FAIL ở bước 03 trên cả hai target; ứng viên CC1 (A4 + ACL d0a6389c0 + 2 delta CC1) đạt 214/214 trong phạm vi fixture. Cập nhật r2: thêm delta CC1 thứ ba vá TRUNCATE/epoch (F4), toàn bộ 266/266 PASS (mục 9). TEST-NO-GO. Không phải nghiệm thu, không SQL live, không merge, không deploy.**

## 1. Vai trò, nguồn nhận và môi trường

- Vai trò: CC1 trong TEAM3 (A8 Leader, CC1, CW1). Phạm vi phiên này: ưu tiên IV.1–4 (tiếp nhận SQL A4, V2/fence/v129/Trial/ACL/broker, PG17 cô lập, concurrency/rollback). A6 pháp lý và review chéo CW1: **NOT_RUN** (mục 6).
- Intake AI Memory main `af4915c29a1340adcbf2346512f3607a6dc740b1`, readback mới `97d41fca306f9d11643fbac15af26737f5994ab6` (gồm A4 STOP `54e22154c`, A6 custody `bbfdcd8ee`/`97d41fca3`). Đã đọc AGENTS.md, ACTIVE-TEAM, CHECKPOINT, CLAUDE-CODE-ONBOARDING.md, quyết định TEAM3 `e9dfe19d1`, onboarding `53d28e1b3`.
- Skill: 19/19 cài bằng installer `--client claude-code` vào `.claude/skills` của workspace thật; blob khớp inventory onboarding.
- Bundle A4 `project-notes/autotax/patches/A4-FINAL-SQL-20261205/` (A4 commit `69984ccef`): SHA256SUMS **25/25 PASS**, digest SHA256SUMS `27caf35222eebca80d2448c9f0fc272952e733eeae7228ea6c04dc786f36463b` khớp A4 công bố. ACL riêng `d0a6389c0` blob `0a6f55e7d0640bee1012dbec6a0b3bf32a8084e9` xác minh trùng byte với `review-only/acl-schema-scope.patch`.
- Công cụ: Windows 11 Pro 26100, PowerShell 5.1, Git 2.56.1.windows.1, Python 3.14.8, Node v26.13.0, **PostgreSQL 17.11** từ EDB Windows binaries zip `https://get.enterprisedb.com/postgresql/postgresql-17.11-1-windows-x64-binaries.zip` (340719294 bytes, SHA256 `6eabdf00d2893713b75db4336a23c3fdf505f056e217ec6e2e95d901750cfea3`; exe không ký số, provenance = URL HTTPS chính thức + hash). Runtime Linux `dd94c26e` không chạy được trên Windows; không có WSL/Docker.
- Mỗi kịch bản dùng một cluster `initdb` riêng (trust, 127.0.0.1, port 55601+), xóa sau khi chạy. Biến môi trường PG* bị xóa; không đọc chuỗi kết nối nào khác. Không kết nối staging/production.

## 2. Fixture (phân loại RAW / ADAPTED)

- RAW: dựng từ `catalog/production.json` và `catalog/staging.json` của A4 — định nghĩa hàm đúng text `pg_get_functiondef`, role/membership, bảng/cột/constraint/trigger/RLS/policy, ACL schema/bảng/hàm, tập PUBLIC EXECUTE. Tự kiểm `fixture/*-selfcheck.sql`: **production 113/113, staging 108/108 PASS** (md5 hàm, ACL đã sắp xếp, cột, constraint, schema ACL, policy, public_exec).
- ADAPTED (ghi rõ trong `tools/build_fixture.py`): `auth.users`, `auth.oauth_clients`, `auth.uid/role/jwt` (định nghĩa công khai của Supabase), enum `auth.aal_level`, `addon_orders`, `addon_package_catalog`, `addon_is_admin()`, stub cho trigger function không có trong catalog (REVOKE PUBLIC), và (thêm ở run3) `addon_audit_logs`, `autotax_share_groups_v1`, `autotax_share_members_v1`, `addon_package_lots` — chỉ các cột mà hàm đã capture sử dụng, không grant.
- Dữ liệu: hoàn toàn tổng hợp (UUID aaaaaaaa…/bbbbbbbb…/cccccccc…, email `*.example.invalid`, MST giả, ciphertext giả). Không có secret hoặc dữ liệu khách hàng.

## 3. Phát hiện

| # | Loại | Nội dung | Trạng thái |
| --- | --- | --- | --- |
| F1 | **Lỗi A4, chặn** | Gate ACL broker dùng `c.relkind='S' and … has_sequence_privilege(role_oid,c.oid,…)`. PostgreSQL không bảo đảm thứ tự đánh giá AND, nên `has_sequence_privilege` bị gọi trên quan hệ không phải sequence → `ERROR: "<relation>" is not a sequence`. Có trong bundle gốc: `production/03` dòng 168, `staging/03` dòng 196, `checks/broker-effective-acl.sql` dòng 15 — **không do** delta ACL d0a6389c0. Tên quan hệ đổi theo plan (`users_pkey`, `addon_package_lots`, `pg_toast_*_index`, `addon_usage_modes`). | Delta CC1 `patches/cc1-broker-sequence-gate.patch` (CASE guard). Đề xuất, chờ review. |
| F2 | **Lỗi A4, rollback** | `rollback/{production,staging}-before-use-review.sql` thu hồi EXECUTE và membership `authenticator` nhưng để lại role cluster-wide `autotax_vault_broker` và `GRANT USAGE ON SCHEMA public`. Forward lại sau rollback FAIL: `role "autotax_vault_broker" already exists` (R12). | Delta CC1 `patches/cc1-rollback-broker-role.patch` (revoke usage + drop role). R11/R12 PASS với delta. Đề xuất, chờ review. |
| F3 | Residual có chủ đích | Rollback trước-khi-dùng không hoàn lại PUBLIC/anon EXECUTE đã thu hồi theo README A4 dòng 8 (production: 2 trigger function; staging: 6 hàm gồm admin hard-delete). Runner phân loại chặt: chỉ chấp nhận ACL hẹp hơn với cùng md5 thân hàm (`*-rollback-schema-diff.txt`). | Giữ, cần A8 xác nhận đây là chủ đích. |
| F4 | Residual A4, **đã có đề xuất vá** | `service_role` TRUNCATE `addon_mst_password_v118` vượt qua row fence (G1, cả hai target). Ngoài ra `service_role` sửa trực tiếp được `addon_profiles.mst_vault_epoch` (T0), tức đổi được trạng thái seal và hiệu lực challenge/envelope của broker. Đúng residual A4 "privileged TRUNCATE/direct epoch". | Delta CC1 thứ ba `patches/cc1-truncate-epoch-guard.patch` (mục 9). Đề xuất, chờ review. |
| F5 | Lỗi runner CC1, đã sửa | Ở run2, truy vấn digest schema lỗi (`text || "char"` với `tgenabled`) nên R10 và "state unchanged" của X1–X5 so sánh hai thông báo lỗi giống nhau → PASS giả. Đã sửa (`tgenabled::text`), mọi truy vấn bằng chứng giờ abort nếu lỗi. Log run1/run2 giữ nguyên trong `runs/` làm lịch sử, **không dùng làm bằng chứng PASS**. | Đã sửa từ run3. |

## 4. Kết quả cuối (PG17.11 cô lập, fixture catalog-faithful)

**A4 nguyên bản** (`runs/final-a4-original/`, bundle không áp ACL d0a6389c0, không áp delta CC1): **31 PASS / 12 FAIL**. Tất cả 12 FAIL đều là `03-broker-acl-review.sql` (F1); các bước phụ thuộc phía sau bị bỏ qua nên **không** tính PASS.

**Ứng viên CC1** (`runs/final-cc1-candidate/`, = A4 + d0a6389c0 + 2 delta CC1; manifest `CANDIDATE-BUNDLE-SHA256SUMS`): **214 PASS / 0 FAIL**.

| Kịch bản | Production | Staging | Nội dung |
| --- | --- | --- | --- |
| forward | 32/32 | 30/30 | X1–X5 file sai target bị từ chối và digest legacy+schema không đổi; F/D forward + duplicate refused; D9/D10 (prod) chống chồng 01/upstream; L1 byte legacy giữ nguyên; ACL1 `checks/broker-effective-acl.sql`; B1–B16 snapshot/RLS/cross-owner/stale CAS/legacy identity/fence sealed/owner immutable/FK cascade; G1 quan sát gap TRUNCATE (F4). |
| concurrency | 8/8 | 9/9 | C1 writer legacy fail-fast `MST_VAULT_WRITE_CONFLICT`; C2 V2 writer thứ hai chờ lock; C3 owner khác không bị ảnh hưởng; C4 tiếp tục sau khi nhả lock. |
| rollback | 9/9 | 10/10 | Trial rollback, before-use rollback, R9 byte legacy giống hệt, R10 schema = preimage trừ residual F3, R11 role broker bị xóa, R12 forward lại sạch. |
| after-use | 7/7 | 8/8 | Rollback before-use bị từ chối sau khi dùng V2; operational-stop áp được; ciphertext + epoch giữ nguyên. |
| broker | 34/34 | 35/35 | K1–K30: session aal1/hết hạn/của owner khác bị từ chối; epoch sai PT409; issue/consume đúng session+epoch+nonce; replay/nonce sai/session khác/owner khác bị từ chối; challenge hết hạn; giới hạn 8 (PT429); envelope sai định dạng bị check chặn; save first-writer-wins; recover trả envelope; rewrap CAS, rewrap cũ không đè bản mới, không giảm version; anon/authenticated/service_role không gọi được broker; broker không đọc bảng private và không gọi RPC V2; xoay epoch vô hiệu challenge cũ; thu hồi session; xóa tài khoản cascade. |
| broker-lock | 5/5 | 6/6 | K31 broker chờ advisory lock `mst-vault:<owner>` đang bị V2 writer giữ; K32 tiếp tục sau commit. |
| v128-lock (review-only A4) | 10/10 | 11/11 | V0 preimage = guard `fd05b501…`; forward áp được, áp lại bị guard từ chối; V3 decide v128 chờ lock owner dùng chung với v115/v129; V4 chạy sau khi nhả lock; V6 rollback trả đúng fingerprint. |

Raw log: `runs/*/raw-run.log` (toàn bộ lệnh psql và output), kết quả máy đọc: `runs/*/results.json`, fingerprint sau forward: `runs/*/*-post-fingerprints.txt`.

## 5. Bản vá CC1 (đề xuất, chưa được chấp nhận)

| Patch | SHA256 | Áp lên |
| --- | --- | --- |
| `patches/cc1-broker-sequence-gate.patch` | `fe47eff858d8ebce8d6e4f6888dd35b29f3086ca7a1264334bb22fbe8bee66a8` | bundle A4 + `a4-d0a6389c0-acl-schema-scope.patch`; `git apply -p1` trong thư mục bundle |
| `patches/cc1-rollback-broker-role.patch` | `e27ededc9479ff4ba70789cd623e545023c7754f99d1d609aa9a73e7c34d9672` | sau patch trên |
| `patches/cc1-truncate-epoch-guard.patch` (r2) | `eee5e0ab2e4050d454c457bcdf4cb4bd8ea88fcee4a4868599235a02b321eb09` | sau hai patch trên; thêm thư mục `cc1/` |

Thứ tự tái tạo ứng viên: bundle A4 (25/25) → `review-only/acl-schema-scope.patch` (d0a6389c0) → ba patch CC1. Bundle A4 gốc trong AI Memory **không bị sửa**. Theo quy tắc không tự nghiệm thu: cần CW1 hoặc A8 review độc lập các delta này và A3-style đối chiếu postimage trước khi bất kỳ ai chạy trên môi trường thật.

## 6. NOT_RUN / BLOCKED (nêu rõ, không suy diễn PASS)

- PostgREST/Supabase Auth thật, JWT ES256/issuer thật, AAL2 thật: NOT_RUN (auth.sessions là dữ liệu tổng hợp; broker được gọi bằng `SET ROLE`).
- TRUNCATE/privileged epoch guard (F4): có đề xuất vá và PASS trên fixture (mục 9); chưa review độc lập, chưa chạy trên Supabase thật.
- Kiểm thử chức năng Trial (bắt đầu trial, giới hạn MST/hóa đơn, registry): chỉ forward/duplicate/rollback đã chạy; hành vi Trial NOT_RUN.
- v115/v129 ở mức RPC (ngoài chuỗi lock đã kiểm ở V3, C1–C4): NOT_RUN. Kiểm kê all-writer bên ngoài DB (Edge/Worker/Add-on): NOT_RUN.
- Harness Linux của CW1 (`qa/vault/exact-rpc/run-exact.sh`, `run-trial.sh`) và runtime Debian `dd94c26e`: NOT_RUN trên Windows; fixture broker của CW1 chưa chạy chéo với SQL A4/CC1.
- A6 pháp lý (ưu tiên IV.5–6): NOT_RUN trong phiên này. Bằng chứng A6 trên Drive đọc được (94329 bytes), chưa giải nén/kiểm lại.
- Review chéo code CW1 `234874143` (Web `5c9b88bc`/tree `34752d7a`, Add-on `e68279aa`/tree `bef184d1`): NOT_RUN. Đã xác minh SHA256SUMS **8/8** của evidence CW1 TEAM3. Bundle web cũ `eb61437f` cần parent `5eb6858b` không có trên GitHub.
- Truy cập: GitHub qua Git Credential Manager (push nhánh evidence); Supabase connector đọc được danh sách 2 project (PG 17.11) — không chạy SQL; Drive đọc metadata; Cloudflare có credential — không thao tác.

## 7. Việc tiếp theo đề xuất cho A8

1. CW1 review ba patch CC1 (F1, F2, F4) và xác nhận F3 là chủ đích.
2. A8 xác nhận chính sách của F4: TRUNCATE bị cấm cả với owner `postgres`; xóa profile của tài khoản còn sống đã nâng V2 bị từ chối (xóa tài khoản qua `auth.users` vẫn cascade).
3. CC1 tiếp: kiểm thử chức năng Trial, v115/v129 RPC, chạy chéo fixture broker của CW1 với ứng viên CC1, rồi A6 pháp lý và review chéo CW1.

## 9. Cập nhật r2 — vá F4 (TRUNCATE / epoch trực tiếp)

Patch `patches/cc1-truncate-epoch-guard.patch` SHA256 `eee5e0ab2e4050d454c457bcdf4cb4bd8ea88fcee4a4868599235a02b321eb09` thêm 2 file mới `cc1/04-truncate-epoch-guard.sql` và `cc1/04-truncate-epoch-guard-rollback.sql`. Áp sau `03-broker-acl-review.sql` của từng target; cùng một file cho production và staging. Không đổi file A4 nào. Đã kiểm `git apply` trên bundle chưa có guard tái tạo đúng byte.

Thiết kế:
- Guard forward kiểm md5 của fence/replace sau forward (`guard_mst_vault_legacy_write_v1` `778d7dd8…`, `lock_mst_vault_writer_v1` `c931845f…`, `public.autotax_vault_replace_v2` `35af252c…`, `autotax_private.autotax_vault_replace_v2` `ff7ee062…`) và broker phải tồn tại; áp lại bị từ chối.
- Trigger `BEFORE TRUNCATE FOR EACH STATEMENT` trên `addon_mst_password_v118`, `addon_profiles`, và `autotax_tendoo_identity_v1` nếu có → `PT409 MST_VAULT_TRUNCATE_FORBIDDEN`. Chặn cả TRUNCATE lan qua `auth.users … CASCADE` và cả owner `postgres`. Không đổi ACL.
- Trigger row `autotax_mst_vault_epoch_guard_v1` trên `addon_profiles`: INSERT phải có epoch 1; UPDATE epoch chỉ được tăng và chỉ trong giao dịch có `fence.replace_xid = pg_current_xact_id()` (đường V2 replace); đổi `user_id` của profile đã nâng/đã seal bị từ chối; DELETE profile của tài khoản còn sống đã nâng/đã seal bị từ chối, nhưng cascade khi xóa `auth.users` vẫn được phép (cùng mẫu với row fence A4). Lỗi `PT409 MST_VAULT_EPOCH_IMMUTABLE` / `MST_VAULT_OWNER_IMMUTABLE`.
- Hàm `SECURITY DEFINER`, `search_path=''`, revoke khỏi PUBLIC/anon/authenticated/service_role. Postimage kiểm số trigger.
- Rollback chỉ xóa trigger + hàm, không động dữ liệu, dùng được trước hoặc sau khi dùng V2; kiểm không có trigger lạ nào dùng hai hàm này.
- Theo catalog: chỉ `service_role` có TRUNCATE trên các bảng này; `authenticated` chỉ có SELECT trên `addon_profiles`; hard-delete `v211` chỉ `DELETE FROM auth.users`, nên guard không chặn luồng xóa tài khoản hiện có.

Kết quả `runs/final-cc1-candidate-r2/` (ứng viên = A4 + d0a6389c0 + 3 delta CC1): **266 PASS / 0 FAIL**, gồm toàn bộ 214 ca trước (không hồi quy) và kịch bản mới `*-cc1-guard` production 26/26, staging 26/26:
- T0 trạng thái chưa vá: `service_role` sửa được epoch (giao dịch rollback) → chứng minh lỗ hổng có thật.
- T1/T2 forward, áp lại bị guard từ chối. T3–T6 TRUNCATE v118 / profiles CASCADE / tendoo (prod) / `auth.users CASCADE` bởi owner đều bị từ chối; T7 số dòng không đổi.
- T8 nâng epoch giả 1→5 bị từ chối; T9 nâng V2 hợp lệ 1→2 vẫn chạy; T10 hạ epoch 2→1 bị từ chối; T11 xóa profile tài khoản đã nâng bị từ chối; T12 chuyển profile sang user khác bị từ chối; T13 tạo profile mới với epoch 3 bị từ chối.
- Đối chứng hợp lệ: T14 tạo profile epoch 1, T15 sửa cột khác của profile đã nâng, T16 xóa profile epoch 1 chưa seal, T17 xoay khóa 2→3, T18 ghi legacy của owner chưa nâng, T19 xóa tài khoản vẫn cascade profile + vault.
- T20/T21 rollback guard trả đúng inventory schema trước guard; T22 sau rollback TRUNCATE lại được → chứng minh chính guard là thứ chặn.

Giới hạn: kiểm trên fixture với role tổng hợp; quyền thực tế của `supabase_admin`/owner trên Supabase thật và các job bảo trì có dùng TRUNCATE hay không: NOT_RUN, cần A8/CW1 xác nhận trước khi chấp nhận chính sách chặn cả owner.

## 8. Ràng buộc

P0 giữ nguyên kết quả đã nghiệm thu. P1/P2 tiếp tục. P3–P5 tạm dừng. FREE ONLY / AUTOMATION OFF / NO GITHUB ACTIONS / TEST-NO-GO. Không merge main, không deploy, không migration live. Nhánh `evidence/cc1-a4-pg17-20261205` không khớp trigger workflow nào (chỉ main/release/tags/PR/schedule/dispatch). Commit gắn `[skip ci] [CF-Pages-Skip]`.

**PUBLISHED_FOR_A8_CW1** qua AI Memory. Chưa có ACK trực tiếp từ A8 hoặc CW1.
