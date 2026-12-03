# Ca nghiêm trọng AutoTax — Web/Lite/PWA và đồng bộ đăng nhập Add-on

## Kết thúc P0 theo Owner

Ngày 03/12/2026 ICT, Owner xác nhận nhiệm vụ P0 đã hoàn thành, bao gồm đồng bộ đăng nhập, yêu cầu lưu sự cố và chuyển sang cập nhật giao diện Add-on. Web production đã chốt `tendoodn/hddv@822edbff556e087c6ff143fbfd4d34e6404ad102`, tree `3b439bc5cbb0983c3000f96e4ab0d2645f34628a`, Cloudflare Pages `bc3b046f-6919-42d7-8916-cb0333a7ed18`, canonical thành công lúc 16:45:31 ICT. Không phát hành Add-on mới trong phiên bàn giao này. AI Memory main dùng để đối chiếu `19fd4538651d5be9bdfa6c2e0373ffafdcabf124`. Ghi Owner acceptance tách khỏi số liệu QA đã thực sự thực hiện.

## Triệu chứng và chẩn đoán khi tái diễn

1. **Form nhận thao tác nhưng đứng im sau khi nhập đúng.** Đối chiếu cùng khoảng thời gian theo password grant thành công, GET xác minh và REST có quyền. Nếu grant và xác minh đã thành công mà workspace không mở, kiểm tra lock của Auth SDK giữa tab/PWA cũ và mới. Đã tái hiện form bị khóa sau hai bước máy chủ thành công khi tab cũ giữ Web Lock. Bản sửa `b772ce6b` đổi namespace lock của trang cập nhật và giới hạn thời gian chờ interactive handoff, giữ khóa giữa các tab cùng phiên bản, storage key, broadcast channel và kiểm tra owner/action. Test Chromium + auth fixture giữ khóa tab cũ vẫn truy cập được RPC bảo vệ; ca lock cùng phiên bản bận phải trả nút để thử lại. Khi nguyên nhân là lock, đừng tăng timeout vô hạn hoặc yêu cầu xóa dữ liệu.
2. **Trang tra cứu đang dùng được nhưng vào /signin thì hiện lại form.** Phân biệt có lệnh logout/xóa session hay chỉ UI quay về form. Đã tái hiện credential còn nguyên nhưng GET user bổ sung trên /signin trả 403. Bản sửa `822edbff` chỉ đọc credential lưu để chọn URL workspace cùng origin trước khi tạo client trên trang signin. Workspace vẫn sở hữu phục hồi phiên và kiểm tra quyền; giữ form khi password recovery/OTP/callback hoặc workspace yêu cầu đăng nhập lại. Kiểm thử regression phải xác nhận token giữ nguyên, không có GET phụ ở /signin và tiếp tục truy cập RPC bảo vệ giả lập. Không bỏ kiểm tra phía máy chủ hoặc coi credential local là quyền truy cập.
3. **Điện thoại/PWA màn hình trống hay không bấm được.** Xác nhận đúng Cloudflare canonical, HTML Auth JS, Supabase SDK, Root/Lite worker và asset URLs theo SHA. Kiểm tra cùng profile đã có SW cũ, một profile sạch và đường /login cũ. Đã phát hành bản chuyển /login về /signin, dùng một luồng Auth, phục hồi mobile pinch và nâng version cache static. Fixture Chromium đã cập nhật worker cũ, chạm đăng nhập và đăng xuất, đối chiếu dữ liệu local còn nguyên. PWA không kiểm soát việc chụp của hệ điều hành. Không xóa hồ sơ, dữ liệu hóa đơn, IDB, OPFS hoặc cache của ứng dụng khác để xử lý Auth.
4. **Web/Add-on mất đồng bộ một chiều.** Phân biệt thao tác rõ ràng với snapshot thụ động. Xác nhận đúng owner, epoch/revision, dấu hành động gốc, đường iframe → top-level relay và ACK. Test hai chiều, đăng nhập lại, tab khác, chỉ Web, dấu đăng xuất cũ và tài khoản khác. Giữ một tài khoản đồng bộ, selection MST độc lập, không ghi đè phiên mới từ callback trễ. Nếu phiên đang dùng bị lỗi, phân tích mã server và dữ liệu aggregate, không thu token, mật khẩu, HAR/Performance hoặc phân loại lỗi mạng là logout.

## Bằng chứng để đối chiếu

- Web hotfix đơn giản và Web/Add-on relay mô phỏng, build, patch và log `cbfd00d272056fd6364eaa245f24f9226d02593e`.
- Phát hành production đầu và bộ QA Windows `602e1c64c108f9723964aebbb93b655135d7b275`.
- Bản phục hồi dựa trên mốc Web 30/11, giữ R28, PWA và cửa sổ kiểm thử hơn hai phút `fbc2e296e70e49b37cd9961f4b465cf4311045b3`.
- Repro lock và hotfix production `9a491fa6f9377a6b96fcc202d316d4742024ee30`.
- Repro /signin với phiên sẵn có, patch, SHA256, build 79/79, Chromium test Auth fixture, smoke production `4df99394020c71b8b07ade32004104604a0b3692`.
- Bản ngày 30/11 `78269681aa5e55910c3fdaf0862dc0263a98f336`, Cloudflare `7176ac19-a726-48f2-8930-310f2f20da19` nghiên cứu để khôi phục hành vi. Bản liền trước live hiện tại `b772ce6b`, deployment `06695930-d646-4b38-b1e9-0747013b0f55`. Không dùng mốc lịch sử để ghi đè PDF hoặc cập nhật nghiệp vụ sau đó.

## Các nhãn QA cần giữ

Owner đóng P0 theo nghiệp vụ. Chưa có ghi nhận độc lập REAL MV3 trong Codex hoặc điện thoại vật lý trong các lượt trên. Chrome Codex bị chính sách quản trị chặn Load unpacked. Báo cáo A5 `03b3106e86bdd9efbc35df53aece99bc548495eb` giữ RED2 mô phỏng mixed-version ở simple5; không coi đó là sự cố production đã xảy ra, hoặc tự đổi thành PASS với head mới khi chưa replay độc lập. A3 VETO vẫn áp dụng cho gói Add-on/interface mới. Không tự mở phiên, không sửa lịch, không dùng GitHub Actions và giữ PDF HARD LOCK.
