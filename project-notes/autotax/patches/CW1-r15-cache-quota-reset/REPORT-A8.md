# REPORT A8 · CW1 R15 · Cache, quota, reset và raw154

**Kết luận PARTIAL · TEST/NO-GO · A3 VETO.** Phiên thủ công gốc, CW1 sole P0 writer, A5 duy nhất hỗ trợ vòng ngoài, A8 Leader, A3 QA độc lập. FREE ONLY · LOCAL BUILD ONLY · NO GITHUB ACTIONS · PDF HARD LOCK. Đọc AI Memory 14371112e3690d23fa06ce4a70bdc6ff68d236e5, dispatch 5a7da6d171d6daf0cceecf53a6d12e01efe5a390, CHECKPOINT 64c8dcaa5c2fd4ccbca183e62e50129b36f3c065. Đối chiếu main 59dc311c74edc5f1562a667801a1f675b9b008ca và receipt OCR A5 aad772e trước bàn giao. Áp dụng autotax-regression-guard và autotax-atomic-engine theo phạm vi writer R15. Không thay Automation hoặc tích hợp P1.

## Tiến độ và tỷ lệ theo suite

Định mẫu số 6 đầu việc được giao trong phiên: cache/version, quota seller-aware, reset/token, triage và xử lý raw154, local build, artifact bàn giao. Đầu phiên 0/6 đầu việc R15 mới hoàn tất. Cuối phiên 3/6 (50%) đã hoàn tất ở phạm vi triển khai/kiểm tra local: cache/version, build, artifact bàn giao. Ba đầu việc còn mở: quota backend seller-aware, hợp đồng reset_at và raw154. Ba lane đã có sửa mã và commit local. Độc lập A3 R15 chưa nhận nghiệm thu. Tỷ lệ tích lũy toàn dự án UNKNOWN.

| Suite | Đầu phiên PASS/FAIL | Cuối phiên PASS/FAIL | Pass / bao phủ thực thi | Loại |
|---|---:|---:|---|---|
| Cache warm/cold | 4/4 | 8/0 | 100% / 8/8 | Mock SW thật, A5 fixture chỉ đổi đường dẫn và thêm WebCrypto; warm seed bytes R13 |
| Cache Root Chromium | NOT_RUN | 34/0 | 100% / 34/34 | Real browser, loopback; 2 tab, upgrade/offline/rollback, seed portal cache bằng bytes cũ |
| Cache Lite Chromium | NOT_RUN | 34/0 | 100% / 34/34 | Real browser, cùng fixture riêng scope Lite |
| Portal customer/combo | FAIL static lịch sử | 2/0 | 100% / 2/2 | Checker trên source và output |
| Quota12 | 6/6 | 12/0 | 100% / 12/12 | Mock RPC, assertion A3 giữ nguyên |
| Quota controls bổ sung | NOT_RUN | 4/0 | 100% / 4/4 | Mock quyền đổi trong lô paid/Free và ACK malformed |
| Reset8 | 4/4 | 8/0 | 100% / 8/8 | Mock A3 nguyên assertion, đổi target source |
| Reset Chromium 2 tab | NOT_RUN | 7/0 | 100% / 7/7 | Web Locks/localStorage thật; RPC và clear IndexedDB giả |
| Cloud56 adapted | 56/0 | 56/0 | 100% / 56/56 | A3 fixture, chỉ đổi đường dẫn nguồn |
| Cloud bổ sung | 12/0 | 12/0 | 100% / 12/12 | Chỉ đếm 12 ca mới của harness 68, không đếm lại 56 |
| Raw Web154 | 139/15 | 139/15 | 90,26% / 154/154 | Assertion gốc giữ nguyên, 15 ID giống hệt R14 |
| Staging build | 1/0 (R14) | 2/0 | 100% / 2/2 | Offline default và pilot với publishable key giả |
| OCR | Pack 4/4, output 7/7 A5 | Pack 4/4, output 7/7 | 100% mỗi nhóm | SHA input và output byte parity với R14 |

0 SKIP trong các suite định lượng. NOT_RUN: PG quota atomic và API thực (chưa có versioned candidate A4); kiểm chứng reset_at theo catalog thực (chưa có receipt A4); Chrome Add-on/PDF.zip thực BLOCKED theo cổng môi trường; QA độc lập R15 NOT_RUN. Không cộng mẫu số xuyên suite. Add-on không đổi nên giữ evidence R14 export10/10 mock và các suite workbook/worker trước, không tính vào kết quả mới.

## Mã và bằng chứng

9 file sửa, không thêm/xóa file sản phẩm: cloudflare/pages/build.mjs, docs/index.html, docs/lite/index.html, docs/sw.js, docs/lite/sw.js, docs/web/account-embedded.html, docs/web/premium-shell-v2.js, docs/web/web.js và docs/member-cache-reset-v122.js. Đã kiểm SHA preimage theo scope A8. PDF, SKU, Add-on, DB và test raw giữ nguyên mã.

- Hai shell, preload Lite và SW chuyển sang cùng phiên bản R15. Pin SHA-256 cho sáu script thay đổi/cặp portal; cache mới sai SHA phải tải lại và xác minh. Alias cũ chỉ lấy từ cache đã hash đúng. R14 và R13 từng dùng chung URL đã thay bytes; R15 chỉ carry bytes R14 đã pin cho alias đó, fail closed nếu chỉ còn bytes R13. Browser xác nhận compatible rollback bằng hai worker rollback kèm patch, không suy ra rollback với worker R14 nguyên trạng. Portal chỉ seed asset đã xác minh để mô phỏng cache cũ; cặp URL kiểm tĩnh, UI tài khoản thật NOT_RUN.
- Quota kiểm tra thiếu seller trước RPC đầu tiên, giữ scope owner/MST trong lúc chờ ACK và qua ranh giới lô. ACK phải phân hoạch đúng các item đã gửi, không trùng, không mâu thuẫn, số đếm phải đúng kiểu. Partial denial hợp lệ vẫn hoạt động. 12/12 + 4/4 là hành vi client v118, chưa sửa collision giữa hai lượt quét độc lập; chưa chạy A4 migration/PG. Lô đã được backend xử lý trước khi scope đổi không có cơ chế undo.
- Reset single-flight theo tài khoản/token. Kiểm scope tránh áp dụng response/marker stale. Web Locks serialize đọc authority và áp dụng giữa tab, không so sánh reset_at theo thứ tự chuỗi. Khi marker đổi và không có lock thì defer tới lần refresh. Mock Chrome hai tab dùng epoch mờ để tách khoá khỏi semantic server. Chưa thể hủy clear đã vào IndexedDB commit; ordering server và runtime clear vẫn cần A4/A3. Lần thử Chromium đầu đặt kỳ vọng sai về thời điểm marker sang tab khác; đã tăng khoá từ bước commit lên cả đọc authority và áp dụng rồi replay PASS.
- Raw 15 ca giữ nguyên trong raw-failure-identities.txt. #53 là matcher thông báo Trial/Free cũ; storage-ui-cache là suite nhắm DATA365 đã nghỉ. 88/97/141/143 thiếu authority/cache interfaces mới trong raw fixture và có control hành vi riêng. 89/90/91/95/96/100/101/109/111 cần A3 phân biệt enrichment, recovery và sequence/cache behavior với assertion cũ. Adapted không miễn trừ raw, không sửa assertion. Mọi ca fail được giữ để xử lý tiếp.
- Build default/pilot 295 file, 22 HTML, 5 SW, output thống kê 35.488.414 → 35.496.914 byte (+8.500); không đo thêm latency, RSS hoặc heap. OCR 7/7 byte parity. R15 portal và SW chỉ lưu static cùng origin; navigation vẫn no-store.

| Snapshot | Local commit | Git tree |
|---|---|---|
| Web R14 preimage | 80bdf9bc3b15e7ccc5509ac2f496c4a88cd391cc | 4c9312f98babbaf1bab3236148a6af21dfcc5e5e |
| Web R15 | bbca8db9eb5f1c15fb25c88024da064d0fd41586 | 05309182363f2991c592fadc8bc8e54f62aee7c6 |
| Add-on kế thừa | 39b8e521725336e789dc51c7907c53336bfda6a6 | 6801dc8eed28154ed19039503be3ce115f00df66 |

CW1-Web-R15.patch SHA-256 56e0f0f9ca79d2b2ca58a6a0d9359b6fca53640791f9642a1ce30f065d801e6c. Forward/reverse index áp lại đúng hai tree. CW1-R14-compatible-rollback-SW.patch SHA-256 b024cd891f396e07885d86a76c6689cf6b3e853245c92c7f1a5a7d2ce968c164. raw-final.tap SHA-256 80b3af2b6521f8b22c475ec3c203d1298c0b01c6b8ac5acaaf27b68a808402e8. Artifact và log qua HANDOFF-RECEIPT.

## Blocker, chủ trách nhiệm và bước tiếp

| Blocker / file thiếu | Bằng chứng hiện tại | Cần bổ sung | Chủ trách nhiệm |
|---|---|---|---|
| Versioned seller-aware SQL/ACK/rollback | Contract16 của A4 xác nhận v118/v119 thiếu seller. Chưa có SQL candidate R15/file/SHA công bố trên main ở lúc đối chiếu | A4 publish tên/hash + SQL/rollback và test PG cô lập; A8 duyệt exact scope; CW1 nối client sau review | A4 → A8/A5 → CW1, A3 độc lập |
| Contract reset_at | Module R15 khoá local, fixture 8/8; chưa có receipt authoritative catalog/order | A4 cung cấp định nghĩa RPC, type và authority ordering; A3 thử reset với IDB thật và hỗn hợp version | A4/A3 |
| Raw154 15 FAIL | Tên/ID trong raw-failure-identities.txt | A3 kiểm lại enrichment/recovery và các checker legacy, giữ nguyên raw gate | A3/CW1 |
| Candidate R15 độc lập | Source và fixture được chuẩn bị để A5 đối chiếu | A5 lấy artifact từ thư mục đã duyệt, xác minh tree/patch/OCR, chuyển A3 chạy replay; A3 giữ VETO | A5/A3 |
| Chrome Add-on/PDF.zip và quota thật | Môi trường/authority ngoài fixture chưa có | Kiểm thử bằng channel normal được duyệt khi có, không lách | A3/A8 |

Không production/merge/deploy/SQL dùng chung, không đổi dữ liệu thật, không task mutation.
