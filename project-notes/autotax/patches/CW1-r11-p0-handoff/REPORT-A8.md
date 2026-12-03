# REPORT A8 · CW1 P0 sau bàn giao

**P0 ONLY · LOCAL BUILD ONLY · NO GITHUB ACTIONS · TEST-NO-GO · A3 VETO.** Đã đọc ACTIVE-TEAM tại `8d9137e65328a7b5131360d3facbe754894590dc`, blob `049abb44886656c822742cfa71e17b0c96bd9ec8`. A8 giữ Leader, CW1 writer cho các path đã xác minh và A3 nghiệm thu độc lập. Tất cả worktree và build đều cục bộ.

## Custody và candidate

- Handoff ZIP SHA256 `6809503cb4192798c674171f96961f76dfd7f7a1b446cde5c03c63203d9d8d88`, CRC 6/6, SHA inner 4/4. Web562 ZIP vật lý SHA256 `8d24c5e1ccb0a899dcc475bd7eac5e7b2e3570f040fa4fc2159e2d263f9a16da`, CRC 562/562, tree `e321ca35378550a0cab27b96f6f7a2d3560ce47f`. Add-on Owner ZIP giữ SHA256 `14aeb0d1d5131dd627de06053905dbf524ea3d9059d8be4b9fe7bd337a14fe60`, payload tree `0d3d06c156119c0e44bbbca97df39b928cf3ad93`. 0 lần áp DRAFT2 lên ZIP.
- A2 worker, A4 cumulative, A7 DELTA06 apply đúng preimage một lần và khớp cả bốn postimage đã ghi trong A8. A2 native áp sau worker; A6 prior rồi incremental chỉ trên `c9b865fc…`; A1 UI và manifest WAR đã ghép riêng hunk. A7 chỉ DELTA06; A4 chỉ cumulative. Syntax tiếp nhận Add-on 13/13. Danh sách A1 đã thực áp có trong `staging.log`.
- Web preimage tích hợp `a8685628a1326ee37f806251d52647a5fd3ebdf7`, final tree `9635077109e9f5fd4a05f4a99aafc77e9439b84d`, commit local `d5576aeb1b1b88d08bbe08c589fdb400948e64aa`. Add-on preimage hợp nhất `c9141b1215ad0cfaea73ab2e1d7b5faeebe3c80d`, final tree `1cac153c5cfc3c2eefb245423ac474efea22c458`, commit local `dc14f48c8019c938bd0c9457d55e3fb206f84ce4`. Kiểm `git diff --check` cả hai và reverse-check của hai patch mới PASS.
- `CW1-Web-P0.patch` SHA256 `16579bf705bb6bb294610da3449d6083490fbbc770ff09ffa6b451a25af0cefa` áp đúng Web preimage ở trên. `CW1-Addon-P0.patch` SHA256 `94c4deaeee1ffde9224efd9169c4f525712173d46cbf0702f5354d10631a84bd` áp đúng Add-on preimage ở trên. `CW1-compatible-rollback.patch` SHA256 `c533cb025aa5f7af219f9b35826fa21f25826fc599a81c3ae38b86f9884bda3c` chỉ áp hai SW của A5 graph tree `4e1985d9096811092149cfcf208b7c37cf070a59`; dùng khi chuẩn bị rollback tương thích, không chồng vào Web candidate mới.

## 13 hạng mục trước và sau

| # | P0 | Trước | Sau |
| --- | --- | --- | --- |
| 1 | Logo V13 | PASS tĩnh 2/2, Add-on Chrome BLOCKED | PASS tích hợp A1/manifest WAR, trường ngoài WAR giữ nguyên, key/ID giữ. Visual Add-on BLOCKED kế thừa. |
| 2 | Dọn trùng | Isolated A1 12 sửa/3 xóa | PASS ghép đúng 15 path A1 và một manifest riêng. Link động và reconciliation retirement Web596 NOT_RUN. |
| 3 | Một tài khoản | Auth VM relay 8/8, pair 2/2 | PASS rerun **8/8 + 2/2** vì worker thay đổi. Chrome Web/Add-on kết hợp BLOCKED. |
| 4 | Phiên, token, đa tab | FAIL bốn request offline qua update/rollback | PASS Chromium **28/28 mỗi scope**, hai tab, cả URL cũ/mới khi update và rollback tương thích, dữ liệu giả còn. MV3 và Auth UI thực BLOCKED. |
| 5 | XML cache | PASS IDB Chromium; raw Cloud 56/67 | PASS XML giả qua hai chiều, thật IndexedDB. Source LRU cap 180/32 MiB giữ. Raw Cloud còn lỗi cũ; quota XML live NOT_RUN. |
| 6 | MST hàng loạt | A4 mock PASS 12/12, Web FAIL bỏ ACK | PASS Web fixture 7/7, dùng ACK cùng MST và thời gian hợp lệ trước grant v129, dừng cấp khi ACK grant bất định; Add-on kiểm phiên sau hai ACK. Staging DDL/DML và RPC thực NOT_RUN. |
| 7 | Quyền/quota 1GB | Web v115 và gộp seller sai | PASS mock per-MST v129, fail closed khi v118 không phân biệt seller. Chặn lô mơ hồ trước RPC, giữ luồng quota cho lô rõ. Hợp đồng server có seller để xuất đủ hai hóa đơn và quota 1GB runtime vẫn mở. |
| 8 | Root/Lite/PWA/RAM | Warm 2/2, cap PASS; phiên bản cũ/mới lỗi | PASS SHA tài nguyên chuyển cache, poison test 27/27 mỗi scope. Trước khi activate, chỉ chép ba asset công khai ghim hash và dọn cache cũ. Navigation offline 503. Giữ số đo LRU thực phiên trước, cả trình duyệt cùng app soak NOT_RUN. |
| 9 | Tendoo | A6 41/41 isolated mock; worker/panel chưa ghép | PASS intake A2 worker/native + A6 và A6 **41/41 mock** trên tree đã ghép với pin harness cập nhật. Bảy mutation panel qua worker/Auth queue; fixture chặn sender sai, epoch đổi, unknown reserve và route sai. Ingress từ chối marker native nội bộ. E2E MV3/provider BLOCKED/NOT_RUN. |
| 10 | PDF.zip | A3 DELTA06 38/38, Web issuer và quota alias FAIL | PASS ZIP Web/Add-on với renderer/font cũ và bốn PDF giả 1 trang, 2 seller/ZIP, cùng số, bỏ dòng trùng. Production quota không giả cấp cho hai seller share v118 key. Owner visual/Chrome đầy đủ NOT_RUN. |
| 11 | Excel42/46/62 | Tĩnh một phần | PASS **4/4** XLSX giả Web/Add-on, CRC/OOXML header 42 cột tổng hợp và 46/62 cột chi tiết. Excel desktop và export UI thực NOT_RUN. |
| 12 | Regression | Raw 141 PASS, 13 FAIL | Raw nguyên bản **141/154 PASS, 13 FAIL** cùng danh tính; fixture mới **18/18**. Giữ sổ RAW-13 từ `9158955e`, ba ca fallback Cloud 503 cần quyết định của A8/A3, tám Cloud fixture và hai ca wiring/init vẫn tách. |
| 13 | Tích hợp/build | Web offline PASS; thiếu nguồn | PASS xác minh custody, source hợp nhất theo preimage và Web full staging build offline. R28 lock giữ đúng pin; tamper PASS đã xác minh khi pin đổi phiên trước. Add-on tree syntax/QA fixture PASS, Chrome kết hợp BLOCKED. |

## Biên nghiệm thu

- Chromium `156.0.8078.79`. Trong rollout, URL cũ/mới đều 200 offline khi cache đã có byte đúng. Rollback kiểm trên worker tương thích đính SHA-256 ở trên. Rollback về worker cũ nguyên bản vẫn nằm ngoài bảo đảm của patch; worker cũ xóa cache phiên mới. Chromium Add-on đã trả `ERR_BLOCKED_BY_CLIENT` ở phiên trước, giữ BLOCKED.
- Handoff A8 hoàn tất cho ba patch và Web ZIP. A3 nhận hai tree cục bộ, rollback worker đúng preimage, bản PDF.zip/XLSX giả và log. A8/A4 chốt hợp đồng quota theo seller trước khi cho phép case hai seller đi hết luồng thực. A8/A3 chốt 503 và DATA365, xác minh các ánh xạ auth, MST và Tendoo ở môi trường QA được phép. A1/A5/A7 hỗ trợ visual, manifest, retirement và check nguồn renderer; A2/A6 hỗ trợ đối soát timeout/không tự gửi lại Tendoo.
- PDF HARD LOCK kiểm đình chỉ issuer trong đường xuất P0 và giữ nguyên source renderer, PDF template, font, watermark, chữ ký, `/mst`, `/hddt`, `/baogia`, `/pdf`, `/tp` và OpenCV. Không có DDL/DML, giao dịch thật, merge, deploy, ký hoặc gói phát hành.

Log, patch, harness và artifact giả cùng SHA-256 trong workspace `/workspace/cw1-p0-r11`. `LOCAL-ARTIFACTS-SHA256SUMS` là manifest của evidence và các tệp giả. Hai commit product nêu trên là commit lab cục bộ.
