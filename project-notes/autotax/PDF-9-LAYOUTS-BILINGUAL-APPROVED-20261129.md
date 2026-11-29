# AutoTax — 9 bố cục PDF song ngữ — owner approved 29/11/2026
## Quyết định và phạm vi
Owner đã duyệt bản 9 PDF song ngữ Việt–Anh ("ok r") và yêu cầu agent đang build Add-on hoàn thiện tích hợp. Đây là duyệt bố cục và cho phép tích hợp vào candidate, không phải xác nhận production hay phát hành chính thức. Thay thế các bản demo PDF trước đó; ngoại lệ mới đối với freeze mẫu PDF chỉ áp dụng 9 bố cục đã duyệt, không thay đổi logic lấy dữ liệu, chữ ký, nguồn PDF gốc, Cloud, Tendoo hay Excel.

## Tài nguyên bền vững (Drive của owner, không thay đổi quyền chia sẻ)
- [AutoTax_PDF_Song_ngu_Ma_nguon.zip](https://drive.google.com/file/d/1XHll-EJyHLezXD8mLYi8ZD5KiMxprnMh/view) SHA256 6fd44372eb94e5566e4a17c750554f7486d48d0026b0318cedbaf983770412af. Gồm autotax-pdf-song-ngu.patch (SHA256 8cf0ca97887c52fdde031ec9d1ec05adf43a2597e19b9c68317280267859d841), README-CHO-DUYET.md, test-receipt.json. Không chứa font riêng hoặc XML khách.
- [AutoTax_9_PDF_Song_ngu.zip](https://drive.google.com/file/d/1ujKfasB97pZEkzCXNgqt3VmfdfXat1ra/view) SHA256 9898ee4e1bb027c453dc7c53108f2d5c1ac7b2f86f8c9aaca8b6421f358219af. 9 PDF/10 trang; tài liệu nghiệm thu riêng tư, không commit PDF/XML khách lên GitHub. Không đưa dữ liệu khách vào fixture phát hành.
- Web base theo checkpoint 271bc769427cc624b9463da6420ba9197845ff14, docs/web/pdf.js blob 67eb2497f034097619eb2dfb69462599f086e808. Candidate patch thay 1 file, Git blob viết tắt b5f19f4, SHA256 renderer 89151e24782482c0bddf777d3e0f8e9fe784d7d735a0399ee269a6e04f595b19. Không phải commit trên Web/Add-on. Font Git blobs Tinos Regular c4d20ad39ed642a3bde0d05aa3f36e441e759775, Bold 94a5d32e7c107cdf9c26219b659ff2285d30d490, Italic e9b4eb2a4f090ab2c1d19864c652280770866fd2. Giữ cách load font bản Extension.

## 9 mẫu chính xác
1. GTGT thường (200×287 mm, 2 trang fixture, XML thật).
2. Bán hàng thường (200×287, dữ liệu mẫu).
3. Biên lai thu phí/lệ phí (200×145, mẫu 50.000).
4. Phiếu xuất kho hàng gửi bán đại lý (200×287, mẫu).
5. Phiếu xuất kho kiêm vận chuyển nội bộ (200×287, XML thật).
6. Tem vé bán hàng (200×289, mẫu 50.000).
7. Tem vé GTGT (200×287, mẫu 50.000).
8. GTGT máy tính tiền (200×287, XML thật).
9. Bán hàng máy tính tiền (200×287, XML thật).
Các số tiền 50.000 là dữ liệu nghiệm thu, tuyệt đối không hard-code vào logic thực tế. Nhận diện KHMSHDon và ký tự thứ 4 của KHHDon (bỏ tiền tố mẫu số nếu có): 1/2 + M => MTT; 6+N/B => kho nội bộ/đại lý; 5+G/H => tem vé GTGT/bán hàng. Mã ngoài các nhóm đã hỗ trợ giữ renderer cũ. Không suy diễn biên lai từ mã hóa đơn khi chưa có schema thật.

## Yêu cầu bất biến
- Thứ tự và vị trí tương đối nhãn theo 7 PDF mẫu, 2 biến thể MTT dùng cùng bố cục. Căn giữa tiêu đề/nhãn cột; tiếng Việt in đậm và tiếng Anh chú thích; giữ giá trị XML, không dịch tên riêng/tên hàng/số tiền bằng chữ. Tự giãn bảng và hàng, số căn phải, không cắt chữ số, không tự làm tròn mất dữ liệu. Bỏ viền đen bao trang. Vị trí tuyệt đối được điều chỉnh theo nội dung; không có claim pixel-identical với 7 nguồn.
- GTGT 11 cột, CK % và tiền CK, tổng trước CK, tổng CK, tiền trước thuế, thuế, tổng thanh toán và số tiền bằng chữ. Không trừ CK 2 lần, giữ tổng XML và signed adjustments. Phân biệt thiếu giá trị với 0. Không dùng số mẫu làm dữ liệu thật.
- Giữ nguyên Tinos, trống đồng và tick nhúng, khung chữ ký xanh lá, dòng Signature valid theo UI hiện hành, không thay cơ chế xác thực. Dòng này là nhãn hiển thị, không chứng minh chữ ký số hợp lệ; không giả tạo signer/thời gian ký hoặc tuyên bố xác minh khi chưa có bằng chứng. Không biến fixture thành hóa đơn hợp pháp.
- Giữ cảnh báo đỏ nguyên văn, chân trang, mã tra cứu, NCC, số trang, dòng “Hóa đơn ký hiệu … số … (tiếp theo)” và lặp tiêu đề bảng khi phân trang. Watermark cân đối cho khổ nhỏ, scale nội dung 1.055 như AutoTax. Không chỉnh PDF gốc nhà phát hành.
- PDF gốc NPH nếu có phải THAY PDF dựng trong cùng PDF.zip, mỗi hóa đơn đúng 1 PDF; không dùng PDF CQT làm fallback; không lưu PDF/XML vào Supabase. Giữ quy tắc tên file đã chốt. Không thêm luồng gọi thuế riêng hay sửa Cloud/Excel/Tendoo.

## Kết quả và giới hạn
Receipt trong ZIP ghi node --check, git apply --check, git diff --check, render Chromium 9/9 / 10 trang, kiểm tra kích thước, totals, pagination, footer, signature layout, sample label, page bounds, CRC; legacy JSON byte-identical khi không bật cờ. Phiên bàn giao đối chiếu ZIP CRC và SHA256 9/9 với receipt đều khớp. Chưa chạy lại Chromium hoặc full build trong phiên ghi memory.
Patch dùng lookup.referenceLayout === true để opt-in; mặc định không đổi luồng hiện hành. Biên lai chỉ có fixture harness, chưa mapping XML thật; JSON detail mới chưa được hỗ trợ đầy đủ. Cần port và tích hợp caller thật, xác minh các schema, không ship fixture bypass. Chưa test đầy đủ điều chỉnh/thay thế, Add-on/Web/Lite live, actual PDF.zip, chưa merge/deploy/release. TEST/NO-GO cho production. Không dùng GitHub Actions.

## Prompt agent tiếp theo
Tiếp tục từ HEAD thực tế của nhánh Add-on agent đang build, đọc AGENTS.md, CHECKPOINT.md, latest handoffs và tài liệu này. Checkpoint trước: fix/unified-addon-excel46-20261129, 0b228e1c211d965ef7f11f27070212c0e68f642b; không reset HEAD đang tiến triển hoặc dùng tax/main cũ. Chỉ một Add-on official/. Tải 2 ZIP Drive ở trên qua quyền owner, kiểm SHA256/CRC. Đối chiếu patch với Web base và official/web/pdf.js của candidate; port đúng phần renderer, giữ local font loader, manifest.key/ID, signing và build. Kiểm tra git apply --check trên đúng Web blob trước; không apply mù vào Add-on có base khác. Tích hợp flag referenceLayout ở caller PDF dựng đã xác định, áp dụng cho loại hỗ trợ từ dữ liệu thật, không bật fixture mode production. Xác minh schema biên lai và các mapping thiếu từ dữ liệu hợp lệ; thiếu bằng chứng thì giữ fallback renderer cũ và ghi blocker. Chạy hồi quy, test XML thật trong sandbox riêng tư và fixture synthetic, đủ 9 mẫu, nhiều trang, CK, số tiền dài/thập phân, mixed tax, KCT, điều chỉnh/thay thế, JSON detail, non-target unchanged, font/chữ ký/watermark/footer, actual PDF.zip ưu tiên NPH và không trùng. So sánh 9 PDF owner đã duyệt. Đồng nhất Web/Lite/Add-on theo phạm vi được duyệt, không overwrite thay đổi của agent khác. Giữ các kiểm thử Cloud/local/Tendoo/Excel 46/62 và các quy tắc đang build. LOCAL BUILD ONLY — tuyệt đối không dùng GitHub Actions. Nếu đủ QA, chuẩn bị candidate và gói test đúng version; chưa phát hành/merge main/deploy khi chưa có nghiệm thu thực tế và quyền rollout. Ghi exact SHA, file changed, build/test receipts, hashes, blockers và prompt bàn giao vào ai-memory. Không đưa XML/PDF khách hay khóa ký vào repo.

## Quy tắc cố định — chữ ký hiển thị PDF dựng (owner xác nhận lại 29/11/2026)

- AutoTax không cần thực hiện xác minh mật mã chữ ký số để dựng, xem hoặc xuất PDF dựng. Không đặt điều kiện signatureVerified/verified===true hoặc gọi dịch vụ verify chữ ký để quyết định hiển thị tick xanh, khung chữ ký xanh lá và nhãn “Signature valid” theo mẫu đã duyệt. Đây là thành phần trình bày của bản dựng, không phải kết quả xác minh mật mã.
- Giữ nguyên dòng cảnh báo đỏ đã duyệt, thể hiện bản PDF dựng chỉ dùng để tham khảo; không xóa, che khuất hoặc thay đổi cảnh báo. Không tuyên bố PDF dựng có chữ ký số đã được xác thực, không tự tạo thông tin người ký hoặc thời điểm ký khi thiếu dữ liệu XML/JSON thật.
- Áp dụng cho Web, Lite và Add-on hợp nhất, trong đúng phạm vi mẫu được duyệt. PDF gốc nhà phát hành giữ nguyên byte, chữ ký và nội dung; vẫn thay PDF dựng trong cùng PDF.zip, không dùng PDF CQT dự phòng.
- Tiêu chí hồi quy cũ yêu cầu verified-only tick trong tests/v32/pdf-signature-layout.test.mjs không còn là yêu cầu nghiệp vụ của renderer PDF dựng. Khi được giao sửa test, thay bằng kiểm thử đầu ra thực tế: tick/nhãn đúng mẫu không phụ thuộc cờ verify, cảnh báo đỏ còn nguyên, dữ liệu người ký không bịa, PDF gốc không sửa. tests/pdf-tick.test.mjs phải kiểm tra đầu ra mỗi nhánh thay vì ép chỉ có một điểm gọi hàm trong source. Không xóa các kiểm tra độc lập còn hợp lệ.
- Quyết định này làm rõ và ưu tiên hơn các handoff cũ về chữ ký hiển thị. Không áp dụng cho xác thực tài khoản, quyền Cloud, kiểm tra định dạng/nguồn PDF hoặc chữ ký thật của PDF gốc. Không thay đổi mẫu khác, không triển khai hoặc sửa mã ngoài phạm vi. NO GITHUB ACTIONS / LOCAL BUILD ONLY.

## Owner clarification — loại bỏ vĩnh viễn verify chữ ký của PDF dựng (29/11/2026)
- Xóa hẳn mã kiểm tra verify chữ ký và các nhánh hiển thị phụ thuộc verify khỏi renderer PDF dựng, kể cả PDF/PNG cho Tendoo AI; không chỉ đặt cờ false, không khôi phục trong tương lai. Không yêu cầu xác minh mật mã mới để xuất PDF dựng.
- Tên trong khung chữ ký: ưu tiên tên chủ chứng thư đọc được từ XML của người bán (DSCKS/NBan, X509SubjectName: CN, nếu thiếu CN thì O); nếu không đọc được thì lấy tên đơn vị bán hàng từ XML NDHDon/NBan/Ten. Không lấy tên người mua hay chữ ký CQT. Khi chỉ có JSON chi tiết, dùng thông tin người ký/người bán và ngày ký thực tế được nguồn cung cấp. Ngày ký lấy SigningTime/TgKy/NgayKy của người bán, không dùng ngày lập thay ngày ký. Nếu thiếu dữ liệu ngày ký ghi rõ không có ngày ký.
- Giữ tick xanh, khung xanh, nhãn Signature valid theo mẫu và nguyên văn cảnh báo đỏ. Nhãn là trình bày của bản dựng, không phải bằng chứng xác minh chữ ký số. Không bịa thông tin. Không chỉnh PDF gốc hoặc kiểm tra xác thực tài khoản/quyền Cloud. Không thay đổi luồng nghiệp vụ Tendoo/Excel/Cloud. NO GITHUB ACTIONS.

## Owner-approved DER subject fallback (29/11/2026)
- For rebuilt PDF/PNG only: prefer seller DSCKS/NBan X509SubjectName CN then O; when absent/unreadable, read subject CN then O from the embedded X509Certificate DER; if unreadable, unsupported or missing, fall back to seller name from XML NDHDon/NBan/Ten. Do not select CQT/buyer certificates. Read actual signing time only. No cryptographic verification, certificate validity/trust/OCSP/CRL checks, network, new external libraries or persistent cache. This is metadata parsing only. Do not introduce into list scans or XML retrieval.
- Owner pauses Add-on packaging/build pending optimization handoff prompt. Continue targeted local diagnostics/tests only, no ZIP/CRX/release/deployment; permanent NO GITHUB ACTIONS. Keep working functions and approved template unchanged. Latest separate color preview is not integrated in this DER change.

## Owner-approved receipt and PDF color correction — 29/11/2026
- Biên lai XML BLai/DLBLai/NDBLai: Vietnamese only, keep fixed existing Signature valid display label and original red disclaimer; use actual TCTPhi, TCNBLai, DSTPhi, TToan and DSCKS/TCTPhi; never map from fixture values. No signature verification, metadata CN/O -> DER -> collecting unit name; actual signing date only.
- Approved nine rebuilt layouts: title, invoice number, red warning and tick use #FF0000. Preserve exact tick geometry and alpha, no movement and no internal signature-box divisions. Signature text/frame remain green; existing other layouts and issuer PDFs unchanged. No CQT fallback. No change to Tendoo AI renderer styling.
- Owner pauses Add-on build/package until optimization handoff. NO GITHUB ACTIONS. Local scoped tests only; no official release or production rollout.
