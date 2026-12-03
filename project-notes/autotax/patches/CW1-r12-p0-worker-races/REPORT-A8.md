# REPORT A8 · P0 worker races và export boundary

**LOCAL BUILD ONLY · TEST/NO-GO · A3 VETO · NO GITHUB ACTIONS.** Đọc ACTIVE-TEAM tại `8d9137e65328a7b5131360d3facbe754894590dc` và đối chiếu main `feaa66720ec64c7301cb3d87f7712cbbc40843db`. Handoff `6809503cb4192798c674171f96961f76dfd7f7a1b446cde5c03c63203d9d8d88` đúng bộ đã nhận; kiểm lại 4/4 inner SHA-256. Ba patch đã tích hợp đúng preimage ở receipt `129662062e1766b49476b2993068480954c9707c`. Lượt này 0 lần áp lại patch bàn giao hoặc DRAFT2.

Web tree giữ `9635077109e9f5fd4a05f4a99aafc77e9439b84d`. Add-on từ `1cac153c5cfc3c2eefb245423ac474efea22c458` sang `226a218da718e43e7c0c570e6b15f158e879bb57`, commit lab `4089b9bb7a0841fded2303f6b27f3cb3cee3059d`. Chỉ sửa `background.js` và `tendoo-direct-api.js`, đều trong quyền writer. Node syntax và diff check PASS. Manifest/key, runner, zip-batch, sink và PDF HARD LOCK giữ byte đúng.

## Trước/sau đủ 13 hạng mục

| # | P0 | Trước | Sau phiên này |
| --- | --- | --- | --- |
| 1 | Logo V13 | Tĩnh PASS 2/2 và WAR | Kế thừa PASS. Visual Add-on BLOCKED. |
| 2 | Dọn tài nguyên trùng | A1 PASS đúng path | Kế thừa PASS. Web retirement NOT_RUN. |
| 3 | Một tài khoản | Relay 8/8, paired VM 2/2 | Paired VM rerun **2/2 PASS** vì worker đổi. Relay không đổi byte, giữ 8/8. Chrome Add-on BLOCKED. |
| 4 | Phiên, token, đa tab | PWA 28/28 mỗi scope với compatible rollback | Kế thừa PASS. Hai race ticket chuyển document kiểm riêng ở dòng 9. MV3 thật BLOCKED. |
| 5 | XML cache | PASS XML giả/IndexedDB qua đổi worker; Cloud raw 56/67 | Giữ kết quả cũ. A8 chạy lại baseline Cloud503 4/7 PASS, 3 FAIL. DATA365 suite FAIL ở bước khởi tạo. A3 cần chốt hai nhóm này. |
| 6 | MST hàng loạt | Web 7/7 mock, A4 12/12 | Kế thừa PASS. RPC thật NOT_RUN. |
| 7 | Quyền/quota | Seller alias fail closed; quota 1GB thật NOT_RUN | Kế thừa. Chưa có hợp đồng seller-aware/QA runtime được xác nhận. |
| 8 | Root/Lite/PWA/RAM | Warm, SHA cache, tamper và cap PASS | Kế thừa PASS; Web tree giữ đúng. |
| 9 | Tendoo | A6 verifier 41/41 mock; A3 có 2 race RED | Fixture trên exact code **3/12 → 12/12**, bao gồm 2 RED tương ứng. Hook ghi **3/3**, verifier A6 cập nhật pin **41/41**. MV3/provider thật NOT_RUN/BLOCKED. |
| 10 | PDF.zip | ZIP giả PASS; A2 có 4 RED ở sink | Tái hiện trên tree hợp nhất **3/7 PASS, 4 FAIL**. Giữ renderer, ghi tệp thực NOT_RUN. |
| 11 | Excel42/46/62 | 4/4 XLSX giả PASS | Kế thừa PASS. UI thật BLOCKED với Add-on. Export sink dùng chung vẫn FAIL bốn ca mock. |
| 12 | Regression | Web raw 141/154, 13 FAIL | Giữ sổ raw. Kiểm các suite bị ảnh hưởng như dòng 3 và 9. |
| 13 | Tích hợp/build | Web offline build PASS, Add-on tích hợp đúng | Build Web được kế thừa vì tree giữ nguyên. Candidate Add-on mới syntax PASS và QA mock như trên; A3 VETO vẫn giữ. |

## Runtime, mock và raw

- Runtime Chrome Web/PWA gồm offline, update, đa tab và rollback tương thích, kế thừa từ receipt trước với exact tree Web như trên. Chrome Add-on vẫn **BLOCKED**, giao dịch provider thật **NOT_RUN**.
- Số liệu Tendoo, replay export, paired Auth và verifier là mock/VM. Web raw 141/154 là sổ các test gốc với 13 FAIL, tách riêng khỏi các kết quả mock được điều chỉnh theo candidate.
- Đối chiếu thêm biên bản A8 `aa566f64313fb6c75c075cd0dd2bad8655d67ff5` và log baseline `bd9e34ff2a5361331d5c51eccff7253eee16d71f`. Giữ chính sách tạm thời A8 cho Cloud503 và DATA365, chờ A3 xác nhận hành vi trước khi thay đổi.

## Hành vi và giới hạn

- Worker nhận ticket từ frame trên cùng với Chrome `documentId`. Giữ nguyên ràng buộc tài khoản, nhà bán, MST, ticket, cửa hàng và job. Cổng gửi của direct nhận kiểm tra journal mới và Skip, chạy dưới thứ tự **Auth rồi journal**, xác minh lại document trước khi bắt đầu gửi. Fixture xác nhận hai khóa đã nhả trong lúc chờ phản hồi provider giả.
- Khi mở phiếu nhập, lệnh điều hướng nhắm vào document gốc và kiểm lại route trong chính document trước khi gọi `location.assign`. Với lệnh gửi, bước kiểm document cuối vẫn đi qua ranh giới Chrome và worker; các fixture chứng minh hai ranh giới await đã báo cùng ca document thay thế, chưa chứng minh Chrome/provider có tính nguyên tử liên tiến trình.
- App kế thừa chế độ kiểm dữ liệu giả. Môi trường Chrome Add-on vẫn BLOCKED theo biên bản trước, nên không mở lại bằng đường khác.
- EXPORT-01..04 đều tái hiện. Ca logout lúc chờ quyền, logout lúc chờ handle và cancel/restart lúc chờ quyền có **một write và một close giả** dù ACK cuối từ chối. Ca logout lúc chờ data URL có **một dispatch giả**. Kết quả dùng zip và sink thật trong VM, browser/file system mock. `download-folder.js` blob giữ nguyên, SHA-256 `6c85b9a2bf7eeb1311bf094388ebb9e0af814295af40e8139f54464d08d7b2e3`.

## Evidence và phần cần hỗ trợ

Patch `CW1-Tendoo-ticket-document.patch` SHA-256 `35f6f950375136d5d358f7ff9ccf9e394499041705f0322a181e4b71f116b12d`, preimage Add-on `1cac153c5cfc3c2eefb245423ac474efea22c458`, reverse check PASS. Log tổng hợp và script ở workspace `/workspace/cw1-p0-r12/evidence`; SHA-256 tại `LOCAL-ARTIFACTS-SHA256SUMS`. Candidate Add-on nằm trong Git local. Build Web local từ phiên trước, cùng exact tree.

**A8** xem xét chỉ cấp writer cho sink `download-folder.js` để truyền token scope từ ZIP/file tới biên ghi. Thiết kế đề xuất kiểm scope ngay sau restore, permission, handle, createWritable và data URL; kiểm trước write, close và browser dispatch; abort writer trước commit khi phát hiện stale; lỗi stale không chạy nhánh fallback. Worker download dispatch cần review cùng ngữ cảnh sender hiện có, tránh thay hợp đồng các caller không thuộc ZIP. Không hứa hoàn tác sau tác vụ đã commit. **A3** rerun độc lập hai RED worker trên Add-on final và bốn RED export ở trên, ưu tiên môi trường Chrome được phép. **A4/A8** vẫn cần chốt quota seller-aware. Giữ lịch sử raw 13 FAIL và VETO.
