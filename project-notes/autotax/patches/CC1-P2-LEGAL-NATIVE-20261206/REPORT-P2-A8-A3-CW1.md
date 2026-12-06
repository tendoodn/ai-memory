# REPORT A8 + A3 + CW1 (+A2/A4/A5/A6/A7) — CC1 P2 + LEGAL NATIVE ENVIRONMENT (2026-12-06)

- Lệnh: A8 `638e3a31ee3f1277081cd5f74355509dd3c4aa01`.
- Handoff CW1 `c7c8b80d0e93716306269ac3ecc297d233111562`.
- Vai trò: CC1 là lane môi trường/QA. A3 giữ VETO, A8 điều phối, CW1 là writer tích hợp duy nhất.
- Giới hạn: không sửa nguồn CW1, không SQL live, staging, deploy, merge hay Automation/GitHub Actions. Không dùng dữ liệu Tax, khách hàng hay tài khoản thật. Không tự nhận ACK.

Nhãn dùng trong báo cáo:
- RAW: chạy đúng harness gốc.
- ADAPTED: chỉ đổi đường dẫn, runtime hoặc fixture, có ghi rõ.
- NATIVE-BROWSER: Chromium thật.
- SYNTHETIC: dữ liệu hoặc thiết bị giả lập.
- BLOCKED / NOT_RUN.

Runtime:
- Windows 11 Pro 24H2 (10.0.26100).
- PostgreSQL 17 (`G:\AutoTax\tools\pg17`), cụm `initdb` mới, chỉ nghe 127.0.0.1, hủy sau mỗi lần chạy.
- Chromium 159.0.8154.6 (Chrome for Testing, Playwright chromium-1255); Python Playwright 1.64.1; Node 26.13.0; npm 11.20.0.
- Không có cờ bypass chính sách hay insecure-origin.

## 1. Custody đầu vào (byte thực tế, tính lại tại máy CC1)

| Đầu vào | SHA256 | Kết quả |
|---|---|---|
| A6 `A6-P2-LEGAL-CONSENT-PAYMENT-EVIDENCE-20261206.zip` | `54207491a97539c6b3d8254bfc62e06d14b9cd220dbbc8ce6387f0fe6064a93f` | Khớp, SHA256SUMS bên trong OK |
| A1 `AutoTax_A1_P2_Legal_UI_TEST_Evidence_20261206.zip`, 2.194.550 B (Drive `1hQ4xR7tH…`) | `9dc346cfdea3ff45d5d70919c7b134be85d1d9e4bedbec71b3ba1a9d2d98fa6b` | Khớp A1, CRC OK, 93/93 SHA bên trong |
| CW1 `AutoTax_P2_A1_A6_CW1_CC1_Handoff_TEST.zip`, 89.850 B | `c77e7a508e4f5814112ec713f23e943618f276ec8ef019c3f46874eb7788ebad` | Khớp `c7c8b80d`, 10/10 SHA bên trong |
| CW1 `AutoTax_P2_UI_Exact_Candidate_TEST_Evidence.zip`, 138.244 B | `7c1b2f795c28996fc7791307f16b5e9e86cc8ca2e4cec5d18fba4387e40dbe40` | 4/4 SHA bên trong |
| Legal08 forward (R5 08 + CW1 `58834865` + A8 ba-hash `382a6ac7`, LF) | `999ce8956cf67c19c8186c51d4cff413cca7cf4fa89087ab75b44e2eb4ed8010` | Khớp số CW1 `forward.sql` |
| A6 `history-review.sql` / `history-rollback.sql` | `52b9b700…` / `14d76467…` | Bản trong ZIP CW1 giống hệt bản A6 |
| Legal08 disable (CC1 R5, = CW1 `review/disable.sql` blob `2e7036b3`) | `895ed98e…` | Dùng nguyên bản |

## 2. A6 — SQL lịch sử biên nhận trên PG17 cô lập: 24/25 (1 FINDING có đề xuất sửa)

Harness `tools/a6_history_tests.py` chạy đúng `history-test-plan.md` của A6.
- Thứ tự: Legal08 999ce895 (inert) → policy cũ/mới tổng hợp → 23 biên nhận của A (5 cái cùng timestamp) → 3 biên nhận của B cùng timestamp → A6 `history-review.sql` nguyên bản.
- Dùng fixture A6 với các dòng seed ba-hash đã được CW1 điều chỉnh (ADAPTED, như R5).
- SQL A6 không bị sửa. Log `runs/a6-history/a6-history.log`.

| Ca | Kết quả |
|---|---|
| H0 apply nguyên bản trong một transaction | PASS |
| H1 ACL | PASS. Chỉ `authenticated` có EXECUTE; PUBLIC, anon và service_role không có. Private là SECURITY DEFINER, public là INVOKER. Cả hai `search_path=''`. |
| H2–H4 phân trang keyset | PASS. Trang 1 đúng 20 dòng theo (accepted_at desc, id desc). Trang 2 đúng 3 dòng còn lại, không trùng, không hụt. Cursor đặt giữa nhóm 5 timestamp trùng vẫn nối đúng. |
| H5–H6 cursor | PASS. Cursor nửa vời trả `legal_history_cursor_invalid`. UUID sai định dạng bị parser từ chối. |
| H7 cross-owner | PASS. Dùng id biên nhận của B làm cursor cũng không lộ dòng nào của B. B chỉ thấy 3 dòng của mình. |
| H8–H9 nội dung | PASS. Biên nhận cũ giữ nguyên version và đủ ba hash gốc, kèm thời gian server. Response chỉ có 10 trường; không có owner_id, offer, bank hay credential (chuỗi bank tổng hợp không lọt ra). |
| H10–H12 phân quyền | PASS. Session hết hạn, đã xóa, thiếu, hoặc của owner khác: `legal_session_required`. anon và service_role: permission denied. Đọc trực tiếp bảng: permission denied. Gọi hàm private bằng role được grant vẫn chỉ thấy dữ liệu của chính owner. |
| H13 chỉ đọc | PASS. Không có tuple ghi nào trong transaction. |
| H14a disable giữ biên nhận | PASS |
| **H14b sau Legal08 disable, owner vẫn đọc được lịch sử của mình** | **FAIL (FINDING F-HIST-1)** |
| H15 xóa tài khoản chỉ cascade biên nhận của tài khoản đó | PASS |
| H16 rollback A6 | PASS. Chỉ xóa 2 hàm; md5 toàn bộ biên nhận không đổi. |
| H17 forward lại sau rollback | PASS. Forward lần hai bị từ chối (hàm đã tồn tại). |

**F-HIST-1 (A6 + CC1 + CW1):**
- Nguyên nhân: `08-legal-consent-backend-disable.sql` revoke `USAGE` trên schema `autotax_legal_api_private` của `authenticated`.
- Hậu quả: wrapper public (INVOKER) không còn gọi được `receipt_history`, lỗi "permission denied for schema autotax_legal_api_private".
- Điều này trái plan A6 ("disable preserves owner history"). Dữ liệu không mất, nhưng owner mất quyền xem.
- Lỗi chỉ xuất hiện khi kết hợp với file disable của CC1, nên không phải lỗi của SQL A6.

**Đề xuất CC1 (chỉ file CC1, không sửa nguồn CW1):** `proposal/08-legal-consent-backend-disable.HISTORY.sql`.
- SHA `cb93805e…`, patch `proposal/08-disable-keep-history-usage.patch` `7e57113d…`.
- Nội dung: chỉ revoke USAGE khi `public.autotax_legal_receipt_history_v1` chưa tồn tại. Mọi revoke EXECUTE khác giữ nguyên.

Biến thể chạy trên cụm mới: **6/6 PASS**.

| Ca | Kết quả |
|---|---|
| V1 | Guard postimage của chính file disable vẫn PASS; policy tắt; `policy_current` null |
| V2 | A đọc 2 dòng, B đọc 1 dòng |
| V3 | `authenticated` chỉ còn EXECUTE trên 2 hàm history và `policy_current`; quote, confirm, pending và `session_owner` đều bị từ chối |
| V4–V5 | Đối chứng âm: quote và pending vẫn denied; anon và session hết hạn vẫn bị chặn |
| V6 | Rollback history sau disable giữ biên nhận |

Lưu ý cho A3: sau V6, USAGE của schema vẫn còn nhưng không có hàm nào còn EXECUTE (vô hại). Nếu muốn sạch tuyệt đối, rollback history có thể revoke USAGE khi policy đã tắt. Việc chọn sửa ở disable (CC1) hay ở thiết kế A6 do A3/A8 quyết.

## 3. A6 — hai ca trình duyệt bị BLOCKED: nay 26/26 PASS (ADAPTED, NATIVE-BROWSER)

**Đầu vào byte-exact**, kiểm bằng git blob và SHA256:
- `legal-checkout-v1.js`: blob `fb39dab2`, SHA `9fec5622…`. Trùng hash controller A6 công bố; Web và Add-on giống hệt.
- `legal-presentation-v1.js` / `.css`: SHA `6a60f463…` / `f5a66750…`. Lấy từ A1 postimage; bản Web của A1 giống hệt bản Add-on trong patch A6 (blob `7d8ace07` / `c500ba32`).
- Ba trang chính sách: đúng A1 `post_sha256`.
  - Terms `a284cc32…`
  - Privacy `5a1c9f7f…`
  - Payment `a148946d…`

  Patch A6 không chạm tới ba trang này. Ba hash nội dung được nhúng (`c91828e7…` / `c5146200…` / `40d15057…`) khớp A1/CW1.

**Harness:** `tools/browser-legal-cc1.py` là bản A6 `browser-legal.py` (`0a1fb645…`) với đúng 4 thay đổi, xem `tools/browser-legal-cc1.diff`:
1. Đường dẫn root.
2. `executable_path`.
3. `read_text(utf-8)`.
4. Thay bs4 (máy không có, không tải thêm) bằng 3 phép thay `re` tương đương, mỗi phép assert đúng 1 lần, cho các metadata TEST-only: robots, `data-policy-version`, `.note`.

Assertion và chuỗi DOM giữ nguyên. Secure context là chính loopback `http://localhost:8765` mà A6 định dùng, qua `page.route` fulfill, mạng khác bị abort. Không bị `ERR_BLOCKED_BY_ADMINISTRATOR`.

**Kết quả:** 26/26 PASS (`runs/a6-browser/browser-legal-cc1.log`), gồm hai ca từng BLOCKED: "all three published body hashes and version verified in fixture" cho Web và cho Add-on. Ba hash được tính bằng WebCrypto thật trong Chromium.

**Đối chứng âm/dương** (`tools/browser-legal-negative.py`): 14/14 PASS.

| Ca | Kết quả |
|---|---|
| N0 | Tái hiện đúng nguyên nhân BLOCKED của A6: `about:blank` không secure, `crypto.subtle` undefined, verifier không xác minh được |
| P0 | Cùng bộ trang được VERIFIED trong secure loopback |
| N1 | Sửa 1 từ trong body bị từ chối |
| N2 | Sai version bị từ chối |
| N3 | Còn noindex bị từ chối |
| N4 | Note "chưa có hiệu lực" bị từ chối |
| N5 | URL phản hồi khác URL chuẩn (redirect) bị từ chối |

Mỗi ca chạy cho cả Web và Add-on.

**OBS-UX-1 (A6/A1, không phải bảo mật):** khi body bị sửa hoặc có redirect, lỗi hiển thị là thông điệp chung "Phiên hoặc thông tin giao dịch đã thay đổi. Không chuyển khoản lại." Người dùng sẽ hiểu nhầm đây là lỗi giao dịch, trong khi đúng ra là lỗi xác minh chính sách. Khi sai version hoặc noindex thì lỗi đúng là "Chưa xác minh được nội dung chính sách…".

Giới hạn: fixture là DOM cô lập theo harness A6, không phải toàn app đã build và đăng nhập (xem mục 6).

## 4. A2 — worker dependency tsyringe: tái hiện được và đã gỡ (RAW trên nguồn exact c996ed22)

**Nguồn:** `cloudflare/vault-key-service` và `supabase/functions/autotax-vault-broker-v1` của Web c996ed22 / tree 83b0b874, giữ đúng layout repo. Blob từng file nằm trong `runs/worker/worker-src-blobs.txt`. `package-lock.json` SHA `9efb7457…` pin `@simplewebauthn/server` 13.3.0 → `tsyringe` 4.10.0 (integrity sha512).
- Lưu ý: A2 dùng Web 1a478569 + adapter A2. CC1 không có cây 1a478569 nên đây là cây P1 gần nhất. Adapter A2 không động vào thư mục worker này.

| Lần chạy | Lệnh | Kết quả |
|---|---|---|
| r0 | `npm ci --offline --ignore-scripts`, cache rỗng | **Tái hiện đúng A2:** `ENOTCACHED … tsyringe-4.10.0.tgz`. Test 2 PASS + 1 FAIL (`ERR_MODULE_NOT_FOUND @simplewebauthn/server`). |
| r1 | `npm ci --ignore-scripts --registry https://registry.npmjs.org/`, dùng lockfile, integrity sha512 do npm kiểm | Cài 23 gói. **Test 5/5 PASS** (`node --test`, gồm ES256 assertion thật với các negative của SimpleWebAuthn pin và route issuer). |
| r2 | `npm ci --offline` từ cache vừa tạo | 23 gói, **5/5 PASS**. Đây là công thức cho CW1 bổ sung 23 tarball (danh sách và integrity ở `runs/worker/pinned-23-packages.txt`) vào offline cache. |
| r3 (âm) | Lockfile có integrity tsyringe sai | Fail-closed: cache theo nội dung nên `ENOTCACHED`, không cài gì. |

Nguyên nhân: offline cache dùng cho build Pages không chứa cây phụ thuộc của worker. Không cần đổi mã nguồn.

## 5. WebAuthn native trên trình duyệt thật: 11/11 PASS (NATIVE-BROWSER + SYNTHETIC-AUTHENTICATOR)

**Thiết lập** (`tools/webauthn-native.mjs`):
- Chromium 159, CDP virtual authenticator (ctap2, internal, UV). Đây không phải thiết bị vật lý.
- Origin secure loopback `http://localhost:8766`, RP `localhost`.
- `navigator.credentials.create/get` thật.
- Xác minh bằng **contract của sản phẩm** `issuer/webauthn-verifier-contract.mjs` trên `@simplewebauthn/server` 13.3.0 pin.

| Ca | Kết quả |
|---|---|
| W1 | Đăng ký ES256 có UV được verify; singleDevice, không backup |
| W2 | Assertion thật được contract chấp nhận; counter tăng |
| W3 | Replay cùng assertion bị từ chối |
| W4–W7 | Sai origin (production), sai RP, sai challenge, sai owner handle: đều bị từ chối |
| W4p | Đối chứng dương với tham số đúng |
| W8 | Trình duyệt từ chối ceremony cho rpId `tracuuhoadon.top` từ loopback (SecurityError) |
| W9 | Không có UV (cờ UV = 0) bị từ chối |
| W10 | `about:blank` không secure, không chạy được WebAuthn |

**Vẫn BLOCKED:**
- Enrollment thật, issuer, role, AMR/AAL2, KMS, recovery thiết bị mới.
- MV3 Auth, Vault/share thật.
- Adapter mới của A2 (`7fed6e8f`, chỉ có trong Library `libfile_303d02a5…`, CC1 không truy cập được).

Các ca trên cần TEST identity hoặc backend Auth thật, mà dispatch đang TEST-NO-GO.

## 6. CW1 — Chromium/MV3 native trên candidate tích hợp: BLOCKED (không có base exact)

Candidate theo CC1-HANDOFF:
- Web `34db38b897f3e81874e560bb2e1f488491676686` / tree `0105b4fd9c3faf3a63b471b66a635a09d481af88`.
- Add-on `e29064454b565dfaf1f1884392a6e32454f0fd24` / tree `aecffa9f25aad892e7cb088f4f7b228755e35d42`.

Lý do BLOCKED:
- Ba bundle là thin, cần commit cha Web `eee32741` (← `90494fcd` ← `1a478569`, tree `4721b43e`) và Add-on `4211cbd3` (tree `0a176647`).
- CC1 chỉ có byte exact của c996ed22 / f071ed25. `index-pack --fix-thin` trên các blob đó vẫn còn 9 / 29 / 4 delta không resolve được.
- So với `ADDON-PAYLOAD-SHA256SUMS` của CW1: 127/137 file trùng.
  - 6 file là delta A1/A6, có patch.
  - 4 file là metadata 1.3.1.0 (`autotax-contract.js`, `folder-picker.html`, `manifest.json`, `panel.js`), byte chỉ có trong gói metadata riêng của A8 (`7148e694…`).
  - Preimage `index.html` của A1 (`8cccf19d`) cũng khác f071ed25 (`d7af1e10`).

Kết luận: không dựng được đúng byte, nên không chạy native và không giả lập.

**Cần CW1/Owner:** một trong hai lựa chọn sau, đặt vào `G:\AutoTax\work\cc1-p2\in\`:
- Bundle đầy đủ, không có prerequisite: `git bundle create web-full.bundle cw1/p2-next-legal-20261206` và tương tự cho Add-on.
- Archive nguồn exact của Web 1a478569 và Add-on 4211cbd3.

Với Web cần thêm offline npm cache build `9a21d0cc…`. Bản trên Drive lớn hơn 10 MB nên Owner cần tải hộ như lần P1. Khi có byte, CC1 chạy ngay bằng các harness đã sẵn:
- `qa-p1-sidepanel.cjs`, `qa-addon-update.cjs`.
- cache Root/Lite/PWA của CW1.
- signup có policy inactive/active đủ ba hash.
- checkout giữ legacy khi `policy_current` trả null rõ ràng, giữ journal khi phản hồi chưa rõ.

## 7. Legal08 ba-hash: bộ CW1 replay độc lập 34/34 PASS (RAW, fixture seed ADAPTED theo CW1)

- `runs/legal08-cw1-replay/console.txt`.
- Gồm X2 "Web và Add-on cùng scope: một order; bên thứ hai nhận receipt đầu (pending_existing)". Mục A8 pending_existing trước đây NOT_RUN, nay đã có runtime.

## 8. A4 / A5 / A7: NOT_RUN

- **A4** (`be53daa0`, Trial/Refund SQL, 33/33 native của A4): ZIP `A4-HIDDEN-TRIAL-REFUND-20261206.zip` (SHA `34673d14…`) chỉ có trong Library `libfile_95635661…`, không có trên Drive, CC1 không đọc được. Cần Owner đặt ZIP vào `in\`. CC1 sẽ dựng PG17 cô lập và chạy lại độc lập.
- **A5:** hai đề xuất khác thiết kế (`36a7d7ef` và `0603f02e`), CW1 xác nhận đang chờ một hợp đồng canonical.
- **A7:** `dca84ee9` là tham chiếu Node, chưa có interface giao dịch bền. CC1 chưa có SQL tích hợp để chạy.

## 9. Rollback và an toàn

- Mọi cụm PG17 là initdb tạm, `pg_ctl stop` và xóa sau khi chạy. Không chạm production, staging hay Supabase.
- Trình duyệt dùng context/profile tạm; không đụng profile của Owner.
- npm chỉ cài trong thư mục scratch với `--ignore-scripts`. Không sửa product source.
- Đề xuất SQL nằm ở `proposal/` dưới dạng file và patch, chưa áp vào đâu.

## 10. Việc chờ

| Bên | Việc |
|---|---|
| A3 | Phân xử F-HIST-1 và đề xuất disable; OBS-UX-1 |
| CW1 | Bundle hoặc base exact cho mục 6; cập nhật offline cache theo mục 4 |
| A2 | Đưa adapter `7fed6e8f` ra kênh CC1 truy cập được |
| A4 | Đưa ZIP lên Drive |
| A5/A7 | Interface canonical |
| A8 | Điều phối |

CC1 không tự nhận ACK.

FREE ONLY / LOCAL BUILD ONLY / NO STAGING / NO LIVE SQL / AUTOMATION OFF / NO GITHUB ACTIONS / TEST-NO-GO.
