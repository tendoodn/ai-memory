# REPORT A8 + A3 — CW1 Final P1, 04/12/2026

**READY FOR A3 DELTA QA / TEST-NO-GO.** Cặp source tích hợp đã kiểm trên PostgreSQL cô lập với RPC và trigger V2 đúng byte từ catalog staging. Staging chỉ được đọc catalog. Gate rollout production, A3 VETO và khóa candidate của A8 vẫn mở.

## Exact integrated source

| Surface | Commit | Exact tree | Base của bundle |
| --- | --- | --- | --- |
| Web/Lite/PWA và migration | `3b62640afb75a20aea5631fb8b810d39fa1b361e` | `3088b4fb049e19439ded6f764b0f360bc4e6805d` | `c447fb68386aa524a3a0bd7b9b4873401427cb0b` |
| Add-on | `36e9e93a6610668e27a2b059c965b1cd0cf33af3` | `b4f7a6a3342ef1af6513b6dc5b7b7b4d8cb7d5ad` | `e951cb22370abbf7cc7682389a8d7fed5f6a540c` |

Web HEAD là delta một file SQL trên `432ccffeb7905581e31dde9a29271ac210183f40`. Web/Lite/PWA runtime trùng byte với cây đã bàn giao tại evidence `e825bbb0f19e7e5338fa992c7ce0dfc0e90dc589`. Patch Web đầy đủ, patch SQL delta và patch Add-on đều reverse và forward khớp exact tree. Bundle chứa Git source, khác với artifact đóng gói Add-on.

## Intake và lựa chọn patch

- AI Memory main `fef9ed316bb3f079d53ed266f697973dfa39a59d`; đối chiếu AGENTS cấp repository/dự án, CHECKPOINT, ACTIVE-TEAM, Skill Pack và override mới nhất dành cho CW1. Biên nhận commit/blob/hash của nguồn chính sách và phiên bản công cụ trong `policy-and-tools.log`. Đọc các báo cáo A3 final delta `fef9ed316bb3f079d53ed266f697973dfa39a59d`, A4 rekey `d3d7ce598c86043482dfce85e972db31aeced319`, A3 integrated source `20e6fbd9e1a1c54d5fb895a10c3ab7714d45dde8` và A6 BC `7b080a38d6aadce5994a1b4f082cca8a0566e403`.
- Khôi phục ZIP A3 SHA256 `fe858d899326ac0082eecaab757978a55c4f2e02c8d5a005e430a5a9bf05b8e7`; CRC và 20/20 manifest checks. `a3-mixed-v6.cjs` đối chiếu byte và SHA256 `98f8cfcdd77d0af62873a85ef1bc908a52d07699312d3c147ea488ca600ad6b0`. Giữ raw FAIL của lượt trước để A3 có baseline; 61/61 cùng phiên bản của A4 giữ nguyên, không chạy lại.
- A1 giữ delta password-toggle tương thích Add-on. A2 KEEP_CURRENT, loại Announcement V5. A4 giữ MST Filter/Capacity đã chọn, Profile V6 và incremental rekey đã áp một lần, nguyên preimage/postimage. A7 chỉ date formatter, sort keys và RED01. Vị trí patch thành phần và SHA256 nằm trong receipt tích hợp `a1f39d601a687d7e84bb2595954624d77de90a89` và receipt mixed `e825bbb0f19e7e5338fa992c7ce0dfc0e90dc589`.
- A6 BC review commit `9b3a151e8c35af2c4515484b73f67c6525b29a2f`, tree `932d13f0ebb784df37dc619b3710a6abca1fe333`, là tổ tiên của Add-on. Không replay BC hoặc combined display. PDF HARD LOCK, XML, workbook, Tendoo ngoài đường dữ liệu vault, quota và Auth runtime giữ source đã duyệt. Add-on V13 giữ ID `mkiaplokedmdchiblhfgjgopbfnibhij` và version `1.3.0.28` / `1.3.0.4.18`. Hai bản client vault V2 trùng byte.

## Kết quả mới trước và sau

| Phạm vi | Trước | Sau |
| --- | --- | --- |
| Migration với SQL staging thật | BLOCKED vì chưa có thân hàm exact | PASS 2/2 bản sao cô lập, có và không có bảng Tendoo legacy |
| Guard PostgreSQL và quyền | Guard staging gốc từ chối client cũ thông thường sau rekey, nhưng chấp nhận fixture writer REPEATABLE READ đã giữ snapshot cũ và writer service role legacy | PASS 19/19 (9 staging-shape, 10 optional legacy) |
| Mixed client/DB và lost reply | Raw A3 FAIL trên fixture gốc được giữ | PASS 12/12 trên hai schema cô lập, WebCrypto thật, transport/IndexedDB giả lập |
| Root PC, Lite/PWA worker và Auth relay | PASS 2/2 cache/rollback, relay PASS 3/3 | Giữ evidence exact runtime; file runtime byte-identical |
| Add-on Mini, floating, side panel, V13, theme và popup lịch | Trước đó có fixture trên parent Add-on | Chromium 156 trên exact candidate 9/9 bề mặt, 12/12 lịch/theme, Chrome API giả lập |
| Build Web | PASS 79/79 | PASS 79/79, production-mode build cục bộ 321 tệp |
| Installed MV3/toolbar native, PWA cài trên thiết bị và kiểm tra target production | BLOCKED/NOT_RUN | Installed MV3 BLOCKED vì managed blocklist, PWA vật lý và production NOT_RUN |

Staging catalog `transaction_read_only=on`. Replace MD5 `6a8395aa90fb51abec901668806fad65`; snapshot `e65e2e82f43b7914996a4b0a5442e838`; trigger V2 `e64d995037a7dbdc86cf2b76d926e0af`. Catalog staging có trigger V2 trên kho MST và không có bảng Tendoo legacy. Migration hiện chỉ gắn trigger identity nếu bảng tồn tại. V2 giữ `p_rotate DEFAULT false` và kiểm tra fingerprint + trigger V2 đang bật. Test PostgreSQL 17.12 nạp đúng function definitions và gọi migration nguyên byte, không thay fingerprint. Các bảng lân cận, user, Auth và dữ liệu đều dùng fixture. Biến thể có bảng legacy là giả lập, không phải DDL production. Lexical scan staging hiện cho thấy V2 replace là hàm trực tiếp ghi vault; SQL động, luồng admin ngoài các reference tĩnh và catalog production vẫn cần xác minh ở gate rollout.

Hai lần chạy đầu đã áp migration thành công nhưng fixture auth âm gọi snapshot trước wrapper, nên lỗi qua đúng guard của snapshot thay vì wrapper. Log ban đầu giữ trong archive. Lần cuối truyền snapshot giả trực tiếp để kiểm tra wrapper unauthenticated và đạt. Các ca hậu kiểm bao gồm stale REST, concurrent INSERT/UPDATE/DELETE, cách ly tài khoản, shared MST chỉ đọc, mặc định RPC hai tham số, epoch, giữ Tendoo identity, rollback cache và phiên.

## Gate bàn giao

**A3** replay exact Web/Add-on, kiểm tra delta và trả quyết định độc lập. **A8** khóa source sau A3, điều phối A4 đối chiếu các prerequisite V2 của target trước rollout; patch hiện yêu cầu cả 3 fingerprint và guard V2 đang bật. Nếu target thiếu V2 hoặc chưa khẳng định được toàn bộ writer, **KEEP_CURRENT** cho production và giữ rekey P1 ở trạng thái chặn. Giữ fence khi rollback client trên account đã đổi epoch. **A2** chờ A8 khóa candidate và quyền đóng gói TEST trước khi build. Established P0 và Auth vẫn theo quyết định Owner.

Không chạy migration trên staging/production, không đổi dữ liệu live, không change Automation, không deploy, không GitHub Actions. A3 VETO tiếp tục áp dụng. Receipt đã đặt cho A8/A3 trong AI Memory; chưa có ACK trực tiếp.

## SESSION RECOVERY

Xác minh `sha256sum -c SHA256SUMS`. Dùng receipt `a1f39d601a687d7e84bb2595954624d77de90a89` để lấy hai base theo bảng. Fetch ref Web `refs/heads/review/cw1-p1-vault-staging-preimage` và Add-on `refs/heads/review/cw1-mixed-vault-addon` từ hai bundle. Hoặc apply patch tổng đúng base. `web-server-delta.patch` chỉ dành cho Web `432ccffe`, không áp thêm lên tree đã lấy từ bundle.

Giải nén QA archive cạnh worktree `web` và `addon`. Kiểm SHA và giải nén archive A3 trong `replay-inputs` vào `a3/`. Dùng `./run-exact.sh before`, `./run-exact.sh stage` và `./run-exact.sh legacy` với PostgreSQL 17 cô lập qua socket. Browser UI replay dùng `python3 replay-inputs/surface-browser.py addon surface` và `python3 replay-inputs/ui-browser.py addon calendar` với Chromium/Playwright. Xem log raw trước khi chạy lại. Việc đầu tiên chưa hoàn thành là A3 independent delta và A8 target rollout review. AUTOMATION OFF / NO GITHUB ACTIONS / PDF HARD LOCK / A3 VETO.
