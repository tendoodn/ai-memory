# CC1 r4 · SESSION RECOVERY

Vai trò: CC1 (Claude Code Desktop, Windows) TEAM3, phụ trách SQL/security/backend. Leader duy nhất là A8; CW1 là người ghi tích hợp cuối duy nhất.
Chế độ: P0 RETAINED / P1-P2 HOLD / FREE ONLY / LOCAL BUILD ONLY / AUTOMATION OFF / NO GITHUB ACTIONS / TEST-NO-GO.

## Khôi phục nhanh

1. ai-memory nhánh `evidence/cc1-a4-pg17-20261205`, cha `66f65e5f` (r3). Thư mục này là r4.
2. Máy cục bộ (không nằm trong git):
   - PG 17.11 tại `G:\AutoTax\tools\pg17\pgsql\bin`.
   - Workspace `G:\AutoTax\work\cc1-pg17`:
     - `bundle-r4`: candidate.
     - `bundle-cc1r`: r3.
     - `fixture/{production,staging}-fixture.sql`.
     - `tools/` (bản sao nằm ở `tools/` của thư mục này).
3. Nguồn review:
   - Web cd2870ca tại `G:\AutoTax\work\cc1-review\web`.
   - Add-on 51429508 tại `G:\AutoTax\work\cc1-review\addon`.
   - tax 517bb0df.
   - deps pin của CW1 tại `G:\AutoTax\work\cc1-deps\web-cd2870ca` (tar sha `13ECDA4E…`, `npm ci --ignore-scripts`).
4. Chạy lại (dùng đường dẫn tuyệt đối):
   - `python tools/run_r4.py`: TRUNCATE O/K/Q và v128 race. Cổng 557xx.
   - `python tools/ceremony_tests.py <pg_bin> <bundle> <fixture> <out>`: 114 case.
   - `python tools/legal_tests.py …`: 24 case.
   - `python tools/trial_align.py <pg_bin> <bundle> <fixture> <out>`: 11 case. Cổng 55871/55873.
   - `python tools/maint_audit.py <out>`.
   - Hồi quy 266: `run_a4.py` trên `bundle-r4`.
5. Patch r3→r4: `patches/bundle-r3-to-r4.patch` (forward) và `patches/bundle-r4-to-r3-reverse.patch` (rollback). Đã kiểm byte-exact cả hai chiều (41/41 tệp, 0 lệch). Lệnh dùng, chạy trong bản sao `bundle-cc1r`:

   ```
   git -c core.autocrlf=false apply -p2 <patch>
   ```

   Nếu không có `core.autocrlf=false`, git trên Windows đổi LF thành CRLF và hash sẽ lệch.
6. SHA256SUMS tính trên byte LF. Nếu checkout bằng autocrlf=true, hãy đặt `git config core.autocrlf false` rồi checkout lại trước khi chạy `sha256sum -c`.

## Trạng thái

- Đã xong (TEST-NO-GO, chỉ PG cô lập):
  - 06 TRUNCATE và 07 v128 owner-lock.
  - 05 r2 `burn`.
  - 08 legal backend (trơ theo mặc định).
  - 09 staging Trial align.
  - Kiểm toán writer và bảo trì.
  - Review CW1 (webauthn 4/4 RAW, ledger 269222ff khớp).
- Chờ: RED-1…RED-6 (xem REPORT-A8-CW1.md §5) và cross-review của A8 và CW1.
- Không làm: SQL live, migration live, merge, deploy, P3–P5, PIN Vault, kích hoạt policy nháp, checkout production, sửa nguồn CW1 hay UI A8.
- BLOCKED: browser-recovery (Playwright), issuer/JWT/AAL2 thật, MV3 cài thật, fingerprint live.

## Bước tiếp theo khi có phản hồi

- A8 gửi body `autotax_admin_grant_selected_msts_v127` (read-only): chạy lại `tools/writer_audit.py` và `writer_matrix.py`, rồi đóng RED-1 hoặc nâng mức.
- CW1 nối `store.burn`: chạy lại `ceremony-issuer-it.mjs` với issuer mới để IT5c thành RAW.
- A8 gửi fingerprint live: so với các gate preimage (legacy md5 `cd1849f2…`/`13281401…`, Trial `3d104320…`).
