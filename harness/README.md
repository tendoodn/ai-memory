# A3 — nghiệm thu bridge P0 độc lập — TEST/NO-GO
Không GitHub Actions, không CI, không clone bắt buộc. Dùng Chromium test của Playwright và profile mới cho từng ca. Không thay manifest, không dùng profile thật, không vượt chính sách. Đây là harness tích hợp transport/bridge thật với Supabase auth và vault giả; không thay thế nghiệm thu UI, vault mã hóa, server, Cloud hay full suite 52 file.

## 1. Chuẩn bị trên máy owner
Cài Python 3.11+ và `python -m pip install playwright==1.51.0`, `python -m playwright install chromium` khi còn mạng. Kiểm tra `chrome://policy` trên browser test; nếu policy cấm extension thì dừng, không đổi chính sách. Chrome thương mại có thể không hỗ trợ --load-extension; dùng Chromium test chính thức nếu được phép, không chọn Chrome thương mại để lách policy.

Tải source từ các link GitHub (đăng nhập nếu private), giải nén từng archive và đổi tên thư mục gốc theo `inputs.example.json`. Không cần git clone. Không tạo ZIP/CRX phát hành. Chỉ sử dụng thư mục official/ đầy đủ, giữ manifest.key nguyên vẹn. Có thể chỉ lấy file bridge Web thay vì toàn bộ Web archive.

- Web main: https://github.com/tendoodn/hddv/archive/bcce8d96230339c79bdb331b2159a11cdb21eea6.zip
- Web P0: https://github.com/tendoodn/hddv/archive/346de5e3af530a48598fe2cc8361133d2b5f9e50.zip
- Add-on main đối chứng: https://github.com/tendoodn/tax/archive/517bb0df5ccbec333bdb17c1c892dc2c6da50b4d.zip
- Add-on unified: https://github.com/tendoodn/tax/archive/81e775b03172e8a09bf5ca0b85ab60339a2a728d.zip

Copy `inputs.example.json` thành `inputs.json`. Thêm A1/A2 vào map `web`/`addon` với tên riêng nếu đã có patch được owner duyệt thử; không ghi đè baseline. Tự xác minh toàn bộ source archive/patch của A1/A2 từ receipt, script chỉ ghi hash file liên quan cho tên mới. Baseline script kiểm Git blob của bridge, background, content script và manifest, ID Chrome; không xác minh toàn bộ archive. `sources/` không cần commit. Chỉ dùng nguồn đã xác minh đúng SHA.

## 2. Chạy
Ngắt Internet cấp hệ điều hành (Wi-Fi, Ethernet, VPN, hotspot; kiểm tra không còn đường mạng ngoài) trước khi mở Chromium test; bắt buộc vì Playwright route không đảm bảo chặn fetch trong extension SW. Không dùng tài khoản thật. Harness phục vụ HTML fixture và JS bridge nguyên byte từ route Playwright tại origin thật nhưng hoàn toàn offline, mọi route HTTP khác abort. Browser chính sách không được phép thì dừng.

```
python run.py --preflight
python run.py --inputs inputs.json --out results.json --offline-confirmed
```

`--browser /path/to/authorized/chromium` chỉ cho executable Chromium test đã được cho phép; mặc định Playwright Chromium headed. Nếu SW không xuất hiện thì ca BLOCKED, không được PASS. Không dùng --offline-confirmed khi còn mạng. 11 ca/cặp, baseline 44 ca; mỗi ca profile mới, hai tab, MST burst 1/3/8/20ms, trạng thái yên sau F5, đổi A/B từ hai đầu, logout/relogin từ hai đầu, cài mới khi Web có phiên giả, owner cũ. Late-install mô phỏng bằng đóng/mở lại profile có phiên Web giả. Add-on A/B/logout đi qua runtime message thật từ index.html (không mô phỏng click UI). Fixture giả xử lý selected-MST event và exportCredential; không phải vault/credential thực.

Đọc results.json: `writes` đếm sự kiện thay đổi storage local theo key, không đếm set() no-op; `quietWrites` trong 4 giây sau 1 giây chờ; loop nếu tổng >5; `credentialExports` đếm số lần gọi exportCredential fixture; `mstLastWriteMs` thời gian từ pick cuối tới thay đổi MST cuối quan sát được, null nếu không thấy. PASS chỉ khi mọi check fixture đạt, không đồng nghĩa full regression. Timer có thể bị clamp/throttle, 1/3/8/20ms là khoảng đặt lịch, không phải thời gian thực chính xác. SW restart/missing source/exception = BLOCKED. Cần kiểm thủ công độ đúng số lần credential export, kiểm số lần ghi ổn định gần 0; không lấy ngưỡng loop làm đủ điều kiện GO. Kết quả chưa qua chạy thực tại sandbox, phải review script và fixture trên máy owner. Không gửi token/mật khẩu thật hoặc toàn bộ storage trong report.

## 3. Kiểm tra nhanh 1 phút (riêng với Web đang sử dụng)
Mở chrome://extensions > AutoTax > service worker > Inspect. Dán:
```
let n=0;chrome.storage.onChanged.addListener((c,a)=>{if(a==='local'&&c.autotax_auth_sync_v1)n++});setTimeout(()=>console.log('auth ghi',n,'lan/10s'),10000)
```
F5 tracuuhoadon.top ngay và để yên 10 giây. Gần 0 là bình thường; hàng trăm/nghìn nghi vòng lặp. Không dán storage/token vào chat. Đây chỉ là kiểm nhanh, không thay nghiệm thu đầy đủ. Đóng Inspect sau khi đo.
