# REPORT A8 · CW1 Round 10 P0

**TEST-NO-GO · LOCAL BUILD ONLY · NO GITHUB ACTIONS · FREE ONLY.** Tiếp nối evidence `6b78af2cffcedb1f0813e7488c222f1235b9dc34`. A5 là writer Web, A2 là writer Add-on, A3 giữ VETO, A8 điều phối. Phiên này chỉ thêm evidence và đề xuất pin rời.

## Trước và sau

| Kiểm tra | Trước | Sau |
| --- | --- | --- |
| Auth relay và paired Add-on/Web | PASS 8/8 + 2/2 VM ở `6b78af2c` | Giữ 8/8 + 2/2. 0 lần chạy lại. Candidate không đổi producer Auth, bridge, worker hay relay. |
| Candidate A5 `9529dcc5ee9f87ce5522016fc14a7aa72a96c56e` | A5 ghi tree tại `ec830192…` | PASS khớp hash tree từ 562 mode/blob, byte của 13/13 tệp DRAFT2 và cả 5 postimage A5. Tệp có trên đĩa xác minh độc lập 117/562; 445 tệp còn lại xác minh qua manifest đã chốt. |
| `/autotax-contract.js?v=1.3.0.1` đã warm | FAIL trên hai SW đề xuất ban đầu `264454a7…`, Root/Lite offline fetch lỗi. Receipt trước ghi Chromium thực. | PASS 2/2 Root/Lite trong mock sau warm, đúng byte. Offline cold vẫn lỗi 2/2 vì URL runtime-only. Candidate trên Chromium thực NOT_RUN / BLOCKED. |
| URL invoice cache mới qua update/rollback | NOT_RUN trên cặp version này | Mock 2/2 scope phát hiện rủi ro. Update trả `[0,200]`, rollback trả `[200,0]` theo `[URL cũ, URL mới]`. 0 là lỗi fetch. Chromium thực, giữ dữ liệu và đa tab NOT_RUN / BLOCKED. |
| LRU 180 mục / 32 MiB | Count PASS 180/200 bản ghi nhỏ. Budget FAIL với 180 × 512 KiB. | Count PASS 180/200, budget PASS trong Node thích nghi, 63 bản ghi và 33,071,094 B ước tính lúc burst (ngân sách 33,554,432 B). |
| Đọc lại XML sau eviction | Không eviction bản ghi đầu ở burst này, 0 lượt IDB mô phỏng | Public `getXml()` gọi đường fallback 1/1, trả đúng kích thước/nội dung mẫu, qua callback IndexedDB mô phỏng. IndexedDB bền vững và latency thật NOT_RUN / BLOCKED. |
| R28 trong packer | A8 báo pristine PASS 6/6, Web562 FAIL 5/6. CW1 tái hiện trên khối assertion gốc. | Đề xuất pin rời PASS 6/6 và kiểm soát âm 8/8. Full packer sau pin NOT_RUN, thiếu checkout vật lý đầy đủ và OCR4. |
| PDF TEAM và phạm vi | A8 khóa renderer, P0 rendered-only | Không có thay đổi sản phẩm; 5 path candidate thuộc HTML, SW và invoice cache. Đề xuất rời chỉ đổi một pin trong packer. Kiểm kê byte độc lập toàn renderer và regression xuất PDF NOT_RUN. |

## Root/Lite/PWA

Candidate có exact URL `autotax-contract.js?v=1.3.0.1` trong HTML và allowlist runtime của cả hai SW. Fixture chạy source SW byte-exact bằng Node VM với `fetch` và CacheStorage mock. URL query ngoài allowlist không được đọc offline, navigation trả 503 với cả hai scope. So với đầu phiên, A5 đã giải quyết được lỗi **warm-offline trong mô hình**. Receipt thực cũ vẫn chỉ mô tả đề xuất ban đầu. Sandbox trả `EPERM` khi mở HTTP loopback và `Operation not permitted` khi Chromium khởi động. Runtime candidate, old/new tab, rollback và dữ liệu giả qua IndexedDB đều bị chặn. Không đổi cơ chế hạn chế.

Sau activate, worker xóa cache cùng prefix trước đó và chỉ nhận query version mới. Fixture update/rollback cho thấy tab đang giữ URL release phía kia sẽ không tải lại được script theo URL cũ khi offline. Đây là rủi ro tại thời điểm fetch trong mô hình, chưa chứng minh tab đã nạp script bị hỏng. A5/A3 cần kiểm tra tab còn mở với query theo phiên bản của tab và dữ liệu giả qua cả hai chiều.

## RAM và latency

Node 24.22.3, một module VM mỗi process, GC trước lấy mẫu. Workload 180 XML giả 512 KiB rồi 15 đợt × 180 admission trong khoảng 32 giây cho mỗi phiên bản. Đo `process.memoryUsage()`; mock chỉ dùng cho đường gọi IndexedDB và không lưu dữ liệu thật.

| Số đo | Web562 gốc | Candidate |
| --- | ---: | ---: |
| ArrayBuffer tăng ở burst | 90,00 MiB | 31,50 MiB |
| RSS tăng ở burst | 91,50 MiB | 33,28 MiB |
| ArrayBuffer đã GC trong toàn bộ 15 mẫu | 94,509,327 B ở mỗi mẫu | 33,167,631 B ở mỗi mẫu |
| RSS khoảng min–max khi churn | 123,25–214,04 MiB | 92,39–155,39 MiB |
| p95 admission trong churn | 0,005686 ms | 0,024436 ms |
| p95 300 lượt đọc RAM | 0,034471 ms | 0,027493 ms |
| Lượt đọc đầu sau burst | 0,636 ms, RAM | 1,295 ms, IndexedDB mô phỏng |

Giữ 180/32 MiB như ngưỡng đề xuất đến khi đo Chrome. Backing store giữ ổn định trong bài Node, RSS dao động và allocator có thể giữ trang bộ nhớ. Chưa có số liệu browser heap, RSS renderer, hit rate theo workload thật, latency IndexedDB hay tăng trưởng phiên dài. Nên đo p50/p95 hit, cold miss, reread sau eviction, và heap/external/RSS với một rồi hai tab, 30–60 phút bằng dữ liệu giả đại diện. A5 nên profile `details` trong `docs/web/web.js` trước khi điều chỉnh ngân sách. `loadDetails` và luồng chọn hóa đơn còn có thể giữ tham chiếu payload đầy đủ sau khi LRU loại bản sao cache, nên nếu số đo xác nhận giữ RAM cao, chỉ rút gọn entries đã lưu bền vững về metadata và đọc lại qua LRU/IndexedDB hiện hữu. Giữ đường xử lý dữ liệu chưa lưu và fencing owner/MST. `trimStore` hiện scan IndexedDB định kỳ **mỗi 32 lần ghi detail**, nên đo cả p95 ghi và tách chi phí scan khỏi chi phí admission. Không tạo cache engine mới.

## R28 và bàn giao writer

Bản R28 vật lý sinh từ pristine `bcce8d96230339c79bdb331b2159a11cdb21eea6` + DRAFT2 đã ghim. Postimage `2d9e437b1f0af3e8a68634f758466e19f1390c65`, SHA-256 `08eb9349815098bfd970dc5dc2227c5449455a13d7426716c2f66b64e95ce74a`. Đối chiếu tĩnh xác nhận producer ở `/signin/` dùng BeginLogin, ExplicitLogin và CancelLogin tương ứng trong bridge Web562. Password và OTP signup đi qua ticket, recovery dùng nhánh riêng. Hai trang `docs/login/index.html`, `docs/signin/index.html` và script Auth giữ đúng bytes qua delta A5. Packer gốc blob `e97073fa4fc52595088c7d0c5fbfefaee478a738`. Đề xuất cập nhật duy nhất `cfa8a3fee7defeccdec8d06e5e6d4fd37df6c591` → `2d9e437b1f0af3e8a68634f758466e19f1390c65`. Giữ ngữ nghĩa hash Git blob và năm pin còn lại. Chạy chính khối assertion R28 trên thư mục fixture với bytes sản phẩm đã xác minh. Đổi đúng một byte ở từng file 6/6 bị từ chối, dùng Auth lịch sử 1/1 bị từ chối, thiếu file 1/1 bị từ chối. Patch chỉ là evidence, chưa được áp vào tree candidate hay chạy full packer.

- **A5** nhận proposal pin để áp trong bản staging cô lập sau xác nhận của A2, điều tra old-tab URL và tham chiếu `details` bằng số đo.
- **A2** xác nhận bundle Add-on mà A8 sẽ ghép vẫn theo cùng owner/epoch, ACK và hợp đồng ticket của bridge. Dùng receipt hiện hành, chỉ mở lại relay/paired VM nếu byte liên quan đổi.
- **A3** nhận source + OCR4 từ A8, độc lập chạy full offline build và tamper test qua chính entrypoint packer. Chạy Chrome/SW có loopback được phép, giữ hai tab qua rollout/rollback và kiểm XML giả trước/sau eviction. Kiểm PDF hard lock trước VETO.
- **A8** chuyển exact Web562, bộ OCR4 và evidence này sang môi trường QA được phép chạy browser local. Giữ TEST-NO-GO đến khi có kết quả thực. Điểm bàn giao dự kiến là nhánh evidence. Ghi nhánh BLOCKED bởi auto-review đối với bộ log và patch dẫn xuất nguồn. Evidence phiên này đang ở thư mục cục bộ.

## Evidence và nguồn

- `source-verification.log`, `sw-mock.log`, `memory-node-base.log`, `memory-node-candidate.log`, `r28-integrity.log`, `runtime-blocked.log`, harness và SHA-256 trong `SHA256SUMS`.
- `r28-repin.proposal.patch` SHA-256 `f78c75db85ffc29e99b206171cb0e427863004e2d55917acaee724104422f603`. A5 cache patch `57024a34fecf572bad58b23a5eed322052f75a0284723fafa6257508cbf288ea`, incremental `60e89cf4ac17862300b4dfe15864dfedfd597f550e736a3f609daf98d4962d48` và cumulative `cc49e0f97d336fb2b7f7a334eab671cd71f48bb5575e15c74b4214faaed32c3a` theo receipt A5. Chỉ cache patch được rehash trực tiếp trong phiên này. DRAFT2, graph, resilience và các SW patch gốc có SHA tại `INPUT-SHA256SUMS`.
- [Receipt A5](https://github.com/tendoodn/ai-memory/commit/ec830192f1231617283a6ada2ac167c5fe5bcdcf) · [Receipt A8](https://github.com/tendoodn/ai-memory/commit/571a9d1af8251a9276b9157812b1c0c112e706c4) · [CW1 trước phiên](https://github.com/tendoodn/ai-memory/commit/6b78af2cffcedb1f0813e7488c222f1235b9dc34)
