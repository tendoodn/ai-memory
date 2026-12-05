# SESSION RECOVERY · CW1 TEAM3

Dùng `TREES.tsv` và `SHA256SUMS`. Cần parent Web/Add-on từ `eb61437fdcac4c0eb87cbbee11b48078c2187c32`. Với mỗi cây, dùng đúng một cách là fetch Git bundle ref `refs/heads/review/cw1-team3-{web,addon}` hoặc apply patch trên parent. So lại exact tree. Packager lấy bundle và patch từ cùng evidence ban đầu, phiên TEAM3 chỉ chạy check-only trên nguồn đã pin. Giữ SQL/pháp lý CC1 ở cây biệt lập cho đến khi có review.

Giải nén `qa-evidence.tar.gz` cạnh các cây `web`, `addon` và `packager`. Các script dưới đây chỉ phục vụ kiểm thử cục bộ.

- Web gate chạy `node --test cloudflare/pages/{build,pdf-source,cloud-xml-web,release-v1301}.test.mjs` trong `web`. Build static cục bộ bằng `node cloudflare/pages/build.mjs --mode=production`. Cloud real vẫn cần mạng thử nghiệm được phép.
- Chromium chạy `python3 qa/vault/cache-browser.py --variant after --docs web/docs --baseline <previous-exact-web-docs>`. Chạy `python3 qa/browser-pdf.py` sau build, dùng Chromium, Playwright và reportlab. Các tài khoản và XML/PDF trong fixture đều giả lập. Paired Auth chạy `qa/vault/paired-relay.py --variant after --relay` với biến `CW1_PAIR_DOCS`, `CW1_PAIR_BACKGROUND`, `CW1_PAIR_CONTENT` trỏ đúng file ở cây ứng viên. Chính sách MV3 vẫn áp dụng.
- `npm ci --ignore-scripts` trong `web/cloudflare/vault-key-service`, rồi `node --test test/*.test.mjs`. workerd dưới `qa/worker/run.sh` nhận `WORKERD_NPM_ROOT` trỏ đến node_modules có workerd 1.20261202.1 và `ESBUILD` đến esbuild 0.25.12.
- `PG17_DEB_ROOT=<runtime đã xác minh> qa/vault/exact-rpc/run-exact.sh broker` dùng socket riêng và cluster tạm, dựa trên runtime Debian amd64 đã bàn giao CC1. Script tạo DB từ fixture đúng của CW1, riêng với SQL CC1. PostgreSQL smoke base từ `dd94c26e`.
- Packager dùng `python3 packager/tools/local-packager/packager.py --source addon --out packager-check --mode check`.

Rollback nguồn bằng đúng parent và reload cache namespace. Rollback Vault giữ đầy đủ read KEK nếu có envelope đã đổi version. Chỉ xem xét rollback SQL sau khi CC1 cung cấp migration và bằng chứng đúng target. Giữ toàn bộ log lịch sử và prior RED/VETO. Nhánh evidence cho phép phục hồi dữ liệu kiểm thử, không cấp quyền deploy.
