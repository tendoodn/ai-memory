# SESSION RECOVERY · CW1 · 05/12/2026

Khôi phục từ `TREES.tsv`. Cần đúng Git parent từ handoff `5a7e906ec1975594be80e87231195aab569db1be` và packager base `517bb0df5ccbec333bdb17c1c892dc2c6da50b4d`. Chạy `sha256sum -c SHA256SUMS`, `git bundle verify` trên repo đúng nền, rồi fetch ref `refs/heads/review/cw1-p1p2-worker-{web,addon,packager}` từ bundle tương ứng. Có thể apply cumulative patch trên parent hoặc fetch bundle. Mỗi cây dùng một cách. Đối chiếu cây cuối trước mọi kiểm thử.

Giải nén `qa-evidence.tar.gz` ở thư mục có worktree `web`, `addon`, `packager`. Ba fixture thư mục con A4 và A7 đã dùng các file tích hợp cùng mẫu thử lịch sử; xem raw log để phân biệt thực và mô phỏng.

- Web build `cd web && node cloudflare/pages/build.mjs --mode=production && node --test cloudflare/pages/build.test.mjs`. Tùy chọn mode chỉ dùng để tạo static output cục bộ.
- Browser `python3 qa/browser-pdf.py` dùng Chromium, Playwright, reportlab và Web build local. Chạy `python3 qa/vault/browser-login.py --variant after --docs web/docs` và `python3 qa/vault/cache-browser.py --variant after --docs web/docs --baseline <exact-parent-docs>`. Không đổi chính sách Chrome để chạy MV3.
- PostgreSQL `qa/run-trial.sh` và `qa/vault/exact-rpc/run-exact.sh broker` dùng PostgreSQL 17 cô lập, truyền thư mục runtime qua `PG17_DEB_ROOT`. Script dùng Unix socket trong lab riêng. Không truyền biến kết nối target.
- workerd cài local dưới `input/worker-runtime` bằng lockfile trong QA archive hoặc cấu hình `WORKERD_NPM_ROOT` trỏ đúng thư mục node_modules của workerd 1.20261202.1. Chạy `qa/worker/run.sh`. Mọi khóa dùng trong test được sinh cho fixture.
- Packager `python3 packager/tools/local-packager/packager.py --source addon --out packager-check --mode check`.
- Vendor `qa/vendor-verify.py` dùng tarball npm được đối chiếu dist integrity trong log. Lấy `pdfjs-dist@4.6.82` và `qrcode-terminal@0.12.0`, giữ file tarball ở `input/vendor/{pdf,qr}.tgz` và giải nén lần lượt vào `input/vendor/{pdf,qr}`.

Migration và rollback Worker xem `web/cloudflare/vault-key-service/README.md`. Root/Lite rollback test giữ localStorage và source đã xác minh. SQL Trial forward/rollback trong `web/supabase/trial-default-mode/{staging,production}` chỉ thay định nghĩa hàm trên đúng fingerprint. Rollback giữ các grant đã phát sinh. Không khôi phục SQL bằng cách xóa dữ liệu hoặc bỏ fence sau khi có dữ liệu mới; giữ đủ KEK để đọc envelope đã nâng. Không triển khai chính sách fail-open cho route xác thực.

Điểm tiếp tục là xác minh issuer/AAL2 và scoped JWT cùng A2/A8, rồi A3 kiểm thử trên thiết bị thật. Giữ mở kho dự phòng, giữ P0 Auth, PDF HARD LOCK và TEST-NO-GO.
