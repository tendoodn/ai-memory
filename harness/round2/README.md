# A3 vòng 2 — TEST/NO-GO
Không GitHub Actions, không triển khai. Đây là harness thật ở tầng transport (Add-on unpacked, Web contract + bridge nguyên byte) với Auth/Vault/DOM giả, không thay cho UI thực, server, Cloud, Tendoo, PDF.zip hoặc hồi quy Node. Không sử dụng tài khoản thật. Baseline A3 vòng 1 vẫn giữ nguyên. Các patch tham chiếu W1/A1 và W2/A2 là bản vòng 1 chưa được chấp nhận, không phải patch vòng 2 mới đang phát triển.

## Chuẩn bị khi còn mạng
1. Cài Python 3.11+, Git, Node 22; cài `python -m pip install playwright==1.51.0` và `python -m playwright install chromium` trên máy được phép. Không đổi chính sách browser. Tải thư mục `harness/round2/` và hai file `project-notes/autotax/patches/A3-R2-A1-reference.patch`, `A3-R2-A2-reference.patch` từ ai-memory đúng commit trong bàn giao. Giữ nguyên LF của file nguồn/patch; trên Windows dùng archive, tránh autocrlf. Lock có Git blob hash cố định.
2. Tải archive GitHub đúng SHA, giải nén vào `sources/web-main`, `sources/web-p0`, `sources/tax-main`, `sources/tax-unified` sao cho `docs/` hoặc `official/` nằm ngay dưới root tương ứng. Các SHA nằm trong prepare.py/locks; có thể dùng GitHub archive, không cần clone. Chỉ `official/` cho extension. Tax main đối chứng, không phát hành. Không commit source sao chép. Nếu archive thiếu, có thể dùng `--fetch-api` với GitHub API được phép và biến môi trường `GITHUB_TOKEN` (không ghi token vào log, chỉ quyền đọc). Lệnh kiểm từng Git blob bằng `git hash-object --no-filters` và kích thước; không tải lại file đã tồn tại sai hash. Nếu lỗi, tạo workspace sạch, không ghi đè dữ liệu. API có rate limit; không vượt. Khóa đầy đủ scope Web docs/shared + official/tests không đồng nghĩa full repo.
3. Chuẩn bị baseline:
```
python prepare.py --sources sources --out inputs.baseline.json
```
   Chuẩn bị cả hai patch tham chiếu trong hai bản sao local tách biệt (không ghi vào repo sản phẩm):
```
python prepare.py --sources sources --patch-dir ../path-to-patches --out inputs.patch.json
```
   Có thể thêm `--fetch-api` lúc còn mạng. Lệnh đối chiếu SHA256 patch, scope diff, trước/sau Git blob; A1 8 file match receipt, A2 content script match receipt; background A2 full after hash là kết quả tính local, không có hash full tham chiếu trong A2 receipt. Không tái sử dụng candidate output đã tồn tại. Lưu `*.prepare.json`. Hai bản sao là thử nghiệm, không merge. Patch vòng 2 mới chưa có ở đây; chỉ thay khi agent cung cấp raw patch + hash + base/scope và cập nhật lock/test mới, không gán nhãn bản cũ thành bản mới.

## Chạy offline
Tắt Wi-Fi/Ethernet/VPN/hotspot, xác minh máy không còn đường Internet. Điều này bắt buộc vì Playwright route không bảo đảm chặn request từ extension SW. Kiểm tra `chrome://policy` trên Chromium test, xác nhận được phép cài extension. Nếu policy chặn, dừng và ghi NOT_RUN; không dùng binary/profile khác để vượt policy. Chrome thương mại có thể không còn hỗ trợ cờ load-extension. Chỉ dùng Chromium Playwright được phép.
```
python audit.py
python run.py --inputs inputs.baseline.json --preflight --out baseline.results.json
python run.py --inputs inputs.baseline.json --out baseline.results.json --offline-confirmed --policy-confirmed
python run.py --inputs inputs.patch.json --out patch.results.json --offline-confirmed --policy-confirmed --diagnostics
```
`--plan-only` với inputs.baseline.plan.json/inputs.patch.plan.json xuất bảng NOT_RUN mà không cần source. 4 tổ hợp * 11 = 44 ca baseline; 9 * 11 = 99 ca khi thêm A1/A2 (55 ca bổ sung). `--diagnostics` thêm 3 ca/tổ hợp = 27 ca riêng: retry credential khi chọn cùng MST, revision Auth/MST đến muộn. Hai lỗi revision còn cần thống nhất contract A1/A2/owner. OBSERVED không phải PASS. Lỗi browser trước/chừng ca ghi ERROR (không PASS); policy chặn toàn bộ = NOT_RUN. Hồi quy Node chạy riêng, chỉ khi cả 696+567 blob được xác minh; lệnh bên dưới khi source và dependency đã chuẩn bị và máy offline. `--fetch-api` chỉ ở giai đoạn chuẩn bị, không dùng khi offline.
```
python regression.py --sources sources --log regression.log
```
Node runner lấy đúng 52 tên .test.mjs/.test.cjs/.test.js từ full lock và đặt AUTOTAX_WEB_ROOT=web-p0. So sánh danh tính FAIL với log baseline thật; không cộng số VM. Nếu thiếu bất kỳ blob/mode, NOT_RUN. Dependency phải được chuẩn bị trước; không tự cài, không đổi test. Không khẳng định full tree nếu chỉ có scoped lock.

## Đọc kết quả và giới hạn
Hai tab, 3 lần chọn MST cách nhau 1/3/8/20ms (thời gian đặt lịch, ghi pickTimes thực), stable F5, A→B hai đầu, logout/relogin hai đầu, late install giữ marker phiên Web, stale-owner phải seed MST A rồi switch B, seed B, gửi stale A qua content/runtime thật. Đếm sự kiện storage.onChanged (không đếm lệnh set no-op), từ lúc SW observer được gắn chứ không phải mọi sự kiện startup; SW restart mất đếm là lỗi. Ghi latency lần ghi MST khớp MST/owner sau pick cuối; yêu cầu cả hai tab hội tụ. Quiet 4 giây sau 1 giây chờ, loop >5 tổng Auth/MST; ca stable yêu cầu 0 lần thay đổi. ExportCredential fixture ghi số lần, MST/owner/time, không ghi mật khẩu; đây không phải xuất credential thực. Ca A/B/logout dùng runtime message thật từ extension index, không click UI. Late install là restart profile đã có session giả, không phải thao tác UI cài thật. Mock auth chỉ chấp nhận token giả; diagnostics delayed auth quan sát storage, không khẳng định refresh UI. Browser routing, timer, restart, credentials chưa được kiểm chứng thật trong sandbox. Cần nghiệm thu bổ sung UI/vault/actual session trên máy được phép. Giữ nguyên lỗi, không xóa test để PASS.
