# CC1 r4 · TEAM3 FINAL SQL, SECURITY & BACKEND: REPORT A8 + CW1

Trạng thái: **PUBLISHED_FOR_CW1**. Chưa có ACK nào từ A8 hay CW1, và báo cáo này không tuyên bố ACK.
Phạm vi: P0 giữ nguyên; P1/P2 HOLD; FREE ONLY / LOCAL BUILD ONLY / AUTOMATION OFF / NO GITHUB ACTIONS / **TEST-NO-GO**.
Không chạy SQL live, không migration live, không merge, không deploy. Mọi số liệu đều từ PG 17.11 cô lập trên loopback (mỗi kịch bản một cluster `initdb` riêng), dùng fixture catalog-faithful và dữ liệu tổng hợp.
Không có dữ liệu khách hàng, tài khoản thật hay secret trong bằng chứng; đã grep JWT/khóa/email thật: 0 kết quả.
Không mở P3–P5. Không triển khai PIN Vault/kho MST, vì A4 thiết kế riêng.

## 1. Neo nguồn (exact commit/tree)

| nguồn | commit | tree |
|---|---|---|
| ai-memory (cha của bằng chứng này) | `66f65e5fc8a650023777d20ba6d35ef6dbc49f82` (CC1 r3) | xem commit r4 |
| Web (CW1) | `cd2870ca0007679a1cb815e5ce2fe06dba0ede6f` | `779154d9…` |
| Add-on | `51429508ef9c022df633bec549f6569ad2d20dbb` | `2ffdbcad…` |
| tax | `517bb0df5ccbec333bdb17c1c892dc2c6da50b4d` | (maint-audit ghi tree đầy đủ) |
| A6 legal prototype | hddv `925ce671` `reports/legal-consent-prototype` | core blob `0b5df4cb`, checkout `52a7910c` |
| CW1 review được kiểm | ai-memory `269222ff` | SHA256SUMS 6/6 OK |
| Bundle gốc r3 | `bundle-cc1r` (31 tệp) | `patches/bundle-r3-to-r4.patch` (forward) / `bundle-r4-to-r3-reverse.patch` (rollback) |

Manifest đầy đủ của bundle r4 nằm ở `patches/CANDIDATE-BUNDLE-R4-SHA256SUMS`.

## 2. Tệp SQL mới / đổi (patches/sql/cc1)

| tệp | sha256 | mục đích |
|---|---|---|
| 05-vault-ceremony-store.sql (r2) | `f4f1e0f5…85e9f` | thêm op `burn`: tiêu hủy ticket khi issuer từ chối (khóa advisory `mst-vault:`‖owner, chỉ xóa đúng ticket của owner). Diff r1→r2: `patches/05-ceremony-store-r1-to-r2.diff`. Tệp rollback 05 không đổi. |
| 06-vault-truncate-restriction.sql | `e527f3be…6e1e` | chặn TRUNCATE vận hành trên addon_profiles, v118 và tendoo identity (nếu có): REVOKE TRUNCATE khỏi public/anon/authenticated/service_role, cộng statement trigger BEFORE TRUNCATE (chặn cả owner và `TRUNCATE auth.users CASCADE`). DELETE dòng, kể cả xóa tài khoản cascade, không bị ảnh hưởng. |
| 06-…-rollback.sql | `18978…841c` | chỉ gỡ trigger và hàm, **giữ ACL đã thu hẹp**. Post-check: service_role không có TRUNCATE. Không khôi phục ACL không an toàn. |
| 07-v128-owner-lock.sql / -rollback | `c3518c43…` / `8ac1de0b…` | byte-identical với review-only/v128-owner-lock-{forward,rollback}.sql. Sửa race "danh sách cũ": v128 phải khóa owner **trước** khi đọc allow-list. |
| 08-legal-consent-backend.sql | `da5033e7…b57f` | backend đồng ý pháp lý (A6 core và checkout nguyên văn) + `public.autotax_legal_policy_current_v1()`. **Mặc định trơ**: không có policy enabled, nên status trả null và quote bị từ chối `legal_policy_not_current`. RPC legacy không đổi (gate md5 + ACL). |
| 08-…-rollback-before-use.sql | `1a9fea86…` | từ chối nếu đã có receipt/quote/policy enabled. |
| 08-…-disable.sql | `8f1196e0…` | sau khi đã dùng: tắt policy, revoke quote/confirm; giữ dữ liệu. |
| review-only/08-legal-policy-enable.TEMPLATE.sql | `61236b54…` | chỉ là template; từ chối tên draft/test. **Không kích hoạt chính sách nháp.** |
| 09-staging-trial-eligibility-align.sql / -rollback | `f1d79be0…` / `f64e546d…` | **CHỈ STAGING**: đưa điều kiện Trial của staging về bằng production (thêm `first_user_id=u` và claims theo `user_id`). md5 `3d104320…` → `e5388b8d…` (bằng production postimage). |

## 3. Kết quả (đã tách nhãn)

### RAW (thực thi thật trên PG17 cô lập, SQL/nguồn nguyên văn)

| bộ | kết quả | log |
|---|---|---|
| TRUNCATE vận hành O0–O17 (prod + staging) | 37/37 PASS; gap được tái hiện RAW trước khi vá | runs/r4-sql |
| Chuỗi bundle K1–K9, staging | 13/13 PASS | runs/r4-sql |
| Chuỗi bundle K1–K9, **production** | **K2 FAIL**, là phát hiện thật chứ không phải lỗi harness: `production/02` của A4 có gate `Unexpected legacy trigger` và từ chối khi 06 đã cài trigger trên v118/tendoo identity. | runs/r4-sql (raw-run.log) |
| Trình tự tài liệu hóa Q1–Q9 (06 → 06-rollback → A4 forward → 04 → 06) | 23/23 PASS cả hai target | runs/r4-sql-seq |
| v128 race R0–R5 | R0 tái hiện RAW việc cấp lại MST đã bị v129 revoke (cả hai target); 07 sửa (R2); isolation R3, rollback fingerprint R5 PASS. 19/19 | runs/r4-sql |
| Legal cc1/08 L1–L19 + R1–R5 | 24/24 PASS, gồm A6 production-body-tests RAW (15 case), confirm đồng thời idempotent, tương thích client cũ (v127, v200), phiên hết hạn, disable/rollback, target lệch bị từ chối | runs/legal-r2 |
| Legal r1 (lần chạy lỗi harness, giữ làm bằng chứng thô) | 18/20, gồm 2 lỗi harness: thứ tự seed trùng khóa, và cast `relkind`. Đã sửa ở r2. | runs/legal-r1 |
| Trial align cc1/09 TA0–TA10 | 11/11; TA0/TA1 tái hiện RAW drift staging | runs/trial-align-r1 |
| Hồi quy toàn bundle r4 | 266/266 PASS trong một lần chạy | runs/r4-regression-266 |
| Ceremony store r2 (SQL) | 114/114 PASS, gồm C33–C36 cho `burn`: sai owner, UUID lỗi, idempotent, ticket người khác | runs/ceremony-r2 |
| CW1 `webauthn.test.mjs` + `scoped-identity.test.mjs` (Web cd2870ca, deps pin qua `npm ci --ignore-scripts`) | 4/4 pass. Vòng trước là BLOCKED. | runs/cw1-review-r4/cw1-webauthn-r4.tap |
| Đối soát ledger CW1 269222ff | 260 dòng CW1 = 266 của CC1 trừ 6 control lịch sử (G1/T0/T22 × 2); không lệch | runs/cw1-review-r4/reconcile-cc1-r4.json |

### ADAPTED

- Ceremony IT1–IT13: issuer thật của CW1 (`createTrustedGrantIssuer`, ES256) chạy trên store SQL thật. `verifyAssertion` là stub (chữ ký WebAuthn do @simplewebauthn của CW1 xử lý). **IT5c** mô phỏng lời gọi `store.burn` mà CW1 chưa có.
- Legal: fixture thêm `auth.sessions.not_after` và grant usage/execute tổng hợp trên schema auth.

### MOCK

- Auth/JWT/AAL2 trong IT là giả lập qua broker `check` trên DB; không có issuer hay JWT thật.

### BLOCKED (không chạy, không tuyên bố PASS)

- browser-recovery (Playwright/Chromium không tải ở vòng này).
- Issuer/JWT/AAL2 thật, binding Worker riêng, MV3 cài thật.
- Fingerprint live (cần A8 đọc read-only).
- Body `autotax_admin_grant_selected_msts_v127` (xem RED-1).

## 4. Kiểm toán mọi writer và bảo trì (tĩnh, cây git chính xác)

- Writer v115–v129 (admin, Edge, Worker, RPC, REST legacy): production còn 1/67 routine chưa giải (r3 là 3), staging còn 0/65. Chi tiết ở `runs/writer-audit-r2/RESOLUTION.md`, nguồn byte-exact ở `src/`.
- Bảo trì (`runs/maint-audit`):
  - TRUNCATE Vault duy nhất trong lịch sử là `PRODUCTION_UPGRADE_V32_ONE_TIME.sql` (project cũ); 06 sẽ từ chối nếu chạy lại.
  - Không có `session_replication_role`, cron TRUNCATE, client bulk delete trên bảng Vault hay FK trỏ vào bảng Vault.
  - Dynamic SQL đều vô hại (grant/revoke/index/count).
  - Baseline staging `010_table_grants` cấp lại TRUNCATE cho service_role nếu replay; tầng trigger vẫn chặn (RED-5).
- RED v211 đã sửa ở cấp catalog: **không mở lại**. ACL không an toàn: **không khôi phục** (rollback 06 giữ REVOKE).

## 5. RED còn tồn tại

| # | RED | chủ | điều kiện đóng |
|---|---|---|---|
| RED-1 | `autotax_admin_grant_selected_msts_v127` là SECURITY DEFINER, authenticated được EXECUTE, và không có nguồn trong repo nào | A8 | A8 export `pg_get_functiondef` read-only (không ghi live). CC1 sẽ kiểm admin-check và các write. |
| RED-2 | Issuer của CW1 chưa gọi `store.burn` khi verify/counter bị từ chối, nên ticket sống đến hết ≤45 s (IT5b). Binding Worker cũng chưa liệt kê op `burn`. | CW1 | thêm `await store.burn(ticket, auth.owner)` trên mọi nhánh từ chối và thêm `burn` vào danh sách op; chạy lại IT5c dạng RAW |
| RED-3 | Writer REST legacy (`mst-sync.js`) vẫn ghi trực tiếp | CW1 | gỡ hoặc chuyển sang broker V2 |
| RED-4 | Production: 06 phải theo trình tự Q (06 cài trước A4 production/02 thì 02 bị gate từ chối) | A8 (runbook) | thứ tự chốt: A4 forward → 04 → 05 → 06 → 07; hoặc 06-rollback trước khi chạy lại 02 |
| RED-5 | Replay baseline grants trên staging cấp lại TRUNCATE | A8 | không replay baseline; nếu buộc phải replay thì chạy lại 06 ngay sau đó |
| RED-6 | Snapshot A6 của v126/v127 khác tax@650c4fde (bản A6 bỏ giới hạn 3 QR pending; md5 `cd1849f2…` so với `0f605434…`) | A8 | A8 xác nhận fingerprint live read-only. cc1/08 gate theo bản A6 và từ chối nếu target khác (R5). |

## 6. Thứ tự kích hoạt & điều kiện nghiệm thu (khi Owner mở GO; hiện tại TEST-NO-GO)

1. Backend trước, tất cả trơ:
   - Vault: A4 forward → cc1/04 → cc1/05 → cc1/06 → cc1/07.
   - Legal: cc1/08 (chưa có policy).
   - Chỉ staging: cc1/09.
2. Owner duyệt nội dung policy, rồi điền template enable với version/hash thật. **Không dùng draft.**
3. Client mới (A8 UI, CW1 core) đọc `autotax_legal_policy_current_v1` và đi qua quote/confirm. Client cũ vẫn chạy RPC legacy (L6/L7/L18).
4. Siết RPC legacy chỉ ở một vòng sau, có duyệt riêng.

Nghiệm thu:
- RED-1 và RED-2 đóng.
- CW1 cross-review các tệp 05–09.
- A8 có fingerprint live read-only khớp các gate preimage (legacy md5, Trial `3d104320…`).
- Trình tự Q chạy được trên bản sao tách biệt.
- Không checkout production.

## 7. Bàn giao

- **A8**: RED-1, RED-4, RED-5, RED-6; cross-review mục 2 và 6.
- **CW1**: RED-2, RED-3; cross-review 05 (`burn`) và 08 (hợp đồng quote/confirm). Không có sửa đổi nào vào nguồn dùng chung của CW1 hay UI của A8.
- Trạng thái: PUBLISHED_FOR_CW1, chờ cross-review. Không tự mở P3–P5.
