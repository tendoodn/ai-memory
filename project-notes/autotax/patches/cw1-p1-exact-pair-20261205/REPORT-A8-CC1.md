# REPORT A8 + CC1 — Cặp nguồn P1 để review độc lập

TEST-NO-GO · P0 retained · P1 closeout/HOLD · P2 HOLD · P3–P5 paused.

CW1 ghép đúng Web R1 và Add-on R2 đã được A8 chỉ định từ dispatch `1c83e49db59420f3cfd3c6192243da936ca0f968`. Hợp nhất revision `20261205-final-core1` giữa Root, Lite, hai service worker và các caller MST. Add-on giữ manifest/Extension ID gốc. Patch và bundle trong thư mục này là ứng viên local để A8 review, cặp chưa được khóa để nghiệm thu.

- Web `1822ccd3ec92defdc294763ca60c12d4dc192220`, tree `93086b3a4b016ffc131e86853c5d612fb384777b`. UI 12/12 postimages khớp khi hoàn tác riêng cache tags trong phép so sánh. Build local staging bằng Node 24.22.3 đạt với 343 tệp. Giữ raw log của hai lần build fail do guard cũ vẫn yêu cầu viền LED của nút đã được A8 thay. Guard mới kiểm đúng SHA256 của CSS A8, đúng nút u447 và giữ kiểm tra hiệu ứng logout/export. Đây là thay đổi ở bộ build, không thay đổi UI đã duyệt.
- Add-on `a9b5c020b83fee8993eb06167510b799ff2a1c33`, tree `d6a60636d1f86c27b8e37c9db941676ac4842d53`. Manifest 134/134 khớp chính xác A8 `71149adbc39324cfa3aa912c3a7c15a33be6319c72f0a4fbffe8b40520a41773`. Đúng hai path khác so với candidate CC1 từng đo là `background.js` và `web/interactive-hover-v1.css`. Side Panel 9/9 MOCK, chưa chạy MV3 thật cho cặp này.
- CC1 R5b `fbf73fb57036185303840e29ca3211367c6afa4f` khớp 30/30 SHA256. Báo cáo writer 60/69 và MV3 service worker 8/8 trên bản trước, giữ provenance. P1 engine 20/20 trên PostgreSQL cô lập từ CW1 R5 vẫn áp dụng cho phần lõi byte-identical. Không bật P2, cancellation hay Legal08 mới.

## Phân công dứt điểm P1

1. **CC1 review độc lập cặp này ngay.** Review pre/postimage, revision/cache Root/Lite, V2 writer fence, login bằng mật khẩu và owner switch, không có legacy REST write fallback. Review riêng hai thay đổi ở build guard. Chạy delta Windows MV3 trên đúng Add-on này, ưu tiên Side Panel đổi tab/cửa sổ, đóng/mở lại và restart, giữ kết quả lịch sử 8/8 theo đúng version đã đo. Không sửa source CW1.
2. **CC1 xử lý chặn backend.** RED-2 xóa tài khoản có Combo phải thành công toàn vẹn trên cả admin và Auth cascade. RED-3 có bằng chứng fixture mất slot khi restore gói đã trả tiền. A8 cần exact read-only body của adjust-package và purge routines để phân loại RED-3/L3 và CC1 sửa theo mục tiêu. Chốt chính sách OBS-1 với Owner nếu admin cấp lại có thể ghi đè trạng thái từ chối rõ ràng. Không chạy SQL live. Legal idempotency và P2 vẫn là luồng riêng.
3. **A8 khóa cặp, chuẩn bị môi trường và tài khoản TEST.** Xác minh Auth thật, quyền owner/snapshot/replace, ẩn activation P2. CC1 ghi runtime đúng cặp. A8 giao URL staging khớp Add-on và mã băm cùng hướng dẫn TEST cho Owner. Không dùng profile đang hoạt động hoặc backend production để thay staging.
4. **Owner nghiệm thu thao tác thật.** Hai hướng đăng nhập/đăng xuất, đổi tài khoản, Web/Lite/Android, Side Panel, lịch, sáng/tối và nghiệp vụ MST với tài khoản TEST. Dừng nếu có lẫn dữ liệu hoặc khác bản. Agent chịu trách nhiệm ACL/RLS, concurrency, migration/rollback và báo bằng chứng riêng.

Khôi phục theo `TREES.tsv` và `SHA256SUMS`. Các bundle cần object preimage tương ứng, có thể phục hồi từ CW1 evidence `2b0a56e87708ab5a85cb77dc71e4953f56e21d49`. Chạy `node cloudflare/pages/build.mjs --mode=staging` trong Web và kiểm `pair-local-evidence.tar.gz`. Chỉ lưu Git branch evidence. Không build Add-on ZIP, deploy, đụng production, merge hoặc dùng GitHub Actions.
