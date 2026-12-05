# CC1 → A8 + CW1 — SQL FINAL & INDEPENDENT CW1 REVIEW (2026-12-05)

FREE ONLY / AUTOMATION OFF / NO GITHUB ACTIONS / TEST-NO-GO. Không SQL live, không merge, không deploy, không migration live.
Mọi kết quả chạy trên PG17.11 initdb loopback cô lập (một cluster/scenario), dữ liệu tổng hợp. Không có kết nối staging/production.
Nhãn: RAW = nguồn nguyên trạng; ADAPTED = có shim/adapter CC1 ghi rõ; MOCK = stub; BLOCKED = không chạy được (nêu lý do).

Anchor nhận lệnh: CC1 34b9feb3… · CW1 915ae021… · ACTIVE-TEAM a1f6fced…
CW1 candidate được review: Web cd2870ca0007679a1cb815e5ce2fe06dba0ede6f · Add-on 51429508ef9c022df633bec549f6569ad2d20dbb
Tax SQL pin cho audit: tax@517bb0df (git archive tar sha256 5b57d990…).

## Tóm tắt

| Hạng mục | Kết quả | Nhãn |
|---|---|---|
| I.1 All-writer audit v115–v129 + Admin/Edge/Worker/Add-on/direct | Xong. 1 RED bảo mật staging (RED-SEC-V211) | static + dynamic PG17 |
| I.2 Trial thật trên PG17 | 41/41 PASS (prod TR0–TR18, staging TR0–TR13, rollback TB1–TB4) | RAW SQL + fixture stubs |
| I.3 Atomic ceremony store theo contract CW1 | cc1/05 + rollback; 104/104 PASS (C0–C32 ×2, RB1–RB4, IT1–IT13+IT5b) | SQL RAW; IT dùng verifyAssertion stub (ADAPTED) |
| I.4 CW1 broker test trên SQL CC1 | 39/39 (13×3 preimage) trên Web cd2870ca | ADAPTED (crlf-shim, vm-abort-shim) |
| I.5 Giữ 266/266 | 257 PASS + 1 crash hạ tầng (bind port), rerun scenario 9/9 → 266/266 | RAW |
| II Review CW1 Web/Add-on | 6/6 test chạy độc lập PASS; 1 RED gating (meta WebAuthn); 1 QA-RED harness; 3 BLOCKED | xem §II |
| III A6 legal rebase theo intent | Web 1e0e57d5 / Add-on 6e09261e; A6 test 22/22 + 12/12; A6 SQL lần đầu chạy: unit PASS, integration 12 PASS, production-body 15 PASS (ADAPTED) | xem §III |

## I.1 All-writer audit

- Static: `tools/writer_audit.py` → `runs/writer-audit/writer-inventory.{json,md}`. Unresolved routine: production 3/67, staging 2/65 (ghi trong inventory).
- Dynamic: `tools/writer_matrix.py` → `runs/writer-audit/writer-matrix.md`. Nội dung: privilege, column UPDATE, trigger, write policy, definer writer và FK cascade sau FORWARD.
- Kết luận:
  - Mọi direct write vào v118/tendoo bị fence + write_guard_v2 (row trigger + TRUNCATE guard) chặn.
  - Epoch profiles được cc1/04 bảo vệ.
  - Envelope, challenge và fence chỉ ghi được qua definer function.
- Bypass còn lại:
  - Cascade auth.users (theo thiết kế).
  - Superuser replica mode hoặc DISABLE TRIGGER. Không API role nào chạm tới được.
- Legacy REST writer còn trong client: Web `docs/mst-sync.js` và Add-on `mst-sync.js` POST/DELETE v118/tendoo. Sau upgrade chúng bị từ chối (fail-closed). CW1 cần gỡ hoặc chuyển sang RPC.
- Drift có từ trước: điều kiện Trial staging ≠ production (staging không kiểm first_user_id/claims). Không sửa trong lần này.

### RED-SEC-V211 (staging, CRITICAL)

- Lỗi: `public.autotax_admin_hard_delete_v211(p_actor,…)` tin `p_actor` do client gửi. Trên ACL staging, hàm này có EXECUTE cho PUBLIC/anon/authenticated.
- Hệ quả: anon/authenticated giả p_actor là admin và xoá vĩnh viễn nạn nhân.
- Production từ chối lời gọi này.
- Nguyên nhân gốc: web migration `098a_prod_admin_dependency_cutover.sql` thiếu REVOKE.
- Tái hiện: `tools/repro_v211.py` + `tools/repro-v211-stubs.sql` → `runs/red-v211/repro-v211.log`, 16/16.
- Fix review-only: `patches/sql/staging-v211-hard-delete-acl.sql`.
  - Có preimage guard md5 b16b8756…
  - REVOKE public/anon/authenticated, GRANT service_role, kèm postimage check.
  - Sau fix: anon/authenticated bị từ chối; service_role (đường Edge admin) vẫn chạy preview.
- **Chưa áp lên staging.** Cần A8 duyệt và người có quyền thực hiện.
- v209/v206 PUBLIC-exec nhưng có kiểm auth.uid, nên an toàn.

## I.2 Trial (41/41)

`tools/trial_tests.py` + `tools/trial-stubs.sql` → `runs/trial-r1/trial-results.json`.

## I.3 Ceremony store (cc1/05)

- `patches/sql/05-vault-ceremony-store.sql` và `05-vault-ceremony-store-rollback.sql`.
- Role `autotax_vault_ceremony` (nologin, noinherit, nobypassrls).
- Bảng `mst_vault_device_credentials_v1` và `mst_vault_ceremony_tickets_v1`: RLS bật, revoke all.
- RPC `autotax_vault_ceremony_v1(op,args)`: SECURITY DEFINER, search_path ''.
- Ops: pendingBinding, trustedCredentials, credential, issue, read, consumeAuthorized.
  - Kiểm binding tuple theo broker challenge, sha256(public_key) và advisory lock mst-vault.
  - Kiểm session AAL2 còn sống và epoch hiện tại.
  - Ticket TTL ≤ 46 s, tối đa 4 ticket/owner.
  - consumeAuthorized là one-shot: xoá ticket trước, kiểm lại toàn bộ, rồi CAS counter.
- Test: `tools/ceremony_tests.py` + `tools/ceremony-issuer-it.mjs` → `runs/ceremony-r1/`, 104/104.
  - IT chạy đúng `createTrustedGrantIssuer` của CW1 (cd2870ca) trên store SQL.
  - Chữ ký WebAuthn nằm ở stub verifyAssertion (ADAPTED; @simplewebauthn thuộc CW1).
- **Hardening note cho CW1 (IT5b):**
  - Issuer từ chối counter không tăng *trước* consumeAuthorized, nên ticket không bị đốt và sống tới hết hạn (≤ 45 s).
  - Đề xuất: issuer gọi consume/burn ticket khi verify thất bại.

## I.4 CW1 broker test (39/39)

- Harness CW1 t3 byte-identical (sha256 trong `runs/cw1-broker-*/cw1-broker-summary.json`).
- `tools/run_cw1_broker.py` chạy 3 preimage: cw1-upstream, cc1-production, cc1-staging.
- r1 = 0/13 ×3, log giữ nguyên. Hai nguyên nhân:
  - psql trên Windows trả CRLF → `crlf-shim.mjs`.
  - Sandbox vm của t3 thiếu AbortController, mà cd2870ca cần → `vm-abort-shim.mjs`.
- r2 = 13/13 ×3.
- Đối chứng: Web 5c9b88bc không cần vm-shim, đạt 39/39 (`runs/cw1-broker-5c9b`).
- **QA-RED cho CW1:** harness t3 chưa được chạy lại trên cd2870ca. Sandbox cần inject AbortController/AbortSignal/DOMException.

## I.5 266/266

- `runs/final-cc1-candidate-r3`: 257 PASS + 1 FAIL. Scenario staging-concurrency crash vì bind port 55610 bị Permission denied (dải ephemeral Windows; hạ tầng, không phải SQL).
- Rerun `runs/final-cc1-candidate-r3-rerun-staging-concurrency`: 9/9 → tổng 266/266.
- Rollback schema diff chỉ còn `acl_narrowed_retained`: ACL thu hẹp được giữ có chủ ý.

## II. Review độc lập CW1 (source + test tự chạy)

- **PASS (RAW, chạy độc lập):**
  - Add-on `transport.test.cjs` 5/5 (`runs/cw1-review/transport.tap`).
  - `scoped-identity` 1/1.
- **Add-on transport (đọc source):**
  - Kiểm sender theo origin, tab, documentId và URL: đúng.
  - externally_connectable chỉ `https://tracuuhoadon.top/*`.
  - File P0 auth không đổi; delta chỉ là bump version.
- **RED gating (CW1 sở hữu, CC1 không sửa shared source):**
  - `docs/index.html` và `docs/lite/index.html` có `<meta name="autotax-vault-device-proof" content="webauthn-v1">`.
  - README nói trang production bỏ meta này, nhưng `build.mjs` không strip. Bản dist build một phần cũng còn meta.
  - Hiện fail-closed, vì Worker trả 404 khi thiếu `AUTOTAX_VAULT_CEREMONY_STORE`. Vẫn phải sửa trước release.
  - Ca tái hiện: `grep autotax-vault-device-proof docs/index.html docs/lite/index.html` trên cd2870ca.
- **QA-RED:** harness broker t3 với cd2870ca (xem I.4).
- **Hardening:** IT5b (xem I.3).
- **BLOCKED (không được tải/cài gì khi chưa có phép):**
  - `webauthn.test.mjs` cần npm @simplewebauthn/server.
  - `browser-recovery.mjs` cần Playwright + Chromium.
  - Web production build dừng ở `npm pack tesseract.js@5.1.1` (spawnSync npm/network) → `runs/cw1-review/web-build-production.log`.
  - MV3 thật: máy không có Chrome/Edge. Policy chỉ đặt ExtensionManifestV2Availability=2, không chặn gì. Cài trình duyệt cần download, nên cần phép.

## III. A6 legal — rebase theo intent

- **Nguồn:**
  - ZIP A6 e09fba4a…
  - Patch gốc: web-legal ae840151…, addon-legal 06e60da5…
  - Replay đúng parent: Web 5dd84f41 (tree fc69d993 = A6) và Add-on c3cb35be (tree c2b6ff46 = A6).
- **Web → cd2870ca:** commit `1e0e57d573b9cdba3ef24de488e9bf8acffbae29`, tree `6a088453…`, branch local `cc1/a6-rebased-cd2870ca`.
  - 4 conflict được giải theo intent bằng `tools/a6_resolve_web.py`: lấy phía CW1, rồi áp lại token A6.
  - login/signin HTML: giữ mst-vault-v2/mst-sync `20261205-auto-vault1` của CW1, cộng signin-auth `20261205-a6legal1` của A6.
  - `sw.js`: v319 → `v320-20261205-a6legal1`.
  - `lite/sw.js`: v311 → `v312-20261205-a6legal1`.
  - Precache thêm `legal-checkout-v1.js`; account-modal và signin-auth dùng a6legal1.
  - Thay đổi phía CW1 được giữ nguyên: device-proof asset đã gỡ, lite bypass /vault-proof/, team3-cloud1.
- **Add-on → 51429508:** commit `6e09261e683589456a8f00260fba790ee04c0ac9`, tree `f0bec3ae…`. 3-way sạch.
- **So intent** (`runs/a6-rebase/a6-intent-compare.txt`): 26/28 file web và 4/4 file add-on có dòng thay đổi IDENTICAL với diff A6. Chỉ `sw.js` và `lite/sw.js` là ADAPTED (tên cache).
- **Patch:** `patches/a6-rebased/*.diff|*.patch`. apply-check, post-tree khớp commit và reverse-check đều 0 (`runs/a6-rebase/apply-checks.txt`).
- **Test A6 trên bản rebased (và bản gốc để đối chứng):**
  - `test-legal.cjs` 22/22 (RAW).
  - `test-signup.cjs` 12/12. ADAPTED: chỉ thay path `/tmp/a6legal/web-r15` bằng env.
- **SQL prototype A6:** README A6 ghi "tests NOT_RUN", nên đây là lần chạy đầu tiên (`tools/a6_sql_tests.py`).
  - unit (setup+core+tests): PASS, RAW.
  - integration (…+integration-fixture+checkout+integration-tests): "12 grouped integration cases passed", RAW.
  - production-body RAW: FAIL vì fixture thiếu schema `extensions` (pgcrypto), không phải lỗi logic.
  - production-body ADAPTED (thêm `create schema extensions; create extension pgcrypto with schema extensions;`): "15 grouped production-body cases passed". **QA-YELLOW cho A6/CW1:** thêm 2 dòng này vào fixture.
- **Gate còn mở (không release được):**
  - Không có server-side legal SQL ở dạng migration; quote/confirm RPC mới chỉ là prototype.
  - `legal-checkout-v1.js` không có legacy mutation fallback ("no legacy mutation fallback"). Deploy Web A6 khi chưa có backend sẽ làm checkout fail-closed.
  - Add-on 517bb0df `tendoo-checkout-v126.js` vẫn gọi Edge checkout cũ. Cần cutover cặp đôi với CW1/A3.
  - Policy text vẫn là bản nháp noindex. Thông tin liên hệ vận hành trong trang chính sách lấy từ nguồn A6, không phải dữ liệu khách.

## Không làm / tuân thủ

- Không chạm shared source CW1. Mọi file mới nằm trong `tools/`, `patches/` và `runs/` của thư mục này.
- Không SQL live, không merge main, không deploy, không migration live.
- Không triển khai PIN kho MST (A4 thiết kế riêng).
- Không tạo session hay scheduled task.
- Không chia sẻ credential, không nâng IAM/ACL, không bypass managed policy.
- Commit evidence chỉ push nhánh dev `evidence/cc1-a4-pg17-20261205`; workflow AI Memory không có trigger push cho nhánh này.

PUBLISHED_FOR_CW1 — CC1 không tuyên bố ACK của CW1/A8.
