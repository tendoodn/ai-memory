# REPORT A8 · CW1 P0 EXPORT và DATA365

**FREE ONLY · LOCAL BUILD ONLY · NO GITHUB ACTIONS · PDF HARD LOCK · TEST/NO-GO · A3 VETO.**

Đã đọc phân công Owner trên AI Memory main `32e069cfa514606237102e55cce3fb5e8d985531`, phạm vi A8 `a7489db99bce7dccdb5b17db0636758705be0b7a` và receipt `1165d2c92eca76a322dc27d6f8ffd35549610d47`. Trước bàn giao đọc thêm main `10f7f02a68bfc8d9a4cd0f121528b51f587f27b6` cùng QA A3 `e8d9446e91618306f336e21eeb56104277ad5a02`. CW1 là writer P0 trong phạm vi chỉ định. A5 hỗ trợ vòng ngoài, A3 QA độc lập, A8 Leader. Phiên này chỉ làm P0.

| # | P0 | Trước | Sau |
|---|---|---|---|
| 1 | Logo V13 | PASS tĩnh, Chrome Add-on BLOCKED | PASS so SHA/mode, manifest vẫn đủ 39 tài nguyên. Visual Add-on BLOCKED. |
| 2 | Dọn mã DATA365 | FAIL còn nhánh chết, marketing và tham chiếu catalog cũ | PASS phạm vi đã duyệt. VM **1/5 → 5/5**. Fixture nối thẻ của A5 **1/4 → 4/4**. Web SKU thật cục bộ **4/4**. Web/Lite vẫn dùng stock-cache và tendoo-import, nên hai module được giữ. |
| 3 | Một tài khoản | Relay 8/8, paired VM 2/2 PASS | Relay byte giữ nguyên 8/8. Paired VM trên candidate mới **2/2 PASS**. |
| 4 | Phiên, token, đa tab, MV3 | PWA 28/28 mỗi scope PASS, MV3 Chrome BLOCKED | Chromium Root và Lite **28/28 mỗi scope**, hai tab, cập nhật và rollback tương thích. Add-on MV3 Chrome BLOCKED. |
| 5 | XML cache và Cloud | Raw Cloud 56/67, Cloud503 FAIL | IndexedDB thật với XML giả qua update/rollback PASS. Cloud raw giữ **56/67**, chưa đổi chính sách 503. |
| 6 | MST hàng loạt | Web 7/7, A4 12/12 mock PASS | Bộ hồi quy kết hợp **18/18** gồm Web 7/7. A4 12/12 kế thừa. RPC thực NOT_RUN. |
| 7 | Phân quyền và quota 1GB | Add-on chặn lô seller mơ hồ. Quota thực NOT_RUN | Add-on giữ chặn và control trong bộ 18/18. **FAIL** mới được xác nhận ở Web trả phí bằng RPC giả: hai seller còn một dòng. Quota 1GB thật NOT_RUN. |
| 8 | Web/Lite/PWA/RAM | Build local, cache cap và update PASS | Build local PASS, Chromium PASS như dòng 4. RAM cap 180 entry/32 MiB giữ nguyên, không đo lại soak. |
| 9 | Tendoo | Ticket 12/12, send 3/3, A6 verifier 41/41 mock PASS | Kế thừa worker/direct vì file không đổi. Local SKU MISA/Tendoo và append xác nhận PASS trong bộ DATA365. Provider thật NOT_RUN. |
| 10 | PDF.zip | EXPORT **3/7 PASS**. ZIP giả giữ 2 nhà bán | EXPORT **7/7 PASS**. Control mở/ghi/fallback **3/5 → 5/5**. ZIP dựng Web/Add-on **2/2 PASS** với hai người bán và bỏ hóa đơn lặp. ZIP thật Add-on BLOCKED. |
| 11 | Excel42/46/62 | XLSX giả 4/4, sink chung FAIL | Workbook giả **4/4 PASS**, sink XLSX ghi/fallback đúng trong control. UI Excel Add-on BLOCKED. |
| 12 | Regression | Raw 141/154, 13 FAIL cũ | Raw **141/154**, cùng 13 tên/ID, đã đối chiếu. Raw bổ sung catalog budget 0/3 và usage storage 0/1 trước/sau. Suite hành vi báo riêng. |
| 13 | Tích hợp/build | Build Web local PASS, QA hợp nhất chờ | Web staging local PASS. Add-on layout 39/39 và syntax 6/6 PASS. QA độc lập và Chrome Add-on chưa hoàn tất. |

## Candidate và hash

| | Preimage tree | Candidate commit local | Candidate tree | SHA-256 patch |
|---|---|---|---|---|
| Web | `9635077109e9f5fd4a05f4a99aafc77e9439b84d` | `215ec93283c1fc572eeb17340a0cd9900269ab4a` | `8d14588445282b3ce95c8113610a08fd91c46b79` | `95f23f819e00b14d0b4ccd24aed14e268b78912dca20d6efa8404859990db314` |
| Add-on | `226a218da718e43e7c0c570e6b15f158e879bb57` | `39b8e521725336e789dc51c7907c53336bfda6a6` | `6801dc8eed28154ed19039503be3ce115f00df66` | `702f550a09d2f3e0f73ffc83f2f2194c261c9537a6887d26a54b1405c51be02e` |

Hai patch local `CW1-Web-DATA365.patch` và `CW1-Addon-Export-DATA365.patch` qua diff check và reverse apply check. Đúng 13 file thay đổi và giữ số file nguồn. Kiểm kê Web 562 file, gồm 475 nguồn/tài nguyên, 83 test, 4 đầu ra đã theo dõi theo quy ước inventory. Add-on 129 file nguồn/tài nguyên. 73 path khóa đối chiếu SHA-256 và mode. Manifest, key, Extension ID, V13, renderer/template/font PDF, route bảo vệ, OpenCV và mã Cloud XML/SW giữ byte. `changed-paths.tsv` ghi blob, SHA, mode và byte trước/sau cho từng path. Inventory đầy đủ, patch, script và log thô nằm trong workspace của phiên gốc, có manifest SHA. Commit AI Memory chỉ mang tài liệu và bằng chứng tóm tắt. Patch sản phẩm và TAP chứa source nằm ở workspace local.

## Các đường thực thi đã kiểm

- **Xuất tệp.** NativeZipBatch truyền kiểm tra token đợt chạy và phạm vi phiên đến sink. Sink kiểm lại sau chờ IndexedDB, quyền, handle và writable, trước khi ghi hoặc commit, và sau chuyển data URL trước khi gửi tải Chrome. Nếu phạm vi đổi khi còn buffer thì abort, không fallback. Ca thường vẫn ghi và dùng fallback đúng một lần. 4 ca EXPORT-01..04 không còn write, close hoặc dispatch giả khi phiên hết hiệu lực ở các điểm đã kiểm. Tác vụ đã chuyển sang Chrome hoặc đã gọi close nằm ngoài khả năng hoàn tác của hộp thoại. Hệ thống tệp có thể đã cấp handle hay tạo mục rỗng khi lệnh tạo đang chờ. Chrome Add-on bị chặn, chưa kiểm chứng các ranh giới này với hệ thống tệp thật.
- **DATA365.** Catalog Web (customer → combo decorator) khớp thẻ theo mã đang hiển thị, đã bỏ ưu tiên gói nghỉ. Checkout Web/Add-on giữ deny cho mã legacy. Gói hóa đơn, MST, Cloud XML, TENDOO365, QR/coupon/zero-cost vẫn dùng luồng cũ. Xóa panel inline, facade cloud SKU và CSS/marketing đã nghỉ. Web Root/Lite → web-results → stock-cache/tendoo-import vẫn có caller thực. Add-on panel/product API → stock catalog device-local giữ cả MISA và append Tendoo. Đã kiểm SHA fixture và script kiểm kê A5 theo receipt mới, chạy fixture trên cả hai Web tree và audit exact tree cho cả hai repo. Nguồn và output scan chỉ còn guard cho DATA365 trong JS được kiểm. Chưa sửa tên trong hồ sơ migration hoặc test cũ.
- **Quota.** VM dùng `claimRows` thật với RPC giả. Nhánh Free gửi hai khóa phân biệt seller. Nhánh v118 trả phí gộp hai người bán cùng form/series/số hóa đơn thành một item trước RPC. Source migration v118 hiện có đọc MST tra cứu, form, series và số, thiếu seller trong identity nhánh đã đọc. Đây là giới hạn của hợp đồng đã quan sát, không suy ra catalog staging/production. Phần chặn seller mơ hồ hiện có nằm ở Add-on, chưa giải quyết Web trả phí.
- **Cloud/raw.** Giữ kết luận tạm `aa566f64313fb6c75c075cd0dd2bad8655d67ff5`. Log mới xác nhận ba trace 503 thêm Tax so với fixture, còn các ca local/cache, metadata và thứ tự đọc trong `raw-identities.tsv`. A3 báo mẫu riêng trên baseline 36/48 PASS, 12/48 FAIL và 8 quan sát 503/transport chờ phân loại. Hai luồng device-first gọi Tax giả và ghi local sau các lỗi quyền, giới hạn hoặc toàn vẹn trong fixture A3. CW1 chưa replay harness A3 trên cây kết hợp. A3 đồng thuận không dùng 503 làm bằng chứng miss/quyền, còn chính sách fallback theo thứ tự cần A8 chốt. Phân loại theo lỗi quan sát, chưa miễn trừ. Raw SHA-256 trước `dc4d24c1b6c73d4acbf655c6aca402c9fc137ee0985536bad9317cc6918d8985`, sau `6b010014b631a9528935e06106b9540ddb63474fd5ef408e3ef2a75f27c827f5`. Suite catalog/usage lịch sử có assertion vào phần DATA365 đã nghỉ. Lần chạy usage toàn tệp giữ event loop, đã dừng và chạy lại riêng ca storage, cùng lỗi ở hai tree. 
- **Số đo.** Web staging local Node v24.22.3, bốn input OCR được kiểm SHA. Build báo 295 file và 35.487.813 → 35.487.533 byte. Kiểm kê vật lý 301 file, 35.550.674 → 35.550.394 byte. Delta 280 byte, chưa đo p50/p95, RAM hoặc latency mới. Lần build đầu thiếu biến cache deps local, đã cấp lại các tarball đúng SHA rồi build thành công. Lần probe trình duyệt đầu dùng sai worker preimage và fail ở bước old cache trước khi chuyển phiên bản. Chạy lại đúng compatible rollback đã verified đạt 28/28 mỗi scope. SKU thật chạy trên file build với IndexedDB cục bộ.

## Phần chờ chốt

- **A5:** đối chiếu artifact local qua kênh đã duyệt, bổ sung dependency/cached CSS map và nguồn staging trước QA. Giữ hai module local SKU đang có caller giữa Root và Lite.
- **A3:** nhận hai patch đúng SHA, replay EXPORT-01..04 và control file/ZIP/Excel bằng Chrome được phép, kiểm lại Cloud503 theo luồng Cloud-first/device-first và 13 raw FAIL. Giữ A3 VETO.
- **A4 qua A8:** xác nhận seller-aware schema/API v118 và ACK/quota trong phạm vi đọc được duyệt, cung cấp control phân biệt seller. Không gửi giao dịch thật hay thay đổi SQL.
- **A8:** xem hợp đồng chính sách Cloud503 cùng A3, quyết định xử lý lô Web seller mơ hồ trong khi chờ contract. Không tự triển khai phần đang chờ. Không mở phiên khác, không đụng lịch/ID, không merge/deploy hoặc đóng gói phát hành.
