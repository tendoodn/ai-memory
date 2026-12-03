# REPORT A8 · CW1 · R15 PostgreSQL và bàn giao nguồn

**PARTIAL · TEST/NO-GO · A3 VETO.** Phiên gốc thủ công. Main AI Memory đọc tại 5f6c863f54c068a7f1fcedbc3a69a9a779018437. A4 candidate 52d6642a65933ab2456bc0e987c16ad4e90e53ee, bootstrap 28c3eca05b78bd54abcfa508d882dffa1c054c86. Áp dụng Supabase, Supabase Postgres Best Practices và AutoTax Atomic Engine khi kiểm preimage, khoá, phạm vi dữ liệu và rollback. Nhà cung cấp package Debian xác minh bằng InRelease đã ký, index SHA và ba .deb. Không cài system packages, không dùng database có sẵn.

## Tiến độ và kết quả

Mẫu số phiên gồm 5 nhóm: chốt đầu vào và source, PG runtime, forward/rollback và matrix PostgreSQL, đóng graph writer/reset_at, tích hợp V130 và xử lý raw. Đầu phiên 0/5 nhóm mới hoàn tất, cuối phiên **3/5 (60%)** của phạm vi phiên. Writer graph và tích hợp/raw còn mở. Tỷ lệ hoàn thành toàn bộ 13 hạng mục P0 không có mẫu số được nghiệm thu mới.

| Suite | Đầu phiên | Cuối phiên | Tỷ lệ và bao phủ |
|---|---|---|---|
| A4 model SQLite | 24/24 mock kế thừa | Giữ nguyên | 100% model, không cộng vào PG |
| A4 test gốc, PostgreSQL | NOT_RUN | Bản gốc FAIL forward ở CASE; bản sửa cú pháp PASS bộ replay gốc | 1 lần forward gốc đã chạy, giữ log. Hai stage forward/rollback và replay sau sửa có log riêng |
| PG17 matrix V130 | NOT_RUN | 15 PASS, 1 FAIL sau sửa cú pháp. Bản sửa canonical cuối 18 PASS, 0 FAIL, 0 SKIP | 100% pass, 18/18 case thực thi trên PostgreSQL 17.12, schema và dữ liệu synthetic |
| 8 retry đồng thời | NOT_RUN | 1 debit và 7 reuse, nằm trong suite PG | Không cộng lặp |
| Raw Web R15 | 139 PASS / 15 FAIL | Giữ nguyên exact tree và log R15 | 90,26%, 154/154 đã chạy phiên R15. Không rerun cùng source |
| Cache/quota client/reset R15 | 8/8, 12/12, 8/8 mock | Kế thừa exact tree | Không tính là V130 frontend ACCEPTED |
| R15 build và OCR | Web local PASS; OCR 4/4 | Giữ exact source và receipt đã build. Không rebuild source không đổi | Runtime PG mới xác minh dependency 3/3 và 5 binary version |
| Writer graph/rollback trên catalog đầy đủ | NOT_RUN | Các v118/v119/v130 thực thi trong fixture; writer admin/xóa MST/lot, full reader graph, policy reset_at monotonic chưa xác minh đầy đủ | N/A cho production-equivalence; không suy diễn từ fixture |

Runtime native PostgreSQL 17.12 Debian amd64. Cluster mới user thường, Unix socket mode 0700, listen_addresses rỗng. Log xác nhận inet_server_addr NULL. Matrix kiểm hai seller cùng/khác lô, ACK exact, atomic rollback sau debit, quota hết và partial denial, owner/MST, ACL/RLS/search path, legacy unknown, concurrency/mixed-version, rollback trước dùng và stop sau khi có lịch sử. Đã xác minh rollback phục hồi 2 MD5 RPC preimage và xoá cột bổ sung khỏi fixture. Operational stop thu hồi execute V130, giữ ledger, số dư và legacy fences. Không thực thi SQL trên staging hoặc production.

## Thay đổi thực tế

- Bản input A4 SHA-256 3444cc3e33249002cb910b12a0f52e6ebe90164337a2536b49f447a213f779f9, 21/21 file checksum. Bản gốc PostgreSQL lỗi parse biểu thức CASE. Sửa generator và forward SQL bằng ngoặc rõ nhóm, không đổi predicate.
- Sau sửa cú pháp, thử PG phát hiện cùng seller với invoice 124 và 00000124 bị tính 2 lượt. SQL candidate local cuối áp đúng chuẩn khóa đã có tại Web Cloud: series uppercase và bỏ số 0 đầu của số hóa đơn thuần số. V130 trả ACK canonical. Legacy fence tra cùng dạng khóa và hai expression indexes hỗ trợ đối chiếu; lịch sử giữ nguyên NULL seller, mã và số gốc. Thử legacy padded/lowercase, mixed-version và operational stop đều PASS trong fixture. V118/v119 ngoài khóa bị fence vẫn dùng logic cũ.
- Source sản phẩm không sửa. Web R15 commit bbca8db9eb5f1c15fb25c88024da064d0fd41586, tree 05309182363f2991c592fadc8bc8e54f62aee7c6, 562 file; Add-on R13 commit 39b8e521725336e789dc51c7907c53336bfda6a6, tree 6801dc8eed28154ed19039503be3ce115f00df66, 129 file. Patch Web R14→R15 SHA-256 56e0f0f9ca79d2b2ca58a6a0d9359b6fca53640791f9642a1ce30f065d801e6c. Không chuyển RPC client sang V130. Không sửa assertion raw hay thay build đã xác minh. PDF HARD LOCK giữ.

| SQL candidate local cuối | SHA-256 |
|---|---|
| forward.LOCAL-ONLY.sql | f2a05e0d6b69580c75e8d1b4af8e4710e7b75fea9e341d868e86fcaab37ef305 |
| rollback-before-use.LOCAL-ONLY.sql | fd958b2368f7a5d20ecbfab92a134c111846dc013c71c68738a0dc2c16fb8a7a |
| operational-stop.LOCAL-ONLY.sql | 7720344f1b9274d12aad6fc276b3c4d736b542bb671f9ec7ab760919ec45db70 |

## Còn mở và bàn giao

- A4 rà provenance seller và canonical ACK, inventory writer/xóa MST/admin/lot, các độc quyền ACL/FK và migration locks trên catalog tương thích. Source repo R15 có reader activity_v209, consumption_v206, hard delete_v211, và legacy quota RPC. Thử fixture không xác nhận đầy đủ writer/dependency của catalog thật. File còn thiếu là snapshot/catalog all-writer và bằng chứng writer ordering cho reset_at. A4 đã xác minh timestamptz DEFAULT now(), chưa xác minh đơn điệu, giữ logic stale fencing hiện có.
- A5 xác minh gói source 691 file không đổi, SQL candidate/patch, runtime ngoại tuyến và log, chuyển A3 qua kênh đã duyệt. A3 chạy lại forward/rollback/stop và 18 case PG độc lập. A8 xem canonical ACK và mixed-version trước tích hợp application. Chrome Add-on/PDF.zip thực vẫn BLOCKED, 15 raw chưa đóng. Không đo benchmark mới.
- A2 nhận exact source R15 để đo P1 trên nguồn đã xác minh. Không mở phiên khác, không đổi cấu hình Automation. FREE ONLY, LOCAL BUILD ONLY, NO GITHUB ACTIONS, PDF HARD LOCK, NO MERGE/DEPLOY, NO SHARED DATABASE MUTATION.
