# CC1 — HD01 + P2 NATIVE ACCEPTANCE — 2026-12-06

Môi trường: Windows 11, Chromium 159.0.8154.6 (Playwright 1.64.1), Node 26.13.0, Python 3.14.
Checkpoint trước: `db187095`.
Nhãn dùng trong báo cáo: RAW / ADAPTED / MOCK / BLOCKED / NOT_RUN.

Phạm vi và cam kết:
- Không có live SQL, staging, deploy hay merge.
- Không sửa mã nguồn CW1. Không đăng nhập Cổng Thuế hoặc Tendoo.
- Không chạy HD01 với mạng thật. Không chạy luồng tự giải CAPTCHA.
- Bản gộp thử (combined) chỉ là tree tạm trong repo scratch. Không commit, không push sang repo sản phẩm.
- Đã công bố cho A8/A3/CW1 (PUBLISHED_FOR_CW1). Không tự nhận ACK.

## 1. Đầu vào (custody)

| Đầu vào | SHA256 |
|---|---|
| `A8.zip` | `1ac0318a…f8b167`, 29,883,458 B |
| `AutoTax.1.3.1.0-A8-TICKET-PDF-CALENDAR-TEST (1).zip` | `c63af4fc…ccefff6`, 2,228,365 B, 134 entry |

- Xem `INPUTS-SHA256.txt` để có SHA đầy đủ.
- A8.zip: kiểm theo SHA256SUMS nội bộ, khớp 10/10.
- Gói base exact của Owner (`AutoTax_CC1_Exact_Bases_A4_A2_20261206`): SHA256SUMS khớp 5/5.
  - Web `1a478569` / tree `4721b43e`.
  - Add-on `4211cbd3` / tree `0a176647`.
  - Lệch trong Web chỉ là mode 755→644 của 2 file `.sh`, do giải nén trên Windows (đã biết từ trước).

## 2. Blocker P2 đã gỡ: candidate CW1 đã dựng lại exact

Chuỗi fetch: base → `web-private.bundle` (UI) → `web-legal08-review.bundle` (lấy từ ai-memory `382a6ac7`) → `Web-CW1-next.bundle`.

| Repo | Chuỗi commit | Kết quả |
|---|---|---|
| Web | `1a478569` → `90494fcd` → `eee32741` → `22dfe319` → `25f3171c` → **`34db38b8`** | tree **`0105b4fd`**, khớp handoff |
| Add-on | `4211cbd3` → `35c3f3f1` → **`e2906445`** | tree **`aecffa9f`**, khớp handoff |

- fsck connectivity sạch cả hai repo.
- Log: `runs/cw1-recovery/recovery.log`.

## 3. Add-on ticket / PDF / lịch (ZIP của A8)

Vị trí của ZIP so với các tree:
- Là frozen `4211cbd3` cộng đúng 9 file: 125 file giống, 9 khác, 0 file thừa.
- Không dựa trên candidate CW1 `e2906445`.
- CW1 không chạm file nào trong 9 file (9/9). Diff đầy đủ: `delta/ticket-vs-frozen.diff`.
- Gộp thử ra tree `af9d2a52` mà không xung đột. CW1 vẫn là người tích hợp.

| Hạng mục | Kết quả | Nhãn |
|---|---|---|
| Popup lịch không che ô ngày | **ticket 16/16 PASS**. Frozen 14/16: ở 360×420 popup che cả hai ô (đã tái hiện lỗi cũ). Bản gộp với CW1: 16/16. 0 lỗi trang. | RAW native Chromium MV3, extension exact, profile TEST mới, mạng NOTFOUND. Đây là desktop, **không tính là PASS điện thoại** |
| PDF Thuế (trống đồng): HTML có thẻ `HHDVU`/`LTSUAT` | Frozen từ chối ("Unsupported print element"). Ticket dựng được PDF 1 trang, 145 KB, `%PDF-`…`%%EOF`. Thẻ lạ và thuộc tính sự kiện vẫn bị chặn. **8/8** | **MOCK**: fixture `invoice.html` tổng hợp, chạy trong Chromium thật |
| Ticket thiếu liên kết → nút "Tạo phiếu nhập — AutoTax" | Mã: thêm nút thủ công, chặn click không phải người thật (`isTrusted`). Ticket chưa rõ số SKU vẫn đi được bằng click của người dùng, với điều kiện `extractStatus==='SUCCESS'` | Review tĩnh. Tendoo thật **BLOCKED** |
| Dòng chiết khấu | **RISK-DISC-1**: `maybeFinishNH` vẫn dừng hẳn khi chiết khấu chưa xác minh mà tổng bằng nhau (`!discountReady && difference===0` → báo lỗi, không lưu nháp). Bản này đã bỏ `forceDraft` nên không còn lối lưu nháp ở nhánh DOM. Nhánh API nền (`precheck` chỉ chạy khi nhập hàng) không bị chặn | Review tĩnh. Cần kiểm trên Tendoo thật |
| Sai tổng → điền NCC rồi lưu nháp | Nhánh API: `equal=false` → nháp, bỏ qua `precheck` tồn kho. **RISK-NCC-1**: nếu Tendoo có nhiều NCC trùng tên mà không ghi MST, bản mới chọn NCC đầu tiên theo thứ tự Tendoo trả về (bản cũ từ chối). Rủi ro chọn sai NCC | Review tĩnh |
| Hủy/xóa ticket trực tiếp trên Tendoo → khôi phục "Nhập hàng" | Cơ chế: `webRequest` quan sát POST `ai-vouchers/canceled|deleted` (chỉ 2xx, initiator `seller-v3`), rồi GET lại voucher. Chỉ mở khóa khi response 200 có status `CANCELED/CANCELLED/DELETED`. **Dự đoán từ mã:** nếu Tendoo trả **HTTP 404** cho voucher đã xóa thì `aiFetch` ném lỗi "Tendoo AI HTTP 404", job giữ nguyên và **nút Nhập hàng KHÔNG được khôi phục** (an toàn nhưng không đạt UX). Hợp đồng thật chưa xác minh | **BLOCKED**: cần tài khoản/profile TEST Tendoo |
| Không tạo trùng phiếu | Có giữ chỗ `createNhAttempt` bằng CAS, nhận lại `purchaseOrderId` sẵn có, kiểm `aiTicketBindingRepair` cùng store | Review tĩnh |
| Ẩn "Bỏ qua" khi đang nhập | `aiImportBusy` + `decorate` ẩn nút khi đã có ticket, NH hoặc đang bận. Handler từ chối nếu đã có ticket/NH | Review tĩnh |

Log:
- `runs/calendar*/` (log, JSON và 4 ảnh chụp).
- `runs/taxprint/`.

## 4. HD01 (A8.zip)

Gate G1, kiểm offline độc lập (`runs/hd01-g1/ncc-recount.log`):
- Đếm lại khớp A8 toàn bộ:
  - raw: 2817 / 42 / 295;
  - 1132 host;
  - 101 khóa không qua regex import;
  - 3154 − 146 = 3008 = 2672 + 336.
- **OBS-NCC-12:** 52 khóa `mau` có 12 chữ số, có thể là MST cá nhân theo CCCD. Regex `^\d{10}(-\d{3})?$` của HD01 loại các khóa này. Cần A8 quyết, không tự sửa. Ngoài ra có 1 khóa 9 chữ số (có thể mất số 0 đầu), cũng không tự sửa.

So sánh công nghệ PDF Thuế (từ mã nguồn):
- **HD01:** export-xml ZIP → `invoice.html` → in bằng `chrome.debugger` (cần quyền debugger và hiện thanh cảnh báo). PDF có lớp chữ, nhưng không kiểm định danh trên PDF đầu ra.
- **AutoTax:**
  - Ưu tiên PDF trực tiếp trong ZIP, kiểm định danh bằng pdf.js (mẫu số, ký hiệu, số, MST bán/mua).
  - Nếu không có, làm sạch HTML bằng allowlist thẻ/thuộc tính kèm CSP, rồi dựng raster cục bộ. Không mở tab, không dùng debugger. PDF dạng ảnh, không có lớp chữ.
- Chế độ "PDF" ưu tiên bản dựng AutoTax (`dung_lai`). "PDF trống đồng" chỉ dùng nguồn Thuế. Khớp hợp đồng nghiệm thu về thứ tự.

Rủi ro bảo mật và quyền sử dụng của HD01 (không port):
- **HD-SEC-1:** bản "independent 3.1.0.2" xóa `src/license.js` và `src/device.js` (kích hoạt bản quyền theo máy) của bản gốc 3.1.0. Phải xác nhận quyền trước khi dùng.
- **HD-SEC-2:** `gdt.js:226` tự giải CAPTCHA SVG của Cổng Thuế; `ocr.js` dùng tesseract cho CAPTCHA NCC. Trái quy tắc, CC1 không chạy.
- **HD-SEC-3:** dùng DNR để gắn header Origin/Referer giả là Cổng Thuế.
- **HD-SEC-4:** `http.js:50` dùng `credentials:"include"` + `redirect:"follow"` với cookie chung → không cách ly cookie theo job, redirect không kiểm soát.

## 5. BLOCKED / NOT_RUN

| Hạng mục | Trạng thái | Cần gì |
|---|---|---|
| 4 hóa đơn Owner (PDF / PDF Thuế / PDF gốc, đúng hóa đơn, số trang, trắng/trùng, ZIP, tốc độ, RAM, CPU, request) | **BLOCKED** | Owner tự đăng nhập Cổng Thuế (tự nhập CAPTCHA) trong profile TEST và chỉ định 4 hóa đơn. CC1 không nhập mật khẩu/CAPTCHA |
| So HD01 với AutoTax trên dữ liệu thật; Cloudflare Browser Run / Workers FREE | **BLOCKED** | Owner duyệt sandbox Cloudflare. HD01 cần xác nhận quyền (HD-SEC-1) |
| Tendoo thật (ticket, chiết khấu, sai tổng, hủy/xóa + 404, trùng, Bỏ qua) | **BLOCKED** | Tài khoản và profile TEST Tendoo, Owner đăng nhập |
| Web/Lite/PWA trên Android/iPhone thật | **NOT_RUN** | Cần thiết bị. Kết quả desktop không được tính là PASS |
| A4 TRIAL/Refund (PG17) | **BLOCKED** | Thiếu `AutoTax-CW1-THREE-RED-QA-SQL.tar.gz` (`d7317fdc`). Chỉ có source `fd58ffed`. Runner của A4 chạy trên Linux và cần runtime riêng |
| A5/A7 Privacy, Support, SLA | **NOT_RUN** | Chưa có artifact canonical |

## 6. P2 đã chạy thêm

**A2 continuation (`cc5e594c`): 59/59 PASS.**
- Chạy trên Node 26 (A2 dùng 22.16) → nhãn ADAPTED.
- Hai patch (prior adapter, outer-authority) áp lên **candidate exact `34db38b8`**: preimage `6ef916c7` → `1df041a6`, đúng như A2 công bố. Đảo ngược về sạch (`runs/a2/`).
- Bộ test chỉ dùng đối tượng tổng hợp, không có WebAuthn/issuer thật.

## 7. Đề xuất

- **CW1:** gộp 9 file ticket lên `e2906445` (không xung đột). Chạy lại lịch trên bản gộp (CC1 đã chạy trên `af9d2a52`: 16/16).
- **A8:** quyết RISK-DISC-1, RISK-NCC-1 và OBS-NCC-12.
- **A8/Owner:** xác nhận hợp đồng 404 của Tendoo trên tài khoản TEST.
- **Owner:** sắp lịch phiên có đăng nhập để chạy 4 hóa đơn và Tendoo.
