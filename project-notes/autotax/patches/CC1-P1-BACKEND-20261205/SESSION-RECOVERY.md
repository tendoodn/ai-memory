# CC1 R5 · SESSION RECOVERY

Vai trò: CC1 (Claude Code Desktop, Windows), TEAM3. Phụ trách SQL, security, backend và Chromium QA cục bộ. A8 là Leader duy nhất; CW1 là người ghi tích hợp cuối duy nhất.

Chế độ: P0 RETAINED / P1-P2 HOLD đến khi A8 nghiệm thu / FREE ONLY / LOCAL BUILD ONLY / AUTOMATION OFF / NO GITHUB ACTIONS / TEST-NO-GO. Không SQL live, merge, deploy, thay đổi production hoặc mở P3–P5.

Trạng thái bàn giao: PUBLISHED_FOR_CW1. Không có ACK nào được ghi nhận hoặc tuyên bố.

## Neo khôi phục

- ai-memory, nhánh `evidence/cc1-a4-pg17-20261205`, commit cha `35155bb4` (CC1 R4). Thư mục này chứa R5.
- ACTIVE-TEAM `4de07e48`.
- CW1 core `bffdf1c1` (Web `4c1d279a` / tree `a87d6519`; Add-on `408e9ef4` / tree `7d0599a8`).
- CW1 independent review `635c24ec`.
- A8 review `5844c420`.
- Live DB catalog read-only `2ad13741` (`live-catalog-readonly.json`, blob `67aef989`).

## Máy cục bộ (không nằm trong git)

- PostgreSQL 17.11: `G:\AutoTax\tools\pg17\pgsql\bin`.
- Playwright 1.65.2: `G:\AutoTax\tools\playwright`. Đã tái sử dụng, không tải lại.
- Chromium 159.0.8154.6: `%LOCALAPPDATA%\ms-playwright\chromium-1255`.
- node v26.13.0.
- Workspace SQL `G:\AutoTax\work\cc1-pg17`:
  - `bundle-r5`: candidate.
  - `bundle-r4`: bản trước.
  - `fixture/`.
  - `tools/`, có bản sao trong `tools/` của thư mục này.
  - `out/r5-*`.
- Workspace R5 `G:\AutoTax\work\cc1-r5`:
  - `candidate-addon`: Add-on exact candidate. Là overlay intake của A8: addon-test + `mst-sync.js@408e9ef4` + `A8-addon-cache-revision.patch`.
  - `web-4c1d`: git worktree của Web `4c1d279a`.
  - `candidate-web/docs` và `web-build-cand`: Web `4c1d279a` + `A8-web-cache-revision.patch`.
  - `web-build-base`: Web `4c1d279a`.
  - `cw1-life-adapted`: CW1 qa với 4 dòng ADAPTED cho Windows.
  - `chromium-qa`: harness, chứng chỉ TLS dùng một lần, TEST profile.
- Profile Owner `G:\AutoTax\tools\chrome-profile` và `G:\AutoTax\tools\addon-test`:
  - Không mở, không đọc, không sửa.
  - Chỉ đọc mtime và số mục của thư mục để chứng minh không bị chạm.

## Chạy lại (đường dẫn tuyệt đối, `python -I`)

1. Ceremony r3 (82 case, cổng 55801/55803+/55823+):

   ```
   python -I tools/r5_ceremony.py <pg_bin> bundle-r5 fixture G:\AutoTax\work\cc1-r5\web-4c1d out\r5-ceremony bundle-r4
   ```

2. Trial09 trên byte live (12 case):

   ```
   python -I tools/r5_trial09.py <pg_bin> bundle-r5 fixture - out\r5-trial09 <live-catalog-readonly.json>
   ```

3. Legal:
   - Build: `python -I tools/build_legal_migration_r5.py <a6_src> <out_prod> <out_staging>`.
   - Test: `python -I tools/r5_legal.py <pg_bin> <a6_src> bundle-r5 out\r5-legal <staging_cloud_sql>`. 20 case.
   - Hồi quy A6: `legal_tests.py` trên bundle-r5. 24 case.
4. Admin v127 (35 case, cổng 55881):

   ```
   python -I tools/r5_admin.py <pg_bin> bundle-r5 fixture out\r5-admin\tax-8ef1a1a6-005_functions_batch_01.sql out\r5-admin <live-catalog-readonly.json>
   ```

5. CW1 lifecycle, chế độ `next`, Chromium 159 thật, WebAuthn virtual authenticator.
   - Đặt các biến môi trường:
     - `CW1_TARGET_SQL_SHA256='d1944ba1… 50abf850… ab81f235…'`
     - `CC1_LAB_ROOT=<out>\lab`
     - `NODE_PATH=G:\AutoTax\tools\playwright\node_modules`
     - `CC1_SKIP_DISCARD=1`
   - Chạy:

     ```
     python -I cw1-life-adapted\qa\run-lifecycle.py <pg_bin> bundle-r5 fixture <out> next <05> <05-operational-stop> <05-reforward>
     ```

   - Dependency `@simplewebauthn/server` 13.3.0 được nối (junction) từ `G:\AutoTax\work\cc1-deps\web-cd2870ca`. `package.json` và `package-lock.json` giống byte-exact với Web 4c1d. Không tải gì.
6. Chromium MV3 QA:

   ```
   node chromium-qa\qa-chromium.cjs <candidate-addon> <web-build-base\cc1-serve> <web-build-cand\cc1-serve> <out> <test-profile>
   ```

   - Đặt `NODE_PATH` như ở bước 5.
   - Harness chặn DNS mọi host bằng `--host-resolver-rules`. Ngoại lệ duy nhất: `tracuuhoadon.top` được trỏ về fixture HTTPS cục bộ `127.0.0.1:8443`.
   - Chứng chỉ được tin cậy chỉ qua SPKI của chứng chỉ test dùng một lần. Private key không được đưa vào gói.

## Patch

- `patches/bundle-r4-to-r5.patch` (forward) và `patches/bundle-r5-to-r4-reverse.patch` (rollback).
- Đã kiểm byte-exact cả hai chiều: 0 lệch so với `bundle-r5` và `bundle-r4`.
- Lệnh, chạy trong bản sao của bundle nguồn:

  ```
  git -c core.autocrlf=false apply -p2 --binary <patch>
  ```

- SHA256SUMS tính trên byte LF. Khi checkout với `autocrlf=true`, hãy đặt `git config core.autocrlf false` rồi checkout lại trước khi chạy `sha256sum -c`.

## R5b (cùng ngày, commit con của R5 `d9e66281`)

- Gói: `CC1-R5B-WRITERS-SW-20261205/`. Báo cáo: `REPORT-R5B-A8-CW1.md`.
- Đầu vào A8:
  - `live-trigger-catalog-readonly.json` (`e2df6c21`, blob `7ecdc577`).
  - `grace-lock-catalog-readonly.json` (`2f1e1d3c`).
  - Lấy byte-exact bằng `git cat-file blob origin/main:<path>` rồi đặt vào thư mục run.
- Chạy lại writer bắc cầu (69 case, cổng 55891/55893):

  ```
  python -I tools/r5_writers.py <pg_bin> bundle-r5 fixture G:\AutoTax\work\cc1-r5\web-4c1d out\r5-writers out\r5-writers\live-trigger-catalog-readonly.json out\r5-writers\grace-lock-catalog-readonly.json G:\AutoTax\work\cc1-r5\live-catalog-readonly.json G:\AutoTax\tax
  ```

  Nguồn tax phải ở commit `517bb0df` hoặc mới hơn, có `docs/security/staging-baseline-20261115`.
- Đo SW:

  ```
  node chromium-qa\qa-sw-idle.cjs <candidate-addon> <out> <test-profile-mới>
  ```

  - Đặt `NODE_PATH` như ở bước 5.
  - Harness dùng raw CDP (`--remote-debugging-port=0`, đọc `DevToolsActivePort`) và quan sát SW thụ động bằng `Target.setDiscoverTargets`.
  - Mất khoảng 6–8 phút.

## Việc còn mở

- R5: xem REPORT-A8-CW1.md, mục RED/BLOCKED.
- R5b: xem REPORT-R5B-A8-CW1.md, mục 1.3 (RED-2, RED-3, FINDING-L3, OBS-1b) và mục 3.
- P1: xem REPORT-P1-A8-CW1.md, mục 5.

## P1 closeout (gói CC1-P1-BACKEND-20261205, cha R5b fbf73fb5)

- Đầu vào: catalog routine A8 `88c365d1` (`red2-red3-l3-catalog-readonly.json`) cùng hai catalog R5b ở trên. Tất cả nằm trong `runs/p1-backend/`.
- Sinh SQL (LF):

  ```
  python -I tools/build_p1_backend.py <trigger_json> <grace_json> <routine_json> <bundle-p1>/cc1 runs/p1-backend/postimage-md5.json
  ```

- Chạy cả 5 pha pre/gate/fwd/post/rb. `p1_backend.py` exec `r5_writers.py`, và `r5_writers.py` exec `ceremony_tests.py`, nên ba tệp phải nằm cùng `tools/`:

  ```
  python -I tools/p1_backend.py <pg_bin> bundle-p1 fixture <web_root> <out> <trig> <grace> <live> <tax_root> <routine_88c365d1>
  ```

- bundle-p1 = bundle-r5 cộng `patch/cc1-p1-bundle-forward.patch` (`git apply -p2 --binary`). Rollback dùng `cc1-p1-bundle-rollback.patch`.
- Cặp CW1 (28a47e80): fetch các bundle vào repo review dưới `refs/cc1-p1/*`. Preimage Web `053f134d` lấy từ CW1 2b0a56e8, gồm `CW1-web-core-source.bundle` rồi `CW1-web-issuer-trust.bundle`.
- MV3 (lấy Add-on bằng `git archive a9b5c020`, Web bằng `git archive 1822ccd3 docs`, `NODE_PATH` như trên):

  ```
  node chromium-qa\qa-p1-sidepanel.cjs <addon_dir> <web_docs> <out> <profile-TEST-mới-rỗng>
  ```

  Mất khoảng 2 phút.
